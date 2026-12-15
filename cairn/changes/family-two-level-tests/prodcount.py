"""Count production and test code lines of a repository, per language.

Usage:

    nix-shell -p python3 tokei --run \
        'python3 -I prodcount.py REPO [REF] [--files] [--json]'

REPO is the path of a git repository. REF is a git ref (branch, tag,
commit, origin/master...): the tree at REF is exported with `git archive`
into a scratch directory, counted, then deleted. Without REF the working
tree is counted: every tracked file plus every untracked one git does not
ignore (`git ls-files -co --exclude-standard`), as it is on disk.

Lines are code lines: no blanks, no comments. Rust lines are counted by
this script's own lexer, the one that finds the gated items: a line is code
when it holds anything but white space outside `//` and nested `/* */`
comments (doc comments included), or lies within a literal (string, byte
or C string, raw string `r#"..."#`, char, byte char; a line inside a
multi-line string is code, blank or not). Other languages are tokei's code
lines. tokei is not used for Rust: it reads the char literal `'"'` as
opening a string (every later line of the file then counts as code, blanks
and gated lines included) and reads some doc comments as Markdown, losing
the code after them. A line is a test line when it is:

- inside an item gated by a `cfg` whose predicate needs `test`: `test`,
  `all(test, ...)`, `any(...)` whose every branch needs it; `not(test)`
  never does. The item is brace-matched from its attributes to its closing
  `}`, or to its `;` or `,` when it has no body (`#[cfg(test)] mod x;`,
  a `use`, a `const`, a field). The file a gated `mod x;` declares, and
  every module file under it, is test code as a whole. A file opening on
  `#![cfg(test)]` is test code as a whole.
- in a file named tests.rs;
- under a directory named tests/, benches/, examples/ or fuzz/;
- for Java and Kotlin, under a src/test/ or src/androidTest/ tree.

cairn/ is left out entirely, so are .git/ and anything outside the tree
git knows. Every other line is a production line.

The report prints, per language, the production and the test code lines
and their totals; --files adds the test-gated regions found per Rust file,
--json prints the counts as JSON.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

TEST_DIRS = {"tests", "benches", "examples", "fuzz"}
JVM_TEST_TREES = (("src", "test"), ("src", "androidTest"))
JVM_EXTENSIONS = (".java", ".kt", ".kts")
ITEM_WITH_BODY = re.compile(
    r"^(?:pub(?:\s*\([^)]*\))?\s+)?(?:(?:const|async|unsafe|extern\s*(?:\"[^\"]*\")?|default)\s+)*"
    r"(fn|mod|impl|struct|enum|trait|union|macro_rules!)\b"
)


def usage():
    print(__doc__.strip())
    sys.exit(2)


def git(repo, *args, **kwargs):
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, stdout=subprocess.PIPE, **kwargs
    ).stdout


def export(repo, ref, into):
    """Writes the tree at `ref` of `repo` under `into`."""
    archive = git(repo, "archive", "--format=tar", ref)
    subprocess.run(["tar", "-x", "-C", into], input=archive, check=True)


def listed(repo):
    """The working tree's files git tracks or would track, relative."""
    out = git(repo, "ls-files", "-co", "--exclude-standard", "-z")
    files = [f for f in out.decode().split("\0") if f]
    return [f for f in files if os.path.isfile(os.path.join(repo, f))]


def walked(root):
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            files.append(os.path.relpath(os.path.join(dirpath, name), root))
    return files


# Rust scanning.


WORD = re.compile(r"\w+")
RAW_STRING = re.compile(r'[bc]?r(#*)"')
STRING = re.compile(r'[bc]?"')


def string_end(text, j):
    """Index just past the `"` closing a string whose body starts at `j`."""
    n = len(text)
    while j < n and text[j] != '"':
        j += 2 if text[j] == "\\" else 1
    return min(j + 1, n)


def char_end(text, i):
    """Index just past the char literal opening at the `'` at `i`, or None
    when that `'` opens a lifetime or a label (`'a`, `'static`)."""
    if text.startswith("\\", i + 1):
        j = text.find("'", i + 3)
        return None if j < 0 else j + 1
    if i + 2 < len(text) and text[i + 2] == "'" and text[i + 1] != "\n":
        return i + 3
    return None


def lex(text):
    """The comments and literals of a Rust source, as (kind, start, end)
    spans, kind "comment" (line, block nested, doc) or "literal" (string,
    byte and C string, raw string, char, byte char)."""
    spans = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            spans.append(("comment", i, j))
            i = j
        elif text.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if text.startswith("/*", j):
                    depth, j = depth + 1, j + 2
                elif text.startswith("*/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            spans.append(("comment", i, j))
            i = j
        elif c == '"':
            j = string_end(text, i + 1)
            spans.append(("literal", i, j))
            i = j
        elif c == "'":
            j = char_end(text, i)
            if j is None:
                i += 1
            else:
                spans.append(("literal", i, j))
                i = j
        elif c.isalnum() or c == "_":
            raw = RAW_STRING.match(text, i)
            quoted = STRING.match(text, i)
            if raw:
                end = '"' + raw.group(1)
                j = text.find(end, raw.end())
                j = n if j < 0 else j + len(end)
            elif quoted:
                j = string_end(text, quoted.end())
            elif text.startswith("b'", i):
                j = char_end(text, i + 1)
            else:
                j = None
            if j is None:
                i = WORD.match(text, i).end()
            else:
                spans.append(("literal", i, j))
                i = j
        else:
            i += 1
    return spans


def mask(text):
    """The text with every comment, string and char literal blanked out to
    spaces (newlines kept), so braces and keywords are found by position."""
    out = list(text)
    for _, a, b in lex(text):
        for k in range(a, b):
            if out[k] != "\n":
                out[k] = " "
    return "".join(out)


def code_lines(text):
    """Per line of `text`, whether it is a code line: it holds a character
    outside comments other than white space, or lies within a literal (a
    line inside a multi-line string, blank or not, is code)."""
    out = list(text.replace("﻿", " "))
    starts = line_starts(text)
    code = [False] * len(starts)
    for kind, a, b in lex(text):
        if kind == "literal":
            for k in range(line_of(starts, a), line_of(starts, max(a, b - 1)) + 1):
                code[k] = True
        else:
            for k in range(a, b):
                if out[k] != "\n":
                    out[k] = " "
    for k, line in enumerate("".join(out).split("\n")):
        if line.strip():
            code[k] = True
    return code


def matching(masked, i, open_, close):
    """Index just past the `close` matching the `open_` at `i`."""
    depth = 0
    for j in range(i, len(masked)):
        if masked[j] == open_:
            depth += 1
        elif masked[j] == close:
            depth -= 1
            if depth == 0:
                return j + 1
    return len(masked)


def split_args(s):
    args, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            args.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        args.append(cur.strip())
    return args


def needs_test(pred):
    """Whether a cfg predicate can only hold under `test`."""
    pred = pred.strip()
    if pred == "test":
        return True
    m = re.match(r"^(all|any|not)\s*\((.*)\)$", pred, re.S)
    if not m:
        return False
    kind, args = m.group(1), split_args(m.group(2))
    if kind == "all":
        return any(needs_test(a) for a in args)
    if kind == "any":
        return bool(args) and all(needs_test(a) for a in args)
    return False


def skip_space(masked, i):
    while i < len(masked) and masked[i].isspace():
        i += 1
    return i


def item_end(masked, i):
    """Index just past the item starting at `i` (its attributes skipped)."""
    n = len(masked)
    while True:
        i = skip_space(masked, i)
        if masked.startswith("#[", i):
            i = matching(masked, i + 1, "[", "]")
        else:
            break
    head = masked[i : i + 200]
    with_body = ITEM_WITH_BODY.match(head)
    semicolon_only = re.match(
        r"^(?:pub(?:\s*\([^)]*\))?\s+)?(const|static|use|type|let|extern\s+crate)\b", head
    )
    depth = 0
    angles = 0
    j = i
    while j < n:
        ch = masked[j]
        if ch == "<" and not with_body and not semicolon_only:
            if masked[j + 1 : j + 2] not in ("=", "<"):
                angles += 1
        elif ch == ">" and angles and masked[j - 1] not in "-=>":
            angles -= 1
        if ch in "([{":
            depth += 1
            if ch == "{" and depth == 1 and with_body:
                return matching(masked, j, "{", "}")
        elif ch in ")]}":
            depth -= 1
            if depth < 0:
                return j
            if depth == 0 and ch == "}" and not with_body:
                k = skip_space(masked, j + 1)
                if k < n and masked[k] in ";,":
                    return k + 1
                if k < n and masked[k] == ".":
                    j += 1
                    continue
                if not semicolon_only:
                    return j + 1
        elif ch == ";" and depth == 0:
            return j + 1
        elif ch == "," and depth == 0 and not angles and not with_body and not semicolon_only:
            return j + 1
        j += 1
    return n


CFG = re.compile(r"#\[cfg\s*\(")
MOD_DECL = re.compile(
    r"^(?:pub(?:\s*\([^)]*\))?\s+)?mod\s+(r#)?(\w+)\s*;", re.S
)
PATH_ATTR = re.compile(r'#\[path\s*=\s*"([^"]+)"\s*\]')


def gated_regions(text):
    """The (start, end) offsets of every item a test-only cfg gates, and the
    module names (with their path attribute) a gated `mod x;` declares."""
    masked = mask(text)
    regions, mods = [], []
    if re.match(r"\s*(//[^\n]*\n\s*)*#!\[cfg\s*\(", masked) or re.search(
        r"^\s*#!\[cfg\s*\(", masked, re.M
    ):
        for m in re.finditer(r"#!\[cfg\s*\(", masked):
            end = matching(masked, m.end() - 1, "(", ")")
            if needs_test(masked[m.end() : end - 1]):
                return [(0, len(text))], [], True
    pos = 0
    while True:
        m = CFG.search(masked, pos)
        if not m:
            break
        start = m.start()
        close = matching(masked, m.end() - 1, "(", ")")
        pred = masked[m.end() : close - 1]
        if not needs_test(pred):
            pos = close
            continue
        attr_end = matching(masked, start + 1, "[", "]")
        end = item_end(masked, attr_end)
        item = masked[attr_end:end]
        stripped = re.sub(r"#\[[^\]]*\]", "", item).strip()
        decl = MOD_DECL.match(stripped)
        if decl:
            path = PATH_ATTR.search(text[start:end])
            mods.append((decl.group(2), path.group(1) if path else None))
        regions.append((start, end))
        pos = end
    return regions, mods, False


def module_dir(rel):
    """The directory a file's `mod x;` children live in."""
    base = os.path.basename(rel)
    stem = os.path.splitext(rel)[0]
    if base in ("mod.rs", "lib.rs", "main.rs", "build.rs"):
        return os.path.dirname(rel)
    return stem


def child_files(rel, name, path_attr, present):
    """The module files `mod name;` in `rel` names, among `present`."""
    if path_attr:
        cand = os.path.normpath(os.path.join(os.path.dirname(rel), path_attr))
        return [cand] if cand in present else []
    d = module_dir(rel)
    for cand in (os.path.join(d, name + ".rs"), os.path.join(d, name, "mod.rs")):
        cand = os.path.normpath(cand)
        if cand in present:
            return [cand]
    return []


def declared_mods(text):
    masked = mask(text)
    out = []
    for m in re.finditer(r"(?m)^[ \t]*((?:#\[[^\]]*\]\s*)*)(?:pub(?:\s*\([^)]*\))?\s+)?mod\s+(r#)?(\w+)\s*;", masked):
        path = PATH_ATTR.search(text[m.start() : m.end()])
        out.append((m.group(3), path.group(1) if path else None))
    return out


def subtree(rel, present, texts):
    """`rel` and every module file it declares, recursively."""
    out, todo = set(), [rel]
    while todo:
        f = todo.pop()
        if f in out:
            continue
        out.add(f)
        for name, path_attr in declared_mods(texts(f)):
            todo.extend(child_files(f, name, path_attr, present))
    return out


# Classification.


def in_test_dir(rel):
    parts = rel.split(os.sep)
    if any(p in TEST_DIRS for p in parts[:-1]):
        return True
    if rel.endswith(JVM_EXTENSIONS):
        for a, b in JVM_TEST_TREES:
            for k in range(len(parts) - 2):
                if parts[k] == a and parts[k + 1] == b:
                    return True
    return False


def split_tree(root, files, prod_dir, test_dir, report):
    """Writes each file of `root` but the Rust ones under `prod_dir` or
    `test_dir`, and returns the production and test code lines of the Rust
    ones, a file split line by line between both."""
    files = [f for f in files if not f.split(os.sep)[0] == "cairn"]
    present = set(files)
    cache = {}

    def texts(rel):
        if rel not in cache:
            with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as fh:
                cache[rel] = fh.read()
        return cache[rel]

    whole_test = set()
    partial = {}
    for rel in sorted(files):
        if not rel.endswith(".rs"):
            continue
        if in_test_dir(rel) or os.path.basename(rel) == "tests.rs":
            continue
        regions, mods, whole = gated_regions(texts(rel))
        if whole:
            whole_test.add(rel)
            continue
        if regions:
            partial[rel] = regions
            for name, path_attr in mods:
                for child in child_files(rel, name, path_attr, present):
                    whole_test |= subtree(child, present, texts)
    rust_prod = rust_test = 0
    for rel in sorted(files):
        src = os.path.join(root, rel)
        is_test = (
            in_test_dir(rel)
            or (rel.endswith(".rs") and os.path.basename(rel) == "tests.rs")
            or rel in whole_test
        )
        if rel in partial and not is_test:
            text = texts(rel)
            starts = line_starts(text)
            gated = [False] * len(starts)
            for a, b in partial[rel]:
                la = line_of(starts, a)
                lb = line_of(starts, max(a, b - 1))
                for k in range(la, lb + 1):
                    gated[k] = True
                report.append((rel, la + 1, lb + 1))
            for code, g in zip(code_lines(text), gated):
                if code and g:
                    rust_test += 1
                elif code:
                    rust_prod += 1
        elif os.path.islink(src):
            continue
        elif rel.endswith(".rs"):
            lines = sum(code_lines(texts(rel)))
            if is_test:
                rust_test += lines
            else:
                rust_prod += lines
        else:
            dest = os.path.join(test_dir if is_test else prod_dir, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copyfile(src, dest)
    return rust_prod, rust_test


def line_starts(text):
    """The offset of each line of `text`, the empty one after a final
    newline included."""
    starts = [0]
    for k, ch in enumerate(text):
        if ch == "\n":
            starts.append(k + 1)
    return starts


def line_of(starts, offset):
    lo, hi = 0, len(starts) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if starts[mid] <= offset:
            lo = mid
        else:
            hi = mid - 1
    return lo


def tokei(path):
    if not os.listdir(path):
        return {}
    out = subprocess.run(
        ["tokei", "--no-ignore", "--hidden", "-o", "json", path],
        check=True,
        stdout=subprocess.PIPE,
    ).stdout
    data = json.loads(out)
    return {lang: v["code"] for lang, v in data.items() if lang != "Total" and v["code"]}


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    flags = {a for a in argv if a.startswith("--")}
    if not args or len(args) > 2 or "--help" in flags:
        usage()
    repo = os.path.abspath(args[0])
    ref = args[1] if len(args) == 2 else None
    scratch = tempfile.mkdtemp(prefix="prodcount-")
    try:
        if ref:
            root = os.path.join(scratch, "tree")
            os.makedirs(root)
            export(repo, ref, root)
            files = walked(root)
        else:
            root = repo
            files = listed(repo)
        prod_dir = os.path.join(scratch, "prod")
        test_dir = os.path.join(scratch, "test")
        os.makedirs(prod_dir)
        os.makedirs(test_dir)
        report = []
        rust_prod, rust_test = split_tree(root, files, prod_dir, test_dir, report)
        prod, test = tokei(prod_dir), tokei(test_dir)
        for counts, lines in ((prod, rust_prod), (test, rust_test)):
            if lines:
                counts["Rust"] = lines
    finally:
        shutil.rmtree(scratch, ignore_errors=True)

    langs = sorted(set(prod) | set(test), key=lambda l: -(prod.get(l, 0) + test.get(l, 0)))
    if "--json" in flags:
        print(json.dumps({"repo": repo, "ref": ref, "production": prod, "test": test}, indent=2))
        return
    label = ref or "working tree"
    print(f"{repo} @ {label}")
    print(f"{'language':<20} {'production':>11} {'test':>9}")
    for lang in langs:
        print(f"{lang:<20} {prod.get(lang, 0):>11} {test.get(lang, 0):>9}")
    print(f"{'total':<20} {sum(prod.values()):>11} {sum(test.values()):>9}")
    if "--files" in flags:
        print()
        for rel, a, b in report:
            print(f"{rel}:{a}-{b}")


if __name__ == "__main__":
    main(sys.argv[1:])

---
cairn: change
id: the-audit-before-the-merge
part: briefs
---

# Briefs

One section per agent, handed over with the common part. Paths are under the lane, /home/soywod/code/pimalaya/.lanes/audit-2026-12 (L below).

## Common part

You audit one angle of the Pimalaya family on `coroutine-v2`, at frozen revisions. The question is in the proposal: is there anything that, found after the publication, would force a breaking change, lose data or open a hole? Nothing else is worth your time.

**Read first**, in this order: L/facts/README.md (what is already measured, never measure it again), the header of io-free's src/lib.rs (the model), L/rulings.md (what the owner decided: a finding that reopens a ruling is dropped).

**Where**: L/tree holds one copy of each repository at its frozen revision, without git, shared and read-only. Write in L/work/ANGLE only, with your own target directory L/target/ANGLE, at most 10 jobs. The checkouts are read-only, git too. Python through `nix-shell -p python3 --run`, no perl.

**Never**: a real account, a live test, a secret read or printed, a network peer other than a server you started on the loopback. Stop only the processes and containers you started, by their id.

**A finding** has these lines, in this order:

- `ID`: the angle's letter and a number (A1, C3)
- `Door`: one-way, data or security. A patchable defect goes in the list at the end, one line each
- `Where`: `repository/file:line`
- `What`: two sentences, what happens and to whom
- `Evidence`: the command that shows it and its output cut to what matters, or the program that does not compile, kept in L/work/ANGLE/ID
- `Cost`: fixing it now, fixing it after the publication
- `Guard`: the test or the check that closes the whole class

No evidence, no finding: write it under Questions, five at most. Fifteen findings at most, worst first, and the count of those left out.

**Hand back** as text: findings, questions, patchable list, then what you did not look at and why. The last part is mandatory: a silence reads as a clean bill. Two hours at most, with whatever is proved by then.

## Wave 1

### A. Architecture

Question: is each responsibility in the right crate, and can the family grow without io-free changing?

1. Write a throwaway protocol crate, POP3 (greeting, USER, PASS, STAT, RETR, QUIT) over io-free and io-net, then an application running it with `app!`. Keep the list of every line copied from another crate.
2. Write a smol host for io-net and run io-imap's session on it against a local server. No host of the family runs on smol today.
3. Count the ways a coroutine is run (`App::run`, `app_async!`, an endpoint, a pump by hand): for each, who needs it, and whether two could be one. The server's tokio host and Android's bridge are the two hard cases.
4. List what is written more than once in Neverest, Android and Carillon, with line counts, and the crate it belongs to.
5. Copies per message and binary sizes against v1, from the facts: only a regression is a finding.
6. End with the five choices most expensive to reverse, each with its verdict: keep, or change now.

Known, not to be found again: FREEZE.md items 5 to 9, 11 and 16.

### B. Public contracts

Question: what would we regret having published?

1. From the API dumps, read every public item of io-free, io-net, io-pim, io-pimdir and io-sasl; for the other libraries, only the option structs, the errors and the session types.
2. Look for: public fields and variants under a feature, a dependency's type in a signature, a struct built by callers that is planned to grow, an error that drops the peer or the cause, names that differ for one idea from crate to crate, items public by accident.
3. Write the planned changes as signatures against today's API, in a crate that compiles: Gmail, Graph and Google on `PimSync`; request pacing in io-http; a tokio net crate; a second bound collection in a watch. Each that needs a break is a finding.
4. The applications: `--json`, configuration keys, exit codes and hook variables. A key or a field that cannot be extended without breaking a script is a finding.

Known, ruled: no `#[non_exhaustive]`; `ProcessCommand`, `NetView`, `NetProfileView` and `NotifySendParams` stay as they are, `..Default::default()` being how they are built.

### C. Data

Question: can a mail, a card or an event be lost, doubled or overwritten without a word?

1. A harness around Neverest and a local server (Stalwart for IMAP and JMAP, Radicale for DAV; tests/stalwart.sh and tests/radicale.sh start them): run a sync, stop the process at the Nth request, for every N, then sync to the end and compare both sides with a run left alone. Same at every disk write.
2. The same points failed instead of cut: disk full, connection reset, 412, 429, 500, a truncated body.
3. Writes whose answer is lost: is the item doubled, is the conflict told?
4. Two processes on one store, and a mailbox renumbered (UIDVALIDITY) during a sync.
5. io-maildir, io-mbox and io-vdir: the same cuts on their writes alone.
6. Android's offline store: by reading, against the ordering rules of io-pimdir's specification. Its JVM tests are the only thing to run.

A loss that is reported is not a finding; a loss reported as a success always is.

### R1. Refutation of wave 1

You saw none of the work. You get the findings without their authors' comments. For each: replay the evidence from a clean copy; look for the ruling, the specification or the log entry that made it on purpose; look for the caller that makes it unreachable, or for the one that makes it worse. Answer `confirmed`, `refuted` (with the line that refutes it) or `undecided` (with what would decide it). Correct the door when it is wrong. You add no finding.

## Wave 2

### D. Execution

Question: what happens when it is cut, slow, or run elsewhere?

1. One set of scripted conversations (IMAP, SMTP, HTTP, DAV) run over io-net-std, over the server's tokio host and over a host shaped as Android's bridge: same bytes written, same outcome.
2. Each session dropped at every await, then its connection used again: is it refused, or out of step?
3. Miri on io-free and io-net, and the fuzz targets of the family for ten minutes each.
4. A request possibly sent twice: every resend in io-http and in the endpoints, against the ruling (safe methods only).
5. Deadlines: a peer that sends one octet every ten seconds, one that stops reading, one that never answers a TLS handshake.
6. The server: 1,000 connections with IDLE, then one hour of mixed traffic; memory, tasks and descriptors at the start and at the end.

### E. Security

Question: what can a hostile server, client, file or neighbour do?

1. A canary secret (password, token, refresh token, proxy password) given to each application against a local server; then search the output, the logs at every level, the errors, the receipts and the files. Trace carrying raw protocol values is ruled, a secret in it is not.
2. TLS: a wrong name, an expired certificate, a downgrade of STARTTLS, bytes injected before the handshake, on every protocol.
3. SASL: a server choosing a weaker mechanism, an iteration count out of bounds, a mechanism refused then replayed in clear.
4. Every name coming from a server (mailbox, href, attachment, display name) followed to the path, the command, the header or the terminal it ends in.
5. The server sessions: unbounded lines, literals, pipelining and authentication attempts.
6. OAuth: state, PKCE, redirect, token storage and its permissions.

Ruled: cleartext IMAP and SMTP are the user's choice; an `https://` proxy URL is refused.

### F. Fidelity to v1

Question: what changed for the user without being decided?

1. v1 and v2 of each application side by side on the same local data, for each command: output, `--json`, exit code, files written. The dumps in the facts give the differences in shape, you look at behaviour.
2. A configuration and a store made by the released version, opened by the new one.
3. BUGS.md sorted: before the merge, after it, never, one line of reason each.
4. Each difference is matched with a CHANGELOG line. A difference with no line is a finding; so is a line whose behaviour does not hold.

### R2. Refutation of wave 2

As R1, on wave 2.

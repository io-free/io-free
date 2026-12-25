---
cairn: change
id: the-audit-before-the-merge
part: facts
---

# Facts

Produced by scripts in L/facts before wave 1, each with the command that made it. An agent reads them and never makes them again.

| File | Content | How |
|---|---|---|
| manifest.txt | repository, branch, revision, lines of src | git, on the frozen heads |
| ../tree/ | one copy of each repository | `git archive` |
| ../rulings.md | the owner's rulings in force, one line each with its source | written by hand from the cairns and the project memory |
| graph.txt | the family's dependency arrows, with features | `cargo metadata` |
| api/NAME.txt, api/NAME.diff | public API, and its difference with the last release | `cargo public-api` (nixpkgs) |
| contracts/APP.diff | commands, flags, JSON schemas, configuration keys, exit codes, v1 against v2 | the binaries' own help and schema commands |
| risky.txt | `unsafe`, `unwrap`, `expect`, `panic!`, index and `as` casts outside tests, in the crates reading network or disk bytes | search, tests cut out |
| gated.txt | public fields and variants under a feature | search |
| sizes.txt | release binaries, v1 against v2 | the release profile of each application |
| README.md | the list above, what each file does not cover | |

The v1 side of an application is its last release tag, built once from an archive copy.

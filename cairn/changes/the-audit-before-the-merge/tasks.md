---
cairn: tasks
change: the-audit-before-the-merge
---

# Tasks

## Freeze

- [x] Server APIs of io-imap and io-smtp (2026-12-25)
- [x] `scram` as two plain fields, `ProcessCommand` left as it is (2026-12-25)
- [x] Every repository relocked, CI and live suites green (2026-12-25)
- [x] Android's end-to-end suite compared with `master` (the runs of 2026-12-14 were already on `coroutine-v2`): the same six cases fail on both, 2026-12-25
- [x] Revisions frozen on 2026-12-25, in the lane, facts/manifest.txt

## Facts

- [x] Manifest and copies
- [x] Rulings in force, one line each
- [x] Dependency graph, API dumps and their differences
- [x] Contract differences of the seven applications
- [x] Risky calls, gated fields, sizes

## Wave 1

- [x] Architecture
- [x] Public contracts
- [x] Data
- [x] Refutation

## Wave 2, with the first on the owner's word (2026-12-25)

- [x] Execution
- [x] Security
- [x] Fidelity
- [x] Refutation

## Close

- [ ] Owner's rulings on the short list
- [x] Fixes, each with its test, in local commits (2026-12-26)
- [ ] Guards for whole classes, on the owner's word (.lanes/audit-2026-12/plan/OWNER.md)
- [x] One reading of the difference since the freeze (2026-12-26)
- [x] Suites on the final heads, against the siblings' checkouts (2026-12-26)
- [ ] Push, relock, CI and live suites (.lanes/audit-2026-12/plan/LANDING.md)
- [x] Report in cairn/log, patchable findings in BUGS.md (2026-12-26)

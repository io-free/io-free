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

- [ ] Manifest and copies
- [ ] Rulings in force, one line each
- [ ] Dependency graph, API dumps and their differences
- [ ] Contract differences of the seven applications
- [ ] Risky calls, gated fields, sizes

## Wave 1

- [ ] Architecture
- [ ] Public contracts
- [ ] Data
- [ ] Refutation

## Wave 2, on the owner's word

- [ ] Execution
- [ ] Security
- [ ] Fidelity
- [ ] Refutation

## Close

- [ ] Owner's rulings on the short list
- [ ] Fixes and guards
- [ ] One reading of the difference since the freeze
- [ ] Suites on the final heads
- [ ] Report in cairn/log, patchable findings in BUGS.md

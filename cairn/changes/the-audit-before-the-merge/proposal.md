---
cairn: change
id: the-audit-before-the-merge
status: proposed
created: 2026-12-25
---

# The audit before the merge

`coroutine-v2` holds the whole family on io-free: 19 libraries on that branch (io-sasl and io-pimdir joined on 2026-12-25), the domain crates and hosts on `master`, seven applications, and the server's IMAP and SMTP on tokio. This audit runs once, on frozen heads, between the last API changes and the merge into `master`.

It answers one question: **is there anything that, found after the publication, would force a breaking change, lose data or open a hole?** "The next audit finds nothing" is not a goal, it cannot be reached. Everything else found on the way is written down and waits.

## Order

1. **Freeze** (orchestrator). Land the last API changes of the freeze list (~/code/pimalaya/.lanes/on-endpoints/FREEZE.md): the server APIs of io-imap and io-smtp, and the SCRAM bounds without a feature, landed on 2026-12-25; `ProcessCommand` stays as it is. Relock every repository, read the CI and the live suites, Android's end-to-end suite included. From there on, fixes only.
2. **Shared facts** (orchestrator, scripts, no agent). Produced once, so that no agent pays to find them again.
3. **Wave 1**, three agents at once: what cannot be taken back. Architecture, public contracts, data.
4. **Wave 2**, three agents at once: what breaks at run time. Execution, security, fidelity to v1.
5. **Refutation**, one fresh agent after each wave.
6. **Rulings** by the owner, on a short list.
7. **Fixes**, with their guards, then one check of the changed lines only.
8. **Merge**, by the owner.

## Shared facts

The list with its commands is in [facts.md](facts.md), the brief of each agent in [briefs.md](briefs.md).

Put in the lane, .lanes/audit-2026-12/facts:

- the manifest: each repository, its revision, its lines; a `git archive` copy of each, the only trees the agents read and build
- the dependency graph of the family, each arrow with its features
- the public API of each library as text (rustdoc JSON), and its difference with the last release
- each application's commands, flags, JSON schemas, configuration keys and exit codes, on v1 and on `coroutine-v2`, diffed
- every `unsafe`, and every `unwrap`, `expect`, `panic!`, slice index and unchecked cast outside tests in code reading network or disk bytes
- sizes of the binaries, instruction counts of the hot paths, against v1

## Angles

| | Angle | Question | Reads in depth |
|---|---|---|---|
| 1 | Architecture | Is each responsibility in the right crate, and can the model grow without io-free changing? | io-free, the domain crates and hosts, io-pim, one binding of each kind, the seven catalogues |
| 2 | Public contracts | What would we regret having published? | the API dumps, io-pim, io-pimdir, the endpoints, JSON and configuration of the applications |
| 3 | Data | Can a mail, a card or an event be lost, doubled or overwritten without a word? | io-pimdir, `PimSync` and its two bindings, Neverest, Android's offline store, io-maildir, io-mbox, io-vdir |
| 4 | Execution | What happens when it is cut, slow, or run elsewhere? | io-free's pump and driver, io-net-std, io-http, the endpoints, the server's tokio host, Android's bridge |
| 5 | Security | What can a hostile server, client, file or neighbour do? | parsers, TLS, SASL, io-oauth, secrets, the server sessions, paths and commands built from remote names |
| 6 | Fidelity | What changed for the user without being decided? | the v1 and v2 dumps, BUGS.md, migration paths from the released versions |

Each angle proves by use, not by opinion:

1. **Architecture** writes two throwaway consumers in the lane: a small new protocol, and a smol host serving an existing one. What they had to copy, fork or work around is the finding. It also counts the ways to run a coroutine (`App::run`, endpoint, hand-written pump) and says which are needed, lists what Neverest, Android and Carillon still write twice, and names the five choices most expensive to reverse. Performance belongs here: copies per message, sizes, against v1.
2. **Public contracts** writes the changes already planned (Gmail, Graph and Google on `PimSync`, request pacing, a tokio net crate) as signatures only, against today's API: each one that breaks it is a finding.
3. **Data** runs Neverest and io-pimdir against local servers and kills them at every request and every disk write in turn, then fails each of them (disk full, connection lost, precondition refused), and compares both sides after the next sync.
4. **Execution** runs one scripted conversation set over the std, tokio and Java-shaped hosts and compares; cuts each session at every await; runs Miri on io-free. It covers deadlines, reconnection, a request possibly sent twice, 1,000 connections on the server and one hour of soak.
5. **Security** plants a canary secret and searches logs, errors, `Debug`, receipts and temporary files; feeds hostile bytes to every parser reached from the network; follows each remote name to the path, command or header it ends in.
6. **Fidelity** runs v1 and v2 side by side on the same local data for each command of the applications, and sorts BUGS.md: fix before the merge, after it, or never.

## What a finding is

A finding has a number, its angle, `file:line` at the frozen revision, what happens and to whom, its evidence, its door, the cost of fixing it now and after the publication, and the mechanical guard that would close its whole class. Evidence is a failing test, a trace, or a program that does not compile; without any it is a question, listed apart.

Doors, which decide everything after:

- **one-way**: fixing it later breaks an API, a script, a configuration or a store
- **data**: a loss, or a loss reported as a success
- **security**
- **patchable**: all the rest, straight to BUGS.md, never discussed before the merge

Fifteen findings at most per agent, ranked: an agent with more keeps the worst and gives the count of the rest.

## Refutation

One agent per wave, who saw none of the work, gets the findings without their authors' confidence and tries to break each: replay the evidence, look for the ruling or the spec that made it on purpose, find the caller that makes it unreachable. It answers confirmed, refuted or undecided. Only the confirmed and the undecided reach the owner.

## Rules for the agents

- They get the rulings and never reopen them: the owner's rulings of 2026-12-06 and 2026-12-07 (cairn/changes/family-migration/tasks.md), the decided designs of the endpoints, the watch and the sync (io-pim's cairn), no `#[non_exhaustive]`, no migration of draft stores, no refusal of cleartext IMAP and SMTP.
- Read-only on git and on the checkouts. They build in the lane, each with its own target directory.
- Local servers and generated data only: no real account, no secret read.
- They return their report as text, each with what they did not look at.

## Out of scope

mml, himalaya-tui, comodoro, sirup, unfog, linux; the server beyond its protocol sessions; Android's Java interface; the Gmail, Graph and Google connectors of Neverest and Android, which are to be rewritten, but for what they do to data. Style, naming and wording are not findings.

## Stop rule

- One audit. After the fixes, one agent reads the difference since the freeze, and nothing else.
- The merge is open when every one-way, data and security finding is fixed or ruled acceptable, each class has its guard in CI, and the suites are green on the final heads.
- What is found after that goes to BUGS.md, unless it loses data or opens a hole.

## Cost and rhythm

Eight agents, three at once at most, about two hours each at most. The orchestrator reads each report before the refuter gets it, checks one finding in three by hand, and reports to the owner after each wave: wave 2 starts only on the owner's word, so that a bad wave 1 can stop everything.

The owner gets one table per wave: the finding in one line, its door, the cost now and later, the recommendation. Nothing patchable in it.

## Decisions

Recommended on 2026-12-25, the owner having given the go for the freeze:

1. `scram` becomes two plain fields in io-imap, io-smtp and io-managesieve (done). `ProcessCommand` stays: an environment alone would not let the hooks of comodoro and Carillon move onto it.
2. The change family-two-level-tests no longer holds the merge, and is done after it.
3. The versions are set in the merge commits (1.0.0, io-pimdir 2.0.0) and published later, in one wave, once the remaining applications no longer move the libraries.

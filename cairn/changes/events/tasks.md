---
cairn: tasks
change: events
---

# Tasks

- [x] `Vocab::Event`, `Emits<E>`, request-as-vocabulary dropping events (src/vocab.rs)
- [x] `vocab!` optional `events: Type`
- [x] Driver queue in the slot, `Emitting` leaf future, `Driver::events` (src/driver.rs)
- [x] `Io::emit` (src/io.rs)
- [x] `Pump::resume_with`, `Pump::resume` dropping events (src/pump.rs)
- [x] `Listen<'a>`, `app!`/`app_async!` `events:` line, `events!` macro (src/app.rs)
- [x] Unit tests: order at each yield and at completion, a failing coroutine's events, a nested front's events, an app without `events:` storing nothing
- [x] Whole suite, clippy, fmt, Miri (stacked and tree borrows) green
- [x] Proven in himalaya-sandbox (three app shapes, a PIM watch against Stalwart)
- [ ] Owner review
- [ ] Fold delta.md into spec/driver.md and spec/vocabulary.md, log entry, CHANGELOG

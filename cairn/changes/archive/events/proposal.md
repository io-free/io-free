---
cairn: change
id: events
status: landed
created: 2026-12-22
---

# Events

## Why

A coroutine that runs for long (a mailbox watch, a sync) has things to tell its application while it runs: a change arrived, the session was lost and will be retried. Today it does so by yielding a request of its own (io-imap's `ImapMailboxWatchEmit` and `ImapMailboxWatchOpen`), which suspends the coroutine, needs a module in a slot of its own, and makes every layer between the coroutine and the host carry one more variant. A notification has no reply: suspending for it buys nothing and costs a round trip through the pump.

The design was settled with the owner on 2026-12-22 (io-pim cairn/changes/the-family-on-endpoints/r6-c5.md, section "Brainstorm of 2026-12-22"): an event channel beside the request channel, emitted without suspension, handed to the host in order.

## What

- `Vocab` gains `type Event`: what the host is handed of the events its coroutines emit, uninhabited (`Infallible`) for a vocabulary dropping them all.
- `Emits<E>: Vocab` beside `Yields<Q>`: `fn event(E) -> Option<Self::Event>`, `None` dropping the event. A coroutine bound `V: Emits<E>` may emit `E`.
- `Io::emit(event)` returns a leaf future (`Emitting`) that reaches the driver's slot through the waker, as requests do, queues the converted event and returns `Ready` on its first poll: the coroutine never suspends for it.
- The driver keeps the queue (`Vec<V::Event>`, empty and unallocated until a first event is kept). `Pump::resume_with(listen)` hands the queued events to `listen`, in order, after each poll: before the yield it returns and before the completion, whatever the coroutine's result. `Pump::resume()` is `resume_with(drop)`.
- `vocab!` takes an optional trailing `events: Type`; with it, the vocabulary emits every `E` such that `Type: From<E>`; without it, every event is dropped. A request used as its own vocabulary drops every event.
- `Listen<'a>`: the trait of an events module (`type Event`, `type View`, `fn new(view)`, `fn listen(&mut self, event)`); its Rust module exports `pub type Module<'a>`.
- `app!` and `app_async!` take an optional line `events: path;` (the field name `events` is reserved). With it, `AppVocab::Event` is the module's `Event`, `AppVocab: Emits<E>` for every `E` the module's event converts from (one blanket impl on the app's own vocabulary), and the run loop calls `listen` for each event. Without it, events are dropped and nothing is stored. `AppModules` always has an `events` field, `()` without the line.
- `events! { Pim(PimEvent), #[cfg(..)] Other(OtherEvent) }`, declared next to `app!`, generates `pub enum AppEvent` (a fixed name, like `App`) and one `From` impl per variant. An app listening to one family needs no macro: `From<T> for T` covers it.
- A module's front (a nested pump on the same catalogue) emits into the same place: the front's events reach the app's listener in order with the outer coroutine's.

## Constraints

1. Emitting never suspends; a coroutine dropped between two resumes has had every event it emitted before the drop handed to the listener (the pump drains after each poll, before returning).
2. No allocation for a vocabulary dropping events: `Vocab::Event = Infallible`, `Emits::event` returns `None`, nothing is pushed, the `Vec` never allocates.
3. All `unsafe` stays in src/driver.rs: the slot gains the queue, reached by the same `slot_of`.
4. A layer forwarding a coroutine's events up must pump it with `resume_with` and re-emit them itself (no automatic forwarding through `forward`).

## Risks

- Breaking: `Vocab` gains an associated type. Only io-free's macros implement `Vocab` in the live repositories (checked 2026-12-22), so every downstream vocabulary follows by rebuilding.
- Breaking: `AppModules` gains a field; an exhaustive destructuring of it (tests/app.rs did one) needs `events: ()`.
- `events:` cannot carry a `#[cfg]` today.
- Untyped literals emitted under a generic `E` need a suffix (`io.emit(9u32)`).

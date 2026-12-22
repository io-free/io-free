---
cairn: delta
change: events
---

## ADDED Requirements

### Requirement: Coroutines emit events without suspending

A vocabulary SHALL name what its host is handed of emitted events (`Vocab::Event`). A coroutine bound `V: Emits<E>` MAY emit an `E` with `Io::emit`; the future SHALL complete on its first poll, the event converted by `Emits::event` and queued in the driver, or dropped when the conversion gives `None`. `Pump::resume_with(listen)` SHALL hand the queued events to `listen`, in the order emitted, after each poll of the coroutine and before returning its yield or its completion, whatever its output. `Pump::resume` SHALL drop them. A vocabulary built by `vocab!` without `events:`, and a request used as its own vocabulary, SHALL drop every event and store none.

#### Scenario: Events at each yield and at completion
- GIVEN a coroutine emitting 1, yielding a request, emitting 2 and 3, then completing
- WHEN its host resumes it with `resume_with`
- THEN the listener gets 1 before the request is handed over, then 2 and 3 before the completion

#### Scenario: A failing coroutine
- GIVEN a coroutine emitting 9 then failing
- WHEN its host resumes it with `resume_with`
- THEN the listener gets 9, and the host the failure

#### Scenario: A vocabulary dropping events
- GIVEN a vocabulary declared without `events:`
- WHEN a coroutine emits on it
- THEN it never suspends for it, and nothing is stored (`Vocab::Event` is uninhabited)

### Requirement: An application listens through an events module

`app!` and `app_async!` SHALL accept one line `events: path;`, `path` naming a Rust module that exports `Module<'a>` implementing `Listen<'a>`. With it, the app's vocabulary SHALL emit every `E` such that the module's `Event: From<E>`, and running a coroutine on the `App` SHALL call `listen` for each event in order, the events of a module's front included. Without it, events SHALL be dropped and `AppModules::events` SHALL be `()`. `events!` SHALL generate `pub enum AppEvent`, one variant and one `From` impl per line.

#### Scenario: A nested front
- GIVEN an app with an events module, and a module whose front emits while serving a request
- WHEN a coroutine emitting before and after that request runs on the app
- THEN the listener gets every event in the order emitted

#### Scenario: An app without an events line
- GIVEN an app declared without `events:`
- WHEN a coroutine emitting runs on it
- THEN the run completes and nothing is stored

## MODIFIED Requirements

### Requirement: The driver and the pump allocate nothing

Driving a request through the driver and the pump SHALL allocate nothing once the host's buffers exist, whatever the request, a peek, a lent read, a viewed answer and a refusal included: what a request carries is its own crate's allocation. The one exception SHALL be the queue of the events a vocabulary keeps, which grows with the events emitted between two resumes; a vocabulary dropping events SHALL allocate nothing for them. A layer SHALL allocate nothing of its own as it forwards, `forward::copy` copying into the layer's buffer.

#### Scenario: A thousand exchanges
- GIVEN a coroutine asking a test read, a peek and a test clock a thousand times each, directly or through a layer
- WHEN its host answers each request
- THEN nothing is allocated once the buffers exist

### Requirement: An application declares its catalogue with app!

`app!` SHALL take one line per module, `field: path;`, each path naming a Rust module that exports `Module<'a>` and `Slot`, and one optional line `events: path;` (see "An application listens through an events module"), and SHALL generate `App<'a>` holding the modules (`App::modules`, an `AppModules`, whose `events` field holds the events module or `()`) and the read buffers, the vocabulary `AppVocab` with its sums `AppYield` and `AppOutput<'o>`, `App::new`, `App::with_buffers` with its `AppWithBuffers` and the implementation of `Run` for both. The rest of the requirement is unchanged.

## REMOVED Requirements

---
cairn: log
change: the-audit-before-the-merge
landed: 2026-12-26
---

# The audit before the merge

Run once, in the night of 2026-12-25 to 2026-12-26, on the revisions frozen that day. Both waves went at once, on the owner's word: six agents, one an angle, then three fresh ones to refute what they had found. No repair landed before its written verdict, and each one that changes what a program does carries a test that failed on the code before.

## What came out

55 findings once the ones two angles shared are counted once:

- **38 repaired**, some in part, in 28 repositories: 10 lost or overwrote data in the sync (Neverest, the phone, io-imap), 11 were changes since the last releases nobody had decided or written down, the rest were holes a server, a member of a shared collection or a sender could use, and types of 0.x crates left in public APIs.
- **4 refuted**: written rules, or a door that was not one.
- **13 left**: 7 belong to works the publication already waits for (request pacing, Gmail, Graph and Google on `PimSync`, the listing of collections, the search language, pimalaya-config 1.0.0, `PimErrorCode`), 4 are the server's, 1 is a ruling (the modes of the files), 1 waits in BUGS.md.

The worst one: a collection renamed or deleted on its server took with it, from the store, the messages moved into it and not sent yet, while the source had them expunged. The released Neverest does the same.

One repair needed another. The closings of io-imap, io-smtp and io-managesieve were bounded at 5 seconds, a deadline the phone's host refuses, and only Android's suite, run on everything put together, showed it: the refusal has a name in io-net now (`NetTimeoutRefused`). A repair in a library is not proved before the applications ran on it.

The one hole left open on purpose is Carillon's: an event a stranger puts in a watched calendar can stop every alarm, in 1.0.0 too, and the repair written for it was refuted.

## What it says of the model

io-free changed by one sentence of documentation. A small protocol and a smol host were written against it without touching it, and the same conversation gave the same bytes on the std, tokio and Java-shaped hosts. What the publication has to wait for is one layer up, in io-pim: the sync types have no room yet for what Graph and Gmail need.

Capabilities touched: none here (documentation of `Handle`).

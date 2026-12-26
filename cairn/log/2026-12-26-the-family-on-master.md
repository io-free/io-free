---
cairn: log
change: family-migration
landed: 2026-12-26
---

# The family on master

On the owner's word, `coroutine-v2` was squashed into `master` in 26 repositories, 19 libraries and 7 applications (Himalaya, Cardamum, Calendula, Ortie, Neverest, Carillon, Android): one signed commit each, holding the branch's content with the family pinned on its `master` branches. io-net-std, io-pim and io-pim-backends, which live on `master`, moved their pins alone.

What differs from step 2 of the migration's tasks:

- **No release.** No tag, nothing published and no version changed: 1.0.0 for the libraries and 2.0.0 for io-pimdir come with the publication. Until then io-pimdir's `semver-checks` job is red: it looks for io-free on crates.io, where it is not, and stops before comparing anything. A 2.0.0 alone would not turn it green.
- **pimalaya-config merged with the others**, where it was to wait for Himalaya's release: nothing pinned its `master`.
- **io-sasl and io-pimdir joined**, migrated on 2026-12-25.
- `msrv: true` is not set in the shared tests job.

The merged `coroutine-v2` branches were deleted the same day on the owner's word, io-free's old one with them, each proven to hold nothing beyond `master` first. stream, io-proxy and linux keep theirs, whose work is found nowhere else.

Two things still point at what is gone. comodoro, mml, sirup, unfog and linux name the branch in their manifests: their locks resolve on a machine that already holds the commits, and they move to `master` when they are taken up. server pins commits that no branch holds any more: cargo still fetches them by hash, a Nix build finds them only in a cache that already has them, so its pins move before it is built anywhere new.

Capabilities touched: none.

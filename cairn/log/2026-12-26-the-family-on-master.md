---
cairn: log
change: family-migration
landed: 2026-12-26
---

# The family on master

On the owner's word, `coroutine-v2` was squashed into `master` in 26 repositories, 19 libraries and 7 applications (Himalaya, Cardamum, Calendula, Ortie, Neverest, Carillon, Android): one signed commit each, holding the branch's content with the family pinned on its `master` branches. io-net-std, io-pim and io-pim-backends, which live on `master`, moved their pins alone.

What differs from step 2 of the migration's tasks:

- **No release.** No tag, nothing published and no version changed: 1.0.0 for the libraries and 2.0.0 for io-pimdir come with the publication. Until then io-pimdir's `semver-checks` job is red, its API breaking under the number 1.0.0.
- **pimalaya-config merged with the others**, where it was to wait for Himalaya's release: nothing pinned its `master`.
- **io-sasl and io-pimdir joined**, migrated on 2026-12-25.
- `msrv: true` is not set in the shared tests job.

Every `coroutine-v2` branch stays: comodoro, mml, sirup, unfog and linux pin them, and server pins commits found nowhere else.

Capabilities touched: none.

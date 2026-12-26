---
cairn: log
landed: 2026-12-26
---

# An organisation of its own

The owner created the GitHub organisation `io-free`, and the base of the family moved into it from `pimalaya` the same day: io-free, its domains (io-net, io-fs, io-time, io-env, io-process, io-random, io-notify), their hosts (io-net-std, io-fs-std, io-time-std, io-env-std, io-process-std, io-random-std, io-notify-rust, io-notify-dbus) and the four protocols that know nothing of Pimalaya (io-http, io-socks, io-sasl, io-oauth). Settings, branches, tags, stars, issues and pull requests were compared before and after each transfer: nothing was lost.

The mail, contact, calendar and store libraries stay in `pimalaya`: most of them bind io-pim, and nine run live tests on that organisation's accounts. ical, vcard, mime and the codecs, which do no I/O, stay there too.

What the move changed:

- **Addresses.** The manifests, locks, links and allowed sources of the family name the new organisation. GitHub redirects the old addresses for git, cargo and Nix, tried with empty caches, as long as no repository of the same name is created in `pimalaya`. comodoro, mml, sirup, unfog, linux and server still name them.
- **Shared workflows.** They stay in pimalaya/nix. `secrets: inherit` does not cross organisations, so `CACHIX_AUTH_TOKEN` became optional in the tests and audit workflows: from `io-free`, the jobs read the binary cache and push nothing to it.
- **Coverage.** Codecov refuses the uploads until `io-free` holds its own `CODECOV_TOKEN`. The job stays green, the badges stop moving.

A new crate of the base is created in `io-free`.

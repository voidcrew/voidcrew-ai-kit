---
name: core overview
description: Top-level non-module systems — defines, helpers, controllers, datums, machinery, mapping
type: core-overview
status: stable
category: core
related: [world/overview, edits/overview]
last-touched: 2026-09-21
---

# Core — overview

`core/` covers the folders directly under `voidcrew/` that are not a feature module (`voidcrew/modules/`) and not an override of base /tg/ code (`voidcrew/edits/`). This is the infrastructure layer that modules build on. Most new features still land as modules. Core holds the shared vocabulary, a few cross-cutting subsystems, the planet generation datums, and the ship-template bootstrap.

## Pages

- [[core/defines-and-helpers]] — `voidcrew/_DEFINES/` and `voidcrew/_HELPERS/`
- [[core/controllers]] — `voidcrew/controllers/subsystem/` (subsystems with no owning module)
- [[core/datums]] — `voidcrew/datums/` (planet mapgen, ruin templates, map zones, weather)
- [[core/machinery]] — `voidcrew/machinery/` (small machine subtypes with no owning module)
- [[core/mapping]] — `voidcrew/mapping/` (`SSmapping` overrides, ship templates, docking port, ship areas and crew)

## Where the other top-level folders are documented

- `voidcrew/modules/` — one doc per module under `modules/`.
- `voidcrew/edits/` — see [[edits/overview]].
- `voidcrew/_maps/`, `area/`, `gamemodes/`, `objects/`, `turfs/` — see [[world/overview]].
- `voidcrew/GUIDES/mapping.md` is the in-repo mapping guide. `_strings/` holds the star-name list. `icons/` and `sound/` are assets with no doc of their own.

## Status

- All five core folders saw commits in September 2026. Most of the change landed in the large squash of 2026-09-07 (#123), then in bug-fix PRs through 2026-09-21. See each page for details.
- Last meaningful change: 2026-09-21

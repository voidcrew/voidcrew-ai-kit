---
name: edits overview
description: How voidcrew/edits/ works. Overrides of upstream /tg/ types, how they chain, and which doc covers which file
type: edits-overview
status: wip
category: edits
related: [edits/misc, edits/subsystem, edits/mobs, edits/machinery, edits/objects, edits/surgery, edits/_onclick, modules/unit_tests]
last-touched: 2026-09-20
---

# Edits — overview

`voidcrew/edits/` holds Voidcrew's changes to **upstream /tg/station types**. `voidcrew/modules/` holds net-new features. The split matters because:

- **Merge risk.** Edits are the part of the fork that fights upstream. Every /tg/ merge can break a file here.
- **Reviewability.** Keeping overrides in one place shows what diverges from /tg/.
- **Upstreaming.** A generic fix here can be lifted out and sent back to /tg/.

In practice the line is blurry. Several files here are mostly new code that happens to hook an upstream type (the ship join menu, the hyperspace overboard handler, the roundstart fleet).

## How an override works

- A file here re-opens an upstream type path (for example `/obj/machinery/on_exit_area()`) and redefines a var or proc.
- DM chains duplicate definitions. The later include wins. Inside it, `..()` calls the earlier definition, which is usually the upstream body. A redefinition without `..()` makes the upstream body dead code. `turf.dm` (ChangeTurf) and `subsystem/dynamic.dm` rely on this on purpose.
- Many edits need a hook that upstream does not have. The pattern is a tiny change in the upstream file, marked `// VOIDCREW EDIT` or `// VOIDCREW EDIT ADDITION`, that adds or calls a proc. The real logic then lives here. Examples:
  - `is_signal_visible()` in `code/datums/components/gps.dm`, overridden by `gps.dm`.
  - The `voidcrew_dump_in_space()` call in `code/game/turfs/open/space/transit.dm`, implemented in `hyperspace_overboard.dm`.
  - The `restore_plumbing_after_aborted_move()` call in `code/modules/shuttle/mobile_port/shuttle_move.dm`, implemented in `machinery/plumbing_shuttle_move.dm`.
- Not all divergence lives here. About 190 files under `code/` carry in-place `VOIDCREW EDIT` markers. Search for that string before assuming an upstream file is vanilla.

## Inclusion

Every `.dm` file in `voidcrew/edits/` must be `#include`d in `tgstation.dme`, or it silently does nothing. On master (2026-09-22) all 43 files are included. None are orphaned.

## Docs by folder

- [[edits/misc]] — loose files at the root of `voidcrew/edits/`: config, jobs, lighting, ChangeTurf, ship access, hyperspace overboard, shared planet air, GPS, silicon crew
- [[edits/_onclick]] — HUD action scaling and bare-hand clicks at range
- [[edits/machinery]] — cameras, crew monitor, AI scoping, SMES and RTG power, plumbing on moving ships, materials market
- [[edits/mobs]] — latejoin ship menu and spawn pipeline, ghost respawn button, plasmaman spare tank
- [[edits/objects]] — planetary tendrils, extinguisher, container bans, movable fixtures
- [[edits/subsystem]] — dynamic (no antagonists), economy, jobs, roundstart fleet, station goals, tutorials
- [[edits/surgery]] — natural decapitation, leg organ surgery, self-surgery

## Removed folders

- `edits/antagonist/` (traitor weakpoint objective) and `edits/programs/` (shipping app on NTNet) were deleted on 2026-09-07. Upstream dropped the weakpoint objective, and Voidcrew assigns no antagonists anyway.
- The May 2026 docs described `edits/subsystem/weather.dm` and `edits/subsystem/mapping.dm`. Neither file exists on master. They only exist on side branches.

## Tests

Many edits have unit tests, for example `voidcrew_ship_access`, `voidcrew_camera_scope`, `voidcrew_silicon_ship_systems`, `voidcrew_ship_silicons`, `voidcrew_plumbing_shuttle_move`, `voidcrew_cyberware_surgical_reach` and `voidcrew_planet_shared_air`. See [[modules/unit_tests]].

---
name: world/maps
description: Where Voidcrew's map files live. Ship hulls, ship modules and ruins under _maps/voidcrew/; outposts, the colosseum and a debug planet under voidcrew/_maps/; preload planet maps under _maps/map_files/voidcrew/
type: world
status: wip
category: world
related: [core/mapping, core/datums, modules/ship_upgrades, modules/trade, modules/player_outposts, modules/colosseum, world/turfs, world/areas]
last-touched: 2026-09-21
---

# world / maps

> A map of the map files: which folder holds which `.dmm`, what loads it, and what CI checks about it.

## Overview

Voidcrew map files live in three places. Most content is in `_maps/voidcrew/` at the repo root, which holds ship hulls, ship upgrade modules and ruins. Runtime-loaded sites (trader outposts, the outpost hangar, player outpost shells, the Grand Colosseum) are in `voidcrew/_maps/map_files/`. A few old full-level planet maps sit in `_maps/map_files/voidcrew/`.

There is no station map. The round runs on the defaulted `/datum/map_config` with no roundstart space levels ([[edits/misc]], `map_config.dm`), and everything else is loaded on demand.

## How it works

**`_maps/voidcrew/ships/`** — hull maps (63 files)

- Each hull template (`voidcrew/mapping/shuttles/<id>.dm`) has `prefix = "_maps/voidcrew/ships/"` and `port_id = "ship"`, so the map path is `ship_<suffix>.dmm`.
- Modular hulls have one map per theme. A `/datum/ship_theme` sets `template_suffix` (for example `delta_a` to `delta_d`), and `SSshuttle.create_ship()` rewrites the template's `mappath` when a theme is chosen. Delta, goon, kilo and nano_phalanx have four theme maps (`_a` to `_d`); scarab and squab have three. Some older hulls use named variants instead (`nanobead_dark`, `pill_black`, `boyardee_b`).
- Non-modular hulls (bogatyr, box, meta, metis, pirate and syndicate ships, and others) have one map each.
- `trader.dmm` is a legacy NPC map with no template. CI allowlists it for a later audit.

**`_maps/voidcrew/ship_modules/<hull>/`** — upgrade slot modules (338 files)

- One folder per modular hull: delta, goon, kilo, nanobead, phalanx, pill, scarab, squab, test_modular.
- `voidcrew/modules/ship_upgrades/ship_upgrades.toml` sets `directory = "_maps/voidcrew/ship_modules/"` and lists which module maps belong to which room. Module maps are loaded onto the hull's slot markers when the ship is created. Theme variants usually use a suffix (`goon_cockpit_command_syndicate.dmm`).

**`_maps/voidcrew/RandomRuins/<Theme>Ruins/`** — ruin maps (275 files)

- Folders: AnywhereRuins (2), BeachRuins (6), IceRuins (32), JungleRuins (23), LavaRuins (41), ReebeRuins (4), SpaceRuins (116), WastelandRuins (51).
- Each is registered by a `/datum/map_template/ruin/...` in `voidcrew/datums/ruins/` whose `prefix` points at its folder ([[core/datums]]).

**`_maps/voidcrew/shuttles/`**

- `cargo_shuttle.dmm`, the per-ship cargo ferry ([[modules/cargo]]).

**`voidcrew/_maps/map_files/`** — runtime-loaded sites

- `outposts/trader_outpost_general.dmm`, `trader_outpost_outfitter.dmm`, `trader_outpost_black_market.dmm` — trader outpost interiors, one per zone variant (`voidcrew/modules/trade/outpost.dm`).
- `outposts/outpost_hangar.dmm` — the hangar ships dock into (`voidcrew/modules/trade/outpost_hangar.dm`).
- `outposts/player_outpost_shell_small.dmm`, `_medium.dmm`, `_nothing.dmm` — player outpost shells (`voidcrew/modules/player_outposts/outpost_shells.dm`).
- `events/grand_colosseum_main.dmm` — the colosseum (`voidcrew/modules/colosseum/colosseum_site.dm`).
- `planets/backup/debug.dmm` — not referenced by any code.

**`_maps/map_files/voidcrew/`** — preload planets

- `lava.dmm`, `ice.dmm`, `jungle.dmm`, `beach.dmm`, `wasteland.dmm`. `SSmapping.loadWorld()` loads them only when the matching `*_planet_count` var in `voidcrew/mapping/_mapping.dm` is above zero. All counts are 0; planets are generated on demand instead.

**CI checks**

- `.github/workflows/ci_suite.yml` runs `tools/ci/check_ship_assets.py`, which rejects hull maps, module maps and baked preview images that no template, theme or module references. It also runs `tools/ci/check_ship_research_servers.py` against ship maps. Then it compiles with `-DALL_MAPS`.

## Key files

- `_maps/voidcrew/ships/ship_<suffix>.dmm` — hull maps
- `_maps/voidcrew/ship_modules/<hull>/<module>.dmm` — upgrade slot modules
- `_maps/voidcrew/RandomRuins/<Theme>Ruins/<ruin>.dmm` — ruins
- `_maps/voidcrew/shuttles/cargo_shuttle.dmm` — cargo ferry
- `voidcrew/_maps/map_files/outposts/` — trader outposts, hangar, player outpost shells
- `voidcrew/_maps/map_files/events/grand_colosseum_main.dmm` — colosseum
- `_maps/map_files/voidcrew/` — optional preload planet maps
- `voidcrew/modules/ship_upgrades/ship_upgrades.toml` — module map registry
- `voidcrew/GUIDES/mapping.md`, `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`, `voidcrew/modules/ship_upgrades/TECHNICAL_GUIDE.md` — mapper guides
- `tools/ci/check_ship_assets.py` — orphaned ship map check

## Related systems

- [[core/mapping]] — hull templates, ship areas and the path rule `ship_<suffix>.dmm`; also the Ship Workshop workflow.
- [[modules/ship_upgrades]] — themes and modules that pick hull and module maps.
- [[core/datums]] — ruin templates and the planet generator that places ruins.
- [[modules/trade]], [[modules/player_outposts]], [[modules/colosseum]] — the sites loaded from `voidcrew/_maps/`.
- [[world/areas]] — area types used by these maps.
- [[world/turfs]] — Voidcrew turf types placed in these maps.

## Status & known issues

- Status: wip. Ship maps changed almost daily in mid September 2026 (Squab hull removed 2026-09-21).
- [ ] `voidcrew/_maps/map_files/planets/backup/debug.dmm` is unreferenced. Delete or document.
- [ ] `_maps/voidcrew/ships/trader.dmm` has no template. CI keeps it as a legacy map. TODO: needs human input on whether any NPC ship should use it.
- [ ] The five preload planet maps in `_maps/map_files/voidcrew/` only load if a `*_planet_count` is raised. They date from 2024. TODO: needs human input on whether they are still valid.
- Last meaningful change: 2026-09-21

## Ideas / future work

- Move the runtime site maps into `_maps/voidcrew/` so all Voidcrew maps share one root.

---
name: core/mapping
description: World bootstrap and ship registration — `SSmapping` overrides (z-level ceiling, ruin pools, planet zone bands), the voidcrew ship template and docking port, river carving, and the per-ship template, area and crew files.
type: core
status: wip
category: core
related: [core/datums, core/controllers, core/defines-and-helpers, world/maps, world/areas, modules/overmap, modules/shuttle, modules/ship_upgrades]
last-touched: 2026-09-21
---

# core / mapping

> The layer between map files and the running game. It rewires `SSmapping` for a world with no station, guards how many z-levels the round may mint, sorts ruin templates into pools, declares every flyable hull, and defines the docking port every player ship uses.

## Overview

`voidcrew/mapping/` mixes subsystem overrides, helper procs and per-ship registration files. At boot it registers ship templates and ruin pools and skips the station parts of tg's world load. During a round it answers "may we make another z-level?" for every site that wants map space, and its docking port keeps ship z-levels flagged as station levels.

Planets are no longer built here at boot. Every planet in a live round is a dynamic site that [[modules/overmap]] builds on first visit: one surface z-level region, 123x123, packed four to a z-level on the map-slot lattice. The old boot-time planet path is still in `_mapping.dm` but every planet count is 0, so it never runs.

If something happens to a ship between "the .dmm exists on disk" and "crew walk around inside it", it passes through this folder or through [[modules/ship_upgrades]].

## How it works

**`SSmapping` overrides (`_mapping.dm`)**

- `Initialize()` calls `load_ship_templates()` and then the parent. `load_ship_templates()` fills `ship_purchase_list` with `"<name> (<cost>)"` keys. Nothing reads that list any more (see known issues).
- `loadWorld()` replaces tg's station load. It creates the default z-levels, then loops over the preloaded planet counts (`lava_planet_count` and friends). All five counts are 0. If one were raised, each planet would load a surface and cave pair from `_maps/map_files/voidcrew/<type>.dmm` and be recorded in `planets` with a zone band. That setting replaces the dynamic supply for that type.
- `next_planet_zone_band()` deals green, yellow and red from a reshuffled pool, so each pass gets one planet per band. `get_planet_zone_band_for_turf()` answers from the planetoid area's `zone_band` first, which is correct on packed levels. `get_planet_zone_band_for_z()` only covers preloaded planets.
- z-level ceiling. BYOND never frees a z-level, so the round has a budget. `effective_z_ceiling()` reads `max_z_levels` and lowers it as player count rises (`max_z_levels_pop_scale_start`, `_per`, `_pop_floor`, defined in `voidcrew/edits/config.dm`). Code must ask `at_z_level_ceiling()` before minting a level. The map-slot allocator and tg's turf reservation fallback both do, and a refusal means "wait and retry", not failure. `z_headroom(n)` is the multi-level check. `report_z_mint()` logs every mint with its reason and warns admins if something minted past the ceiling. `reservation_can_ever_fit()` stops callers asking for a reservation larger than any z-level can hold.
- `preloadRuinTemplates()` sorts ruin datums into `space_`, `lava_`, `ice_`, `jungle_`, `beach_`, `wasteland_` and `yellow_ruins_templates` (reebe ruins go to the yellow list), and also fills tg's `themed_ruins` by `ruin_type`. Planet ruin seeding reads `themed_ruins`. `SSovermap.get_ruin_list()` reads the per-climate lists.
- `setup_ruins()` registers the lavaland planetary air mix and seeds ruins only for preloaded planets. `setup_rivers()` does the same for rivers. Both are no-ops while every planet count is 0.
- `run_map_terrain_generation()` runs area terrain generation for every area.
- `setup_map_transitions()` and `generate_station_area_list()` are stubbed out. `get_station_center()` returns the overmap centre.

**Ship templates (`shuttles/`)**

- `shuttles/_shuttle.dm` defines `/datum/map_template/shuttle/voidcrew`, the base for every hull. `prefix = "_maps/voidcrew/ships/"` and `port_id = "ship"`, so tg builds the map path as `_maps/voidcrew/ships/ship_<suffix>.dmm`. Useful vars: `short_name`, `catalog_desc`, `part_requirements` (class to count; filled with zeros for missing classes in `New()`), `job_slots`, `has_upgrade_slots`, `upgrade_slot_ids`, `available_themes`, `player_hidden` and `force_purchasable`.
- `dispatch()` rebuilds every powernet on the ship after all modules have loaded. Modules load asynchronously, so their cables can miss the template's own powernet pass.
- `assemble_job_slots()` takes jobs from the template, or from the default theme when the template has none. `assemble_job_slots_from_list()` turns slot dicts into `/datum/job` instances. It finds the captain-tier slot by the `officer` flag rather than list position, validates each entry, and supports `role = "ai"` and `"cyborg"` slots for silicon crew.
- 44 hull files: 37 in `shuttles/`, four in `shuttles/nanotrasen/` (`bead`, `phalanx`, `squab`, `thunderbird`) and three in `shuttles/syndicate/` (`blackbeard`, `geneva`, `hyena`). Each declares its template, its `/obj/docking_port/mobile/voidcrew/<id>` subtype, and usually its hull areas.
- Only modular hulls go on the player shelf: Delta, Goon, Kilo, NanoBead, Phalanx, Scarab and Squab. The Pills are curated back in with `force_purchasable`. `test_modular` is `player_hidden`. The other fixed hulls stay registered for roundstart, NPC and admin spawns. The shelf rules and the catalog live in `code/modules/ship_purchase/ship_catalog_ui.dm` (`is_player_purchasable_ship()`, `is_roundstart_eligible_hull()`). Modular base hulls have empty `part_requirements`, so they are free; themes and modules carry their own part costs.
- `nt_patrol.dm` is the customs corvette that drug smuggling missions dispatch.

**Workshop-generated ship files**

- `ship_areas/<id>.dm` — hull area subtypes for ships made in Ship Workshop.
- `ship_crew/<id>.dm` — custom crew outfits (`/datum/outfit/job/workshop_<id>_job_<n>`), edited through the Workshop crew editor.
- `ship_projects/<id>.ship.json`, `.areas.json`, `.crew.json` — editor metadata. The game never reads these. They let the editor resume authoring.
- NanoBead and Squab are the two ships built this way so far.

**Docking port (`docking_port/_docking_port.dm`)**

- `/obj/docking_port/mobile/voidcrew` is the port every player ship uses. It tracks `current_ship` (the overmap object, set after Initialize), `spawn_points` (cryopods), `cryo_console`, and `z_levels_above`/`z_levels_below` (0 on every current hull).
- Station-level bookkeeping. Every ship z-level is flagged `ZTRAIT_STATION` so upstream "on station" checks work aboard ships. `link_to_z_level()` and `unlink_from_z_level()` refcount that flag in `GLOB.ship_z_level_links`. Only levels a ship flagged can be unflagged, and `COMSIG_GLOB_Z_SHIP_PROBE` asks other ships before the flag comes off. `reconcile_ship_station_levels()` rebuilds the counts from live ports if they drift.
- Map regions. `map_region_for_turf()`, `map_region_rect()` and `map_regions_match()` answer "which site owns this turf" for both turf reservations and map-slot footprints. On a packed z-level, same z no longer means same place. `site_ship_occupancy()` and `turf_has_ship_presence()` give per-site hull counts.
- Move safety. `initiate_docking()` has a reentrancy lock (`move_in_flight()`). `reconcile_hull_before_move()` repairs split areas, missing shuttle skipovers and engine mounts before a move so no hull tiles get left behind. `postregister()` and `check()` keep a ship in open flight in a steady "called, no destination" state. `release_assigned_transit()` frees a transit reservation properly.
- Stationary ports gain `reserve_home_x/y/z`, and their `Destroy()` clears stale `previous`/`destination` refs on mobile ports. The berth helpers that use these live in `voidcrew/_HELPERS/docking.dm` (see [[core/defines-and-helpers]]).

**Other files**

- `areas.dm` — `/area/shuttle/voidcrew`, the base for ship interiors. `connect_to_shuttle()` binds `shuttle_port` and clears it when the port is deleted.
- `rivers.dm` — `spawn_planet_rivers()` and `/turf/proc/SpreadAcrossPlanet()`. Both accept a `bounds` rect so a river cannot spread into a neighbour's slot. `place_river_turf()` does a real `ChangeTurf()` once lighting is initialized, to avoid leaking light sources on mid-round planets. Planet river settings come from `voidcrew/datums/mapgen/planet_rivers.dm` through `generate_planet_rivers()`.
- `spawners/nanites.dm` — `/obj/effect/spawner/random/techstorage/nanite`, a random nanite circuit-board spawner.

## Mapper-facing conventions

- Ships: use Ship Workshop in the Voidcrew StrongDMM fork. Setup and the file map are in `voidcrew/GUIDES/mapping.md`, `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md` and `voidcrew/modules/ship_upgrades/TECHNICAL_GUIDE.md`. Workshop writes the hull map, the template in `voidcrew/mapping/shuttles/<id>.dm`, themes and modules in `voidcrew/modules/ship_upgrades/ships/<id>.dm`, and the area, crew and JSON files above. Commit them together with the `tgstation.dme` includes.
- Hand-written hull: put `ship_<suffix>.dmm` in `_maps/voidcrew/ships/` and add a `/datum/map_template/shuttle/voidcrew/<id>` subtype with a matching `suffix`.
- Themes are `/datum/ship_theme` subtypes with `for_ship` and `template_suffix`. Each theme loads its own `ship_<template_suffix>.dmm`. Modules are `/datum/ship_upgrade_module` subtypes with `for_ship`, `slot`, `for_theme` and a `map_file` under `_maps/voidcrew/ship_modules/<hull>/`.
- To appear on the shelf a hull needs `has_upgrade_slots` plus slots or themes, or `force_purchasable`. Only hulls with upgrade slots can be rolled into the roundstart fleet.
- Each hull needs a `/obj/docking_port/mobile/voidcrew/<id>` subtype with `area_type`, `port_direction` and `preferred_direction`. The Goon template notes that `preferred_direction` must match the facing `adjust_reserve_dock_to_shuttle()` derives from the hull's shape, or the ship turns 90 degrees on every dock.
- Ship interiors must use `/area/shuttle/voidcrew` or a subtype.
- CI runs `tools/ci/check_ship_assets.py`, which rejects orphaned hull maps, module maps and preview images, and `tools/ci/check_ship_research_servers.py`, which rejects ordinary R&D servers in ship maps. Use `/obj/machinery/rnd/server/ship` or `/relay`. Regenerate ship previews after changing a modular hull or module (see MAPPER_GUIDE).
- Ruins: put the `.dmm` under `_maps/voidcrew/RandomRuins/<Theme>Ruins/` and register a `/datum/map_template/ruin/<theme>/<id>` in `voidcrew/datums/ruins/<theme>.dm`. The parent datum sets `prefix` and `ruin_type`. Planet seeding picks ruins by `ruin_type`, so a ruin with the wrong one never appears.

## Key files

- `voidcrew/mapping/_mapping.dm` — `SSmapping` overrides: z-level ceiling, planet zone bands, ruin pools, world load stubs
- `voidcrew/mapping/shuttles/_shuttle.dm` — `/datum/map_template/shuttle/voidcrew` and `assemble_job_slots_from_list()`
- `voidcrew/mapping/shuttles/`, `shuttles/nanotrasen/`, `shuttles/syndicate/` — 44 hull registrations
- `voidcrew/mapping/docking_port/_docking_port.dm` — `/obj/docking_port/mobile/voidcrew`, map region procs, station-level refcount
- `voidcrew/mapping/areas.dm` — `/area/shuttle/voidcrew`
- `voidcrew/mapping/rivers.dm` — river carving with bounds
- `voidcrew/mapping/ship_areas/`, `ship_crew/`, `ship_projects/` — Workshop-generated areas, outfits and editor metadata
- `voidcrew/mapping/spawners/nanites.dm` — nanite board spawner
- `code/modules/ship_purchase/ship_catalog_ui.dm` — ship catalog and shelf rules (outside this folder, but the consumer of the templates)

## Related systems

- [[modules/overmap]] — builds dynamic planets and sites, claims map-slot footprints, and asks `SSmapping` for z-level headroom.
- [[modules/ship_upgrades]] — owns themes, modules, the upgrade selector and ship previews that sit on top of these templates.
- [[core/datums]] — supplies planet definitions, biomes, ruin datums, `/datum/map_footprint` and the river and ruin settings called from here.
- [[core/defines-and-helpers]] — `PLANET_MIN_SIZE`, `RESERVE_DOCK_*`, `ZTRAIT_*_RUINS`, `COMSIG_GLOB_Z_SHIP_PROBE`, and the berth helpers the docking port relies on.
- [[core/controllers]] — `SSplanet_mobs` manages fauna on the planets whose ruins and rivers are seeded through here.
- [[modules/shuttle]] — helm, engines and construction all act on `/obj/docking_port/mobile/voidcrew`.
- [[world/maps]] — the ship, module and ruin `.dmm` files these templates point at.
- [[world/areas]] — `/area/shuttle/voidcrew` is the base for every ship interior area.

## Status & known issues

- Status: wip. The bootstrap is settled, but z-level budgeting and map packing changed through September 2026 and new hulls keep landing.
- [ ] `ship_purchase_list` is built in `load_ship_templates()` but nothing reads it. The catalog uses `SSmapping.shuttle_templates` instead. It also reads `part_requirements` through `initial()` on a type path, which cannot read list vars in DM, so every entry would say "Free" if anything used it.
- [ ] The preloaded planet path (`loadWorld()`, `setup_ruins()`, `setup_rivers()`, `get_planet_zone_band_for_z()`) is dormant while every `*_planet_count` is 0. TODO: needs human input on whether to keep it or remove it.
- [ ] `preloadRuinTemplates()` only applies `spaceruinblacklist.txt`, and still carries the TODO about `config.minetype` and `blacklist_file`. The comment in `voidcrew/datums/ruins/jungle.dm` points at a jungle blacklist file that does not exist.
- [ ] Planet ruin budgets still reuse `CONFIG_GET(number/lavaland_budget)` scaled by a per-planet multiplier, and `OREGEN_PRESET_LAVALAND` for ore (see `voidcrew/datums/mapgen/planet_settings.dm`).
- [ ] `recalculate_shuttle_areas()` in the docking port carries `TODO - UPSTREAM - RECALCULATE BOUNDS`.
- Last meaningful change: 2026-09-21

## Ideas / future work

- Generate `ship_purchase_list` keys from a structured tuple instead of a stringified `"<name> (<cost>)"` so the store UI can render cost components separately. (The catalog no longer uses this list, so the idea now applies to the catalog code, or the list can go.)
- Per-climate ruin/mineral budgets in config. (Per-planet budget multipliers now exist in the planet ruin settings datum.)
- Move `spawners/nanites.dm` into [[modules/nanites]] proper.

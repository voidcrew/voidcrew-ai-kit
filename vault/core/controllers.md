---
name: core/controllers
description: Voidcrew subsystems with no owning module. Planet fauna manager, idle simple-animal wakeup, and a periodic instance census.
type: core
status: stable
category: core
related: [core/mapping, core/datums, core/defines-and-helpers, modules/overmap, modules/mob]
last-touched: 2026-09-19
---

# core / controllers

> Cross-cutting subsystems that don't belong to one feature module. Today that is three: the planet fauna manager, a replacement for upstream's deleted idle-NPC wakeup pool, and a memory-diagnostic instance census.

## Overview

`voidcrew/controllers/subsystem/` holds `SUBSYSTEM_DEF(...)` blocks that have no owning module. Most voidcrew subsystems live next to their feature instead:

- `SSovermap` and `SSovermap_zones` in `modules/overmap/`
- `SSnpc_ships` and `SSbounty` in `modules/npc_ships/`
- `SSmissions` in `modules/missions/`
- `SSnanites` in `modules/nanites/`
- `SSdynamic_events` in `modules/dynamic_events/`
- `SSship_repairs` in `modules/shuttle/construction/`
- `SSautotranslate` in `modules/autotranslate/`
- `SScolosseum_dryrun` in `modules/colosseum/`

Overrides of upstream subsystems live elsewhere again: `SSmapping` in `voidcrew/mapping/_mapping.dm` (see [[core/mapping]]) and the ticker, economy, jobs and weather overrides under `voidcrew/edits/subsystem/` (see [[edits/subsystem]]).

This folder has three inhabitants: `SSplanet_mobs`, `SSidlenpcpool` and `SSinstance_census`.

## How it works

Subsystems follow the standard /tg/ pattern: `SUBSYSTEM_DEF(name)`, set `wait` / `flags` / `priority`, override `fire()`. Voidcrew init-order and fire-priority constants live in `voidcrew/_DEFINES/subsystems.dm` (see [[core/defines-and-helpers]]). The current /tg/ master controller orders init by dependency graph, so `init_order` values are largely cosmetic. Two of the three subsystems here are `SS_NO_INIT`.

### `SSplanet_mobs` (`planet_mobs.dm`)

Ties ordinary planet fauna to player presence, so an unvisited planet costs nothing.

- `wait = 10 SECONDS`, `SS_BACKGROUND | SS_POST_FIRE_TIMING | SS_NO_INIT`, `priority = FIRE_PRIORITY_PLANET_MOBS` (15). Runs in game and post-game.
- One `/datum/planet_mob_tracker` per loaded planet, keyed by a planet key (the overmap planet object's `REF()`). A tracker holds the planet's z, its `/datum/map_footprint` rectangle, its zone band, its own mob cap, and a map of candidate spawn turf to rolled mob type.
- Planets are packed up to four per z-level (see [[core/datums]]), so `z_to_planets` maps each z to a list of trackers. `tracker_for_turf()` resolves by footprint containment, not by z alone.
- `register_planet(key, z, footprint, zone_band)` is called by `build_planet()` in [[modules/overmap]] before terrain population. `unregister_planet(key)` is called when the planet unloads. Mobs are not deleted on unregister; clearing the slot does that.
- During population, `/datum/map_generator/planet_generator/populate_terrain()` calls `register_spawn_turf(turf, mob_type)` instead of spawning. The rolled type is stored so zone-band upgrades to the biome's `dangerous_mob_spawn_list` survive. If no tracker owns the turf, the call returns FALSE and the generator spawns the mob directly (asteroid fields take this path).
- `fire()` checks each tracker for players. `check_players()` uses `SSmobs.clients_by_zlevel` as a cheap reject, and only runs per-client rectangle tests on shared levels.
- On arrival, `spawn_for_tracker()` spawns up to the tracker's cap. Caps are per planet: `per_planet_mob_cap = 15`, scaled x1.2 in yellow (18) and x1.5 in red (22) by `mob_cap_for_band()`. A galaxy-wide `global_mob_cap = 150` still applies. Candidates inside a ship area, on dense turfs, or within `PLANET_DOCK_HOSTILE_CLEARANCE` (10) tiles of a docked hull are skipped.
- When players leave, a `despawn_grace_period = 3 MINUTES` timer starts. `despawn_planet_mobs()` then qdels living and dead mobs inside the footprint, and returns the planet's whole spawn budget to the global pool.
- `can_despawn()` refuses anything with a ckey or mind, anything inside another object, anything in a ship or outpost area (`/area/shuttle`, trader outpost, outpost hangar, player outpost), megafauna, mission field mobs (`TRAIT_MISSION_FIELD_MOB`), and any carrier holding a player body (for example a Legion).
- Structure spawners and megafauna are never managed here. `get_filtered_mob_list()` strips them from a biome's `mob_spawn_list` for the legacy fallback path. Their placement is budgeted at generation time instead (see [[core/datums]]).

### `SSidlenpcpool` (`idle_npc_wakeup.dm`)

Wakes hostile simple animals out of `AI_IDLE`. Upstream deleted this subsystem when it moved idle handling onto basic-mob AI controllers. Voidcrew still maps many simple animals (wasteland hermits, for example), and without it they went idle on their first tick and never woke.

- `wait = 2 SECONDS`, `SS_POST_FIRE_TIMING | SS_BACKGROUND | SS_NO_INIT`, `priority = FIRE_PRIORITY_IDLE_NPC`.
- Each run copies `GLOB.simple_animals[AI_IDLE]` and calls `consider_wakeup()` on each mob.
- `/mob/living/simple_animal/hostile/consider_wakeup()` returns early unless a client is on the mob's own patch of the world. On shared (packed) levels, `rebuild_client_pools()` partitions clients by footprint once per run, and `clients_near_turf()` answers per tenant. If a client is within `max(vision_range, MAX_SIMPLEMOB_WAKEUP_RANGE)` and `FindTarget()` succeeds, the mob returns to `AI_ON`.
- Only the wakeup half is restored. Idle wandering is deliberately not.
- An edit in `code/modules/mob/living/simple_animal/simple_animal.dm` removes a deleted mob from `SSidlenpcpool.currentrun`.

### `SSinstance_census` (`instance_census.dm`)

A diagnostic for memory growth. It counts atoms by type so growth between two points in a round can be attributed.

- `wait = 30 MINUTES`, `SS_BACKGROUND`, runs from the lobby onward.
- `Initialize()` schedules a baseline census three minutes after the game reaches pregame. The baseline also counts every datum, which blocks the world briefly.
- Each fire walks `world` with `CHECK_TICK` and appends one JSON line to `instance_census.ndjson` in the round's log directory. Set `include_datums_next_fire` via VV to add a datum pass to the next snapshot.
- `tools/instance_census/` holds the diff script and soak harnesses that read this output.

## Key files

- `voidcrew/controllers/subsystem/planet_mobs.dm` — `SSplanet_mobs` and `/datum/planet_mob_tracker`
- `voidcrew/controllers/subsystem/idle_npc_wakeup.dm` — `SSidlenpcpool` and `consider_wakeup()`
- `voidcrew/controllers/subsystem/instance_census.dm` — `SSinstance_census`
- `voidcrew/_DEFINES/subsystems.dm` — `INIT_ORDER_PLANET_MOBS` (-16), `FIRE_PRIORITY_PLANET_MOBS` (15)
- `voidcrew/datums/map_footprint.dm` — footprint geometry both subsystems use (`contains_turf()`, `footprint_holds_any_client()`)
- `tools/instance_census/` — census diff script and soak harnesses
- `code/modules/unit_tests/voidcrew_planet_cleanup.dm`, `voidcrew_legion_cleanup.dm`, `voidcrew_simple_mob_ai.dm` — tests covering despawn rules and idle wakeup

## Related systems

- [[core/datums]] — `/datum/map_footprint` scopes every tracker and client pool; `/datum/biome` supplies the spawn tables; the planet generator registers spawn turfs here.
- [[core/mapping]] — `SSmapping` loads any preloaded planets and owns the biome singletons (`SSmapping.biomes`).
- [[modules/overmap]] — `build_planet()` registers each planet with `SSplanet_mobs`, and planet teardown unregisters it.
- [[modules/mob]] — supplies the fauna this layer spawns, and the simple animals `SSidlenpcpool` wakes.
- [[modules/player_outposts]] and [[modules/trade]] — their areas are exempt from fauna cleanup.
- [[modules/missions]] — mission field mobs carry `TRAIT_MISSION_FIELD_MOB` so cleanup leaves them alone.

## Status & known issues

- Status: stable
- [ ] Caps (`global_mob_cap`, `per_planet_mob_cap`, `despawn_grace_period`) are hardcoded vars on the subsystem, not config.
- [ ] If the global cap is full when a crew lands, the planet is still marked `populated` with zero spawns. It stays empty until the crew has been gone for the full grace period.
- [ ] `SSinstance_census` runs on every server with no config switch, and its baseline datum pass blocks the world briefly. TODO: needs human input on whether it should stay always-on.
- [ ] `SSidlenpcpool` restores a subsystem upstream removed. Expect merge friction on the next /tg/ pull.
- Last meaningful change: 2026-09-19

## Ideas / future work

- Move the per-planet cap into biome data so jungle planets can be denser than wasteland. (Code note: the cap is now per planet and scales by zone band, not by biome.)
- Consider a parallel "structure spawner" pass that defers `/obj/structure/spawner` placement the way fauna is deferred. (Code note: spawners are now budgeted and spaced at generation time, but are still permanent.)

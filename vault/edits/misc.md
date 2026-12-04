---
name: edits/misc (loose .dm files)
description: Loose overrides at the root of voidcrew/edits/. Config defaults and z-level ceiling, jobs and silicon crew, ChangeTurf and lighting, shared planet air, ship access, hyperspace overboard, GPS locality, prefs, keybind
type: edits
status: wip
category: edits
related: [edits/subsystem, edits/mobs, edits/machinery, modules/overmap, modules/shuttle, modules/ship_upgrades, modules/captain_management, modules/preferences, core/mapping]
last-touched: 2026-09-18
---

# edits / misc (loose .dm files)

> The single-purpose override files that sit directly in `voidcrew/edits/` rather than in a subfolder. Each targets one upstream type, config entry or subsystem seam.

## Overview

This is a grab bag. Some files are one-line default flips (`id_card.dm`). Others are large and load-bearing: `turf.dm` owns the live `ChangeTurf()`, `planetary_shared_air.dm` changes how every planet turf holds air, and `hyperspace_overboard.dm` decides where people land when they fall off a ship in flight. The per-file sections below replace the usual single "How it works" narrative.

## How it works

### `config.dm` — config defaults and the z-level ceiling

- Flips upstream flag defaults: `no_default_techweb_link = TRUE`, `forbid_station_traits = FALSE`, `enable_night_shifts = FALSE`, `allow_random_events = FALSE`, `allow_vote_transfer = TRUE`, `free_ships = FALSE`. These are code defaults only. The checked-in `config/game_options.txt` sets `FORBID_STATION_TRAITS`, and `config/voidcrew/voidcrew_config.txt` sets `FREE_SHIPS 1`.
- Adds the z-level ceiling entries. BYOND never frees a z-level, so unchecked encounter churn can exhaust the 32-bit server's memory. `max_z_levels` (24), `max_z_levels_warn_at` (20), `max_z_levels_pop_scale_start` (80 clients), `max_z_levels_pop_scale_per` (10) and `max_z_levels_pop_floor` (18). Nothing reads these directly. Callers ask `SSmapping.effective_z_ceiling()` and `z_headroom()` in `voidcrew/mapping/_mapping.dm`. At the ceiling a site is refused a slot and retries later.

### `map_config.dm` — no roundstart space levels

- Sets `/datum/map_config` `space_ruin_levels = 0` and `space_empty_levels = 0`. Upstream minted eight empty 255x255 levels at boot that this fork never used.
- `LoadConfig()` calls `..()`, then forces `planetary = FALSE` and clears `job_changes`, since jobs come from ships, not station maps.

### `jobs.dm` — ship job fields and the roundstart job pool

- Adds `/datum/job` vars: `officer` (the ship's captain job), `job_category` (a `JOB_CAT_*` for prefs), `ship_role` (`"crew"`, `"cyborg"` or `"ai"`), `ship_borg_model`, and `crew_ship_ref`.
- `/proc/build_roundstart_job_pool()` unions the job slots of every theme and module on every roundstart-eligible hull, read from `GLOB.ship_themes` and `GLOB.ship_upgrade_modules`. It avoids the ship catalog because `map_check()` runs during SSjob init, before SSmapping.
- `/datum/job/map_check()` keeps jobs in that pool, marks an officer job as `SSjob.overflow_role`, and clears `JOB_NEW_PLAYER_JOINABLE` on everything else. An empty pool falls back to `..()`.

### `ship_silicon.dm` — cyborg and AI crew roles

- `/proc/ship_job_definition_error()` validates a ship job entry: crew need a `/datum/outfit/job`; cyborgs need a borg model; AIs take no model; silicon roles take 1–128 slots and can never be officers. Shared by roster assembly and unit tests.
- `available_crew_ai_core()` finds a free `/obj/structure/ai_core/latejoin_inactive` on the hull's floor.
- Silicon roles are opt-in. `ship_roundstart_opted_in()` requires the Silicon category in ship prefs.
- `finish_ship_silicon_spawn()` enlists the silicon, binds its radio to the ship, sets the borg model and links borgs to the ship's AI (`crew_ai()` picks the AI with the fewest borgs).

### `ship_access.dm` — access rules inside hulls

- Inside a player-crewed hull (ship with no `ai_controller`) every access lock opens for anyone. The override sits on `check_access_list()` for `/obj` and `/mob`. NPC-controlled ships keep their locks until a crew claims them.
- Clientless mobs never get that waiver on doors (`/obj/machinery/door/allowed()`). Boarders, slimes and stray fauna have to break in. Bots and silicons stay on upstream rules.
- Crew-only airlocks: a captain can key a player-built hull's airlocks and windoors to the crew roster. The toggle is `set_crew_only_airlocks()` on the ship; `GLOB.crew_locked_ships` keeps the door check to one list read when nobody uses it. Firedoors stay public.
- Lockers never check access anywhere (`/obj/structure/closet/check_access_list()` returns TRUE).
- Ore silos default `ID_required = FALSE`.

### `hyperspace_overboard.dm` — falling off a ship in flight

- A ship in overmap flight sits on a transit dock in a hyperspace corridor. Upstream dumped anyone who drifted out onto an empty crosslinked level, which was a permanent softlock.
- Grace zone: a living mob within 2 tiles of a hull (`HYPERSPACE_HULL_GRACE_RANGE`) gets a `/datum/component/hyperspace_hull_grip` from `/turf/open/space/transit` instead of `shuttle_cling` (in-place edit in `code/game/turfs/open/space/transit.dm`). It is still vacuum; the grip only removes the hyperspace pull. If the hull leaves hyperspace, the holder is moved beside it.
- Jetpacks (PR #477, branch `fix/jetpack-hyperspace`, not on master yet): jetpack thrust is a drift loop at `MOVEMENT_SPACE_PRIORITY` and the `shuttle_cling` pull runs at `MOVEMENT_ABOVE_SPACE_PRIORITY`. A mob runs only one loop, so without this a jetpack did nothing once the pull had someone. While the wearer stands on hyperspace and `should_trigger()` plus the fuel check pass, `/datum/component/jetpack` (overridden `process()`) gives them `TRAIT_FREE_HYPERSPACE_MOVEMENT` from a per-jetpack source (`jetpack_trait:<ref>`), which stops the pull. Deactivation and `Destroy()` remove it. `hyperspace_free_without_jetpack()` ignores those sources, so jetpack riders still get the hull grip. The corridor edge still throws them out.
- `voidcrew_dump_in_space()` holds `TRAIT_FREE_HYPERSPACE_SOFTCORDON_MOVEMENT` for its own `forceMove()`. Without it the transit turf's `Exited()` ran a second throw-out from the landing tile, and that throw took the hull the castaway had just landed beside as their origin (shows in `shuttle.log` as two lines with one timestamp). Same PR.
- Landing: `voidcrew_dump_in_space()` is called first from upstream `dump_in_space()`. `find_overboard_landing()` tries, in order: map sites with living players, other crewed player hulls, quiet sites, quiet hulls, then the origin hull. NPC hulls are skipped. Space landings always have a handhold.
- Planet landings are a fall from orbit (`overboard_planetfall()`): a drop animation, a critical blunt wound on every limb and a 20 second knockdown.

### `turf.dm` — the live ChangeTurf and lighting teardown

- `/turf/ChangeTurf()` here is the outermost definition and does not call `..()`. The body in `code/game/turfs/change_turf.dm` is dead but kept in lockstep. Voidcrew additions:
  - Baseturf lookup asks the map footprint first (`footprint_baseturf_for_turf()`), because one z-level can host planets of different biomes.
  - `CHANGETURF_SKIP` releases the old light source before a raw swap.
  - Lighting objects follow the area gate: none in `static_lighting = FALSE` areas, except self-lit turfs in ambient-lit areas.
  - Calls `update_ambient_bleed_after_change()` from `lighting.dm`.
- Teardown helpers used by map-zone cleanup and generators: `scrub_lighting_for_teardown()`, `release_light_for_raw_swap()`, `return_to_uninitialized_space()`, `adopt_lighting_from_raw_swap()`, `release_orphan_corner_sources()`. They break light-source/corner reference cycles that leaked memory when turfs were swapped without `Destroy()`.

### `lighting.dm` — ambient bleed for base-lit areas

- Adds `/area/var/ambient_lighting`. Planet surface areas set it (`voidcrew/datums/mapgen/planet_settings.dm`) along with `static_lighting = FALSE` and a `base_lighting_alpha`.
- Turfs in such areas skip lighting objects entirely (`skips_lighting_object()`), which saves a lot of memory per planet. Self-lit turfs (lava, fallout sand) keep theirs.
- Boundary turfs emit a dim light (`AMBIENT_BLEED_RANGE`) so ruin walls, cave mouths and landed hulls do not render as hard black edges. It mirrors how upstream starlight lights space edges. Hooks are in ChangeTurf, `transfer_area_lighting()` and lighting object creation.

### `planetary_shared_air.dm` — one gas mixture per planet atmosphere

- Untouched `planetary_atmos` turfs point `air` at one shared immutable mixture per gas string (`/datum/gas_mixture/immutable/planetary/shared_turf`, cached in `GLOB.planetary_shared_turf_air`).
- The first write gives the turf a private mixture (`materialize_planet_air()`). Pure readers use `return_air_readonly()`. The materialize calls are in-place edits in `LINDA_turf_tile.dm`, `LINDA_system.dm`, `_open.dm` and `change_turf.dm`.
- Compile switch: `PLANETARY_ATMOS_SHARED_MIX` in `voidcrew/_DEFINES/planet_defines.dm` (on).

### `gps.dm` — GPS signal locality

- Overrides the `is_signal_visible()` hook on handheld GPS units. In global mode a signal shows only if both ends resolve to the same overmap object (planet, ruin, outpost). With no overmap object, it falls back to same z and same map region. Local mode is unchanged. Mission beacons are appended separately and unaffected.

### `preferences.dm` — ship role category prefs

- Adds `ship_category_preferences` (category to `JP_HIGH`/`JP_MEDIUM`/`JP_LOW`) with set/get helpers validated against `GLOB.job_categories`. `save_character()` and `load_character()` round-trip it through the savefile. Read by the roundstart fleet code in [[edits/subsystem]].

### `id_card.dm` and `keybindings.dm`

- `id_card.dm`: `/obj/item/card/id/click_alt()` returns FALSE, so cash cannot be pulled straight off an ID.
- `keybindings.dm`: `/datum/keybinding/carbon/remove_ship_part` (default N) lists the player's banked ship parts and withdraws one via `client.withdraw_ship_part()` (`voidcrew/modules/shuttle/ship_parts/user_client.dm`).

## Key files

- `voidcrew/edits/config.dm` — flag defaults, z-level ceiling config
- `voidcrew/edits/map_config.dm` — no roundstart space levels, no map job changes
- `voidcrew/edits/jobs.dm` — ship job vars, `build_roundstart_job_pool()`, `map_check()`
- `voidcrew/edits/ship_silicon.dm` — silicon role validation and spawn finish
- `voidcrew/edits/ship_access.dm` — access waiver, NPC door rule, crew-only airlocks, lockers, silos
- `voidcrew/edits/hyperspace_overboard.dm` — hull grip component and overboard landing
- `voidcrew/edits/turf.dm` — live `ChangeTurf()` and lighting teardown helpers
- `voidcrew/edits/lighting.dm` — ambient bleed
- `voidcrew/edits/planetary_shared_air.dm` — shared planet gas mixture
- `voidcrew/edits/gps.dm` — GPS locality
- `voidcrew/edits/preferences.dm` — ship category prefs
- `voidcrew/edits/id_card.dm`, `voidcrew/edits/keybindings.dm` — small tweaks

## Related systems

- [[edits/subsystem]] — `ticker.dm` reads ship prefs and job fields from here; `job.dm` no-ops `set_overflow_role()` so `map_check()` can mark the officer.
- [[edits/mobs]] — `AttemptSpawnOnShip()` uses the silicon spawn path and AI cores from `ship_silicon.dm`.
- [[modules/ship_upgrades]] — themes and modules are the source of every ship's job slots.
- [[modules/captain_management]] — the Ship Management panel toggles crew-only airlocks.
- [[modules/overmap]] — ship datums, map zones and footprints used by access, GPS and overboard code.
- [[core/mapping]] — z-level ceiling procs, map regions and footprint baseturfs.
- [[modules/shuttle]] — ship parts for the keybinding; transit docks for the overboard handler.
- [[modules/preferences]] — the prefs UI that writes `ship_category_preferences`.

## Status & known issues

- Status: wip. Nearly every file changed between 2026-09-07 and 2026-09-18.
- [ ] **`turf.dm` — merge risk: HIGH.** Full replacement of `ChangeTurf()`. Any upstream change to it must be copied into both this file and the dead upstream copy.
- [ ] **`planetary_shared_air.dm` — merge risk: HIGH.** Correctness depends on every upstream air write path calling `materialize_planet_air()` first. A new write path upstream would write into the shared immutable mix (it self-heals on the next `garbage_collect()`, but the write is lost).
- [ ] **`jobs.dm` — merge risk: medium.** `map_check()` is a full rewrite.
- [ ] `forbid_station_traits` defaults FALSE in code, but the checked-in config sets it, and `SetupTraits()` is stubbed in [[edits/subsystem]] anyway. Station traits are off twice over. The code default is dead weight.
- [ ] `/turf` var `generating_biome` (top of `turf.dm`) is never read. Only same-named local vars exist in the cave generator.
- [ ] `preferences.dm` writes straight into `savefile.get_entry("character[default_slot]")`. Fragile if /tg/ changes the save layout.
- [ ] `hyperspace_overboard.dm` has no unit test. Ambient bleed and the lighting-object gate are only touched indirectly by `voidcrew_planet_definitions`.
- Tests: `voidcrew_ship_access`, `voidcrew_ship_silicons`, `voidcrew_planet_shared_air` ([[modules/unit_tests]]).
- Last meaningful change: 2026-09-18 (silicon ship crew)

## Ideas / future work

- Move the net-new systems (`hyperspace_overboard.dm`, `ship_access.dm`, `ship_silicon.dm`) into modules. They are features, not patches.
- Replace the `ChangeTurf()` shadow with a `COMSIG_TURF_CHANGE` listener if upstream ever exposes enough state in the signal.

---
name: core/defines and helpers
description: Voidcrew's shared `#define` constants, signal names, traits and small global helper procs in `voidcrew/_DEFINES/` and `voidcrew/_HELPERS/`.
type: core
status: stable
category: core
related: [modules/overmap, modules/ship_combat, modules/missions, modules/trade, modules/player_outposts, modules/loot, modules/nanites, core/controllers, core/mapping]
last-touched: 2026-09-21
---

# core / defines and helpers

> The shared vocabulary for `voidcrew/`: tuning numbers, signal names, trait strings, and a few helper procs that several modules call. If a module reads a tunable or sends a signal, the symbol probably lives here.

## Overview

`voidcrew/_DEFINES/` holds 32 files of `#define` constants, one or two per feature. Most of them are balance knobs with long comments that explain why the number is what it is. Read those comments before you change a value. `voidcrew/_HELPERS/` holds six files of global procs and proc overrides that more than one module needs.

These files carry almost no behaviour of their own. A few declare globals (`GLOB.job_categories`, the turret subtree caches), and the helpers call into tg systems. Nothing in them depends on a voidcrew module.

Not every voidcrew define lives here. Over a hundred other files keep local defines, and three modules have their own `_defines.dm` (`modules/intents/`, `modules/npc_ships/code/`, `modules/voice_barks/`). Put a define here when more than one module needs it, or when it must compile before the files that use it (see the note at the top of `ship_construction.dm`).

## How it works

Each file is named after the feature that owns it. Grouped by area:

**Overmap, sites and map packing**

- `overmap.dm` — overmap size and z (`OVERMAP_SIZE` 51, `OVERMAP_Z_LEVEL` 1), ship states (`OVERMAP_SHIP_IDLE/FLYING/ACTING/DOCKING/UNDOCKING`), ship view range, crew application and command election timers, the derelict lifecycle clocks (`SHIP_CREWLESS_ABANDON_TIME`, `SHIP_DERELICT_DESPAWN_TIME`, `SHIP_SITE_DEAD_UNDOCK_TIME`), hull integrity states and hysteresis bands, space ruin counts, asteroid field generation, parallax themes, electrical storm charging, the worldgen queue no-wait flag and the lighting settle wait.
- `overmap_zones.dm` — the three zone bands (`ZONE_GREEN/YELLOW/RED`), their names, colours and descriptions, the weapon, interdiction and forced-docking macros, and per-zone planet scaling: weather timing, fauna density, spawner budgets and anomaly chances, ore multipliers.
- `planet_defines.dm` — site signals (`COMSIG_VOIDCREW_PLANET_LOADED`, `COMSIG_VOIDCREW_RUIN_UNLOADING`, `COMSIG_VOIDCREW_SITE_LOAD_FINISHED`), `PLANET_MIN_SIZE` (123), the map-slot lattice (`MAP_SLOT_*`, four 123x123 slots per z-level), tenant classes (`MAP_TENANT_CLASS_FLAT/OUTPOST/SOLO/PLANET`), ruin placement gates inside a slot, planet cleanup timers, capacity retry timers, and the `PLANETARY_ATMOS_SHARED_MIX` switch.
- `maps.dm` — biome humidity and temperature keys used by planet tables, `ZTRAIT_*_RUINS` traits for beach, jungle, wasteland and reebe, and `ZTRAIT_RADSTORM` for red-band planets.
- `shuttles.dm` — reserve dock sizes (`RESERVE_DOCK_MAX_SIZE_LONG` 56, `_SHORT` 40, `RESERVE_DOCK_DEFAULT_PADDING` 3), bluespace jump states, and the cargo shuttle state machine and stall timers.
- `ship_defines.dm` — ship movement signals: `COMSIG_VOIDCREW_SHIP_LOADED`, `_ABOUT_TO_DOCK`, `_DOCKED`, `_UNDOCKED`, `_MOVED`, `_ZONE_TRANSITION_START`, `_DOCKED_BY`, `_UNDOCKED_BY`, and `COMSIG_VOIDCREW_SURVEY_COMPLETED`.
- `ship_signals.dm` — hull integrity signals and ship key signals with their destruction reasons.
- `subsystems.dm` — `INIT_ORDER_OVERMAP`, `INIT_ORDER_PLANET_MOBS`, `FIRE_PRIORITY_PLANET_MOBS`, and `COMSIG_GLOB_Z_SHIP_PROBE`.

**Ship systems**

- `ship_combat.dm` — the largest file. Missiles, launchers, assault pods, targeting ranges, interdictor, shields, lasers, cloak, data siphon and electronic warfare tunables, plus every `COMSIG_SHIP_*` combat signal.
- `ship_construction.dm` — construction console upgrade flags, servo speed tiers, repair swarm limits, T-ray modes, and build delays and material costs.
- `techweb_nodes.dm` — ids for voidcrew research nodes: shuttle construction, survey and radar tiers, generators, nanites, per-gun weapon blueprint nodes, ammunition, ship combat, missions, the transporter, automation and the repair swarm.
- `hud.dm` — scaled HUD palette offsets, the hull survey button slot, and the displaced pull icon.
- `keybindings.dm` — `COMSIG_KB_CARBON_TAKESHIPPART_DOWN`.

**Economy and content**

- `missions.dm` — mission signals, difficulty levels, board size, refresh and expiry timers, the unarmed-ship green bias, research-point pay bands, retarget and field-spawn limits, and the wave themes table.
- `trade.dm` — trader outpost embargo and aggression strikes, hangar berths and elevator, blueprint tiers, shop shelf kinds, crew reputation steps and gains, contract pay bands, voucher value, restock interval, and trader speech line categories.
- `player_outposts.dm` — outpost deed costs, shell size, adverts, docking modes, the yellow-zone siege switch, and the outpost shield generator.
- `loot.dm` — `TRAIT_NO_REPLICATE`, loot tiers, per-zone draw counts and tier odds, and the flat abandoned-crate profile.
- `drug_smuggling.dm`, `contested_cache.dm`, `antag_ruins.dm` (Vestiges and ascension), `colosseum.dm`, `lich.dm`, `dynamic_events.dm`, `cyberware.dm` — one file per feature, holding its schedule, timers and tuning.
- `nanite_defines.dm` / `nanite_signals.dm` — constants and signals for the nanite system. Mostly unchanged since 2023; a few additions landed in September 2026.

**General**

- `lighting.dm` — ambient bleed range and overlap factor, and ruin daylight range and power.
- `sound.dm` — ambience sound lists (`GENERIC`, `HOLY`, `RUINS`, `MINING`, `SPACE`, `REEBE`, `BEACH`, and others).
- `mobfactions.dm` — `FACTION_WASTELAND`, `FACTION_BEACH`, `FACTION_CRYSTAL`, `FACTION_PIRATE`, `FACTION_IRS`. The lich faction lives in `lich.dm`.
- `job_categories.dm` — `JOB_CAT_*` names, now including `JOB_CAT_SILICON`, and the `GLOB.job_categories` display order.
- `flags.dm` — `DIRFLIP(d)` and `TRAIT_NO_CONTAINMENT`, which stops fixture NPCs being shut inside lockers or body bags.
- `maths.dm` — `MAGNITUDE(a, b)`.

`_HELPERS/`:

- `docking.dm` — reserve berth geometry shared by planets, space ruins, events and outposts. `adjust_reserve_dock_to_shuttle()` rotates and offsets a stationary berth to fit an arriving ship. `mark_reserve_home()` and `reset_reserve_dock_to_home()` put a berth back where it was built. `clamp_reserve_dock_to_site()` pulls a dragged berth back inside its own site on a packed z-level. `reset_free_reserve_docks_for()` resets an encounter's two berths before a new arrival.
- `hostile_creatures.dm` — `is_hostile_creature()` and `creature_threatens_people()`. They classify a mob by its AI planning subtrees, not its type. The hull defense turret (`voidcrew/machinery/ship_defense_turret.dm`) and trader outpost turrets use them.
- `stock_parts.dm` — `/obj/machinery/proc/total_part_rating()`. It sums part tiers across both forms that `component_parts` can hold, RPED datums and hand-installed items. Use it instead of a hand-written loop.
- `data_huds.dm` — `/mob/living/proc/hud_set_nanite_indicator()`, the diagnostic HUD nanite ping. Only mobs with a `DIAG_HUD` image get it.
- `debug_atmos.dm` — `audit_active_turfs()`, a read-only census of `SSair.active_turfs` by z-level and turf type. Run it through Advanced ProcCall.
- `ships.dm` — empty, but still included in `tgstation.dme`.

## Key files

- `voidcrew/_DEFINES/` — 32 define files, grouped above
- `voidcrew/_DEFINES/overmap.dm`, `overmap_zones.dm`, `planet_defines.dm` — overmap, zone and map-packing vocabulary
- `voidcrew/_DEFINES/ship_combat.dm` — ship weapon, defence and electronic warfare tunables
- `voidcrew/_DEFINES/trade.dm`, `missions.dm`, `loot.dm` — economy tuning
- `voidcrew/_HELPERS/docking.dm` — reserve berth placement and reset
- `voidcrew/_HELPERS/hostile_creatures.dm` — turret threat classification
- `voidcrew/_HELPERS/stock_parts.dm` — `total_part_rating()`
- `voidcrew/_HELPERS/debug_atmos.dm`, `data_huds.dm`, `ships.dm` — debug proc, nanite HUD, empty file

## Related systems

- [[modules/overmap]] — owns the overmap, zone, site-signal and map-slot defines, and calls the berth helpers in `docking.dm`.
- [[core/mapping]] — `SSmapping` and the voidcrew docking port read `PLANET_MIN_SIZE`, `RESERVE_DOCK_*`, `ZTRAIT_*_RUINS` and `COMSIG_GLOB_Z_SHIP_PROBE`.
- [[modules/ship_combat]] — almost the only reader of `ship_combat.dm`.
- [[modules/electronic_warfare]] — reads the `EW_*` block in `ship_combat.dm`.
- [[modules/missions]] — uses `MISSION_*` and `COMSIG_MISSION_*`.
- [[modules/trade]] — trader outposts, crew reputation, contracts and embargoes are tuned in `trade.dm`. Outpost turrets (`modules/trade/outpost_security.dm`) use `is_hostile_creature()`.
- [[modules/player_outposts]] — deeds, docking modes and shields come from `player_outposts.dm`.
- [[modules/loot]] — zone cache tiers and odds come from `loot.dm`.
- [[modules/colosseum]], [[modules/lich]], [[modules/drug_smuggling]], [[modules/cyberware]], [[modules/dynamic_events]] — each has its own define file here.
- [[modules/nanites]] — parameterised by `nanite_defines.dm` and the HUD helper in `data_huds.dm`.
- [[core/controllers]] — `SSplanet_mobs` sets `init_order` from `subsystems.dm`.

## Status & known issues

- Status: stable
- The old note about zone rotation debug values is obsolete. The `ZONE_ROTATION_*` and `ZONE_SHIFT_*` timing defines are gone. Zones are dealt once at roundstart and never move.
- [ ] Dead defines with no users: `COMSIG_GLOB_ZONE_SHIFT`, `COMSIG_GLOB_ZONE_SHIFT_WARNING`, `COMSIG_SHIP_DAMAGE_THRESHOLD` and its `SHIP_THRESHOLD_*` values, `COMSIG_SHIP_DESTROYING`, `SHUTTLE_UNLOCK_EMAGGED`, `DIRFLIP`, `QUADRANT_MAP_SIZE`. `EVENT_FIELD_WIDTH`/`_HEIGHT` are marked deprecated in place.
- [ ] `INIT_ORDER_OVERMAP` and `INIT_ORDER_PLANET_MOBS` no longer decide init order. The master controller overwrites `init_order` from each subsystem's `dependencies` list (`code/controllers/master.dm`). A comment on `SSovermap` says so.
- [ ] `_HELPERS/ships.dm` is still empty. TODO: needs human input on whether to delete it or keep it reserved.
- Last meaningful change: 2026-09-21

## Ideas / future work

- Consider grouping the per-module signal files (`ship_signals.dm`, `ship_defines.dm`, `nanite_signals.dm`) under a `_DEFINES/signals/` subdir for discoverability.
- `flags.dm` is essentially empty — fold `DIRFLIP` into `maths.dm` or delete the file. (Since this was written, `flags.dm` gained `TRAIT_NO_CONTAINMENT`, and `DIRFLIP` now has no users.)
- Prune the dead defines listed above.

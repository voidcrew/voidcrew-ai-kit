---
name: edits/subsystem
description: Subsystem overrides that make /tg/ ship-centric. No antagonists, no station money, per-ship roundstart job assignment across a turnout-sized fleet, no Bluespace Artillery goal, no tutorials
type: edits
status: wip
category: edits
related: [edits/mobs, edits/misc, modules/overmap, modules/antagonist, modules/preferences, modules/cargo, modules/dynamic_events]
last-touched: 2026-09-20
---

# edits / subsystem

> Patches to upstream subsystems that assume a station: who gets an antagonist role, who gets which job at roundstart, where money comes from, and which station features roll.

## Overview

At the subsystem layer Voidcrew differs from /tg/ in a few fixed ways. Nobody is ever made an antagonist. Jobs belong to ships, and roundstart builds a fleet sized to turnout and deals players onto it. Ships start with no free money. Station traits, satchels, tutorials and the Bluespace Artillery goal stay off.

## How it works

**`dynamic.dm`** — no antagonists

- `pick_roundstart_rulesets()`, `try_spawn_midround()` and `try_spawn_latejoin()` on `SSdynamic` are replaced with refusals (no `..()`), so the game never hands out an antag role.
- Tier selection still runs; it only supplies roundstart advisory flavour text.
- Admin tools still work: `force_run_midround()` and hand-queued rulesets are untouched. So are the comms console's pirate, fugitive and sleeper-agent calls.
- `/datum/round_event_control/dynamic_tweak` gets weight 0. `SSevents` is inert anyway (`allow_random_events` is FALSE; scheduling moved to `SSdynamic_events`).

**`ticker.dm`** — roundstart fleet and job assignment

- `create_characters()` is a full rewrite:
  1. Collect ready players and call `SSovermap.scale_roundstart_fleet(count)`. One hull per `roundstart_crew_per_ship` (6) ready players, rounded up, between 1 and `roundstart_max_ships` (4). Hull classes do not repeat while the pool lasts. Only the first hull exists before this point.
  2. Shuffle players and deal them round-robin into one crew per hull (`deal_roundstart_crews()`).
  3. Per hull (`crew_roundstart_ship()`): pick a captain by Command preference (high, medium, low, then draft anyone), then match players by category preference (high, medium, low), then any open job.
  4. Anyone left over tries every other hull. As a last resort `seat_player_in_overflow()` opens an extra slot on the least-crewed hull's most junior non-officer crew job.
- Every seat goes through `assign_player_to_ship_job()`, which checks silicon opt-in and calls `AttemptSpawnOnShip()` from [[edits/mobs]].

**`job.dm`** — upstream assignment off

- `set_overflow_role()` is a no-op. `map_check()` in [[edits/misc]] marks the officer job instead.
- `divide_occupations()` sends `COMSIG_OCCUPATIONS_DIVIDED`, logs the ready count and returns TRUE without assigning anything.

**`station.dm`** — station traits and goals

- `SetupTraits()` returns immediately. No station traits.
- `generate_station_goals()` is upstream's body minus `GLOB.voidcrew_disabled_station_goals`, which holds `/datum/station_goal/bluespace_cannon`. The BSA ignores overmap zones and could hit ships anywhere.
- `/datum/supply_pack/engineering/bsa` has `contains = null`, which removes the BSA crate from the catalogue.

**Small stubs**

- `economy.dm`: `roundstart_paychecks = 0`, `budget_pool = 0`. Adds `export_total` and `import_total`.
- `minor_mapping.dm`: `place_satchels()` does nothing.
- `tutorials.dm`: `/datum/tutorial_manager/should_run()` returns FALSE.

## Key files

- `voidcrew/edits/subsystem/dynamic.dm` — antagonist selection refused
- `voidcrew/edits/subsystem/ticker.dm` — roundstart fleet sizing, crew dealing, captain pick, overflow seating
- `voidcrew/edits/subsystem/job.dm` — `set_overflow_role()` and `divide_occupations()` stubs
- `voidcrew/edits/subsystem/station.dm` — traits off, BSA goal and crate removed
- `voidcrew/edits/subsystem/economy.dm` — no roundstart money
- `voidcrew/edits/subsystem/minor_mapping.dm` — no satchels
- `voidcrew/edits/subsystem/tutorials.dm` — no tutorials

## Related systems

- [[edits/mobs]] — `AttemptSpawnOnShip()` does the actual spawning for roundstart seats.
- [[edits/misc]] — job fields, the roundstart job pool, silicon opt-in and ship category prefs used by the ticker.
- [[modules/overmap]] — `scale_roundstart_fleet()`, `initial_ships` and the fleet size vars live on `SSovermap`.
- [[modules/antagonist]] — explains why the antag framework is still present with dynamic disabled.
- [[modules/dynamic_events]] — `SSdynamic_events` replaced upstream random events.
- [[modules/preferences]] — the prefs UI that sets the Command and other category levels.
- [[modules/cargo]] — `export_total` / `import_total` bookkeeping.

## Status & known issues

- Status: wip. `ticker.dm` and `station.dm` changed in September 2026.
- [ ] **Merge risk: high** for `ticker.dm` and `dynamic.dm`. Both replace upstream procs outright.
- [ ] **Merge risk: medium** for `job.dm` (`divide_occupations()` drops all upstream logic) and `station.dm` (`generate_station_goals()` is a copy of upstream with one filter).
- [ ] Station traits are disabled twice: `SetupTraits()` is stubbed here and the checked-in config sets `FORBID_STATION_TRAITS`. The `forbid_station_traits = FALSE` code default in `config.dm` ([[edits/misc]]) never matters.
- Last meaningful change: 2026-09-20 (Bluespace Artillery removed)

## Ideas / future work

- Move roundstart assignment into its own subsystem so upstream `SSjob` and `SSticker` can stay closer to vanilla.

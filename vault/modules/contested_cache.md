---
name: Contested Cache
description: Scheduled, galaxy-announced PvP loot event — a courier drop platform surfaces in yellow/red space and its vault unseals after a 10-minute race, paying a crate of ship parts.
type: feature
status: stable
category: combat-ships
related: [modules/overmap, modules/shuttle, modules/comms, modules/lich, modules/colosseum, modules/dynamic_events]
last-touched: 2026-09-16
---

# Contested Cache

> A few times a round, every crew is told exactly where a sealed vault full of ship parts is and when it opens. The 10-minute countdown is the PvP window; whoever cracks the vault still has to get the crate home.

## Overview

The contested cache is a scheduled, open-information PvP event. A "bonded courier drop platform" appears as a space ruin in the yellow or red zone. A galaxy-wide broadcast gives its grid position and says the vault opens in 10 minutes. Every crew hears the same message, so everyone knows who else might be coming.

When the seals disengage, any living player on site can hold a 30-second channel on the vault. Taking any damage breaks it. The winner gets a physical crate of five class-weighted ship parts plus an extraction case. The parts still have to be carried home and extracted, and can be stolen on the way. Ship parts are the meta-unlock currency for buying hulls, so the prize matters beyond the round.

## How it works

- **Scheduler.** `SSovermap.schedule_contested_caches()` runs from `SSovermap` Initialize. The first cache surfaces after `CONTESTED_CACHE_FIRST_SPAWN_TIME` (30 min), then every `CONTESTED_CACHE_SPAWN_INTERVAL` (150 min), up to `CONTESTED_CACHE_MAX_PER_ROUND` (3). It is a plain `addtimer` chain, deliberately not part of SSdynamic_events. `spawn_next_contested_cache()` places the signal with `get_unused_overmap_square_in_zone_band(pick(ZONE_YELLOW, ZONE_RED))`, falling back to any unused square. A failed placement retries next interval.
- **Overmap signal.** `/obj/structure/overmap/space_ruin/contested_cache` holds all event state: `unlock_at`, `vault_opened`, `event_over`. Ruin interiors are wiped whenever everyone leaves, so nothing authoritative lives on the vault.
- **Start (`start_event`).** Sets the unlock clock, marks the site surveyed (no mystery), sends a `priority_announce` plus a Wideband radio message, pushes a "Contested Cache" helm waypoint to every ship (`broadcast_fleet_waypoint()`; ships built later also get it), and notifies ghosts. Schedules the unlock announcement and a no-show timeout.
- **Map.** `/datum/map_template/ruin/space/contested_cache` (`_maps/voidcrew/RandomRuins/SpaceRuins/contested_cache.dmm`) is `unpickable`, so it never seeds naturally. It loads like any lazy space ruin when a ship docks. `load_level()` calls `link_vault()`, which finds the vault in the interior, points it at the signal, and marks it breached if the prize was already taken, so a reload cannot pay twice.
- **Vault.** `/obj/structure/contested_cache_vault` is `INDESTRUCTIBLE`: the timer and the channel are the only way in. `try_crack()` runs a `do_after` of `CONTESTED_CACHE_OPEN_TIME` (30 s) that fails if the user's health drops. One cracker at a time. On success `spawn_ship_part_prize()` (`voidcrew/modules/shuttle/ship_parts/spawners.dm`) drops a `/obj/structure/closet/crate/secure/ship_part_prize` beside the vault with `SHIP_PART_PRIZE_COUNT` (5) parts, weighted 55% combat and 15% each science, trade and misc, plus an extraction briefcase.
- **Wind-down.** A crack schedules `finish_event()` after `CONTESTED_CACHE_LINGER_TIME` (20 min). If nobody cracks it, `hard_timeout()` ends the event `CONTESTED_CACHE_HARD_TIMEOUT` (30 min) after unlock. `try_cleanup()` releases the interior and deletes the signal only when nobody is aboard or docking, retrying every `CONTESTED_CACHE_CLEANUP_RETRY` (3 min). The site never relocates or turns into a different ruin (`check_and_respawn()` and `unload_level()` are overridden).
- **Admin.** `Overmap: Spawn Contested Cache` (`voidcrew/modules/admin/feature_testing.dm`) surfaces one immediately and counts against the round budget (it asks before exceeding it). The admin overmap spawn catalog hides the template on purpose.

## Key files

- `voidcrew/modules/contested_cache/contested_cache.dm` — template, area, overmap signal, vault, scheduler (the whole module)
- `voidcrew/modules/contested_cache/icons/cache.dmi` — vault sprites
- `voidcrew/_DEFINES/contested_cache.dm` — timings, round cap, `SHIP_PART_PRIZE_COUNT`
- `_maps/voidcrew/RandomRuins/SpaceRuins/contested_cache.dmm` — the platform interior
- `voidcrew/modules/shuttle/ship_parts/spawners.dm` — `spawn_ship_part_prize()` and the prize crate
- `voidcrew/modules/overmap/code/modules/overmap/ship_waypoints.dm` — fleet waypoint broadcast/clear
- `voidcrew/modules/admin/feature_testing.dm` — admin spawn verb

## Related systems

- [[modules/overmap]] — the signal is a `space_ruin` subtype; SSovermap runs the schedule, zone-band placement and fleet waypoints.
- [[modules/shuttle]] — the prize is ship parts, the currency for unlocking hulls; the prize crate and spawner live in the ship-parts code.
- [[modules/comms]] — announcements go out on the galaxy-wide Wideband channel as well as a priority announcement.
- [[modules/lich]] — the lich lair drives its own lifetime with the same addtimer-chain pattern and is also hidden from the admin spawn catalog.
- [[modules/colosseum]] — the other scheduled PvP venue; the colosseum is a structured match, the cache is an open scramble.
- [[modules/dynamic_events]] — explicitly not used; that subsystem rolls short ship-victim events, this is a fixed-cadence galaxy-wide site.
- [[Ship-parts]] — design doc for what ship parts mean and where they come from.

## Status & known issues

- Status: stable (no FIXME/TODO markers)
- [ ] With a 30-minute first spawn and a 150-minute interval, the second and third caches only appear in rounds longer than 3 and 5.5 hours. TODO: needs human input on whether that cadence is intended.
- [ ] Template lookup and placement are duplicated between `spawn_next_contested_cache()` and the admin verb.
- [ ] If the crate is left inside when everyone leaves, the interior unloads and the prize is lost.
- Last meaningful change: 2026-09-16 (cleanup timers now start when interiors load; the refused-release retry re-arms the despawn check). Module added 2026-09-07.

## Ideas / future work

- Vary the prize table per cache (a "science drop", a "trade drop") using the existing `class_weights` argument.
- Scale the unlock delay to the distance of the nearest crewed ship, so remote caches stay contestable.

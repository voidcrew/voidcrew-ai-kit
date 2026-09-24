---
name: dynamic_events
description: Ship-scoped ports of /tg/ random events. SSdynamic_events rolls one event at a time, picks one crewed ship, and confines the effects to that ship. Zone and hull-size gates set severity.
type: feature
status: wip
category: combat-ships
related: [modules/overmap, modules/colosseum, modules/comms, modules/lich, modules/ship_combat]
last-touched: 2026-09-07
---

# Dynamic Events

> TG's random events (vent clogs, meteor showers, grey tide, portal storms and so on), rebuilt to hit one crewed ship at a time instead of a station z-level.

## Overview

Upstream /tg/ random events assume one station on one z-level. Voidcrew ships are shuttles whose areas move between shared z-levels (transit space, planets, ruins, outposts), so the stock events cannot be used. This module is voidcrew's own event pipeline. A scheduler rolls a weighted event, picks one crewed ship, and runs a copy-adapted port of the TG event confined to that ship's shuttle areas. Crews get station-style ambient trouble without trader outposts, ruins or other ships being splashed.

Design rules:

- **Trader-outpost dock is a safe harbor.** No ship-scoped event fires on a ship docked at a trader outpost.
- **Zone bands gate severity.** The green ring gets mostly nuisance events. Most dangerous events are yellow/red only; portal storms and advanced disease are red only.
- **Hull size gates destruction.** Events that can wreck a ship need a minimum ship mass, so a three-tile Pill-class is never the target of a boarding party or a meteor shower.
- **Every rollable event must be observable.** An event with weight above 0 must announce itself or alert observers. A unit test enforces this.
- **No uncounterable events in the rotation.** Events the crew cannot prevent or answer (heart attacks, brain traumas, immovable rod, meteor storm, radiation storm and leak, all anomalies) were moved to admin-only (weight 0). The code stays so admins can still fire them.

## How it works

**Scheduler.** `SSdynamic_events` (`dynamic_events_subsystem.dm`) ticks every 10 seconds. It mirrors `SSevents.spawnEvent()` without the config gate. TG's `allow_random_events` stays FALSE, so upstream events never roll. SSevents still ticks running event instances (they self-register in `/datum/round_event/New`), so the `start_when`/`announce_when`/`tick`/`end_when` lifecycle is inherited unchanged.

- Cadence is set **per crew**: `frequency_lower`/`frequency_upper` (25 to 45 minutes) are divided by the number of crewed ships (`crewed_ship_count()`), with a floor of `minimum_interval` (5 minutes). A solo player and a six-ship fleet each see roughly the same rate per ship.
- A per-ship immunity window, `ship_cooldown` (default `DYNAMIC_EVENT_SHIP_COOLDOWN`, 20 minutes), stops one crew being hit back to back. It is a var so admins can tune it live.
- `enabled` is the master switch (flip via VV). Admin-forced events still work when it is off.
- **Colosseum deadline.** If the Grand Colosseum has not surfaced by 180 minutes into the round (`colosseum_deadline`), the scheduler offers it once, outside the normal roll, via `get_due_colosseum()`. The event itself lives in [[modules/colosseum]].

**Control base** (`event_base.dm`). `/datum/round_event_control/voidcrew` adds targeting vars:

- `event_scope` — `EVENT_SCOPE_SHIP` or `EVENT_SCOPE_GALAXY`.
- `min_crew_aboard` — living, connected players physically aboard.
- `min_ship_mass` — one of `SHIP_MASS_ANY/SMALL/MEDIUM/LARGE` (0/50/150/400). Mass is the weighted shuttle-turf count from `calculate_mass()`, so a gutted ship counts as smaller.
- `allowed_zones`, `requires_flying`, `allow_in_safe_harbor`.
- `requires_zero_g` — skip ships docked somewhere with ambient gravity (`has_ambient_gravity()` on the overmap object: planets, outposts, player outposts, the colosseum).
- `ignores_ship_cooldown` — see Status; nothing uses it now.

Ports override `is_valid_target(ship)` to add their own requirements ("has unwelded scrubbers", "has vendors aboard"). Targets are picked weighted by crew aboard. `run_event()` sets `pending_target`; admin-forced runs relax the rules and pick any crewed ship rather than fizzling. Controls also sit in `SSevents.control`, so the admin **Trigger Event** panel works and shares occurrence counts. The panel's "SOMETHING ELSE" reroll goes back through `SSdynamic_events.spawn_dynamic_event()` via a `Topic()` override, and only the click that actually cancelled the pending event rerolls.

**Event base.** `/datum/round_event/voidcrew` carries `target_ship` (stamped in `New()`, which also sets `last_dynamic_event`) and `target_valid()`. Every port checks `target_valid()` at each lifecycle step, since ships can be destroyed or abandoned mid-event. Shuttle turfs are positional, so ports re-check `is_aboard()` rather than trusting cached turfs.

**Ship helpers** (`ship_event_helpers.dm`), all resolved through `shuttle.shuttle_areas`, never z-levels: `ship_event_announce()` (priority announcement heard only aboard, sender is the ship), `get_event_crew()`, `get_all_mobs_aboard()`, `is_aboard()`, `get_random_ship_area()`, `get_random_open_ship_turf()`, `get_ship_event_spawns()` (mapper `event_spawn` landmarks aboard; optional, callers must fall back to a random turf), `get_ship_machines(type)`.

**Exterior debris** (`ship_debris.dm`). Meteors, the rod and carp come from outside the hull, and a flying ship shares its transit z with every other flying ship. Each launch gets a corridor: the ship's own footprint plus `SHIP_DEBRIS_MARGIN` (8), clamped `SHIP_DEBRIS_RESERVATION_INSET` (9) inside its reservation. Debris spawns on the corridor edge, crosses the hull, and a `ship_debris_confinement` component deletes it the moment it leaves. Entry points: `launch_ship_debris()`, `get_debris_bounds()`, `confine_ship_debris()`.

**Ports** live one file per event or family under `events/`. Each is a standalone `/datum/round_event_control/voidcrew/X` + `/datum/round_event/voidcrew/X` pair copied from the TG original (single inheritance rules out subclassing the TG datums).

### Roster

Rollable (weight above 0):

- Every zone: camera failure, vent clog (minor), scrubber overflow (normal), fake virus, mass hallucination, mice migration, wisdom cow, random sentience (ghost poll), false alarm, communications blackout (medium hull), gravity failure (small hull, zero-g only), stray cargo pod and stray syndicate pod (flying, medium hull), market crash (galaxy scope).
- Yellow/red: brand intelligence, grey tide, grid check, classic disease outbreak, vent clog major/critical/strange, scrubber overflow threatening/catastrophic, space vines, micrometeoroid shower, meteor shower, stray meteor, carp migration, wormholes.
- Red only: advanced disease outbreak, syndicate portal storm (boarding pulses, mob cap = crew aboard + 2).
- From another module: Grand Colosseum (galaxy scope, [[modules/colosseum]]).

Admin-only (weight 0, never rolled): all anomalies (they now spawn on planet surfaces via `voidcrew/datums/mapgen/planet_anomalies.dm`), radiation storm (now red-band planet weather, `/datum/weather/rad_storm/planetary`), radiation leak, heart attack, brain trauma, ship-wide sentience, immovable rod, meteor storm, dark matt-eor, construct portal storm, scrubber overflow "every vent", aurora caelus. Each file's header comment says why it was pulled.

Notable adaptations: gravity failure sets `NO_GRAVITY` on the ship's areas (no hull maps a gravity generator). Comms blackout EMPs the radios and holopads aboard, since there is no telecomms to break. Space vines use a ship-scoped controller that culls vines that get off the hull. Stray cargo pods have their landing explosion stripped. False alarm only fakes ship-scoped events flagged `fakeable`.

## Key files

- `voidcrew/_DEFINES/dynamic_events.dm` — scopes, `DYNAMIC_EVENT_SHIP_COOLDOWN`, `SHIP_MASS_*` bands
- `voidcrew/modules/dynamic_events/dynamic_events_subsystem.dm` — scheduler, per-crew cadence, colosseum deadline
- `voidcrew/modules/dynamic_events/event_base.dm` — control and event base types, targeting rules
- `voidcrew/modules/dynamic_events/ship_event_helpers.dm` — ship-scoped helper API
- `voidcrew/modules/dynamic_events/ship_debris.dm` — debris corridor and confinement component
- `voidcrew/modules/dynamic_events/events/` — one file per ported event or family
- `voidcrew/modules/colosseum/colosseum_event.dm` — the Grand Colosseum control, rolled by this scheduler
- `voidcrew/modules/admin/feature_testing.dm` — "Events: Force Dynamic Event" admin verb (pick event and target ship)
- `code/modules/unit_tests/voidcrew_dynamic_events.dm` — roster conformance: rollable events must be observable, no shared typepaths, no weight with `max_occurrences` 0
- `code/modules/unit_tests/voidcrew_launch_access.dm` — covers the colosseum deadline

## Related systems

- [[modules/overmap]] — supplies `SSovermap.simulated_ships`, zone bands (`get_zone_band_for_turf`), docking state and `has_ambient_gravity()`. Overmap tile hazards (ion, electrical, asteroid storms) are the exterior layer this module does not duplicate.
- [[modules/colosseum]] — its venue spawn is a galaxy-scope event on this scheduler, plus a guaranteed offer at the 180-minute deadline.
- [[modules/comms]] — `ship_event_announce()` follows the ship-scoped comms model; comms blackout acts on radios because there is no telecomms.
- [[modules/lich]] — the lich's old ritual events were built on this framework and have been deleted. The lich beacon now runs on its own timer, not this scheduler.
- [[modules/ship_combat]] — the other source of area-scoped ship effects; the helpers follow the same "resolve through shuttle areas" rule.
- [[modules/player_outposts]] — not event targets; only ships in `SSovermap.simulated_ships` are.

## Status & known issues

- Status: `wip` — the roster has been playtested and pruned (several events moved to admin-only after rounds 14/15), but frequency and weights are still being tuned.
- [ ] Scrubber Overflow "Normal" has no zone gate and keeps TG's 1% dangerous-reagent roll (`danger_chance = 1`), so it can spray a harmful reagent in the green zone.
- [ ] The random-sentience event sleeps inside `start()` for the ghost poll (same as TG's ghost-role base), which pauses that event's processing for the poll window.
- [ ] `ignores_ship_cooldown` in `event_base.dm` has no users. Its comment still describes the lich ritual interval, which no longer exists.
- [ ] Several file headers and `_DEFINES/dynamic_events.dm` point at `voidcrew/GUIDES/dynamic_events_port_spec.md`, which is not in the repo. TODO: needs human input on whether that porting guide should be restored.
- Last meaningful change: 2026-09-07

## Ideas / future work

- Player outposts as event targets via the combat-target API on `/obj/structure/overmap`.
- Event-driven mission hooks, e.g. a distress contract for a ship hit by a portal storm.
- Per-ship event opt-out or difficulty dial (ship upgrade, insurance).

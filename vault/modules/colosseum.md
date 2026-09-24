---
name: colosseum
description: Grand Colosseum PvP event venue — event-spawned overmap site with a match state machine, game modes, modifiers, wagering, spoils vault and an arena gear shop
type: feature
status: alpha
category: combat-ships
related: [modules/trade, modules/comms, modules/dynamic_events, modules/overmap, modules/shuttle]
last-touched: 2026-09-16
---

# Grand Colosseum

> A galaxy-announced PvP arena that surfaces mid-round as a rare event: crews fly in, register at the concourse, and fight scheduled matches for a prize vault while everyone else watches, bets and drinks.

## Overview

The Colosseum gives the server a consent-based PvP outlet with an audience. The venue is an indestructible two-level sandstone drum. It surfaces on the overmap no earlier than 40 minutes into the round, announces itself over Wideband, and then runs player-started matches for the rest of the round: signup, roster lock (mode and stakes announced), seating, gates open, fight, spoils. Prizes use the existing economy (ship parts, credits, trade vouchers) plus everything that falls on the sand.

## How it works

Spawn and site:

- `/datum/round_event_control/voidcrew/grand_colosseum` (galaxy scope, weight 4, `earliest_start` = `COLOSSEUM_EARLIEST_SPAWN` 40 min, max 1 per round) calls `spawn_colosseum_site()`. It prefers an unused overmap square in the yellow zone band. Admins have `Spawn Grand Colosseum`, which ignores the time gate. `GLOB.colosseum_site` enforces one venue per round.
- `/obj/structure/overmap/colosseum` copies the trader-outpost docking pattern: per-ship hangar berths and an alcove elevator up to the concourse, reusing `voidcrew/modules/trade/outpost_hangar.dm` and `outpost_elevator.dm`.
- `load_level()` loads `voidcrew/_maps/map_files/events/grand_colosseum_main.dmm` onto real stacked z-levels minted with `SSmapping.add_new_zlevel` (arena floor on dmm z1, spectator gallery on z2, linked with `ZTRAIT_UP`/`ZTRAIT_DOWN`). It first asks `SSmapping.z_headroom()` for the whole stack and refuses to load if the z ceiling is too close. The venue never unloads.
- `link_interior()` indexes the id-tagged gate poddoors (`colo_gate_red/blue/solo`, `colo_seal`), per-area turf lists and all `/obj/effect/landmark/colosseum/*` landmarks. The signup console, spoils vault and shop trader are fallback-spawned if a map edit loses them.
- `contains_site_turf()` counts the arena and gallery levels as part of the site, so ships docked here are not treated as abandoned while their crew is inside.

Match loop (`/datum/colosseum_controller`):

- States `IDLE → SIGNUP → SEATING → LIVE → RESOLVED → RESET → IDLE` (`voidcrew/_DEFINES/colosseum.dm`). Signup 6 min, seating 2 min, gate countdown 10 s, claim window 5 min, disconnect grace 45 s, 90 s cooldown between matches.
- At roster lock a weighted, eligible `/datum/colosseum_game` is picked. Contestants anywhere in the venue when the seal closes are teleported to their seats. Staging is contestants-only; others are bounced to the concourse.
- Win detection is signal-driven: death, deletion, disconnect past grace, or leaving the arena area all eliminate.
- On resolve: galaxy announcement, arena sweep moves corpses and loose items into the spoils vault, prize pool is banked by roster size and mode multiplier, and `site.restock_armory()` restocks the shop. Reset restores the arena from a first-load turf and object snapshot (machinery is exempt).

Modes (`colosseum_modes.dm`, `colosseum_ctf.dm`, `colosseum_tournament.dm`): free-for-all deathmatch in solo cells, team deathmatch, king of the hill (lit dais, processed only while LIVE), capture the flag, and a tournament wrapper (elimination rounds with a cut table, mid-match sweep and reseat, doubled payout).

- Teams: signup is individual. Team modes form red/blue at roster lock by grouping contestants by the crew team recorded at signup. Shipmates are never split. Team modes need at least two crew groups, and a team match fizzles if no-shows empty a side.

Modifiers and hazards:

- One `/datum/colosseum_modifier` is weight-rolled at roster lock: Clean Sands, Beast Interlude (PvE waves in a `"colosseum"` faction; each kill adds credits and salvage to the pot), Scorching Sands / Freezing Gale (body temperature pressure in the arena), Shifting Walls, Raining Steel.
- `/datum/colosseum_arena_scheduler` (mode opt-in) rolls telegraphed crate drops, 12 s lava patches and pop-up barricades on `arena_event` landmarks.
- Arena sand (`/turf/open/misc/beach/sand/colosseum`) and hazard lava (`/turf/open/lava/smooth/colosseum`) have fishing and fish sources removed, so explosions cannot spawn fish in the venue.

Spoils, prizes and wagering:

- `/obj/machinery/colosseum_vault` (TGUI `ColosseumVault`, smart-locker style grouped list with amounts). Winners-only for 5 minutes, then public. It sits in the spoils chamber (`/area/voidcrew/colosseum/vault`), whose door only opens for winner minds during the claim window. Corpses move to the infirmary berths after the window.
- Prize ship parts arrive in `/obj/item/storage/briefcase/secure/extraction/tournament`, one per winner. These extract in addition to the normal one-case-per-player limit (`voidcrew/modules/shuttle/ship_parts/extraction.dm`).
- Wagering (`/datum/colosseum_book`): a parimutuel book opens at roster lock and closes at gates-open. The bookmaker console takes held holochips and issues `/obj/item/colosseum_bet_slip`. Winners split the losing pool minus a 10% rake, never less than their stake. Draws, cancels and scratched no-shows refund.

Venue fixtures:

- 15 `/obj/machinery/status_display/colosseum` ETA boards showing phase and "FIGHT M:SS" (`controller.time_to_gates()`).
- EMP-proof perimeter cameras on the `"colosseum"` network and three observation consoles for spectators.
- The Lanista's Rack (`colosseum_shop.dm`): `/mob/living/basic/outpost_trader/colosseum` owns its own `/datum/outpost_shop/vendor/colosseum_armory` with no outpost behind it. It sells nine arena uniques from `colosseum_gear.dm` (laurel, galea, spaulder, sandstrider sandals, bestiarius pike, retiarius net, parmula buckler, pit satchel, grindstone), all `TRAIT_NO_REPLICATE`.
- All venue doors are hardened airlock subtypes and all venue machinery blocks tool acts.

Debug: `Colosseum Match Control` admin verb forces any transition. `colosseum_dryrun.dm` is a headless two-cycle self-test compiled only with `COLOSSEUM_DRYRUN` defined. `code/modules/unit_tests/voidcrew_colosseum.dm` checks the map contract (every id and landmark the controller needs is in the dmm) and the fish-free sand.

## Key files

- `voidcrew/modules/colosseum/colosseum_event.dm` — spawn event, `spawn_colosseum_site()`, spawn admin verb
- `voidcrew/modules/colosseum/colosseum_site.dm` — overmap site, z-stack load, interior linking
- `voidcrew/modules/colosseum/colosseum_controller.dm` — match state machine, prizes, sweep/reset, match-control verb
- `voidcrew/modules/colosseum/colosseum_modes.dm`, `colosseum_ctf.dm`, `colosseum_tournament.dm` — game modes
- `voidcrew/modules/colosseum/colosseum_modifiers.dm`, `colosseum_arena_events.dm` — modifiers and hazards
- `voidcrew/modules/colosseum/colosseum_machinery.dm` — vault, champion's case, boards, cameras, consoles
- `voidcrew/modules/colosseum/colosseum_wagering.dm` — betting book and slips
- `voidcrew/modules/colosseum/colosseum_gear.dm`, `colosseum_shop.dm` — arena uniques and the Lanista's Rack
- `voidcrew/modules/colosseum/colosseum_turfs.dm`, `colosseum_slabs.dm` — venue turfs and decor
- `voidcrew/_DEFINES/colosseum.dm` — states, timings, gate ids, team ids
- `voidcrew/area/colosseum.dm` — NOTELEPORT venue areas and the staging/vault boundary guards
- `voidcrew/_maps/map_files/events/grand_colosseum_main.dmm` — the two-level venue map
- `tgui/packages/tgui/interfaces/ColosseumVault.tsx` — vault UI

## Related systems

- [[modules/trade]] — hangar berths and elevator are reused from trader outposts; the shop uses the outpost shop/SKU system; prizes include trade vouchers.
- [[modules/comms]] — venue announcements go out over Wideband plus `priority_announce`.
- [[modules/dynamic_events]] — the spawn event is a galaxy-scope control on the voidcrew event roster.
- [[modules/overmap]] — site placement by zone band, fleet waypoints pushed to every helm, and docked-ship abandonment rules.
- [[modules/shuttle]] — champion's cases ride the ship-part extraction rules.
- `voidcrew/modules/contested_cache/` — the sibling galaxy-announced PvP event site this borrows broadcast and waypoint plumbing from.

## Status & known issues

- Status: alpha. TODO: needs human input on whether full matches have been played live since #123 landed.
- [ ] The dryrun harness's gallery coordinates are stale (noted in the unit test header).
- [ ] KOTH and CTF are left out of arena-event opt-in on purpose (objective clutter). Revisit after playtest.
- [ ] Tournament round-expiry judges' cut is random among survivors (no kill tracking).
- Last meaningful change: 2026-09-16 (z-level mint logging; 09-15 fish-free sand; 09-14 docked ships preserved while crew are inside; 09-08 vault smart-locker UI)

## Ideas / future work

- Champion statues in the Hall of Champions that record real winners' names across the round.
- Real weather sandstorms over the arena (temperature modifiers fake it for now).
- Odds board machinery mirroring the book's pools on the wagering hall noticeboard.
- Chasm hazard patches (deferred: chasms delete corpses, breaking the corpse-retrieval promise).

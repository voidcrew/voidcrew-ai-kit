---
name: world/areas
description: Shared area types and area-level rules. Colosseum and lich lair areas, the kudzu and megafauna bans on outposts, and the per-field asteroid area
type: world
status: stable
category: world
related: [core/mapping, modules/colosseum, modules/lich, modules/trade, modules/player_outposts, modules/overmap]
last-touched: 2026-09-20
---

# world / areas

> Area types that are not ship interiors, plus two area-wide rules (`repels_kudzu`, `repels_megafauna`) that protect permanent outposts.

## Overview

Ship interior areas are not here. They extend `/area/shuttle/voidcrew` (`voidcrew/mapping/areas.dm`) and each ship's subtypes sit in its template file under `voidcrew/mapping/shuttles/` ([[core/mapping]]). Planet encounter areas (`/area/overmap_encounter/...`) live in `voidcrew/datums/mapgen/planet_settings.dm` and the overmap module.

This folder holds venue areas for two runtime-loaded sites (the Grand Colosseum and the lich lair), the landable asteroid field area, and two bans that stop outposts being ruined for the round.

## How it works

**`colosseum.dm`** — Grand Colosseum

- `/area/voidcrew/colosseum` and subtypes `lobby`, `staging`, `arena`, `spectator`, `vault`. `requires_power = FALSE` (mapped lights just work), static lighting, `UNIQUE_AREA | NOTELEPORT`. The map loads at runtime from `voidcrew/_maps/map_files/events/`.
- `staging/Entered()` bounces anyone with a mind or client who is not on the current roster back to the lobby, one tick later.
- `vault/Entered()` does the same for non-winners while a claim window is open.

**`lich.dm`** — The Verdigris

- `/area/ruin/space/has_grav/powered/lich_lair` with four layer subtypes: `atrium`, `ossuary`, `warrens`, `sanctum`. `UNIQUE_AREA | NOTELEPORT`.
- Each layer is sealed by a `/obj/machinery/lich_ward` that looks its layer up by area type through `GLOB.areas_by_type`. NOTELEPORT stops teleports from skipping layers.

**`kudzu_ban.dm`** — no kudzu on trader outposts

- Adds `/area/var/repels_kudzu`, set on `/area/voidcrew/trader_outpost` and `/area/voidcrew/outpost_hangar`.
- Planting a kudzu seed pack there is refused (`/obj/item/seeds/kudzu/plant()`). Vines spreading in stop at the area line (`/datum/spacevine_controller/spawn_spacevine_piece()`). Hydroponics trays are unaffected.

**`megafauna_ban.dm`** — no megafauna in outposts

- Adds `/area/var/repels_megafauna`. The trader outpost, outpost hangar and player outpost areas set it in their own module files.
- Their `Entered()` calls `repel_megafauna()`. A megafauna that walks in is destroyed one tick later with a visible message, a log line and an admin message.
- Teleport routes are blocked elsewhere: `GLOB.transporter_mass_blacklist` ([[modules/transporter]]) and the drop pod's `blacklisted_mob_types` ([[modules/drop_pod]]).

**`ship_areas.dm`** — asteroid fields

- `/area/centcom/asteroid/voidcrew` is the area for landable asteroid fields. Not `UNIQUE_AREA`: each field mints its own instance (`field_area` in the overmap `events.dm`) so it can be reaped when the field is torn down.
- `static_lighting = FALSE` with full `COLOR_STARLIGHT` base lighting, so the rock reads as starlit with no seam against space.
- Despite the file name it holds no ship areas.

## Key files

- `voidcrew/area/colosseum.dm` — colosseum areas and boundary enforcement
- `voidcrew/area/lich.dm` — lich lair layer areas
- `voidcrew/area/kudzu_ban.dm` — `repels_kudzu` and the two kudzu overrides
- `voidcrew/area/megafauna_ban.dm` — `repels_megafauna`, `repel_megafauna()`, `purge_repelled_megafauna()`
- `voidcrew/area/ship_areas.dm` — `/area/centcom/asteroid/voidcrew`
- `voidcrew/mapping/areas.dm` — `/area/shuttle/voidcrew`, the ship interior base (not in this folder)

## Related systems

- [[modules/colosseum]] — owns the controller and roster the staging and vault areas consult.
- [[modules/lich]] — the lair site and wards that use the layer areas.
- [[modules/trade]] and [[modules/player_outposts]] — define the outpost areas and set `repels_megafauna`; the kudzu ban is set here.
- [[modules/overmap]] — asteroid field events create the asteroid area instances.
- [[core/mapping]] — ship interior areas and the docking port that links them.

## Status & known issues

- Status: stable
- [ ] `ship_areas.dm` is misnamed. It holds only the asteroid field area.
- [ ] The kudzu ban covers trader outposts and hangars but not player outposts. TODO: needs human input on whether player outposts should repel kudzu too.
- Tests: `voidcrew_loot.dm` fails if an outpost area does not set `repels_megafauna` ([[modules/unit_tests]]).
- Last meaningful change: 2026-09-20 (kudzu ban)

## Ideas / future work

- Rename `ship_areas.dm` to something like `asteroid_field.dm`.
- The two bans could become one "protected installation" area flag if more hazards need the same treatment.

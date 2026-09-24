---
name: world/turfs
description: Custom turfs. Planet ground (sand, dirt, snow, basalt, moss, fallout), zone-scaled ore walls, lit lava and plasma rivers, beach water, themed ship walls and floors, indestructible glass
type: world
status: stable
category: world
related: [core/datums, core/mapping, modules/mining, modules/overmap, modules/ship_upgrades, world/objects, edits/misc]
last-touched: 2026-09-07
---

# world / turfs

> The turf types that planet generators and mappers place, and the mineral wall logic that decides how much ore a planet wall gives.

## Overview

`voidcrew/turfs/` defines the `/turf/...` subtypes used by the planet biomes ([[core/datums]]) and by ship and ruin maps. Most entries tune icon, light, atmosphere or `baseturfs` so digging lands on the right ground. The one file with real logic is `closed/minerals.dm`, which scales ore by overmap zone and makes vent-based ore work on generated planets.

Planet surface light mostly comes from the area, not the turf ([[edits/misc]], `lighting.dm`). The many `/lit` subtypes are kept for ruin maps that place them directly, and for ground that must light itself (lava, fallout sand).

## How it works

### closed/minerals.dm

- `zone_scaled_ore_amount()`: planets in yellow or red overmap zones yield more ore per wall (`ZONE_PLANET_ORE_MULT_YELLOW` 1.5x, `ZONE_PLANET_ORE_MULT_RED` 2x). Called from a one-line `VOIDCREW EDIT` in upstream `gets_drilled()`. Telecrystal and glacial core veins are not scaled.
- Ore vents: upstream grades ore by distance to the nearest vent on the z-level. Planets lay terrain before ruins (and vents), and one z-level can hold several planets. So vents are indexed per loaded interior (`get_ore_vent_index_for_z()`, cached 10 seconds), and a wall only counts vents in its own site. With no local vent, walls fall back to their own `mineralChance` and 1–5 ore.
- `/turf/closed/mineral/random/high_chance` gets a new ore table (uranium, diamond, gold, titanium, iron, silver, plasma, bluespace, plus gibtonite and telecrystal walls). This applies to every `high_chance` subtype, upstream ones included.
- `/turf/closed/mineral/random/high_chance/wasteland` and `/gibtonite/wasteland` bottom out on dust; `/random/beach` on dense beach sand.
- `/turf/closed/wall/mineral/titanium/interior/blue` forces a light blue colour at fixed priority. The comment gives no reason.

### open/

- `asteroid.dm` — `/turf/open/misc/asteroid/planetary_basalt` (volcanic floor) and variants (`/lava`, `/airless`, `/lava_land_surface`, `/lit`). Dug tiles are tracked in `GLOB.dug_up_basalt`.
- `lava.dm` — `/turf/open/lava/nosmooth`, lit lava, planetary lava (`/lava/smooth/lava_land_surface/planetary`, orange light) and planetary plasma (`/lava/plasma/planetary`, `FROZEN_ATMOS` so river edges do not stay active forever). `/lava/plasma/anomaly_research` is the finite hazard version for one space ruin.
- `planet.dm` — `/turf/open/misc/dirt` bottoms out on sandy dirt.
- `water.dm` — `/turf/open/water/beach` (cyan, lit) and `/beach/deep` (ocean fishing table).
- `floor/fancy_floor.dm` — six coloured wood floors (mahogany, maple, ebony, walnut, bamboo, yew).
- `floor/glass.dm` — `/turf/open/indestructible/glass`, see-through indestructible glass for the colosseum observation deck.
- `floor/plating/asteroid.dm` — breathable snow, snowy dirt and ice for ice planets (`FROZEN_ATMOS`, planetary), purple basalt and ash sand for lava planets, beach sand. It also re-skins upstream `/turf/open/misc/asteroid/sand` itself with wasteland desert icons and planetary atmos, which affects every sand subtype. `/sand/lit/nuclear` and `/sand/dark/lit/nuclear` are the green self-lit fallout ground used by `/datum/biome/nuclear`.
- `floor/plating/misc_plating.dm` — lit grass, `/turf/open/misc/grass/planet` (unlit, for beach planet mapgen), lit ice, and `/turf/open/misc/moss`.
- `floor/plating/planet.dm` — jungle grass and dirt, old and dry dirt (dry dirt is planetary so wasteland atmos disturbances settle instead of spreading across the level), lava grass, `/turf/open/misc/wasteland`, rubble, tunnel, mossy stone, dust, and atmosphere-matched ruin floors for lava, wasteland and Reebe ruins. The first 31 lines are a commented-out grass block.

### Themed ship turfs

- `cult_ship.dm` — `/turf/closed/wall/mineral/cult/ship` and `/turf/open/floor/engine/cult/ship`. Same as stock runed metal but without the conversion flourish, which replayed across the whole hull every time a ship docked. Used by the Delta cult theme.
- `dollhouse.dm` — pastel walls, false wall, floors and pink grass for the Kilo "pink" theme.

## Key files

- `voidcrew/turfs/closed/minerals.dm` — zone ore scaling, per-site vent index, ore tables, blue titanium wall
- `voidcrew/turfs/open/floor/plating/asteroid.dm` — snow, ice, purple ash, sand and fallout ground
- `voidcrew/turfs/open/floor/plating/planet.dm` — jungle, dirt, wasteland, rubble, dust and ruin floors
- `voidcrew/turfs/open/floor/plating/misc_plating.dm` — grass, ice, moss
- `voidcrew/turfs/open/asteroid.dm`, `lava.dm`, `planet.dm`, `water.dm` — basalt, lava and plasma, dirt, beach water
- `voidcrew/turfs/open/floor/fancy_floor.dm`, `floor/glass.dm` — wood floors, indestructible glass
- `voidcrew/turfs/cult_ship.dm`, `voidcrew/turfs/dollhouse.dm` — ship theme turfs

## Related systems

- [[core/datums]] — biome tables pick these turf paths during planet generation; planet rivers use the planetary lava and plasma turfs.
- [[modules/mining]] — ore walls and vents feed the mining loop.
- [[modules/overmap]] — `SSovermap_zones.planet_zone_type_for_turf()` supplies the zone band for ore scaling.
- [[modules/ship_upgrades]] — the Delta cult and Kilo pink themes use the ship turfs here.
- [[edits/misc]] — area-based planet lighting and the lighting-object rule for self-lit turfs.
- [[world/objects]] — flora and spawners that stand on these turfs.

## Status & known issues

- Status: stable
- [ ] The `/turf/open/misc/asteroid/sand` re-skin changes every upstream sand subtype, not just planet sand. Check before mapping upstream sand into ruins.
- [ ] The `high_chance` ore table override also changes upstream `high_chance` walls.
- [ ] `/turf/closed/wall/mineral/titanium/interior/blue` has an unexplained colour override with a rude comment. Likely an atom colour priority workaround.
- [ ] `z_has_ore_vent()` is a deprecated alias for `has_local_ore_vent()`.
- Last meaningful change: 2026-09-07 (per-site vent index, zone ore scaling, fallout ground, ship theme turfs)

## Ideas / future work

- Remove the commented-out block at the top of `floor/plating/planet.dm`.
- Group the many `/lit` variants under one element so the light boilerplate goes away.

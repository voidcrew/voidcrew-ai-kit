---
name: world overview
description: Maps, round end, areas, objects and turfs. The playable content layer and where each part lives
type: world-overview
status: wip
category: world
related: [world/maps, world/gamemodes, world/areas, world/objects, world/turfs, core/mapping, core/datums]
last-touched: 2026-09-21
---

# World — overview

The "stuff in the round". The pages below describe Voidcrew's playable content (maps, areas, props, turfs) rather than the systems that drive it.

Much world content does not live in these folders. Ship templates and ship areas are in `voidcrew/mapping/` ([[core/mapping]]). Planet generators, biomes and ruin templates are in `voidcrew/datums/` ([[core/datums]]). Outpost, colosseum and lich areas are defined next to their modules. Each page says where to look.

## Pages

- [[world/maps]] — map files: ships, ship modules and ruins in `_maps/voidcrew/`; outposts and the colosseum in `voidcrew/_maps/`
- [[world/gamemodes]] — the round-end hook (`voidcrew/gamemodes/`)
- [[world/areas]] — shared area types and area rules: colosseum, lich lair, kudzu and megafauna bans, asteroid fields (`voidcrew/area/`)
- [[world/objects]] — top-level props and items not owned by a module (`voidcrew/objects/`)
- [[world/turfs]] — planet ground, ore walls, lava, themed ship floors and walls (`voidcrew/turfs/`)

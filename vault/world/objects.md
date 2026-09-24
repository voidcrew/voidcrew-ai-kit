---
name: world/objects
description: Top-level items and structures with no module of their own. Shuttle expansion permit, SolGov IDs, engine boards, a narcotic sword, ruin props, radiation barrels, loot caves, portal payouts and planet flora
type: world
status: stable
category: world
related: [core/datums, modules/shuttle, modules/loot, modules/mob, world/turfs, world/maps]
last-touched: 2026-09-07
---

# world / objects

> The catch-all for `/obj/item/...` and `/obj/structure/...` types that no feature module owns. Mostly planet and ruin props placed by biome tables or ruin maps, plus a few items.

## Overview

If a thing exists mainly to be placed by a biome table or a mapper, or is a one-off variant, it lands here. Things with real behaviour usually live in a module. Two subfolders: `items/` and `structures/`.

## How it works

### items/

- `blueprints.dm` — `/obj/item/blueprints/shuttle` ("shuttle expansion permit"). Hit a helm console to link it to that ship. Then, standing in an airtight room of up to 300 tiles (`BP_MAX_ROOM_SIZE`) next to the hull, create or extend an area. The area joins the ship's `shuttle_areas`, gets the shuttle baseturf, and the port's bounds are recalculated (`/obj/docking_port/mobile/proc/recalculate_bounds()`). Nothing spawns the permit; it is admin-spawn only.
- `cards_ids.dm` — `/obj/item/card/id/solgov` (officer, commander, elite), used by SolGov corpses and a wasteland ruin. `/obj/item/card/robo_access_card` adds `ACCESS_ROBOTICS` to an ID.
- `circuitboards/machines/machine_circuitboards.dm` — boards for the ship engines in [[modules/shuttle]]: plasma, ion (electric), expulsion, oil and void thrusters, fueled engine heater, nebula ram scoop, plasma sublimation chamber. Also simplifies the PACMAN board recipe.
- `melee/misc.dm` — `/obj/item/melee/greykingsword` (30% block, 50% chance to inject a random drug or medicine on hit; found in a wasteland ruin and cave loot) and `/obj/item/knife/kitchen/letter_opener` (reskinnable combat knife).
- `storage/ammo_printer.dm` — `/obj/structure/ammo_printer`. Load a ballistic gun and 25 iron, use it once, and it prints ammo for that gun. Placed by wasteland biome tables.
- `storage/belt.dm` — every `/obj/item/storage/belt` is `WEIGHT_CLASS_NORMAL`.
- `trash.dm` — `/obj/item/trash/waffles`, legacy ruin trash.

### structures/

- `barrel.dm` — oil barrel and flaming barrel props.
- `flora.dm` — planet flora: hell bushes and grass, lava and asteroid rocks, dead trees, dead grass, cactus, glowshroom, the full "ausbushes" set, jungle bushes and rocks. Icons from `voidcrew/icons/obj/flora/`. Placed by biome tables.
- `planet_ladders.dm` — `/obj/structure/ladder/cave` ("deep cavern"). Placed as a feature by the lava biome tables; the planet generator handles ladder features specially.
- `radioactive.dm` — `/obj/structure/radioactive` and subtypes (waste, stack, supermatter). Pulses radiation on a timer or when disturbed (same cooldown), glows with `light_range` equal to `rad_range`, and warns nearby players at most every 20 seconds.
- `spawner.dm` — `/obj/structure/spawner/cave` (cave bears, wasteland faction) and `/cave/beach` (oak barrel with beach pirates). Search it with an empty hand for weighted loot, with a chance to get bitten. Placed by wasteland and beach biome tables.
- `icemoon/cave_entrance.dm` — blob-spore and hivebot demonic portal spawners (wasteland faction). Also overrides `/obj/effect/collapsing_demonic_portal/drop_loot()`: a destroyed portal now drops one zone-loot crate (`/obj/structure/closet/crate/zone_loot/*`) plus a matching guard wave (`/obj/effect/zone_mobs/*`), scaled by the zone band it sits in.

## Key files

- `voidcrew/objects/items/blueprints.dm` — shuttle expansion permit, `recalculate_bounds()`
- `voidcrew/objects/items/cards_ids.dm` — SolGov IDs, robotics access chip
- `voidcrew/objects/items/circuitboards/machines/machine_circuitboards.dm` — engine and PACMAN boards
- `voidcrew/objects/items/melee/misc.dm` — grey-king sword, letter opener
- `voidcrew/objects/items/storage/ammo_printer.dm`, `storage/belt.dm`, `trash.dm` — ammo printer, belt weight, waffles tray
- `voidcrew/objects/structures/flora.dm`, `barrel.dm`, `planet_ladders.dm`, `radioactive.dm`, `spawner.dm` — planet and ruin props
- `voidcrew/objects/structures/icemoon/cave_entrance.dm` — portal spawners and portal loot

## Related systems

- [[core/datums]] — biome tables in `voidcrew/datums/mapgen/biomes/` place flora, ladders, radioactive barrels, cave spawners and ammo printers.
- [[modules/shuttle]] — the engines the circuit boards build, and the helm the permit links to.
- [[modules/loot]] — zone-loot crates and guard waves that portal payouts use.
- [[modules/mob]] — cave bears, beach pirates and wasteland spawner mobs.
- [[world/maps]] — ruin maps that place SolGov IDs, the grey-king sword and waffles.
- [[world/turfs]] — the planet ground these props stand on.

## Status & known issues

- Status: stable
- [ ] `blueprints.dm`, `cards_ids.dm` and `melee/misc.dm` override `afterattack()` with the old `(target, user, proximity_flag, click_parameters)` signature. Upstream now passes `(target, user, modifiers, attack_modifiers)`, so the "proximity" argument is really the modifiers list. Worth checking the permit and robotics chip still work in game.
- [ ] The shuttle expansion permit has no spawn path. TODO: needs human input on whether it should be obtainable.
- [ ] `/obj/structure/spawner/cave` loot is generous (telecrystals, 10,000 credit stacks, genius research notes). Review against the zone economy.
- [ ] Commented-out leftovers remain in `cards_ids.dm`, `melee/misc.dm` and `spawner.dm` loot lists.
- Last meaningful change: 2026-09-07 (portal payout moved to zone loot, radiation warnings)

## Ideas / future work

- Move the engine boards next to the engines in [[modules/shuttle]].
- Fold the cave, beach and portal spawners into one climate-keyed registry.

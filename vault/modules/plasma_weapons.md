---
name: plasma_weapons
description: Two hand-fed plasma guns (Cinder pistol, Furnace rifle, the unique Old Furnace) with single-use plasma cartridges, two frontier lasers (Kestrel, Hornet), their effects, shop and loot routes and plasma pirates
type: module
status: wip
last-touched: 2026-11-16
---

# plasma_weapons

> Plasma guns that fire slow burning bolts fed from flasks of plasma sheets or ore, plus two plain cell lasers that share their art, shop and loot work.

## Overview

The Cinder pistol and Furnace rifle fire travelling plasma bolts: energy damage that mirrors can't reflect, that glass stops (and that breaks glass), that sets people alight in air, lights real fuel gas, and can burn an already-hurt arm or leg to ash. They never use a recharger. A cartridge holds 60 mol (3 plasma sheets, protolathe-printed or bought); the pistol spends 4 a shot (15 a cartridge) and the rifle 5 (12 a cartridge). There is no heat: the heat, venting and overheat system was built and then stashed (2026-11-16, owner: not worth the effort with high ping); it is preserved on the local branch `stash/plasma-heat`. The coil glow states (`furnace_glow_1-3`, `cinder_glow_1-3`, chosen by `coil_glow_state`) are now an ammo gauge: `coil_step()` in `plasma_guns.dm` gives 3 above two thirds of a full cartridge's shots, 2 above a third, 1 with any shot left, none when empty or unloaded, on the world and inhand sprites. The Old Furnace is a Furnace with spread 0, found only in red-zone loot; that is its only edge now.

The Kestrel laser pistol and Hornet laser SMG are ordinary rechargeable lasers. The Hornet fires the stock `/obj/projectile/beam/laser`, so it is hitscan only where the hitscan-lasers branch is merged.

Supply by hour: looted Kestrels at 0-1 h; Kestrel, Cinder, flasks and Hornet at yellow reputation (1-2 h); Furnace on the black market's rotating shelf and on red-zone pirates (2-4 h); Old Furnace from red plunder and two red-zone bosses (4-6 h). Never crafted, printed, exported or bought back. Player rules are on the wiki page `wiki/content/plasma-and-laser-guns.md`.

## How it works

- **Types and shared vars** are all declared in `plasma_types.dm`; numbers are defines in `voidcrew/_DEFINES/plasma_weapons.dm`. That defines file is included early in `tgstation.dme` (beside `core_integration.dm`) so the module's unit tests can read the defines.
- **Bolt** (`plasma_bolt.dm`): `/obj/projectile/energy/plasma_bolt` and `/heavy`. `Moved()` calls `hotspot_expose()` only (clean air and vacuum never light). `on_hit()` adds fire stacks to a carbon and registers `COMSIG_MOB_AFTER_APPLY_DAMAGE`, because `on_hit` runs before the damage lands.
- **Ash** (`plasma_ash.dm`): the handler unregisters itself, checks `attacking_item == src`, arms and legs only, and a limb within `ash_margin` of its max damage goes through tg's `/datum/wound/loss/apply_dismember(limb, WOUND_BURN)`. Projectile `dismemberment` stays 0, since that path is always brute.
- **Chamber and flask** (`plasma_guns.dm`, `plasma_chamber.dm`, `plasma_flask.dm`): the gun's `cell` is a sealed `/obj/item/stock_parts/power_store/cell/plasma_chamber` whose charge is mol of plasma. It refuses `give()`, `change()`, magic charge, corruption, explosion and reagents, and lives in nullspace (the gun keeps the `cell` ref) so code that writes `charge` on every cell in a mob's contents never finds it. The flask is a plain item. Seating a flask moves its `stored` into the chamber; `Exited()` writes the chamber back into the flask however it leaves. Invariant: `chamber_mol() + flask.stored` only rises by feeding. Guns are `TURRET_INCOMPATIBLE`, so no turret or emitter fires bolts off the power grid.
- **Coil gauge** (`plasma_guns.dm`): `update_overlays()` and `worn_overlays()` add `[coil_glow_state]_[coil_step()]` plus its emissive; the energy gun's `update_icon_updates_onmob` element refreshes the inhand on every `update_appearance()` (fire, load, unload, spawn).
- **Effects** (`plasma_effects.dm`): splash by surface, wall glow (capped per z), floor soot (one per turf, capped globally through `GLOB.plasma_soot_decals`), gutter-out at max range, near-miss hiss and a distant firing sound for listeners past normal hearing range. Effects change no game state.
- **Supply** (`plasma_shop.dm`, `voidcrew/modules/trade/shop_catalog_*.dm`, `voidcrew/modules/loot/loot_guns.dm`): shop guns spawn with a full flask; loot uses the `/loot` subtypes (flask 0-50%).
- **Pirates** (`plasma_pirates.dm`): two `/datum/pirate_gun_loadout`s added to the zone weights by `plasma_pirate_gun_weights()` (yellow: pistol; red: both). Red-zone Director Prime and Chief Auditor carry a Furnace; their Old Furnace roll is dropped outside red zones in the `initialize_weapon_loot()` override.
- **Not built yet**: the barrel pinch (`plasma_pinch.dm` is a stub; gated on a blocking clip) and burn wound looks (`burn_wound_looks.dm`).

## Key files

- `voidcrew/modules/plasma_weapons/` — everything above, plus `icons/` and `sound/` with their `attributions.txt`
- `voidcrew/_DEFINES/plasma_weapons.dm` — every number
- `voidcrew/modules/unit_tests/voidcrew_plasma_*.dm`, `voidcrew_frontier_lasers.dm` — tests
- `tools/gear_catalog/ratings/guns.json` — the five ratings

## Related systems

- [[modules/npc_ships]] — pirate gun loadouts and boss loot; a rework of `/datum/pirate_gun_loadout` means re-porting `plasma_pirates.dm`
- [[modules/trade]] — outfitter and black market SKUs sell the guns and flasks
- [[modules/loot]] — gun pools carry the loot subtypes and the Old Furnace
- [[modules/gear_catalog]] — tier ratings and price bands checked in CI
- [[modules/gun_feel]] — the barrel pinch is meant to ride its barrel placement once both are merged
- [[modules/ship_saves]] — guns, flasks and soot are items and effects, so saves drop them; nothing here is a priced machine

## Status & known issues

- Status: `wip` (integrated, unit-tested, not playtested)
- [ ] Barrel pinch and burn wound looks are separate gated packages
- [ ] Bolt speed, fire delays and ash margins are playtest levers (design S14); the Furnace's 0.7 s fire delay was tuned with heat as the limiter
- [ ] The Old Furnace needs a new perk now that it is only more accurate
- Last meaningful change: 2026-11-16 (heat system removed; coils are an ammo gauge; rifle back to 12 shots a cartridge)

## Ideas / future work

- Flask rupture under EMP or fire

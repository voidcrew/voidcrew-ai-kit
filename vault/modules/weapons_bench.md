---
name: Weapon schematics
description: Blueprint-gated gun recipes in the ordinary tg crafting menu. Carry the schematic or neural-imprint it at an outpost; research prints the receiver part. Six guns.
type: feature
status: alpha
category: economy-supply
related: [Loot-economy, modules/loot, modules/trade, modules/research, plans/weapons-bench]
last-touched: 2026-09-07
---

# Weapon schematics

> Find an L6 SAW schematic in the red zone. While you carry it, the SAW shows up in your crafting menu. Research the receiver node, print the part at the protolathe, add a firing pin and plasteel, and craft the gun anywhere. Or burn the schematic into your memory at an outpost imprinter so nobody can steal it.

## Overview

The folder is still called `weapons_bench`, but the bench machine is gone. Blueprint guns are normal `/datum/crafting_recipe`s in the tg crafting menu (`/datum/component/personal_crafting`). The schematic only controls whether the recipe is visible. The techweb part node is the research clock. The firing pin is the per-gun cost.

Two ways to unlock a recipe:

1. **Carry the physical schematic** (`/obj/item/blueprint`) anywhere on you. It can be shared, sold or stolen.
2. **Neural imprint**: feed it to an outpost's `/obj/machinery/blueprint_imprinter`, pay a fee by tier, and the recipe binds to your ckey for the round (`GLOB.blueprint_imprints`). The scroll is destroyed.

The design tension: keep the paper (liquid, vulnerable) or burn it into memory (permanent, personal, the asset is gone).

## How it works

- **Visibility gate** — a VOID EDIT in `/datum/component/personal_crafting/proc/is_recipe_available()` (`code/datums/components/crafting/crafting.dm`) calls `is_blueprint_recipe_available()` for every `/datum/crafting_recipe/blueprint`. It passes on a ckey imprint or a matching `/obj/item/blueprint` in `get_all_contents()`.
- **Recipes** — `/datum/crafting_recipe/blueprint/gun/*` need the gun's `/obj/item/gun_part`, a `/obj/item/firing_pin` and sheets, plus screwdriver and wrench. No machinery requirement. Default craft time 10 s (SAW 45 s). Category "Weapons Ranged".
- **Crafted guns** — `/obj/item/gun/on_craft_completion()` replaces any faction-locked default pin with a plain `/obj/item/firing_pin`. `/obj/item/gun/ballistic/on_craft_completion()` removes the chambered round and default magazine, so ballistic guns arrive unloaded.
- **Schematic item** — `/obj/item/blueprint`: `recipe_type`, `schematic_name`, `tier` (`BLUEPRINT_TIER_GREEN/YELLOW/RED`, which tints the scroll and sets the imprint fee). Examine reads requirements off the live recipe.
- **Imprinter** — `/obj/machinery/blueprint_imprinter` (`voidcrew/modules/trade/blueprint_imprinter.dm`, tgui `BlueprintImprinter`). Slot a schematic into the open cradle, climb in, pay from loaded cash then the ID account. Fees: 750 / 1500 / 3000 cr by tier. 3 s channel. Indestructible; attacking it counts as outpost aggression.
- **Research** — each gun has a part node (design prints at the protolathe) and, for ballistic guns, a separate ammo node (tier 2). Ammo nodes let salvaged guns be fed without the receiver research.

| Gun | Tier | Part node prereq | Craft sheets | Ammo node prereq |
|---|---|---|---|---|
| C-20r SMG | yellow | Riot Suppression, tier 3 | 5 iron | C-20r part node |
| WT-550 | yellow | Riot Suppression, tier 3 | 5 iron | WT-550 part node |
| Laser carbine | yellow | Riot Suppression, tier 3 | 5 glass | none (recharger) |
| L6 SAW | red | Exotic Ammunition, tier 4 | 20 plasteel | Exotic + Automatic Ammunition |
| Anti-materiel rifle | red | Exotic Ammunition, tier 4 | 8 iron | sniper part node |
| Bulldog shotgun | red | Exotic Ammunition, tier 4 | 6 iron | Bulldog part node |

- **Where schematics come from** — zone loot themes (`voidcrew/modules/loot/themes/syndicate.dm`, `plunder.dm`, `research.dm`), the abandoned crate table (WT-550), and trader SKUs: the Undertow sells SAW, sniper and Bulldog at 5 vouchers; Quartermain sells C-20r and WT-550 at 3 vouchers and the carbine at 2 vouchers + 3000 cr. Quartermain also sells firing pins (250 cr).

## Key files

- `voidcrew/modules/weapons_bench/blueprint.dm` — schematic item, recipe base types, availability gate, `GLOB.blueprint_imprints`, pin swap and unload hooks, `/obj/item/gun_part`
- `voidcrew/modules/weapons_bench/guns/*.dm` — one file per gun: schematic, recipe, part, part and ammo designs, techweb nodes
- `voidcrew/modules/weapons_bench/icons/` — gun part sprites
- `voidcrew/modules/trade/blueprint_imprinter.dm` — neural imprinter
- `code/datums/components/crafting/crafting.dm` — the VOID EDIT availability hook
- `voidcrew/_DEFINES/trade.dm` (`BLUEPRINT_TIER_*`) and `voidcrew/_DEFINES/techweb_nodes.dm` (`TECHWEB_NODE_WEAPON_*`)
- `code/modules/unit_tests/voidcrew_blueprint_guns.dm` — blueprint gun tests

## Related systems

- [[modules/trade]] — outposts sell schematics and firing pins, and host the imprinter
- [[modules/loot]] — zone loot themes drop schematics
- [[modules/research]] — part and ammo nodes; generic ammunition nodes live there
- [[Loot-economy]] — the design this implements
- [[plans/weapons-bench]] — original plan (bench-based v1)

## Status & known issues

- Status: alpha. Not confirmed playtested end to end.
- [ ] The imprinter is only mapped at Waystation Halcyon and Quartermain Depot. The Undertow, which sells the red-tier schematics, has none.
- [ ] Full loop still needs a playtest: find or buy schematic → recipe visible (carried and imprinted) → research part → print → craft → pin swap → load ammo → fire.
- [ ] Placeholder sprites: the schematic is a tinted blueprint scroll; the imprinter has its own sprite in `voidcrew/modules/trade/icons/trade.dmi`.
- [ ] Balance untuned: imprint fees, sheet costs, voucher prices.
- Last meaningful change: 2026-09-07

## Ideas / future work

- Gear and armor schematic families. The recipe base is already generic.
- Exotic pin transplant (declare the pin in recipe `parts` and keep it, instead of consuming it).
- An imprint ledger UI listing your imprints (examine on the imprinter lists them today).
- Schematic display frames for shops.

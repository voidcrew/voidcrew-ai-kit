---
name: Mining
description: Small voidcrew tweaks to /tg/ mining. Survivor gear, WhiteSands flora, crew-owned fulton beacons, access-free ore redemption, express mining orders, and a custom tendril chest table.
type: feature
status: stable
category: economy-supply
related: [modules/cargo, modules/mob_spawn, modules/reagents, modules/overmap]
last-touched: 2026-09-07
---

# Mining

> Reskinned survivor gear, a few WhiteSands plants, and quality-of-life overrides so mining tools and consoles work on a multi-ship server.

## Overview

Mining on Voidcrew is mostly stock /tg/. The bulk of the loop (ore, the redemption machine, the mining vendor, tendrils and megafauna) lives upstream in `code/modules/mining/`. This module holds only voidcrew's additions and overrides: a survivor outfit, ported WhiteSands flora, and a handful of edits that fit upstream mining machinery to a galaxy of separate crews.

## How it works

- **Survivor gear** (`equipment/explorer_gear.dm`) — `/obj/item/clothing/suit/hooded/explorer/survivor` and its hood. Fire-proof, modest armor, `slowdown = -0.3`, voidcrew icons. Sold via cargo exports (`/datum/export/survivor_suit` 1000 cr, `/datum/export/survivor_hood` 300 cr in `voidcrew/modules/cargo/exports.dm`) and worn by the wasteland hermits (human NPCs since 2026-11-08, so their suits are locked gear and no longer loot; one wasteland ruin map still places a suit).
- **WhiteSands flora** (`lavaland/ash_flora.dm`) — `/obj/structure/flora/ash/whitesands/{fern,fireblossom,puce}` using `voidcrew/icons/obj/lavaland/newlavalandplants.dmi`, plus matching produce and `/obj/item/seeds/lavaland/whitesands/*` seeds. Planet mapgen places the puce crystal in jungle, snow and wasteland biomes and icemoon caves; fern and fireblossom only appear in the lavaland cave generator. Only the puce seed has a live reagent (`/datum/reagent/medicine/puce_essence`); the fern and fireblossom `reagents_add` lines are commented out. See Status for problems with this file.
- **Crew-owned fulton beacons** (`edits/fulton.dm`) — upstream puts every extraction beacon on one global list, so any pack on the network could route salvage to any beacon. Here `/obj/structure/extraction_point` records the deploying crew (`owner_team_ref`, the ship team if deployed aboard your own ship) and mind (`owner_mind_ref`). Locked beacons (`beacon_locked`, default on) are hidden from other crews' packs; the owner right-clicks to toggle crew-only / open. `fulton_core/attack_self` and `extraction_pack/attack_self` are replaced (no parent call) to set ownership and filter the link menu; `extraction_pack/interact_with_atom` blocks a pack that was linked by a crewmate and handed to an outsider. Unclaimed beacons (mapped, admin-spawned) are open to anyone.
- **Rescue hook on the Mining tab** (`edits/order_consumables.dm`) — moves `/datum/orderable_item/consumables/rescue_hook` (the chasm rescue rod) into the mining category at 350 points.
- **Access-free ore redemption** (`lavaland/edits/machine_redemption.dm`) — `/obj/machinery/mineral/ore_redemption/Initialize` clears `req_access`, so anyone aboard can cash in ore.
- **Express mining orders** (`lavaland/edits/mining_order.dm`) — `/obj/machinery/computer/order_console/mining` forces `forced_express = TRUE`, so mining vendor orders skip the cargo-shuttle queue.
- **Tendril chest table** (`lavaland/edits/necropolis_chests.dm`) — `/obj/structure/closet/crate/necropolis/tendril/Initialize` rolls `rand(1,19)` over a curated list (shared storage, soulstone, godeye, gauntlets, modkit discs, berserker suit, immortality talisman, memento mori and so on) and sets `spawned_loot`. The old unreachable `loot == 29` branch was fixed to `19`, so memento mori can now drop.

## Key files

- `voidcrew/modules/mining/equipment/explorer_gear.dm` — survivor suit and hood
- `voidcrew/modules/mining/lavaland/ash_flora.dm` — WhiteSands flora, produce, seeds
- `voidcrew/modules/mining/edits/fulton.dm` — crew-owned extraction beacons
- `voidcrew/modules/mining/edits/order_consumables.dm` — rescue hook moved to the Mining tab
- `voidcrew/modules/mining/lavaland/edits/machine_redemption.dm` — ore redemption without access
- `voidcrew/modules/mining/lavaland/edits/mining_order.dm` — forced express delivery
- `voidcrew/modules/mining/lavaland/edits/necropolis_chests.dm` — custom tendril chest loot

## Related systems

- [[modules/cargo]] — `exports.dm` prices the survivor suit and hood; the mining order console is a sibling supply path.
- [[modules/mob_spawn]] — the hermit corpse outfits wear the survivor suit.
- [[modules/reagents]] — defines `puce_essence`, the puce crystal's reagent.
- [[modules/overmap]] — planet biomes and cave generators (`voidcrew/datums/mapgen/`) are what actually place the WhiteSands flora.

## Status & known issues

- Status: `stable` — small edits; the fulton and rescue-hook changes arrived in the 2026-09-07 merge.
- [ ] **WhiteSands flora likely render invisible.** The subtypes set `icon_state` but not `base_icon_state`, and upstream `/obj/structure/flora/ash/Initialize()` rewrites `icon_state` to `"[base_icon_state][rand(1, 4)]"`, which becomes `l_mushroom1`–`4`. Those states do not exist in `newlavalandplants.dmi`. Needs an in-game check.
- [ ] **WhiteSands flora harvest the wrong product.** They inherit upstream `product_types` (mushroom shavings). The voidcrew produce types sit on the defunct `/obj/item/reagent_containers/food/snacks/grown/...` path, so they are not real food, and nothing places the WhiteSands seeds. The `consume()` proc this file adds to `/obj/structure/flora/ash` has no callers.
- [ ] The tendril chest override spawns loot at `Initialize` and sets `spawned_loot`, which also bypasses upstream's skeleton-key lock (`before_open()` only locks while `spawned_loot` is FALSE). TODO: needs human input on whether key-free chests are intended.
- [ ] Fern and fireblossom `reagents_add`, and the puce `genes`, are still commented out. TODO: needs human input on whether that is deliberate.
- Last meaningful change: 2026-09-07

## Ideas / future work

- Port the WhiteSands flora to current tg flora vars (`base_icon_state`, `number_of_variants`, `product_types`) and move the produce to `/obj/item/food/grown`.
- Decide whether the tendril chest should respect the skeleton key.

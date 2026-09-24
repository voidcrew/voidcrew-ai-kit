---
name: Food And Drinks
description: Sandblast Sarsaparilla bottle line ported from WhiteSands. Sealed bottles you uncap by hand, a six-bottle wooden crate, and a 1% collectible sandstar.
type: feature
status: wip
category: bio-medical
related: [modules/reagents, modules/mob]
last-touched: 2026-09-07
---

# Food And Drinks

> Voidcrew's food/drink module is a single bottled-soda line: Sandblast Sarsaparilla, a sealed wooden crate of six, and a rare collectible star under the cap.

## Overview

The module folder holds one file, `drinks/bottles.dm`, ported from WhiteSands. It gives wasteland ruins and cave loot a flavored soda that heals like the other "molten bubbles" drinks. Most of voidcrew's other drink content (for example the `sunset_sarsaparilla` cocktail) lives in `voidcrew/modules/chemistry/`, not here.

It defines:

- A sealed sarsaparilla bottle holding 50u of `/datum/reagent/medicine/molten_bubbles/sand` (defined in the reagents module).
- `/obj/item/sandstar`, a gold-material collectible ("collect enough of these") with no mechanic behind it.
- `/obj/item/storage/bottles`, a wooden bottle crate, and a `sandblast` subtype that spawns with six sealed bottles.

## How it works

**The bottle** (`/obj/item/reagent_containers/cup/glass/bottle/sarsaparilla`) spawns with `reagent_flags = null`, which is what "the cap is on" means: you cannot drink or pour it. Using it in hand (`attack_self`) plays the can-open sound, sets `OPENCONTAINER` on `reagents.flags`, and has a 1% chance to put a sandstar in your hand. After that it is an ordinary open bottle. `examine` shows whether the cap is still sealed. The check reads `is_drainable()` (live reagent flags), not `reagent_flags`, which is only the initial value.

**The sandstar** uses `voidcrew/icons/obj/items_and_weapons.dmi`, costs 200 gold as material, and has `custom_price = 100`. Nothing consumes it.

**The crate** (`/obj/item/storage/bottles`) is only half ported. The storage config (six bottles, bottle-only whitelist, locked while sealed), the icon-state update and the crowbar-to-unseal flow are all still commented out. In practice it is a plain bulky storage item using the default storage datum. The `sealed` var only drives the examine hint. The `sandblast` subtype's `PopulateContents()` does run, so a fresh crate holds six bottles and can be opened freely.

**Where they appear:** loose bottles are mapped in five wasteland surface ruins (camp adobe, camp drugstore, camp saloon, convenience store, waterplant). The `sandblast` crate is in the loot table of `/obj/structure/spawner/cave` (`voidcrew/objects/structures/spawner.dm`), the wasteland and beach cave dens.

## Key files

- `voidcrew/modules/food_and_drinks/drinks/bottles.dm` — bottle, sandstar, crate, all in one file
- `voidcrew/modules/reagents/chemistry/reagents/medicine_reagents.dm` — `/datum/reagent/medicine/molten_bubbles/sand`, the bottle's contents
- `voidcrew/objects/structures/spawner.dm` — cave-den loot table that drops the crate

## Related systems

- [[modules/reagents]] — defines the `molten_bubbles/sand` reagent the bottle is filled with.
- [[modules/mob]] — the cave dens that drop the crate spawn the wasteland cave bears defined there.

## Status & known issues

- Status: `wip` — incomplete WhiteSands port. The bottle works end to end (uncap restored in the 2026-09-07 merge); the crate does not.
- [ ] Crate examine tells players to pry it open with a crowbar, but `crowbar_act` is commented out and `sealed` never blocks access. The text is misleading.
- [ ] Crate storage limits and whitelist are commented out, so it holds whatever the default storage datum allows, not six bottles.
- [ ] Crate `update_icon_state` is commented out, so the `sandblast` crate always shows its sealed sprite, even empty.
- [ ] The sandstar "collect enough of these" payoff was never built. TODO: needs human input on whether a collection reward is wanted.
- Last meaningful change: 2026-09-07

## Ideas / future work

- Port the crate to tg's current `atom_storage` API (six-bottle limit, locked while sealed, crowbar to unseal).
- A sandstar collection reward, or cut the flavor text.
- Grow this into a real food/drink module, or fold the bottle into `voidcrew/modules/chemistry/` where the other voidcrew drinks live.

---
name: Clothing
description: Voidcrew clothing items (mostly the SolGov set) plus small overrides to upstream eyewear and gloves
type: feature
status: stable
category: crew-rp
related: [modules/outfits, modules/mob]
last-touched: 2026-09-07
---

# Clothing

> A small folder of custom clothing subtypes, mostly the SolGov uniform set, plus two overrides of upstream items: welding-rated sunglasses and a no-op yellow-glove line.

## Overview

The bulk of this folder is the SolGov (Solar Government / TerraGov) faction set: fatigues, an elite jumpsuit, formal uniforms, an officer's cap, a helmet, a plasmaman envirosuit and envirohelm, an armor vest with an inspector variant, and a waistcoat accessory. These items only set `name`, `desc`, icons and a few flags. They have no special behaviour. In the world they show up on SolGov corpse spawners and in the SolGov crash ruin on wasteland planets.

The folder also overrides two upstream items. Sunglasses (and the sunglasses-style HUDs) are welding-rated again, so crews can do hull repair without a welding mask. Yellow gloves carry a leftover `clothing_traits = null` line that does nothing.

## How it works

Files mirror `/tg/`'s `code/modules/clothing/` slot layout:

- `glasses/sunglasses.dm` — sets `flash_protect = FLASH_PROTECTION_WELDER` on `/obj/item/clothing/glasses/sunglasses` and on the health, diagnostic and security HUD sunglasses plus `hud/spacecop`. Tint stays at 1. The tintless security chameleon HUD is left alone on purpose. Added 2026-09-07.
- `gloves/insulated.dm` — sets `clothing_traits = null` on `/obj/item/clothing/gloves/color/yellow`. Upstream yellow gloves set no `clothing_traits`, so this is a no-op. They still insulate through `siemens_coefficient = 0`.
- `head/helmet.dm` — `/obj/item/clothing/head/helmet/solgov`, `/obj/item/clothing/head/solgov` officer's cap and its `terragov` recolour, and `/obj/item/clothing/head/helmet/space/plasmaman/solgov`.
- `suits/armor.dm` — `/obj/item/clothing/suit/armor/vest/solgov` and `/rep` (inspector). The `Initialize` override only calls the parent. Its `allowed` line is commented out.
- `under/accessories.dm` — `/obj/item/clothing/accessory/waistcoat/solgov`.
- `under/solgov.dm` — `/obj/item/clothing/under/solgov` fatigues plus `/elite`, `/formal`, `/formal/terragov`, and `/obj/item/clothing/under/plasmaman/solgov`.

Sprites live in `voidcrew/icons/obj/clothing/` (item) and `voidcrew/icons/mob/clothing/` (worn).

## Key files

- `voidcrew/modules/clothing/glasses/sunglasses.dm` — welding-rated sunglasses
- `voidcrew/modules/clothing/under/solgov.dm` — SolGov uniforms and plasmaman envirosuit
- `voidcrew/modules/clothing/head/helmet.dm` — SolGov helmets and caps
- `voidcrew/modules/clothing/suits/armor.dm` — SolGov armor vests
- `voidcrew/modules/clothing/under/accessories.dm` — SolGov waistcoat
- `voidcrew/modules/clothing/gloves/insulated.dm` — no-op yellow glove override
- `voidcrew/modules/mob/living/simple_animal/corpse.dm` — SolGov corpse outfits that use this gear

## Related systems

- [[modules/mob]] — `/datum/outfit/solgov/*corpse` and the SolGov corpse spawners in the mob module are the main users of the SolGov set.
- [[modules/outfits]] — Voidcrew outfit datums; none of the job outfits currently equip SolGov gear.
- `_maps/voidcrew/RandomRuins/WastelandRuins/wasteland_surface_solgovcrash.dmm` — a wasteland ruin that places SolGov uniforms, helmet and vest as loot.

## Status & known issues

- Status: stable
- [ ] `gloves/insulated.dm` does nothing. Delete it, or restore whatever it was meant to strip. TODO: needs human input on the original intent.
- [ ] Commented-out `allowed |= list(...)` in the SolGov vest's `Initialize` references `/terra` guns that do not exist. Dead code.
- Last meaningful change: 2026-09-07 (sunglasses made welding-rated)

## Ideas / future work

- Cover other factions with their own clothing sets (only SolGov has dedicated items here).
- Move the item overrides (sunglasses, gloves) to `voidcrew/edits/` since they change upstream items rather than add new ones.

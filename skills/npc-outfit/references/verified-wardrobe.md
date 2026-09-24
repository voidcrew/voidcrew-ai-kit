# Verified wardrobe pools

Items verified in tg-voidcrew on 2026-08-04 (definition found + worn look
checked). Re-verify file:line before use — upstream moves clothing files —
but the LOOK notes stay trustworthy unless the sprite changed.

## Dark / grungy / street

| Slot | Path | Worn look |
|---|---|---|
| uniform | `/obj/item/clothing/under/syndicate/scrubs` | "tactical scrubs" — deep burgundy surgical scrubs (`scrubswine`), dark + medical |
| uniform | `/obj/item/clothing/under/syndicate` | black tactical turtleneck + camo cargo pants |
| suit | `/obj/item/clothing/suit/jacket/leather` | black street leather jacket |
| suit | `/obj/item/clothing/suit/jacket/bomber` | worn bomber jacket |
| gloves | `/obj/item/clothing/gloves/latex/coroner` | BLACK latex (`latex_black`, greyscale `#15191a`) — the only dark latex |
| gloves | `/obj/item/clothing/gloves/fingerless` | plain black fingerless |
| shoes | `/obj/item/clothing/shoes/jackboots` | black combat boots |
| head | `/obj/item/clothing/head/utility/surgerycap/black` | black surgery cap, face fully visible |
| glasses | `/obj/item/clothing/glasses/hud/diagnostic` | small orange-lens robotics HUD; eyes readable |
| glasses | `/obj/item/clothing/glasses/hud/diagnostic/night` | chunkier NV-goggle version |
| neck | `/obj/item/clothing/neck/stethoscope` | classic stethoscope drape |
| belt | `/obj/item/storage/belt/utility/full` | brown toolbelt; `content_overlays = TRUE` so the auto-filled tools visibly stick out |
| mask | `/obj/item/cigarette` | unlit cig on the lip (`slot_flags = ITEM_SLOT_MASK`); does NOT hide face |

## Trade / labor / service (verified 2026-08-05, outpost pass)

| Slot | Path | Worn look |
|---|---|---|
| uniform | `/obj/item/clothing/under/costume/buttondown/slacks` | greyscale shirt+slacks, cream/orange default |
| uniform | `/obj/item/clothing/under/costume/buttondown/slacks/service` | same cut preset white shirt + black pants |
| uniform | `/obj/item/clothing/under/suit/tan` | tan casual suit |
| uniform | `/obj/item/clothing/under/rank/cargo/qm` | brown dress shirt, black slacks |
| uniform | `/obj/item/clothing/under/misc/overalls` | laborer's denim overalls |
| uniform | `/obj/item/clothing/under/rank/rnd/roboticist` | slimming black industrial jumpsuit |
| uniform | `/obj/item/clothing/under/rank/civilian/cookjorts` | grilling shorts |
| suit | `/obj/item/clothing/suit/apron` | **BRIGHT ROYAL BLUE** apron, not brown |
| suit | `/obj/item/clothing/suit/apron/chef` | dull white apron |
| suit | `/obj/item/clothing/suit/apron/waders` | brown leather bib waders w/ straps |
| suit | `/obj/item/clothing/suit/hazardvest` | orange hi-vis vest, emissive stripes |
| suit | `/obj/item/clothing/suit/jacket/miljacket` | dark olive canvas field jacket |
| suit | `/obj/item/clothing/suit/costume/gothcoat` | black coat over dark red shirt (HIDEBELT) |
| suit | `/obj/item/clothing/suit/toggle/jacket/sweater` | greyscale sweater jacket, `#414344` dark grey |
| suit | `/obj/item/clothing/suit/toggle/labcoat/mad` | **GREEN** labcoat (`labgreen`) — the one non-white coat |
| suit | `/obj/item/clothing/suit/jacket/puffer/vest` | rubbery water-resistant puffer vest |
| suit | `/obj/item/clothing/suit/costume/pirate` | brown/tan pirate coat |
| accessory | `/obj/item/clothing/accessory/waistcoat` | `#414344` waistcoat; `minimize_when_attached = FALSE` so it renders full. Needs a uniform or it warns and drops |
| head | `/obj/item/clothing/head/flatcap` | greyscale `#8F7654` tan flat cap |
| head | `/obj/item/clothing/head/beret/militia` | `#43523d` green beret + grey badge |
| head | `/obj/item/clothing/head/utility/hardhat/orange` | orange hard hat, `flags_inv = 0` (face clear) |
| head | `/obj/item/clothing/head/utility/head_mirror` | quack's head mirror, `body_parts_covered = NONE` |
| head | `/obj/item/clothing/head/soft/fishing_hat` | battered angler's hat |
| head | `/obj/item/clothing/head/costume/rice_hat` | straw conical hat |
| head | `/obj/item/clothing/head/costume/pirate/bandana` | pirate bandana, face clear |
| head | `/obj/item/clothing/head/soft/black`, `/red`, `/orange` | plain baseball caps |
| glasses | `/obj/item/clothing/glasses/regular` | thin prescription frames |
| glasses | `/obj/item/clothing/glasses/science` | purple chem goggles |
| glasses | `/obj/item/clothing/glasses/meson/engine` | chunky engineering scanner goggles |
| gloves | `/obj/item/clothing/gloves/latex/nitrile` | `#99eeff` pale blue nitrile |
| gloves | `/obj/item/clothing/gloves/cargo_gauntlet` | `#2f2e31` dark hauling gauntlets |
| gloves | `/obj/item/clothing/gloves/botanic_leather` | brown leather, non-greyscale |
| gloves | `/obj/item/clothing/gloves/fishing` | athletic fishing gloves |
| shoes | `/obj/item/clothing/shoes/workboots` | brown lace-up work boots |
| shoes | `/obj/item/clothing/shoes/galoshes` | yellow rubber boots |
| neck | `/obj/item/clothing/neck/necklace/dope/merchant` | gold bling chain (`bling`) |
| hand props | `/obj/item/reagent_containers/cup/glass/coffee`, `/obj/item/reagent_containers/cup/glass/drinkingglass`, `/obj/item/reagent_containers/cup/watering_can/wood`, `/obj/item/kitchen/spoon/soup_ladle`, `/obj/item/kitchen/tongs`, `/obj/item/fishing_rod`, `/obj/item/healthanalyzer`, `/obj/item/multitool`, `/obj/item/weldingtool`, `/obj/item/claymore/cutlass` | all verified to exist |

## Traps (look nothing like their name suggests)

- `/obj/item/clothing/suit/apron/surgical` — sterile BLUE, reads clean hospital.
- `/obj/item/clothing/suit/apron` — the *plain* apron is bright royal blue too. There
  is NO brown/leather work apron in the tree; `apron/waders` is the closest.
- `/obj/item/clothing/head/utility/hardhat/welding` (and `/up`) — base sets
  `flags_inv = HIDEEYES|HIDEFACE|HIDESNOUT`. The `/up` subtype only clears them via
  an `Initialize()` visor toggle; don't gamble a talking NPC's face on it. Use the
  plain `/obj/item/clothing/head/utility/hardhat/*` (`flags_inv = 0`) instead.
- All labcoats (`code/modules/clothing/suits/labcoat.dm`) — bodies ~`#EEEEEE`
  near-white.
- `/obj/item/clothing/mask/surgical` — sets HIDEFACE; kills a talking NPC.
- Anything greyscale: the worn color comes from `greyscale_colors`, not the
  icon; always read that var.

## Wire-up patterns

- Trader stall: `trader_outfit = /datum/outfit/<slug>` on the
  `/datum/outpost_shop`; datum defined inline in the same catalog file.
- Held prop: `r_hand = /obj/item/...` renders in the NPC snapshot
  (`apply_dynamic_human_appearance` supports hands). One prop max; it should be
  trade-diagnostic (health analyzer, ledger, tongs), not a weapon, unless the
  NPC is muscle.
- Outfit datum fields: `code/datums/outfit.dm` — `uniform, suit, gloves, shoes,
  head, mask, glasses, neck, ears, belt, back, l_pocket, r_pocket, l_hand,
  r_hand`.

## Existing custom outfits (precedent)

Every outpost NPC had a custom fit as of 2026-08-05. Re-derive with
`grep -rn "trader_outfit = " voidcrew/` before assuming the list is current. Paths
are relative to `voidcrew/modules/`.

| NPC | Outfit datum | File |
|---|---|---|
| Barnaby (Halcyon) | `/datum/outfit/halcyon_barnaby` | `trade/shop_catalog_general.dm` |
| Vex (Undertow) | `/datum/outfit/undertow_vex` | `trade/shop_catalog_black_market.dm` |
| Sarge (Quartermain) | `/datum/outfit/quartermain_sarge` | `trade/shop_catalog_outfitter.dm` |
| Dram (The Dregs) | `/datum/outfit/dregs_dram` | `trade/shop_catalog_black_market_vendors.dm` |
| Sawbones (Clinic) | `/datum/outfit/clinic_sawbones` | `trade/shop_catalog_black_market_vendors.dm` |
| Fern (Potting Shed) | `/datum/outfit/potting_shed_fern` | `trade/shop_catalog_general_vendors.dm` |
| Pike (Bait & Tackle) | `/datum/outfit/bait_shop_pike` | `trade/shop_catalog_general_vendors.dm` |
| Roux (Chowder Pot) | `/datum/outfit/chowder_pot_roux` | `trade/shop_catalog_diner.dm` |
| Boffin (Skunkworks) | `/datum/outfit/skunkworks_boffin` | `trade/shop_catalog_outfitter_vendors.dm` |
| Wick (Fitting Bay) | `/datum/outfit/fitting_bay_wick` | `trade/shop_catalog_suit_vendor.dm` |
| base-class fallback | `/datum/outfit/outpost_trader_generic` | `trade/shop.dm` |
| mechanic (loiterer) | `/datum/outfit/outpost_mechanic` | `trade/outpost_amenities.dm` |
| dockhand (loiterer) | `/datum/outfit/outpost_dockhand` | `trade/outpost_amenities.dm` |
| cantina bartender (loiterer) | `/datum/outfit/outpost_cantina_bartender` | `trade/outpost_amenities.dm` |
| off-duty pirate (loiterer) | `/datum/outfit/outpost_off_duty_pirate` | `trade/outpost_amenities.dm` |

Also custom: Splice (`cyberware/ripperdoc_catalog.dm`,
`/datum/outfit/ripperdoc_splice`) and the Lanista
(`colosseum/colosseum_shop.dm`, `/datum/outfit/colosseum_lanista`).

**Loiterer wire-up:** `/mob/living/basic/outpost_loiterer` takes
`var/outfit_path` → `apply_dynamic_human_appearance(outfit_path = ...)`. Upstream's
`/mob/living/basic/trader` (`code/modules/mob/living/basic/trader/trader.dm`) builds
its look from a corpse spawner via `spawner_path` instead; don't confuse the two.

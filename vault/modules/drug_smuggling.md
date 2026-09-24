---
name: Drug smuggling ("Street Chemistry")
description: Black-market-only drug-run mission — rolled recipes, ingredients gathered across biomes, a hidden lab with three TGUI minigames, a 50% NT customs patrol, top-of-curve payout
type: feature
status: alpha
category: economy-supply
related: [modules/missions, modules/trade, modules/npc_ships, modules/overmap]
last-touched: 2026-09-07
---

# Drug smuggling — "Street Chemistry"

> The hardest, highest-paying contract in the game: take a generated drug recipe from Vex, gather ingredients across three biomes, cook the batch in a hidden lab through three skill minigames, and run the product home past a 50% chance of a Nanotrasen customs patrol.

## Overview

A mission posted only on Vex's contract board at the Undertow Exchange (the black market outpost). Each offer carries its own recipe: a generated street-name drug needing three ingredients from a 10-item pool, each tied to a planet biome, so every run routes differently. A hidden drug-lab space ruin ("Duster's Kitchen") spawns for the mission. Product purity, the payout multiplier, is earned through the minigames. The ride home may be contested by an NT customs corvette running the full pirate combat stack.

It is meant to sit at the top of the payout curve: base 4,000–5,000 cr, a compressed zone multiplier (yellow ×1.5, red ×2.0), purity (street ×0.7, pure ×1.0, primo ×1.4), plus 3–5 trade vouchers.

## How it works

Player loop:

1. **Accept** at Vex. A formula chip spawns at the mission pad. Three ingredient sites are pinned on planets of three different biomes (from the planets actually present this round), with helm waypoints, collected in any order. The lab ruin spawns in the contract's zone band.
2. **Gather**: each site field-spawns when its planet loads (cache prop, ingredient, dressing, light guard). Scooping the ingredient into a bag counts (`COMSIG_ITEM_STORED`). Losing an ingredient fails the mission (`MISSION_QUEST_LOST_FAIL`).
3. **Cook** at the lab, three machines in order. Each station gets 3 attempts with score caps 100/75/50. Combined 0–300 score sets purity (pure ≥150, primo ≥240).
   - Mixer: bank ingredients, then repeat flashed hopper sequences. Server-authoritative.
   - Catalyst: 4-lane rhythm chart built from the recipe seed. Client-side, validated on the server.
   - Crystallizer: move a tray across 5 columns to catch pure crystals and dodge tainted ones. Client-side, validated on the server.
   - Botched attempts (score under 40) roll hazards: sparks, fire or a caustic cloud at the mixer, an electrical jolt at the catalyst, fire or a small explosion at the crystallizer. Hazards hurt people, never the batch.
4. **Customs roll**: on final commit, `prob(DRUG_COP_CHANCE)` (50) dispatches the NT patrol "NTSV Vigilant" 4–6 tiles away. It hails first: pay a fine (40% of mission value, clamped 1,000–20,000) or surrender the product (mission fails). Refusing leads to interdiction, ship combat, NT boarding waves and a boss. The patrol re-engages after the quarry docks and takes off again, and breaks off after 4 minutes with no target. When disabled it warps out with no loot or claim.
5. **Deliver** the product to Vex in person. Credits × zone × purity, plus vouchers (3 base, +1 red zone, +1 primo).

Architecture:

- `recipe.dm` — `/datum/drug_recipe`: seeded xorshift32 RNG, street-name generator, picks three present biomes and one ingredient each, and builds deterministic charts for all three minigames.
- `mission.dm` — `/datum/mission/drug_run` (`weight = 0`, `mission_limit = 1`, 60 min, compressed `apply_zone_scaling()`) and `/datum/ingredient_site`, which owns its own planet mission target. The lab is raised at accept using the rumor-chart reveal steps, marked `mission_locked`, and targeted through `/datum/mission_target/space_ruin/prespawned`. Other contracts skip `mission_locked` ruins.
- `lab_session.dm` — `/datum/drug_lab_session`. The batch state lives on the mission; machines are stateless views and re-bind when the ruin reloads. Client-side results are checked with a single-use nonce, a wall-time floor against chart length, count reconciliation and per-attempt caps.
- `machines.dm` — `/obj/machinery/drug_lab` with `/mixer`, `/catalyst` and `/crystallizer`, plus their hazards.
- `objectives.dm` — `gather_ingredients` → `drug_cook` → `deliver/bound/drug_product`.
- `product.dm`, `ingredients.dm` — the product (a `/obj/item/mission_recovery` subtype, so binding and the cryo/quest-atom guards apply) and the ten ingredients.
- `lab_ruin.dm` — `/datum/map_template/ruin/space/drug_lab` for `_maps/voidcrew/RandomRuins/SpaceRuins/drug_lab.dmm`.
- The NT patrol lives in the NPC ships module: `voidcrew/modules/npc_ships/code/faction_pirates/nt_patrol.dm` (`/obj/structure/overmap/ship/npc/pirate/nt_patrol`, `/datum/nt_patrol_director`, `dispatch_nt_patrol()`) and `voidcrew/mapping/shuttles/nt_patrol.dm`. It uses `hostile = FALSE`, `zone_confined = FALSE` and a `fixed_item_demand` negotiation hook.
- Go-live switch: `/datum/mission/drug_run = 20` in the black market shop's `extra_offer_mix` (`voidcrew/modules/trade/shop_catalog_black_market.dm`).

## Key files

- `voidcrew/modules/drug_smuggling/` — recipe, mission, lab session, machines, objectives, product, ingredients, lab ruin datum, icons
- `voidcrew/_DEFINES/drug_smuggling.dm` — purity thresholds, payout multipliers, station geometry, attempt caps, customs and hazard tuning, `DRUG_COP_FORCE_ROLL` debug define
- `voidcrew/modules/npc_ships/code/faction_pirates/nt_patrol.dm` — the customs corvette and hunt director
- `_maps/voidcrew/RandomRuins/SpaceRuins/drug_lab.dmm` — the lab ruin
- `tgui/packages/tgui/interfaces/DrugLabMixer.tsx`, `DrugLabCatalyst.tsx`, `DrugLabCrystallizer.tsx`, `common/drugLab.ts` — minigame UIs
- `code/modules/unit_tests/voidcrew_drug_recipe.dm`, `voidcrew_drug_lab.dm` — recipe determinism and forged-result rejection

## Related systems

- [[modules/missions]] — this is a mission subtype; reuses shell objectives, field spawns, quest-atom binding and zone scaling (overridden).
- [[modules/trade]] — posted and turned in at Vex's black market board; pays credits and trade vouchers.
- [[modules/npc_ships]] — the NT patrol reuses the pirate stack (AI, holopad negotiation, boarding phases) with the `zone_confined` hunter seam.
- [[modules/overmap]] — on-demand space-ruin spawn and the `mission_locked` persistence gate.

## Status & known issues

- Status: alpha. TODO: needs human input on whether the full loop (both customs paths) has been playtested live since #123.
- [ ] Catalyst and Crystallizer are client-trusted within server bounds. Reopening the window mid-attempt replays the chart on the same nonce (a free in-attempt do-over, inside the ceiling).
- [ ] Surrender matching is `istype` on the product type, not the bound instance. Only matters if two drug runs overlap, which `mission_limit = 1` prevents on boards.
- [ ] The NT boss is a pirate-faction boss subtype because the boarding code expects one. Flavour is pure NT.
- [ ] Deferred: a deeper police system (heat, wanted levels). `warp_out()` in `nt_patrol.dm` is the seam.
- Last meaningful change: 2026-09-07 (landed on master in #123)

## Ideas / future work

- Police/heat system: repeat offenders get bigger patrols, wanted levels, outpost lockouts.
- Recipe rarity tiers (4-ingredient "designer" recipes for higher primo ceilings).
- Reputation with Vex unlocking rarer contracts.

---
name: Reagents
description: Legacy WhiteSands-era medicine reagents (trophazole, rhigoxane, thializid, puce, lavaland extract, skeleton's boon, molten bubbles); only two are obtainable in play.
type: feature
status: stable
category: bio-medical
related: [modules/food_and_drinks, modules/mining, modules/surgery, modules/nanites]
last-touched: 2025-08-09
---

# Reagents

> A single file of custom medicine reagents carried over from older WhiteSands content. Most have no recipe or source; the puce crystal essence and the Sandblast Sarsaparilla soda are the ones players actually meet.

## Overview

The module is one file of `/datum/reagent/medicine/*` datums: a brute healer that synergises with food, a cooling burn spray, a prodrug/antidote pair, legion-core dust, puce-crystal toxin purgers, a lavaland extract, a bone strengthener, and the "molten bubbles" soft-drink line.

Only two are reachable without admin tools:

- **Pucetylline essence** comes from puce crystals. The `/obj/structure/flora/ash/whitesands/puce` flora spawns in the jungle, snow and wasteland planet biomes, and the puce seed carries `reagents_add = list(/datum/reagent/medicine/puce_essence = 0.10)` (`voidcrew/modules/mining/lavaland/ash_flora.dm`).
- **Sandblast Sarsaparilla** (`molten_bubbles/sand`) fills the `/obj/item/reagent_containers/cup/glass/bottle/sarsaparilla` bottles from [[modules/food_and_drinks]], placed in wasteland camp ruins and packed six to a sarsaparilla bottle crate, which one of the random loot spawner tables in `voidcrew/objects/structures/spawner.dm` can roll.

No chemical reaction, dispenser, vendor or map produces the rest. They exist for admin spawning and for any future recipes.

Several reagents keep large commented-out blocks (soulus expose/life/overdose, thializid IV transfer). These are carry-overs whose original behaviour was disabled while the datum was kept.

## How it works

Each entry uses the standard /tg/ reagent hooks: `on_mob_life` for the per-tick effect, `overdose_process` above threshold, `expose_mob`/`expose_atom` for contact, and `on_mob_end_metabolize` to clean up traits or colours. The procs use the older signatures and fixed per-tick amounts (no `seconds_per_tick` scaling).

- **Trophazole** — heals 1.5 brute per tick. Ingesting it converts a little of it into upstream `metafactor`, so taking it with food heals more. Overdose deals brute.
- **Rhigoxane** — heals burn and cools the body. As a VAPOR spray it cools hard, removes fire stacks and extinguishes the target.
- **Thializid → Oxalizid** — both purge toxins and heal toxin damage at a liver cost. Thializid overdose adds oxalizid directly. Oxalizid overdose gives a `/datum/brain_trauma/mild/muscle_weakness` that is deleted when the reagent leaves. The IV-transfer conversion is commented out, so overdose is the only conversion path.
- **Soulus / Purified Soulus** — legion-core dust. All behaviour is commented out; the datums remain so puce essence has a type to purge.
- **Puce Essence / Chartreuse Solution** — toxin purgers that tint the patient (and any non-carbon they splash). Overdose makes the tint permanent (`FIXED_COLOUR_PRIORITY`); chartreuse overdose also adds drugginess. Puce essence strips soulus from the patient.
- **Lavaland Extract** — small brute/burn/toxin heal (plus oxygen in crit) and `TRAIT_NOLIMBDISABLE` while present. Overdose has a 2% per-tick chance to deal 200 stamina damage to a random limb.
- **Skeleton's Boon** — grants `TRAIT_NEVER_WOUNDED`; plasmamen get +33 and skeletons +20 melee and bullet physiology armour, rolled back on end of metabolism. Overdose swaps to `TRAIT_EASILY_WOUNDED`.
- **Molten Bubbles** (+ `plasma` and `sand` variants) — small limb heal each tick, and pulls body temperature toward normal from either side.

## Key files

- `voidcrew/modules/reagents/chemistry/reagents/medicine_reagents.dm` — every reagent above (the whole module)
- `voidcrew/modules/mining/lavaland/ash_flora.dm` — puce flora and seed (source of puce essence)
- `voidcrew/modules/food_and_drinks/drinks/bottles.dm` — Sandblast Sarsaparilla bottle and bottle crate (source of `molten_bubbles/sand`)

## Related systems

- [[modules/food_and_drinks]] — its sarsaparilla bottles are filled with `molten_bubbles/sand`; opening one has a 1% chance to drop a Sandblast Star.
- [[modules/mining]] — the WhiteSands ash flora in that module is where puce essence comes from.
- [[modules/surgery]] — the healing chems here would complement surgery, but most are not obtainable today.
- [[modules/nanites]] — nanite healing and purging programs cover similar ground through a different pipeline.
- Separate from `voidcrew/modules/chemistry/`, which holds Voidcrew drinks, fun and utility reagents and their recipes (no vault doc yet).

## Status & known issues

- Status: stable (dormant: most content has no source)
- [ ] Trophazole, rhigoxane, thializid, oxalizid, soulus, chartreuse, lavaland extract, skeleton's boon and plasma bubbles have no recipe or spawn. TODO: needs human input on whether to add recipes or delete them.
- [ ] Large commented-out blocks for `soulus` and `thializid/on_transfer`. Soulus's `clone_dam` var feeds only commented-out code.
- [ ] Skeleton's Boon adds armour in `expose_mob`, which runs on every dose, but removes it once at end of metabolism, so repeated doses stack permanent armour. Harmless only while the reagent is unobtainable.
- [ ] Lavaland Extract adds `TRAIT_NOLIMBDISABLE` on any exposure, including a TOUCH splash that never metabolizes, so the trait can stick.
- Last meaningful change: 2025-08-09 (compile fixes during the tg update).

## Ideas / future work

- Either restore soulus's heal-with-necrosis behaviour or delete the dead branches.
- Wire thializid's `on_transfer` IV-drip behaviour back in if chemotherapy-style play is wanted.
- Move the per-tick amounts onto `seconds_per_tick` like current /tg/ reagents.

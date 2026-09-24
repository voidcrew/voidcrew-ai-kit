---
name: Chemistry
description: Monkestation chemistry ports — novelty reagents and drinks, volume-scaled pour sounds, a reagent self-processing hook, and plant-safe mob-spawning reactions
type: feature
status: stable
category: bio-medical
related: [modules/reagents, modules/food_and_drinks]
last-touched: 2026-09-07
---

# Chemistry

> A small set of chemistry additions ported from monkestation: a few fun reagents and drinks, pour sounds that match how much you poured, and a hook that lets a reagent react to its own container changing.

## Overview

This module adds flavour to chemistry and the bar rather than new systems. Players get Australium (flips you upside down and inverts other chems in the same container), Shakeium, Liquid Justice, Sunset Sarsaparilla and the Rat'vander Cocktail. Pouring from cups and droppers plays sounds scaled to the amount transferred. Two upstream reagents (Acetone Oxide, Hydrogen Peroxide) gain effects when metabolised. Mob-spawning reactions are blocked inside grown food so botany cannot mass-produce them.

Each file notes what was deliberately not ported and why (missing upstream signals, IPC medicines this fork does not have, a precedence bug in the source).

## How it works

Reagent self-processing (`_reagent_process.dm`):

- `/datum/reagent` gains `requires_process` and `reagent_fire(host)`. `/obj/item/reagent_containers/proc/reagent_processing()` calls `reagent_fire()` on every reagent with `requires_process` whenever the container's contents change.
- Hooked from `on_reagent_change()` in `code/modules/reagents/reagent_containers.dm` (VOIDCREW EDIT). A `processing_reagents` guard stops re-entry, and it bails if the holder is mid-teardown.
- Only Australium uses it: it converts every chem that has a real `inverse_chem` into that inverse, except reactants and catalysts of a reaction currently producing Australium (otherwise the recipe starves itself).

Reagents (`reagents_fun.dm`, `reagents_drinks.dm`, `reagents_other.dm`):

- `/datum/reagent/australium` — flips the drinker 180° while in the body.
- `/datum/reagent/shakeium` — shakes harder over time; overdose (25u) escalates to brute, brain damage and eventually timed dismemberment of all limbs except head and chest.
- `/datum/reagent/liquid_justice` — sets you on fire unless your liver has `TRAIT_LAW_ENFORCEMENT_METABOLISM`. No recipe in this module.
- `/datum/reagent/consumable/sunset_sarsaparilla` — slowly heals brute and burn.
- `/datum/reagent/consumable/ethanol/ratvander` — cult slurring and stutter (the clockcult effects it used upstream no longer exist).
- Acetone Oxide and Hydrogen Peroxide gain stomach (and eye) damage on metabolism; spilled peroxide (≥5u) makes the floor slippery.
- Eggnog gets its own glass sprite.

Recipes (`recipes.dm`): Australium (mercury, happiness, acid), Shakeium, Sunset Sarsaparilla, Rat'vander, and an explosion when Rat'vander meets Narsour. Life, friendly life, corgium, monkey, butterflium and ant slurry reactions get `REACTION_NOT_IN_PLANTS` (defined in `code/__DEFINES/reagents.dm`, checked in `code/modules/reagents/chemistry/holder/reactions.dm`).

Pour sounds (`pouring_sounds.dm`): `after_pour()` on cups picks from four volume bands (0–10, 10–25, 25–50, 50+) with a 1% "sparkle" variant. Droppers get their own sounds. The call sites in `code/modules/reagents/reagent_containers/cups/_cup.dm` and `dropper.dm` are VOIDCREW EDITs. Sounds live in `sound/chemistry/transfer/` with an `ATTRIBUTION.txt`.

Containers (`containers.dm`): prefilled Sunset Sarsaparilla glass, large synthflesh beaker, large plasma beaker.

## Key files

- `voidcrew/modules/chemistry/_reagent_process.dm` — `requires_process` / `reagent_fire()` hook
- `voidcrew/modules/chemistry/reagents_fun.dm` — Australium, Shakeium, Liquid Justice
- `voidcrew/modules/chemistry/reagents_drinks.dm` — Sunset Sarsaparilla, Rat'vander, eggnog glass
- `voidcrew/modules/chemistry/reagents_other.dm` — metabolism effects for Acetone Oxide and Hydrogen Peroxide
- `voidcrew/modules/chemistry/recipes.dm` — reactions and the plant block
- `voidcrew/modules/chemistry/pouring_sounds.dm` — volume-scaled pour sounds
- `voidcrew/modules/chemistry/containers.dm` — prefilled containers
- `code/modules/unit_tests/reagent_holder_teardown.dm` — covers the processing hook during holder teardown

## Related systems

- [[modules/reagents]] — the older Voidcrew reagent module (legacy medicines); this one is separate and holds only the monkestation ports.
- [[modules/food_and_drinks]] — the new drinks show up at the bar alongside Voidcrew's other food and drink content.
- Upstream chemistry (`code/modules/reagents/`) — three VOIDCREW EDIT call sites wire this module in: `on_reagent_change()`, the cup and dropper transfer procs, and the reaction-flag check.

## Status & known issues

- Status: stable
- [ ] Liquid Justice has no recipe here. TODO: needs human input on how it is meant to be obtained.
- [ ] The prefilled containers are not placed on any map or vendor in the codebase.
- Last meaningful change: 2026-09-07 (landed in #123)

## Ideas / future work

- TODO: needs human input.

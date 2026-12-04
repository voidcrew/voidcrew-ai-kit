---
name: Mob Spawn
description: Wasteland hermit corpse presets and outfits. What hermits leave behind when they die, also placed directly on a few wasteland ruin maps.
type: feature
status: stable
category: crew-rp
related: [modules/mob, modules/mining, modules/overmap, modules/missions]
last-touched: 2023-08-18
---

# Mob Spawn

> Outfits and `/obj/effect/mob_spawn/corpse` presets for the wasteland hermit family: the death side of the wasteland NPC pipeline.

## Overview

Since phase C of the human NPC migration (2026-11-08) the living hermits are human NPCs ([[modules/human_npcs]], `ruins/ruin_npc_hermits.dm`) that wear these outfits (subtypes add their weapons) and die in their own bodies, so nothing here is dropped on death any more; the corpse presets are only mapped props. The text below describes the old pipeline. Hermits are `del_on_death` simple mobs whose `loot` list points at the presets here, so a dead hermit is replaced by a dressed human body that can be examined, stripped and butchered.

The only file is `corpses/wasteland_corpses.dm`, unchanged since the original 2023 port. Other corpse sets live next to their mobs: SolGov corpses in `voidcrew/modules/mob/living/simple_animal/corpse.dm`, faction pirate corpses in `voidcrew/modules/npc_ships/code/faction_pirates/faction_pirate_corpses.dm`.

## How it works

`voidcrew/modules/mob_spawn/corpses/wasteland_corpses.dm` defines:

- An outfit ladder rooted at `/datum/outfit/hermit` (empty base):
  - `/survivor` — random-colour jumpsuit, backpack, mining workboots, the survivor explorer suit (from [[modules/mining]]), engineering emergency oxygen tank in the right pocket, black gloves.
  - `/survivor/hunter` — the survivor outfit plus a goliath steak in the left pocket.
  - `/survivor/gunslinger` — identical to the survivor outfit.
- Corpse presets `/obj/effect/mob_spawn/corpse/human/hermit/survivor`, `/hunter` and `/gunslinger`, each applying the matching outfit with bald hair, `caucasian1` skin tone and no facial hair.

Lifecycle:

1. A hermit (`/mob/living/simple_animal/hostile/asteroid/hermit/...` in [[modules/mob]]) dies. The base type, `survivor` and plain `ranged` drop the survivor corpse; `ranged/hunter` and `ranged/gunslinger` drop their own.
2. The mob deletes itself (`del_on_death`) and its `loot` spawns the preset at the death location.
3. The upstream `/obj/effect/mob_spawn/corpse/human` initialisation builds a dressed `/mob/living/carbon/human` corpse and deletes the effect.

Hermits come from the wasteland planet biome tables, from the Poacher Bust mission squad ([[modules/missions]]), and from ruin maps. Three wasteland ruins also map the corpse presets directly (`wasteland_fortress_of_solitide.dmm`, `wasteland_surface_chokepoint.dmm`, and `wasteland_surface_hermit.dmm`, which places the bare `/hermit` base with no outfit). There is no random spawner or admin verb.

## Key files

- `voidcrew/modules/mob_spawn/corpses/wasteland_corpses.dm` — outfits and corpse presets for survivor, hunter and gunslinger hermits
- `voidcrew/modules/mob/living/simple_animal/hostile/wasteland/hermits.dm` — the living hermits whose `loot` points here

## Related systems

- [[modules/mob]] — defines the living hermits; this module exists to feed their death drops.
- [[modules/mining]] — owns the survivor suit the corpses wear; cargo exports that suit and its hood.
- [[modules/overmap]] — wasteland planets are generated through the biome system, which is where most hermits (and so these corpses) appear.
- [[modules/missions]] — Poacher Bust uses hermit squads, so its camps leave these corpses too.

## Status & known issues

- Status: `stable` — untouched since 2023-08-18.
- [ ] `/survivor/gunslinger` has no distinct gear; the gunslinger's identity comes only from its living mob (burst-fire 4.6×30mm). TODO: needs human input on whether it should get its own outfit items.
- [x] Hermit kills no longer pay a survivor suit (1000 + 300 cr export): living hermits are human NPCs whose clothes are locked gear (D3). Whether the wasteland needs a replacement faucet is a balance call.
- [ ] `wasteland_surface_hermit.dmm` places the bare `/obj/effect/mob_spawn/corpse/human/hermit`, which has no outfit, so that body spawns naked.
- [ ] The folder is `mob_spawn/corpses/` but only holds the wasteland set. TODO: needs human input on whether other biome corpse sets should move here or stay beside their mobs.
- Last meaningful change: 2023-08-18

## Ideas / future work

- Co-locate the corpse presets with the hermit mob, or move SolGov and pirate corpses here so `mob_spawn` becomes the home for all death-side spawns.
- Randomise skin tone and hairstyle so piles of hermit bodies look less uniform.

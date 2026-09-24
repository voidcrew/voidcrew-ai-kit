---
name: Mob
description: Voidcrew planet fauna. Mostly thin biome-faction reskins of upstream mobs, plus a handful of real additions (hoarfrost matriarch boss, sea crystal spawner, wasteland hermits, alpha wolf, LRP-ported elites, feral demons).
type: feature
status: wip
category: crew-rp
related: [modules/mob_spawn, modules/mining, modules/overmap, modules/missions, modules/loot, Mob-catalog]
last-touched: 2026-09-08
---

# Mob

> The creatures that populate the planets Voidcrew ships explore. Most are upstream mobs subclassed to carry a voidcrew biome faction; a few are new fights.

## Overview

Voidcrew planets (beach, wasteland, jungle, snow, lava, reebe) want their critters to ignore each other and treat outsiders as prey. Rather than fork upstream animals, this module mostly subclasses them into `/beach` or `/wasteland` variants whose only change is `faction = list(FACTION_BEACH)` (or `FACTION_WASTELAND` / `FACTION_CRYSTAL`, see `voidcrew/_DEFINES/mobfactions.dm`). Planet biomes and cave generators (`voidcrew/datums/mapgen/`) and `SSplanet_mobs` place them.

Most upstream animals are now basic mobs, so despite the folder name, most files under `living/simple_animal/` define `/mob/living/basic/...` types. A few real additions do actual work: the hoarfrost matriarch boss, the sea crystal spawner, the wasteland hermit family, the alpha wolf, several elites ported from Voidcrew-LRP, a legion AI fix, and feral demons for ruin maps.

## How it works

**`living/basic/`** — new basic mobs.

- `demon.dm` — `/mob/living/basic/demon/feral` and `/demon/slaughter/feral`. The base demon is a player-controlled wizard summon with no AI controller, so a mapped one just stands there; ruins must place the `feral` subtypes. Feral slaughter demons do not drop the demon heart (removed 2026-09-08; blood travel is left to the vestige boons).
- `hoarfrost/` — `/mob/living/basic/hoarfrost_matriarch`, the first "scaled-down megafauna": 800 HP, two phases (the Calving at 50% HP speeds up every cooldown), a weighted attack rotation that never repeats the last move (Rimebreath cone, Killing Cold field, Avalanche ring), mauls, and an anti-cheese regen when disengaged. Deliberately **not** a `/mob/living/basic/boss` or megafauna subtype, so it stays legal under the loot megafauna ban. `FACTION_MINING` so her wolf/ice-whelp entourage does not infight. Spawned by the frozen-world [[modules/missions]] Big Game Hunt. Drops hide (crafts the rimeward cloak), a jackpot item (matriarch's heart or rimebreath horn), and the rime fang crusher trophy. 64×64 sprite in `voidcrew/icons/mob/icemoon/hoarfrost.dmi`. Design: [[plans/hoarfrost-matriarch]].

**`living/simple_animal/friendly/`** — passive beach fauna, all one-line faction subclasses (butterfly, cak cat, crab, chicken, chick, cow, deer, rabbit, mouse, snake, turtle). Plus `sea_crystal.dm`, which is not a mob: `/obj/structure/spawner/sea_crystal` (ported from LRP) keeps two beach sharks in the water around it and answers damage with a finite set of telegraphed crystal-hivelord waves at 75/50/25% integrity (max 3 live hivelords, 20-second gap). Breaking it drops `/obj/item/sea_crystal`, a trade good the general outpost buys and hard outpost contracts ask for. Placed by the beach biome.

**`living/simple_animal/hostile/`** — aggressive fauna.

- `beachcarp.dm` — `/mob/living/basic/carp/beach` "judge" (40 HP) and `/small` "grump" (10 HP), and `/carp/mega/beach` "shark" (50 HP, keeps its declared name instead of the megacarp random name). `apply_colour()` is a no-op and `greyscale_config` is cleared so they keep their solid sprites from `voidcrew/icons/mob/beach/aquatic.dmi`.
- `bear.dm` — `/mob/living/basic/bear/cave`, 70 HP brown bear, wasteland + beach factions; spawned by cave dens.
- `gorilla.dm` — `/mob/living/basic/gorilla/beach`, the jungle-biome gorilla, retuned: 160 HP, slower than a running human, no paralyze, and a telegraphed 4-second amputation instead of upstream's silent instant one.
- `hivebot.dm` — `/mob/living/basic/hivebot/rapid/wasteland`, faction plus a damage bump.
- `pirate.dm` — `/mob/living/basic/trooper/pirate/{melee,ranged}/beach` and `/boat` variants (custom sprites, no atmos/cold damage).
- `giant_spider.dm` — wasteland spiders with `BB_SPIDER_WEB_ACTION` cleared so they do not web.
- `wasteland/hermits.dm` — `/mob/living/simple_animal/hostile/asteroid/hermit`, mute ranting human-shaped wasteland NPCs that drop a dressed corpse from [[modules/mob_spawn]] on death. Ranged `hunter` (.38) and `gunslinger` (4.6×30mm burst) upgrades; `survivor/random` rolls 10% gunslinger then 35% hunter. Also the squad in the Poacher Bust mission.
- `mining_mobs/wolf.dm` — `/mob/living/basic/mining/wolf/alpha` miniboss (100 HP, lunge, 75% chance to drop the fang crusher trophy, which adds bleed). `wolf/random` has a 15% alpha roll; parallel `/wasteland` hierarchy.
- `mining_mobs/hivelord.dm` — overrides upstream's legion AI controller so legions close and melee instead of only fleeing (a rounds 14/15 report). Adds the LRP "disfigured legion" (`legion/crystal`, shard-burst broods), wasteland legions, and the beach `crystal hivelord` (fixes an invisible-on-aggro icon state and slows its brood spam).
- `mining_mobs/basilisk.dm` — wasteland magmawing watcher, and the LRP "forgotten watcher" (250 HP, ice gaze, diamond butcher drop).
- `mining_mobs/polarbear.dm` — the LRP "polar warbear" elite (400 HP, war paw crusher trophy); `polarbear/random` has a 15% chance to become one.
- `mining_mobs/ice_demon.dm` — `ice_demon/random` has a 15% chance to become the LRP "primordial demon" (300 HP, ice blasts, drops bluespace crystals and sometimes a bluespace anomaly core).
- `mining_mobs/goliath.dm`, `jungle/mega_arachnid.dm`, `killertomato.dm`, `mushroom.dm`, `wumborian_fugu.dm` — faction-only reskins.

**`living/simple_animal/slime/slime.dm`** — `/mob/living/basic/slime/random/beach` starts fully grown at max power and rabid; `/pet/beach` is the friendly variant.

**`living/simple_animal/corpse.dm`** — SolGov infantry and officer corpse presets (`/obj/effect/mob_spawn/corpse/human/solgov/*`) for maps.

## Key files

- `voidcrew/modules/mob/living/basic/demon.dm` — feral demons for ruin maps
- `voidcrew/modules/mob/living/basic/hoarfrost/` — hoarfrost matriarch: mob, abilities, AI rotation, floor objects, loot
- `voidcrew/modules/mob/living/simple_animal/friendly/` — beach fauna faction tags; `sea_crystal.dm` spawner and item
- `voidcrew/modules/mob/living/simple_animal/hostile/` — hostile biome fauna; substantive files are `wasteland/hermits.dm`, `mining_mobs/wolf.dm`, `mining_mobs/hivelord.dm`, `mining_mobs/basilisk.dm`, `mining_mobs/polarbear.dm`, `mining_mobs/ice_demon.dm`, `gorilla.dm`, `beachcarp.dm`
- `voidcrew/modules/mob/living/simple_animal/slime/slime.dm` — rabid beach slime
- `voidcrew/modules/mob/living/simple_animal/corpse.dm` — SolGov corpse presets
- `voidcrew/_DEFINES/mobfactions.dm` — `FACTION_WASTELAND`, `FACTION_BEACH`, `FACTION_CRYSTAL`, `FACTION_PIRATE`, `FACTION_IRS`
- `code/modules/unit_tests/simple_animal_freeze.dm` — upstream freeze list; the voidcrew simple_animal types (hermits, primordial demon, warbear) are registered there

## Related systems

- [[modules/mob_spawn]] — the hermit corpses and their outfits; the death-side counterpart of the hermits here.
- [[modules/mining]] — most `mining_mobs/*.dm` here are variants of upstream mining mobs; cave dens use the cave bear.
- [[modules/overmap]] — planet biomes (`voidcrew/datums/mapgen/biomes/`) and `SSplanet_mobs` (`voidcrew/controllers/subsystem/planet_mobs.dm`) place these mobs.
- [[modules/missions]] — Big Game Hunt spawns the hoarfrost matriarch; Poacher Bust spawns hermit squads; Live Capture uses planet fauna.
- [[modules/loot]] — the megafauna ban in its unit test is why the matriarch is not a boss subtype; zone guard markers use several of these mobs.
- [[modules/trade]] — the general outpost buys sea crystals.
- [[Mob-catalog]] — catalog of fauna across the fork.

## Status & known issues

- Status: `wip` — the hoarfrost matriarch and LRP ports are new in the 2026-09-07 merge and have no recorded playtest. TODO: needs human input on matriarch playtest results.
- [ ] `gorilla.dm` (`"jungle"`, `"beach"`), `slime.dm` (`"neutral"`, `"beach"`) and `hermits.dm` (`"hermit"`, `"wasteland"`) use literal faction strings instead of the `FACTION_*` defines.
- [ ] The `simple_animal/` folder name no longer matches its contents; most types are basic mobs now.
- [ ] Hermits, the primordial demon and the polar warbear are still `simple_animal` types. They must stay in the upstream `simple_animal_freeze` list until converted to basic mobs.
- Last meaningful change: 2026-09-08 (feral demon heart drop removed)

## Ideas / future work

- A helper or element for the dozen one-line faction subclasses in `friendly/`.
- Convert the hermits and the LRP simple_animal elites to basic mobs.
- More "scaled-down megafauna" on the hoarfrost chassis for other planet types.

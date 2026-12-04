---
name: core/machinery
description: Top-level custom machinery. The hull defense turret, a beach jukebox, and pre-equipped ERT suit storage units. Distinct from `voidcrew/edits/machinery/`, which patches upstream machines.
type: core
status: stable
category: core
related: [edits/machinery, core/defines-and-helpers, modules/trade, modules/npc_ships, world/maps]
last-touched: 2026-09-16
---

# core / machinery

> New `/obj/machinery` subtypes that have no feature module of their own. The one with real logic is the hull defense turret mapped onto most player hulls. The other two files are map-dressing variants.

## Overview

`voidcrew/machinery/` is for brand-new `/obj/machinery/...` subtypes without an owning module. It is not the place for upstream patches; those live in [[edits/machinery]]. Most voidcrew machines live inside their feature module instead (ship combat, shuttle, research, trade).

The folder holds three files. `ship_defense_turret.dm` adds point defense for landed ships. `dance_machine.dm` and `suit_storage_unit.dm` are vars-only subtypes for mappers.

## How it works

### Hull defense turret (`ship_defense_turret.dm`)

`/obj/machinery/porta_turret/ship_defense` is a short-range laser mount meant to keep wildlife and NPC boarders off a ship that has landed somewhere hostile. It never targets players.

- Always deployed with no cover, needs no power, lethal mode only. `scan_range = 4`, `shot_delay = 12`, `max_integrity = 100`, EMP-proof.
- Targeting (`valid_target()`): refuses dead mobs, anything with a client or mind, carbons (except human NPCs, [[modules/human_npcs]]) and silicons, invisible mobs, and anything in its own factions (`FACTION_STATION`, `FACTION_SILICON`, `FACTION_TURRET`). The rest must pass `is_hostile_creature()` from `voidcrew/_HELPERS/hostile_creatures.dm`, which reads the mob's AI subtrees to decide whether it hunts on its own. With wildlife targeting off, only `/mob/living/basic/trooper` and human NPC boarders are engaged.
- The turret deliberately does not carry `FACTION_NEUTRAL`. That faction is the default on `/mob`, so carrying it would make most wildlife friendly and let them ignore the turret.
- Wall-mounted turrets scan and fire from the open tile beside the wall (`get_scan_origin()`), falling back to any open side because mapped `dir` values are unreliable.
- The beam (`/obj/projectile/beam/ship_defense`, 20 damage, range 7) phases through tables, glass, grilles, walls, machines, structures and doors, and through any mob the turret would not shoot. So it never damages its own hull or the crew.
- Controls: clicking the housing toggles it on and off; alt-click toggles wildlife targeting. There is no TGUI and no ID lock. `allowed_operator()` gates both to minds on the owning ship's team, because `voidcrew/edits/ship_access.dm` opens ordinary access checks to anyone inside a crewed hull. NPC-controlled hulls lock everyone out; derelicts and non-ship areas let anyone operate it.
- Durability: any creature swing does a flat share of integrity, so exactly `mob_hits_to_disable = 3` swings break it. A welder pass restores one swing's worth. Once broken it stays broken rather than being destroyed.
- Relocation: unbolt with a wrench, then drag the turret onto an adjacent wall to mount it there (`mouse_drop_dragged()`, `mount_time = 5 SECONDS`).

It is mapped into the delta, goon, kilo, nano phalanx and scarab hull variants and the meta hull. The trader outpost turret in `modules/trade/outpost_security.dm` shares the same `is_hostile_creature()` heuristic. The cyberware module has a special case for it in `ware_pro_utility.dm`.

### Beach jukebox (`dance_machine.dm`)

`/obj/machinery/jukebox/disco/beach` — anchored, `use_power = 0`, `critical_machine = 1`. Used in the `push_it` beach ruin.

### ERT suit storage (`suit_storage_unit.dm`)

`/obj/machinery/suit_storage_unit/ert` and seven role variants (`/commander`, `/security`, `/medic`, `/engineer`, `/janitor`, `/clown`, `/chaplain`). Each preloads the matching upstream `/obj/item/mod/control/pre_equipped/responsory/...` MODsuit, a centcom gas mask and a captain's oxygen jetpack. Used in `ship_nano_bead.dmm`, `ship_nano_thunderbird.dmm` and the `jungle_botany` ruin.

## Key files

- `voidcrew/machinery/ship_defense_turret.dm` — hull defense turret and its beam
- `voidcrew/machinery/dance_machine.dm` — beach jukebox
- `voidcrew/machinery/suit_storage_unit.dm` — ERT pre-equipped suit storage variants
- `voidcrew/_HELPERS/hostile_creatures.dm` — `is_hostile_creature()`, shared with the outpost turret
- `code/modules/unit_tests/voidcrew_ship_turret_targeting.dm` — turret targeting test

## Related systems

- [[edits/machinery]] — sibling folder that overrides upstream machines. Patch /tg/ machines there, not here.
- [[core/defines-and-helpers]] — `_HELPERS/hostile_creatures.dm` holds the targeting heuristic.
- [[modules/trade]] — the trader outpost turret reuses the same hostility check.
- [[modules/npc_ships]] — pirate boarders (`/mob/living/basic/trooper`) are what the turret still shoots with wildlife targeting off; NPC hulls lock the controls.
- [[world/maps]] — ship and ruin `.dmm` files place all three machine types.

## Status & known issues

- Status: stable
- [ ] The beam's doc comment says walls and structures still stop it, but its `projectile_phasing` includes `PASSCLOSEDTURF` and `PASSSTRUCTURE`. The code is intended; the comment is stale.
- [ ] Folder is still sparse. Most voidcrew machinery lives in feature modules. TODO: needs human input on whether this folder should stay a catch-all.
- Last meaningful change: 2026-09-16

## Ideas / future work

- Move `suit_storage_unit.dm` next to the responsory MODsuit definitions if [[modules/clothing]] grows an ERT subdirectory. (Code note: those MODsuits are upstream types in `code/modules/mod/mod_types.dm`, not voidcrew clothing.)
- Consider deleting `dance_machine.dm` and inlining the beach jukebox subtype next to its mapper users.

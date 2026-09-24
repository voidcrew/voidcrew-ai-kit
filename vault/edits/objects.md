---
name: edits/objects
description: Object overrides. Planetary tendril spawners, backpack-sized extinguishers, NPCs and puzzle pieces that containers cannot swallow, and wrenchable handrails and morgues
type: edits
status: stable
category: edits
related: [modules/mining, modules/trade, modules/player_outposts, modules/loot, core/datums]
last-touched: 2026-09-19
---

# edits / objects

> Four small object-level changes: a tendril spawner for generated planets, and three fixes to upstream items and structures that do not fit life on a small ship.

## Overview

- Lava planets are generated, not a fixed Lavaland, so the tendril spawner is re-rooted as `/obj/structure/spawner/planetary` and placed by biome tables.
- A small crew has no dedicated firefighter, so extinguishers fit in a backpack.
- Outpost staff and some puzzle pieces must never end up inside a crate or body bag.
- Handrails and morgue trays were bolted down with no way to move or deconstruct them.

## How it works

**`structures/lavaland/necropolis_tendril.dm`** — planetary tendrils

- `/obj/structure/spawner/planetary` spawns watchers (max 3, 250 integrity, fire and lava proof). Subtypes: `/goliath`, `/legion` (spawner-made legions) and `/icewatcher` (icewing watchers).
- `Initialize` lights it, scrapes away mineral walls in range 1, adds a GPS signal ("Eerie Signal") and registers in `GLOB.planetary_tendrils`. Killing the last non-admin tendril gives the tendril achievements.
- Destruction spawns `/obj/effect/tendril_collapse`. Each player can grab one `/obj/structure/closet/crate/necropolis/tendril` with an open hand in the 5 seconds before it collapses. The collapse turns open turfs in a 5x5 area into `/turf/open/chasm/lavaland`.
- Placed by the lava biome tables in `voidcrew/datums/mapgen/biomes/lava_biomes.dm`. The `/icewatcher` subtype is not used anywhere.

**`items/extinguisher.dm`** — backpack extinguishers

- `/obj/item/extinguisher` drops to `WEIGHT_CLASS_NORMAL`.
- Upstream gated the right-click head bash on `w_class < WEIGHT_CLASS_BULKY`. The override copies `attack_secondary()` and gates it on a new `can_wallop` var instead. The full-size extinguisher and the backpack nozzle can bash; the mini, crafted and advanced ones cannot.

**`structures/closet_containment.dm`** — things containers cannot take

- `/obj/structure/closet/insertion_allowed()` refuses anything with `TRAIT_NO_CONTAINMENT`. Every closet, crate, body bag and roller bed goes through it (issue #131: outpost staff carried off in a bluespace body bag).
- `before_close()` tells the user why the NPC stayed out.
- `/mob/living/proc/ban_from_containment()` adds `TRAIT_NO_CONTAINMENT`, `TRAIT_NO_STORAGE_INSERT` and a mouse-drop block in one call.
- `/obj/structure/puzzle_element` gets `TRAIT_NO_CONTAINMENT`, so a loot crate cannot close over a sliding puzzle pillar.

**`structures/movable_fixtures.dm`** — wrench to move or deconstruct

- `/obj/structure/handrail`: left-click wrench bolts and unbolts; right-click wrench deconstructs when unbolted (1 iron sheet). Refuses while someone is buckled to it.
- `/obj/structure/bodycontainer` (morgue, crematorium): same two steps. It will not unbolt while the tray is out. Deconstruction pays the existing 5 iron.

## Key files

- `voidcrew/edits/objects/structures/lavaland/necropolis_tendril.dm` — `/obj/structure/spawner/planetary`, `/obj/effect/tendril_collapse`
- `voidcrew/edits/objects/items/extinguisher.dm` — extinguisher weight and `can_wallop`
- `voidcrew/edits/objects/structures/closet_containment.dm` — `TRAIT_NO_CONTAINMENT` gate, `ban_from_containment()`, puzzle pieces
- `voidcrew/edits/objects/structures/movable_fixtures.dm` — handrail and morgue tool acts

## Related systems

- [[modules/mining]] — tendrils sit on generated lava planets and pay out necropolis loot.
- [[core/datums]] — the planet biome tables that place tendrils.
- [[modules/trade]] and [[modules/player_outposts]] — outpost traders and loiterers are the NPCs protected by the containment ban.
- [[modules/loot]] — loot crates closing over puzzle pieces is what the puzzle trait prevents.

## Status & known issues

- Status: stable
- [ ] The tendril file still lives under `objects/structures/lavaland/` although the type is `planetary`.
- [ ] Tendril collapse always makes lavaland chasm. Only lava biomes place tendrils today, so this is harmless until another biome uses one.
- [ ] `/obj/structure/spawner/planetary/icewatcher` is unused. Keep or delete. TODO: needs human input.
- [ ] **Merge risk: medium** for `extinguisher.dm`. `attack_secondary()` is a verbatim copy and must be re-synced if upstream retunes the bash.
- Tests: `voidcrew_puzzle_containment` ([[modules/unit_tests]]).
- Last meaningful change: 2026-09-19 (puzzle pieces kept out of crates)

## Ideas / future work

- Make the collapse turf a per-subtype var if tendrils spread to ice or other biomes.
- Other bolted-down upstream furniture could get the same wrench treatment as handrails.

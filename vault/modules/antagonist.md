---
name: Antagonist
description: Silent per-ship crew datum that drives the friendly team HUD, plus a cult sword and wasteland blob reskins.
type: feature
status: stable
category: crew-rp
related: [modules/teams, modules/overmap, edits/subsystem, modules/npc_ships, modules/antag_ruins]
last-touched: 2026-09-07
---

# Antagonist

> A small module that bolts a silent "Ship Crewmember" datum onto every ship crew member so shipmates see a green friendly marker, plus two leftover antag-flavoured content pieces.

## Overview

Voidcrew does not run player antagonists. Dynamic is gutted in `voidcrew/edits/subsystem/dynamic.dm` so it never hands out a traitor, cult, heretic or similar role at roundstart, midround or latejoin. Threats come from the world instead (pirates, boarding raids, NPC ships, ruin mobs). Admin-forced rulesets and comms-console calls still work.

This folder is therefore not about antag roles. Its main job is `/datum/antagonist/crew`, a fake antag datum used only as a faction marker. Every member of a ship team carries one, which draws the green "FRND" box over shipmates. The rest is content: a cult bastard sword and two wasteland-faction blob minions used by planet biomes.

## How it works

Crew datum (`crewmember/crew.dm`):

- `/datum/antagonist/crew` is hidden (`show_in_antagpanel = FALSE`, `show_in_roundend = FALSE`, `silent = TRUE`, `ui_name = null`). It sets `antag_flags = ANTAG_FAKE|ANTAG_SKIP_GLOBAL_LIST`, so crew do not count for `is_antag()` or the global antag lists.
- HUD: `hud_icon = 'voidcrew/icons/mob/huds/faction_hud.dmi'`, `antag_hud_name = "FRND"`. `apply_innate_effects` calls `add_team_hud()`.
- `crew_team` points at the specific `/datum/team/voidcrew`. A mind on several ships holds one crew datum per ship. `get_team()` returns `crew_team`, and `Destroy()` nulls it so leaked datums do not pin the team.
- Examine hint: the datum registers `COMSIG_ATOM_EXAMINE` on the body. Fellow crew who examine the mob get a line explaining the green marker. Non-crew see nothing.
- Lifecycle: created only in `/datum/team/voidcrew/add_member` (`voidcrew/modules/teams/_team.dm`). `remove_member` finds the datum by matching `crew_team` and calls `on_removal()`. It deliberately avoids `remove_antag_datum()`, which resolves by type and would remove the wrong ship's datum on a multi-crew mind.

Cult bastard sword (`cult/cult_bastard_sword.dm`):

- `/obj/item/cult_bastard` is a two-handed huge sword built from upstream components: butchering, two_handed, soul_stealer (soulstone) and spin2win.
- Spin (25 s cooldown): turns the wielder red, grants stun absorption, sets `block_chance` to 100, adds 1.5 slowdown, and reflects projectiles while `spinning`.
- Non-cultists who pick it up get `force` dropped to 5. Heretics get their arm torn, are paralyzed, and drop it.
- The header comment says cultists earn it by sacrificing a heretic, but nothing in the codebase spawns it. With player antags disabled it is effectively admin-spawn only.

Wasteland blob mobs (`blob/blob_mobs.dm`):

- `/mob/living/basic/blob_minion/spore/wasteland` (70 HP, 10-15 melee) and `/mob/living/basic/blob_minion/blobbernaut/wasteland` are upstream minions switched to `FACTION_WASTELAND` (`voidcrew/_DEFINES/mobfactions.dm`), so they ignore other wasteland mobs.
- The blobbernaut is in a wasteland biome fauna table (`voidcrew/datums/mapgen/biomes/wasteland_biomes.dm`). The spore comes from the ice moon blob portal spawner (`voidcrew/objects/structures/icemoon/cave_entrance.dm`) and a wasteland ruin map.

## Key files

- `voidcrew/modules/antagonist/crewmember/crew.dm` — `/datum/antagonist/crew`, the silent faction-HUD datum and its examine hint
- `voidcrew/modules/antagonist/cult/cult_bastard_sword.dm` — `/obj/item/cult_bastard`
- `voidcrew/modules/antagonist/blob/blob_mobs.dm` — wasteland-faction blob minions
- `voidcrew/modules/teams/_team.dm` — the only place crew datums are created and removed
- `voidcrew/edits/subsystem/dynamic.dm` — the "dynamic never assigns an antagonist" override
- `code/modules/unit_tests/voidcrew_crew_hud.dm`, `code/modules/unit_tests/voidcrew_crew_antag_gc.dm` — cover HUD marker add/remove and crew datum garbage collection

## Related systems

- [[modules/teams]] — `/datum/team/voidcrew` add/remove is the whole lifecycle of the crew datum; this module is a leaf of teams.
- [[modules/overmap]] — each ship (`/obj/structure/overmap/ship`) owns a `ship_team`, which is what hands out crew datums.
- [[modules/npc_ships]] — when a player claims a captured NPC hull at its helm, the helm creates a `/datum/team/voidcrew` for it, so the claimer gets the same HUD path.
- [[edits/subsystem]] — `dynamic.dm` there refuses every antag assignment, which is why the crew datum is the only "antag" most players ever carry.
- [[modules/antag_ruins]] — vestige ruins are where antagonist abilities live instead of antag roles.

## Status & known issues

- Status: stable
- [ ] `/obj/item/cult_bastard` has no spawn path. Its header comment describes a heretic-sacrifice reward that does not exist in this codebase. Keep, wire up, or delete. TODO: needs human input on whether it should stay.
- Last meaningful change: 2026-09-07 (crew datum marked `ANTAG_FAKE`, GC fix, examine hint)

## Ideas / future work

- The friendly faction HUD setup is generic enough to become a reusable component for any team (mercenary band, mining co-op).
- Pirate ships are the de facto round threat but are not surfaced in the antag panel or round-end report. A glue datum could expose them to admin tools and post-round reporting without making them conversion antags.

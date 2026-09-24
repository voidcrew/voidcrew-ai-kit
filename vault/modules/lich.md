---
name: lich
description: The Verdigris. An opt-in lich raid; a galaxy-wide status beacon and helm waypoint invite a posse, and the hoard on the sanctum floor is the whole reward.
type: feature
status: wip
category: combat-ships
related: [modules/colosseum, modules/loot, modules/overmap, modules/dynamic_events, modules/comms, modules/antagonist]
last-touched: 2026-09-16
---

# The Verdigris (lich raid)

> A lich's lair surfaces on an overmap tile, tells the whole galaxy where it is, and then waits. Nothing happens to anyone who stays away. Raiding it through four defense layers and killing Ilthuun is strictly opt-in, and the hoard on his sanctum floor is the entire reward.

## Overview

This is a galaxy-*announced*, strictly opt-in raid, the same participation model as the [[modules/colosseum]] and the contested cache, at a heavier weight class. Ilthuun, the Verdigris Lich, can surface from the 120-minute mark (deliberately later than the colosseum; a four-layer assault on a megafauna-tier boss needs armed, flying, cooperative crews). He announces himself galaxy-wide with grid coordinates and a helm waypoint pushed to every ship, and then simply stands there. Every `LICH_BEACON_INTERVAL` (15 minutes) the site repeats a plain status line on Wideband and re-pushes the fleet waypoint, so a crew formed an hour later still knows where he is and that he is still standing. That beat has **no mechanical effect on anybody**. It is a reminder, not pressure.

**History (2026-08-16): the ritual engine was deleted.** The original design fired one escalating rite on every crewed ship in the galaxy every 4 minutes until he died. Playtests (rounds 14/15) showed this punished non-participants: crews far away ate burning grave-dirt decks and lost their languages for hours, with no counterplay short of a raid they could not field. Owner decision: the fleet-wide rites were removed (the old `events/` folder is recoverable from git history), the galaxy-wide status signal stays so raiding posses still form, and the death-reward spell dispersal was cut with them. The three spell codices in the hoard are now the only place his magic survives.

Killing him stops the beacon permanently and drops his garb, gear and spellbooks in the sanctum. Only the boarding party gets anything.

The colour scheme is green throughout; the boss sprite is converted from owner-supplied source art.

## How it works

**The site.** `/obj/structure/overmap/space_ruin/lich_lair` is spawned at most once per round. `SSovermap.Initialize()` calls `schedule_lich_lair()`, which rolls `LICH_SPAWN_CHANCE` (30%) once; on success a timer fires at `LICH_FIRST_SPAWN_TIME` (120 minutes). `spawn_scheduled_lich_lair()` then waits for `LICH_MIN_PLAYERS` (4 living, non-AFK players) and a free overmap square, retrying every `LICH_SPAWN_RETRY` (5 minutes). Placement prefers `ZONE_YELLOW`/`ZONE_RED`. `start_event()` follows the contested-cache shape: `broadcast_galaxy()` (priority announcement plus Wideband radio), a fleet waypoint through the latecomer-proof `broadcast_fleet_waypoint()`, and a ghost notification. The interior loads lazily on first dock. The template is `unpickable`, so the lair never seeds as an ordinary ruin.

**The status beacon.** The site drives its own `addtimer` chain (`schedule_beacon()` / `run_beacon()` in `lich_site.dm`), deliberately not `SSdynamic_events`: the beacon is a reminder tied to one object's lifetime, cancelled from the victory path. Each beat broadcasts one of two plain status lines with live grid coordinates, then calls `broadcast_fleet_waypoint()` again. The re-push is safe because `add_waypoint()` dedups on `source_key`, so markers refresh in place and a crew that cleared its marker gets it back. Admin verb "Verdigris Beacon" (`lich_beacon_control`) fires a beat on demand; "Spawn The Verdigris" (`spawn_lich_lair`) force-surfaces the site, ignoring the roll, time and player gates.

**The interior never unloads.** This is the load-bearing decision that makes this site different from every other space ruin. `check_and_respawn()`, `unload_level()` and (since 2026-09-16) `check_start_despawn()` are overridden to no-ops, so once the lair loads its turf reservation is held for the rest of the round and it never arms the ruin cleanup timer. Boss HP, dead guards and opened ward gates all persist as live objects, so **a crew that wipes softens him for the next crew**, and no state needs mirroring onto the overmap object. The cost is one reservation held for the round. `code/modules/unit_tests/voidcrew_ruin_cleanup.dm` asserts the lair never arms cleanup.

**Interior linking.** `load_level()` calls `link_interior()` once (guarded by `linked`) inside a try/catch. The catch matters: `load_level()` runs inside the inherited `ship_act()`, and a runtime there would leave both the site and the docking ship stuck in an "acting" state. `link_interior()` walks the footprint and indexes per-layer turfs, ward poddoors by id, ward machines, the `boss_spawn` and `loot_spot` landmarks, and Ilthuun. If the map placed no boss it spawns one (never after he is dead).

**The layers.** Four areas, gated by `/obj/machinery/lich_ward` machines that open id-matched poddoors when their layer's garrison is dead. **A ward's id tags the doors leading out of its own layer**, so the sanctum ward guards the reliquary and cannot open until Ilthuun dies. Wards count garrison by an allowlist, `GLOB.lich_ward_garrison_factions` (`FACTION_LICH`, skeleton, cult, hostile), and ignore anything with a client or mind, so crew pets and bots cannot wedge a gate. That is the whole entry gate: no contract, no permission, no gear check.

All five lair areas (`voidcrew/area/lich.dm`) are `NOTELEPORT`, so a teleport cannot skip three layers; the transporter also refuses `NOTELEPORT` sites. This applies to Ilthuun too, so every one of his repositioning abilities is positional (`forceMove` or step), never `do_teleport()`.

**The boss.** `/mob/living/basic/lich`, 2800 HP, deliberately **not** a `/mob/living/basic/boss` or megafauna subtype (see Status). Three additive phases on `COMSIG_LIVING_HEALTH_UPDATE`, walked one step at a time so a burst cannot skip a tell: Conjuration (100–66%, Raise the Buried skeletons) → Destruction (≤66%: Volley of the Ossuary, Bolt of Necropotence, Lift the Lid, and the Wear Them mind-control spell) → Illusion (≤33%: Verdigris Reflection copies; conjuration is revoked). Summons are capped at `max_live_summons` = 8 across skeletons and mirror images, tracked in `live_summons`, pruned on `COMSIG_QDELETING` and `COMSIG_LIVING_DEATH`, and `dismiss_all_summons()` runs from both `death()` and `Destroy()`. That cleanup is mandatory: in a never-unloading interior a leaked summon loop is permanent. He is leashed at range 12 to an invisible `/obj/effect/lich_anchor`, and `recall_home()` runs from a `COMSIG_MOVABLE_MOVED` handler and every `Life()` tick, because the leash component only re-checks when its anchor moves.

**Fight tuning (landed 2026-08-16).** The first playtest found the fight decided by one boolean: magic projectiles are deleted outright against antimagic, so a crew with a null rod was untouchable and a crew without one was paralysed. Now both projectiles carry an armor slope (`armor_flag = ENERGY`, 35 AP), the volley knocks down instead of paralysing, and Lift the Lid adds a telegraphed burning grave-dirt ground hazard that resolves by position, not antimagic. Read `lich_abilities.dm` for the numbers.

**The corruption.** `/datum/status_effect/lich_thrall` is genuine temporary mind control (`LICH_THRALL_DURATION`, 10 seconds), an explicit owner decision. It installs `/datum/ai_controller/lich_thrall` on the victim (precedent: `/datum/brain_trauma/special/primal_instincts`) and discards player input via `COMSIG_MOB_CLIENT_PRE_MOVE` and `COMSIG_MOB_CLICKON`. Attribution is heavy by design: named `visible_message` at apply and expiry, a green overlay, and `log_message(LOG_ATTACK)` on both parties. Guardrails live in `can_be_lich_thralled()`: 90-second per-victim immunity, never on non-conscious mobs, never stacks, antimagic (a tinfoil hat counts) blocks it; cuffs and stuns break it, and it ends when Ilthuun dies. Speech is left alone. **Do not rename or move `lich_thrall.dm`**: `voidcrew/modules/antag_ruins/ascension_oracle.dm` subclasses the effect (`/datum/status_effect/lich_thrall/word_frenzy`).

**The loot.** `drop_lich_hoard()` is called from the boss's death path. It is idempotent via `GLOB.lich_hoard_dropped`; that guard stops the site's `COMSIG_LIVING_DEATH` backstop paying twice, so do not remove it. It prefers the `loot_spot` turf captured by `link_interior()` (a footprint walk, because a global landmark scan once paid the hoard onto a docked player ship sharing the reservation z). The hoard (`GLOB.lich_hoard_contents`) is the whole payout: robe and horned crown (wizard-garb subtypes, so they carry `CASTING_CLOTHES` and let a plain crewmember cast garb-locked spells; the crown also claims nearby lesser undead), the verdigris staff (capped life-siphon that does nothing to undead), the one-use phylactery (revives you hurt and stunned, then shatters; explicitly not `/datum/component/phylactery`), the bridle (3 charges of 5-second possession, 60-second cooldown, loudly attributed), and three spell codices (`raise_thrall`, `verdigris_bolt`, `grave_mirage`). Everything is calibrated below the occult theme's `his_grace` ceiling (see [[modules/loot]]) by being bounded or conditional.

**Babel legacy.** The deleted Tongues of the Dead rite exposed two upstream bugs in `code/modules/spells/spell_types/tower_of_babel.dm`, both fixed and pinned by `/datum/unit_test/babel_cure` (`code/modules/unit_tests/voidcrew_lich.dm`): the cure sweep walks `GLOB.carbon_list`, not `GLOB.player_list` (clientless ghosted bodies), and `cure_curse_of_babel()` cures a body whose mind left mid-curse.

## Key files

- `voidcrew/_DEFINES/lich.dm` — spawn schedule, `LICH_BEACON_INTERVAL`, ward ids, `FACTION_LICH`, `LICH_GREEN`, `LICH_ANNOUNCER`
- `voidcrew/area/lich.dm` — the five lair areas (all `NOTELEPORT`, power-free)
- `voidcrew/modules/lich/lich_site.dm` — overmap site, persistence overrides, status beacon, `link_interior()`, victory, `SSovermap` scheduler, admin verbs
- `voidcrew/modules/lich/lich_wards.dm` — the four layer-gate machines
- `voidcrew/modules/lich/lich_mob.dm` — Ilthuun: phases, summon registry, leash and recall
- `voidcrew/modules/lich/lich_abilities.dm` — his spells, AI controller and planning subtrees
- `voidcrew/modules/lich/lich_thrall.dm` — the mind-control status effect and puppet AI
- `voidcrew/modules/lich/lich_loot.dm` — garb, staff, phylactery, bridle, `drop_lich_hoard()`
- `voidcrew/modules/lich/lich_spells.dm` — the three player-facing reward spells and codices
- `voidcrew/modules/lich/icons/` — `lich.dmi` (32×48 boss), `lich_garb.dmi`
- `_maps/voidcrew/RandomRuins/SpaceRuins/lich_lair.dmm` — 48×40 raid map (template stays `unpickable = TRUE`)
- `code/modules/unit_tests/voidcrew_lich.dm` — Babel cure test
- `code/modules/unit_tests/voidcrew_ruin_cleanup.dm` — asserts the lair never arms ruin cleanup

## Related systems

- [[modules/dynamic_events]] — the deleted rites were built on its framework; the leftover `ignores_ship_cooldown` flag in `event_base.dm` is now unused. The beacon runs on its own timer, not that scheduler.
- [[modules/colosseum]] — the other galaxy-announced opt-in site, and the source of the id-tagged poddoor pattern and `broadcast_galaxy()`. The colosseum mints real z-levels for a venue; this holds one turf reservation for a dungeon.
- [[modules/loot]] — the `occult` theme supplies the lair's guard markers (`zone_mobs/undead`, `/cult` and their `/boss` subtypes) and its loot caches, and its rare table sets the power ceiling the hoard is calibrated against.
- [[modules/overmap]] — `get_unused_overmap_square_in_zone_band()` for placement, the fleet waypoint register (`ship_waypoints.dm`), space-ruin load and cleanup; `SSovermap.Initialize()` arms the spawn chain.
- [[modules/antagonist]] / [[Antag-boons]] — the vestige ruins' `voidcrew/modules/antag_ruins/theme_wizard.dm` is the authoring pattern for the reward spells, and `ascension_oracle.dm` reuses the thrall effect.
- [[modules/comms]] — galaxy broadcasts ride Wideband, per the fork's no-telecomms design. Wideband is also how posses actually form.
- [[modules/missions]] — not integrated. A fleet-visible "kill Ilthuun" contract using the existing `kill_named` objective shape is the obvious next step.

## Status & known issues

- Status: `wip` — converted to opt-in on 2026-08-16 after rounds 14/15; the conversion and the fight retune have not been through a recorded playtest. TODO: needs human input on post-conversion playtest results.
- [ ] Phase pacing, 2800 HP, the 8-summon cap and thrall lethality are still reasoned guesses.
- [ ] Does Ilthuun aggro through the gallery fakeglass? The arena has see-through impassable sight slits, offset from his dais to reduce this, but it is unverified.
- [ ] The thrall `puppet_acting` seam is documented, not closed: a held item whose attack chain sleeps in a `do_after` could briefly honour the victim's own click. It fails in the harmless direction (victim regains agency).
- [ ] Third and later ships can only reach the lair by the survey console (encounter sites have two berths). Unverified whether the hull has a spacewalk-reachable entrance.
- [ ] `TRAIT_LICH_THRALL_SPENT` is a file-local define, so it shows as a raw string in the VV trait panel. Registering it would need edits to two upstream files.
- [ ] The three reward codices join upstream's `granter/action/spell/random` pool. Low odds and thematically fine; fixing it would mean editing upstream's static blacklist.
- [ ] Garb `*_inhand` states use one geometry for both hands, so right-hand sprites sit a few pixels off. Cosmetic.
- Hard design constraint to preserve: **the boss must never become a `/mob/living/basic/boss` or megafauna subtype**, and the lair must never be added to the `megafauna_arena_maps` whitelist in `code/modules/unit_tests/voidcrew_loot.dm` (the megafauna-in-ruins ban; see [[modules/loot]]).
- Side effect of the rite deletion: rites used to stamp `last_dynamic_event` on every hull, so ambient events went quiet during a live lich. Ambient events now keep running, so lich rounds feel busier, not quieter.
- Last meaningful change: 2026-09-16 (lair opted out of automatic ruin cleanup)

## Ideas / future work

- A fleet-visible, non-exclusive contract so the raid can be booked rather than only volunteered for (multi-claimant, never "someone else took this contract"); ties into [[modules/missions]].
- Unclaimed art: a 32×64 grey horned skeleton holding two green orbs, from the owner's reference folder, would suit the conjuration phase's summoned skeletons. TODO: needs human input on where that source file lives now.
- A second boss on the same chassis; the phase, summon and leash scaffolding is generic. The Choir plan ([[plans/choir]]) proposes extracting a shared galaxy-threat base from `lich_site.dm`; the beacon, waypoint and ward lifecycle is the shape it would inherit.

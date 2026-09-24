---
name: NPC Ships
description: AI-controlled pirate ships on the overmap - a self-healing pool of four, zone-dependent shakedowns (yellow) or boarding gauntlets (red), holopad negotiation, captain keys, and a global bounty board.
type: feature
status: wip
category: combat-ships
related: [modules/overmap, modules/ship_combat, modules/missions, modules/drug_smuggling, modules/holopads, modules/electronic_warfare, core/defines-and-helpers]
last-touched: 2026-09-17
---

# NPC Ships

> The opposition: a standing pool of pirate AI ships that hunt player crews inside their own zone band. In yellow they shake you down for credits (or cargo, if you are broke); in red they board you in waves and send a boss. Kill the crew, take the captain's key, and either claim the hull or turn the key in for the bounty.

## Overview

NPC ships are Voidcrew's PvE backbone on the overmap. `SSnpc_ships` keeps four pirate ships alive at all times, two in the yellow band and two in the red band, drawn from seven factions: Dutchman (skeletons), Grey Tide, Medieval, Geode (lustrous), Silverscale, IRS and Interdyne. Any faction can spawn in either band. The band decides behaviour, not the faction. Pirates never spawn in or fight in green.

Each pirate carries a captain with a command key and a real ship account ("hold") that crews can siphon back. Every pool pirate also gets a global bounty on the Mission Board. Multiple crews can hunt the same pirate; the first to turn in the captain's key wins. A second, non-pool NPC hull exists too: the NT customs corvette ("NTSV Vigilant") that the drug-smuggling mission dispatches to hunt a specific smuggler across zone lines.

## How it works

**Pool and lifecycle (`spawner_subsystem.dm`).**
- `SSnpc_ships` inits after SSshuttle and SSovermap_zones. `initialize_pirates()` spreads `pirate_count_target = 4` across `pool_zones` (red, yellow) round-robin, picking unique factions. The header docstring now matches the code (4 pirates).
- A pirate is "resolved" when its crew aboard is wiped, when its key is claimed at a helm or turned in, when it is abandoned or deleted, or when it is disarmed. Hull destruction (crash-landing) does **not** resolve it: a wreck with live crew aboard holds its slot until someone boards and finishes the fight.
- `/obj/structure/overmap/ship/npc/notify_spawner_resolved()` is the single latch for every resolve path. It reports `pool_zone_type` so the replacement spawns in the same band even if the hull has since moved or crashed.
- `fire()` runs every 30 s and calls `reconcile_pool()`. It re-derives the population from live state (crew actually alive and aboard, spaced survivors swept, disarmed hulls retired) and tops up any band deficit. It exists because the event-only design was shown to wedge the pool. `in_flight_spawns` claims prevent double-spawns while a template loads; stale claims expire after 3 minutes.
- Ships load via `SSshuttle.run_template_load()` into a `/datum/map_template/shuttle/voidcrew/pirate_*` template (in `voidcrew/mapping/shuttles/`). `initialize_ai()` then builds the combat interface, AI controller and crew. `fund_hold()` rolls the hull's starting balance from `hold_credits_min/max`, scaled by zone (green 0.75, yellow 1, red 1.5).
- Crew and boarders are faction basic mobs (`/mob/living/basic/trooper/pirate/faction/...`). Their health is scaled at the spawn site by `scale_npc_ship_pirate_health()` (x1.8 crew and boarders, x1.6 bosses), not on the mob type, because ruins, planets and missions reuse the same types.

**The hull (`npc_ship.dm`).** `/obj/structure/overmap/ship/npc` extends the player ship. Per-ship tunables: `hostile`, `territory_range`, `zone_confined`, `speed_limit`, `thrust_power`, `lock_time`, `laser_cooldown_time`, `missile_cooldown_time`, `global_weapon_cooldown_time` (5 s), `retreat_without_weapons`, `siphon_goal_percent`, `scan_time`, `min_target_wealth`, `crew_min/max`, `crew_types`, `captain_type`, `shuttle_template`. `/npc/pirate` adds negotiation config (`negotiation_dialog_type`, `min/max_negotiation_demand`, `fixed_item_demand`), boarding pods, phased-boarding config (`boarding_wave_sizes`, `boss_type`, `wave_taunts`, `broke_lines`). Faction subtypes live in `faction_pirates/faction_pirate_ships.dm`.
- NPC movement is discrete (one tile per behaviour tick). Since the #239 fixes, surviving engine parts form a step budget (`refresh_thrust_state()`, `thrust_fraction()`, `consume_thrust_step()`), so shooting thrusters off slows and then strands a pirate.
- `update_boarding_state()` marks the hull boardable at 75% integrity or below, while interdicted, or with no working engines.

**AI (`npc_ship_controller.dm`, `subtrees/`, `behaviors/`).** `/datum/ai_controller/npc_ship` has no `ai_movement` and never idles. Two planning subtrees: `npc_ship_combat` (a state machine keyed on `BB_NPC_COMBAT_STATE`) and `npc_ship_movement` (patrol circuit, chase, return-to-route, return-to-zone, roaming, retreat). `BB_NPC_SPAWN_ZONE` confines a ship to its spawn band unless `zone_confined` is FALSE. Overmap A* and patrol circuit generation are in `overmap_pathfinding.dm`.
- `scan_threats` acquires the first flying, visible (not cloaked or nebula-hidden), crewed player ship it finds in the same zone within `territory_range`, skipping ships with tribute immunity or recent scan memory. Only one pirate may engage a target at a time (`engaging_pirate_ref` on the target ship).
- **Yellow band:** wealth scan (`scan_time`, 6 s) then a hail. If the crew ignores or refuses the hail, the pirate locks on and enters `SIPHONING`: interdictor plus data siphon only, no guns and no pods. If the scan finds less than `min_target_wealth`, the pirate hails for cargo instead (`BB_NPC_BROKE_BARTER`); ignoring that brings one crew-scaled boarding wave and no boss, after which the pirate breaks off. Scan memory: an abandoned scan holds the target off for 1 minute, a finished one for 5.
- **Red band:** no wealth scan; the pirate hails straight away. Ignoring or refusing starts the phased boarding gauntlet: interdiction at +5 s, announcement at +8 s, then 3 waves (30 s breaks, 3 minute per-wave limit), then the faction boss. Wave sizes scale with the target's crew count (x0.75 to x1.5). Killing the boss puts the pirate in `DISABLED` and makes it boardable and claimable.
- **Player aggression** (targeting or locking the pirate while it hails, negotiates or siphons) skips all of that and goes to full ship combat. In `COMBAT` the AI picks one weighted action per tick: fire weapons (lasers against shields, missiles against hull), boarding pods (favoured when shields are down, max 10 hostiles aboard), interdictor, or siphon (never in red).
- `check_weapons` sends a physically disarmed pirate into `RETREATING` (burst shields to break interdiction, cloak). Retreat ends on distance (15 tiles), target loss, or a 2 minute cap. A disarmed hull frees its pool slot and gets a 10 minute salvage window (`disarmed_despawn_at`); `SSovermap.sweep_derelicts()` tears it down afterwards unless claimed.
- A crew-wipe check (15 s grace) ends raids whose target crew is all dead; the pirate then disengages.
- A parked hull (force-docked or crashed) stays AI-silent until `undock_recovery` undocks it after 3 minutes berthed.

**Combat interface (`npc_combat_interface.dm`).** `/datum/npc_combat_interface` finds and drives the hull's own laser turrets, missile launchers (loaded with virtual missiles), interdictor and cloak. It fires the same `/obj/machinery/ship_combat/*` machines players use, so zone rules and counterplay are symmetric. `has_intact_weapons()` (weapons physically present) is the disarm test; `has_any_weapons()` (can fire this instant) must not be used for that.

**Negotiation (`negotiation/`).** Pirate hails ring every holopad aboard the target and appear as incoming calls in the stock Holopad UI (hooks in `code/game/machinery/hologram.dm`). There is no holopad subtype; `pirate_comms_holopad.dm` adds vars and procs to `/obj/machinery/holopad`. Answering (`answer_hail()`) creates a `/datum/pirate_negotiation` and a captain hologram (`/obj/effect/overlay/holo_pad_hologram/pirate`). Clicking the hologram opens a radial: pay credits, give items, or refuse.
- Credit demand is about 25% of the target's balance, modified by combat state, faction `demand_multiplier`, and pirate damage, then clamped to the faction's min/max. An item demand from `GLOB.pirate_item_demands` (`cargo_demands.dm`) is always offered as the alternative. Barter negotiations accept only items and raise the demand by one unit if the crew stalls past the second warning.
- Items are delivered on any mission pad aboard (the pad's `tribute_negotiation` slot). Paid credits go into the pirate's own hold, so they can be siphoned back.
- Timeout is 2 minutes times the faction `patience_modifier`. Moving the ship during negotiation first gets you interdicted with the demand raised x1.5; a second move ends talks. Paying grants 5 minutes of immunity from that pirate.
- `faction_dialog.dm` holds each faction's lines and multipliers.

**Keys, claiming and bounties.**
- `/obj/item/ship_key` (`ship_key.dm`) spawns on the captain and drops on death. Using it on the pirate's helm claims the ship (`attempt_claim_ship()` in `voidcrew/modules/shuttle/helm/_helm.dm`): AI and combat interface are removed and the hull joins the normal ship lists. Unclaimed NPC hulls cannot be joined from the lobby.
- After a crew wipe the hull stays claimable for `abandonment_delay` (10 minutes), then goes through the normal derelict clocks in [[modules/overmap]].
- `SSbounty` (`bounty/bounty_subsystem.dm`) creates one `/datum/pirate_bounty` per pool pirate (2 s after a replacement spawns). Reward is 5000 (yellow) or 15000 (red, "heavy"), +/-20%. A ship may hunt one bounty at a time; abandoning one blocks re-accepting it. Paid tracking costs 25% of the reward and charts a live-following waypoint on the helm (via the waypoint's `tracked_target`).
- Turn-in happens at the Mission Board with the key on the linked pad (`voidcrew/modules/missions/mission_board.dm`). Payout is credits plus 2 missiles (heavy for red), a pirate weapon crate (`bounty_loot.dm`), and 1 or 3 ship parts.
- A bounty fails when the key is destroyed, when the ship is claimed at a helm, or when the hull is "destroyed" (`COMSIG_SHIP_DESTROYED`, which fires on crash-landing).
- `SSbounty` also stores player-posted bounties (`/datum/player_bounty`, defined in the missions module).

**Boarding pods and patrols.** `create_boarding_pod()` / `create_boss_boarding_pod()` (`boarding_pod.dm`) drop a boarder in a supplypod-style pod on a turf aboard the target. The boarder then runs `mob_patrol.dm`: a door-to-door JPS patrol built from a room graph of the target ship, which bashes doors pirates have no access to and sweeps rooms and lockers.

**Data siphon (`faction_pirates/pirate_siphon.dm`).** `/obj/machinery/shuttle_scrambler/ship_siphon` drains a locked target's account into the machine, up to `siphon_goal_percent` of the target's balance for that run, then triggers retreat. Boarding the pirate and using the siphon dumps the stored credits as holochips. Players can build and use it too (from the combat console).

**NT customs patrol (`faction_pirates/nt_patrol.dm`).** `dispatch_nt_patrol()` spawns `/npc/pirate/nt_patrol` 4-6 tiles from a quarry. It is `hostile = FALSE`, not zone-confined, demands an exact fine or the contraband itself (`fixed_item_demand`), and escalates through the same interdiction, boarding and boss pipeline. `/datum/nt_patrol_director` re-engages after the quarry undocks and gives up after a cumulative timeout. When disabled it warps out: no loot, no claim. Only caller: `voidcrew/modules/drug_smuggling/mission.dm`.

**Admin tools.**
- "Spawn NPC Ship" and "NPC Ship Status" (`/client/proc`, category Overmap.NPC). They are defined in `spawner_subsystem.dm` and registered in `voidcrew/modules/overmap/code/controllers/subsystem/shuttle.dm`.
- `admin_verbs.dm` holds debug verbs: Spawn NPC Pirate (a single mob with patrol AI), Force Z-Level Active, and two room-visualisation verbs.
- The admin overmap management panel (`voidcrew/modules/admin/overmap_management.dm`) can also spawn pirate hulls and shows the retired-hull deletion timers.

## Key files

- `voidcrew/modules/npc_ships/code/_defines.dm` - every blackboard key, combat state, timing constant, and hold and health multiplier (module-local, not in `_DEFINES/`)
- `voidcrew/modules/npc_ships/code/spawner_subsystem.dm` - `SSnpc_ships`, pool, reconcile, template load, Overmap.NPC admin verbs
- `voidcrew/modules/npc_ships/code/npc_ship.dm` - `/obj/structure/overmap/ship/npc` and `/npc/pirate` base, crew spawn, resolve latch, disarm retirement, thrust budget
- `voidcrew/modules/npc_ships/code/npc_ship_controller.dm` - AI controller, aggression signals, negotiation hand-off, phased boarding, crew tracking
- `voidcrew/modules/npc_ships/code/subtrees/`, `behaviors/` - combat and movement planning plus behaviour nodes (scan, hail, lock, fire, siphon, retreat, patrol, chase, undock recovery)
- `voidcrew/modules/npc_ships/code/npc_combat_interface.dm` - AI hands on the ship-combat machines
- `voidcrew/modules/npc_ships/code/overmap_pathfinding.dm` - overmap A*, patrol circuits
- `voidcrew/modules/npc_ships/code/negotiation/` - negotiation datum, holopad hooks, hologram and radial, faction dialog, item demands
- `voidcrew/modules/npc_ships/code/boarding_pod.dm`, `mob_patrol.dm` - boarding pods and boarder patrol/room-sweep AI
- `voidcrew/modules/npc_ships/code/faction_pirates/` - faction hull subtypes, mobs, bosses, corpse outfits (also used for holograms), turrets, data siphon, NT customs patrol
- `voidcrew/modules/npc_ships/code/bounty/` - `SSbounty`, `/datum/pirate_bounty`, loot crates
- `voidcrew/modules/npc_ships/code/ship_key.dm` - captain's command key
- `voidcrew/modules/npc_ships/code/admin_verbs.dm` - debug verbs (mob spawn, z-level activity, room visualisation)
- `voidcrew/mapping/shuttles/pirate_*.dm`, `nt_patrol.dm` - hull templates
- `voidcrew/_DEFINES/ship_signals.dm` - `COMSIG_SHIP_KEY_*`, `KEY_DESTROYED_*`, `COMSIG_SHIP_DESTROYED`
- `code/modules/unit_tests/voidcrew_npc_boarding_docking.dm`, `voidcrew_npc_disarm.dm`, `voidcrew_helm_access.dm` - unit tests touching NPC hulls

## Related systems

- [[modules/overmap]] - spawn turfs come from `SSovermap_zones`; `SSovermap.sweep_derelicts()` retires disarmed and abandoned pirate hulls; tier-3 radar lists pirates as hostile contacts
- [[modules/ship_combat]] - the AI fires the same turrets, launchers, interdictor and cloak players use, under the same zone rules
- [[modules/missions]] - the Mission Board hosts the bounty tab, key turn-in and paid tracking; mission pads receive tribute items
- [[modules/holopads]] - pirate hails ride the holopad's incoming-call list and use its ship lookup
- [[modules/drug_smuggling]] - the only caller of `dispatch_nt_patrol()`
- [[modules/electronic_warfare]] - most EW payloads work on NPC hulls (`works_on_npc`)
- [[modules/shuttle]] - the helm console handles key claims and converts an NPC hull to player control
- [[core/defines-and-helpers]] - shared ship signals in `voidcrew/_DEFINES/ship_signals.dm`; NPC-specific defines are module-local

## Status & known issues

- Status: wip. Heavy churn through September 2026. Several timings are commented "INVENTED value, not playtested" (`global_weapon_cooldown_time`, `NPC_PARKED_RECOVERY_DELAY`).
- [ ] In a yellow raid, a boarding wave that times out escalates to waves 2 and 3 and then a boss. `handle_wave_timeout()` compares against `NPC_BOARDING_WAVE_COUNT` (3) instead of `get_boarding_wave_count()`.
- [ ] A bounty fails as soon as the pirate crash-lands (`COMSIG_SHIP_DESTROYED`), although the captain and key survive in the wreck and the pool slot is deliberately held. TODO: needs human input on whether shooting a pirate down should void the bounty.
- [ ] `BB_NPC_FAILED_NEGOTIATION_SHIPS` is written ("no second chances") but never read, so a refused ship can be hailed again later.
- [ ] Dead defines: `NPC_SHIP_MAX_SHIPS` and `NPC_SHIP_SPAWN_INTERVAL` (the pool size is `pirate_count_target`). A stale comment in `combat_subtree.dm` says 60 s between waves; the define is 30 s.
- [ ] `voidcrew/modules/npc_ships/_npc_ships.dme` is a stale, partial include list. The real includes are in `tgstation.dme`, so a new file must be added there.
- [ ] `mob_patrol.dm` defines `/datum/ai_behavior/patrol_walk_through` twice. The second block overrides the first, so the first is dead code.
- Trap: use `has_intact_weapons()` for "is this pirate disarmed?". `has_any_weapons()` reads FALSE between shots and caused pirates to flee mid-fight.
- Trap: raid band decisions read the **target's** turf (`get_raid_zone()`), not the pirate's. Pirates sit up to `territory_range` tiles away, often across a band line.
- Last meaningful change: 2026-09-17 (scan-abort loop fix: abandoned scans remembered for 1 minute, finished ones for 5; earlier in September: armed pirates no longer retreat between shots, and the large zone-economy merge brought the pool reconcile, the hold/siphon economy, the yellow barter raids, the thrust budget and the NT patrol).

## Ideas / future work

- Non-pirate factions: partly started. The NT customs patrol is a non-pirate NPC hull, but it is only dispatched by missions and never joins the pool. Traders and patrols as ambient pool ships would diversify the overmap.
  - **Roaming trader ships** - rare timed encounters with special or discounted stock; the primary store is static trader outposts per [[Loot-economy]], with roaming merchants as a stretch goal
- Faction reputation or standing with pirate factions, carrying across sessions
- **Antag NPC ships with progression** - a pirate ship that grows over the round (more crew, better gear, escalating encounters), so the AI threat becomes a round arc rather than flat ambient danger
- **Wizard NPC ship** as a high-tier or rare encounter
- **Faction-specific attack types** - Interdyne uses chemical weapons, Skeletons board with melee swarms, and so on, so faction identity reads in combat rather than only in sprites and dialog
- **Dedicated antagonist integration pass** - NPC ships are effectively the round's antag layer; formalise the link with [[modules/antagonist]] so admin tools and round-end reporting know about them
- **Drug and contraband buyers** - pirate ships that buy illicit goods, a player-to-NPC trade loop alongside rob-and-board (the drug-smuggling mission currently only brings NT customs after smugglers)

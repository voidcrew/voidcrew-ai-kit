---
name: Ship Combat
description: Console-driven ship-to-ship combat. One weapons console locks a target and drives missile launchers, laser turrets, assault pod tubes, a shared shield pool, a cloak, an interdictor, a data siphon and the electronic warfare suite, all gated by overmap zones.
type: feature
status: wip
category: combat-ships
related: [modules/electronic_warfare, modules/overmap, modules/npc_ships, modules/drop_pod, modules/player_outposts, modules/trade, modules/research, modules/shuttle, core/defines-and-helpers]
last-touched: 2026-09-19
---

# Ship Combat

> A multi-station combat suite where one player drives a weapons console while gunners load missiles, engineers manage shield power, boarders climb into assault pods, and the other ship tries to do the same back.

## Overview

Ship combat is the player-facing PvP/PvE layer on top of the overmap. A weapons console acts as the bridge: the operator picks a contact on a tactical scope, holds a lock on it, then enters "attack mode", a camera view of the target's hull where they aim and fire. Other crew physically build and load missiles, seal boarders into assault pods, keep laser turret cells charged and set the shield power slider. Fights are about coordinating roles across the ship more than about reflexes.

The system is gated by overmap zones. Weapons only fire in the Red (Lawless) zone. Locks, interdiction and boarding also work in the Yellow (Contested) zone, and nothing works in the Green (Neutral) zone. (The old version of this page said weapons fire in Yellow too; the code says Red only.) Beyond raw weapons it has a shared shield pool, an interdictor that pins a target in place, a cloak that hides the ship on the overmap, a data siphon that drains the target's bank account, and [[modules/electronic_warfare]] for hacking the target's systems. Missiles and assault pods can also besiege raidable player outposts.

## How it works

### The console and target lock

`/obj/machinery/computer/camera_advanced/ship_combat` (`console/console_parent.dm`) is the hub. Only crew of the console's own ship can use it (`is_crew_member()`, which checks `ship_team.members`). Admin ghosts with AI interact bypass that. AIs reach it through an `attack_ai` override in `voidcrew/edits/machinery/silicon_ship_systems.dm`.

It keeps weakref lists of linked launchers, turrets, pod tubes and shield generators, and single weakrefs to an interdictor, a cloak and a siphon. Every machine buffers itself on a multitool; using the multitool on the console links it (`console_linking.dm`). Most machines also try to auto-link to a console on the same hull 2 seconds after they spawn (`attempt_auto_link()`). Launchers and pod tubes only auto-link if they already sit on the hull exterior.

Lock flow (`console_targeting.dm`):

1. The scope lists ships within `COMBAT_TARGETING_RANGE` (3 tiles) that are not cloaked, plus raidable player outposts in range.
2. `start_targeting()` refuses if our ship is docked or hidden in a nebula, if either side is in the Green zone, if line of sight is blocked (`has_los_to()`, nebulas block it), or if the target is not `is_combat_targetable()`.
3. The target gets `COMSIG_SHIP_BEING_TARGETED` and a "Hostile ship acquiring weapons lock!" notice. A 5 second timer (`COMBAT_TARGETING_TIME`) runs. Moving out of range, into Green, or behind a nebula during the wait cancels it.
4. `complete_targeting()` sets `target_ship` and sends `COMSIG_SHIP_WEAPONS_LOCKED`. That adds us to the target's `locked_on_by` list, interrupts its autopilot, and knocks it out of cloak. A completed lock also identifies both ships to each other (`mark_vessel_identified()` in the overmap's `ship_sensors.dm`). Until then an unidentified contact shows as "unknown contact" with no shield or hull readout (`knows_contact()` / `contact_label()`).

A held lock is dropped when the operator clears it, the target is deleted, either ship hides in a nebula (`COMSIG_SHIP_GOING_DARK`), or our ship docks. See the known issues for what does not drop it.

### Attack mode and the camera

`enter_attack_mode()` (`console/console_camera_control.dm`) needs a lock and the target within `COMBAT_MISSILE_LOCK_RANGE` (2 tiles). It hands the user a remote eye, `/mob/eye/camera/remote/ship_combat` (`console/camera_eye.dm`). The eye can only sit on the target's footprint (`combat_camera_can_view()`). Clicking a tile on the target moves the eye there, and a pulsing reticle marks it (`console/console_screens.dm`). The user sees turfs and objects but not mobs.

Interior tiles are covered by camera static. Visible tiles are the ones within `COMBAT_CAMERA_VISIBILITY_RANGE` (1) of space, plus tiles next to an open breach whose floor survived (added 2026-09-19 for laser breaches). The static rebuilds 0.5 seconds after each `COMSIG_SHIP_HULL_HIT` on the target.

Fire controls are action buttons while in the camera (`console/console_actions.dm`) and buttons in the UI: fire one missile, fire all missiles, fire one laser, fire all lasers, launch pod, set laser power, pick missile type, pick approach side. While attack mode is active, a move that takes the target past 2 tiles or into Green drops the user out of the camera.

### Weapon mounts

All three weapons are `/obj/machinery/ship_combat` subtypes and share `_weapon_mount.dm`:

- **Exterior rule.** A mount fires only if a neighbouring tile is outside its ship's shuttle areas (`is_on_exterior()`, cached while anchored).
- **Wall mounting.** Launchers, turrets and pod tubes can be unwrenched and dragged onto an adjacent hull wall to sink them into the plating (`wall_mountable`, 5 seconds). Wrenching one loose pops it back onto the deck.
- **Approach geometry.** Shots do not travel the overmap. They spawn in the target's own reservation, 10 tiles outside its bounds (`get_combat_bounds()`), and fly in. With no side chosen, `find_clear_approach_direction()` picks the shortest side with a clear path, so shots come in through existing breaches. The operator can force North, South, East or West.

### Missiles

- **Build.** A frame (`/obj/structure/ship_missile`, `missile_item.dm`) is wired with cable, gets a tracking circuit, then a payload, then is sealed with a screwdriver. Payloads are a warhead bomb core (light, standard or heavy) or a chemical payload: an assembled chem grenade or a loaded `/obj/item/bombcore/chemical`. Pre-armed subtypes (`/obj/structure/ship_missile/armed/*`) exist for shops and admins.
- **Load.** Drag the armed missile onto an anchored launcher (`missile_launcher.dm`, 4 seconds). The launcher stores a data list and deletes the frame. A chemical payload item moves into the launcher. Using the launcher by hand pulls the missile back out.
- **Fire.** A launch visual plays, and 1.5 seconds later `create_ship_missile()` spawns an `/obj/effect/ship_missile` (`missile_effect.dm`). It homes on the aimed tile and explodes on arrival or on the first dense thing it hits. Explosions skip the bomb cap. Sound and screen shake are limited to the target's areas (`_ship_effects.dm`). Chemical missiles detonate their real grenade or core at the impact tile.
- **Numbers.** Warhead explosion ranges (devastation/heavy/light/flame): light 1/2/3/1, standard 2/3/5/3, heavy 3/5/7/4. The warhead's `ship_damage` (200/400/600, `MISSILE_DAMAGE_*`) is only used against shields: ship shields take half, and outpost shields lose that much charge. Chemical missiles count as light.

### Laser turrets

`laser_turret.dm`. Each turret has an internal power cell that trickles in from the grid. A shot costs `LASER_POWER_BASE` (2000) × power level from the cell. Base damage is 50 × power level (0.25 to 2.0, set per console). The cooldown is 2 seconds. Micro-lasers add damage, capacitors speed up charging, and servos cut the cooldown. The cap is `LASER_MAX_TURRETS` (10) per hull, counted across every console aboard.

The beam (`laser_effect.dm`) passes windows, grilles, tables and railings. It burns mobs and objects along its path and stops at the first wall or shield. Shields take 1.5× damage. Walls take only 10% damage below 150% power, and much more above it. "Fire all" pays every ready turret's cost and fires one combined beam with their summed damage. Lasers only hit ships, never outposts. An EMP drains the cell and stalls the turret.

### Assault pods

`assault_pod.dm`, and see [[modules/drop_pod]] for the pod itself.

- **Load.** Drag a drop pod onto a tube (`/obj/machinery/ship_combat/pod_launcher`, 6 seconds). Boarders then drag themselves onto the tube to climb in, and the hatch is sealed from the pod or with a crowbar on the tube. The tube only fires a sealed, unused pod.
- **Warning.** If the target's shields are up, the console asks for confirmation first. A pod that meets a shield kills everyone inside.
- **Flight.** After 1.5 seconds the pod flies as `/obj/effect/ship_missile/assault_pod`, slower than a missile. On impact it cuts through up to `ASSAULT_POD_BREACH_DEPTH` (2) blocked tiles along its path and refuses indestructible plating. It sets down on the first open tile, then sets off a small light-only shock. The armoured pod keeps its hatch shut on arrival.
- **Signals.** The target gets `COMSIG_SHIP_BOARDED`, `COMSIG_SHIP_HULL_HIT` and `COMSIG_SHIP_EXPLOSIVE_DAMAGE`.

### Shields

The shield is one pool per ship, stored on the overmap ship object (`shield_health`, `shield_max_health`, `shield_overhealth`, and the procs `absorb_shield_damage()`, `break_ship_shields()`, `reactivate_ship_shields()` in the overmap's `ship.dm`). Each `/obj/machinery/ship_combat/shield_generator` (`shield_generator.dm`) adds to that pool: 500 max health and 10 regen per second at tier 1. Capacitors add health, micro-lasers add regen, and servos cut power. Up to `SHIP_MAX_SHIELD_GENERATORS` (4) join one hull.

- **Power.** The console slider (0 to 200%) sets `shield_power_allocation` on the ship and every generator. Draw is (1.5 kW + 15 W per unit of ship mass) × allocation × efficiency. Above 100% the pool banks overhealth, capped at half of max health.
- **Raising.** Shields come up at 50% of max health (`SHIP_SHIELD_RAISE_CHARGE_MULT`), or at the health they had when shut down manually, whichever is higher.
- **Breaking.** At 0 health the pool breaks and cannot be raised for `SHIP_SHIELD_BROKEN_COOLDOWN` (30 seconds). A manual shutdown also starts that cooldown, but keeps the stored health.
- **Walls.** The first active generator spawns `/obj/structure/ship_shield_wall` segments on the space tiles around the hull (`shield_wall.dm`). They block everything, including crew, and gib any mob standing where one appears. Missiles and meteors that bump a wall damage the pool. Lasers damage it through `absorb_laser_damage()`.
- **Hit multipliers.** Missiles ×0.5, lasers ×1.5, meteors ×1.
- **Status text.** When shields cannot come up, `get_shield_blocker_reason()` tells the crew why.
- **Cloak conflict.** Raising shields drops an active cloak.

### Cloak

`cloak_device.dm`. One per ship; a second device reports itself offline. Activating it makes the overmap ship invisible (`INVISIBILITY_ABSTRACT`) and drops the shields.

- **Duration.** 30 seconds plus 15 seconds per capacitor tier, so 60 seconds with two tier-1 capacitors. NPC hulls can override this.
- **Recloak delay.** 60 seconds, minus 5 seconds per micro-laser tier above 1, never below 30 seconds.
- **Power.** 5 kW + 50 W per unit of ship mass. Scanning modules cut it.
- **Refusals.** It will not activate while the ship is interdicted or while any ship holds a completed lock on it.
- **Drops.** It drops when this ship fires (`COMSIG_SHIP_WEAPON_FIRED`), when a hostile lock completes, on any overmap hazard except a nebula, on power loss, or when the timer ends.

### Interdictor

`interdictor.dm`. It needs a locked target within `INTERDICTOR_RANGE` (2). It works outside the Green zone, only while our ship is flying, and not while we are interdicted ourselves.

- **Warmup.** A 5 second warmup ramps the slow in.
- **Lock.** On lock the target's momentum is zeroed. Crew are thrown if it was moving fast. Its speed is capped at 15% to 75%, depending on power (25 to 200%) and capacitors. It cannot cloak and cannot undock for 30 seconds.
- **Power.** Draw scales with our own ship's mass: 3 kW + 40 W per unit of mass.
- **Cooldown.** A completed lock that ends costs a 5 minute cooldown. Servos cut it.
- **Shield burst.** The target can burst out by spending its whole shield pool. It needs at least 500 × power × capacitor multiplier in health plus overhealth (`burst_shields_break_interdiction()` in `ship.dm`). A burst out of a completed lock only costs the attacker a 30 second cooldown.
- **Force dock.** With the lock held and both ships on the same tile, the ship-to-ship dock action (`ship_act()` in `ship.dm`) calls `force_dock_target()` instead. That docks instantly and blocks the target from undocking for 2 minutes.

### Data siphon

The machine is `/obj/machinery/shuttle_scrambler/ship_siphon`. It lives in [[modules/npc_ships]] (`faction_pirates/pirate_siphon.dm`) because pirates use it, but players can research it or buy the board. Linked to the console, it runs against the locked ship. It needs at least 50 credits in the target account and warms up for 5 seconds. It then freezes the target's account and drains 25 credits per tick. A crewed ship loses at most 25% of its balance per run; a pirate hull can be drained completely. Credits pile up in the machine. The run stops when the console no longer holds that target.

### Electronic warfare

EW is a fourth discipline built into this module (`electronic_warfare/`). A suite machine linked to the console runs exploit cartridges against the locked target's subsystems: lights, doors, air, radio, drive, weapons, shields. A signature meter can trace the attacker, and the target can purge the intrusion. It adds the console's Exploits tab and part of its Defense tab, using chained overrides so the `console/` files are not edited. Full details are on [[modules/electronic_warfare]].

### Zones, outposts and what can be targeted

- `ZONE_WEAPONS_ALLOWED` is Red only. Launchers, turrets and pod tubes each check `SSovermap_zones.weapons_allowed_at()` for their own ship in `can_fire()`. If the zone is why nothing fired, `explain_zone_weapons_lock()` tells the gunner.
- Siege exception: when the locked target is a raidable player outpost, launchers and pod tubes may fire from Yellow as well (`is_siege_shot_allowed()`, switched on by `PLAYER_OUTPOST_YELLOW_SIEGE_ENABLED` in `_DEFINES/player_outposts.dm`).
- Outposts plug in through the combat target API on `/obj/structure/overmap` (`is_combat_targetable()`, `get_combat_bounds()`, `combat_camera_can_view()`, `get_combat_camera_turfs()`, `get_combat_default_turf()`, `ship_notify()`). An outpost shield envelope stops missiles and pods through `try_outpost_shield_intercept()` in `player_outposts/outpost_shield.dm`. Lasers, interdiction and the siphon refuse non-ship targets.

### Damage model

Weapons never subtract abstract hit points. They destroy and damage turfs. The overmap's turf-mass integrity model (`ship_damage.dm`, `evaluate_integrity()` in `ship.dm`) turns lost hull into the integrity readout and, past a threshold, the disabled state. Missiles, lasers and pods interrupt the target's autopilot.

### Shuttle and docking interplay

- Shield walls are torn down right before every shuttle move (`COMSIG_ATOM_BEFORE_SHUTTLE_MOVE`) and respawned after the dock or undock completes. The generator's `process()` has a backstop for moves that never send the dock signal.
- Shields cannot run in a ship-to-ship dock, in either direction. Docking to a planet or ruin keeps them.
- Our ship docking clears its locks. Locks cannot be acquired while docked, and the interdictor cancels when we dock.

### Signals

Defined in `voidcrew/_DEFINES/ship_combat.dm`.

| Signal | Sent by | Main listeners |
|---|---|---|
| `COMSIG_SHIP_BEING_TARGETED` | console lock start | NPC ship controller |
| `COMSIG_SHIP_WEAPONS_LOCKED` | console lock complete | target ship (`locked_on_by`), cloak, NPC controller |
| `COMSIG_SHIP_WEAPONS_LOCK_LOST` | console lock clear | target ship (`locked_on_by`) |
| `COMSIG_SHIP_WEAPON_FIRED` | every weapon and missile | cloak (decloak) |
| `COMSIG_SHIP_CLOAK_CHANGED` | cloak | console |
| `COMSIG_SHIP_HULL_HIT` | missile, laser, pod impact | combat camera static, NPC controller |
| `COMSIG_SHIP_EXPLOSIVE_DAMAGE` | missile, pod impact | NPC ship mass recalculation |
| `COMSIG_SHIP_SHIELD_HIT` | ship shield pool | NPC controller |
| `COMSIG_SHIP_INTERDICTED` | interdictor lock complete | NPC ship |
| `COMSIG_SHIP_GOING_DARK` | overmap nebula hide | console (drops locks) |
| `COMSIG_SHIP_EW_*` | EW payloads | see [[modules/electronic_warfare]] |

### The console UI

`tgui/packages/voidcrew_tgui/interfaces/ShipCombatConsole.tsx` was rebuilt in the 2026-09-07 merge. It is a fixed 1200×760 faceplate that scales with the window. Panel positions come from a `GEOMETRY` table, and the art `console/combat_faceplate.png` (served as `/datum/asset/simple/combat_faceplate`) is drawn to match it, so move both together.

- **Left rail.** Shields, hull, EW signature, cloak and siphon panels.
- **Centre.** A polar tactical scope drawn in tgui, not a BYOND camera map, with a contact drawer beside it. The drawer has tabs: Contacts, Exploits, Defense, Systems.
- **Bottom row.** Tubes, lasers, interdictor and an ops panel.

The Defense tab shows who has us locked, the shield-burst button when interdicted, and EW intrusions with Purge. `ui_data()` is in `console/console_ui.dm`.

## Acquisition

- **Research.** `research.dm` defines the nodes. The gate is `TECHWEB_NODE_SHIP_COMBAT` ("Shuttle Warfare Systems", the console board). Branching from it:
  - Missiles: launcher, frame, tracking, light warhead.
  - Standard ordnance, then heavy ordnance.
  - Cloak.
  - Shields: ship generator plus the outpost shield generator.
  - Lasers.
  - Interdictor.
  - Data siphon.
  - Assault pods: tube, drop pod, armoured pod.
  - Electronic warfare.

  `has_ship_combat_research()` reads the gate node for mission boards and onboarding advice.
- **Cargo.** `cargo_packs.dm`: missile frames, tracking circuits, light, standard and heavy warheads, an assembly kit, a launcher kit, and a combat starter pack with the console and launcher boards.
- **Shops.** See [[modules/trade]].
  - Outfitter sells the laser turret board, tracking circuits, a standard warhead and armed light, standard and heavy missiles. The missile launcher board is one of its hard-contract rewards.
  - Black market sells the shield generator, interdictor, data siphon and EW suite boards. The cloak board is one of its hard-contract rewards.
- **Mapped.** The pirate NPC hulls, the NT customs patrol and the Blackbeard combat hull come with combat machines. Other hulls build them from boards.

## Key files

- `voidcrew/modules/ship_combat/console/` — `console_parent.dm` (type, vars, crew check), `console_targeting.dm` (lock, zone and range checks, contact naming), `console_firing.dm` (fire keys, pod launch, zone explanations), `console_camera_control.dm` (attack mode), `camera_eye.dm` (eye, interior static), `console_linking.dm` (multitool linking, shield cache), `console_ui.dm` (tgui data and actions, faceplate asset), `console_actions.dm` (action buttons), `console_screens.dm` (reticle), `circuit.dm` (board)
- `voidcrew/modules/ship_combat/_weapon_mount.dm` — exterior check, wall mounting, approach geometry shared by the three mounts
- `voidcrew/modules/ship_combat/missile_launcher.dm`, `missile_item.dm`, `missile_effect.dm` — launcher, frame and warheads, flying missile
- `voidcrew/modules/ship_combat/laser_turret.dm`, `laser_effect.dm` — turret and beam
- `voidcrew/modules/ship_combat/assault_pod.dm` — pod in flight, breach logic, launch tube
- `voidcrew/modules/ship_combat/shield_generator.dm`, `shield_wall.dm`, `shield_effect.dm` — generator, wall segments, hit visuals
- `voidcrew/modules/ship_combat/ship_shieldgen.dm` — `/obj/machinery/shieldgen/ship`, a tg shieldgen with a reactivation cooldown. Nothing places or builds it.
- `voidcrew/modules/ship_combat/interdictor.dm` — interdictor, force dock, kinesis and fullscreen effects
- `voidcrew/modules/ship_combat/cloak_device.dm` — cloak
- `voidcrew/modules/ship_combat/electronic_warfare/` — EW (see [[modules/electronic_warfare]])
- `voidcrew/modules/ship_combat/research.dm`, `cargo_packs.dm` — techweb nodes, designs, supply packs
- `voidcrew/modules/ship_combat/_console_ambience.dm`, `_realtime_sound.dm`, `_ship_effects.dm`, `combat_alarm.dm` — console ambience, positional machine loops, ship-scoped sound and shake, lock alarm
- `voidcrew/_DEFINES/ship_combat.dm` — tuning numbers and signals; `voidcrew/_DEFINES/overmap_zones.dm` — zone permission macros
- `voidcrew/modules/overmap/code/modules/overmap/ship.dm` — shield pool, `locked_on_by`, shield burst, combat target API, force-dock entry
- `voidcrew/modules/overmap/code/modules/overmap/_overmap.dm` — base combat target API hooks
- `voidcrew/modules/npc_ships/code/faction_pirates/pirate_siphon.dm` — data siphon machine
- `tgui/packages/voidcrew_tgui/interfaces/ShipCombatConsole.tsx` — console UI
- Tests: `code/modules/unit_tests/voidcrew_assault_pod.dm` (breach depth, wall-mounted tube), `voidcrew/modules/unit_tests/voidcrew_combat_camera_breaches.dm` (breach reveal)

## Related systems

- [[modules/electronic_warfare]] — EW lives inside this module and reuses the console, the lock and its range and zone rules.
- [[modules/overmap]] — zones gate weapons and locks; nebulas block line of sight and hide ships; the ship object holds the shield pool, lock list, integrity model and autopilot that combat interrupts.
- [[modules/npc_ships]] — pirate AI drives the same machines through `npc_combat_interface.dm`, not the console. NPC turrets have `infinite_power`. NPC boarding pods drop from above and skip shields. The data siphon code lives there.
- [[modules/drop_pod]] — the pod that the assault tube loads and fires.
- [[modules/player_outposts]] — raidable outposts are valid missile and pod targets, with their own shield envelope and a Yellow-zone siege exception.
- [[modules/trade]] — outfitter and black market sell boards and missiles; two boards are hard-contract rewards.
- [[modules/research]] — every board and design here sits behind the ship's own techweb.
- [[modules/shuttle]] — shuttle moves tear down and respawn shield walls; ship-to-ship docks force shields off; force dock uses the ship docking procs.
- [[modules/ship_upgrades]] — no direct hook. Modular hull maps do not place combat machines. The stock-part tiers on this page are ordinary machine parts, not ship upgrades.
- [[core/defines-and-helpers]] — `_DEFINES/ship_combat.dm` numbers and signals.

## Status & known issues

- Status: `wip`. The big 2026-09-07 merge added assault pods, wall mounting, outpost sieges, EW, contact identity and the new console UI; a breach-camera fix followed on 2026-09-19. Code comments cite playtest "round 4" shield fixes. TODO: needs human input on how much of the 09-07 content has been playtested.
- [ ] **Locks never lapse on range.** A held lock is only re-checked on range or zone while the gunner is in attack mode, and even then `check_attack_range()` only ejects them from the camera. The movement listeners are registered in `enter_attack_mode()` only. Outside attack mode the target stays in `locked_on_by` at any distance, so it cannot cloak, and a player siphon keeps draining.
- [ ] **No server-side range or cloak check on lock start.** `start_targeting()` (`console_targeting.dm`) trusts the scope list; `ui_act("select_target")` (`console_ui.dm`) accepts any ship ref in `SSovermap.simulated_ships`.
- [ ] **Dead zone-change handlers.** The console's zone-change handlers wait on `COMSIG_SHIP_ZONE_CHANGED`, which nothing sends (zones are static). Movement handlers do the real zone checks.
- [ ] **Lock alarm disabled.** `/datum/combat_alarm` is created per ship, but its `start()` is commented out in `ship.dm`'s `on_weapons_locked()`, so it never plays.
- [ ] **Siphon ignores zones.** The data siphon has no zone gate of its own; it only needs the lock, which works in Yellow. TODO: needs human input on whether player siphoning in the Contested zone is intended.
- [ ] **Unused code and defines.** `/obj/machinery/shieldgen/ship` is unused, and `SHIP_SHIELD_REACTIVATION_COOLDOWN` only feeds it. These defines are never read: `COMBAT_CAMERA_VIEW_RANGE`, `LASER_IDLE_POWER`, `INTERDICTOR_BASE_REDUCTION`, `COMSIG_SHIP_MISSILE_IMPACT`, `COMSIG_SHIP_SHIELD_POWERDOWN`, `COMSIG_CANCEL_MISSILE_IMPACT`. These signals are sent, but nothing listens: `COMSIG_SHIP_MISSILE_FIRED`, `COMSIG_SHIP_LASER_FIRED`, `COMSIG_SHIP_TARGETING_STOPPED`, `COMSIG_SHIP_SHIELD_BROKEN`, `COMSIG_SHIP_SHIELD_RESTORED`, `COMSIG_SHIP_INTERDICTION_ENDED`, `COMSIG_SHIP_BOARDED`.
- [ ] **Placeholder icon.** `shield_generator.dm` still uses the stock sprite (`// Placeholder - TODO: custom icon`).
- [ ] **Debug flag.** `debug_shield_directions` is still on the generator. It is off by default and only gates log output.
- [ ] **Stale caches.** `cached_exterior_check` on mounts is only reset on wrench or wall mount, so a breach next to a mount does not change its exterior status. The generator's boundary cache is rebuilt on shuttle move, undock and unlink, not when the hull is built onto or damaged. `cached_shield_status` on the console lives 0.5 seconds.
- [ ] **Untested balance.** Several shield numbers are marked in the defines as "chosen without playtest data": the overhealth cap, the generator cap and the raise charge.
- Last meaningful change: 2026-09-19

## Ideas / future work

- Custom shield-generator sprite (existing TODO)
- Additional warhead types beyond the existing light/standard/heavy/chemical set
- ~~**Drop-pod combat-console integration**~~ — landed: assault pod tubes fire crewed pods from the console (`assault_pod.dm`).
- **Engineering console** that routes power between weapons / shields / interdictor / engines — supports shield bursts and hacking minigames against enemy shields/weapons. Could be its own module — see [[Ideas]]
- **Player-controlled gun turrets** for ships, slaved to the combat console (each turret a station, console picks active operator)
- **Interdictor pulls thrust-less ships toward you** instead of just slowing — gives the gravitic field actual gravity. (Today a completed lock zeroes the target's momentum and caps its speed.)
- **Visibility upgrades for the weapons console** — see further across the overmap or through nebulas with research
- **Range upgrades for weapons** — paired techweb path with visibility
- **"BIG MANIPULATORS" for missile automation** — heavy-machinery loaders so a single gunner can sustain fire instead of needing a runner
- **Missile-launcher feeders** — autoloader hopper that feeds armed missiles into the launcher
- **New combat UI** — simplified ship-outline display for the operator. The console was rebuilt as a faceplate with a polar scope in the 09-07 merge. TODO: needs human input on whether that covers this.
- **Hacking minigames** — engine shutdown, console disable, shield/weapon takedowns; with stealth vs alerting variants. Partly landed as [[modules/electronic_warfare]], which uses cartridge payloads rather than minigames.
- **Lose target lock when an enemy cloaks** — answered by the code: a ship with a completed lock on it cannot cloak, and a lock that completes on a cloaked ship knocks it out of cloak.
- **Automatic hull breach seals** — emergency damage-mitigation system that closes breaches without manual intervention
- **Hand-crank shield generator** — early-game low-tier shield that doesn't need the techweb
- **Cross-link**: nebula concealment vs targeting (see [[modules/overmap]]) — same surface area

---
name: Shuttle
description: Player ship hardware. Helm console, thrusters and fuel, the ship construction console and hull survey, repair drones, ship-part extraction, and the orbital survey console.
type: feature
status: wip
category: tech-systems
related: [modules/overmap, modules/ship_combat, modules/research, modules/ship_upgrades, modules/teams, core/mapping]
last-touched: 2026-09-19
---

# Shuttle

> The machinery that makes a docking-port shuttle into a crewed spaceship: the helm that flies it, the engines that push it, the console and drones that rebuild it, and the extraction loop that turns loot into account-wide ship parts.

## Overview

Every player ship is a `/obj/docking_port/mobile/voidcrew` paired with an `/obj/structure/overmap/ship`. This module owns the in-hull hardware. The helm console drives the overmap ship. Thrusters burn power, gas or reagents for thrust. The ship construction console lets the crew reshape the hull with a remote drone, and anyone can claim a sealed room onto a ship (or found a new ship) with the Survey Hull button. The survey console scans overmap objects for research points and cash. Ship parts found in the world are carried home in extraction cases and banked to the player's account at round end or on a bluespace jump.

The emergency shuttle is disabled. Rounds do not end by evac.

## How it works

- **Helm** (`helm/_helm.dm`, tgui `HelmComputer`). `/obj/machinery/computer/helm` binds to its ship through `connect_to_shuttle()` / `attempt_ship_connection()`. It handles heading, burn percentage, course and autopilot, docking and undocking, nebula concealment, contact and waypoint lists, sealed rumor reveals, ship renaming, hails and the distress beacon. The UI is visible to anyone but only ship crew can act (`is_crew_member()`; admin ghosts and abandoned ships are exempt). Drunk pilots can fumble heading inputs. An alert plays when hull integrity drops through 55%.
- **Bluespace jump**: `calibrate_jump()` starts a 3-minute calibration, then a 20-second-step sequence (`JUMP_STATE_CHARGING` → `IONIZING` → `FIRING` → `FINALIZED`) and a 10-second fire. `do_jump()` calls `extract_ship_parts_from_ship()` and then `destroy_ship(ignore_crew = TRUE)`. A failed jump resets the console so it can retry.
- **Claiming ships**: `attempt_claim_ship()` with an `/obj/item/ship_key` converts an NPC ship (`claim_npc_ship()`): strips the AI, enables area power, tops up SMES and APC cells, turns off syndicate turrets, clears door access, creates a `/datum/team/voidcrew` and grants Ship Management. Abandoned player ships are claimed through the helm's `claim_abandoned` action.
- **Engines** (`engine/`). `/obj/machinery/power/shuttle_engine/ship` adds an `enabled` toggle and mass-scaled fuel cost (`get_mass_fuel_multiplier()` against `REFERENCE_SHIP_MASS`). Fuel cost is per second of full burn. `unsync_ship()` is replaced so an engine re-binds when its turf rejoins a ship.
  - Ion (`electric.dm`): 10 thrust, draws live power off the cable (50 kJ per full burn). Stored SMES charge does nothing unless it is output onto the wire.
  - Plasma and expulsion (`fuel.dm`): 25 and 15 thrust; burn gas from an adjacent engine heater. The heater (`shuttle_heater.dm`) draws from its pipenet, or from an inserted tank when switched by hand (`use_tank`). The mapped `heater/tank` subtype starts on the pipenet with a full plasma tank inside as backup.
  - Oil (`liquid.dm`): 20 thrust, 50u oil per full burn, plumbing-fed.
  - Void (`void.dm`): 400 thrust, no fuel. No techweb node unlocks its design (`engine_void`). The only in-game source of the board is a hard-contract exclusive reward from Sarge at Quartermain Depot (see [[modules/trade]]).
  - Gas harvesting (`gas_harvest.dm`): the nebula ram scoop fills its pipenet while the ship sits still in a nebula, and breaks nebula concealment while it runs. The plasma sublimation chamber turns plasma sheets into gas (30 mol per sheet, 50-sheet hopper).
- **Ship construction console** (`construction/construction_console.dm`, tgui `ShipConstructionConsole`). Controls a remote drone (`/mob/eye/camera/remote/base_construction/ship`) with an internal RCD that pays from a linked ore silo. Building is limited to the ship's areas plus adjacent tiles. Building outside grows the docking port, deconstructing shrinks it, and the console re-seats the port and checks berth size limits (`hull_dimensions_fit()`). Extra features come from upgrade disks: tiling, piping, lighting, T-ray, fabrication servos (four tiers), a job queue, multi-tile area fabrication, repair tracking and decal painting. Disks are returned when the console is dismantled. Room areas can be reassigned and renamed from the console (`construction_areas.dm`). Camera placement binds to the ship's camera network.
- **Repair drones** (`repair_damage.dm`, `repair_drones.dm`, `repair_drone_parts.dm`). With the repair upgrade the console keeps a sparse damage journal. Robotics-built drones (`/obj/structure/ship_repair_drone`) rebuild recorded hull tiles and basic fixtures from silo materials. `SSship_repairs` ticks them.
- **Hull survey** (`construction/hull_survey.dm`). Every human HUD has a "Survey Hull" button (`/atom/movable/screen/hull_survey`). Stand inside a sealed room and press it. If the room touches a docked, stationary ship it is integrated into that hull. If it touches no ship but contains a helm console, `commission_vessel()` registers it as a new ship on the `/datum/map_template/shuttle/voidcrew/commissioned` stand-in template. The survey caps at 300 tiles and runs the same validators as the console.
- **Ship parts** (`ship_parts/`). Four part classes (combat, science, trade, misc) spawn from class-biased spawners. Only parts inside an `/obj/item/storage/briefcase/secure/extraction` (5 slots, PIN lock, 40 s multitool hack) on a living, connected player are banked. Extraction runs on bluespace jump and at round end (`/datum/controller/subsystem/ticker/display_report()` in `user_prefs.dm`), once per ckey per round. Round end also grants 100 account credits to every connected client and one random-class participation part to everyone who played a character. Verbs: Withdraw Ship Part, Request Extraction Case.
- **Survey console** (`survey/survey_computer.dm`, tgui `SurveyComputer`). A docking-camera console that scans the celestial object on the ship's overmap tile (storms also from up to 3 tiles away at 60% yield). Results go into a `/datum/survey_research` that belongs to the hull, feeding research gating and payouts. On outpost ground it can import and export survey records. Data disks copy records between consoles.
- **Emergency** (`emergency.dm`): `requestEvac()` always refuses and the emergency port's `request()` does nothing.

## Key files

- `voidcrew/modules/shuttle/helm/_helm.dm` — helm console, jump sequence, NPC ship claim, crew checks
- `voidcrew/modules/shuttle/engine/` — thrusters, engine heater, scoop and sublimator
- `voidcrew/modules/shuttle/construction/construction_console.dm` — construction console, internal RCD/RTD/RPD/RLD, port growth and re-seat
- `voidcrew/modules/shuttle/construction/hull_survey.dm` — Survey Hull button, hull claims, commissioning new vessels
- `voidcrew/modules/shuttle/construction/construction_queue.dm`, `construction_areas.dm`, `construction_decoration.dm`, `construction_upgrades.dm` — queue, area editing, decals, upgrade disks
- `voidcrew/modules/shuttle/construction/repair_*.dm` — damage journal, repair drones, `SSship_repairs`
- `voidcrew/modules/shuttle/ship_parts/` — part items, spawners, extraction case, extraction procs, client verbs, round-end rewards
- `voidcrew/modules/shuttle/survey/` — survey console, survey datums, data disk, designs
- `voidcrew/modules/shuttle/boards.dm`, `design.dm` — circuit boards and R&D designs
- `voidcrew/modules/shuttle/emergency.dm` — disables evac
- `voidcrew/_DEFINES/ship_construction.dm` — construction upgrade flags and tray modes
- `code/modules/ship_purchase/ship_economy_database.dm` — where extracted parts and credits are stored

## Related systems

- [[modules/overmap]] — the helm drives `/obj/structure/overmap/ship` (movement, docking, sensors, waypoints); ship lifecycle and `has_active_crew()` live there
- [[modules/ship_combat]] — the helm shows zone weapon and interdiction rules and the interdiction undock lockout
- [[modules/research]] — shuttle, construction, repair swarm and survey nodes unlock this hardware; survey records feed research gating
- [[modules/ship_upgrades]] — ship parts banked here buy hulls, themes and modules in the Shipyard
- [[modules/teams]] — crew membership gates the helm; claiming a ship adds the claimer to its team
- [[modules/captain_management]] — claiming an NPC ship grants the Ship Management action
- [[modules/npc_ships]] — ship keys and NPC hulls that the helm can claim
- [[Ship-parts]] and [[Gas-economy]] — design notes for the parts economy and fuel harvesting

## Status & known issues

- Status: wip. Helm access rules and construction features changed through 09-2026.
- [ ] `_helm.dm` still carries a commented-out `toggle_kos` / `return` block in `ui_act` and a `voidcrew todo: ship functionality` note on `current_ship`.
- [ ] The void thruster (400 thrust, no fuel) is only reachable as a Quartermain hard-contract reward; its `engine_void` design is in no node. TODO: needs human input on whether that is the intended route.
- [ ] Account credits from round end (`give_round_end_credits()`) have no spending path on master now that the lobby store is gone. They only show in UIs. See [[Economy-audit]].
- [ ] Two parallel thruster board trees exist: designs print `/obj/item/circuitboard/machine/engine/*` (`boards.dm`), but the plasma and expulsion thrusters' `circuit` is `/obj/item/circuitboard/machine/shuttle/engine/*` (`voidcrew/objects/items/circuitboards/machines/machine_circuitboards.dm`). Both build the same machine; dismantling returns the other type.
- [ ] Loose ship parts are lost at extraction. The warning only fires at extraction time.
- [ ] Some ship maps still carry dead typepaths the loader drops: `/obj/item/stamp/captain`, `/obj/item/bedsheet/random`, `/obj/item/storage/backpack/duffelbag/med/surgery`, `/obj/effect/decal/cleanable/xenoblood/xgibs` (for example `ship_high.dmm`, `ship_osprey.dmm`).
- [ ] Playtest reports, not re-verified against current code: ships not returning to their original facing after undock; firelocks tripping when ships dock; two ships colliding when one redocks right after the other undocks.
- The transit starfield stopping when the ship is still was reported as disconcerting, but `update_flight_parallax()` (overmap `ship.dm`) now does this on purpose.
- Last meaningful change: 2026-09-19

## Ideas / future work

- Per-engine fuel readout on the helm rather than one fuel/max figure.
- Show bluespace-jump cost or risk on the helm, not just a confirm dialog.
- Show construction dimension limits before the player hits them.
- Scale the extraction-case PIN hack time with case generation (currently a flat 40 s).
- Ship naming on the helm — landed (`rename_ship`, captain only).
- Ship sound packs, similar to [[modules/voice_barks]] for speech.
- Sensor and radar based exploration — partly landed as helm contacts, active scans and waypoints (see [[modules/overmap]] `ship_sensors.dm`).
- Planet finder on the helm, with deeper scans gated through [[modules/research]].
- Autopilot — landed on the helm (`set_course`, `autopilot`).
- Construction-console area editor — landed (`construction_areas.dm`).
- TTS for ships, possibly reusing [[modules/voice_barks]] plumbing.

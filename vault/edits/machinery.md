---
name: edits/machinery
description: Machinery overrides for ships that move and share z-levels. Per-ship camera networks, hull-scoped crew monitors and AI sight, power fixes, plumbing across docks, ship-billed materials market
type: edits
status: wip
category: edits
related: [modules/shuttle, modules/power, modules/overmap, modules/cargo, modules/player_outposts, modules/ship_combat, edits/misc]
last-touched: 2026-09-14
---

# edits / machinery

> Patches to upstream machines whose station-era assumptions break when the "station" is a fleet of ships that fly, dock and rotate.

## Overview

Upstream machinery assumes one static station on its own z-level. In Voidcrew every crew lives on a shuttle. Ships share z-levels with other ships and with up to four packed encounter sites, and every ship z-level is flagged as a station level. That breaks camera networks, crew monitors, AI sight, area power bookkeeping and plumbing. This folder fixes each of those, plus a few balance tweaks (RTG output, SMES under ion storms, a movable pressure tank, radiation shielders).

## How it works

**`camera.dm`** — per-ship camera networks

- Every camera and security console aboard a ship joins one network keyed by the ship's mobile docking port: `voidcrew_ship_camera_net(port)` returns `"ship_[REF(port)]"`. Purchased outposts use `"outpost_[REF(outpost)]"`.
- Mapped machinery binds at ship load through `connect_to_shuttle()` (in-place edits in `code/game/machinery/camera/camera.dm` and `code/game/machinery/computer/camera.dm`). Machines built mid-round bind in `post_machine_initialize()`.
- Finishing a camera with a screwdriver aboard a ship skips upstream's free-text network prompt and wires it to the hull.
- Untagged cameras get an area-based `c_tag` so consoles list them.
- Security consoles show the network's display name on examine (`voidcrew_camera_net_display_name()`). Entertainment monitors opt out via `ship_scoped_network = FALSE`.
- The SecurEye tablet program re-resolves its site on every UI update. `voidcrew_can_view_camera()` re-checks network and site on selection, display and tracking.
- The xenobiology console rebinds its `networks` on each click, because module maps load after the hull.

**`crew_monitor.dm`** — crew sensors scoped to a hull

- Upstream shows anyone on "the same z or any station level", which on Voidcrew means every crewmember on the server.
- `voidcrew_crew_sensor_in_scope()` admits people inside the monitor's hull, or off every hull on the same z and the same map region (`map_region_for_turf()`). Kheiral cuffs still waive the z test but not the other-hull test.
- `voidcrew_crew_sensor_cache_key()` keys the sensor cache by hull, then by site, then by z. Called from `code/game/machinery/computer/crew.dm`.

**`silicon_ship_systems.dm`** — AIs aboard ships

- The weapons console, survey console and hull construction console now accept AIs (`attack_ai()` routes to `attack_hand()`).
- The AI's camera eye is confined to the hull the AI is physically on (`get_camera_scope_ship()`, cached 2 seconds). `setLoc()` refuses turfs outside it, and `can_see()` applies the same scope to interaction.
- While an AI drives a console eye, its own eye stands down. `reset_perspective()` now calls `update_sight()` so console sight flags are cleared.
- Known limit: camera chunks are global, so an AI parked at its own airlock can still see what a docked neighbour's cameras light up near the seam.

**`power.dm`** — power fixes and tuning

- `/obj/machinery/on_exit_area()` removes static power from the area passed in by the signal (the old area). Upstream used `get_area(src)`, which is already the new area after a shuttle move, and leaked phantom drain.
- `/obj/machinery/power/smes/emp_act()`: during ion storms (`GLOB.ion_storm_pulse_active`, set in the overmap module's `ship_damage.dm`) the SMES still loses charge but its input/output settings are restored. Other EMPs behave as upstream.
- RTGs: base `power_gen` raised to 5 kW (advanced 6 kW). `RefreshParts()` weights part tiers 1/2/4/6 instead of a flat sum. The abductor Void Core keeps the flat sum.
- `/obj/machinery/power/smes/proc/fill_charge()` tops every cell up and returns the energy added.

**`plumbing_shuttle_move.dm`** — plumbing survives docking and rotation

- `/datum/component/plumbing` disconnects cleanly on `COMSIG_ATOM_BEFORE_SHUTTLE_MOVE` and reconnects on `COMSIG_ATOM_LATE_SHUTTLE_MOVE`.
- Ducts rotate their `connects` bitfield and neighbour directions in `shuttleRotate()`, and drop neighbours that stayed behind in `lateShuttleMove()`.
- An aborted move calls `/obj/docking_port/mobile/proc/restore_plumbing_after_aborted_move()` (hooked from `code/modules/shuttle/mobile_port/shuttle_move.dm`).

**`materials_market.dm`** — the Galactic Materials Market on a ship

- Orders go into the ship's cargo console cart (`checkout_list`) and are paid by the ship account when the cargo ferry docks. Upstream filed them into `SSshuttle.shopping_list`, which nothing in this fork reads (issue #255).
- `find_ship_cargo_console()` prefers the cargo shuttle's `linked_console`, then any console on the hull, then an outpost console. It caches for 10 seconds.
- Off-ship markets refuse with a message. Orders are refused while the ferry is out. At a purchased outpost, `ui_act` requires outpost treasury spending permission.

**`nebula_shielding.dm`** — radiation shielder aboard ships

- The radiation nebula shielder only counts while anchored. Ships in a tritium cloud poll their own areas for it (`/obj/structure/overmap/ship/proc/get_nebula_shielding_level()` in `ship_damage.dm`).
- The board swaps the MODsuit radiation module requirement for 3 uranium and 2 plasteel, since ships have no mechfab.

**`pressure_tank.dm`** — movable stationary tanks

- Right-click wrench unbolts a tank once all its side ports are closed. `Moved()` re-queues icon smoothing.

## Key files

- `voidcrew/edits/machinery/camera.dm` — ship and outpost camera networks, SecurEye, xenobio console
- `voidcrew/edits/machinery/crew_monitor.dm` — hull and site scoped crew sensors
- `voidcrew/edits/machinery/silicon_ship_systems.dm` — AI console access and hull-scoped AI sight
- `voidcrew/edits/machinery/power.dm` — area power leak fix, SMES ion-storm guard, RTG output, `fill_charge()`
- `voidcrew/edits/machinery/plumbing_shuttle_move.dm` — plumbing reconnect across shuttle moves
- `voidcrew/edits/machinery/materials_market.dm` — market orders billed through the ship cargo console
- `voidcrew/edits/machinery/nebula_shielding.dm` — radiation shielder and board recipe
- `voidcrew/edits/machinery/pressure_tank.dm` — unbolt and drag pressure tanks

## Related systems

- [[modules/shuttle]] — ship docking and rotation are what break cameras, power and plumbing. The survey and construction consoles gain AI access here.
- [[modules/ship_combat]] — the weapons console gains AI access here.
- [[modules/overmap]] — `ship_damage.dm` there sets the ion-storm flag the SMES guard reads and polls ships for nebula shielding.
- [[modules/cargo]] — the materials market files into the voidcrew cargo console cart and ferry.
- [[modules/player_outposts]] — outposts get their own camera network and a treasury gate on the market.
- [[modules/power]] — RTG and SMES tuning sits beside the fork's power content.
- [[modules/comms]] — the per-ship camera key mirrors the per-ship radio binding.
- [[edits/misc]] — `ship_access.dm` and `ship_silicon.dm` cover the rest of silicon and access behaviour on ships.

## Status & known issues

- Status: wip. Most files landed on 2026-09-07; plumbing followed on 2026-09-14.
- [ ] **Merge risk: high** for `on_exit_area()` (full rewrite, no `..()`). Retire it if upstream fixes the leak.
- [ ] **Merge risk: medium** for `camera.dm`. It depends on in-place edits in two upstream camera files and on SecurEye internals.
- [ ] AI sight can still leak across a docking seam through shared camera chunks (documented in the file).
- [ ] Other `on_exit_area()` users (fire alarms, vents, lights, air alarms) keep area-keyed registries too. Nobody has checked whether they leak the same way.
- Tests: `voidcrew_camera_scope`, `voidcrew_silicon_ship_systems`, `voidcrew_plumbing_shuttle_move` ([[modules/unit_tests]]).
- Last meaningful change: 2026-09-14 (plumbing across shuttle moves)

## Ideas / future work

- Upstream the `on_exit_area()` fix and the plumbing shuttle-move handling. Both bugs are generic.
- Per-network camera chunks would close the last AI sight leak, at the cost of reworking tg freelook.

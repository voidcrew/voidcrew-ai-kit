---
name: Drop Pod
description: One-shot pod that either rides down to the planet under the ship or gets fired through an enemy hull out of a ship-combat launch tube.
type: feature
status: stable
category: combat-ships
related: [modules/ship_combat, modules/overmap, modules/player_outposts, core/mapping]
last-touched: 2026-09-07
---

# Drop Pod

> Climb in, seal the hatch. Either you point at a tile on the planet below and ride down, or the weapons officer racks you in a tube and throws you through somebody else's wall.

## Overview

The pod has two roles that share one object:

- **Orbital drop.** The ship is over a loaded planet. A crewmember climbs in, picks a landing turf from the pod's own TGUI (random or a free-look targeting camera) and rides down.
- **Assault pod.** The pod is loaded into an `/obj/machinery/ship_combat/pod_launcher` and fired from the weapons console at another ship or a raidable player outpost. It flies as a missile-class effect, cuts a hole through the target's plating and lands inside.

The pod is not part of the survey tree. Both pod variants and the launch tube are protolathe designs under `TECHWEB_NODE_SHIP_COMBAT_ASSAULT_PODS` (Shuttle Warfare Systems branch). There is no crafting recipe.

## How it works

### The pod (`voidcrew/modules/drop_pod/drop_pod.dm`)

`/obj/structure/closet/supplypod/drop_pod` extends the upstream supplypod:

- `get_ship_port()` resolves the containing ship on demand. It is not cached at `Initialize()`, because lathes build items in nullspace and pods get dragged between ships.
- `get_current_planet()` looks for a planet in the ship's `close_overmap_objects`. Empty space does not count (except in debug mode). "planet not surveyed!" means the planet has no loaded z-level yet.
- TGUI (`DropPod.tsx`) reads `overPlanet`, `teleporterUsed`, `teleporterLinked`, `used` and `inTube`.
- Landing checks (`checkLandingSpot`, `checkLandingTurf`): the target must be inside the planet's own `/datum/map_footprint`, because planet levels are shared with other tenants and the camera eye would otherwise cross the cordon into a planet the crew never surveyed. Dense and groundless turfs, megafauna/boss mobs, and areas outside `/area/overmap_encounter` and `/area/space` are refused.
- `in_launch_tube()` returns the tube the pod is racked in. Random drop and the map both refuse while it is set; a racked pod is ordnance.
- `explosionSize = list(0, 0, 1, 0)`: light 1, no flame, so a boarding pod does not set the compartment on fire.
- Quantum-pad mode: multitool-buffer a pad, use it on the pod, one-shot teleport of the contents.
- The `advanced` subtype does not pop its hatch on arrival, which makes it the better boarding pod.

### The flight (`voidcrew/modules/ship_combat/assault_pod.dm`)

`/obj/effect/ship_missile/assault_pod` subtypes the missile effect, so it gets hyperspace traits, the move loop, shield-wall interception and outpost shield envelopes. It carries the pod and shows riders the approach.

- `impact()` → `breach_hull()` → `land_pod()`. The hole is cut, not blasted: an explosion big enough to open a hull would kill everything behind it.
- `breach_hull()` walks at most `ASSAULT_POD_BREACH_DEPTH` (2) blocked tiles along the travel direction, dismantling walls and smashing dense objects. It never returns a blocked turf. `INDESTRUCTIBLE` turfs and objects stop it on the outside face.
- The pod lands before the shock explosion fires, which protects the riders.
- `shield_impact()` gibs every rider and deletes the pod. Shields are a wall for pods.
- Landing on a ship sends `COMSIG_SHIP_BOARDED` on the target.

### The tube (same file)

`/obj/machinery/ship_combat/pod_launcher` mirrors the missile launcher: exterior-only, wrench to secure, alt-click to rotate while loose, multitool to buffer, auto-links to a console on the same ship. Loading takes `ASSAULT_POD_LOAD_TIME` (6 s) and needs a sealed, unused pod. `can_fire()` applies the zone rules and the yellow-zone siege exception like missiles.

- `wall_mountable`: a loose tube can be sunk into an adjacent hull wall. Anything leaving a wall-mounted tube (riders, the ejected pod, an aborted launch, deconstruction) goes through `get_disembark_turf()` in `_weapon_mount.dm`, which returns the first standable tile inboard.
- Boarding flow: rack an open pod, drag yourself onto the tube to climb in, crowbar the tube to seal. Two people minimum: one rider, one operator.

### Console

The weapons console has `linked_pod_tubes`, a `launch_pod` action in the targeting camera and ui_act, and a `Board n/m` readout in the ordnance panel. A launch at a shielded target asks for confirmation and re-validates the shot afterwards.

## Key files

- `voidcrew/modules/drop_pod/drop_pod.dm` — the pod, planet drop, targeting camera, quantum-pad teleport
- `voidcrew/modules/ship_combat/assault_pod.dm` — flying pod effect, breach logic, launch tube, circuit board
- `voidcrew/modules/ship_combat/_weapon_mount.dm` — shared exterior check, wall mounting, disembark geometry
- `voidcrew/modules/ship_combat/research.dm` — Assault Pods node and the three designs
- `voidcrew/_DEFINES/ship_combat.dm` — `ASSAULT_POD_*` constants, `COMSIG_SHIP_BOARDED`
- `voidcrew/icons/obj/supplypods.dmi`, `voidcrew/icons/obj/machines/pod_launcher.dmi` — sprites
- `code/modules/unit_tests/voidcrew_assault_pod.dm` — breach depth, double hull, indestructible armour, wall-mounted tube disembark
- `tgui/packages/voidcrew_tgui/interfaces/DropPod.tsx`, `tgui/packages/voidcrew_tgui/interfaces/ShipCombatConsole.tsx`

## Related systems

- [[modules/ship_combat]] — the tube is a ship-combat machine, the weapons console fires it, shield walls stop it.
- [[modules/overmap]] — planet drop needs the ship next to a planet whose level is loaded; the planet's footprint bounds the landing zone.
- [[modules/player_outposts]] — outpost shield envelopes intercept pods through the inherited missile hook.
- [[modules/npc_ships]] — NPC pirates board with their own pods (`npc_ships/code/boarding_pod.dm`), not tubes.
- `voidcrew/modules/transporter/` — the two-way, late-game alternative for reaching a surface.

## Status & known issues

- Status: stable. TODO: needs human input on whether assault-pod boarding has been playtested live.
- [ ] On `master` nothing registers for `COMSIG_SHIP_BOARDED`, so a player pod landing on an NPC hull provokes no special reaction beyond the mobs already aboard. Branch `feature/pirate-raider-ai` puts the hull's crew on alert on it (see [[modules/npc_ships]]).
- [ ] Nothing stops a crew boarding a hull they cannot then leave: the pod is one-shot and the hole is behind them.
- Last meaningful change: 2026-09-07 (on-demand ship lookup, footprint landing gate and dense-turf refusal landed in #123)

## Ideas / future work

- A pod sprite that reads as "in flight" rather than the static pod rotated.
- Let NPC raiders use tubes so incoming boarding pods can be shot down or shielded against symmetrically.
- A recovery role for spent pod hulls: scrap value, or a refit kit that re-arms one.

# Ships and docking traps

How a modular hull is assembled (markers, connectors, `template_noop`, themes, slot notes)
is documented in `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md` and `TECHNICAL_GUIDE.md`.
Read those first. This file covers the runtime traps they do not.

### `is_station_level()` means "some ship is here", not "my ship"

`link_to_z_level()` flags every hull's z-level as `ZTRAIT_STATION` (reference-counted) and
adds its areas to `GLOB.the_station_areas`, because a lot of upstream machinery expects the
crew to live on a station. Upstream tests of the form "same z, or both on a station level"
therefore match every ship in the round and quietly go server-wide. Scope to one hull with
`SSshuttle.get_containing_shuttle(atom)` and `is_in_shuttle_bounds()`, and use
`turf_has_ship_presence()` when you mean the ground under a turf. Several ships share a
z-level (in transit, or docked at the same site), so key per-z caches by hull.

Where: `voidcrew/mapping/docking_port/_docking_port.dm` (`link_to_z_level`,
`turf_has_ship_presence`); worked examples in `voidcrew/edits/machinery/crew_monitor.dm` and
`voidcrew/edits/machinery/silicon_ship_systems.dm`.

### The mapped docking port goes on an external airlock, pointing inboard, on real deck

The mapped `/obj/docking_port/mobile` tile is the tile that mates on a hard dock (survey
console destinations, ruin docks). Put it on an external airlock tile with `dir` pointing
into the ship, and on a real floor turf, never space: `dispatch()` skips space turfs when it
stamps the shuttle skipover baseturf, so a space port tile does not move with the ship.
Reserve docks re-centre the hull, so a misplaced port only shows up on hard docks and
survives review. `voidcrew_hull_port_tile` checks every hull and every theme suffix.

Where: `code/datums/shuttles/_shuttle.dm` (`dispatch`),
`code/modules/unit_tests/voidcrew_ship_hulls.dm`.

### A real turf on `/area/template_noop` in a hull map is left behind on the first undock

In a hull map (unlike a module) a noop area means "keep whatever area is already there", so
that turf never joins `shuttle_areas` and stays behind when the ship moves. Use
`/turf/template_noop` with `/area/template_noop` for a genuine gap.

Where: `code/modules/mapping/reader.dm` (noop handling), `_maps/voidcrew/ships/`.

### `preferred_direction` must equal the aspect-ratio guess, or the ship turns on every dock

Every docking path goes through `adjust_reserve_dock_to_shuttle()`, which guesses the
ship's long axis: `base = (true_height > true_width) ? EAST : NORTH`, with width and height
swapped when `port_direction` is east or west. The ship rotates by
`dir2angle(base) - dir2angle(preferred_direction)` on every dock and back on every undock.
The mapped `dir` does not need to match; only this pair does.
`voidcrew_hull_dock_rotation` enforces it, but only for purchasable hulls, and it reads
`port_direction` and `preferred_direction` from the type. Keep those two vars on the type
and only `dir` on the map instance, or the test checks values the game does not use.

Where: `voidcrew/_HELPERS/docking.dm`, `code/modules/unit_tests/voidcrew_ship_hulls.dm`.

### Ship-to-ship docking is the move that rotates

Once the invariant above holds, every dock lands with no rotation except ship-to-ship,
where `position_dock_across_from()` deliberately faces the berth opposite the anchor so the
exits touch. Anything that stores directional state must handle `shuttleRotate()`, and
anything that relinks after a move must wait for every moved atom (see power-and-pipes.md for
how cables do it). Test ship-to-ship docking whenever you touch move callbacks.

Where: `voidcrew/modules/overmap/code/modules/overmap/ship.dm` (`position_dock_across_from`),
`code/modules/shuttle/mobile_port/shuttle_move_callbacks.dm`.

### Hull geometry is unknowable while a move is in flight

`takeoff()` moves the port's tile early in `initiate_docking()`, but `setDir(new_dock.dir)`
is the last line, after per-turf yields. For whole ticks on a rotated move,
`return_coords()` projects the old heading from the new position, and bounds tests fail for
atoms standing on their own deck. Anything that acts permanently on bounds membership must
check `shuttle.move_in_flight()` first. Do not move upstream's `setDir()` earlier: moved
atoms' `afterShuttleMove()` expects the old dir.

Where: `voidcrew/mapping/docking_port/_docking_port.dm` (`move_in_flight`),
`ship.dm` (`refresh_engines`).

### Code that runs every UI tick must not act permanently on one bad reading

`refresh_engines()` runs on every helm tick and every burn. It used to unbind a thruster for
good the first time an area check failed during a dock, and nothing ever rebound it. It now
judges membership geometrically and only logs an area mismatch ("is not one of the ship's
areas"). Apply the same rule elsewhere: log, keep state, and judge again next tick.

Where: `voidcrew/modules/overmap/code/modules/overmap/ship.dm` (`refresh_engines`),
`voidcrew/modules/shuttle/engine/shuttle_engine.dm` (`unsync_ship`).

### An encounter has two berths, and ship-to-ship docking takes both

Empty-space encounters have `reserve_dock` and `reserve_dock_secondary`, gated by
`first_dock_taken` and `second_dock_taken`. Ship docking, the cargo shuttle, interdiction
and `can_release_interior()` all contend for those two flags, and two ships docked together
hold both. Ship-to-ship docking also leaves each ship's `docked` pointing at the shared
empty-space encounter, not at the other ship. Anything new that parks at an encounter must
claim a flag up front, release it on every failure path, and expect refusal. Ask
`get_cargo_berth()` rather than reading the flags yourself.

Where: `voidcrew/modules/overmap/code/modules/overmap/dynamic_object_defines.dm`
(`get_cargo_berth`), `ship.dm` (`dock_ships_directly`, `dock_ships_to_reserve_ports`).

### Transit docks need `qdel(port, force = TRUE)`

Docking ports answer a plain `qdel()` with `QDEL_HINT_LETMELIVE`, and
`/obj/docking_port/stationary/transit` does all of its cleanup inside `if(force)`. A
`QDEL_NULL(shuttle.assigned_transit)` only drops the reference: the port keeps its
reservation and the transit budget is never refunded. Use `release_assigned_transit()`.

Where: `code/modules/shuttle/shuttle.dm` (`Destroy`),
`voidcrew/mapping/docking_port/_docking_port.dm` (`release_assigned_transit`).

### SSshuttle deletes any transit dock with no owner, every tick

`SSshuttle.fire()` force-deletes every transit port whose `owner` is null. A hand-built
transit dock must get its `owner` in the same tick as `new()`; do the reservation request
and `template.load()` first, because both sleep. Prefer `SSshuttle.generate_transit_dock()`.
The only trace of a reaped dock is a runtime saying a `shuttle_cling` component was added to
a qdeleting `/obj/docking_port/stationary/transit`.

Where: `code/controllers/subsystem/shuttle.dm` (`fire`).

### Short-lived shuttles should hold a bare reservation, not a transit dock

Once `transit_utilized` passes `SOFT_TRANSIT_RESERVATION_THRESHOLD`, `SSshuttle.fire()` also
deletes transit docks whose owner is idle, `NOLAUNCH`, and not docked to them. Deleting the
dock releases its reservation and empties every hull turf, leaving a zero-turf port that
still reports `DOCKING_SUCCESS`. The cargo shuttle keeps its `/datum/turf_reservation` on its
controller datum instead, calls `reap_reservation_docking_ports()` on fresh ground before
loading (so it does not adopt a stale port), and checks for zero turfs on arrival. Voidcrew
hull ports are `UNLAUNCHED`, so their transit blocks are never soft-reclaimed.

Where: `code/controllers/subsystem/shuttle.dm`,
`voidcrew/modules/cargo/shipping/cargo_shuttle.dm`,
`voidcrew/datums/map_zones.dm` (`reap_reservation_docking_ports`).

### The transit budget is global, and `shuttle.mode` does not tell you the ship moved

Every flying ship sits on a transit dock costing about `(width + 34) * (height + 34)`
turfs, against `MAX_TRANSIT_TILE_COUNT`. Past that cap `generate_transit_dock()` is not even
attempted and no ship can undock. A port can reach `SHUTTLE_CALL` while its hull never left,
because `enterTransit()` only warns when docking is refused. Test movement with
`shuttle_is_in_transit()`. A wedged ship shows `assigned_transit` null and mode
`SHUTTLE_IGNITING`; compare `SSshuttle.transit_utilized` with the cap.

Where: `code/controllers/subsystem/shuttle.dm` (defines),
`voidcrew/modules/overmap/code/modules/overmap/ship.dm` (`shuttle_is_in_transit`,
`abort_stalled_undock`).

### A breached hull tile adopts the landing site's ground

A broken-through hull tile has lost `/turf/baseturf_skipover/shuttle`, so it moves as
`MOVE_AREA` without `MOVE_TURF`: the site's own ground at that spot joins the ship's area.
Breaking a floor on a landed ship shows the planet under it for the same reason. Do not
"repair" unmarked turfs in a ship footprint by their type, since biome ground includes
plating, rubble and wood types. `reconcile_hull_before_move()` only restores turfs that
`carried_hull_types` proves this hull carried.

Where: `voidcrew/mapping/docking_port/_docking_port.dm` (`reconcile_hull_before_move`).

### Shuttle turfs run `Initialize()` again on every dock

A shuttle re-creates its turfs each move, so anything a turf spawns in `Initialize()`
replays on every dock. Stock cult turfs spawned about 190 flourish effects per move; ships
use the subtypes in `voidcrew/turfs/cult_ship.dm`. Two more cult-deck traps: turf decals
draw under the runtime engraving overlay and are invisible in game (they still show in
renders), and a pylon mapped anchored converts nearby floors to stock cult floor, so map it
with `anchored = 0`.

Where: `voidcrew/turfs/cult_ship.dm`, `code/modules/antagonists/cult/cult_structure_pylon.dm`,
`code/__DEFINES/layers.dm` (`CULT_OVERLAY_LAYER`, `TURF_DECAL_LAYER`).

### Modules load after the hull template has finished loading

`/obj/modular_map_root` loads its module from an `INVOKE_ASYNC`, so module atoms are created
after `/datum/map_template/load()` has run its post-load passes. The voidcrew `dispatch()`
waits for every marker and then rebuilds the ship's powernets. Any whole-ship pass you add
belongs there, not in `load()`.

Where: `code/modules/mapping/modular_map_loader/modular_map_loader.dm`,
`voidcrew/mapping/shuttles/_shuttle.dm` (`dispatch`, `rebuild_ship_powernets`).

### Ship machines that link at `Initialize()` race the ship's own setup

`port.current_ship` and `ship.shuttle` are assigned after `action_load()` returns, and
`linkup()` calls `connect_to_shuttle()` before that. A machine that searches for its ship at
`Initialize()` or on a one-shot timer finds nothing and gives up. Override
`connect_to_shuttle()` and register for `COMSIG_VOIDCREW_SHIP_LOADED` on the port, as the
bank machine, mission pad and shield generator do. Keep a timer only as a fallback for
in-round construction.

Where: `voidcrew/_DEFINES/ship_defines.dm`, `voidcrew/modules/cargo/bank_machine.dm`,
`voidcrew/modules/missions/mission_pad.dm`, `voidcrew/modules/ship_combat/shield_generator.dm`,
`voidcrew/modules/cargo/shipping/cargo_console.dm` (`find_ship_bank`).

### Hull items lose equal-layer ties to module furniture

The hull loads first and BYOND breaks equal-`layer` ties by creation order, so a hull item
on the same tile as module furniture draws underneath it (items and chairs are both
`OBJ_LAYER`). Give the hull item a small layer bump (3.1, as railings use) or move it.
Module turfs also replace hull floors through `ChangeTurf()`, so any `ChangeTurf()` logic
that copies state from the old turf can overwrite what the module mapped; floor `dir`
already skips the restore while `GLOB.use_preloader` is set.

Where: `code/game/turfs/open/floor.dm` (`ChangeTurf`),
`code/modules/unit_tests/voidcrew_mapload_floor_dir.dm`.

### A ship is joinable only if a cryopod is bound to it

Crew spawn with `pick(shuttle.spawn_points)`, and that list is filled only by
`/obj/machinery/cryopod` connecting to the shuttle. A hull with no bound cryopod cannot be
joined, and the join menu hides it.

Where: `voidcrew/modules/cryo/machine.dm`, `voidcrew/edits/mobs/new_player.dm`,
`voidcrew/edits/mobs/ship_join_menu.dm`,
`code/modules/unit_tests/voidcrew_ship_assembly.dm` (`voidcrew_ship_cryopod_egress`).

### Ship previews fail the tests after any map edit until regenerated

The generator writes one `*.preview.json` per hull and module under
`voidcrew/modules/ship_upgrades/previews/hulls/` and `.../modules/`, plus the PNGs. There is
no `manifest.json` any more. Each entry records the MD5 of its source `.dmm`, and
`voidcrew_ship_previews` fails when the map on disk differs, so even an invisible change
needs a regeneration. dmm-tools cannot draw modern bitmask smoothing; the generator
repairs walls, carpets and windows from its `SMOOTH_TURFS` and `SMOOTH_OBJS` tables, so add
any new smoothing wall or window type there or the preview shows holes. It does not apply
mapped `color` to walls. Near-black walls vanish on a pure black background, so keep preview
surfaces off black.

Where: `tools/ship_previews/generate_ship_previews.py`,
`code/modules/unit_tests/voidcrew_ship_modules.dm` (`voidcrew_ship_previews`).

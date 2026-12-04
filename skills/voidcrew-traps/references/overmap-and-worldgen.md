# Overmap and world generation traps

### A z-level is not a site: up to four encounters share one

Map zones hold a fixed 2x2 lattice of 123x123 slots (`/datum/map_footprint`), four tenants
to a z-level. Flat encounters (empty space, crash sites, weak signals) and terrain planets
of any biome pack four to a level; player outposts and oversized or generator-carrying
encounters (`MAP_TENANT_CLASS_OUTPOST`, `_SOLO`) take a whole level. So "same z" means "same
level", not "same place". Ask `map_region_for_turf()` (a footprint or a turf reservation)
for "which site is this", and scope presence checks, spawning, radio keys and cleanup to the
footprint. `SSmobs.clients_by_zlevel` saying someone is on the z does not mean someone is on
your planet.

Where: `voidcrew/_DEFINES/planet_defines.dm` (lattice and tenant classes),
`voidcrew/datums/map_footprint.dm`, `voidcrew/mapping/docking_port/_docking_port.dm`
(`map_region_for_turf`), `code/datums/components/spawner.dm` (a footprint-scoped presence gate).

### Overmap zones never move

Green, yellow and red are static rings by distance from the centre.
`SSovermap_zones/fire()` does nothing, and a turf's zone set at roundstart holds all round.
`COMSIG_GLOB_ZONE_SHIFT` and `COMSIG_GLOB_ZONE_SHIFT_WARNING` are still defined but nothing
sends them. Do not design around zone shifts.

Where: `voidcrew/modules/overmap/code/modules/overmap/zones/zone_controller.dm`,
`voidcrew/_DEFINES/overmap_zones.dm`.

### Every new z-level is permanent, so mint through the capacity gate

BYOND never frees a z-level. The ceiling is the `max_z_levels` config entry, scaled down with
population by `effective_z_ceiling()`. Get ground through `SSovermap.claim_free_slot()` or
`SSmapping.request_turf_block_reservation()`, which both respect it. If you must call
`add_new_zlevel()` yourself, ask `SSmapping.z_headroom(levels_needed)` for the whole stack
first and pass a `mint_reason`; `report_z_mint()` logs every mint and complains loudly about
ones past the ceiling. At the ceiling a site is refused a slot and retries on its own; it is
not queued.

Where: `voidcrew/edits/config.dm` (`max_z_levels` and friends), `voidcrew/mapping/_mapping.dm`
(`effective_z_ceiling`, `z_headroom`, `report_z_mint`),
`voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm` (`claim_free_slot`).

### Claim a slot in the same step you find it

`find_free_slot()` then claiming later is check-then-act on a global list. If anything can
sleep in between (and `add_new_zlevel()` can), two encounters get the same ground and one
later wipes the other's live surface. Use `claim_free_slot()`, which finds and claims without
yielding. The worldgen queue does not protect you here.

Where: `voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm` (`claim_free_slot`),
header of `worldgen_queue.dm`.

### The worldgen queue is a lock: release on every exit and re-check after the claim

Planet builds and teardowns, space ruin and meteor-field loads and teardowns, and
mapgen-bearing flat encounters run one at a time through `SSovermap.worldgen_claim()` /
`worldgen_release()`. Empty space, outposts and the colosseum are deliberately not queued,
because routine docking must never wait behind a survey. DM has no `finally`, so every early
return inside the claim must release. Claiming can take minutes, so re-check your
preconditions after it returns. UI callers pass `WORLDGEN_QUEUE_NO_WAIT`. A job holding the
queue past `WORLDGEN_JOB_TIMEOUT` is force-released and its owner gets `on_worldgen_timeout()`.

Where: `voidcrew/modules/overmap/code/controllers/subsystem/worldgen_queue.dm`.

### `CHECK_TICK` does not make a heavy loop cheap

`CHECK_TICK` yields only when the tick passes `Master.current_ticklimit`, which is at least
70% while running. A generation loop that calls it on every turf still takes about 70% of
every tick for its whole run, which players feel as a freeze. Worldgen loops call
`SSovermap.worldgen_yield(throttled)` instead, which caps a job at `WORLDGEN_TICK_BUDGET`
per tick; unqueued bystander work passes `throttled = FALSE`. Do not replace it with a check
of `TICK_USAGE` against a low constant: `stoplag()` only returns below 70%, so such a check
fires again on every wake and runs one iteration per tick.

Where: `code/__DEFINES/_tick.dm`, `worldgen_queue.dm` (`worldgen_yield`).

### Teardown sweeps must not yield, so keep them small

`clear_reservation()`'s contents sweep is marked "DO NOT CHECK_TICK HERE" because yielding
can leave items behind, which makes its size the stall players feel. Sweep the departing
footprint and the cordon strips that were actually painted, not the whole 255x255 level.
Only widen to the full level for the turf and area reset, which does yield.

Where: `voidcrew/datums/map_zones.dm` (`clear_reservation`, `clear_to_uninitialized_space`).

### Freshly minted encounter space is uninitialized

`/turf/open/space/basic` skips initialization, and encounter levels start as wall-to-wall
basic space. Players cannot throw, build or interact on it. Any system that hands players a
z-level or turf block must call `initialize_uninitialized_block_turfs()` or
`/datum/space_level/proc/initialize_space_turfs()` (already done in
`spawn_dynamic_encounter()`). Ground handed back goes to uninitialized basic space through
`clear_to_uninitialized_space()`; leaving it as initialized space keeps a starlight source
and lighting corners on every tile.

Where: `voidcrew/datums/map_zones.dm`, `code/game/turfs/open/space/space.dm`.

### Recycled levels keep their old traits

Map zones are reused without re-minting their levels, so a reused level still carries the
last tenant's traits. Clear value traits such as `ZTRAIT_BASETURF` with
`/datum/space_level/proc/set_trait(trait, null)`. Trait lists must be associative
(`ZTRAIT_MINING = TRUE`): a bare `list(ZTRAIT_MINING)` element reads back as null from
`level_trait()`.

Where: `voidcrew/datums/map_zones.dm` (`set_trait`),
`code/modules/mapping/space_management/traits.dm` (`level_trait`).

### A turf reservation larger than 230 tiles per side is refused

The ceiling is `world.maxx - 2 * SHUTTLE_TRANSIT_BORDER - 1` per axis: `SHUTTLE_TRANSIT_BORDER`
is 12 (`code/__DEFINES/shuttles.dm`) and `world.maxx`/`world.maxy` are 255, so 230x230, not the
222x222 this page used to say. `world.maxx` grew to 255 with the one-level player-outpost
rework (2026-09-28), which needed the room for its 255x255 level layout (see "A player outpost
is exactly one level" below). Re-check the live defines before citing a number here again;
they can move. `request_turf_block_reservation()` refuses anything larger with a `log_mapping`
line (before that guard, each attempt leaked a whole z-level). The player only sees "Failed to
load the location.", which is `to_chat` and never logged, so check the requested size first.

Where: `voidcrew/mapping/_mapping.dm` (`reservation_can_ever_fit`),
`code/controllers/subsystem/mapping.dm` (`request_turf_block_reservation`).

### Keep the reservation allocator's invariants

`SSmapping.unused_turfs[z]` is keyed by turf and entries are never removed; the
`UNUSED_RESERVATION_TURF` flag on the turf is the truth, and hand-back is a keyed assignment.
`_reserve_area()` claims every turf without yielding before its yielding fill, which keeps
concurrent requests race-free, and `Release()` yields only above
`RESERVATION_RELEASE_YIELD_THRESHOLD`. Pass `cache = FALSE` to `preload_size()` when you only
need a map's bounds; `TRUE` keeps the parsed map in memory.

Where: `code/modules/mapping/space_management/space_reservation.dm`,
`code/controllers/subsystem/mapping.dm`, `code/modules/mapping/map_template.dm`.

### Multi-z reservations number their stack from the top

`request_turf_block_reservation(w, h, z_size)` lays the levels side by side on one reserved
z, and `/datum/turf_reservation` index 1 is the TOP of the stack (`get_turf_above()` returns
null there). A multi-z map loaded into one therefore has z1 as its top floor, inverted from
normal multi-z maps. Nothing in Voidcrew uses `z_size > 1` yet; the colosseum uses real
stacked levels with z1 at the bottom.

Where: `code/modules/mapping/space_management/space_reservation.dm`.

### Space ruins must fit a slot, or they cost a whole z-level

A space ruin loads inside a lattice slot above two side-by-side 56x40 berths, leaving 119x74
for the template (`MAP_SLOT_RUIN_REGION_WIDTH/HEIGHT`). A larger map is placed as a SOLO
tenant on a level of its own; a map too big for any level fails every dock. Ruin templates
register without checking their map file exists, so a dead path fails only at dock time and
looks like a docking bug. `voidcrew_ruin_reservation_fit` checks space ruins; planet ruins
have no such test. Ruins that load only when revealed (rumor charts) are never exercised by a
normal boot, so grep their typepaths by hand.

Where: `voidcrew/_DEFINES/planet_defines.dm`, `SSovermap.ruin_fits_in_slot()` in
`voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm`,
`code/modules/unit_tests/voidcrew_ruin_reservation.dm`, `voidcrew/datums/ruins/`.

### Subsystem init order comes from `dependencies`, not `init_order`

The master controller orders initialization by `init_stage`, then topologically by each
subsystem's `dependencies` list, and overwrites `init_order` with the result. To run after
another subsystem, declare the dependency. SSovermap now depends on SSatoms, SSair,
SSlighting and SSshuttle, so ships, outposts and planet markers it creates at init are
initialized normally. Older notes saying SSovermap runs before SSatoms, and the workarounds
written for that, are out of date.

Where: `voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm` (`SUBSYSTEM_DEF`).

### Derelict cleanup runs from one sweep with three clocks

`SSovermap.sweep_derelicts()` runs once a minute and is the only path to `abandon_ship()`. A
crewless hull at a dead site is undocked after `SHIP_SITE_DEAD_UNDOCK_TIME` so the site can
unload; a hull with no active crew for `SHIP_CREWLESS_ABANDON_TIME` is abandoned; an
abandoned hull left for `SHIP_DERELICT_DESPAWN_TIME` is despawned. `has_active_crew()` counts
players aboard, or living connected members of this hull's roster on its z-level; a plain
"any player on this z" test would count the neighbouring crews that share the level.

Where: `voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm` (`sweep_derelicts`),
`voidcrew/modules/overmap/code/modules/overmap/ship.dm` (`has_active_crew`),
`voidcrew/_DEFINES/overmap.dm`.

### Despawning a hull has a strict order

Before `qdel`, `despawn_derelict()` releases the site's berth flags, calls
`on_ship_undock_complete()` and sends the undock signals, or the site never unloads. It uses
`intoTheSunset()` rather than `jumpToNullSpace()` so bodies aboard do not pin the site, and it
scrubs other ships' references to the hull so it does not hard-delete. The sweep despawns at
most one hull per pass. Gate round-state checks on `SSticker.IsRoundInProgress()`:
`Master.current_runlevel` holds an index, not a `RUNLEVEL_*` flag.

Where: `voidcrew/modules/overmap/code/modules/overmap/ship.dm` (`despawn_derelict`),
`code/controllers/master.dm`.

### Dynamic events target one ship through its areas, never a z-level

Flying ships share transit levels and docked ships share levels with sites, so events pick
one crewed ship and act on `shuttle.shuttle_areas`. `GLOB.generic_event_spawns` spans every
level; filter it with `get_ship_event_spawns()` and always have a turf fallback. Exterior
projectiles go through `launch_ship_debris()`, which confines them to the ship's corridor and
sets `TRAIT_DEL_ON_SPACE_DUMP`, because stock tg meteors never stop on their own and a
cordon hit would teleport them onto a live level. Use `set_starlight(..., restrict_z)` for
colour changes; the unscoped version relights every space turf in the world.

Where: `voidcrew/modules/dynamic_events/` (`ship_debris.dm`, `ship_event_helpers.dm`),
`code/game/turfs/open/space/space.dm` (`set_starlight`).

### Poisson-disc noise is missing from the shipped rust-g

`rustg_noise_poisson_map` is defined but the bundled `rust_g.dll` (stock 4.0.0) is built
without that optional feature. A call fails with "The specified procedure could not be
found" and returns nothing. Use another placement method, for example dart-throwing, which
performs about the same at planet sizes.

Where: `code/__DEFINES/rust_g.dm`, `dependencies.sh` (`RUST_G_VERSION`).

### A player outpost is exactly one level

A founded player outpost owns exactly one z-level (`MAP_TENANT_CLASS_OUTPOST`, a whole-level
slot per "A z-level is not a site" above) and never asks for ground anywhere else. Everything
besides the build-out habitat — up to four docking berths, the ship bay, the shipyard (where a
checkpoint rebuild or a bought ship's hidden hull copy loads), and the freight ferry's parking
pen — is a fixed rectangle on that same level (`outpost_level_layout()`), not a turf
reservation and not another z-level. Never give an outpost feature its own reservation or mint
it a level: add a rectangle to the layout and a `/datum/outpost_zone` for it instead. A zone is
claimed, released and wiped asynchronously (`wipe_turfs()`) rather than reserved through
`SSmapping`; a zone wipe force-deletes any docking port still standing in it unless it is a
visiting hull's own port (`is_encounter_visiting_hull()`), so a stray port left by a crash would
otherwise survive a wipe and get adopted by the next thing that loads there.

The level layout eats into `world.maxx`/`world.maxy` (255, up from an earlier smaller size) and
the reservation ceiling (see above); if you bump either again for an unrelated reason, recheck
this layout still fits. Zones sit outside `NOTELEPORT` walling: everything past the habitat's
build region (including the gutters between zones) is `/area/voidcrew/outpost_vacant`, so a
zone about to load is guaranteed empty. A same-level teleport that crosses between a zone and
anything else on that level is refused (`outpost_zone_teleport_refused()` in
`voidcrew/modules/player_outposts/outpost_level_layout.dm`, hooked from
`code/datums/helper_datums/teleport.dm`) — added after an abuse review found a bluespace
crystal or imprecise teleport at the habitat's edge could otherwise land a visitor in a
docked ship, the hidden shipyard copy, or the waiting ferry, none of which used to be
reachable when they lived on other levels. Cross-*level* teleports (a quantum pad on a ship
docked in a berth, taking its crew home from a planet) are not judged by this rule.

Berths now share the outpost's whole level (there is no separate berth level any more), so
`SSmobs.clients_by_zlevel[outpost_z]` includes visitors sitting in a berthed ship, not just
people in the habitat — code that used to treat "someone on this z" as "someone in the
habitat" (prison containment checks already accounted for this; anything new scanning the
outpost's z-level should too). Voidcrew fork defines are not visible to unit tests (they run
before the fork's defines are included), so tests that need one of the `OUTPOST_LEVEL_*`
sizes use a literal value with a comment naming the define, rather than the define itself.

Where: `voidcrew/modules/player_outposts/outpost_level_layout.dm` (layout, zones, teleport
guard), `voidcrew/_DEFINES/player_outposts.dm` (`OUTPOST_LEVEL_*` sizes),
`voidcrew/modules/player_outposts/outpost_checkpoint_construction.dm`,
`outpost_ship_orders.dm` (yard zone loader), `voidcrew/modules/cargo/shipping/cargo_shuttle.dm`,
`voidcrew/modules/player_outposts/outpost_freight.dm` (pen zone parking),
`code/datums/helper_datums/teleport.dm` (VOIDCREW EDIT).

# Moving and teleporting things and mobs

Every way a player can make a mob or object be somewhere the feature did not put it. Paths are
repo-relative. **VC** marks Voidcrew code or a `VOIDCREW EDIT`.

## Moving

### Pulling, dragging and carrying
A movable can be pulled unless it is anchored, being thrown, not on a turf, refuses through
`COMSIG_ATOM_CAN_BE_PULLED`, or has `move_resist` above the puller's force. The defaults are equal,
so basic mobs are pullable unless the feature says otherwise. Fireman carries work only on lying
humans. Throwing a mob needs an aggressive grab on it, which needs a pull first. Once a mob can be
pulled (stunned, stamina-crit, knocked down, dead), it can be dragged anywhere: out of its room,
into an elevator, onto a docked ship.
Ask: when the feature allows dragging (to move an unconscious NPC back to its cell, say), where
else can a player drag it, and does the feature still treat it as "in place" while it is down?
Safe pattern: make "outside" independent of whether the mob is awake, and decide what being carried
off counts as.
Where: `code/game/atoms_movable.dm:1682-1691`, `code/modules/mob/living/living.dm:1893`,
`code/modules/mob/living/carbon/human/human.dm:893-894`,
`code/modules/mob/living/living_item_handling.dm:55-62`.

### Lockers, crates, body bags and pods
Closing a closet sweeps its tile into it; mobs are refused only when anchored, buckled,
incorporeal, too big or over the count. A body bag is not dense, so it can be pulled onto an
occupied tile and zipped. The bluespace body bag holds 15 mobs, folds into an item, and **VC** sells
it for 3000 cr. **VC** `TRAIT_NO_CONTAINMENT` (set by `ban_from_containment()`) is checked in
`/obj/structure/closet/insertion_allowed()`, so it covers lockers, crates and bags, but supply pods
and Voidcrew drop pods override `insertion_allowed()` without calling the parent: they take any
living, unanchored mob, awake or not.
Ask: can a player box up the feature's mob and carry the box away?
Safe pattern: `ban_from_containment()` on any NPC that belongs to a place, and fix pod insertion to
respect the trait (it also exposes outpost traders and loiterers).
Where: `code/game/objects/structures/crates_lockers/closets.dm:484,538-569`,
`code/game/objects/structures/crates_lockers/closets/bodybag.dm:143-174`,
`voidcrew/edits/objects/structures/closet_containment.dm`,
`voidcrew/modules/drop_pod/drop_pod.dm:321-356`, `code/modules/cargo/supplypod.dm:446`.

### Conveyors, space wind, mech clamps
Conveyor belts move every movable on them except effects and dead mobs, whatever its
`move_resist`. Space wind steps anything whose `move_resist` is below the push (anchored things
need twice the force), so a knocked-down mob that is heavy only while awake can be blown out of a
breach. A mech's hydraulic clamp loads unanchored objects and crates, and pries airlocks and
firedoors open, but only shoves or hurts living mobs.
Where: `code/modules/recycling/conveyor.dm:284-287`,
`code/modules/atmospherics/environmental/LINDA_turf_tile.dm:420-432`,
`code/modules/vehicles/mecha/equipment/tools/work_tools.dm:64-92`.

### Shuttles and ships landing on things
A landing gibs every living mob on the landing turfs, deletes anchored objects there, and shoves
unanchored ones one step. Only incorporeal mobs and `SHUTTLE_CRUSH_PROOF` atoms are spared;
`INDESTRUCTIBLE` and `outpost_property` are not. `canDock()` checks size, occupancy and the bay
reservation, never what is on the ground. So any landing pad is a crusher, and any feature placed
where a ship might land can be erased by a docking.
Ask: can anything land on the feature? Can a player stand on a pad, or put someone else there,
when a landing is due? Is there a warning?
Safe pattern: refuse to land while a living mob or an anchored object is on the pad, or telegraph
the landing well before it happens.
Where: `code/modules/shuttle/mobile_port/shuttle_move_callbacks.dm:18-53`,
`code/modules/shuttle/mobile_port/mobile_port.dm:287-322`.

### The hangar elevator
**VC** After three seconds the outpost elevator force-moves every unanchored, non-effect atom in its
3x3 alcove to the matching tile on the other floor: crates, items, and mobs, including unconscious
ones someone dragged there. Buckled mobs stay with what they are buckled to. It checks only that
the requester stands in the alcove. Ship bay floors are turf reservations on a shared z-level.
Where: `voidcrew/modules/trade/outpost_elevator.dm:155,182-196`.

## Teleporting

### How `do_teleport()` decides
Unless `forced` is set, `do_teleport()` calls `check_teleport_valid()`, which refuses
`TRAIT_NO_TELEPORT`, cordon turfs (**VC**), reserved-level and map-region containment (**VC**),
`NOTELEPORT` at the origin or the destination, `LOCAL_TELEPORT`, and bitrunning boundaries. The
channel only changes effects; no channel skips the area checks. `forced = TRUE` skips all of them.
Two signals are sent even when forced: `COMSIG_MOVABLE_TELEPORTING` on the teleported atom and
`COMSIG_ATOM_INTERCEPT_TELEPORTING` on the destination turf. Returning a true value from either
cancels the teleport. Buckled riders are teleported again, unforced.
**VC** No teleport crosses an overmap zone boundary. `check_teleport_valid()` refuses it, and
`do_teleport()` refuses it again for forced teleports (`teleport_crosses_zone()`,
`voidcrew/modules/overmap/code/modules/overmap/zones/zone_teleport.dm`). Both ends resolve
through `get_zone_type_for_player_turf()`; a place with no zone (CentCom, transit, a
reservation) never counts as a crossing. The raw movers below that can cross zones carry
their own guard: fultons, the warp cube, instant summons, the signpost, the resurrection
crystal, the drop pod's pad link, hyperspace overboard landings, the Vestige ascension return,
Hilbert's Hotel (a sphere carried into itself) and the player bounty pad (mob-carrying items
only). The jaunter only picks beacons in its own zone, and a quantum pad linked into another
zone refuses before it charges. The paradox bag refuses items with a mob inside. A new raw `forceMove` teleport needs the same `teleport_crosses_zone()` guard.
Safe pattern: to pin a mob in place against every teleport, forced ones included, register
`COMSIG_MOVABLE_TELEPORTING` on it and return TRUE (the bluespace grounder implant does this).
Where: `code/datums/helper_datums/teleport.dm:10-116,225-311`,
`code/game/objects/items/implants/security/implant_noteleport.dm:19`.

### Which teleports respect NOTELEPORT
Unforced, so an area's `NOTELEPORT` stops them: crushed or thrown bluespace crystals, the hand
teleporter and its portals (the origin and the target are both checked), the teleporter hub, the
quantum pad (every unanchored movable on its tile, no range or z-level limit on the link),
launchpads and briefcase launchpads (same z-level, range 10 x servo tier, and they pull too), the
mech teleporter, wormholes, bluespace slime extracts, the wand of teleport, cult runes, most
teleport spells, jaunt phasing, and **VC**'s transporter.
Forced or raw moves that ignore it: **VC** the drop pod's one-shot teleport to a linked quantum pad
(`forced = TRUE`, open pod takes everything on its tile, closed pod its contents), heretic
sacrifice, megafauna teleports, the fulton pack (raw `forceMove`; it checks only that the source
area is not `NOTELEPORT`, is outdoors and the target is light enough), the hangar elevator, and **VC**
hyperspace overboard dumps.
Where: `code/game/objects/items/stacks/bscrystal.dm:43,52`,
`code/game/objects/items/teleportation.dm:253,288`, `code/game/objects/effects/portals.dm:158`,
`code/game/machinery/quantum_pad.dm:67,162-176`, `code/game/machinery/launch_pad.dm:170-172,260`,
`voidcrew/modules/drop_pod/drop_pod.dm:64,99-114`, `code/modules/mining/fulton.dm:72-94,170,192`.

### Voidcrew areas and NOTELEPORT
Player outpost areas (`/area/voidcrew/player_outpost` and its subtypes) set `NOTELEPORT` but not
`NO_BOH`. Hangars set `NOTELEPORT`; trader outposts set `UNIQUE_AREA|NOTELEPORT|NO_BOH`. Ship areas
set neither, and encounter areas are deliberately teleport-friendly. On a claim, only adopted tiles
are outpost area: floor and catwalks not yet adopted, and every space tile, are `/area/space`, which
is not `NOTELEPORT`, so fultons, blinks, portals and launchpads work there.
Where: `voidcrew/modules/player_outposts/outpost_shells.dm:37`,
`voidcrew/modules/trade/outpost_hangar.dm:35`, `voidcrew/modules/trade/outpost.dm:23`,
`voidcrew/area/ship_areas.dm:10`, `voidcrew/modules/player_outposts/player_outpost.dm:476-503`.

### The Voidcrew transporter
**VC** The console must sit on a ship. It reaches only the nearest planet (not empty ones), space ruin
or meteor field, within that object's footprint; ships and outposts are out of reach. It refuses
`NOTELEPORT` and `LOCAL_TELEPORT` sites, dense or groundless tiles, tiles with dense anchored
objects, and megafauna, bosses and mechs. It carries anything unanchored on the source tile, living
mobs first, into a small buffer; beam-up can pull unwilling mobs from a locked tile once targeting
is researched. The move is an unforced `do_teleport()` on the quantum channel. An emagged pad shows
nothing and gibs a quarter of its passengers.
Where: `voidcrew/modules/transporter/transporter_console.dm:103-170,191-263`,
`voidcrew/modules/transporter/transporter_pad.dm:133-143,198-248,303-395,422-441`.

### Cryopods
**VC** Only a conscious carbon with a client who belongs to the ship (or is an outpost resident or
builder) can cryo themselves; dragging someone else in is refused, so non-player mobs cannot be
cryoed. After a 15-second grace everything the user carries is deleted, including carried mobs
without a client.
Where: `voidcrew/modules/cryo/despawn.dm:75-126,238-254,313-315`.

### Supply beacons and drop pod landings
The express console lands a pod on a supply beacon's tile with no area check (**VC** zeroes the pod's
explosion). Voidcrew drop pods land only in encounter or space areas, on open ground, inside the
target planet's footprint.
Where: `code/modules/cargo/expressconsole.dm:229-242`,
`voidcrew/modules/cargo/shipping/express_console.dm:35-41`, `voidcrew/modules/drop_pod/drop_pod.dm:644-706`.

## Questions for any feature that owns mobs or objects in a place

- What does the feature do if its mob is on another z-level, aboard a ship, or in space next tick?
- Does it notice at all, or does it keep paying, counting or waiting as if the mob were home?
- Is being carried off unconscious the same as walking off?
- Can the feature's own effects (a beam out, a release) happen wherever the mob now is, and is
  that right?

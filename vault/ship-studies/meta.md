# Ship Study — Meta-class Freighter

Sources verified: `_maps/voidcrew/ships/ship_meta.dmm` (full TGM read, 26x17),
`voidcrew/mapping/shuttles/meta.dm`, minimap `data/minimaps/ship_meta-1.png`,
`meta_stats.txt`, `meta_lint.txt`. Coordinates are BYOND (x right, y up, 1,1 = bottom-left).
The map is a voidcrew adaptation of tg's NT "whiteship" — every blast-door id is still
`whiteship_*` (`whiteship_port/starboard/windows/bridge`).

## Identity & role

- Template: `/datum/map_template/shuttle/voidcrew/meta`, name "Meta-class Freighter",
  suffix `meta`, purchase cost `part_requirements = list(PART_CLASS_TRADE = 3)`.
- Crew: 10 job slots — Captain 1 (officer), Quartermaster 1, Medical Doctor 1, Station
  Engineer 1, Cook 1, Shaft Miner 2, Assistant 3 (meta.dm:7-51).
- 6 areas: bridge, cargo, engineering, dorms, cafeteria, kitchen. **No medbay area** —
  the MD's entire facility is one medical crate at (12,2).
- Role fit: a trade/mining hauler. ~31% of the 276 floor tiles are one central cargo
  hold with drive-through side doors, an ore redemption machine (11,3) and the voidcrew
  trade console (13,9); QM + 2 miners are the cargo workforce, cook gets a full
  galley + hydroponics wing, engineer gets two mirrored engine rooms.

## Systems inventory

- **Mobile docking port**: 1× `/obj/docking_port/mobile/voidcrew/meta{dir=2}` at
  (18,17), stacked on the north external airlock (key `nK`). Template sets
  `port_direction = 8`, `preferred_direction = 2`.
- **Player spawns**: no `/obj/effect/landmark` anywhere in the dmm. Voidcrew crews
  spawn from cryopods that self-register via `connect_to_shuttle`
  (voidcrew/modules/cryo/machine.dm:18-21 → `linked_ship.spawn_points += src`). Meta
  has exactly **1 cryopod** (25,14, dir=8) plus the cryogenic oversight console at
  (24,14) (`pixel_y=32`, `density=FALSE` per voidcrew/modules/cryo/console.dm:26).
- **Bridge consoles**: helm `/obj/machinery/computer/helm{dir=8}` (23,9) with comfy
  chair (22,9); bank machine (23,8); ship RnD server (23,10); turret control
  `turretid` (22,10) — `lethal=1; locked=0; req_access=null`; captain's chair (22,8)
  carries all 4 blast-door buttons. Helm viewscreens at (17,11) and (7,7). Holopad
  (17,9). Cargo console `/obj/machinery/computer/voidcrew_cargo{dir=8}` (13,9).
- **Engines**: 2× `/obj/machinery/power/shuttle_engine/ship/electric` (1,15) and (1,3),
  2× `/ship/fueled/plasma` (1,14) and (1,4) — all dir=4, all on
  `/turf/open/floor/plating/airless` nacelles outside the pressure hull. 2× shuttle
  heater tanks (2,14),(2,4) boxed in plasma-glass windows. Service access via
  "Engine Access" windoors (2,15),(2,3).
- **Power chain**: 3× `/obj/machinery/power/smes/engineering` — (2,15), (2,3),
  (3,5) (`charge=1e+006`); 3 power terminals (3,15),(3,4),(3,3); anchored pacman
  generator (3,2); power monitor computer (5,3). **6 APCs, exactly one per area**:
  cargo (9,7)W, engineering (5,3)S, dorms (23,13)S, cafeteria (16,11)N, bridge
  (20,10)N, kitchen (19,3)W. Cable follows the corridors (19× cable+supply+scrubber
  stack is the #3 most common stack in stats).
- **Atmospherics**: dual-layer hidden smart manifolds under every corridor — supply
  layer4 + scrubbers layer2. Fuel is a third, orange manifold loop: plasma tank (4,16)
  → "engine fuel pump" (4,15) → down the x=6 spine to both heaters. Air sources: O2
  canister on a layer4 portables connector (3,16), air tank layer4 (3,13), spare air
  canister (5,11). Scrubber loop exhausts overboard via a layer2 passive vent at (6,1)
  on the bottom hull; a layer4 outlet injector rides the (1,3) engine tile (whiteship
  legacy). Counts from the key table x grid: **16 vent pumps, 15 vent scrubbers,
  7 air alarms** ((22,14) all_access, (13,12), (9,6), (18,10), (21,10), (6,8), (19,5)),
  **10 fire alarms**. Space heater (7,9).
- **Gravity**: no machinery; inherited from `/area/shuttle` —
  `default_gravity = STANDARD_GRAVITY` (code/game/area/areas/shuttles.dm:9).
- **External airlocks** (10 `/door/airlock/external` doors, all with cyclelink
  helpers): three true 3-tile chains — North dock (18,17)/(18,16)/(18,15), West
  engineering (3,9)/(4,9)/(5,9), South kitchen (16,1)/(16,2)/(16,3) — each chamber
  has a vent pump, vacuum warning sign and small light. Four more external doors sit
  *inside* the hull at (7,14),(7,4),(15,14),(15,4), sealing the cargo bay off as a
  giant drive-through airlock. The bay's hull line is 2×5 poddoor rows with
  `/obj/structure/fans/tiny` (pressure-holding): `whiteship_port` (9-13,17) and
  `whiteship_starboard` (9-13,1). Buttons: (9,16),(13,16) port; (9,2),(14,2)
  starboard; plus the bridge cluster (22,8).
- **Defense**: 6× `/obj/machinery/porta_turret/centcom_shuttle/weak` embedded in wall
  turfs — (5,17),(5,1),(26,16),(26,13),(26,5),(26,2).
- **EVA/emergency**: 1 suit storage unit (16,15); emergency closets (6,15),(5,7),
  (18,13); firecloset (14,15); internals crate (9,12); breath-mask rack (14,5); O2
  tank dispenser (14,3); fuel tank (8,15); water tank (8,3); 2 mini e-guns in cabin
  closets (20,16),(24,16); weapon crate + retro laser (10,6); medical crate (12,2).

## Layout structure

Barbell plan: twin engine blocks aft (west), cargo spine amidships, living/command
block fore (east). Entry points: N dock airlock → dorms, S airlock → kitchen,
W airlock → engineering, plus the cargo side doors.

| Zone | Bounds (interior) | Tiles | Function |
|---|---|---|---|
| Engine room (top) | x2-5, y13-16 | 13 | plasma+electric engines, SMES, fuel head |
| Engine room (bottom) | x2-5, y2-5 | 13 | mirror: SMES, pacman, autolathe, monitor |
| Engineering spine | x6, y2-16 | ~9 | N-S corridor linking both engine rooms |
| Forward eng. storage | x6-7, y7-11 | 10 | racks/tables, windows onto cargo |
| Cargo bay | x9-13, y2-16 (+x8/x14 stubs) | ~85 (lint) | hold, ore redemption, trade console |
| Cafeteria/bar | x15-18, y7-11 | 20 | tables, booze, vending, holopad |
| Bridge | x20-23, y8-10 | 12 | helm, bank, RnD, turret control |
| Dorms | x16-25, y12-16 | ~28 | lobby+EVA, hall, 2 cabins, restroom, laundry, cryo |
| Kitchen | x18-21, y2-6 | ~15 | griddle/oven/freezer, counters |
| Hydroponics | x23-25, y2-5 | 9 | 4 trays, seeds, tool table |

- Corridor topology: two E-W corridors at y=14 and y=4 (white `aR` tiles, x8-14) cross
  the cargo bay and connect engineering (aQ doors) to the fore block (dw doors); a
  white arrow-marked N-S lane at x=11 (y5-13) links them through the hold. The fore
  block circulates through the cafeteria: Bar doors at (17,12) (to dorms) and (17,6)
  (to kitchen corridor), Bridge door at (19,9), Kitchen door (18,4), Hydroponics door
  (22,4), Crew Quarters door (19,14), cabins (21,15)/(23,15), Restroom (21,13).
- Adjacency logic that works: bridge is a dead-end reachable only through the
  cafeteria (social space doubles as bridge antechamber and chokepoint); kitchen sits
  between bar and hydroponics (service loop); dorm lobby holds the EVA gear next to
  the main dock airlock; both engine rooms touch the engineering spine and the cargo
  corridors, so the engineer never crosses the living block.
- Lint's "unreachable pockets" are false positives: the 7-tile pocket (23,7) is the
  bridge window arc (`FU` tiles), (16,16) is a window tile, and (25,14) is the cryopod
  behind the non-dense cryo console. Of the 14 "door has no through-path" hits, all
  are poddoor/window stacks or airlock chambers. Real furniture-locked tiles: (18,2)
  kitchen counter nook, (4,16) plasma tank, (24,13) washing machine (see anti-patterns).

## Visual language

- **Floor palette by zone**: `iron/dark` = cargo hold + equipment/storage rooms;
  `iron/white` = corridors, crossing lanes, cabins, bridge entry strip; plain `iron`
  tinted by decals = social/work rooms — `tile/bar/diagonal_centre` in the cafeteria,
  `tile/neutral/diagonal_centre` in the kitchen, `tile/green` around hydro trays,
  `tile/blue` under bridge consoles, 4-direction `tile/neutral` thresholds under every
  public door; `iron/freezer` in the restroom; bare `plating` in engineering and
  airlock chambers; `plating/airless` for the nacelles.
- **Walls/windows**: titanium (`/turf/closed/wall/mineral/titanium` + `/nodiagonal`).
  Every window is a reinforced-shuttle window spawner stacked with a poddoor shutter
  (22× per stats) under one of 4 ids — window arcs can be armored from the bridge.
- **Trim/decals**: `box/corners` marks crate parking in the hold (9×); `arrows` mark
  the x=11 lane and corridor mouths; `bot` decals under anchored machines; `stripes`
  at power terminals; `trimline` warning under the suit storage.
- **Lighting**: sparse (1.09/10 tiles) — almost all `/light/small` on walls, `built`
  variants near windows, a few full directional lights in cargo corners (9,12),(13,12).
- **Grunge identity**: `cleanable/dirt/dust` on virtually every interior tile (23× as
  a bare stack, and present in most keys; 13.7 decals/10 tiles), plus blood (fresh and
  old), oil, flour, and human remains at (4,14), and ~6 contraband posters. Tables
  carry pixel-nudged item spreads (6 bean cans (11,16), 6 water bottles (9,15), 7-bottle
  bar at (15,7)/(16,7); 3.12 nudged atoms/10 tiles). The hull reads as a decades-old
  tramp freighter, not a Navy vessel — that grime *is* the identity.

## Modularization assessment

Existing pattern (verified in `ship_scarab_a.dmm` lines 344/591/745/1390): a
`/obj/modular_map_root/ship_upgrade{key="..."}` sits on one plating tile per slot;
module dmms carry a `/obj/modular_map_connector` and `/area/template_noop`
(MAPPER_GUIDE.md:184-218). Template needs `has_upgrade_slots = TRUE` + `upgrade_slot_ids`.

**Permanent hull**: bridge (x20-24, y7-11 incl. window arc), the north docking spine
(x18, y15-17 + dorm lobby x16-18), both cargo blast-door rows and the y14/y4 corridor
tiles (they carry the cable/pipe trunk and the four pressure doors), the x6
engineering spine with the fuel/power/atmos risers, engine nacelles at x1, and the
cafeteria (sole circulation hub — every route crosses it). The single cryopod +
console (24-25,14) must stay hull: it is the ship's only spawn point.

Candidate slots:

1. **meta_cargo** — x9-13, y5-13 (5×9 = 45 tiles), the hold between the two
   corridors. Variants: bulk hold (default, crates + box decals), ore refinery
   (redemption + smelting), vehicle/mech bay, passenger pods, shielded contraband
   hold. Modules must reproduce the x=11 white lane or accept losing the N-S crossing.
2. **meta_engine_top** — x2-5, y13-16 (4×4 interior). Room already reads as a unit
   behind the (6,12) Engineering door. Variants: plasma+SMES (default), TEG (scarab
   precedent, `part_cost = list(PART_CLASS_TRADE = 2)` in
   voidcrew/modules/ship_upgrades/ships/scarab.dm:49), battery farm, fuel bowser.
   Heater (2,14) and plasma windows fall inside the cut; nacelle engines stay hull.
3. **meta_engine_bottom** — x2-5, y2-5 (4×4), mirror of slot 2. Letting the two differ
   (one propulsion, one power/workshop — it already holds the autolathe and pacman)
   is the natural default pair.
4. **meta_galley** — x18-21, y2-6 (4×5 incl. counters). Variants: galley (default),
   ration/vending mess, chem-kitchen, butcher deck. Kitchen APC (19,3) is inside the
   cut — every variant must ship an APC, or the APC tile moves to hull.
5. **meta_hydro** — x23-25, y2-5 (3×4). Variants: hydroponics (default), mushroom
   farm, fermentation cellar, small medbay (fixes the MD facility gap).
6. **meta_cabins** — x20-24, y15-16 (5×2, the two 2-tile cabins + spine wall).
   Variants: double bunks (crew ×4), captain's suite, small armory, brig. Restroom/
   laundry (y12-13) can stay hull.

Cut-line caveat (applies to all six): the dual-layer supply/scrubber manifolds and
cable run through every proposed boundary. Smart manifolds auto-join, but module maps
must land pipe/cable on the same boundary coordinates as the hull stubs — worth
standardizing "pipes enter at the door tile" as a program-wide rule (this hull already
routes pipe+cable through nearly every door stack, e.g. keys `by`, `cr`, `cT`, `dz`).

## Patterns worth copying / anti-patterns

**Copy:**
- *Cargo bay as drive-through airlock*: 5-wide fans+poddoor rows on both flanks
  ((9-13,17)/(9-13,1)) + four internal external-grade doors → bulk loading without
  cycling crew airlocks; local buttons both sides + captain override (22,8).
- *One APC and one air alarm per area, 6/6 and 7 alarms verified* — trivially
  auditable power/atmos coverage; firedoors on every internal door stack.
- *Airless nacelles*: engines and heaters live outside the pressure hull on
  `plating/airless`, serviced through windoors — engine strikes don't vent crew space.
- *Mirrored redundancy*: two engine rooms, each with its own SMES + terminal, plus a
  third SMES and a pacman in reserve; losing one room halves thrust, doesn't kill it.
- *Floor-color wayfinding*: white corridor/lane tiles + arrow decals over dark hold
  floor; box/corners decals as crate parking; threshold decals under public doors.
- *Shuttered windows*: every window paired with a poddoor on a per-facade id.
- *Wall-embedded turrets* (6× in wall turfs): point defense with zero floor footprint.
- *EVA staging at the door*: suit storage, emcloset, rack all in the dorm lobby beside
  the dock airlock; every airlock chamber has vent pump + vacuum sign + light.

**Avoid:**
- *One cryopod for a 10-slot crew* (25,14): spawn bottleneck at roundstart; modular
  ships should scale pods with job slots (and never put the only pod inside a
  swappable module).
- *Job without facility*: MD exists but no medbay area or machine — one crate (12,2).
- *Unlocked lethal turret control* at (22,10) (`lethal=1; locked=0; req_access=null`):
  any passenger or boarder can flip the ship's turrets.
- *Buried maintainables*: the fuel-loop plasma tank (4,16), counter nook (18,2) and
  washing machine (24,13) are only reachable by climbing furniture/machines
  (lint-confirmed). Keep a walkable tile adjacent to anything refillable.
- *Hand-placed dirt on ~every tile*: ~276 extra decal objects inflate init/object
  counts for a look a themed spawner or lighter pass could achieve; it also drowns the
  stats (13.7 decals/10 tiles) making real trim hard to audit.
- *Legacy ids/objects carried over blindly*: `whiteship_*` ids and the orphan outlet
  injector at (1,3) survived the port — rename ids per ship and prune vestigial atoms,
  or two ships sharing an id will cross-trigger blast doors if templates are ever
  co-loaded from a common namespace.
## Vibe read (render pass)

Render: `ship_meta-1.png` + heuristic lit overlay (`ship_meta-1-lit.png`, no wall occlusion).

**Room-by-room mood**
- **Cargo hold — cavernous working spine, with a history.** Dark iron floor, white cross-corridors, and the arrow-marked x=11 lane cutting through: strong wayfinding graphics under heavy speckled dust. The blood splats strung along the main lane and corridor crossings read as a story — somebody was dragged through here — and they land harder because the underlying floor grammar is so orderly.
- **Cafeteria — tired highway diner.** Bar-diagonal tile, seven-bottle spread on the counter, holopad by the door: the room every route crosses, and it looks appropriately worn by the traffic. Social hub as chokepoint, diner attached to a warehouse.
- **Kitchen — greasy galley.** Neutral diagonal tile with white appliances, flour dust, and its own blood splatter; back-of-house that has seen rushes and accidents both.
- **Hydroponics — the green sanity corner.** Four trays with green tile trim and the HYDRO sign: the only saturated living color on the hull, a deliberate little lung.
- **Dorms — transient motel.** Two tiny cabins, laundry, restroom with its signage, EVA gear staged in the lobby by the dock airlock: crew space that feels rented rather than owned. The cryopod tucked at the far east edge is the quietest corner aboard.
- **Engine rooms — mirrored industrial closets, one of them a grave.** Purple plasma-glass accents and pipe color against plating; the human remains at (4,14) among the machinery give the top room a genuinely grim note the mirror room lacks — intentional asymmetry inside a symmetric plan.
- **Bridge — cubbyhole command.** Small blue-tiled console strip, comfy chair, dead-ended behind the diner; command as a back office, which suits a tramp freighter perfectly.

**Light** — the lit overlay shows thin but even small-fixture coverage with mild falloff in the hold corners; no staged darkness. As with the other working hulls, age is painted on (dust on virtually every tile, oil, blood) rather than shadowed in.

**Camera moments**
1. Standing at ~(11,9) mid-hold looking north or south: the arrowed dark lane running between white corridors toward blast-door walls at both ends, blood trail underfoot — the definitive tramp-freighter shot.
2. The cafeteria doorway cluster around (17,9): bar bottles, holopad, and the bridge door all in one frame — the ship's entire social contract in a single composition.

**Contradictions with the study** — none. "Decades-old tramp freighter, grime is the identity" verifies emphatically; if anything the render shows the blood layer reads more violent-history than the word "grunge" suggests, which is worth preserving deliberately rather than cleaning up in future passes.

**Rules for native-feeling modules**
1. Obey the floor-color wayfinding grammar: dark iron for work/storage, white tile for circulation (with arrow decals), decal-tinted iron for social rooms, threshold decals under every public door. Navigation is painted on this ship — a module that breaks the code breaks the map.
2. Weather everything: dust on effectively every tile, plus oil/blood along traffic paths. A pristine module reads as a fresh patch on an old hull — if it must be clean (medbay variant), dirty its doorway.
3. Every window is a spawner + shutter on a per-facade id (renamed from whiteship_*), every hull opening is either fans+poddoor or a 3-tile cyclelinked chamber with vent, sign, and light — and each module carries its own APC and air alarm to keep the 1-per-area audit intact.

# Study: MetaStation Xenobiology (45x17) — containment design cookbook

Source: MetaStation xenobio cutout. Layout: entry decon corridor (west) -> cytology wet lab band ->
xenobio proper: two pen banks (north y2-5, south y12-15) flanking a central east-west work corridor
(y7-10), euthanasia "kill room" at dead center, max-security test chamber far east. Every pattern
below uses literal typepaths verified in the source.

## HERO PATTERN — the containment pen

A pen is a 2x3 (or 1x3) cell of `/turf/open/floor/engine` whose corridor-facing side is a window
band with a blast door layered on it, entered through a two-windoor interlock. Anatomy, layer by
layer:

### 1. Shell
- Structural corners/backs: `/turf/closed/wall/r_wall`
- Window band: `/obj/effect/spawner/structure/window/reinforced` — placed ON `/turf/open/floor/engine`
  inside the pen line (not plating), so a breached window leaves pen floor, not a hull hole.
- Electrified segments: window tile also gets `/obj/structure/cable` + wall-mounted
  `/obj/structure/sign/warning/electric_shock` on that same tile. Cable under grille/window = shock trap;
  the sign is the mandatory tell.

### 2. Blast door over the window line
Same tile as the window spawner:
```
/obj/effect/spawner/structure/window/reinforced,
/obj/structure/cable,
/obj/machinery/door/poddoor/preopen{ id = "xenobio1"; name = "Xenobio Pen 1 Blast Door" },
/turf/open/floor/engine, ...
```
`preopen` = open at roundstart; one `id` shared by every blast segment of that pen AND the door
button. Pens 1-8 each get a unique id ("xenobio1".."xenobio8").

### 3. Entry interlock (two windoors in series)
Two ADJACENT tiles, both windoors facing the same dir, so only one can be open across your body:
- Inner tile (pen side, engine floor):
  `/obj/machinery/door/window/right/directional/east{ name = "Containment Pen #1"; req_access = list("xenobiology") }`
- Outer tile (corridor side, `/turf/open/floor/iron`):
  `/obj/effect/turf_decal/delivery` + `/obj/machinery/door/poddoor/preopen{ id = "xenobio1"; ... }`
  + `/obj/machinery/door/window/left/directional/east{ name = "Containment Pen #1"; req_access = list("xenobiology") }`
Note the left/right pairing (opposing hinges) and that the blast door rides the OUTER tile, so
lockdown seals the entry too. `delivery` decal marks the transfer tile.

### 4. Operator point (button-behind-glass)
Adjacent corridor tile: `/obj/structure/table` +
`/obj/machinery/button/door{ id = "xenobio1"; name = "Xenobio Pen 1 Blast Doors"; pixel_y = 4; req_access = list("xenobiology") }`
boxed in by 2-3 `/obj/structure/window/reinforced/spawner/directional/{north,south,east,west}` on the
same tile — a glass kiosk the specimen can't reach. Every pen has its own kiosk.

### 5. Console-through-window operation
`/obj/machinery/computer/camera_advanced/xenobio{ dir = 8 }` on iron floor with
`/obj/structure/window/reinforced/spawner/directional/east` on the same tile (operator's back
protected), decals `/obj/effect/turf_decal/trimline/purple/filled/line` + `/obj/effect/turf_decal/bot`.
Slimes are managed remotely via pen cameras, so:

### 6. Camera coverage (one per pen, mandatory)
```
/obj/machinery/camera{ c_tag = "Xenobiology Lab - Pen #3"; dir = 6; network = list("ss13","rd","xeno") }
```
Corner dirs (5=NE, 6=SE, 9=NW, 10=SW) aim into the cell from a corner; wall-mount variants
`/obj/machinery/camera/directional/east` where a flat wall suffices. The extra networks ("xeno") are
what the camera console flies through — a pen without a camera is invisible to the operator.

### 7. Pen interior
- Lighting: `/obj/machinery/light/small/directional/west` (small, one per pen — dim is fine).
- Occupant: `/mob/living/basic/slime` directly on the engine turf.
- Dividers between adjacent 1-wide sub-pens: rows of
  `/obj/structure/window/reinforced/spawner/directional/{south,west,...}` (1-2 per tile, corner tiles
  get two) on engine floor — cheap transparent partitions instead of full walls.

### 8. Service wall (feeding/processing through glass)
The corridor mid-wall is machines each boxed by a directional window facing away from the walkway:
`/obj/machinery/smartfridge/extract/preloaded`, `/obj/machinery/smartfridge/organ`,
`/obj/machinery/smartfridge/petri/preloaded`, `/obj/machinery/processor/slime`,
`/obj/machinery/monkey_recycler`, and a disposals feed:
`/obj/machinery/disposal/bin` + `/obj/structure/disposalpipe/trunk{ dir = 1 }` +
`/obj/structure/window/reinforced/spawner/directional/west`, decals trimline purple + `bot_white`.
The disposal run ends at `/obj/structure/disposaloutlet` + trunk on `/turf/open/plating/airless` in
`/area/space/nearstation` — ejecting to space. Mail-in leg uses
`/obj/structure/disposalpipe/sorting/mail{dir=4}` + `/obj/effect/mapping_helpers/mail_sorting/science/xenobiology`.

### 9. Department lockdown + cycling entry
- Corridor thresholds: `/obj/machinery/door/firedoor` +
  `/obj/machinery/door/poddoor/shutters/preopen{ dir = 8; id = "XenoPens"; name = "Xenobiology Lockdown" }`
  + delivery decal (+ directional window on flanks). Buttons in two places:
  `/obj/machinery/button/door/directional/east{ id = "XenoPens"; name = "Xenobiology Shutters"; req_access = list("xenobiology") }`.
- Dept entry is a TRUE cycling airlock, 3 tiles: exterior and interior doors are each
  `/obj/machinery/door/airlock/research{ autoclose = 0; frequency = 1449; id_tag = "xeno_airlock_exterior" }`
  (+ `/obj/effect/mapping_helpers/airlock/locked`, firedoor, access helper
  `/obj/effect/mapping_helpers/airlock/access/all/science/xenobio`), driven by
  `/obj/machinery/door_buttons/airlock_controller{ idExterior = "xeno_airlock_exterior"; idInterior = "xeno_airlock_interior"; idSelf = "xeno_airlock_control"; pixel_x = -25; pixel_y = -25 }`
  plus one `/obj/machinery/door_buttons/access_button{ idDoor = ...; idSelf = "xeno_airlock_control"; pixel_y = -24 }` per side.
- Decon fixtures at the entry: `/obj/machinery/shower/directional/south`, `/obj/structure/sink/directional/west`,
  `/obj/item/soap`, `/obj/structure/closet/l3closet/scientist` x2. Airlock tiles carry
  `/obj/effect/turf_decal/tile/purple/fourcorners` as the threshold marker.
- Backstage gap between pen backs and maint is sealed by `/obj/machinery/power/shieldwallgen/xenobiologyaccess`
  + cable + `/obj/effect/turf_decal/stripes/box` (pass-through for keyed personnel only).

## Kill room (euthanasia chamber) recipe
Center 3x3-ish, floor `/turf/open/floor/circuit/telecomms` (visually alien = "not a habitable room").
- Two `/obj/machinery/atmospherics/components/unary/passive_vent{ dir = 4; name = "killroom vent" }`
  (one dir 1, one dir 4) linked by `/obj/machinery/atmospherics/pipe/smart/manifold4w/cyan/visible`
  to an external `/obj/machinery/atmospherics/components/unary/passive_vent/layer2{ dir = 4 }` on
  `/obj/structure/lattice` in space — passive vacuum drain, no powered pump to sabotage.
- Chiller: `/obj/machinery/atmospherics/components/unary/thermomachine/freezer/on{ dir = 8; initialize_directions = 4; name = "euthanization chamber freezer" }`
  boxed by two directional window spawners; `/obj/structure/sign/warning/cold_temp` on adjacent window tile.
- Door: `/obj/machinery/door/airlock/research{ glass = 1; name = "Slime Euthanization Chamber"; opacity = 0 }`
  + `/obj/structure/plasticflaps/kitchen` (mobs/bots pass, atmos mostly stays).
- Own camera ("Euthanasia Chamber").

## Max-security test chamber recipe
Floor `/turf/open/floor/engine/xenobio`, sealed by window band + `poddoor/preopen{ id = "Xenolab"; name = "Test Chamber Blast Door" }`.
- Ignition: `/obj/machinery/sparker/directional/north{ id = "Xenobio" }` inside; operator tile has
  `/obj/machinery/button/ignition{ id = "Xenobio"; pixel_x = -4; pixel_y = -3 }` +
  `/obj/machinery/button/door/directional/north{ id = "Xenolab"; ...; req_access = list("xenobiology") }`
  on `/obj/structure/table/reinforced/plastitaniumglass` (fireproof glass table!) +
  `/obj/machinery/computer/security/telescreen/test_chamber/directional/north` — watch, gas, and ignite without line of sight.
- Gas feed: `/obj/machinery/atmospherics/components/unary/portables_connector/visible` +
  `/obj/machinery/portable_atmospherics/canister` + `/obj/effect/turf_decal/box` (canister parking box),
  through `/obj/machinery/atmospherics/components/binary/pump` tiles into
  `/obj/machinery/atmospherics/pipe/smart/manifold4w/general/visible` runs that pass UNDER the blast
  door tile and end at `/obj/machinery/atmospherics/components/unary/outlet_injector/on{ dir = 8 }` inside.
- `/obj/structure/sign/warning/gas_mask/directional/east` at the canister nook; windoor
  `name = "Maximum Security Test Chamber"` for physical entry.

## Cytology wet-lab recipe
- Two-tone floor: general lab on `/turf/open/floor/iron/white`, the wet work zone on
  `/turf/open/floor/iron/dark/textured_large` with `/obj/machinery/vatgrower` rows; zone edge marked
  by stripes/line and half-height directional windows (`window/reinforced/spawner/directional/south`).
- Specimen pen: `/turf/open/floor/engine` bordered INSIDE by `/obj/effect/turf_decal/stripes/red/line`
  (dirs 1/4/8/10/5/6/9 tracing the perimeter — red stripes = live-specimen danger, vs yellow-black
  elsewhere); windoor `name = "Cytology Pen"; req_access = list("research")`; hatch
  `/obj/machinery/door/airlock/hatch{ name = "Secure Pen" }` with dark visible manifold to an
  `/obj/machinery/atmospherics/components/unary/outlet_injector` marked `/obj/effect/turf_decal/box/red`;
  `/obj/effect/turf_decal/caution/stand_clear/red{ dir = 1 }` outside the door; own camera.
- Bench kit (glass tables + pixel-offset clutter): `/obj/structure/microscope`, `/obj/item/biopsy_tool`,
  `/obj/item/book/manual/wiki/cytology`, `/obj/item/storage/box/petridish` x2 (offset ±5px),
  `/obj/item/storage/box/monkeycubes` x2, beakers, `/obj/machinery/reagentgrinder{ pixel_y = 8 }`,
  `/obj/machinery/smartfridge/petri/preloaded`, `/obj/machinery/vending/cytopro`,
  `/obj/structure/closet/secure_closet/cytology`, CO2 canister on connector with
  `/obj/effect/turf_decal/stripes/red/box`. Soil: `/obj/machinery/hydroponics/soil` on `/turf/open/floor/grass`.

## Decal + signage language (hazard grammar)
- `stripes/line{dir=N}` hug the wall side of white-floor tiles; `stripes/corner` at convex turns;
  full ring around any door gap or machine alcove. Yellow = generic caution, `stripes/red/*` = specimen.
- `delivery` under every through-wall transfer tile (windoor/blast/pump tiles); `bot` / `bot_white`
  under parked machines; `box` under canisters; `caution/stand_clear/red` before auto-doors.
- Department color: `trimline/purple/filled/line` along service walls, `tile/purple/half/contrasted{dir=8}`
  on wall-adjacent work tiles, `tile/purple/fourcorners` on thresholds, `siding/purple` tracing cyto desks.
- Wall signs live on the wall/window TILE: `/obj/structure/sign/warning/biohazard` on every wall facing
  a public corridor (both `/turf/closed/wall` and `r_wall` variants), `secure_area`, `electric_shock`
  (window tiles with cable), `cold_temp`, `gas_mask/directional/east`, `vacuum/external/directional/south`
  (external airlock), plus `/obj/structure/sign/xenobio_guide/directional/north` (how-to poster).

## Wall gear + lighting + infrastructure
- One directional wall item per tile: `power/apc/auto_name/directional/*` (1 per area),
  `airalarm/directional/*`, `firealarm/directional/*`, `light_switch/directional/*` (near doors),
  `item/radio/intercom/directional/*`, `status_display/ai/directional/*`, `vending/wallmed/directional/north`,
  `requests_console/directional/east{ department = "Xenobiology" }`, `newscaster/directional/south`,
  `structure/extinguisher_cabinet/directional/west`.
- Lighting tiers: `light/directional/*` in work rooms, `light/cold/directional/*` in xenobio corridor
  (clinical tint), `light/small/directional/*` in pens/maint, `light/floor` on corridor centerlines.
- Under-floor per corridor tile: `/obj/structure/cable` +
  `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4` +
  `/obj/machinery/atmospherics/pipe/smart/manifold4w/scrubbers/hidden/layer2` (+ disposalpipe/segment).
  Room air: `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4` and
  `/obj/machinery/atmospherics/components/unary/vent_scrubber/on/layer2` — NONE inside pens (pens are
  atmos-dead engine floor on purpose). `/obj/machinery/holopad` at lab center;
  emergency closets (`closet/emcloset`, `closet/firecloset`) in maint; watertank + extinguishers x2
  in a glass kiosk inside the lab.

## Minimal viable pen (small ship room, ~4x3 footprint incl. wall)
Pen cell 2x2 engine floor + 1-wide operator strip. Tiles:
1. Pen floor x4: `/turf/open/floor/engine` in your area. One gets
   `/obj/machinery/light/small/directional/north`; one gets
   `/obj/machinery/camera{ c_tag = "Ship - Specimen Pen"; dir = 9; network = list("ss13") }`; one gets the mob.
2. Corridor-facing side, 2 tiles: `/obj/effect/spawner/structure/window/reinforced` +
   `/obj/machinery/door/poddoor/preopen{ id = "shippen1"; name = "Specimen Pen Blast Door" }` on engine floor
   (add cable + electric_shock sign on one if you want it hot).
3. Entry pair (replaces one window tile + the tile outside it):
   inner: `/obj/machinery/door/window/right/directional/east{ name = "Specimen Pen"; req_access = list("science") }` on engine;
   outer: delivery decal + `poddoor/preopen{ id = "shippen1" }` +
   `/obj/machinery/door/window/left/directional/east{ name = "Specimen Pen"; req_access = list("science") }` on iron.
4. Operator tile beside the entry: `/obj/structure/table` +
   `/obj/machinery/button/door{ id = "shippen1"; name = "Specimen Pen Blast Doors"; pixel_y = 4; req_access = list("science") }`
   + `/obj/structure/window/reinforced/spawner/directional/north` (+ west) boxing it.
5. Dress the outside: stripes/line ring on the corridor tiles, biohazard sign on an adjacent wall.
Skip: dept cycling airlock, kill room, camera console (station-scale luxuries). Keep: blast-door-over-
window, windoor interlock, button kiosk, camera, delivery decal. That is the irreducible containment kit.

## Transferable rules
1. Hazard rooms use `/turf/open/floor/engine` (blast/fire proof) and get NO vents — isolation is atmos too.
2. Blast doors layer on window/door tiles and share an `id` with a button the occupant cannot reach.
3. Two same-facing windoors in series = personnel interlock; opposing left/right hinge variants.
4. Anything operated near a specimen goes behind directional window spawners on the operator's own tile.
5. Every containment cell gets a camera; remote-ops consoles are worthless without them.
6. Decals are grammar, not paint: stripes = edge, red = specimen, delivery = transfer, box = parking.
7. Signs mount on the wall tile itself; one directional wall machine per tile face.

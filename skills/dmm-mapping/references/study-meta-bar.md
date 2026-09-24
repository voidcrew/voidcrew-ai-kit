# Design study: MetaStation bar / kitchen / lounge service cluster

Source: MetaStation service block (25×23 study cut). Areas: `/area/station/commons/lounge`,
`/area/station/service/bar`, `bar/backroom`, `service/kitchen`, `kitchen/coldroom`, ringed by
primary corridors (N and W), a 2-wide service hallway (S), theater (E), maintenance (SE).
All typepaths below are verbatim from the dmm.

## Layout skeleton (measured)

- **Lounge (public seating):** 15×8 open hall (huge relative to staff space). Two corridor-facing
  walls are window runs: `/obj/effect/spawner/structure/window` on `/turf/open/floor/plating`,
  alternating 2 windows / 1 wall segment. Double glass public doors on BOTH corridor sides
  (2-wide pairs), placed near the room corners, not centered.
- **Counter line:** one continuous 15-tile east-west line of `/obj/structure/table/reinforced`
  splits public from staff: bar counter (6 tiles) → `/obj/machinery/smartfridge/drinks` plugging
  the gap as a machine-wall → public kitchen door → kitchen counter (7 tiles, all shuttered).
- **Bar staff pocket:** 6×4 behind the bar counter. **Backroom:** 6×2 behind that.
- **Kitchen:** ~6×5 plus an east arm, L-wrapped around the **coldroom** (~4×5) in the corner.
- **Service hallway:** 2 wide, runs behind all back-of-house rooms; every staff room has a door
  or service window onto it. Public never needs to enter it.
- Traffic logic: customers touch only lounge + counter fronts; staff loop is
  corridor → backroom/kitchen → behind counter, with airlock access helpers
  (`/obj/effect/mapping_helpers/airlock/access/all/service/bar`, `.../kitchen`).

## Room recipes

### Bar counter (the money pattern)
Three parallel 1-tile rows, all on `/turf/open/floor/iron`:

Row 1 — customer stools (north of counter), iron tile styled as bar apron:
```
/obj/structure/chair/stool/bar/directional/south
/obj/effect/turf_decal/siding/wood{dir = 1}        // wood field resumes to the north
/obj/effect/turf_decal/tile/bar/opposingcorners
```
Row 2 — the counter itself:
```
/obj/structure/table/reinforced
/obj/effect/turf_decal/tile/bar/opposingcorners
// one item per tile, e.g.:
/obj/structure/desk_bell{pixel_x = -11}            // at one end
/obj/effect/spawner/random/entertainment/lighter
/obj/item/holosign_creator/robot_seat/bar
/obj/item/clothing/head/hats/tophat                // one gag item
/obj/structure/displaycase/forsale/kitchen{pixel_y = 8}
```
End tiles of the counter get `/obj/effect/turf_decal/siding/wood/corner{dir=1}` / `{dir=4}` to
close the wood border. Bartender `/obj/effect/landmark/start/bartender` stands behind row 2.

Row 3 — back wall machine row (south wall, all facing north via `dir = 1`):
```
/obj/machinery/vending/boozeomat                                   // + portrait: /obj/structure/sign/picture_frame/portrait/bar{pixel_y = -28}
/obj/machinery/chem_master/condimaster{name = "HoochMaster Deluxe"} // + /obj/effect/turf_decal/bot under it
/obj/structure/table + /obj/machinery/chem_dispenser/drinks{dir = 1}
/obj/structure/table + /obj/machinery/chem_dispenser/drinks/beer{dir = 1}
/obj/structure/table + /obj/machinery/reagentgrinder{pixel_y = 4} + /obj/item/reagent_containers/cup/glass/shaker{pixel_x = -6}
/obj/structure/table + /obj/item/book/manual/wiki/barman_recipes{pixel_x = -4; pixel_y = 7}
/obj/machinery/disposal/bin + /obj/structure/disposalpipe/trunk{dir = 4} + /obj/effect/turf_decal/bot
```
Free-floor extras in the pocket: `/obj/machinery/holopad`, `mob punpun`, one
`/obj/item/rag` on a table (`/obj/effect/landmark/navigate_destination/bar` on that tile).

### Kitchen counter (shuttered service line)
Every kitchen counter tile stacks a full closable boundary:
```
/obj/structure/table/reinforced
/obj/machinery/door/firedoor
/obj/machinery/door/poddoor/shutters/preopen{dir = 1; id = "kitchen_counter"; name = "Kitchen Counter Shutters"}
/obj/effect/turf_decal/tile/bar/opposingcorners
// per-tile dressing: condiment pair, pie, desk bell, or a smartfridge instead of the table:
/obj/item/reagent_containers/condiment/peppermill{pixel_x = 3}
/obj/item/reagent_containers/condiment/saltshaker{pixel_x = -3}
```
`/obj/machinery/smartfridge/food` sits IN the counter line (machine as wall segment) with the
same shutter stack. Control: `/obj/machinery/button/door/directional/east{id = "kitchen_counter"; req_access = list("kitchen")}`
on a work-table tile just inside.

### Kitchen proper (`/turf/open/floor/iron/cafeteria`)
- Appliance rank behind the counter: `/obj/machinery/oven/range` ×2, `/obj/machinery/griddle` ×2
  on bare floor; `/obj/machinery/holopad` center; cook spawns (`/obj/effect/landmark/start/cook`) on
  open tiles between them.
- Perimeter work row (west/south walls), each tile = table + one tool + wall decal ring:
```
/obj/structure/table + /obj/machinery/microwave        (×2, adjacent tiles)
/obj/structure/table + /obj/item/kitchen/rollingpin
/obj/structure/table + /obj/item/food/dough            // raw-ingredient tables:
/obj/structure/table + /obj/effect/spawner/random/food_or_drink/cake_ingredients
/obj/structure/table + /obj/item/food/mint + /obj/item/reagent_containers/cup/beaker/large
/obj/structure/table + /obj/item/storage/bag/tray
/obj/structure/table + /obj/item/book/manual/chef_recipes{pixel_x = 2; pixel_y = 6}
/obj/structure/table + /obj/machinery/reagentgrinder{pixel_x = 6; pixel_y = 6} + /obj/item/reagent_containers/condiment/enzyme{pixel_x = -6; pixel_y = 5}
```
- Big blocks in corners: `/obj/machinery/vending/dinnerware`, `/obj/machinery/vending/wardrobe/chef_wardrobe`,
  `/obj/structure/closet/secure_closet/freezer/fridge`, `.../freezer/kitchen`,
  `/obj/machinery/smartfridge/drying`, `/obj/machinery/deepfryer`, `/obj/machinery/processor{pixel_y = 12}` on a table,
  `/obj/machinery/chem_master/condimaster{name = "CondiMaster Neo"}`, `/obj/structure/sink/directional/east`,
  `/obj/machinery/disposal/bin`, and a packaging rack:
  `/obj/structure/rack + /obj/item/hand_labeler + /obj/item/stack/package_wrap ×2 + /obj/item/holosign_creator/robot_seat/restaurant`.

### Coldroom (`/turf/open/floor/iron/kitchen_coldroom/freezerfloor`)
- Entry from kitchen: `/obj/machinery/door/airlock/freezer` + `/obj/structure/plasticflaps/kitchen`
  on the same tile (+ access helper).
- The chiller sits behind glass inside the room:
```
/obj/machinery/atmospherics/components/unary/thermomachine/freezer/on/coldroom
/obj/structure/window/reinforced/spawner/directional/south
/obj/effect/turf_decal/delivery
/obj/machinery/light_switch/directional/north
```
- Contents, one per tile: `/obj/structure/kitchenspike` ×2, `/obj/structure/closet/secure_closet/freezer/meat`,
  `/obj/structure/reagent_dispensers/cooking_oil`, `/obj/machinery/gibber`, `/obj/machinery/icecream_vat`,
  `/obj/machinery/food_cart`, `/obj/structure/sink/kitchen/directional/west` (+ pet:
  `/mob/living/basic/goat/pete`).
- A visible `/obj/machinery/atmospherics/pipe/heat_exchanging/simple` line snakes across the floor
  tiles (dir 4 runs, 9/10 corners, `junction` where it meets hidden pipe) — freezer rooms show
  their plumbing.
- Rear delivery port to maintenance: `/obj/machinery/door/window/left/directional/east{req_access = list("kitchen")}`,
  and outside it `/obj/structure/plasticflaps/opaque` + `/obj/machinery/navbeacon{codes_txt = "delivery;dir=8"; location = "Kitchen"}`
  + `/obj/effect/turf_decal/delivery`.

### Lounge seating
- Floors: `/turf/open/floor/wood` field with a `/turf/open/floor/wood/large` band (1 row) along the
  counter apron and stage — texture change marks "zones" without walls.
- Poker cluster (center): `/obj/structure/table/wood/poker` ×5-6 in two loose clumps, each table
  carrying ONE spawner: `/obj/effect/spawner/random/entertainment/gambling` (up to ×3 on the flagship
  table), `/deck`, `/cigarette`, or `/obj/item/storage/dice`. Stools
  (`/obj/structure/chair/stool/directional/north|south|east|west`) face the tables, 1-2 per table,
  never boxed-in symmetric.
- Wall-hugging drink rails: pairs of `/obj/structure/table/wood` with a prop each
  (`/obj/item/clothing/head/fedora`, `/obj/item/cigarette/pipe`) + stools facing the wall tables.
- Amusement strip on iron tiles (`tile/bar/opposingcorners`) along the window wall:
  `/obj/effect/spawner/random/vending/colavend`, `/obj/machinery/vending/coffee`,
  `/obj/machinery/vending/cigarette`, `/obj/machinery/computer/slot_machine{pixel_y = 2}` ×2,
  `/obj/effect/spawner/random/entertainment/arcade`. Public machines live on the public side; the
  iron strip visually docks them.
- Greebles: `/obj/item/kirbyplants/organic/plant10` and `/obj/item/kirbyplants/potty` at counter
  ends/dead corners, `/obj/effect/spawner/xmastree`, `/obj/machinery/holopad` +
  `/obj/effect/spawner/random/engineering/tracking_beacon`, `/obj/machinery/disposal/bin/tagger` +
  `/obj/effect/turf_decal/bot` near the entrance, `/obj/machinery/restaurant_portal/restaurant` and
  `/bar` against a wall. `/obj/effect/landmark/start/hangover` sprinkled on ~10 seats/stools.

### Bar backroom (6×2)
One tile = one function, walls do the storage:
```
/obj/structure/closet/secure_closet/bar                     // + light_switch north, small light west
/obj/structure/table/wood + /obj/item/gun/ballistic/shotgun/doublebarrel + package_wrap ×2   // + APC west + airalarm south
/obj/structure/closet + repair stock (glass 30, iron 30, cable_coil ×2, wrench, vending_refill)
/obj/structure/mirror/directional/north + /obj/structure/sink/directional/south  // grooming corner
/obj/structure/reagent_dispensers/beerkeg + poster
/obj/machinery/vending/wardrobe/bar_wardrobe + intercom east
/obj/structure/table/wood + /obj/item/storage/photo_album/bar  // + holopad tile beside
```
Doors: one to bar ("Bar", bar access), one to service hall ("Bar Storage"). Dirt decals on half the tiles.

## Decal language (~1 decal/tile — this is where the "lived-in" look comes from)

1. **Department two-tone corridor trim:** on corridor iron, every tile bordering the department
   stacks TWO quarter-tile decals: `/obj/effect/turf_decal/tile/neutral{dir = 4 or 8}` +
   `/obj/effect/turf_decal/tile/bar` (bar-brown). The pair runs the full corridor frontage —
   department color-coding readable at a glance. Other departments swap the second color:
   `tile/green{dir = 8}` + `tile/blue` at the hydroponics end, `tile/yellow{dir = 8}` down the
   engineering corridor, `trimline/green/filled/line` wayfinding toward botany.
2. **Bar checker:** every iron tile in bar/counter/amusement zones gets
   `/obj/effect/turf_decal/tile/bar/opposingcorners` — one decal, whole-zone identity.
3. **Wood edging:** wherever wood meets iron, the IRON tile carries
   `/obj/effect/turf_decal/siding/wood{dir = toward the wood}`; outer corners use
   `/obj/effect/turf_decal/siding/wood/corner{dir}`; inner corners double up two sidings on one
   tile (`{dir=8}` + `{dir=10}`) or use combined dirs (`{dir = 9}`, `{dir = 5}`). The stool row and
   counter both carry siding so the wood field reads as an inset rug.
4. **Kitchen work ring:** `/obj/effect/turf_decal/tile/bar{dir = 1}` + `tile/neutral{dir = 4/8}`
   along kitchen edge tiles, plus `/obj/effect/turf_decal/trimline/brown/warning{dir = 5/6/9/10}`
   tracing a corner-accurate warning border around the appliance perimeter, and
   `/obj/effect/turf_decal/bot` under each big machine (fryer, vendors, disposal, condimaster).
5. **Logistics decals:** `/obj/effect/turf_decal/delivery` under every service window/flap tile,
   `/obj/effect/turf_decal/loading_area` at the disposals outlet, `/obj/effect/turf_decal/box`
   around the techfab.
6. **Dirt:** `/obj/effect/decal/cleanable/dirt` on 30-50% of tiles in kitchen, backroom, service
   hall, maintenance and on door thresholds; only a handful at the lounge's wood edges; zero on
   carpet or the public center. Grime maps to staff traffic, not randomness. Maintenance adds
   `/obj/item/cigbutt{pixel_x = -6; pixel_y = -4}` and `/obj/effect/spawner/random/trash/garbage`.

## Wall dressing & signage rhythm

- Per room, exactly one each, on wall-adjacent floor tiles: APC
  (`/obj/machinery/power/apc/auto_name/directional/X` + `/obj/structure/cable` node),
  airalarm (`/obj/machinery/airalarm/directional/X`, with
  `/obj/effect/mapping_helpers/airalarm/tlv_kitchen` / `tlv_cold_room` in special rooms),
  firealarm, `/obj/item/radio/intercom/directional/X`, camera
  (`/obj/machinery/camera/directional/X{c_tag = "Bar - Counter"}` — naming scheme `Dept - Sub`).
  They spread across DIFFERENT walls; doubling on one tile happens only in cramped rooms
  (backroom: APC west + airalarm south on the same tile).
- Light switches sit just inside each room's door (`/obj/machinery/light_switch/directional/X`,
  sometimes `{pixel_x = -6}` to share a tile with a shutter button).
- Newscasters at social points (bar south wall, kitchen south wall, slot-machine tile, corridor);
  `/obj/machinery/requests_console/directional/south` + `/obj/effect/mapping_helpers/requests_console/supplies`
  one per department, on the machine row.
- Posters: `/obj/structure/sign/poster/random/directional/X` every 4-6 corridor tiles and 1-2 per
  staff room; `/obj/structure/sign/poster/contraband/random/...` only backstage/maintenance-side.
- Landmark signage: `/obj/machinery/barsign` embedded in the exterior wall beside the entrance;
  `/obj/machinery/status_display/evac` in a lounge wall; a corridor corner wall stacks three
  `/obj/structure/sign/directions/*` at `pixel_y = 8/0/-8`; flavor mounts
  (`/obj/structure/fish_mount/bar/directional/north`, `/obj/machinery/digital_clock/directional/south`,
  `/obj/machinery/computer/security/telescreen/entertainment/directional/X` facing seating).

## Lighting rhythm

- Corridors: `/obj/machinery/light/directional/X` on the outer wall every ~4 tiles, alternating with
  the poster/intercom slots.
- Lounge: NO wall tubes in the field — `/obj/machinery/light/floor` lamps spaced ~4-5 tiles apart
  among the tables (5 of them), often sharing a tile with siding decals. Cozy, decentralized.
- Work rooms (bar pocket, kitchen): 2-3 wall tubes on opposing walls (`light/directional/west` +
  `/east`, one `/south` over the machine row).
- Small/back rooms (backroom, coldroom, theater backstage): `/obj/machinery/light/small/directional/X`
  only, 1-2 per room, near doors/corners. Small room ⇒ small light.

## Structure patterns

- **Window+shutter service hatch** (kitchen→service hall, hydro→service hall), full stack on one tile:
```
/obj/structure/table/reinforced
/obj/machinery/door/window/left/directional/north{name = "Kitchen Window"; req_access = list("kitchen")}
/obj/machinery/door/firedoor
/obj/machinery/door/poddoor/shutters/preopen{id = "kitchen_service"; name = "Service Shutter"}
/obj/effect/turf_decal/delivery
/obj/item/paper + /obj/item/pen                    // order-taking props
```
  Button inside: `/obj/machinery/button/door/directional/south{id = "kitchen_service"; pixel_x = 6; req_access = list("kitchen")}`.
- **Public doors** are 2-wide `/obj/machinery/door/airlock/public/glass{name = "Bar"}` +
  `/obj/machinery/door/firedoor` pairs on the corridor sides; staff doors are 1-wide solid
  `/obj/machinery/door/airlock` with `/obj/effect/mapping_helpers/airlock/access/...` (+
  `/obj/effect/mapping_helpers/airlock/unres{dir}` where one-way public entry is wanted).
  Every area-boundary door also carries the disposal/pipe/cable stack passing under it.
- **Machines as wall segments:** smartfridges, vending machines and the freezer thermomachine plug
  gaps in counter/wall lines instead of standing in open floor.
- Proportions worth copying: public seating ≈ 2× total staff space; staff strips are 2 tiles deep
  (row of furniture + row of walkway); counter pockets 4-6 tiles deep max; corridors 2 wide.

## Infrastructure (ships need this; ruins can skip all but disposals props)

- Corridor tiles carry the full trunk stack, repeated tile after tile:
```
/obj/structure/cable
/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4
/obj/machinery/atmospherics/pipe/smart/manifold4w/scrubbers/hidden/layer2
/obj/structure/disposalpipe/segment{dir = 4}      // plus /junction, /junction/flip at tees
```
- Rooms branch off: every room gets ≥1 `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4{dir}`
  and ≥1 `.../vent_scrubber/on/layer2{dir}` near opposite walls; the pipe manifolds continue under
  furniture (stacks freely combine table + pipes + decals).
- Disposal bins: `/obj/machinery/disposal/bin` + `/obj/structure/disposalpipe/trunk{dir = toward corridor}`,
  merging into corridor junctions; `/obj/structure/disposalpipe/sorting/mail` +
  `/obj/effect/mapping_helpers/mail_sorting/service/theater` in maintenance;
  `/obj/structure/disposaloutlet{dir = 4; name = "Cargo Deliveries"}` at the service hall dock.
- Kitchen/bar plumbing: `/obj/machinery/duct` runs from the service hall through the kitchen under
  the machines.
- One APC per area with a cable node under it; `/obj/machinery/navbeacon` patrol chain down the
  main corridors, delivery navbeacons at plasticflap ports.

## Top transferable rules

1. Split public/staff with one continuous reinforced-table counter line; embed machines and
   shuttered hatches in it rather than adding walls.
2. Zone floors by material + one signature decal (`tile/bar/opposingcorners` iron vs wood field)
   and always seal the boundary with `siding/wood` on the harder floor.
3. Every table carries exactly one prop (with small pixel offsets); every big machine sits on a
   `bot`/`delivery` decal; dirt goes where staff walk.
4. One APC + airalarm + firealarm + intercom + camera + light switch per room, on different walls.
5. Public rooms glow from floor lamps; work rooms from wall tubes; closets from small lights.

# Study: MetaStation Science Wing (42x39 crop)

Region: sci lobby + checkpoint, research hall, R&D lab, robotics + mechbay, genetics,
exp lab, server room, RD office, ordnance (office/storage/mixlab/testlab/freezer/burn).
All typepaths below verified literal from the .dmm.

## The purple/white science decal language

- Corridor base: `/turf/open/floor/iron/white` (area `/area/station/science/research`).
  Work rooms split: white iron (clean labs), plain `/turf/open/floor/iron` (workshop/office
  zones), `/turf/open/floor/iron/dark` (industrial: genetics, ordnance testlab, server,
  robotics back lane, RD desk zone).
- Wall-hug trim: `/obj/effect/turf_decal/siding/purple{dir=N}` on the floor tile adjacent to
  a wall, dir pointing AT the wall (dir=1 north wall, dir=8 west...). Corners use
  `/obj/effect/turf_decal/siding/purple/corner{dir}`; diagonal dirs (5,6,9,10) for L-bends.
  This runs continuously down both sides of every science corridor.
- Inner accent line (wide halls only): `/obj/effect/turf_decal/trimline/purple/line{dir}` +
  `/obj/effect/turf_decal/trimline/purple/corner{dir}` one tile inside the siding, so a wide
  hall reads siding | trimline | open floor. Filled variants
  (`trimline/purple/filled/line`, `/filled/warning`, `/filled/corner`) mark work aprons and
  hazard edges inside rooms (exp lab ring, RD workstation row, R&D office zone).
- Cross-department color coding on the same grammar: `trimline/blue/*` toward server,
  `trimline/red/filled/*` toward security checkpoint, `trimline/brown/warning` (doubled on
  one tile) at the cargo delivery outlet. Checkpoint floor is
  `/obj/effect/turf_decal/tile/red/opposingcorners` allover + `siding/red` edges.
- Doorway tile: EVERY departmental airlock stands on
  `/obj/effect/turf_decal/tile/purple/fourcorners` (red/fourcorners for the sec door).
- Dark-floor rooms: near-every tile gets `/obj/effect/turf_decal/tile/neutral/fourcorners`;
  the RD office desk zone uses `tile/neutral/opposingcorners{dir=1}` instead — a subtle
  checker that separates "command" from "industrial".
- Break/lounge tiles: plain iron + `/obj/effect/turf_decal/tile/purple/opposingcorners`.
- Lobby transition: `/turf/open/floor/iron/white/side{dir}` band where lobby meets hallway,
  plus `tile/purple/half/contrasted{dir}` along lobby walls and
  `tile/purple/anticorner/contrasted{dir}` at inner corners.
- Threshold grammar (hall-to-hall, no airlock): `/obj/machinery/door/firedoor` + paired
  perpendicular `/obj/effect/turf_decal/stripes/white/line{dir=8}` + `{dir=4}` (or 1+none)
  on an `iron/dark` + neutral/fourcorners tile — a dark "gasket" strip one tile wide.
- Machine/hazard boxes: `turf_decal/bot` under gear tables, `turf_decal/delivery` under
  disposal bins/mechfabs/shutter lines, `turf_decal/box` and `box/red` framing gas
  connector ports, `turf_decal/loading_area{dir=4}` (and `/white`) for the robotics
  delivery lane.

## Service-counter recipe (used 4x: R&D, robotics x2, genetics)

One tile: `/obj/structure/table/reinforced` + `/obj/machinery/door/firedoor` +
`/obj/machinery/door/poddoor/shutters/preopen{dir=8; id="rndlab2"; name=...}` +
`/obj/machinery/door/window/left/directional/east{name="Research Lab Desk"; req_access=list("science")}` +
`/obj/item/folder{pixel_x=-6}` + `/obj/item/pen{pixel_x=-7}` +
`/obj/structure/desk_bell{pixel_x=6}` + `tile/purple/fourcorners`.
Flanking window tiles repeat the same poddoor id over `/obj/effect/spawner/structure/window`
(or `/reinforced`) on plating, with `/obj/machinery/button/door/directional/east{id; name;
pixel_y=6/-6; req_access=list("science")}` stacked in pairs inside.

## R&D lab

- Machine row on a dark side-strip: `/obj/machinery/rnd/production/protolathe/department/science`,
  `/obj/machinery/rnd/production/circuit_imprinter/department/science`,
  `/obj/machinery/rnd/destructive_analyzer`, `/obj/machinery/computer/rdconsole` — each on
  `/turf/open/floor/iron/dark` with white `/obj/effect/turf_decal/siding{dir=1}`; the strip
  is edged with `/turf/open/floor/iron/dark/side{dir=4|8}` + `stripes/line{dir}` tiles.
- Parts tables (plain iron + `siding{dir}` + `trimline/purple/filled/warning` apron):
  stock_parts spreads (`/obj/item/stock_parts/matter_bin` x2, `micro_laser`, `servo` x2,
  `capacitor`, `scanning_module{pixel_x=3;pixel_y=3}`), `/obj/item/stack/cable_coil` x2,
  `/obj/item/multitool`, `/obj/item/flatpack{board=/obj/item/circuitboard/machine/flatpacker}`,
  sheets (`/obj/item/stack/sheet/iron/fifty`, `glass/fifty`), `/obj/machinery/cell_charger` +
  `/obj/item/stock_parts/power_store/cell/high`, `/obj/item/disk/tech_disk{pixel_x=-6/6}` x3,
  beaker/dropper chem tile, clipboard + `/obj/item/toy/figure/scientist`.
- Delivery nook: `/obj/machinery/door/window/right/directional/east{name="Research Delivery";
  req_access=list("science")}` beside disposal `/obj/machinery/disposal/bin/tagger` on
  `delivery` decal + `/obj/structure/disposalpipe/trunk`.

## Robotics lab + mechbay

- Surgery corner (white floor, sep. by `/obj/structure/window/spawner/directional/west|north`):
  `/obj/structure/table/optable` + `/obj/machinery/computer/operating{dir=8}` adjacent,
  `/obj/machinery/light/cold/directional/east`, `tile/purple/half/contrasted{dir=4}`.
  Supply tables one per tile: (drapes+cautery), (`/obj/item/circular_saw` +
  `/obj/item/scalpel{pixel_y=16}`), (retractor + `hemostat{pixel_x=-10}`), (latex gloves x2 +
  surgical masks x2 + cleaner spray), 3x `/obj/item/mmi` on one table; rack with gloves box,
  bodybags, healthanalyzer, anesthetic tank, `/obj/item/clothing/mask/breath/muzzle`.
  Air alarm gets `/obj/effect/mapping_helpers/airalarm/surgery`.
- Assembly side (plain iron): 2x `/obj/machinery/mecha_part_fabricator{drop_direction=4}`
  each on `delivery` + `stripes/line{dir=4}` so mechs drop into the aisle. Flash table:
  `/obj/structure/table/reinforced` + `bot` + `/obj/item/bodypart/arm/right/robot{pixel_x=3}`
  + `left/robot{pixel_x=-3}` + 5x `/obj/item/assembly/flash/handheld{pixel_x=6;pixel_y=13}`
  + `/obj/machinery/ecto_sniffer{pixel_x=-6;pixel_y=6}`. Also: `/obj/item/robot_suit` on
  `bot` decal, mecha circuit table (ripley main+peripherals boards + sheets), toolbox rack
  (`/obj/item/storage/toolbox/mechanical{pixel_x=-3;pixel_y=3}` + electrical + multitool +
  welding head/glasses + `/obj/item/toy/crayon/spraycan/roboticist`),
  `/obj/structure/fireaxecabinet/mechremoval/directional/east` over a plasteel table,
  `/obj/structure/closet/crate/mod`.
- Dark delivery lane through the room: iron/dark + neutral/fourcorners + disposal pipes +
  `loading_area{dir=4}` tiles; mail sorter `/obj/structure/disposalpipe/sorting/mail{dir=8}`
  + `/obj/effect/mapping_helpers/mail_sorting/science/robotics`.
- Mechbay (own room, `/area/station/science/robotics/mechbay`): inner pad of
  `/turf/open/floor/circuit/green` (holopad + roboticist landmark on it), iron perimeter
  separated by `stripes/line{dir=1}`. Wall row: 2x `/obj/machinery/mech_bay_recharge_port{dir=8}`
  on PLATING against the wall, `/obj/machinery/computer/mech_bay_power_console{dir=8}` beside
  each. `/obj/machinery/mechpad` on the pad + `/obj/machinery/computer/mechpad{dir=8}`; 2x
  `/obj/machinery/recharge_station`; `/obj/structure/reagent_dispensers/fueltank`.
  Exit: 3-wide `/obj/machinery/door/poddoor/shutters{dir=1; id="mechbay"}` over `delivery`
  decals, buttons inside and outside (`/obj/machinery/button/door/directional/north{id="mechbay";
  req_access=list("robotics")}`).
- Privacy: tinted spawners `/obj/effect/spawner/structure/window/reinforced/tinted` +
  `poddoor/shutters/preopen{id="roboticsprivacy"|"roboticsprivacy2"}` + paired buttons.

## Server room (cold room + racks)

- Shell: `/turf/closed/wall/r_wall`; door `/obj/machinery/door/airlock/command{name="Research
  Division Server Room"}` + firedoor + rd access + purple fourcorners; inner rack cell behind
  `/obj/machinery/door/airlock/command/glass{name="Server Access"}` +
  `/obj/structure/plasticflaps/kitchen`.
- Racks: `/obj/machinery/rnd/server` (and one `/obj/machinery/rnd/server/master`) on
  `/turf/open/floor/circuit/telecomms/server`, each with
  `/obj/machinery/atmospherics/pipe/smart/manifold4w/general/hidden` beneath (dedicated gas
  loop). Vent tiles: `/obj/machinery/atmospherics/components/unary/passive_vent{dir=1;
  name="server vent"}` on the same telecomms floor.
- Cooling: `/obj/machinery/atmospherics/components/unary/thermomachine/freezer/on{dir=1}`.
- Aisle: `/turf/open/floor/iron/dark/telecomms` + `siding/blue{dir=4}`+`{dir=8}` pairs +
  neutral/fourcorners = blue-striped cold aisle. Rest of room iron/dark + fourcorners,
  `/obj/machinery/computer/rdservercontrol{dir=4}`, APC, table w/ clipboard+wrench,
  kirbyplant, `light/small/directional`, camera. RD-office window side reuses the
  `id="rdoffice"` poddoor over reinforced window spawners.

## Ordnance hazard grammar

- Boundary rule: every door in/out of ordnance = `/obj/machinery/door/airlock/research{name=
  "Ordnance Lab"}` + `/obj/machinery/door/firedoor/heavy` (plain firedoors elsewhere).
  Interior gas-side doors are `/glass` variants with `/obj/effect/mapping_helpers/airlock/locked`.
- Warning strips: full-width tiles of `stripes/line{dir=1}` + `stripes/line` (both edges of
  one tile) at each heavy-firedoor threshold; `stripes/corner` pairs to turn them.
- Shutters: `poddoor/shutters/preopen{dir=1; id="rdordnance"; name="Ordnance Lab Shutters"}`
  over reinforced window spawners + heavy firedoor on the same tile; RD holds the button.
- Storage canister park: canisters each on an `iron/dark` border tile with `siding/purple`
  facing the white walkway: `/obj/machinery/portable_atmospherics/canister/plasma|nitrogen|
  carbon_dioxide|nitrous_oxide`, `/obj/machinery/atmospherics/components/tank` (+`/oxygen{dir=4}`),
  portable `pump`, `scrubber`, `pipe_scrubber`, `pump/lil_pump`.
- Visible pipe = danger color-code: `pipe/smart/simple/yellow/visible` mix loop in storage,
  `simple/purple/visible` + `manifold/purple/visible` burn feed, `simple/dark/visible` waste,
  `/obj/machinery/meter` on manifolds, `/obj/machinery/atmospherics/components/binary/valve/
  digital` on stripes tiles, `components/trinary/mixer{dir=4}` on `delivery` decal.
- Connector ports: `/obj/machinery/atmospherics/components/unary/portables_connector/visible
  {dir}` + `turf_decal/box/red` (or `box`) + optionally a parked
  `/obj/machinery/portable_atmospherics/canister`.
- Test lab benches (iron/dark + fourcorners, `bot`/`delivery` boxes under tables): 5x
  `/obj/item/transfer_valve{pixel_x=±5}`, 4x `/obj/item/assembly/timer`, 4x `assembly/
  prox_sensor`, 4x `assembly/signaler` (all pixel-scattered), `/obj/item/computer_disk` x2,
  3x `/obj/item/raw_anomaly_core/random`, `/obj/item/binoculars` at the range window,
  `/obj/machinery/doppler_array` on `bot`, `/obj/machinery/research/anomaly_refinery`,
  `/obj/machinery/atmospherics/components/binary/tank_compressor{dir=8}`,
  `/obj/structure/tank_dispenser`, target/closet corner behind reinforced window spawners.
- Mass driver launch lane: `/obj/machinery/mass_driver/ordnance` on plating,
  `/obj/machinery/door/window/left/directional/west{name="Mass Driver Door";
  req_access=list("ordnance")}`, control `/obj/machinery/computer/pod/old/
  mass_driver_controller/ordnancedriver{pixel_y=-24}` under a table.
- Burn chamber: r_wall + `/turf/open/floor/engine`;
  `/obj/machinery/door/airlock/research/glass/incinerator/ordmix_interior` + `airlock/locked`
  helper + `/obj/machinery/airlock_controller/incinerator_ordmix{pixel_x=-24}` +
  `/obj/machinery/button/ignition/incinerator/ordmix{pixel_x=24;pixel_y=-6}` +
  `/obj/machinery/button/door/incinerator_vent_ordmix{pixel_x=24;pixel_y=8}` all on the door tile.
- Freezer chamber: `/turf/open/floor/iron/dark/airless` + `pipe/heat_exchanging/simple/layer2`
  loops, `/obj/machinery/air_sensor/ordnance_freezer_chamber`, monitored
  `outlet_injector/monitored/ordnance_freezer_chamber_input{dir=4}`; access via
  `door/window/left|right/directional/east{name="Ordnance Freezer Chamber Access"}`.
  Air alarms controlling chambers carry `/obj/effect/mapping_helpers/airalarm/
  mixingchamber_access` + `/airalarm/link{chamber_id="ordnanceburn"|"ordnancefreezer"}` +
  `/airalarm/tlv_no_checks`.
- Flavor: `/obj/structure/sign/warning/test_chamber/directional/south`, posters
  `official/wtf_is_co2` and `official/moth_piping`,
  `/obj/machinery/computer/security/telescreen/ordnance/directional/*` in the test lab.

## Genetics

iron/dark + fourcorners. Work unit repeats 3x: `/obj/machinery/dna_scannernew` (siding/purple
tile) + facing `/obj/machinery/computer/dna_console{dir=8|4}` + `/obj/structure/chair/office/
light{dir}` between. Monkey pen: grass tiles walled by `/obj/structure/window/reinforced/
spawner/directional/*` + `/obj/machinery/door/window/left/directional/north{name="Monkey Pen";
req_access=list("genetics")}`, stocked with `/mob/living/carbon/human/species/monkey`.
Extras: `/obj/machinery/dna_infuser` + `/obj/item/infuser_book`,
`/obj/machinery/vending/wardrobe/gene_wardrobe`, supply tables (monkeycube boxes pixel-stacked,
gloves, bodybags+disks+latex, `/obj/item/storage/pill_bottle/mutadone{pixel_x=-9}` +
`/obj/item/flesh_shears{pixel_x=15}`), shutter ids "rdgene"/"rdgene2" with paired buttons.

## RD office (head-of-staff dressing)

- Floor zoning inside one room: iron entry (suit gear on `stripes/line{dir=5|6}` tiles),
  iron/dark + `tile/neutral/opposingcorners{dir=1}` desk zone with white `siding{dir=4}`
  desk-edge decals, iron/white + `trimline/purple/filled/line{dir}` workstation row, and an
  engine-floor observation cage (reinforced window spawners +
  `/obj/machinery/door/window/brigdoor/left/directional/north{name="Research Director
  Observation"; req_access=list("rd")}` + `/obj/structure/displaycase/labcage`).
- Gear: `/obj/machinery/suit_storage_unit/rd`, `/obj/structure/closet/secure_closet/
  research_director`, `/obj/machinery/computer/rdconsole{dir=8}`, `/obj/machinery/computer/
  mecha{dir=8}` + telescreen/rd, `/obj/machinery/modular_computer/preset/research{dir=8}`,
  `preset/id{dir=4}`, `/obj/machinery/computer/robotics{dir=4}`, `/obj/machinery/pdapainter/
  research`, RD fax, `/obj/structure/filingcabinet/chestdrawer`, desk set (paper_bin + pen +
  `taperecorder{pixel_x=6;pixel_y=10}`), trophy table (`/obj/item/stamp/head/rd` +
  `/obj/item/toy/figure/rd{pixel_y=10}`), dead plant
  `/obj/item/kirbyplants/random/dead/research_director`, ordnance disk table.
- Command wall: `/obj/machinery/keycard_auth/wall_mounted/directional/north{pixel_x=-5}` +
  `/obj/machinery/button/door/directional/north{id="xeno_blastdoor"; pixel_x=8;
  req_access=list("rd")}`; second cluster of 3 buttons (ids "rdrnd", "rdordnance", "rdoffice";
  pixel_x=±6 / pixel_y=34). All windows carry `poddoor/preopen{id="rdoffice"}`.
- Chairs: `/obj/structure/chair/office{dir=4}` at desk, `chair/office/light{dir=8}` + holopad
  at workstation; `/obj/effect/landmark/start/research_director` on a desk-zone tile.

## Lobby + checkpoint

- Lobby: iron/white; open thresholds are firedoor-only tiles on `iron/white/side{dir=4}`
  with `/obj/machinery/door/airlock/public/glass{name="Aft Primary Hallway"}` at the two
  public ends. Furniture against walls: `/obj/machinery/destructive_scanner` (public prints),
  `/obj/machinery/vending/modularpc`, glass tables (flash+signaler+timer+glass sheet;
  cell_charger+coil+igniter+cell; paper_bin + `/obj/item/pai_card`), disposal bin, holopad
  mid-floor. Cargo drop: `/obj/structure/disposaloutlet{dir=4; name="Cargo Deliveries"}` +
  trunk + doubled `trimline/brown/warning{dir=10|6}`.
- MULE gate: `/obj/structure/plasticflaps/opaque` + `delivery` decal +
  `/obj/machinery/door/window/left/directional/north{name="MuleBot Access";
  req_access=list("shipping")}` + `/obj/machinery/navbeacon{codes_txt="delivery;dir=4";
  location="Research"}`.
- Checkpoint (`/area/station/security/checkpoint/science`): red opposingcorners floor,
  `/obj/machinery/door/airlock/security/glass` + `tile/red/fourcorners`; desk band iron/dark:
  `/obj/machinery/computer/security{dir=8}` + `/obj/structure/reagent_dispensers/wall/
  peppertank/directional/east`, `computer/records/security{dir=8}`, `computer/mecha{dir=8}`
  (mech watch), `/obj/machinery/recharger` on reinforced table,
  `/obj/structure/closet/secure_closet/security/science`, spare RD-shutter button, radio +
  space law book on tables, chairs + `/obj/effect/landmark/start/depsec/science`.
- Entry scrub belt: `/turf/open/floor/iron/checker` strip of `/obj/machinery/shower/
  directional/west` tiles + `siding/thinplating/dark{dir=9|10|8}` + `stripes/line{dir=9|10}`,
  ending in `/obj/structure/closet/firecloset` + `/obj/structure/closet/emcloset` on
  `delivery` tiles.

## Wall gear rhythm, lighting, infrastructure

- Room kit (nearly every room): APC `/obj/machinery/power/apc/auto_name/directional/X` (+cable),
  `/obj/machinery/airalarm/directional/X`, `/obj/machinery/firealarm/directional/X`,
  `/obj/machinery/camera/directional/X{c_tag="Science ..."; network=list("ss13","rd")}`,
  `/obj/item/radio/intercom/directional/X`, `/obj/machinery/light_switch/directional/X` near
  the door. Spread on DIFFERENT walls, one item per wall tile; pixel_x/pixel_y offsets only
  when two share a tile (e.g. light_switch `pixel_x=9` beside a camera).
- Second ring (corridors): `/obj/machinery/newscaster/directional/X`,
  `/obj/machinery/status_display/evac/directional/X`, `/obj/structure/extinguisher_cabinet/
  directional/X`, `/obj/machinery/vending/wallmed/directional/south`, posters, and
  `/obj/machinery/requests_console/directional/X{department; name}` + its
  `mapping_helpers/requests_console/*` stack in each work room.
- Lighting: `light/directional/X` in big rooms ~every 4-5 tiles on opposing walls;
  `light/small/directional/X` in closets/small rooms; `light/small/dim/directional/X` in
  maint; `light/cold/directional/east` over surgery.
- Signs in walls: `/obj/structure/sign/departments/science`, `sign/warning/biohazard`,
  `sign/warning/secure_area`, and stacked `sign/directions/medical{dir=8;pixel_y=8}` +
  `sign/directions/evac` + `sign/directions/science{dir=4;pixel_y=-8}` on one wall tile.
- Under-floor: main corridors carry `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/
  hidden/layer4` + `manifold4w/scrubbers/hidden/layer2` + `/obj/structure/cable` +
  `/obj/structure/disposalpipe/segment{dir}` on almost every tile. Rooms breathe via one
  `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4{dir}` + one
  `vent_scrubber/on/layer2{dir}` each. Holopad + `/obj/effect/landmark/event_spawn` at room
  centers; `/obj/effect/landmark/start/<job>` sprinkled on plain work tiles.
- Airlock stack: airlock + `/obj/machinery/door/firedoor` + `/obj/effect/mapping_helpers/
  airlock/access/all/science/<dept>` (or `access/any/science/maintenance` on maint doors +
  `airlock/unres{dir}`), `cyclelink_helper_multi{cycle_id}` for airlock pairs,
  `/obj/effect/landmark/navigate_destination` on major doors.
- Windows: `/obj/effect/spawner/structure/window` (interior) or `/reinforced` (secure) or
  `/reinforced/tinted` (privacy) on `/turf/open/floor/plating`. Walls: `/turf/closed/wall`
  for internal partitions, `/turf/closed/wall/r_wall` around ordnance, server, RD, burn
  chamber, and the wing perimeter.
- Softening: petting-zoo/garden pockets = grass turf + `siding/wood{dir}` ring + corner
  `window/spawner/directional` pairs + 3-4 stacked `/obj/structure/flora/bush/*/style_random`
  per tile + pets (`/mob/living/basic/pet/dog/corgi/puppy/void{dir=4}`); break room = purple
  opposingcorners iron + microwave/donkpocket tables + `chair/comfy{dir}` + kirbyplants.

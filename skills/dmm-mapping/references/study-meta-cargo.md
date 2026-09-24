# Study: MetaStation cargo region (36x33)

Human-made reference for ship cargo holds, trader outposts, warehouses, service desks.
All typepaths verified against source. Region: cargo storage bay + sorting + warehouse +
lobby + QM quarters + mining office + bitrunning den + customs/supply checkpoints +
primary tool storage + vault + coffee kiosk + corridor fragments.

## 1. Cargo bay dock edge (conveyor import/export)

Two parallel conveyor lines punch through the outer wall to a shuttle pad, one "load," one "unload":

- Space-side tile: `/obj/machinery/door/poddoor{id="QMLoaddoor"; name="Supply Dock Loading Door"}` + `/obj/machinery/conveyor{dir=8; id="QMLoad"}` + `/obj/effect/turf_decal/stripes/line{dir=9}` on `/turf/open/floor/plating`.
- Interior end of each line: `/obj/structure/plasticflaps` + conveyor + `/obj/effect/turf_decal/stripes/line` on plating — flaps mark the "goods only" boundary.
- Corners use `/obj/machinery/conveyor/inverted{dir=6}` (or dir=10) plus `/obj/structure/railing` so people can't walk the belt.
- Every conveyor tile carries a `stripes/line` decal whose dir hugs the belt edge; belts sit on plating, never finished floor.
- Control: `/obj/machinery/conveyor_switch/oneway{id="QMLoad"; name="Loading Conveyor"; dir=8; pixel_x=-13; pixel_y=-5}` on the adjacent walkway tile; the operator console tile pairs `/obj/machinery/computer/cargo{dir=4}` with two `/obj/machinery/button/door/directional/west{id="QMLoaddoor"/"QMLoaddoor2"; req_access=list("cargo"); pixel_y=±8}` — door buttons stacked on one wall tile.
- Dock itself: `/obj/docking_port/stationary{dir=8; dwidth=5; width=12; height=7; shuttle_id="cargo_home"}` in `/area/space`.
- Crew EVA beside the belts: `/obj/machinery/door/airlock/external/glass{name="Supply Door Airlock"}` + `/obj/effect/mapping_helpers/airlock/cyclelink_helper{dir=8}` + `/obj/effect/mapping_helpers/airlock/access/all/supply/general`; the chamber tile is plating with `/obj/effect/turf_decal/caution` + `/obj/machinery/atmospherics/components/unary/airlock_pump{dir=4}` + a small light.
- Outer walls flanking airlocks: `/obj/structure/sign/warning/vacuum/external` on `/turf/closed/wall`.

## 2. Crate placement + loading-zone decal language

The floor tells you where crates go. The repeated unit is:

- `/obj/effect/turf_decal/bot_white` (or `/obj/effect/turf_decal/bot`) + `/obj/effect/spawner/random/structure/crate` — one spawner per marked tile, never stacked.
- Traffic direction: add `/obj/effect/turf_decal/arrows/red{dir=X}` under the crate spawner (dir points along the aisle) or plain `/obj/effect/turf_decal/arrows{dir=8}`.
- Mule lane: `/turf/open/floor/catwalk_floor` strip; parking tile = `/mob/living/simple_animal/bot/mulebot` + `/obj/machinery/navbeacon{codes_txt="delivery;dir=1"; location="QM #2"}` + cable.
- Shuttle-side hand-load spots: `/obj/effect/turf_decal/loading_area` on `/turf/open/floor/plating/reinforced`.
- `/obj/effect/turf_decal/delivery` (white-box) marks machine footprints and hallway delivery doors; `/obj/effect/turf_decal/box` under `/obj/machinery/exodrone_launcher`; `/obj/effect/turf_decal/box/red` for hazard corner.
- Roughly every 3rd open bay tile gets a bot_white; half of those get a crate spawner, the rest hold `/obj/effect/spawner/random/maintenance` or stay empty (spawn slack). Landmarks (`/obj/effect/landmark/start/cargo_technician`, `event_spawn`) ride on bot_white tiles too.

Bay floor identity: `/turf/open/floor/iron` field, bordered by `/obj/effect/turf_decal/trimline/brown/filled/line{dir}` + `/obj/effect/turf_decal/siding/thinplating_new{dir}` along walls/railings; `/obj/effect/turf_decal/tile/brown/opposingcorners` seeds the open center; split-level via `/obj/structure/fake_stairs/directional/east` + `/obj/structure/railing` + `/turf/open/floor/iron/stairs`. Entrance flourish: `/turf/open/floor/iron/diagonal` + `/obj/effect/turf_decal/tile/brown/diagonal_centre` + `/obj/effect/turf_decal/tile/yellow/diagonal_edge` + `/obj/effect/turf_decal/siding/yellow{dir}` + `/obj/structure/statue/gold/qm`.

## 3. Mail sorting plumbing (disposals)

- Outbound chute wall, one per department: `/obj/machinery/disposal/delivery_chute{dir=1; name="Engineering Deliveries"}` + `/obj/structure/plasticflaps{name="Engineering Deliveries"}` + `/obj/structure/disposalpipe/trunk{dir=1}`, with a tinted sign on the wall behind: `/obj/structure/sign/departments/engineering/directional/south{color="#EFB341"}` (science `#D381C9`, security `#DE3A3A`, botany `#9FED58`, medical `#52B4E9`).
- Each chute's floor approach is color-coded: `/obj/effect/turf_decal/trimline/red|green|purple|yellow|blue/filled/line` + `/obj/effect/turf_decal/trimline/brown/filled/warning` — dept color inside a brown cargo frame.
- Package intake: `/obj/machinery/conveyor{dir=1; id="packageSort2"}` through window slots (`/obj/structure/window/spawner/directional/east` on the conveyor tile) gated by `/obj/machinery/door/window/right/directional/east{name="Crate Security Door"; req_access=list("shipping")}`.
- Return line: conveyor `id="packageExternal"` ending at `/obj/structure/disposaloutlet{dir=1}` + `/obj/structure/disposalpipe/trunk` + plasticflaps + windows on 3 sides (a glass "spit-out" booth).
- Dual switch tile: two `/obj/machinery/conveyor_switch/oneway` on one tile — `{id="packageSort2"; name="Sort and Deliver"; pixel_x=-2; pixel_y=12}` and `{dir=8; id="packageExternal"; name="Crate Returns"; pixel_x=-5; pixel_y=-3}`.
- Sorting-room bin: `/obj/machinery/disposal/bin/tagger` + `/obj/structure/disposalpipe/trunk{dir=4}`; office desks carry `/obj/item/dest_tagger`, `/obj/item/papercutter`, `/obj/item/stack/wrapping_paper`, `/obj/item/paper_bin/carbon`, stamps; floor grunge is `/obj/effect/decal/cleanable/wrapping`.
- Disposal pipe spine (`/obj/structure/disposalpipe/segment{dir}`) runs under the hallway and branches into every room; trunks only at bins/chutes/outlets.

## 4. Public lobby + service desk

- Lobby is plain iron warmed by accents: `/obj/effect/turf_decal/tile/brown{dir}` along walls, `tile/brown/anticorner/contrasted` in corners, `tile/brown/fourcorners` on the public airlock tile.
- Service desk: `/obj/structure/table/reinforced` + `/obj/machinery/door/firedoor` + `/obj/structure/desk_bell{pixel_x=7}` + `/obj/machinery/door/window/right/directional/south{name="Cargo Desk"; req_access=list("shipping")}` + `/obj/item/newspaper{pixel_x=-5}` on `/turf/open/floor/plating` — desk sits in a wall gap, window opens staff-side.
- Self-serve kiosk in the window line: `/obj/machinery/computer/cargo/request{dir=1}` + firedoor + `/obj/structure/window/spawner/directional/south` on plating.
- Ore redemption doubles as a wall: `/obj/machinery/mineral/ore_redemption{dir=4; input_dir=8; output_dir=4}` + `/obj/effect/turf_decal/delivery` + firedoor + `/obj/machinery/door/window/left/directional/east{name="Ore Redemption Window"}` + `/obj/machinery/door/window/left/directional/west{req_access=list("cargo")}` — public window one side, staff window the other.
- Queue furniture: `/obj/structure/railing/corner/end` runs + `/obj/effect/turf_decal/trimline/brown/end{dir=1}` lane markers; `/obj/effect/turf_decal/trimline/brown/arrow_cw{dir=1}` + `arrow_ccw` as floor wayfinding; waiting chairs + `/obj/item/kirbyplants/random` + `/obj/effect/spawner/random/vending/colavend`.
- Public drop: crate on `/obj/effect/turf_decal/bot/left` behind `/obj/structure/window/spawner/directional/east`; returns chute `/obj/machinery/disposal/delivery_chute{dir=4; name="Crate Returns"}` + delivery decal.
- Coffee kiosk variant (trader-stall sized): counter = wood tables with `/obj/structure/window/spawner/directional/south|west` on the same tiles, desk_bell, `/obj/machinery/coffeemaker/impressa`, condiment clutter at pixel offsets, `/obj/effect/turf_decal/trimline/green/line` color identity, staff door `/obj/machinery/door/window/right/directional/west{req_one_access=list("service","maint_tunnels")}`, pickup tile `/obj/effect/turf_decal/loading_area{dir=4}` on wood.

## 5. Warehouse clutter grammar (storage-room realism)

Room: plain `/turf/closed/wall`, entered via `/obj/machinery/door/poddoor/shutters{id="warehouse"; name="Warehouse Shutters"}` on `/turf/open/floor/catwalk_floor`, with `/obj/machinery/button/door/directional/north{id="warehouse"; name="Warehouse Shutters Control"}` on BOTH sides. Interior ~6x5. Per-tile recipe mix (approx frequency over ~30 tiles):

- ~8 tiles: `/obj/effect/turf_decal/bot_white` + ONE of `/obj/effect/spawner/random/structure/crate` | `crate_loot` | `crate_abandoned` | `/obj/effect/spawner/random/maintenance`, usually + `/obj/effect/turf_decal/arrows/red{dir}` and + `/obj/effect/decal/cleanable/dirt` or `dirt/dust`.
- ~4 tiles: bare grunge only — `/obj/effect/decal/cleanable/dirt`, `blood/oil`, `blood/oil/slippery`, `/obj/effect/decal/cleanable/cobweb` (corners: `cobweb2`).
- ~3 racks: `/obj/structure/rack` + 1-3x `/obj/effect/spawner/random/maintenance`, or themed (`/obj/item/pushbroom` + `/obj/item/mecha_parts/mecha_equipment/hydraulic_clamp`).
- ~3 wall-edge tables: `/obj/structure/table` + mundane pairs at pixel offsets — 2x `/obj/item/storage/box/lights/mixed`, 2x `/obj/effect/spawner/random/food_or_drink/donkpockets`, `/obj/machinery/microwave`.
- 1 personality pile: 5x `/obj/item/emptysandbag` (pixel_x spread) ; 1 crate with 3x maintenance spawner + `/obj/item/reagent_containers/cup/soda_cans/pwr_game`.
- Mech corner: `/obj/vehicle/sealed/mecha/ripley/cargo` on `/turf/open/floor/iron/recharge_floor`, `/obj/machinery/mech_bay_recharge_port{dir=1}`, `/obj/machinery/computer/mech_bay_power_console{dir=8}`, `/obj/machinery/suit_storage_unit/industrial/loader`, boundary = `/obj/effect/turf_decal/stripes/line{dir=4}` + `/obj/effect/turf_decal/caution{dir=8}`.
- Mood: `/obj/structure/sign/poster/contraband/random/directional/west|south`, lights are `/obj/machinery/light/small/dim/directional/*` or `light/small/broken/*`, plus `/obj/effect/mapping_helpers/turn_off_lights_with_lightswitch` — warehouse reads darker and dirtier than the bay.

Maintenance-ring version (even scrappier): plating floor, `/obj/effect/mapping_helpers/broken_floor` / `burnt_floor`, `/obj/effect/spawner/random/structure/closet_maintenance` + 1-3 maintenance spawners per closet tile, `/obj/effect/spawner/random/structure/grille`, `/obj/effect/spawner/random/engineering/atmospherics_portable`, `/obj/effect/spawner/random/trash/janitor_supplies`, `/obj/effect/spawner/random/structure/steam_vent`.

Clean tool-storage variant (public storage): bright, dirt but no oil; `/obj/machinery/vending/tool` + `/obj/machinery/vending/assist`; tables/racks with EXPLICIT stock, not spawners — `/obj/item/stack/sheet/iron{amount=30}`, `sheet/glass{amount=30}`, `rods{amount=25}`, `cable_coil`, toolboxes, `/obj/item/clothing/gloves/color/fyellow`, radios, wiki manuals.

## 6. QM office / captain-cabin dressing

- Floor: `/turf/open/floor/wood/large` with `/obj/effect/turf_decal/siding/wood{dir}` tracing every wall and furniture row (corners via `siding/wood/corner`); inner private nook `/turf/open/floor/carpet/orange`.
- Work desk: `/obj/structure/table/wood` + stamp kit at a 2x2 pixel grid — `/obj/item/stamp/head/qm{pixel_x=1; pixel_y=12}`, `stamp/granted{-7,12}`, `stamp/denied{-7,5}`, `stamp/void{1,5}` — + `/obj/item/clipboard{10,8}` + `/obj/item/coin/gold` + `/obj/effect/spawner/random/entertainment/money_medium`.
- Console row facing the door: `/obj/machinery/computer/cargo{dir=1}`, `/obj/machinery/computer/security/qm{dir=1}`, `/obj/machinery/modular_computer/preset/id{dir=1}`.
- Comms wall tile: `/obj/machinery/fax{fax_name="Quartermaster"}` on wood table + `/obj/machinery/requests_console/directional/north` + its `/obj/effect/mapping_helpers/requests_console/announcement|assistance|information|ore_update`.
- Living: `/obj/structure/bed` + `/obj/item/bedsheet/qm`, `/obj/structure/dresser`, `/obj/structure/closet/secure_closet/quartermaster`, `/obj/structure/reagent_dispensers/beerkeg` + `/obj/item/toy/figure/qm`; flex table: `/obj/structure/table/wood/fancy/black` + cigars/champagne + `/obj/machinery/keycard_auth/wall_mounted/directional/north{pixel_x=-5}`.
- Privacy: window wall tiles = `/obj/effect/spawner/structure/window/reinforced` + `/obj/machinery/door/poddoor/preopen{id="qmroom"}` on plating; inside button `/obj/machinery/button/door/directional/west{id="qmroom"; name="Privacy Blast Doors Control"; pixel_y=-7}`. Door: `/obj/machinery/door/airlock/mining{name="Quartermaster's Office"}` + `/obj/effect/mapping_helpers/airlock/access/all/supply/qm`.

## 7. Mining office

- Ore intake loop: `/obj/machinery/conveyor{id="mining"}` L-run feeding `/obj/machinery/brm`, `/obj/machinery/bouldertech/refinery`, `/obj/machinery/bouldertech/refinery/smelter` (machines sit ON conveyor tiles); `/obj/machinery/conveyor_switch/oneway{id="mining"; dir=1}` + railing + stripes.
- Lockers: `/obj/structure/closet/secure_closet/miner` x3 + `/obj/structure/closet/wardrobe/miner` on `/obj/effect/turf_decal/tile/brown/half/contrasted` wall row.
- Consoles: `/obj/machinery/computer/order_console/mining`, `order_console/bitrunning`, `/obj/machinery/computer/shuttle/mining{dir=1; req_access=null}`, `/obj/machinery/computer/security/mining{dir=1}`.
- Supply crate: `/obj/structure/closet/crate` + `/obj/item/stock_parts/power_store/cell/high` + cable coil + 2x `/obj/effect/spawner/random/engineering/flashlight` + `/obj/effect/turf_decal/stripes/line{dir=9}`; rack: `/obj/item/shovel{pixel_x=-5}` + `/obj/item/pickaxe{pixel_x=5}` + loose silver ore; break table: bandages + `/obj/effect/spawner/random/entertainment/cigarette_pack` + `entertainment/deck`.
- Own external airlock + `/obj/docking_port/stationary/mining_home{dir=8}`; `/obj/structure/reagent_dispensers/fueltank` + stripes near the door.

## 8. Bitrunning den (tech-den grammar)

- Threshold band: `/turf/open/floor/iron/dark/textured_half` + `/obj/effect/turf_decal/siding/thinplating_new/dark` + `/obj/effect/turf_decal/trimline/brown/line` (both dirs) + `/obj/effect/turf_decal/stripes/line{dir=1}` — a striped "airlock strip" between den and office.
- Machines: 3x `/obj/machinery/netpod` on `/turf/open/floor/catwalk_floor/iron_dark`; `/obj/machinery/quantum_server` + `/obj/effect/turf_decal/bot/left`; `/obj/machinery/computer/quantum_console`; `/obj/machinery/byteforge` + `/obj/effect/turf_decal/box` on `/turf/open/floor/iron/dark/smooth_large`.
- Grunge: `/obj/effect/decal/cleanable/blood/gibs/robot_debris`, `blood/splatter/oil`, `dirt/dust`, cobwebs. Door: `/obj/machinery/door/airlock/mining{name="Bitrunning Den"}` + `access/any/supply/bit_den` + paired `trimline/brown/corner` decals.

## 9. Checkpoint booth pattern (customs & supply post)

- Shell: 3x3-ish room of `/turf/closed/wall` + `/obj/effect/spawner/structure/window/reinforced`, floor `/turf/open/floor/iron` (customs) or `iron/dark` (supply post).
- Red identity: `/obj/effect/turf_decal/tile/red/half/contrasted{dir}` behind each console; `tile/red/anticorner/contrasted{dir}` in corners; `tile/red/fourcorners` under the gear locker.
- Public interface: `/obj/machinery/door/window/brigdoor/left/directional/south{name="Arrivals Security Checkpoint"; pixel_y=-8; req_access=list("security")}` OVER `/obj/structure/table/reinforced` — a hatch above the counter.
- Desk kit: `/obj/machinery/recharger`, `/obj/item/book/manual/wiki/security_space_law`, `/obj/item/pen/red`, `/obj/item/paper_bin{pixel_x=1; pixel_y=9}` + pen, `/obj/item/binoculars` (window seat), `/obj/machinery/computer/records/security`, `/obj/machinery/computer/security`, `/obj/machinery/modular_computer/preset/id`.
- Gear: `/obj/structure/closet/secure_closet/security` (or `/security/cargo`), `/obj/machinery/vending/wardrobe/sec_wardrobe`, `/obj/structure/reagent_dispensers/wall/peppertank/directional/north`, generic `/obj/structure/closet` + crowbar/flash/radio.
- Seat: `/obj/structure/chair/office/light{dir=1}` + `/obj/effect/landmark/start/depsec/supply`. Doors: `/obj/machinery/door/airlock/security/glass{name="Security Post - Cargo"}` with `/obj/effect/turf_decal/tile/brown/fourcorners` (dept color on the floor, sec color inside).

## 10. Wall gear rhythm, lighting, infrastructure

- Every room, distributed one-per-wall, never stacked: `/obj/machinery/power/apc/auto_name/directional/*` (+cable), `/obj/machinery/airalarm/directional/*`, `/obj/machinery/firealarm/directional/*`, `/obj/machinery/light/directional/*`, `/obj/machinery/camera/directional/*{c_tag="Cargo Bay - Fore"}`, `/obj/item/radio/intercom/directional/*`, `/obj/structure/extinguisher_cabinet/directional/*`, `/obj/machinery/light_switch/directional/*` beside the door.
- Extras by room class: `/obj/machinery/newscaster/directional/*` and `/obj/machinery/requests_console/directional/*` (+ `/obj/effect/mapping_helpers/requests_console/*`) in offices; `/obj/machinery/status_display/supply{pixel_y=32}` over dock approaches; `/obj/machinery/vending/wallmed/directional/east` in work bays; `/obj/structure/sign/poster/official/random/directional/*` public vs `poster/contraband/random` in grunge zones; `/obj/structure/sign/departments/cargo` embedded in the lobby wall; `/obj/structure/noticeboard/qm` in the office wall.
- Lighting tiers: `light/directional` main rooms → `light/small/directional` closets, booths, airlock chambers → `light/small/dim/directional` + `broken` warehouse/maint. Vault-style rooms: `/turf/open/floor/circuit/green{luminosity=2}` self-lit.
- Under-floor standard on nearly every non-space tile: `/obj/structure/cable` + `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4` + `/obj/machinery/atmospherics/pipe/smart/manifold4w/scrubbers/hidden/layer2`; room edges get `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4{dir}` and `vent_scrubber/on/layer2{dir}` (one pair per room). Distro-only spurs use `manifold4w/cyan/hidden/layer4`.
- Window walls: `/obj/effect/spawner/structure/window/reinforced` (+cable) on `/turf/open/floor/plating`; plain `window` spawner for interior office glass.
- Doors always stack: airlock + `/obj/machinery/door/firedoor` + cable/pipes + `/obj/effect/mapping_helpers/airlock/access/...` + floor accent (`tile/brown/opposingcorners` interior, `tile/brown/fourcorners` public); maintenance doors skip the firedoor and use `access/any/engineering/maintenance` + `/obj/effect/mapping_helpers/airlock/unres{dir}` for one-way public exit.
- Hallway grammar: `/obj/effect/turf_decal/tile/neutral{dir}` edging, dept-colored `tile/brown{dir}` bleeding out from cargo doors, `/obj/effect/turf_decal/stripes/line` across junctions, `/obj/machinery/navbeacon{codes_txt="patrol;next_patrol=..."}` patrol chain, `/obj/effect/turf_decal/mining` glyph outside the mining dock, `/obj/effect/turf_decal/caution/stand_clear/red` + `trimline/red/filled/warning` in front of the loading doors.

## Voidcrew takeaways

- Trader outpost shop = section 4 verbatim: reinforced-table + windoor desk, desk_bell at pixel_x=7, kiosk console in the window line, railing queue lanes, brown trimline wayfinding arrows.
- Ship cargo hold = sections 1-2 scaled down: one conveyor line, poddoor+conveyor+stripes on plating, plasticflaps boundary, bot_white grid with crate spawners, wall-stacked door buttons, loading_area on reinforced plating at the ramp.
- Any "lived-in storage" room: apply the section 5 mix — 1/3 marked spawner tiles, 1/4 pure grunge, few racks of `spawner/random/maintenance`, one personality pile, dim/broken small lights, contraband posters.

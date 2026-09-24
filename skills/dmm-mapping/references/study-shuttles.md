# Shuttle design study — compressing a functional ship into a tiny footprint

Distilled from 9 human-made tg shuttles (2026-07): escape_pod_default, mining_common_meta,
cargo_kilo, arrival_donut, emergency_box, emergency_scrapheap, emergency_luxury,
whiteship_box, pirate_default. Complements `study-index.md` (station room grammar) and
`study-meta-command.md` (bridge arc) — this doc covers what is *shuttle-specific*.
Every typepath below appears literally in one of those dmms.

## Size classes and footprint budgets (bounding box incl. hull walls)

| class | example | bbox | interior floor | seats | rooms |
|---|---|---|---|---|---|
| pod | escape_pod_default | 3x4 | 3 | 2 | 1 |
| runabout | mining_common_meta | 5x7 | 15 | 3 | 1 |
| bus | arrival_donut | 7x13 | ~55 | 13 | 1 |
| hauler | cargo_kilo | 7x12 | ~45 | 0 | 1 (bay) |
| liner | emergency_box | 11x22 | ~130 | ~30 | 6 |
| crewed ship | pirate_default | 17x16 | ~90 | — | 9 |
| large ship | whiteship_box | 30x19 | ~150 | — | 12+ |

Budget rules that hold across all of them:
- **Cockpit costs 0–4 tiles** below liner class (see recipes). Even emergency_box's full
  bridge is one 3-deep row across the bow (~24 tiles, 8 consoles) — never a "room with slack".
- **Engine block costs one hull row** (stern strip) plus 0–1 interior tiles for the heaters.
- **Single-room is correct up to ~7 tiles wide.** Internal doors first appear at liner class,
  and every internal room there is 3 tiles deep (brig 3x3, infirmary 3x3, cargo 3x4).
- **A third of a crewed ship is back-of-house**: pirate and whiteship both spend ~1/3 of floor
  on engineering/EVA plating; passenger shuttles spend ~0 (no power/atmos at all — see below).

## Silhouette: how hulls avoid being rectangles

- `/turf/closed/wall/mineral/titanium` **auto-smooths into diagonal corners**. Use the
  `/nodiagonal` variant where you need a flat face (docking edges, poddoor frames — cargo_kilo
  uses it beside its loading doors, emergency_box at the cargo-bay corner). Interior partitions
  on the liner use `/turf/closed/wall/mineral/titanium/interior`.
- The real silhouette tool is `/turf/template_noop` — carve the bounding box. Donut clips its
  four corners for a capsule; pirate is a mirrored cross (bridge prow, two gun-battery wings,
  three engine clusters); whiteship is a hammerhead: two 2-wide engine arms running the map's
  length that meet the main body.
- **Engines are the second silhouette tool**: propulsion tiles sit *outside* the hull line on
  `/turf/open/floor/plating/airless`, so each engine cluster reads as an external nacelle and
  breaks up the stern. Pirate's three separated 2–3 wide clusters do more for its shape than
  its walls do.
- Flat noses read cheap; give the bow either a console-window arc (box), an inset airlock, or
  a wall-embedded engine pair (pod).
- Wings don't need to be finished rooms: pirate's gun batteries are airless plating with
  `/obj/structure/girder`, `/obj/structure/frame/machine`, `/obj/structure/grille` and
  directional windows — "under construction" wings that add silhouette for zero systems cost.

## The engine kit (verify-against-dmm typepaths)

Standard block, seen on mining/cargo/donut/box/pirate:
- `/obj/machinery/power/shuttle_engine/heater` on plating (usually `/plating/airless`) just
  inside or at the hull line, one per propulsion tile, **sharing its tile with glass**: either
  the full `/obj/effect/spawner/structure/window/reinforced/shuttle` (cargo_kilo) or
  `/obj/structure/window/reinforced/spawner/directional/north` (mining wraps its lone heater
  in three directional windows). This seals the ship while keeping the engine visible.
- `/obj/machinery/power/shuttle_engine/propulsion` directly behind it on
  `/turf/open/floor/plating/airless`, outside the walls.
- Cluster edges use the angled sprites: `propulsion/left`, `propulsion/right` (pirate,
  whiteship), or the small `propulsion/burst` and `burst/left`/`burst/right` (pod, mining,
  cargo). Pattern: `left` on one flank, straight tubes in the middle, `right` on the other.
- Engines are directional: donut's stern points up so heater and propulsion both carry
  `dir = 1`; whiteship's arms point west with `dir = 8`. Heater sits between propulsion
  and interior, exhaust side out.
- **Zero-tile variant**: put the engine *on a wall turf* — the pod's stern corners are
  `/obj/machinery/power/shuttle_engine/propulsion/burst` on `/turf/closed/wall/mineral/titanium`,
  and whiteship embeds `propulsion/left|right{dir=8}` and `heater{dir=8}` in its arm-tip walls.
  Best trick for small ships: full engine look, no floor spent.
- Ratio observed: about **1 propulsion tile per 1.5–2 tiles of stern width** (box: 7 across an
  11-wide stern; cargo: 5 across 7; mining: 1 on a 5-wide hull is the floor).

## Docking and airlocks

- The `/obj/docking_port/mobile` (or subtype: `/mobile/emergency`, `/mobile/pod`,
  `/mobile/supply`, `/mobile/arrivals`, `/mobile/pirate`) sits **on the main external airlock
  tile**, with `port_direction` pointing along the hull toward... set it per the dock it must
  match; mining also sets `shuttle_id` and `dir`. Whiteship shows the full option set:
  `callTime`, `preferred_direction`, `launch_status`, `movement_force = list("KNOCKDOWN"=0,"THROW"=0)`.
- Pirate additionally maps its own home berth on the same tile:
  `/obj/docking_port/stationary{dwidth=11; width=17; height=16; shuttle_id="pirate_home"}`.
- Airlock types by role: `/obj/machinery/door/airlock/titanium` (passenger shuttles),
  `/obj/machinery/door/airlock/shuttle` (cargo), `/obj/machinery/door/airlock/external/ruin`
  and `/external/glass/ruin` (crewed ships with real EVA cycling). Crewed ships pair two
  external doors with `/obj/effect/mapping_helpers/airlock/cyclelink_helper` (+`{dir=1}` on the
  inner one) plus `/obj/effect/mapping_helpers/airlock/locked` and `cutaiwire`; passenger
  shuttles just use a single door — the shuttle only opens when docked.
- Arrivals (permanently open to a station) instead holds air with `/obj/structure/fans/tiny`
  on its airlock tiles and `/obj/structure/fans/tiny/invisible` under two hull window tiles.
- Symmetry: box puts 4 airlocks down one flank (port side = docking side); mining puts its
  door on the stern centerline; every airlock tile is bare `/turf/open/floor/plating`.
- External doors on crewed ships get `/obj/structure/sign/warning/vacuum/external/directional/west`
  and a bolt `/obj/machinery/button/door/directional/south{normaldoorcontrol=1; specialfunctions=4}`.

## Cockpit recipes, smallest first

1. **Zero-tile (pod)**: `/obj/machinery/computer/shuttle/pod{pixel_x = -32}` — the console is
   wall-mounted onto the seat tile. Pair with `/obj/machinery/status_display/evac/directional/east`.
2. **One-tile (mining)**: `/obj/machinery/computer/shuttle/mining/common` facing a hull window,
   open to the cabin. No cockpit walls at all under ~35 floor tiles.
3. **Console row (box bridge)**: one 3-deep strip across the bow behind a glass airlock
   (`/obj/machinery/door/airlock/public/glass` + `/obj/effect/mapping_helpers/airlock/access/all/command/general`).
   Consoles hug the side walls facing inward (`computer/communications`, `computer/crew`,
   `computer/security`, `computer/atmos_alert`, `computer/emergency_shuttle`), chairs beside
   them; keep a 2-wide walk gap on the centerline.
4. **Ship bridge (whiteship/pirate)**: helm `computer/shuttle/white_ship/bridge{dir=8}` +
   `/obj/machinery/computer/camera_advanced/shuttle_docker/whiteship{x_offset=-7; y_offset=-8}`
   (pirate: `shuttle_docker/syndicate/pirate`) + one utility console, chairs `dir` facing the
   canopy. Canopy = window + shutter on one tile: whiteship stacks
   `/obj/effect/spawner/structure/window/reinforced/shuttle` with
   `/obj/machinery/door/poddoor/shutters{id="whiteship_bridge"}`; pirate stacks
   `/obj/effect/spawner/structure/window/reinforced/plasma/plastitanium` with
   `/obj/machinery/door/poddoor/shutters/preopen{id="piratebridge"}`. The paired
   `/obj/machinery/button/door/directional/south{id=...}` buttons live inside the bridge
   (two on one tile at `pixel_x = ±6`).

## Seating grammar

- The chair is always `/obj/structure/chair/comfy/shuttle` with `dir` — face the bow, or face
  inward toward the aisle on side benches.
- **Rows are separated by directional windows on the chair tiles**: box's main cabin is
  back-to-back pairs — a row of chairs `dir=8` each carrying
  `/obj/structure/window/reinforced/spawner/directional/east`, against a row `dir=4` carrying
  `.../directional/west`. Donut does chairs with `.../directional/north` behind them. This is
  the "seat divider" that makes 5-seat rows read as furniture, not a grid of chairs.
- Row length 3–5, then a 1–2 tile aisle. Box: 2-wide central spine, 5-seat rows; donut:
  3-seat rows with two 1-wide aisles. Seat count scales ~1 seat per 4 interior tiles on
  dedicated passenger shuttles.
- Every seat block gets a wall anchor at its end: `/obj/structure/extinguisher_cabinet/directional/east`,
  `/obj/item/radio/intercom/directional/south`, or a light — never a bare row end.
- The pod's whole interior is this grammar at minimum scale: two chairs `dir=1`, one carrying
  `/obj/item/storage/pod/directional/west` + `/obj/machinery/light/small/directional/west`.

## Life support and power — the biggest divergence from station rooms

- **Short-hop shuttles have NO infrastructure trio.** Pod, mining, cargo, donut and the entire
  emergency box carry zero cable, zero pipe, zero vents, zero APC. Powered wall gear is mapped
  with `use_power = 0` (box: `/obj/machinery/vending/wallmed/directional/north{use_power = 0}`).
  Do not port the station rule "cable+manifolds under everything" onto a shuttle this size.
- **Crewed ships get a supply-only skeleton**: `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden`
  runs the corridor spine with `/obj/machinery/atmospherics/components/unary/vent_pump/on` per
  room — pirate has *no scrubber line at all*; whiteship adds `manifold4w/general/visible` only
  inside its cryo room. Air alarms everywhere they exist take
  `/obj/effect/mapping_helpers/airalarm/all_access`.
- **The 6-tile engineering room** (pirate; whiteship doubles it, one per engine arm):
  `/obj/machinery/power/port_gen/pacman{anchored=1}` + `/obj/machinery/power/smes/ship` +
  `/obj/machinery/power/terminal{dir=4}` on adjacent `/obj/structure/cable` tiles, plus
  `/obj/machinery/atmospherics/components/tank/air`, `/obj/structure/reagent_dispensers/fueltank`
  and `watertank`, a `/obj/machinery/space_heater`, and a rack of spares
  (`/obj/item/storage/toolbox/mechanical`, `/obj/item/stack/sheet/mineral/plasma{amount=10}`,
  `/obj/item/storage/box/lights/bulbs`). Floor: bare plating, `/obj/effect/turf_decal/bot`
  under each anchored machine, `stripes/line` facing the walkway. One
  `/obj/machinery/power/apc/auto_name/directional/north` per area, cable under it.
- EVA nook by the external doors: `/obj/machinery/suit_storage_unit/standard_unit` or
  `/obj/structure/tank_dispenser/oxygen` on `delivery`/`bot` decals, `/obj/structure/closet/emcloset`
  (anchored on ships: `/obj/structure/closet/emcloset/anchored`).

## Wall-hugging and corridor norms

- Everything with a footprint lines the hull; the walkable spine is dead-center. 1-wide spine
  is normal up to ~5-wide hulls (mining, pirate corridor); 2-wide appears on liner-class
  passenger aisles and whiteship's engine arms (which double as EVA corridors).
- Machinery never faces a wall gap-first: consoles/chairs point into the room, tables form an
  L against two walls (mining's two tables + crate + `/obj/structure/ore_box` fill the stern
  corners around the engine).
- Floor color does the zoning walls can't afford: `/turf/open/floor/mineral/titanium/blue`
  under seats/consoles vs plain `titanium` on the walkway (box, mining, donut), `titanium/white`
  infirmary, `titanium/yellow` cargo, `/turf/open/floor/mineral/plastitanium/red` brig. Cargo
  bay = `titanium/yellow` + `/obj/effect/turf_decal/tile/brown/opposingcorners` on every tile,
  ringed with `stripes/line`.

## Cargo bay kit (cargo_kilo)

- Loading edge: `/obj/machinery/door/poddoor{id="QMLoaddoor"}` stacked with
  `/obj/machinery/conveyor{dir=8; id="QMLoad"}` on plating — one "off ramp" and one "on ramp"
  poddoor+conveyor pair flanking the crew airlock (which holds the `docking_port/mobile/supply`).
  Inside each: `/obj/effect/turf_decal/loading_area` on `/turf/open/floor/mineral/plastitanium`.
- Both ramps toggled from one tile: two `/obj/machinery/button/door/directional/west{req_access=list("cargo")}`
  at `pixel_y = 8` and `-8`.
- The bay itself stays EMPTY (it fills at runtime) — the human touch is that its *edges* are
  fully dressed: perimeter stripes, `/obj/structure/sign/departments/cargo/directional/east`,
  `/obj/structure/sign/warning/fire` on the engine-adjacent walls, lights every 4 tiles.

## Flavor differentiation (same skeleton, different skin)

- **Luxury**: hull becomes `/turf/closed/indestructible/riveted/plastinum/nodiagonal`; cockpit
  floor `/turf/open/floor/mineral/diamond`; lounges zoned by carpet color (`/turf/open/floor/carpet/red`,
  `/blue`, `/green`, `/orange`) with `/obj/structure/table/wood/fancy/black` at nearly 1 per
  seat — every diner seat gets a unique `/obj/item/food/*` plated on its table. Paywall at each
  section boundary: `/obj/machinery/scanner_gate/luxury_shuttle` (x4). Set pieces: pool of
  `/turf/open/floor/holofloor/beach/water` + `/coast`, `/obj/structure/musician/piano`,
  `/obj/machinery/chem_dispenser/drinks/fullupgrade` bar. And a deliberate slum: a steerage
  block of bare plating, `/obj/effect/spawner/random/maintenance/eight`, broken grilles,
  `/obj/item/stack/tile/iron/base`, dirt — contrast IS the theme.
- **Pirate**: plastitanium walls, `/turf/open/floor/pod/dark`+`pod/light` and `iron/dark`
  floors, `/obj/effect/decal/cleanable/dirt` on virtually every tile, cig-pack and rum
  clutter, defenses baked into the hull: `/obj/machinery/porta_turret/syndicate/energy{faction=list("pirate")}`
  ON corner wall turfs, `/obj/machinery/turretid` inside, `/obj/machinery/shuttle_scrambler` +
  `/obj/machinery/piratepad` as the gimmick machines, crew as `/obj/effect/mob_spawn/ghost_role/human/pirate`.
- **Whiteship (derelict)**: full hospital-ship recipe first, then dereliction on top —
  `/obj/effect/decal/cleanable/blood/old`, `blood/gibs/old`, dirt doubled/tripled per tile,
  `/mob/living/basic/zombie/rotten` in corridors, lights swapped to `/obj/machinery/light/small/built/directional/east`
  (built-in = jury-rigged look). Confirms the rubric: wrecks are *added* mess, not sparseness.
- **Scrapheap**: the whole map is three fixed airlock tiles + `/obj/modular_map_root/scrapheapchallenge{key="shuttle"}`
  — content is swapped in from modular variants. The airlocks stay at the box shuttle's exact
  positions so it fits the same stationary dock: when re-skinning a shuttle, door tiles and
  the docking-port tile are the invariants.

## Density notes vs station rooms

- Passenger shuttles run leaner than station rooms (~1.3–2 visible objects/floor tile) because
  they drop all infrastructure, but they hold the decal/wall-gear bands: box has cameras
  (`/obj/machinery/camera/autoname{dir=5}`), intercoms, extinguisher cabinets, status displays
  (`/obj/machinery/status_display/evac/directional/north`) rhythmically on every wall, and
  medkit tables (`/obj/item/storage/medkit/regular{pixel_x=2; pixel_y=3}` + `medkit/fire` +
  `/obj/item/crowbar`) repeated at each cabin corner — same 3-item set, four times.
- Crewed ships land in normal station band (pirate ~2.5 obj/tile with pipes) and follow the
  station decal grammar (`tile/red/half/contrasted` under bridge consoles, `neutral/fourcorners`
  on thresholds, `bot` under anchored machines).
- Per-tile stacking is heavier than station rooms: on a shuttle it's normal for one tile to
  hold chair + window divider + wall console + light + intercom. Space is bought with stacking,
  not sprawl.

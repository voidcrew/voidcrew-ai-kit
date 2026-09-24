# Ship Study — Mechaton-class Robotics Production Facility (ship_mechaton.dmm)

Source files: `_maps/voidcrew/ships/ship_mechaton.dmm` (25×14 tiles, TGM), template `voidcrew/mapping/shuttles/mechaton.dm`, render `data/minimaps/ship_mechaton-1.png` (cross-checked against my grid expansion). Coordinates are BYOND (x right, y up, origin 1,1 bottom-left).

## 1. Identity & role

- **Class/name:** "Mechaton-class Robotics Production Facility" (`/datum/map_template/shuttle/voidcrew/mechaton`, `voidcrew/mapping/shuttles/mechaton.dm:1-5`), short name "Mechaton-Class".
- **Unlock cost:** `part_requirements = list(PART_CLASS_SCIENCE = 2)` — 2 science-class ship parts.
- **Crew complement (8 slots):** 1 Research Director (officer, `JOB_CAT_COMMAND`), 2 Scientists, 2 Roboticists, 1 Atmospheric Technician, 2 Geneticists (`mechaton.dm:7-39`).
- **NPC ship:** No — grep of `voidcrew/modules/npc_ships/` for "mechaton" returns nothing; player-purchased hull only.
- **Docking port:** `/obj/docking_port/mobile/voidcrew/mechaton` (`mechaton.dm:43-47`, `port_direction = 8`, `preferred_direction = 4`); the port object itself is placed at **(13,14), dir=2**, stacked with a "Cargo Bay Blast Door" poddoor and tiny fan on the mining dock's north face.
- **Areas:** bridge, mining ("Mining Dock"), engineering, robotics, concourse (`mechaton.dm:52-79`).
- **Role fit:** The layout is a mech-production loop. Engineering (west) feeds power; the mining dock (north) takes in ore through an 8-wide blast-door row; robotics (south) has the fabricators; and a glazed central mech bay with four recharge ports sits between them as the product showroom/garage. Bridge (east) is the command tower. Bow is east (engines on the x=1 west wall, bridge at x=21-25).

## 2. Systems inventory

| System | Type path | Count | Locations |
|---|---|---|---|
| Mobile docking port | `/obj/docking_port/mobile/voidcrew/mechaton` | 1 | (13,14) |
| Cryopod (spawn!) | `/obj/machinery/cryopod` + `/obj/machinery/computer/cryopod` | 1 | (22,8) bridge; console on same tile, pixel_x=-32 |
| Helm console | `/obj/machinery/computer/helm` | 1 | (24,7) dir=8 |
| Other bridge consoles | `/obj/machinery/computer/crew` | 1 | (24,10) crew monitoring |
| Plasma thrusters | `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` | 2 | (1,7),(1,8) dir=4 |
| Electric thrusters | `/obj/machinery/power/shuttle_engine/ship/electric` | 4 | (1,5),(1,6),(1,9),(1,10) dir=4 |
| Engine heaters | `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` | 2 | (2,7),(2,8) — adjacent to the plasma thrusters (they burn plasma "from an adjacent heater", `voidcrew/modules/shuttle/engine/fuel.dm:96-101`) |
| Generators | `/obj/machinery/power/port_gen/pacman` (anchored) | 3 | (3,11),(4,11),(5,11) |
| SMES | `/obj/machinery/power/smes/engineering` | 3 | (2,5),(2,10),(5,8) |
| Terminals | `/obj/machinery/power/terminal` | 3 | (3,5),(3,10),(4,8) |
| APCs | `/obj/machinery/power/apc/auto_name/directional/*` | 5 | (5,6) eng, (8,9) concourse, (11,11) mining, (11,4) robotics, (22,11) bridge — one per area |
| Air supply | `/obj/machinery/portable_atmospherics/canister/air` on portables connector; `/obj/machinery/atmospherics/components/tank/air` | 1+1 | (3,5); (5,9) |
| Waste vent | `/obj/machinery/atmospherics/components/unary/passive_vent/layer2` | 1 | (5,13), 1-tile pocket bordering template_noop → space |
| Vent pumps | `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4` | 7 | (3,11),(7,8),(20,8),(11,2),(11,7),(13,13),(23,9) |
| Scrubbers | `.../vent_scrubber/on/layer2` | 7 | (5,6),(7,7),(20,7),(14,2),(14,13),(16,7),(23,6) |
| Air alarms | `/obj/machinery/airalarm/directional/*` | 7 | (5,5),(7,7),(20,7),(13,6),(16,4),(16,11),(23,4) |
| External airlock | `/obj/machinery/door/airlock/external` + `/obj/structure/fans/tiny` | 1 | (6,3) → south catwalk balcony |
| Hull blast row | `/obj/machinery/door/poddoor` id `factoryblasts` + tiny fans | 8 | (10-17,14); button at (17,13) |
| EVA suits | `/obj/machinery/suit_storage_unit/mining/eva` | 2 | (15,11),(16,11) |
| Softsuit units | `/obj/machinery/suit_storage_unit/standard_unit` | 2 | (16,9),(17,9) |
| Internals | crate at (16,13): 4 breath masks, 4 emergency O2, 2 O2 tanks, 1 plasmaman tank, 4 hazard vests, 4 radios | 1 stack | mining dock |
| Defenses | riot shotgun + `/obj/item/storage/box/lethalshot` at (24,8); bridge shutters id `bridgeshutters` on all bridge windows, button (23,11) | — | bridge |

- **Power chain:** 3 PACMANs → cable → 3 SMES → 5 APCs. Fuel: crate with 2× `/obj/item/stack/sheet/mineral/plasma/thirty` at (2,9). Cabling is near-ubiquitous (top object stack in stats: 14 tiles of cable+supply pipe+scrubber pipe+dust).
- **Atmospherics:** full-coverage dual network — smart `manifold4w` supply (layer 4) + scrubbers (layer 2) run under nearly every floor tile of all five areas; air canister fill point + air tank reservoir in engineering.
- **Mech bay equipment:** 4× `/obj/machinery/mech_bay_recharge_port` at (12,6),(12,9),(15,6),(15,9); 4× `/obj/machinery/computer/mech_bay_power_console` at (10,6),(10,9),(13,6),(13,9); shutters id `rechargeshutters` (`/preopen`) at (9,7),(9,8),(18,7),(18,8), buttons at (10,9),(17,6).
- **Robotics/production:** 2× `/obj/machinery/mecha_part_fabricator` (12,4),(13,4); conveyor line id `exosuitconveyor` (11,3),(12,3),(13,3) + switch (11,3); `/obj/machinery/computer/robotics` (14,4); operating table (16,2) + `/obj/machinery/computer/operating` (17,2); IV drip (10,2); cell charger + high cells (11,4); bot assemblies (med/fire/clean) (16,4).
- **Mining/cargo:** `/obj/machinery/ore_silo` (13,11), `/obj/machinery/mineral/ore_redemption` (14,11), `/obj/machinery/autolathe` (12,11), ore box (12,13), mining gear crate (11,13), science crate (14,13) with Ripley main+peripherals boards, mech drill, rdconsole/powermonitor/sci-imprinter boards.
- **Other:** holopad (23,10), photocopier (23,4), coffee vendor (22,4), microwave (11,11), freezer crate with 6 blood packs + 2 six-beers + 4 water bottles (13,13), water tank (16,6), fuel tank (17,6), 6 fire alarms, **12 navbeacons** forming a full bot patrol loop (hallone→…→hallfour, cargoone/two, roboone/two, engineone/two, bridgeone/two).
- **Flags (missing/short):**
  - **1 cryopod for 8 job slots** — spawn bottleneck (cryopods are the only spawn points; they self-register with the port, `voidcrew/modules/cryo/machine.dm:18-21`).
  - **Jobs without facilities:** 2 Geneticists but zero genetics machinery; RD + 2 Scientists but no R&D console/protolathe/imprinter — only their *circuit boards* in a crate (14,13); 1 Atmos Tech for a one-canister atmos.
  - Bare base-type `/obj/machinery/computer` at (24,5) — parent class (`code/game/machinery/computer/_computer.dm:1`), no circuit or UI; mapping placeholder/leftover.
  - Gravity is area-based (`/area/shuttle` `default_gravity`); no gravity generator needed — none present, correct for this codebase.

## 3. Layout structure

Map 25×14 = 350 tiles: 228 floor, 72 wall (stats file), 51 `/turf/template_noop` outside the hull.

| Zone | Bounds (x,y) | Approx. tiles (incl. walls) | Function |
|---|---|---|---|
| Engineering | (1-6, 4-13) | ~54 | engines (x=1), fuel loop, PACMAN/SMES farm, atmos reservoirs; doors "Engine Room" (6,5),(6,10) |
| Mining Dock | (9-18, 10-14) | ~50 | ore intake/processing, EVA, north blast row + docking port; doors "Cargo Bay" (9,11),(9,12),(18,11),(18,12) |
| Mech bay (concourse core) | (9-18, 6-9) | ~40 | recharge atrium; shutter entries (9,7-8),(18,7-8) |
| Robotics | (9-18, 1-5) | ~50 | fab lab + surgery nook; doors "Robotics Lab" (9,3),(9,4),(18,3),(18,4) |
| West corridor | (7-8, 3-12) | ~24 | ring hallway west |
| East corridor | (19-20, 3-12) | ~24 | ring hallway east |
| Bridge | (21-25, 3-13) | ~49 | command, cryo alcove, break nook; doors "Bridge" (21,5),(21,10) |
| Catwalk balcony | (3-6, 2-3) | ~8 | exterior lattice/catwalk balcony with railings, via external airlock (6,3); open to template_noop/space on south & west |

- **Topology:** a ring. West and east corridors link engineering↔bridge along both flanks; the three workrooms hang off the central mech bay (mining north, robotics south). Every interior door stacks a firedoor; every room boundary has both an airlock pair and window segments.
- **Adjacency logic:** mining sits directly above robotics (ore → fabricator pipeline) with the mech bay between them as shared product space; recharge ports face a central 2-tile drive lane; engineering is aft by the engines it maintains; bridge is forward, shuttered off.
- **Entry points:** primary = docking port (13,14) through the cargo blast row (boarders enter the mining dock); secondary = balcony airlock (6,3). Internal flow: dock → mech bay → robotics is a straight north→south spine; corridors allow bypassing the bay entirely.
- **Lint cross-check:** lint's "doors with no through-path" at (21,4) and (25,4-11) are the bridge window/shutter arc (`wX` = window spawner + poddoor shutters) — false positives, verified in source. "Machines" at (12,10),(15,10) are reinforced-window spawners in the mining/mechan-bay wall — false positives. The one real hit: **unreachable 1-tile pocket (5,13)** holding the scrubber-line passive vent (walled on all four sides; works because its north edge is template_noop, but unmaintainable).

## 4. Visual language

- **Floor palette by zone:** `/turf/open/floor/iron/dark` everywhere as the base; bare `plating` in engineering, under all window spawners, and on the balcony; `noslip` yellow for the mech drive lane (10-17, 7-8) and shutter tiles — the single strongest identity cue (bright yellow road through the ship's heart); `carpet/neon/simple/purple` on the bridge proper (22-24, 5-10); `wood` break strips at (22-23, 4) and (22-23, 11).
- **Walls/windows:** `/turf/closed/wall/r_wall` exclusively (72 tiles). Hull glazing via `/obj/effect/spawner/structure/window/reinforced` (full) — bridge nose arc x=25 y=4-11 plus flank windows on the west bridge wall, mining south face (12,10),(15,10), robotics faces (12,5),(15,5) north and (11-12,15-16,1) south; **plasma glass** around the engine heater nook (2,7),(2,8); directional window spawners on the cryopod (22,8) and recharge ports.
- **Decals:** 9.56 decals/10 tiles — `dirt/dust` on nearly every tile; `oil/streak` + `oil/slippery` along corridors and the mech lane; `turf_decal/bot`/`bot_white` parking markers under every machine (silo, ORM, autolathe, suit units, crates); `stripes/box` hazard corners around the mech bay doors (11,6),(11,9),(14,6),(14,9).
- **Lighting:** sparse — 0.70/10 tiles (~17 fixtures); small bulbs in engineering/mech bay, tube lights in rooms; the drive lane itself is unlit (lint: 0 lights in the (10,7) room segment), lit only through the glazing.
- **Clutter/greebles (3.64/10):** tool tables (15,4), bot assemblies (16,4), kirby plant (22,11), safety poster (17,4), vacuum warning sign (7,3), two named pets (cow "Bessie" (23,9), crab "Walter" (23,6)), and an easter egg on the balcony: toy roboticist + tequila bottle (4,3).
- **Density character:** 3.33 objects/floor-tile — a grimy, working garage. Identity = "dirty mech workshop with a yellow test track and an exec-purple bridge"; the dust/oil + plasma-glass + neon-carpet contrast is the hull's signature.

## 5. Modularization assessment

The hull **merits conversion**. It's a coherent mid-size ship (25×14, 228 floor tiles) with unusually clean seams: three self-contained workrooms wrapped around a central atrium, connected by a ring corridor that can serve as the permanent spine. Candidate slots:

| # | Slot | Bounds (x,y) | Size W×H | Current content | Module variants |
|---|---|---|---|---|---|
| 1 | South workshop | (10-17, 1-5) | 8×5 | Robotics fab + surgery | robotics (current) / R&D lab (rdconsole, imprinter, protolathe — boards already in crate at (14,13)) / genetics-cloning bay / medbay (op table already present) |
| 2 | Central atrium | (10-17, 6-9) | 8×4 | Mech recharge bay (4 ports, 4 consoles, shutters) | mech bay (current) / vehicle-mech hangar / cargo warehouse / crew recreation |
| 3 | North dock interior | (10-17, 11-13) | 8×3 | Ore processing + EVA + mess | mining refinery (current) / cargo bay / bar-kitchen (freezer + microwave already there) — keep y=14 blast row + port (13,14) permanent |
| 4 | Engineering core | (2-5, 5-12) | 4×8 | PACMAN farm + SMES + atmos tanks | generator farm (current) / atmos expansion / engine-fuel variant for pure-plasma or pure-electric propulsion |

**Must stay permanent hull:** bridge block (21-25, 3-13) — holds the **sole cryopod (22,8)** and helm (24,7); engine column x=1 plus its fuel loop (2,5)-(4,9); the docking spine — blast row y=14 with port (13,14); both ring corridors (x=7-8, x=19-20) and the balcony (3-6, 2-3).

**Module-boundary hazards:** four id-keyed systems cross room lines and must be namespaced per module (per `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md` pattern): `rechargeshutters` (shutters in slot 2, buttons at (10,9)/(17,6)), `factoryblasts` (row y=14, button (17,13) inside slot 3), `bridgeshutters` (windows x=25/21, button (23,11) in permanent bridge), `exosuitconveyor` (belts + switch both in slot 1 — safe). Pipes/cables crossing slot edges (the layer-4/layer-2 spine runs through every candidate slot) need defined stub connection points.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **Single utility spine:** cable + supply layer-4 + scrubber layer-2 stacked on the same tiles ship-wide (top stats stack, 14×) — one backbone to stub into modules.
- **Glazed department walls:** window spawners between mining↔bay ((12,10),(15,10)) and robotics↔bay ((12,5),(15,5)) — visual connection without airflow/door dependencies.
- **`/preopen` bay shutters with paired buttons** ((9,7-8),(18,7-8); buttons both sides at (10,9),(17,6)) — bay can't trap a mech behind unpowered shutters at roundstart.
- **`bot`/`bot_white` parking decals under machines** — a consistent "machine goes here" grammar mappers can reuse in module templates.
- **Full 12-beacon bot patrol loop** covering every room — cheap, high-value for a robotics ship.
- **Firedoor on every interior airlock; tiny fan on every hull opening** (blast row, balcony (6,3)) — atmosphere discipline throughout.
- **Exterior balcony via external airlock** ((3-6, 2-3)) — cheap character space on template_noop edges.

**Avoid:**
- **Spawn/slot mismatch:** 8 job slots vs 1 cryopod (22,8). Crew spawn exclusively at cryopods in this codebase — a full crew queues through one pod. Match pod count to slots.
- **Jobs without facilities:** geneticists (2), scientists (2) and an RD with no genetics or R&D machines — only loose boards in a crate (14,13); an atmos tech with one canister and one tank (3,5),(5,9). Template `job_slots` must be audited against hull content.
- **Base-type placeholders:** bare `/obj/machinery/computer` at (24,5) (no circuit/UI, `code/game/machinery/computer/_computer.dm:1`) — dead console left in the map.
- **Sealed service pockets:** passive vent at (5,13) is walled in with zero access — functional only because it borders template_noop; unmaintainable and flagged by lint (correctly, this once).
- **Split-brain propulsion:** 4 electric thrusters draw from the same grid the 3 PACMANs charge, while 2 plasma thrusters need the separate fuel loop (4,5)→(4,7)→(2,7-8) — two failure modes to babysit on one small ship; a module program should offer propulsion as a swappable slot (slot 4 above) rather than a hardwired hybrid.
- **Verified lint false positives** (don't trust heuristics blindly): "doors with no through-path" at (21,4),(25,4-11) are window+shutter stacks on the bridge arc; "unusable machines" at (12,10),(15,10) are window spawners. Both are legitimate design, not defects.

## Vibe read (render pass)

Render: `ship_mechaton-1.png` + heuristic lit overlay (`ship_mechaton-1-lit.png`, no wall occlusion).

**Room-by-room mood**
- **Mech bay / drive lane — factory-floor spectacle.** The bright yellow noslip road (10-17, 7-8) is the loudest single feature on the hull, bracketed by hazard-corner decals and the purple-screened recharge consoles. Oil streaks and dust over the yellow read as a *used* test track — working garage, not showroom — and everything else on the ship is composed around this band.
- **Mining dock (north) — intake bay.** Dark iron, bot-decal parking pads under every machine, crate rows, and the 8-wide blast wall looming across the top edge: pure logistics mouth. The mess-corner microwave and freezer crate tucked in here give it a "lunch on the loading dock" working-class note.
- **Robotics (south) — production line with a surgical corner.** Twin fabricators feeding the red-arrowed exosuit conveyor sell the assembly line; the operating table and IV drip in the east nook add a quiet clinical-gothic beat — robots and surgery share one room, and the room doesn't apologize for it.
- **Engineering (west) — boiler room.** The densest pipework on the ship: PACMAN trio up top, SMES row, plasma-glass heater nook glowing by the engine column. Reads as cramped, hot, and maintained-just-enough.
- **Bridge (east) — exec perch with pets.** Neon-purple carpet and wood break strips behind the shuttered nose arc, with Bessie the cow and Walter the crab wandering the command floor. The one soft room aboard, and the pets keep its executive pretension self-aware.
- **Balcony (SW) — the melancholy easter egg.** Exterior catwalk, railings against void, a toy roboticist and a tequila bottle at (4,3). Smallest space, biggest mood.

**Light** — the lit overlay shows flat, thin, workshop-even coverage with no deep shadow pockets; as on kilo/luxembourg, grime (dust + oil), not darkness, carries the age. The study's note that the drive lane itself is unlit cannot be confirmed on this heuristic (no occlusion — neighboring room fixtures wash the lane), so treat lane-gloom as plausible in-game but unproven here.

**Camera moments**
1. Standing on the lane at ~(13,7) looking east or west: the yellow road running wall-to-wall through glazed department walls, recharge ports flanking — the assembly-line vista that defines the ship.
2. The balcony at (4,3): railing, open void, toy and tequila — the loneliest composition in the fleet.

**Contradictions with the study** — none found; "dirty mech workshop with a yellow test track and an exec-purple bridge" verifies exactly. Only the unlit-lane claim is untestable from the overlay (noted above).

**Rules for native-feeling modules**
1. Iron/dark floor on r_wall bones is the base everywhere; yellow noslip is reserved for vehicle traffic. If your module has no mech or cargo path, it gets no yellow — diluting the lane's monopoly kills the ship's focal point.
2. Follow the placement grammar: every machine parks on a bot/bot_white decal, and any wall facing the central atrium is glazed — modules must preserve sightlines into the bay, never blank-wall it.
3. Weather with dust and oil (never blood), streaked along traffic paths; keep lighting sparse small fixtures; firedoor every interior airlock and tiny-fan every hull opening, matching the hull's atmosphere discipline.

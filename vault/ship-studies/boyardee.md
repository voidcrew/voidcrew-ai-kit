# Ship Study — Boyardee-Class (ship_boyardee.dmm)

## Identity & role

- **Class/name:** "Boyardee-Class Type Entertainement Vessel" [sic — misspelling is verbatim], template `/datum/map_template/shuttle/voidcrew/bogardee` in `voidcrew/mapping/shuttles/boyardee.dm`. Note the path says `bogardee` while the suffix/map say `boyardee`; the docking-port definition carries the comment `// I'm not correcting this, it's funny.` (`voidcrew/mapping/shuttles/boyardee.dm:43`).
- **Unlock cost:** `part_requirements = list(PART_CLASS_MISC = 1)` — 1 misc-class ship part (`PART_CLASS_MISC` defined in `code/modules/ship_purchase/ship_economy_database.dm:24`; consumed by `code/modules/ship_purchase/ship_catalog_ui.dm`).
- **Crew complement:** 7 slots, all `JOB_CAT_SERVICE`: 1× Clown (`officer = TRUE` — the Clown is the ship's officer/captain), 2× Cook, 1× Bartender, 1× Janitor, 2× Botanist (`boyardee.dm:7-39`).
- **Role:** a flying restaurant/bar. The layout serves this directly: the single largest zone is the Bar/dining room (93 open tiles, center of hull), the kitchen doubles as the bridge (its area is literally named "Kitchen-Bridge", `boyardee.dm:63-65`), and the helm console sits in the kitchen's east corner. Botanists + botanical chemistry feed the kitchen; the janitor runs a trash-launch system.
- **NPC ship:** no — no references to `boyardee`/`bogardee` under `voidcrew/modules/npc_ships/`.
- **Sibling variant:** `voidcrew/mapping/shuttles/boyardee_b.dm` ("Type B", suffix `boyardee_b`, different map) swaps the 2 Botanists for 2 Security Officers and adds Armory/Vault/Medbay areas. Not this hull, but proof the hull concept already exists in two trims.
- **Size:** 29×19 grid, 366 floor tiles, 124 wall tiles (per provided stats; matches my parse: 418 open + 126 closed including 63 `/area/template_noop` padding tiles).

## Systems inventory

All coordinates are BYOND (x right, y up, origin 1,1 bottom-left), verified from the TGM source.

- **Mobile docking port:** 1× `/obj/docking_port/mobile/voidcrew/bogardee` at (1,14), dir=4, west edge; template sets `port_direction = 2`, `preferred_direction = 4`. Sits on the outer airlock of the docking vestibule.
- **Cryopods (spawn points):** 2× `/obj/machinery/cryopod` at (10,3) and (10,4), Service Quarters, plus `/obj/machinery/computer/cryopod` at (10,7). Cryopods self-register into `linked_ship.spawn_points` (`voidcrew/modules/cryo/machine.dm:19-22`); joining picks a random pod (`voidcrew/edits/mobs/new_player.dm:142`). **Flag: 2 pods for 7 job slots** — fine for staggered joins, a bottleneck for simultaneous ones.
- **Helm/ship consoles:** 1× `/obj/machinery/computer/helm` at (28,10) dir=8 (Kitchen-Bridge), 3× `/obj/structure/chair/comfy/shuttle` at (27,9-11), blue tile decals under the console strip; 1× `/obj/machinery/computer/helm/viewscreen` at (10,11) in the bar lounge (wall screen). 1× `/obj/machinery/requests_console` at (27,12) with `department = "Cockpit"`, `announcementConsole = 1`. An anchored empty `/obj/structure/frame/computer` at (28,11) is decor. pAI card on the helm tile.
- **Engines/thrusters:** 5 on the west wall of maintenance: 3× `/obj/machinery/power/shuttle_engine/ship/electric` at (2,7),(2,8),(2,9) and 2× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` at (2,5),(2,6). Fuel chain: `/obj/machinery/atmospherics/components/tank/plasma` (8,3) → digital valve (8,4) → orange manifold line (8,5),(7,5),(6,5) → pump (5,5) → (4,5),(4,6) → 2× `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` at (3,5),(3,6) behind plasma windows.
- **Power chain:** 4× `/obj/machinery/power/smes/engineering` at (3,7),(3,8),(3,9),(8,6) with 4× `/obj/machinery/power/terminal` at (4,7),(4,8),(4,9),(7,6); 1× `/obj/machinery/power/port_gen/pacman` at (7,8) with 5-sheet plasma stack; 11× APCs (auto_name, one per room); 100 cable tiles. **Flag: no permanent wired generation** — no engine-driven generator, solars, or RTG; the ship runs on precharged SMES plus a portable PACMAN.
- **Atmospherics:** distro sourced by 3× `/obj/machinery/atmospherics/components/tank/air` at (2,11),(3,11),(5,9) via pumps (3,13) and (5,7) (layer4); 12× `vent_pump/on/layer4` + 4 special vents (siphons at (2,15),(4,3), plain layer2/layer4 at (5,3),(2,14)); 12× `vent_scrubber/on/layer2`; 11× air alarms; every room ≥4 tiles has vent+scrubber per the lint table (verified: the universal `supply/layer4 + scrubbers/layer2` manifold stack is the map's #1 object stack, 22×). 1× passive vent at (21,19) on airless engine turf in the trash-launch duct. Waste loop and the `/obj/machinery/atmospherics/pipe/smart/manifold4w` grid cover the whole hull.
- **External airlocks:** west docking vestibule — outer 2× `/obj/machinery/door/airlock/external` (1,14),(1,15), vent-equipped vestibule tiles x2-3 (vent (2,14), siphon vent (2,15)), inner 2× `/obj/machinery/door/airlock/external/glass` (4,14),(4,15). South maintenance skirt: 2× `/obj/machinery/door/airlock/external` at (3,3),(6,3), bare — **no fans, no vestibule** (vent-the-room risk). **Atmos fans:** only 3× `/obj/structure/fans/tiny`, all on the cargo blast-door tiles (21,18),(22,18),(23,18).
- **EVA/emergency gear:** 3× suit storage units — `/obj/machinery/suit_storage_unit/standard_unit` at (2,16) (reception) and (21,15) (cargo), `/obj/machinery/suit_storage_unit/mining/eva` at (20,15); oxygen tank dispenser (22,15); 4× extinguisher cabinets; 8× fire alarms; 15× firedoors (nearly every interior door has one); medkits at (13,7),(17,13),(8,10), advanced at (18,8).
- **Defenses:** no turrets, no weapon lockers. Bartender's `/obj/item/gun/ballistic/shotgun/doublebarrel` in the bar closet (18,8). Shutter network: 35 poddoors total — 22× id `"windowlockdown"` and 9× id `"bridgelockdown"`, all stacked on `/obj/effect/spawner/structure/window/reinforced` (31 window+poddoor tiles), 3× id `"cargoblastdoors"` at (21-23,18), 1× `/obj/machinery/door/poddoor/shutters` id `"boyardeejanitor"` at (26,17). Buttons: 3× on the bridge table (27,12) (Window Lockdown / Blast Door Control / Bridge Lockdown), cargo blast button (23,17), janitor shutter buttons (25,15),(27,16).
- **Service machinery:** kitchen — microwave (21,13), deepfryer (20,12), processor (20,11), grill (26,13), CondiMaster (20,8), dinnerware vendor (26,7), chef wardrobe (25,7), donkpocket spawner (24,11); coldroom — gibber (15,6), meat freezer (17,5), fridge (17,3), icecream vat (16,3); **no oven/stove/griddle/range anywhere** (verified by census). Bar — Boozeomat all-access (18,9), drinks dispenser (18,12), beer dispenser (18,11), shaker/rag, reagent grinders (18,9),(23,11), 3 poker tables with 4 card decks + dice. Hydro — 6× constructable trays (19-24,3), seed extractor (25,5), biogenerator (21,6), MegaSeed vendor **at (13,5) in the Service Quarters** (misplaced — see §6), tool crate (25,3). Botanical chem — chem dispenser (27,5), ChemMaster (28,5), chem heater (28,3), chemical closet (27,3), safety shower + curtain (26,5). Janitor — ridden janicart + key (27,16), mop-bucket cart/belt/watertank/trash bag (28,15), jani wardrobe (28,18), disposals: 3 bins (13,6),(15,8),(19,14) feeding a trunk line to `/obj/structure/disposaloutlet` (27,19) + conveyor run (24-26,19) with oneway switch (23,19) that flings trash off the north edge. Mining nook — ore redemption machine (24,17), ore box (25,15), 2× each of silver pickaxe/ore bag/hardhat/adv scanner/GPS at (19,15). Other — autolathe (8,8) + tool racks (6,8),(6,9) with cell charger; Runtime the cat + dogbed at (27,15); observer-start landmark (12,5).
- **Missing essentials:** none critical — docking port, cryopods, helm, engines, SMES/APCs, full atmos loop, air alarms, firedoors all present. Thin spots: only 2 cryopods, PACMAN-only generation, 3 EVA suits for 7 crew, no shower in the restroom (only the chem-annex safety shower at (26,5)).

## Layout structure

Open-plan hub-and-spoke: the Bar is the hub; everything routes through it. Maintenance is a utility spine along the south-west, separated from public space.

| Zone | Bounds (x,y) | Open tiles | Function |
|---|---|---|---|
| Reception | 1-8, 10-18 | 33 | Docking vestibule, waiting chairs, 1 SSU, restroom access |
| Bar | 9-19, 7-18 | 93 | Dining room, bar counter (x18), poker nook, lounge w/ viewscreen |
| Kitchen-Bridge | 20-29, 7-13 | 64 | Kitchen west/center; bridge strip x27-29 (helm 28,10) |
| Cargo Bay | 19-25, 13-19 | 30 | ORM/mining nook, EVA SSUs, blast-door pad north |
| Janitorial | 23-29, 14-19 | 16 | Janitor gear, trash-launch duct (y19), Runtime |
| Hydroponics | 19-25, 2-7 | 29 | 6 trays, seed/biogen worktables |
| Botanical Chemistry | 26-29, 2-6 | 10 | Chem dispenser/master/heater, safety shower |
| Coldroom | 14-18, 2-6 | 11 | Gibber, freezers, icecream |
| Service Quarters | 10-14, 2-7 | 25 | 2 cryopods, 3 curtained bunks, cryo console, radio crate |
| Restroom | 4-8, 10-13 | 8 | Toilet, 2 urinals, sink, mirror |
| Maintenance | 2-9, 1-10 | 47 | Engines, SMES/PACMAN, fuel line, air tanks, autolathe |

Corridor topology and adjacency choices:

- **Entry points:** west docking vestibule (1,14-15) — the only "front door"; two bare maintenance airlocks (3,3),(6,3) on the south skirt; the cargo blast-door pad (21-23,18) on the north edge doubles as the mining EVA exit.
- **Internal flow:** reception → bar via doors at (8,11) and (9,12); bar → kitchen via (19,10); bar → quarters/coldroom/hydro via (12,8) and the open south edge; kitchen ↔ cargo via glass airlocks (23,14),(24,14); cargo ↔ hydro via glass airlocks (23,6),(24,6); maintenance connects via hatch (9,5) to quarters and (9,12) area to the bar/reception side.
- **Notable adjacency failure:** the Kitchen (y7-13) never touches its Coldroom (y2-6) — the bar's y7 strip separates them. Coldroom freezer doors open to the Quarters (15,4) and Hydroponics (18,4), so the cook's fridge run goes through two other departments.
- Hydroponics sits directly south of Cargo (glass-door pair), giving botanists a freight path; botanical chemistry is tucked behind a windoor (26,4) at hydro's east edge.
- The bridge is a 3-tile-wide strip on the kitchen's east wall with a window arcade facing space (x29 y8-12 is window+`bridgelockdown` poddoor over `template_noop`), reachable only through the kitchen — appropriate for the joke ("the cook flies the ship").

## Visual language

- **Floor palette per zone:** Bar = dark iron (41) cut with red neon carpet (24) and wood (22) — restaurant warmth on a spaceship base. Kitchen = white/dark iron checkerboard (18/20) over plain iron (17). Quarters = wood (12) + red neon carpet (10). Hydroponics/cargo/entrance = iron + dark iron with plating service runs. Coldroom = freezer iron + dark iron inside heavy walls (11 closed of 22). Maintenance = bare plating (34) + airless plating skirt (10). 61 `/turf/template_noop` tiles pad the hull outline.
- **Walls/windows:** interior `/turf/closed/wall`, reinforced `r_wall` around maintenance/engine room and the hull perimeter. 31 full-tile reinforced-window spawners + 13 directional window spawners; the signature move is the **poddoor-over-window stack** (31 tiles) giving lockdown shutter arcs on the bar's north face, the quarters/hydro south face, and the bridge's east arcade.
- **Decals/trim:** 3.31 decals/10 tiles — `turf_decal/tile/neutral` edge trim framing table rows and seating, `/box` under machines and closets, warning `stripes` at blast doors and buttons, blue `tile/blue` corner decals marking the helm strip. Tables paired with salt+pepper shakers (4 sets) are a repeating motif.
- **Lighting:** sparse (0.57/10 tiles; 21 fixtures) — tube lights in public rooms, small bulbs in maintenance/reception; the mood lighting suits the diner theme but leaves maintenance dim.
- **Clutter/greeble habits:** 3.36 clutter/10, heavily tabletop-oriented: card decks (syndicate/kotahi/CAS), dice, desk bells (6,16),(22,10), fountain pen + folder + green lamp on the cryo desk, megaphone, phone, radios (a 6-radio crate at (13,7)), condiment trios. 1.23 pixel-nudged atoms/10 (condiments, intercoms, light switches).
- **Identity:** a themed family restaurant that happens to fly — neon-carpet dining room, poker corner, curtained bunks behind the kitchen, ship's cat in the janitor bay, and the cockpit literally between the deep fryer and the chem closet. The helm-in-kitchen gag plus the deliberate `bogardee`/`boyardee` misspellings are the hull's personality.

## Modularization assessment

This is a coherent mid-size hull (366 floor tiles) with complete systems — it merits modular conversion, with the caveat that its comedy identity (bar hub + kitchen-bridge) should stay fixed.

**Must stay permanent hull:**

- Docking spine: reception + vestibule x1-8 y10-18, including the mobile docking port (1,14) and inner/outer airlock pairs.
- Engine/power/atmos core: maintenance x2-9 y1-10 (all 5 thrusters, SMES bank, PACMAN, plasma fuel line, air tanks, autolathe).
- Bar hub x9-19 y7-18 — the ship's identity and sole circulation hub.
- Kitchen-Bridge x20-29 y7-13 — contains the only helm console (28,10), lockdown button cluster (27,12), and kitchen anchor machines.
- Service Quarters x10-14 y2-7 — contains the **sole cryopods** (10,3),(10,4) and cryo console; per program rules the spawn point stays permanent.

**Candidate slots (5):**

1. **Hydroponics bay** — x19-25 y2-7, 7×6 (36 area tiles). Existing anchors: 6 trays, seed extractor, biogenerator. Variants: standard garden (current), kitchen-garden/mushroom focus, xenoflora/exotic seeds, ranch/chicken pen.
2. **Botanical chemistry annex** — x26-29 y2-6, 4×5 (20 tiles). Variants: botanical chem lab (current), brewery/distillery (pairs with the bar), smoke-shop, medical chem lab for a support trim.
3. **Coldroom** — x14-18 y2-6, 5×5 (22 tiles). Variants: walk-in freezer (current), butcher/meat locker with gibber focus, fermentation cellar, ice-cream parlor store.
4. **Cargo bay** — x19-25 y13-19, 7×7 (40 tiles), with its own space-facing blast pad (21-23,18) + fans. Variants: mining/refining bay (current: ORM + mining SSUs), trade depot with escrow counters, secure vault, small hangar/mech bay.
5. **Janitorial/trash-launch bay** — x23-29 y14-19, 7×6 (25 tiles), self-contained behind shutters (26,17). Variants: custodial + disposals launch (current), laundry/wardrobe services, recycling/composting plant feeding hydroponics.

Slot boundaries align cleanly with existing firedoor/airlock seams (x18/x19 glass airlock pairs, the (12,8)/(19,10) bar doors, the (26,4) windoor), and each candidate zone already has its own APC + vent + scrubber, so module plumbing can tie in at the zone edge manifolds.

## Patterns worth copying / anti-patterns

**Worth copying:**

- **Manual docking vestibule:** outer airlocks (1,14-15), 2-tile vent-equipped vestibule (vents at (2,14),(2,15)), inner glass airlocks (4,14-15) — a cycle-capable entry with zero controllers, cheap for any module's docking face.
- **Shutter-based defense:** poddoor + reinforced-window-spawner stacks (31 tiles) grouped under two ids (`windowlockdown`, `bridgelockdown`), all fired from one 3-button cluster on the bridge table (27,12). Whole-hull lockdown with no turrets — right-sized for a service ship.
- **Cargo launch pad done right:** blast doors (21-23,18) with tiny fans *on the same tiles*, warning stripes, and duplicate buttons in cargo (23,17) and on the bridge (27,12). Contrast with the bare maintenance airlocks (below).
- **Trash-launch flavor system:** disposals bins → trunk → outlet (27,19) → conveyor run (24-26,19) with oneway switch (23,19) ejecting trash past the hull edge on airless engine-turf ducting with a passive vent (21,19). Memorable, functional, self-contained — an ideal module exemplar.
- **Room-coverage discipline:** 11 APCs / 11 air alarms / 8 fire alarms across 11 rooms; lint confirms vent+scrubber in every room ≥4 tiles; 15 firedoors on essentially every interior doorway.
- **Identity through clutter:** salt/pepper pairs on dining tables, themed card decks, desk bells, a green lamp on the cryo desk — cheap, high-character theming the program should encourage in module dressing.

**Anti-patterns (verified):**

- **Spawn deficit:** 2 cryopods vs 7 job slots — `spawn_points` only has 2 entries for a full crew join wave.
- **No real generation:** only a PACMAN portable (7,8) behind the SMES bank; ship power decays with use. A module program should treat "wired generation" as a required-part check like APCs.
- **Kitchen capability gap:** 2 Cook slots but no oven/stove/griddle — microwave (21,13), deepfryer (20,12), grill (26,13), processor (20,11) only. Job slots without full facilities.
- **Coldroom/kitchen divorce:** freezer doors open to Quarters (15,4) and Hydroponics (18,4); the kitchen proper is separated from its coldroom by the bar's y7 strip.
- **Misplaced vendor:** MegaSeed vendor at (13,5) sits in the Service Quarters on wood flooring, ~8 tiles and one department away from the hydroponics bay it serves.
- **Bare external airlocks:** (3,3) and (6,3) on the maintenance skirt have no fans or vestibule — opening them vents maintenance (the entrance vestibule shows the mapper knew better).
- **Legacy naming hazards:** template path `bogardee` vs suffix/map `boyardee` (kept deliberately as a joke), display-name typo "Entertainement", and generic poddoor ids `windowlockdown`/`cargoblastdoors` that would collide if two modular hulls with the same ids ever shared a z-level — module DMMs should namespace ids (the hull's own `boyardeejanitor` shutter id is the good example).
- **Climb-only counter tiles:** (23,10) and (24,10) are ringed on all four sides by tables/machines (verified neighbors) — the phone, GPS, intercom, and `/obj/item/areaeditor/shuttle` there require table-climbing to retrieve.
- **Floating wall-mounts (cosmetic):** newscaster (21,12) over open floor at (21,11); extinguisher cabinets at (20,9)/(20,8) mounted against the CondiMaster rather than walls.
- **Dead pocket:** (3,1),(4,1) — two airless plating tiles sealed behind r_walls (3,2),(4,2); harmless hull skirt, but the kind of orphaned geometry a module cutter should prune.
- **Lint false positives confirmed as non-issues:** the 13 "door has no clear through-path" flags are all poddoor-over-window shutters (e.g. (6,17),(25,2),(28,7-13),(29,8-12)); the bar-stool "mount has no wall" flags at (12,12),(13,11),(14,11) are freestanding stools; "machine at (8,8) unusable" is wrong — (9,8) is open floor.

## Vibe read (render pass)

From `data/minimaps/ship_boyardee-1.png` + heuristic lit overlay `ship_boyardee-1-lit.png` (no wall occlusion).

- **Bar/dining hub (x9-19, y7-18)** — the render sells the flying-restaurant premise immediately: warm brown wood and red neon carpet islands over dark iron, red upholstered stools clustered around set tables (food, condiments), booth seating and a sofa lounge on the west side, poker nook to the south. Going for: festive, kitschy, family-diner warmth — and it works, because it is the only saturated warm zone on the hull; everything around it is gray.
- **Kitchen-Bridge (x20-29, y7-13)** — white/dark checkerboard floor with machines ringing the walls and food scattered mid-prep. Reads as bright cafeteria back-of-house, slightly more sterile than "greasy diner"; the blue-tile helm strip at x27-28 with its three shuttle chairs is a genuinely funny sight gag on the render — a cockpit sharing a room with a deep fryer, exactly as designed.
- **Reception (x1-8, y10-18)** — cold municipal lobby: plain gray iron, waiting chairs, restroom stalls visible; the tonal airlock between space and the party inside. Its blandness is doing work — it makes the bar's color hit harder.
- **Maintenance (x2-9, y1-10)** — dense exposed red/blue/yellow/orange pipework, the white SMES battery bank and thruster blocks on the west wall. The lit overlay shows this as the dimmest region; going for: cramped greasy underdeck, deliberately unglamorous.
- **Service quarters (x10-14, y2-7)** — wood + red carpet continuing the bar palette in miniature, curtained bunks and the two cryopods; cozy staff bunkroom rather than barracks.
- **Coldroom / hydroponics / chem strip (south, y2-6)** — a functional back-lot: freezer blue-white, then a green tray row, then the little chem annex. Utilitarian and tidy, no theatrics.
- **Cargo + janitorial corner (x19-29, y13-19)** — hazard stripes, blast pad, the trash conveyor duct along y19 and the janicart; industrial service corner with one warm note (Runtime's dogbed at (27,15)).

**Camera moments:** (1) stepping through the reception door at (8,11) facing east — gray lobby gives way to red carpet, stool rows and the glowing bar counter at x18; the ship's reveal shot. (2) sitting in the helm chair at (27,10): fryer and grill in the same frame as the starfield window arcade behind the bridge-lockdown shutters — the hull's whole joke in one composition.

**Contradictions with study:** none found; floor palette, decal trim, sparse tube lighting and clutter claims all confirm on the render. One shading note: §Visual language frames the kitchen as part of the diner warmth, but on the render the checkerboard reads closer to bright institutional cafeteria — the warmth lives entirely in the bar/quarters wood-and-carpet zones.

**Rules for module authors:**
1. Warm materials (wood, red neon carpet) are reserved for guest-facing and crew-living space; back-of-house stays gray iron/plating with exposed utilities. Do not leak carpet into service rooms or plating into the dining hub.
2. Set-dress every horizontal surface: salt/pepper pairs, card decks, desk bells, condiments. An empty table is off-theme on this hull.
3. Any hull-facing wall in a module must carry the poddoor-over-window lockdown stack, and new shutter ids must be namespaced (`boyardee_*`) — the hull's generic `windowlockdown` id is the anti-pattern, not the example.

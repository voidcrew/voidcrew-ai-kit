# Ship Study — Meta-class Freighter (`ship_meta.dmm`)

Subject: `_maps/voidcrew/ships/ship_meta.dmm` (26×17 = 442 tiles; 276 floor, 131 wall, 35 noop — matches `meta_stats.txt`), template `voidcrew/mapping/shuttles/meta.dm`. All coordinates BYOND (x right, y up, origin 1,1 bottom-left), verified against the TGM source; counts computed by expanding every grid key.

## 1. Identity & role

- Class: `/datum/map_template/shuttle/voidcrew/meta`, name "Meta-class Freighter", suffix `meta` (`meta.dm:1-4`). Unlock cost `part_requirements = list(PART_CLASS_TRADE = 3)` — a mid-tier trade-class hull (`meta.dm:5`).
- Crew: 10 slots (`meta.dm:7-51`) — Captain ×1 (officer), Quartermaster ×1, Medical Doctor ×1, Station Engineer ×1, Cook ×1, Shaft Miner ×2, Assistant ×3.
- Role: a self-sufficient trading freighter. The layout serves it directly: a huge central cargo hold (88 tiles, ~40% of all floors) with 5-tile-wide blast-door loading bays on both beam sides; a bridge at the bow (east) with a floor-to-ceiling window wall; engine pods at the stern (west); a crew block (dorms, bar/cafeteria, kitchen, hydroponics) between hold and bridge so crew live "above the shop".
- The mining/economy jobs are backed by hardware: ore redemption machine (11,3), mining-gear crate (6,3), cargo console (13,9). The Medical Doctor has **no medbay** — only a medical crate (12,2); see §6. The name and compartment mix are a shrunken homage to MetaStation.

## 2. Systems inventory

- **Mobile docking port**: 1 × `/obj/docking_port/mobile/voidcrew/meta` at **(18,17)**, dir=2, inside the main airlock on the north hull edge. Template: `port_direction = 8` (WEST; per `code/modules/shuttle/mobile_port/mobile_port.dm:36-37` WEST = the port sits on the ship's port side — consistent with the north edge given engines point the nose east) and `preferred_direction = 2` (SOUTH, travel-animation direction only, `mobile_port.dm:34-35`).
- **Player spawns**: zero `/obj/effect/landmark` in the map. Voidcrew spawns crew at cryopods: the docking port keeps `var/list/obj/machinery/cryopod/spawn_points` (`voidcrew/mapping/docking_port/_docking_port.dm:22`), cryopods self-register (`voidcrew/modules/cryo/machine.dm:21`), join code picks one at random (`voidcrew/edits/mobs/new_player.dm:142`). This hull has exactly **1 × `/obj/machinery/cryopod` (25,14)** plus its console `/obj/machinery/computer/cryopod` (24,14) — one spawn point for 10 crew.
- **Helm / ship consoles**: 1 × `/obj/machinery/computer/helm` (23,9, bridge, dir=8 facing chairs at x=22); 2 × `/obj/machinery/computer/helm/viewscreen` wall relays at (17,11) cafeteria and (7,7) engineering. Also: `/obj/machinery/computer/voidcrew_cargo` (13,9), `/obj/machinery/computer/bank_machine` (23,8), `/obj/machinery/rnd/server/ship` (23,10), power monitor `/obj/machinery/computer/monitor` (5,3), `/obj/machinery/turretid` (22,10, lethal, unlocked), holopad (17,9).
- **Engines/thrusters**: 4 total, all on the west edge x=1, dir=4, on `/turf/open/floor/plating/airless`: 2 × `/obj/machinery/power/shuttle_engine/ship/electric` (1,15),(1,3) and 2 × `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` (1,14),(1,4). Each pair sits in its own 17-tile pod room with a `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` (2,14),(2,4) behind reinforced plasma windows (the heater feeds the fueled engines, `voidcrew/modules/shuttle/engine/fuel.dm`). Exhaust: `/outlet_injector/on/layer4` (1,3) and a `/passive_vent/layer2` on a 1-tile space-exposed porch (6,1).
- **Power chain**: 3 × `/obj/machinery/power/smes/engineering` at (2,15),(2,3),(3,5) (the last starts `charge = 1e6`); 3 × `/obj/machinery/power/terminal` (3,15),(3,4),(3,3); backup `/obj/machinery/power/port_gen/pacman` anchored (3,2) with 10 plasma sheets in a crate (4,2); 76 `/obj/structure/cable` tiles; 6 × APCs — engineering (5,3), cargo (9,7), cafeteria (16,11), kitchen (19,3), bridge (20,10), dorms (23,13).
- **Atmospherics**: 71 hidden layer-4 supply smart-manifold tiles, 74 layer-2 scrubber tiles; 16 × `/vent_pump/on/layer4`, 15 × `/vent_scrubber/on/layer2`; 7 × `/obj/machinery/airalarm` at (6,8),(9,6),(13,12),(18,10),(19,5),(21,10),(22,14). Air source: `/components/tank/air` (3,13) plus spare `/canister/air` (5,11) and `/canister/oxygen` (3,16) on a visible portables connector. Engine fuel: `/components/tank/plasma` (4,16) → gas pump "engine fuel pump" (4,15) → 17-tile orange manifold line (spine x=6, y4–14, branches along y=4 and y=14) → both heater tanks.
- **Gravity**: no generator — none needed; `/area/shuttle` sets `default_gravity = STANDARD_GRAVITY` (`code/game/area/areas/shuttles.dm:9`).
- **External airlocks (+fans)**: 10 × `/obj/machinery/door/airlock/external`, each with a `cyclelink_helper` (10 total): main 3-tile lock (18,17 outer/docking → 18,16 chamber with vacuum sign+vent → 18,15 inner) into dorms; west engineering lock (3,9)–(4,9)–(5,9); kitchen south lock (16,1)–(16,2)–(16,3); plus 4 singles reused as internal doors — (7,14),(7,4) cargo↔engine pods, (15,14) cargo↔dorms, (15,4) cargo↔kitchen. 10 × `/obj/structure/fans/tiny`, all under the cargo loading poddoors at (9–13,17) and (9–13,1).
- **EVA / emergency gear**: 1 × `/obj/machinery/suit_storage_unit/standard_unit` (16,15); 3 × anchored `/obj/structure/closet/emcloset` (6,15),(5,7),(18,13); 1 × full firecloset (14,15); internals crate with 2 O2 tanks + 2 breath masks (9,12); `/obj/structure/tank_dispenser/oxygen` (14,3); breath-mask rack (14,5); space heater (7,9); 15 firedoors; 10 fire alarms.
- **Blast doors**: 33 poddoors in four id groups — `whiteship_port` ×5 (9–13,17), `whiteship_starboard` ×5 (9–13,1), `whiteship_windows` ×16 (window bays), `whiteship_bridge` ×7 (bridge bow wall) — driven by 8 door buttons: a 4-button cluster on the bridge (22,8) and duplicated port/starboard buttons at (9,16),(13,16),(9,2),(14,2).
- **Defense**: 6 × `/obj/machinery/porta_turret/centcom_shuttle/weak` embedded in corner hull walls (5,17),(5,1),(26,16),(26,13),(26,5),(26,2), slaved to the bridge turretid (22,10).

## 3. Layout structure

Room partition (flood-fill on the grid; walls/doors/window-bays as boundaries):

| Room | Bounds | Tiles | Function |
|---|---|---|---|
| Cargo Bay | x8–14, y2–16 | 88 | central hold (lint: 85, heuristic) |
| Cafeteria/Bar | x15–18, y7–11 | 20 | mess + bar |
| Engine pod NW | x1–6, y13–16 | 17 | SMES, heater tank, plasma engine pair |
| Engine pod SW | x1–6, y2–5 | 17 | SMES ×2, PACMAN, autolathe, engine pair |
| Kitchen | x18–21, y2–6 | 15 | galley (+4-tile nook x16–17,y4–5) |
| Eng. atrium | x5–7, y7–11 | 12 | workroom linking both pods |
| Bridge | x20–23, y8–10 | 12 | command (5×5 shell x19–24,y7–11) |
| Hydroponics | x23–25, y2–5 | 10 | 4 trays + seed vendor |
| Dorms corridor/cryo | x20–25, y13–14 | 8 | laundry, cryopod, APC |
| Dorms west wing | x16–18, y13–15 | 7 | SSU, racks, main airlock |
| Cabin 1 / Cabin 2 / Restroom | (20–21,16) / (23–24,16) / (20–21,12) | 2 each | private cabins, washroom |

- Corridor topology: a west→east spine — engine pods (stern) → atrium → hold → service block → bridge (bow). The atrium ties the pods together through "Engineering" airlocks (6,12),(6,6); the hold is crossed by two white utility aisles at y=14 and y=4 carrying cable+supply+scrubber lines; the east block stacks dorms (y12–17) over cafeteria (y7–11) over kitchen/hydro (y1–6), linked by "Bar" doors (17,12),(17,6) and "Kitchen"/"Hydroponics" doors (18,4),(22,4).
- Entry points: main airlock (18,15–17) into dorms (spawn → quarters in 2 tiles); kitchen south lock (16,1–3); engineering west lock (3–5,9); cargo poddoor bays (freight, not personnel); 4 cargo-side external airlocks as internal shortcuts.
- Adjacency choices that work: cryo/dorms directly inside the main airlock; cafeteria sandwiched between dorms and kitchen with hydroponics beside the kitchen (cook grows own produce); cargo console (13,9) at the hold's center overlooking both loading bays; SMES/terminals one tile from their engines; bridge looking east through the bow window wall.

## 4. Visual language

- Floor palette per zone: `/turf/open/floor/iron/dark` ×78 (hold, bridge, atrium accents), `/plating` ×77 (engineering, airlocks, window bays), `/iron/white` ×62 (cargo utility aisles, dorms, pipe spine), `/iron` ×50 (cafeteria, kitchen), `/iron/freezer` ×3 (restroom), `/plating/airless` ×6 (engine beds, exhaust porch). Walls: `/titanium/nodiagonal` ×105 with `/titanium` ×26 reserved for corners/turret walls.
- Decals/trim: 114 turf decals (13.7 per 10 tiles, stats) — `box/corners` storage pads across the hold; `arrows` feeding the loading bays; 4-piece `tile/neutral` threshold mats at doors; `tile/bar/diagonal_centre` under every bar table; `tile/blue` command accents on the bridge; `tile/green` zoning hydroponics; `stripes` under terminals; `trimline/neutral/warning` at the SSU; `bot` markers under machines.
- Lighting: 30 fixtures (1.09 per 10 tiles — dim); small bulbs in dorms/crew spaces, full tubes in the hold and corridors, mostly wall-directionals.
- Clutter/greeble: 4.49 items/10 tiles, 3.12 pixel-nudged atoms/10 — hand-offset table dressing (bean cans (11,16), bar bottles (15,7),(16,7), plates/forks (16,11)). Grime is the signature: 263 cleanables, nearly one per floor tile — `dirt/dust` everywhere plus blood, oil and `/obj/effect/decal/remains/human` (4,14) in engineering. The hull reads as a worn, working freighter.
- Signature motifs: 23 reinforced-shuttle-window spawners each paired with a poddoor (window bays with shutters), vacuum-warning signs at every lock/bay, contraband posters pixel-offset in bar and cryo, turrets sunk into corner walls.

## 5. Modularization assessment

Existing pattern (`ship_scarab_a.dmm`): a `/obj/modular_map_root/ship_upgrade{key=...}` sits on a plating floor inside the slot's area (e.g. `scarab_cargo`, `scarab_med`); modules are separate DMMs anchored by `/obj/modular_map_connector` on `/area/template_noop` (`MAPPER_GUIDE.md`). `meta.dm` currently defines none of `has_upgrade_slots` / `upgrade_slot_ids` / `available_themes` — all would need adding.

**Must stay in the permanent hull**: bridge x19–24,y7–11 (helm, RnD server, bank console, turretid, and the 4-button blast-door cluster — all ship-wide systems terminate here); both engine pods and the x=6 orange-fuel/atrium spine with SMES/terminals/PACMAN; the docking airlock (18,15–17); the cable net and the y=4/y=14 pipe aisles crossing the hold; the poddoor bays and their buttons/fans.

**Candidate slots** (bounds wall-inclusive, W×H):

1. **Hydroponics** — x22–25, y2–5 (4×4, 10 floor). Self-contained: one door (22,4), one vent (24,4), wall-smartfridge (22,3). Variants: hydroponics (default), cargo annex, armory, brig.
2. **Kitchen** — x18–21, y2–6 (4×5, 15 floor) + nook (16–17, y4–5). Variants: galley (default), medbay (gives the Doctor a workplace), science lab, lounge.
3. **Cafeteria/Bar** — x15–18, y7–11 (4×5, 20 floor). Variants: mess/bar (default), dormitory annex (fixes the 10-crew/2-bed gap), medbay, trade-market stalls matching the TRADE theme.
4. **Cabins row** — Cabin 1 (20–21,16) and Cabin 2 (23–24,16), each 2×1 micro-modules. Variants: officer cabin, storage closet, brig cell, second washroom.
5. **Restroom** — (20–21,12), 2×1 micro. Variants: washroom (default), shower room, laundry (the washing machine at (24,13) could migrate here).
6. **Cargo pad loadouts** — two floor pads inside the hold: north pad x9–13, y15–16 (5×2) and south pad x9–13, y2–3 (5×2), currently crates-only floor. Variants: mining loadout (default — ORM (11,3) + mining crate (6,3)), medical supply cache, munitions, empty.

Cautions for slot authors: do not let module bounds swallow the utility aisles (y=4, y=14), the x=8/x=14 pipe columns, or the 4 external airlocks embedded in the hold walls; every module needs its own vent+scrubber coverage (the 13-tile atrium-adjacent rooms in `meta_lint.txt` already show missing APC/vent entries); preserve APC coverage per room (6 APCs today, one per area).

## 6. Patterns worth copying / anti-patterns

**Copy:**

- Window-bay idiom: 23 × (reinforced-shuttle-window spawner + poddoor) grouped under one button id (`whiteship_windows`, `whiteship_bridge`) — space views with one-click breach safety; the 7-wide bow window wall (23–24,7–11) is the bridge's centerpiece.
- 3-tile airlock chambers — outer door → chamber with vacuum sign + vent + plating → inner door — at (18,15–17), (16,1–3), (3–5,9); all 10 external doors cyclelinked.
- `/obj/structure/fans/tiny` under every freight poddoor (10×) to blunt atmos loss during loading.
- Readable infrastructure: white-floor utility aisles (y=4, y=14 in the hold; x=6 in engineering) carrying cable + supply + scrubber in one stack (the stats file's 19× cable+supply+scrubber+dust stack).
- Threshold decal mats, `box/corners` storage pads, `bot` markers under machines — cheap wayfinding.
- Redundancy: 3 SMES, 3 terminals, mixed electric+plasma engines, anchored PACMAN plus spare cells and chargers on tables (7,8),(4,5),(14,13).
- Helm viewscreens in social spaces (17,11),(7,7) so off-duty crew can watch flight; duplicated port/starboard blast-door buttons at both ends of the hold (9,16)/(13,16), (9,2)/(14,2).

**Avoid:**

- Spawn bottleneck: 10 job slots but a single cryopod spawn point (25,14) and only 2 beds (21,16),(23,16) — modular variants should add pods/quarters (the dorms-annex module in §5).
- Job without a workplace: Medical Doctor slot with no medbay — just a medical crate (12,2) and morphine. Either drop the job or ship a medbay module.
- External-airlock types used as plain internal doors (7,14),(7,4),(15,14),(15,4), with cyclelink dirs pointing into walls — use normal airlocks internally to avoid confusing the cyclelink system and linters.
- Dead-end 1-tile nooks ((5,11) canister, (5,7) and (6,15) emclosets) glassed off behind space-facing window bays; `meta_lint.txt` flags unreachable pockets (7 tiles e.g. (23,7); (16,16); (25,14)) and furniture-locked tiles (4,16),(18,2),(24,13) — heuristic, but several are real climb-only closets.
- Smartfridge embedded in a wall tile (22,3) — a usable idiom, but the tile is a wall for pathing; document it when reused.
- Uniform grime: 263 cleanables on 276 floors flattens contrast; modular conversion should budget dirt per module instead of dusting everything.


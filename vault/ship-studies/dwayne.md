# Ship Study — Dwayne-class Long Range Mining Transport (ship_dwayne.dmm)

*Sources: `_maps/voidcrew/ships/ship_dwayne.dmm` (28×17, 459 mapped tiles, 200 keys, fully expanded programmatically), template `voidcrew/mapping/shuttles/dwayne.dm`, lint/stats inputs (verified against source), `data/minimaps/ship_dwayne-1.png`. Coordinates are BYOND (x right, y up, origin 1,1 bottom-left).*

## 1. Identity & role

- **Class:** "Dwayne-class Long Range Mining Transport" (`/datum/map_template/shuttle/voidcrew/dwayne`, `voidcrew/mapping/shuttles/dwayne.dm:1`), short name "Dwayne-class".
- **Unlock cost:** `part_requirements = list(PART_CLASS_TRADE = 2)` — 2 Trade-class parts (mid-tier; comparable ships cost 1–3).
- **Crew complement (9 slots):** Captain ×1 (officer, `/datum/outfit/job/captain/western`), Foreman ×1 (quartermaster/western), Medical Doctor ×1, Station Engineer ×1 (western), Asteroid Miner ×2 (miner/western), Deckhand ×3 (assistant). The western outfits (`voidcrew/modules/outfits/western.dm`) plus in-map cowboy hats/boots and bounty-curtain bunks give it a deliberate frontier/rig-hand theme.
- **Role support in layout:** a mining-ops cargo bay (ore redemption, silo, EVA suits, full miner gear), an enormous empty starboard hangar for haul storage, twin solar arrays for long-range endurance, dual plasma+ion propulsion, a real surgical medbay, and a saloon/dorm with cryo. It is a self-sufficient blue-collar mining hauler.
- **NPC ship?** No. `voidcrew/modules/npc_ships/` contains no "dwayne" reference; repo-wide, the only references are its own template/docking-port/area definitions in `dwayne.dm`. It is player-catalog only, and has **no** `has_upgrade_slots`/themes — a monolithic legacy hull.
- Docking port datum: `port_direction = 8`, `preferred_direction = 4`; the in-map port object sits at (16,17) `dir = 2` on the north cargo edge (see §2).

## 2. Systems inventory

**Flight critical**
- Mobile docking port: 1× `/obj/docking_port/mobile/voidcrew/dwayne` at (16,17), stacked with an external airlock + tiny fan — the ship's docking face is the **north cargo edge**. ✔
- Helm: 1× `/obj/machinery/computer/helm` at (27,9) on the bridge; 2× `/obj/machinery/computer/helm/viewscreen` at (6,15) (engineering, pixel_y=30 wall-mount) and (23,6) (saloon corner — a "bar TV" feed).
- Engines (4 total, 70 thrust): 2× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` (engine_power 25 ea.) at (3,15),(3,3) `dir=4`; 2× `/…/ship/electric` ion thrusters (10 ea.) at (3,14),(3,4) `dir=4`. Fuel chain verified: plasma tank (7,15) → two pumps named "engine fuel pump" (6,15),(6,14) → visible orange manifold run down x5 → `shuttle/heater/tank` (4,15),(4,3) `dir=4` (heater dir matches engine dir, satisfying `set_heater()`), heaters sit behind reinforced plasma window spawners in glassed nacelles open to space, with windoor access at (4,14),(4,4).

**Spawn points — the ship's biggest defect**
- Cryopods: **1×** `/obj/machinery/cryopod` at (19,4), with the cryo oversight console stacked on the same tile (standard voidcrew pattern; pods self-register as ship spawn points per `voidcrew/modules/cryo/machine.dm:18-25`).
- ⚠ **1 pod vs 9 job slots.** The map also carries **9 legacy tg spawn landmarks** (`/obj/effect/landmark/start/*`): captain (26,9), quartermaster (10,13), medical_doctor (20,13), station_engineer (6,13), shaft_miner ×1 (10,15) for 2 miner slots, assistant ×3 (10,9),(22,9),(23,6). `landmark/start` is referenced **nowhere** in `voidcrew/` — these are dead weight; only the cryopod actually spawns crew.

**Power chain**
- 21× `/obj/machinery/power/solar` + 1× tracker (26,16): north array (19–24,16), south array (19–24,2), east wings (25,3–5),(26,4–5),(26,13–15),(25,16) — all on airless plating ledges. ⚠ **No solar control computer anywhere** (string absent from dmm) and **no dir overrides** on any panel (all default south-facing, including the north array at y16 facing into the hull) — arrays can't be re-aimed in-round.
- 3× `/obj/machinery/power/smes/engineering` (4,14),(4,4),(7,5) + 3 terminals (5,14),(5,4),(6,5); 2× PACMAN portable generators (5,3),(7,3) with a generator manual at (5,13); 99 cable pieces; power monitoring console (7,7).
- 5× APCs (auto_name directional), exactly one per named room: engineering (7,11)E, crew (9,10)N, cargo (15,13)S, medbay (20,12)S, bridge (25,11)W. ✔ No room lacks an APC.

**Atmospherics**
- Supply: air tank (7,4) → 48 hidden layer-4 supply manifolds → 7× `vent_pump/on/layer4` (7,9),(10,14),(16,14),(20,5),(21,8),(22,13),(25,10) + 1 siphon vent (2,10).
- Waste: 45 hidden layer-2 scrubber manifolds → 6× `vent_scrubber/on/layer2` (10,15),(11,8),(16,15),(20,13),(22,5),(25,8) + 1 plain scrubber (2,8) + passive vent (3,6); portables connector (7,14); 2× O₂ tank dispensers (3,10),(9,12).
- Alarms: 5× air alarms — one per room (eng (6,3), crew (9,8), cargo (9,13), medbay (19,12), bridge (25,7)). Fire alarms only 3× (eng (5,3), cargo (11,12), crew (15,8)) — ⚠ medbay and bridge have none.

**External airlocks & pressure containment**
- 5× `airlock/external`: (2,7),(2,11) engineering west straight to space; (4,9) *internal* engineering corridor door of external type; (13,7) "Hangar Airlock" with tiny fan; (16,17) north docking hatch with fan. 7× `/obj/structure/fans/tiny` total, all at openings.
- Hangar mouths: 9× `poddoor/preopen` (9–17,1) id `"mining_ship_starboard"` (button "Starboard Hangar Shutters" (10,8)); 5× closed `poddoor` (10–14,17) id `"mining_ship_port"` (button "Port Hangar Shutters" (15,16)), each fan-backed.
- Blast shutters: **32×** `poddoor/preopen` + **26×** `spawner/structure/window/reinforced` stacked on window tiles ship-wide, all id `"mining_ship_blast"`, driven by a single bridge button "Blast Door Control" (26,10).

**EVA / emergency gear:** 2× `suit_storage_unit/mining/eva` (9,15),(9,16); 3 explorer suits (17,13); emclosets (7,6 anchored, 9,14); fire closet (3,8); internals crate (15,14); emergency toolbox (26,7); 2× fire extinguish... none — firefighting is the closet only.

**Defenses:** 3× shotguns in a guncase at (14,12) (cargo); captain's secure locker (27,8). No turrets, no shield systems — appropriate for a civilian miner.

**Role equipment:** ore redemption machine (9,9 — *in the crew corridor, outside the cargo bay*); ore silo (10,12); autolathe (11,12); miner closet with KA, 2 silver pickaxes, 3 ore bags, 3 mining GPS, scanner, mesons (12,12); kinetic crusher (12,15); 2 ore boxes (17,15),(17,16); surgery (optable (19,13) + operating computer (19,14)), stasis bed (23,12), defibrillator (23,13), wallmed (22,14), blood freezer (22,14), roller bed + IV (21,14); holopad (25,9); requests console (25,11); microwave (23,4); `/obj/item/areaeditor/shuttle` (shuttle blueprints) loose on the bridge table (26,11).

## 3. Layout structure

| Room (area) | Bounds | Tiles | Function |
|---|---|---|---|
| Engineering | x2–8, y2–16 | 95 | N & S glassed engine nacelles (x3–4), atmos/power hall (x5–7), west pipe corridor (x2–3) |
| Cargo Bay | x8–18, y11–17 | 68 | Mining ops, warehousing, docking face (N edge y17) |
| Medbay | x18–26, y11–16 | 43 | Surgery suite + treatment, white floors |
| Bridge | x24–28, y6–12 | 33 | Helm, captain's locker, window arc on x28 |
| Crew Commons | x8–26, y1–11 | 158 | Commons hall (y8–11), starboard hangar (x9–17, y2–6), saloon/dorms (x19–24, y3–6), solar ledges |
| template_noop | edges | 62 | Space/margin |

- **Topology:** a single east–west spine. The commons hall (y8–10, dark iron with a catwalk strip at y9 x10–23 and circuit-floor accents at (18–20,8)) links every room: engineering via double airlocks (8,8),(8,10); cargo via glass airlock (13,11) flanked by windows; medbay via double medical airlocks (21,11),(22,11) off a white-floor lobby that spills into y10; bridge via command glass airlocks (24,8),(24,10); hangar via the fanned "Hangar Airlock" (13,7) flanked by shuttered windows (12,7),(14,7); saloon via glass airlock (22,7).
- **Adjacency choices:** medbay sits between cargo and bridge with its own lobby; the saloon/dorm block is tucked SE behind shuttered windows ((20–22,3),(24,4),(24,5)) adjacent to the bridge; the hangar is a sealed 9×5 airless box (45 tiles, *zero* objects — matches the lint 45-tile empty room) opening to space through the y1 shutter row; engineering nacelles are vacuum pods glassed off from the pressurized hall.
- **Entry points:** north docking hatch (16,17), port cargo shutters (10–14,17), starboard hangar mouth (9–17,1), two engineering space doors (2,7),(2,11).

## 4. Visual language

- **Floor palette per zone:** engineering = `iron/dark` + `plating` + 12 `circuit` tiles + catwalk runs; cargo = plain `iron` with `plating` work rows; medbay = `iron/white` (20 tiles) with blue half-tile trim; bridge = `iron/dark` with blue half/anticorner decals; commons = `iron/dark` with a saloon of `iron/grimy` (x20–22, y4–6) framed by `wood` columns (x19, x23) — the "bar floor"; hangar = `plating/airless`.
- **Walls/windows:** 58 r_walls + 24 regular walls; 26 reinforced-window spawner tiles, every one of them shuttered by a preopen poddoor; reinforced *plasma* window spawners only at the engine nacelles (4,15),(4,3).
- **Decals/trim:** 23 stripes (+6 corners), 16 blue-half, 13 box outlines, 10 yellow-half, 6 warning trimlines (bay thresholds, suit storage) — 3.81 decals/10 tiles. Hazard stripes mark every opening to space (y1 mouth, y17 shutters, eng siphon/scrubber nook).
- **Lighting:** 11 full + 2 small tubes + 4 switches = 0.41 lights/10 tiles — deliberately dim, industrial-moody; cleanable grime (12 dust, 2 dirt, oil, old blood at the optable) sells the worked-in rig feel. Clutter 3.87/10, pixel-nudged atoms 1.45/10 (toolboxes, beakers).
- **Identity:** the frontier saloon (wood+grimy floor, bounty-curtain bunks at (19,5–6), green lamp, microwave, helm viewscreen over a comfy chair at (23,6)), pet sloth "Paperwork" (13,13), a butterfly in the dorms (21,5), a "NO ERP" poster (19,6), and the vast echoing empty hangar. It reads as a beat-up company mining rig, not a fleet vessel.

## 5. Modularization assessment

The hull merits conversion: 28×17 with clean rectangular room blocks, but a heavily under-used interior (45 empty hangar tiles) and a monolithic template (no `has_upgrade_slots`).

**Must stay permanent hull:** the west engineering wing (engines, heaters, fuel line, SMES, atmos tanks — x2–8), the commons spine (y8–11) as the docking-to-bridge connector, the bridge (helm (27,9), blast-door control (26,10)), the mobile docking port + north hatch (16,17), and the **sole cryopod (19,4)**.

Candidate slots:

1. **Starboard Hangar** — x9–17, y1–7 (9×7 incl. shutter mouth; ~45 open tiles). Already an empty box with its own space-rated mouth, airlock and fan. Default: empty cargo hold. Variants: warehouse racking, vehicle/mech bay, ore refinery (relocates ORM inside), brig, hydroponics bay. The strongest candidate on the hull.
2. **Medbay** — x18–26, y10–16 (9×7). Default: surgical suite. Variants: chemistry lab, cloning bay, psych/office, veterinary/ xenobiology pen.
3. **Cargo Bay** — x9–18, y12–17 (10×6, includes port shutters + docking hatch; the docking port itself stays hull). Default: mining ops. Variants: fabrication bay (lathes), market/trade stalls, secure armory, smuggler hold.
4. **Saloon/Dorms** — x19–24, y3–6 (6×4). Default: mess+bunks. Variants: expanded bunkroom **with 2–3 extra cryopods** (directly fixes the spawn deficit), bar/casino, chapel/gym. Constraint: the cryopod at (19,4) sits inside this footprint — either keep column x19 as permanent hull or require every variant to include a pod.
5. **Solar ledges** — south (19–25,2)+(25–26,3–5) and north (19–25,16)+(26,13–15) exterior plating. Default: fixed solar arrays. Variants: battery/capacitor bank, sensor-comms array, extra thruster pods. Exterior, already airless — zero atmos interaction, trivial to swap.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **One auto-name directional APC + one air alarm per named room** (5/5 rooms) — cheap full coverage; the crew APC sits just outside its served rooms at (9,10).
- **Glassed engine nacelles:** engine on airless plating open to space, heater behind reinforced plasma windows, windoor service access (4,14),(4,4), matching heater/engine `dir` — a tidy, reusable engine-pod idiom.
- **Shuttered window-wall idiom** (`poddoor/preopen` + window spawner, id-tagged): armor over every window on one button; fans under every intentional opening to space.
- **Redundant propulsion/power:** plasma + ion engines, solars + SMES + 2 PACMANs, air tank + siphon + passive relief vent.

**Avoid:**
- **Spawn starvation:** 1 cryopod for 9 job slots when cryopods are the *only* working spawn points — and 9 legacy `/obj/effect/landmark/start/*` left as cruft (including 1 miner landmark for 2 miner slots), misleading any reader into thinking spawns are covered.
- **Solar arrays without a control computer** and with no `dir` overrides — 21 panels + tracker that can never be re-aimed; north array faces into the hull.
- **One blast-door id for everything:** `"mining_ship_blast"` ties bridge, medbay, dorm and hangar windows to a single bridge button — no per-room shutter control (hangar mouths sensibly use separate ids/buttons).
- **Unreachable supply table (19,12)** — boxed by r-wall (18,12), wall (19,11), optable (19,13), dense closet (20,12); the lint "furniture-locked" flag is a **true positive**: the surgery duffel/apron/mask/gloves/manual are unreachable without deconstruction.
- **Cramped maintenance nook:** plasma tank (7,15) + portables connector (7,14) reachable only by walking over the (non-dense) fuel pumps at (6,14–15) — the lint "unreachable pocket" is a false positive for passability (binary pumps have no density override), but it's still awkward placement for a canister swap point.
- **Role machine outside its room:** ORM at (9,9) sits in the crew corridor, not the cargo bay.
- **Gaps:** no fire alarms in medbay/bridge; hangar bay deliberately has no vents/scrubbers (airless by design — fine, but any module there must bring its own atmos); loose `/obj/item/areaeditor/shuttle` blueprints on the bridge table (26,11) is worth a second thought on a purchasable hull.

**Lint disposition summary:** all 15 "door has no through-path" warnings are poddoor+window stacks (false positives, per brief); "unreachable pocket (7,14)" false positive (non-dense pumps); "furniture-locked (19,12)" **confirmed defect**; both bare-wall runs ((4–8,16), (8,1–7)) are exterior/partition walls — cosmetic only.

## Vibe read (render pass)

From `data/minimaps/ship_dwayne-1.png` + heuristic lit overlay `ship_dwayne-1-lit.png` (no wall occlusion).

- **Starboard hangar (x9-17, y1-7)** — the render's dominant feature is 45 tiles of absolutely nothing: a black plating box with a hazard-striped shutter mouth. The emptiness is the aesthetic — an echoing company warehouse waiting for a haul. Any screenshot of this ship is half hangar.
- **Saloon/dorms (x19-24, y3-6)** — the heart. Grimy olive-brown floor framed by wood columns, curtained bounty bunks, a green desk lamp, a comfy chair parked under the helm-viewscreen "bar TV" at (23,6), and the "NO ERP" poster legible right on the render at (19,6). Going for: frontier watering hole — scrappy warmth carved out of an industrial hull, and the only saturated warm palette aboard.
- **Cargo bay (x8-18, y11-17)** — blue-collar staging floor: plain iron, tool rows (silo, autolathe, miner closet, crusher rack), ore boxes by the north hatch, warning trim at the thresholds. Nothing ornamental; every object is a tool. Workmanlike to the point of austerity.
- **Engineering wing (x2-8, y2-16)** — rig machinery done proud: yellow-edged catwalk runs, cyan circuit-floor accents, symmetric glassed nacelles top and bottom with the orange fuel line threading between them. Reads as maintained-but-worn plant, the most visually intricate zone on the ship.
- **Medbay (x18-26, y11-16)** — clean white-and-blue company clinic with one grim note: the old bloodstain by the operating table (~(19,13)), clearly visible on the render and confirmed in the study. Clinical, but with a "workplace accidents happen here" undertone that fits a mining outfit.
- **Bridge (x24-28, y6-12)** — modest dark-iron office with blue trim; a foreman's desk, not a warship bridge.
- **Solar ledges** — the blue panel rows fringing the north, south and east hull edges give the exterior silhouette its identity: a rig strung with panels, endurance over elegance. The lit overlay dims mainly these ledges and the hangar; the pressurized interior reads as flat, unglamorous industrial lighting — no theatrical dark corners, just a workplace.

**Camera moments:** (1) standing at the hangar mouth (13,1) looking north — the hazard-striped threshold opening into the huge empty hold, crew lights far beyond; the "we haul things" establishing shot. (2) the saloon corner at (23,6): bar TV, green lamp, curtains and grime in one frame — the crew's whole off-shift life.

**Contradictions with study:** none. Palette, grime, saloon dressing, the optable bloodstain and the empty hangar all confirm on the render. One soft note: §4 calls the lighting "deliberately dim, industrial-moody"; on the (occlusion-free) overlay it reads more flat-and-utilitarian than moody — dimness without drama, which arguably fits the rig identity better.

**Rules for module authors:**
1. Warmth is rationed: wood/grimy floors and soft furnishing exist only in the saloon block. Everywhere else is plain iron, dark iron, plating and hazard stripes — a decorative module anywhere but the saloon reads as non-native.
2. Clutter must be tools-of-trade (ore boxes, toolboxes, gas tanks, dust and oil decals), never ornament; leave generous empty floor — this hull's rooms are under-furnished on purpose.
3. Every window gets the preopen-poddoor shutter stack on the shared blast id, every opening to space gets hazard trim and a fan; a module that breaks the "armored window, striped threshold" rhythm breaks the hull.

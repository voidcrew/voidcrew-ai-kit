# Ship Study — Energia-class Experimental Vessel (ship_energia.dmm)

Sources: `_maps/voidcrew/ships/ship_energia.dmm` (TGM, 20×20, parsed programmatically — all coordinates are BYOND 1,1 bottom-left), template `voidcrew/mapping/shuttles/energia.dm`, engine code in `voidcrew/modules/shuttle/engine/`, SM zap code in `code/modules/power/supermatter/supermatter.dm`, lint/stats inputs, and `data/minimaps/ship_energia-1.png` (visual cross-check).

## 1. Identity & role

- Class: **Energia-class Experimental Vessel** (`/datum/map_template/shuttle/voidcrew/energia`, `short_name = "Energia-class"`), `voidcrew/mapping/shuttles/energia.dm:1-39`.
- Unlock cost: `part_requirements = list(PART_CLASS_SCIENCE = 2)` — a mid-tier unlock, paid in science parts.
- Crew complement (10 slots): Captain ×1 (officer), Medical Doctor ×2, Station Engineer ×2 (`/datum/outfit/job/engineer/western`), Shaft Miner ×3 (`/datum/outfit/job/miner/western`), Assistant ×2.
- Role: an **engineering-gimmick ship**. Its centerpiece is a supermatter shard driven by a welded emitter whose electrical arcs are harvested by two tesla coils into a 9-SMES bank (verified mechanic: `supermatter_zap(...)` in `supermatter.dm:309`; coils at (7,3)/(11,3) are `/tesla_coil/anchored`). Around that core it carries a competent mining outfit (3 EVA mining SSUs, ORM, ore silo, autolathe) and a small but real medbay (stasis bed, surgery table + operating computer). Notably there is **no scientist job** despite the science-part cost — the "science" is the engine itself.
- Layout serves the role: the entire western third of the hull (x1–5) is one industrial strip of thrusters, SMES cells and atmospherics; habitable rooms are pushed east, away from the SM.
- NPC ship: **no.** `energia` appears only in `voidcrew/mapping/shuttles/energia.dm`; zero matches under `voidcrew/modules/npc_ships/`.

## 2. Systems inventory

| System | Type path | Location / count |
|---|---|---|
| Mobile docking port | `/obj/docking_port/mobile/voidcrew/energia` | (12,1), `port_direction = 8`, `preferred_direction = 4` — stacked on the external airlock tile in the SM room's south wall |
| Cryopods (spawn) | `/obj/machinery/cryopod` | **2 only**: (14,4), (15,5) in dorms. Cryo console `/obj/machinery/computer/cryopod` non-dense, pixel-shifted onto the same tile as pod (15,5) |
| Helm console | `/obj/machinery/computer/helm` | 1, (19,10) bridge. Also on bridge: crew monitor (17,12), accounting console (19,11), bank machine (19,9) |
| Ion thrusters | `/obj/machinery/power/shuttle_engine/ship/electric` | **8**: x=1 column, y=3–6 and y=15–18, each on a cable; draw directly from the powernet (`electric.dm:30-39`), so they need no APC |
| Plasma thrusters | `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` | **4**: (1,7), (1,14), (3,10), (3,11); each paired with a `/shuttle/heater/tank` at (2,7), (2,14), (4,10), (4,11). Verified: `heater/tank` spawns with a full plasma internals tank and defaults to `use_tank = TRUE` (`shuttle_heater.dm:246-254`), so all four work with zero piping |
| Power generation | SM shard (9,2); welded emitter (9,6); 2 anchored tesla coils (7,3),(11,3); 2 grounding rods (7,2),(11,2); 2 P.A.C.M.A.N. port gens (4,5),(4,6) with a crate of 30 plasma sheets at (4,3) | The gimmick: emitter → hot SM → zaps → coils → SMES |
| Power storage | `/obj/machinery/power/smes/engineering` | **9**: eight in individual cells at x=2 (y=3–6, 15–18), each with terminal at x=3 and a window+windoor front; ninth at (4,4) with terminal (4,5) beside the PACMANs |
| APCs | `/obj/machinery/power/apc/auto_name/directional/*` | **6**: cargo (6,17), supermatter (11,7), hallway (12,11), medbay (13,15), dorms (16,6), bridge (18,9). **Missing: the entire `/maintenance` area (111 tiles, biggest zone) has no APC** — see §6 |
| Atmospherics | supply layer-4 manifolds ×44, scrubber layer-2 ×35; distro air tank `/components/tank/air` (4,19); plasma tank (4,2); 8 vent pumps (6 ship-wide `/on/layer4`, 2 chamber at (10,2),(10,3)); 8 scrubbers (6 `/on/layer2`, 2 chamber `/on` at (8,2),(8,3)); 6 air alarms (8,7),(11,16),(13,9),(14,6),(15,13),(18,12); waste exhaust `/outlet_injector/on/layer2` (2,9) venting to space | Every habitable room has vent+scrubber+alarm (matches lint coverage) |
| SM coolant loop | 3 freezers @ 3 K target (8,4),(10,4),(10,6); 2 filters — `filter_type = "n2o"` (6,4) and `"plasma"` (6,5); N2O canisters ×3 ((6,13),(6,14),(11,6) on a portables connector); green visible pipe loop around chamber | N2O-cooled SM loop with waste filtering |
| External airlocks | `/obj/machinery/door/airlock/external` | **1 only**: (12,1) with tiny fan — inside the supermatter engine room. Plus 6 cargo-bay blast doors (below) |
| Cargo space-doors | `/obj/machinery/door/poddoor{id = "cargodoors"}` + `/obj/structure/fans/tiny` | 6 poddoors along y=20, x=6–11, each fan-backed; button "Cargo Bay Shutters" at (11,14). Opens the whole north face of cargo to space |
| SM ejection | `/obj/machinery/mass_driver{id = "smejection"}` under the shard (9,2); poddoor `{id = "smejection"}` (9,1) with fan; mass-driver button (12,2) | Shard is launched south out of the hull. IDs verified consistent (no collision with `cargodoors`) |
| EVA / emergency | 3× `/suit_storage_unit/mining/eva` (11,17–19); `/suit_storage_unit/engine` (6,8); `/suit_storage_unit/ce` (6,7); 2 rad closets (7,11),(11,4) + 3 loose rad suits/hoods at (7,11) | **No soft space suits, no emergency O2 closets, no fire extinguishers, no fire axe anywhere on the map** |
| Defenses | — | **None.** Zero guns, turrets, or sec equipment. Civilian by design |
| Other notable | ore silo (6,16), ORM (11,12) behind two stacked brigdoors, autolathe (9,13), tank dispenser (7,16), 2 pipe dispensers + 2 engi belts on a rack (7,12), RCD crate (7,9), mining rack with 4 silver pickaxes/ore bags/scanners (8,15), holosign atmos barrier (9,4), shower in the hallway (9,11) | |

Missing essentials: nothing fatal (dock port, helm, spawn pods, power, atmos all present), but see §6 for the maintenance APC gap and the 2-pods-vs-10-jobs squeeze.

## 3. Layout structure

Hull is an irregular ~20×20 footprint; 81 of 400 tiles are `/area/template_noop` (space). Floor tiles: 225; wall tiles: 94. ASCII plan (N up, `#` wall, `=` window, `.` space, `@` dock port):

```
y=20  ..###CCCCCC#........      C cargo   M medbay   B bridge
y=15  m=mm###CCCC#MMM#....      D dorms   H hallway  E supermatter
y=10  ..m=mmmmHHHHHHHBBBB=      S chamber m maint
y= 5  m=mm#EEEEEEE=DD##...
y= 1  ..###==#S##@#.......
```

| Zone | Bounds (x,y) | Floor tiles | Function |
|---|---|---|---|
| Aft Maintenance | x1–8, y1–20 (irregular) | 72 | Engine mounts, SMES bank, atmos farm, coolant loop, exhaust |
| Supermatter Engine | x6–13, y1–8 | 36 | SM control room: emitter, coils, freezers, filters, external airlock |
| SM Chamber | x8–10, y1–3 | 7 | Shard cell behind reinforced plasma windows |
| Cargo Bay | x6–12, y12–20 | 43 | Mining gear, ORM/silo/autolathe, blast-door space face |
| Central Hallway | x9–15, y9–11 | 21 | The sole spine; holds the shower and an APC |
| Bridge | x16–20, y8–13 | 17 | Helm, captain's locker + shuttle blueprints (17,9), display case (18,12) |
| Medbay | x13–16, y12–19 | 16 | Stasis, surgery, defib/medkit rack (13,13), blood crate |
| Dormitories | x13–17, y3–8 | 13 | 2 cryopods, clothes vendor (14,7), snack spawner (16,6), food pile (17,7) |

Topology: strictly hub-and-spoke. Every room hangs off the 21-tile central hallway through a single glass airlock each — cargo via mining airlock (10,12), medbay (14,12), dorms (15,8), SM room via engineering airlock (9,8), bridge via command glass (16,10). Maintenance has exactly one crew entrance: the maintenance hatch at (8,10). Entry points: the sole personnel airlock (12,1) forces boarders through the SM engine room; cargo's six blast doors expose the whole bay to space when opened; the SM ejection door (9,1) is the third hull opening. Adjacency choices: dorms sits directly east of the SM room, separated only by reinforced plasma windows at (13,4–5) — bedrooms with a view of a glowing shard; medbay is as far from the SM as the hull allows.

## 4. Visual language

- Floor palette: bare `/turf/open/floor/plating` (72 tiles) throughout maintenance; dark `/turf/open/floor/engine` in the SM room/chamber (43); `/turf/open/floor/iron` in cargo, hallway, medbay, bridge (91); warm `/turf/open/floor/wood` (11) reserved for dorms — the only domestic touch.
- Walls: all `/turf/closed/wall/mineral/titanium` (94). Windows: plain reinforced for room fronts, **reinforced plasma** (11 full-tile spawners + directional spawners) for anything containing the SM or thruster fuel nooks.
- Signature move: the **SMES cell row** — eight identical stacks of SMES + west reinforced window + east windoor (`stats` top-12 line 3) — reads as a locker bank along the west hull.
- Decals: 36 turf decals (1.73/10 tiles), overwhelmingly yellow/black hazard stripes boxing in the SM chamber, coils and cargo blast-door threshold; 7 `/turf_decal/tile/blue` used precisely under consoles and medical beds (helm (19,10), optable (13,18), stasis (15,13)).
- Lighting: 13 tubes total (0.58/10 tiles) — deliberately dim; maintenance runs on 3 lights for 72 floors. One wall sign only (radiation warning by the chamber).
- Clutter: 2.71 items/10 tiles, almost all functional (racks, toolboxes, canisters); pixel-nudged decoration (0.40/10) exists only at the dorms food pile (17,7): beans, water bottles, ration packs, beer six-pack.
- Density character: 2.31 objects/floor-tile overall, but bimodal — cramped industrial west (pipes+cables on nearly every tile: 95 cable segments, 100+ pipe segments) against airy habitable east. Identity = "engine with a ship attached".

## 5. Modularization assessment

This hull **merits conversion**: it is a serious, mid-size ship with cleanly separable functional chunks. Proposed slots (4 + 1 optional), keeping the entire engineering apparatus permanent:

| Slot | Bounds | Size (W×H) | Current content | Candidate module variants |
|---|---|---|---|---|
| `energia_med` | x13–16, y12–19 | 4×8 | Surgery + stasis medbay | Surgery suite (default), chemistry lab, cloning bay, empty triage storage |
| `energia_dorms` | x13–17, y3–8 | 5×6 | Dorms with the ship's only 2 cryopods | Cryo dorms (default), mess hall + kitchen, hydroponics bay, crew rec/bunks |
| `energia_cargo` | x6–12, y13–20 | 7×8 | Mining outfitter (ORM, silo, autolathe, EVA SSUs) + blast-door face | Mining bay (default), trade warehouse, hangar/vehicle bay, smelter/forge |
| `energia_bridge` | x16–20, y8–13 | 5×6 | Standard command | Standard bridge (default), battle bridge (bank machine → sec consoles), quiet observation deck |
| (optional) `energia_hall` | x9–15, y9–11 | 7×3 | Hallway + shower | Risky — it's the only corridor; only worth it for trivial flavor variants (shower ↔ washroom ↔ vending nook) |

Must stay permanent hull: the whole x1–5 strip (thruster nooks, SMES bank, atmos farm, exhaust), the SM engine room + chamber (x6–13, y1–8) including the emitter/coil/ejection apparatus, the docking port at (12,1), and the central hallway as connective tissue.

**Hard constraint for module authors**: the ship's only spawn points (2 cryopods) live inside the proposed `energia_dorms` slot. Per `voidcrew/modules/cryo/machine.dm:18-21` pods self-register with the docking port, so a dorms module *can* carry them — but any `energia_dorms` variant that omits cryopods produces a ship with zero spawn points. The permanent hull or every module variant must guarantee ≥1 pod.

## 6. Patterns worth copying / anti-patterns

Copy:

- **Heater-per-thruster nooks** (`heater/tank` at (2,7),(2,14),(4,10),(4,11) behind each plasma thruster): ship-works-out-of-the-box fueling with no pipe requirements — ideal for module defaults (`shuttle_heater.dm:246-254`).
- **SMES cells behind window+windoor** (x=2, y=3–6/15–18): compact, visually legible, individually serviceable power storage.
- **Poddoor + tiny-fan + named-button space doors**: cargo face (6 doors, one button (11,14)) and SM ejection (door (9,1), mass driver (9,2), button (12,2)) use clean, *collision-free* id pairs (`cargodoors`, `smejection`) — verified no overlap. This is the correct way to do legacy door ids.
- **Blue tile decals under interactive machines** — cheap, consistent affordance markers.
- **Full atmos coverage on a budget**: 6 vents + 6 scrubbers + 6 alarms cover all 6 habitable zones exactly; chamber gets its own separate vent/scrubber pair.

Avoid / verify before reusing:

- **Missing APC in the largest area.** `/maintenance` (111 tiles) holds 3 lights, 2 freezers, 4 engine heaters (`idle_power_usage = 50`), 2 SSUs, filters and a pump — none powered without an APC. Ion thrusters and PACMANs survive (they use the powernet directly, `electric.dm:36-38`), but the maintenance lights and coolant-loop freezers in that area are dead. Modular conversion must add an APC here.
- **2 cryopods vs 10 job slots.** Pods are shared sequential spawn points (`JoinPlayerHere` closes the joiner inside, `machine.dm:29-31`), so this functions, but 10 crew for 2 pods and zero beds is tight; match pod count to ~half the crew in module design.
- **Buried maintainables**: the plasma pressure tank (4,2) is walled on 3 sides with its only neighbor (4,3) blocked by a crate — lint's "furniture-locked" flag is essentially real; you'd have to drag the crate to wrench it.
- **Sole external airlock inside the SM engine room** (12,1): every EVA trip walks past the shard. Give modules (or the cargo face) a second personnel airlock.
- **No emergency gear at all**: no extinguishers, emergency closets, or soft suits; 5 firedoors but nothing to fight a fire with. Module templates should budget a minimum emergency kit.
- **Sparse lighting** (0.58/10 tiles): atmospheric but verges on unplayably dark in maintenance; modules should target ~1 light per 8–10 tiles.
- Lint false positives confirmed (do not "fix" in conversion): exhaust injector (2,9) is an intentional space-venting tile; "door at (11,20) blocked" is the cargo space-door by design; "machines at (5,4),(6,6) blocked" are pipes under chamber windows; the cryo console sharing tile (15,5) with a pod is standard non-dense practice.

## Vibe read (render pass)

From `data/minimaps/ship_energia-1.png` + heuristic lit overlay `ship_energia-1-lit.png` (no wall occlusion).

- **Supermatter room + chamber (x6-13, y1-8)** — the ship's altar. Black engine flooring double-framed in yellow/black hazard stripes, the green N2O coolant loop threading between white freezers, and the shard itself rendered as a gold glow in its striped cell at (9,2) with the ejection rail running south. The composition is symmetric around the shard (coils and grounding rods flanking left/right), which gives it a ceremonial, "handle with reverence" quality — dangerous-sacred rather than grimy.
- **Aft maintenance strip (x1-5, full height)** — a battery crypt: eight identical SMES cells behind window+windoor fronts stacked along x2, thruster blocks outboard, a yellow cable spine and blue/red pipe trunks knitting it together. The lit overlay leaves most of this strip in shadow (3 lights for 72 tiles); it reads oppressive, cramped, machine-first — crew are visitors here.
- **Cargo bay (x6-12, y12-20)** — the one airy room: open gray iron with mining racks and the entire north face a hazard-striped blast-door wall. Utilitarian staging space; its emptiness contrasts hard with the packed west and sells "working ship, not showpiece."
- **Dormitories (x13-17, y3-8)** — a tiny warm anomaly: the hull's only wood floor, two lime-green cryopods, a clothes vendor and a pixel-shifted snack pile. Cozy in miniature — and, as the study notes, the bunks face the glowing shard through reinforced plasma windows at (13,4-5). Domesticity with a reactor nightlight; the whole ship's charm in five tiles.
- **Medbay (x13-16, y12-19)** — a modest gray clinical nook with blue tile decals precisely under the beds; competent, unadorned, clearly an afterthought to the engine.
- **Bridge (x16-20, y8-13)** — dark administrative office: helm, bank machine, display case. It reads more "site manager's desk" than warship command.

**Camera moments:** (1) lying in the dorm bunk row looking west through the plasma glass at (13,4-5): wood floor, green pods, and the golden shard glowing in its hazard cell beyond — the definitive "experimental vessel" shot. (2) standing at the emitter (9,6) looking south down the axis: emitter, flanking tesla coils, shard, then the ejection door — the whole power gimmick in one symmetric sightline.

**Contradictions with study:** none. The render confirms the "engine with a ship attached" identity emphatically — industrial floor types visually dominate roughly two-thirds of the hull, hazard striping is the ship's principal decoration, and the overlay corroborates the near-dark maintenance strip. The wood dorm as "only domestic touch" is accurate and even smaller in the render than the text implies.

**Rules for module authors:**
1. Decal grammar is functional, never ornamental: yellow/black stripes frame danger, blue tiles sit only under interactive machines. Do not add decorative trim, carpets or colored department floors.
2. Palette hierarchy is fixed: plating/engine floor for industrial space, plain iron for habitable rooms, wood reserved for the dorm pocket alone. A module should look poorer than the reactor room, never richer.
3. Clutter must be working gear (racks, canisters, toolboxes) with at most one small pixel-shifted "life" pile like the dorm snacks; keep lighting sparse-but-serviceable (~1 light per 8-10 tiles) so the SM cell remains the brightest thing aboard.

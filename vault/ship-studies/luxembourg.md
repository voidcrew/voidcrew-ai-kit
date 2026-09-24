# Ship Study — Luxembourg-class Delivery Vessel (ship_luxembourg.dmm)

All coordinates are BYOND (x right, y up, origin 1,1 bottom-left), taken from a programmatic expansion of the TGM grid in `_maps/voidcrew/ships/ship_luxembourg.dmm` (19×27 = 513 tiles; 119 `/turf/template_noop` surround, 111 wall turfs, 283 floor turfs — matches the provided stats file exactly). Template cross-checked at `voidcrew/mapping/shuttles/luxembourg.dm`.

## 1. Identity & role

- **Class:** "Luxembourg-class Delivery Vessel" (`/datum/map_template/shuttle/voidcrew/luxembourg`, short_name "Luxembourg-Class", suffix `luxembourg`).
- **Purpose:** Trade/freight hull with a mining side-hustle and strong Donk! Co. theming — a Syndicate-flavored corporate delivery ship. Confirmed by layout: a Warehouse stocked with ~40 boxes of donkpockets across 3 freezer crates + 2 secure fridges at (5,8–10) and (7,11–12), a Mining Bay with full ore-processing kit, and a bar/mess built into the bridge.
- **Unlock cost:** `part_requirements = list(PART_CLASS_TRADE = 3)` — 3 trade-class ship parts (same tier as kilo/meta; dwayne is 2).
- **Crew (10 slots, `luxembourg.dm:7-51`):** Quartermaster ×1 (officer, command), Cargo Technician ×2, Station Engineer ×1, Atmospheric Technician ×1, Bartender ×1, Medical Doctor ×1, Assistant ×3.
- **Layout serves the role:** the west half of the ship is the trade chain — external loading dock → Mining Bay → Warehouse → bridge-side cargo dock — while the bridge doubles as bartender's workplace (boozeomat, beer/soda dispensers, microwave) and the cargo console sits next to the helm, so the QM runs sales from the command deck. The doctor gets a real medbay with surgery; engineer/atmos tech get a full-size engineering deck.
- **NPC ship:** No. No reference to `luxembourg` anywhere under `voidcrew/modules/npc_ships/` (grep, recursive) — this hull is player-only.

## 2. Systems inventory

**Command/docking:**
- Mobile docking port: 1× `/obj/docking_port/mobile/voidcrew/luxembourg` at (10,27), dir=2, sitting on a shuttered hull-window tile (nose of the ship is north).
- Helm: 1× `/obj/machinery/computer/helm` at (10,26), directly behind the port.
- Cargo console: 1× `/obj/machinery/computer/voidcrew_cargo` at (12,23) (bridge); ship-purchase/sell console (`voidcrew/modules/cargo/shipping/cargo_console.dm`).
- Aux: holopad (10,21); `/obj/item/areaeditor/shuttle` (10,17); mech bay power console (7,10); operating computer (18,18).

**Spawn (cryo):**
- 3× `/obj/machinery/cryopod` at (15,14), (15,15), (15,16) + 1× `/obj/machinery/computer/cryopod` sharing tile (15,16) (pixel_y=26, non-dense — the lint "blocked console" pattern is a false positive). Pods self-register with the docking port via `connect_to_shuttle` (`voidcrew/modules/cryo/machine.dm:18-21`) and are reusable. 3 pods for 10 job slots is within codebase norms (meta and dwayne carry 1 pod each for ~10 slots) but is a join-wave bottleneck — see §6.

**Propulsion:**
- 4× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` (engine_power 25, burns plasma) at (7,2), (8,2), (12,2), (13,2), all dir=1 on the south hull edge.
- 3× `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` at (8,3), (12,3), (13,3) — each spawns with a full plasma internals tank and defaults to tank mode, so thrusters work with zero pipe setup (`shuttle_heater.dm:246-254`).
- **Defect:** engine (7,2) has no adjacent heater (`set_heater()` scans cardinals and requires facing/anchored heaters — `fuel.dm:82-94`); its neighbors are a wall, another engine, and a passive vent. It will never fire. Effective thrust = 3 engines.

**Power chain:**
- Generation: 2× `/obj/machinery/power/port_gen/pacman` at (9,8) and (11,8), each with a 5-sheet plasma stack on the same tile.
- Storage: 2× `/obj/machinery/power/smes/engineering` at (9,7), (11,7); 2 `/obj/machinery/power/terminal` stacked on (10,7); 60 cable tiles total.
- APCs: **6, one per named area** — mining (5,17), warehouse (7,10), engineering (12,6), dorms (13,10), bridge (13,17), medbay (15,18). The lint file's three `apc: -` rows are false negatives; verified in the dmm.

**Atmospherics:**
- Full-ship supply (layer 4) + scrubber (layer 2) smart-manifold loops under nearly every floor (the 19×/18× cable+manifold stacks in the stats file).
- 9 supply vents (`vent_pump/on/layer4`): (5,19), (7,11), (11,5), (11,10), (11,14), (12,21), (13,11), (15,14), (16,21). 8 scrubbers: (3,19), (6,12), (8,21), (9,5), (9,10), (9,16), (14,12), (17,20). 7 air alarms — one per room plus a second in the bridge at (7,22): (3,21), (5,10), (7,22), (8,6), (13,12), (13,16), (15,19).
- Tank rooms (unbreakable `/turf/open/floor/engine/*` with preloaded gas mixes, `reinforced_floor.dm:109-186`): 5-tile airmix room at x3–5,y5–6 with air canister (3,6) and monitored high-volume output (5,6); 5-tile plasma room at x15–17,y5–6 with plasma canister (17,6) and monitored plasma output (15,5). An orange visible pipe row runs along y=5 westward from the plasma room — but it never connects to the tank-mode heaters; it's vestigial (stubs even run through the airlock at (10,1) and inside the wall at (11,1)).
- Misc: portable pump (9,6), portable scrubber (11,6), passive vent (7,1) on the south hull, `dp_vent_pump` (10,2) for airlock cycling.

**External airlocks / hull openings:**
- Sole EVA airlock: cyclelinked pair `/obj/machinery/door/airlock/external` at (10,1) and (10,3) (both with `cyclelink_helper`), dp_vent between — a proper cycling chamber. No fans here.
- Atmos fans: 5× `/obj/structure/fans/tiny`, all under the mining-bay loading-dock shutters at (1,16–20) — the ship's only fan-protected opening.
- 33 `/obj/machinery/door/poddoor/shutters` in 4 id groups, driven by 9 buttons on 6 tiles (master 4-button cluster on the bridge at (10,25)):
  - `externalshutters` ×22 — every hull window shipwide (single-switch lockdown).
  - `cargodoors` ×4 at (6,19–22) — mining bay ↔ bridge dock.
  - `warehouse` ×2 at (3,15), (4,15) — mining bay ↔ warehouse.
  - `syndiefuck` ×5 at (1,16–20) — external loading dock (see §6 for the id name).

**EVA/emergency gear:** 5 SSUs — 3 with blue syndicate softsuits in the mining bay (5,16–18), `/obj/machinery/suit_storage_unit/engine` (11,11), `/suit_storage_unit/syndicate` (11,12); mining MODsuit + 2 explorer suits at (3,18). Firedoors ×16 at every internal airlock and shutter line.

**Defenses:** none dedicated — no turrets, no armory. Closest: double-barrel shotgun in the bar locker (11,10), kinetic accelerator + emag in the QM's secure locker (9,12). The secbot at (6,13) is `/mob/living/simple_animal/bot/secbot/grievous/toy` — a toy.

**Missing/weak essentials:** no critical system is absent (power, atmos, spawn, helm, engines all present). Notable gaps: medbay has **no defibrillator** (grep count 0 in the dmm) for a 10-crew ship with a doctor slot; the 4th engine is unfueled (above); no medical vending machine (ship's only vendors are boozeomat, toy liberation, autodrobe).

## 3. Layout structure

| Room (area) | Bounds | Tiles | Function |
|---|---|---|---|
| Bridge | x6–14, y13–27 | 119 | Command deck + mess/bar/kitchen + cargo office + autolathe |
| Engineering | x2–18, y1–12 | 91 | Engines/heaters, SMES+PACMANs, both tank rooms, crew locker strip (x9–11, y9–12) |
| Dormitories | x12–19, y7–16 | 56 | 3 cryopods, 9 pod bunks, laundry, autodrobe |
| Warehouse | x2–8, y7–14 | 46 | Freezer stockpile, sheet/board crates, ripley + mech charger |
| Mining Bay | x1–5, y15–24 | 46 | Ore silo, ORM dock, mining gear lockers, suit storage, loading dock |
| Medbay | x15–19, y17–24 | 36 | Surgery, chem master, syndie sleeper, recovery bed |

(Tile counts include each room's own wall tiles; bounds from the grid expansion.)

**Topology — a ring, not a spine.** Internal doors (7 glass airlocks, all with firedoors):
- Bridge ↔ Medbay: two side-by-side medical/glass airlocks at (14,20), (14,21).
- Medbay ↔ Dorms: medical/glass airlocks at (16,17), (17,17).
- Dorms ↔ Engineering: engineering/glass airlock at (14,7).
- Engineering ↔ Bridge: engineering/glass airlock at (10,13) — the main crew thoroughfare.
- Engineering ↔ Warehouse: engineering/glass airlock at (6,7).
- Warehouse ↔ Mining Bay: `warehouse` shutters only (3,15), (4,15) — no plain door.
- Mining Bay ↔ Bridge: `cargodoors` shutter row (6,19–22) with the ore redemption machine embedded at (6,19), dir=4 — miners feed it from the bay, output faces the bridge side.

**Entry points:** south cycle airlock (10,1–3) into engineering; west loading dock (1,17–20, fan-backed) into the mining bay. Flow for new spawns: cryopods in dorms (15,14–16) → engineering via (14,7) or medbay via (16/17,17) → bridge via (10,13).

**Adjacency choices worth noting:** the bridge is a penthouse — reachable only through engineering (center) or medbay (east), giving the QM a defensible command deck. The cargo chain is deliberately linear along the west wall (dock → bay → warehouse). The bar/kitchen is embedded in the bridge's south edge (boozeomat (7,14), dispensers (8,14)/(9,14), windoor counter (11,14–15)), so the bartender works the command deck. All personal lockers (QM, 2× cargo tech, bar, medical, engineering) sit in the engineering-zoned strip x9–11,y9–12 rather than in dorms — a zoning smell (see §6).

## 4. Visual language

- **Floor palette per zone:** bridge = `/turf/open/floor/mineral/plastitanium` (21) + `/plastitanium/red` (53) — dark red corporate command deck; dorms = `/turf/open/floor/carpet/donk` (31, Donk!-branded carpet); warehouse/mining/medbay = `/turf/open/floor/iron/dark` (87); engineering = `/turf/open/floor/plating` (81, bare industrial); tank rooms = `engine/air` (5) / `engine/plasma` (5).
- **Walls:** `/turf/closed/wall/mineral/plastitanium/nodiagonal` (89) hull-wide, with `/turf/closed/wall/r_wall/syndicate/nodiagonal` (22) reserved for the engineering core and the dorms' south/east edges — the syndicate r-wall is the "keep out" accent.
- **Windows:** 22 full-window spawner stacks (`/obj/effect/spawner/structure/window/reinforced/plasma/plastitanium` + shutter), one per hull opening — plasma-glass picture windows with lockdown shutters everywhere, including the bridge's north arc (8,25–12,26).
- **Decals/trim:** brown tile decals (36 + 10 anticorners) border warehouse/mining floors; red siding (7) trims the bridge; blue siding (2) marks medbay; stripes mark shutter thresholds (3,15)/(4,15); dirt cleanables (32) + oil stains in the work areas — a "lived-in freighter" grunge layer.
- **Lighting:** 20 fixtures, 0.71 per 10 tiles (stats file) — sparse, mostly wall-directional singles; engineering and the warehouse run dim.
- **Density character:** 3.10 objects/floor-tile, 9.93 clutter items per 10 tiles (stats file). The warehouse/mining tiles are packed (crates stacked with 10–20 items: RND boards, vending refills, donkpockets), the bridge is comparatively open red space with table clusters.
- **Identity:** Donk! Co. corporate-Syndicate freighter — donk carpet, donkpocket freezer wall, toy-liberation vendor (8,23), syndicate propaganda posters (7,16)/(11,14), syndie bedsheets on every bunk (9×), syndicate command IDs handed out like business cards (9 loose `/obj/item/card/id/advanced/black/syndicate_command`), blood-red PJs in every locker. The 608×864 minimap reads instantly: red command deck on top, grimy industrial belt below.

## 5. Modularization assessment

This hull **merits conversion**: mid-size footprint (19×27), clean room zoning with dedicated areas per room, a strong permanent core, and four rooms that are already self-contained "boxes" with one or two door connections — near-ideal slot geometry. The hull already wraps itself in `/turf/template_noop` + `/area/template_noop` (the `Nr` key), matching the module-anchor convention in `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`.

**Must stay permanent hull:**
- Bridge spine (x6–14, y13–27): docking port (10,27), helm (10,26), cargo console (12,23), and the `externalshutters` master button (10,25) are the ship's identity and controls.
- Power/atmos core (x6–14, y1–8): both SMES, both PACMANs, both tank rooms, the south airlock chamber, and the engine row — the distro/power trunk radiates from here.
- Cryopod strip (15,14–16) + cryo computer: the only spawn points.
- Docking/airlock spine: the south cycle airlock (10,1–3).

**Candidate slots (bounds include interior walls; sizes are clear-interior WxH):**

1. **Mining Bay** — zone x1–5,y15–24 (5×10, interior ≈4×8). Default module: current mining bay (ore silo, ORM dock, SSUs, loading dock + fans). Variants: raw cargo hold (drop ore gear, more racking), salvage/scrap bay, small-craft hangar (dock + fans already present). Keep the external dock shutters + fans as part of the slot's fixed shell.
2. **Warehouse** — zone x2–8,y7–14 (≈7×8, interior ≈6×6). Default: Donk! freezer stockpile. Variants: dry-goods cargo (current crates minus freezers), hydroponics/grow bay, mech workshop (ripley + recharge port + power console already at (7,8–10)).
3. **Medbay** — zone x15–19,y17–24 (5×8, interior ≈4×6). Default: surgical suite + sleeper + chem master. Variants: triage-only clinic (cheap/free), full chemistry lab, brig/detention for a security theme.
4. **Dormitories annex** — zone x13–19,y7–16 excluding the cryo strip at (15,14–16) (interior ≈6×9 minus spawn column). Default: 9-bunk barracks + laundry. Variants: passenger cabins (fewer, nicer bunks), crew lounge (move the bar out of the bridge), hydroponics kitchen to feed the bartender.
5. **Engineering annex / locker strip** — x9–11,y9–12 (interior 3×4, small). Default: crew lockers + SSUs. Variants: secure vault, workshop (already has autolathe access next door), armory for a combat theme. Small, but it is exactly the footprint of existing scarab modules.

Conversion notes: the `warehouse`/`cargodoors`/`syndiefuck` shutter ids and their buttons live on slot boundaries — each module must either own its shutters (with fresh, theme-safe ids) or the program must hoist them to the permanent shell. The mining bay has no plain airlock, only shutters — modules that replace it must preserve at least one walkable connection to the warehouse/bridge or the west half of the ship strands.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **One APC per named area, `auto_name/directional`** — 6/6 rooms covered, each on the room's own area tile. The lint file flagged 3 rooms as APC-less; all three were false negatives (mining (5,17), warehouse (7,10), medbay (15,18)). Lesson for the program's own lint: verify against the dmm before reporting.
- **Self-contained `/tank` engine heaters** (8,3),(12,3),(13,3): preloaded full plasma tanks, `use_tank = TRUE` by default — the ship is flight-ready before anyone touches atmos. Best-in-class pattern for module-friendly ships (`shuttle_heater.dm:246-254`).
- **Single-id hull-window lockdown:** all 22 hull windows share `externalshutters` + one bridge button (10,25) — one switch seals the ship. Pair with firedoors on every internal door (16 total).
- **Fan-backed loading dock:** tiny fans under each of the 4 dock shutters (1,17–20) lets the bay open to space without depressurizing the ship.
- **Machine embedded in the dock line:** ORM at (6,19) dir=4 serves the mining bay (input) and bridge dock (output) through the shutter row — compact multi-room machine placement.
- **Cryo cluster co-location:** 3 pods + console on adjacent/same tiles (15,14–16) in dorms; pods self-register (`cryo/machine.dm:18-21`), no landmarks needed.

**Avoid:**
- **Dead 4th engine:** plasma thruster at (7,2) has no adjacent heater and can never fire (`fuel.dm:82-94`). Any module generator that emits engines must validate the engine↔heater pairing; a ship-level unit test for `set_heater()` failure would catch this class of bug.
- **Legacy profane id `syndiefuck`** on 5 shutters and 3 buttons ((1,16–20), (2,20), (10,25)) — inherited from the hull's syndicate-ship origin. Rename during conversion; ids are user-visible in button UIs and a collision risk if modules reuse them.
- **Objects buried in wall turfs:** blood-freezer crate inside the medbay wall at (18,21); boozeomat on a wall turf at (7,14); orange pipe stubs inside the wall at (11,1) and through the airlock at (10,1). Invisible/unreachable maintainables — module lint should reject non-wall-mount objects on `/turf/closed`.
- **Floating wall-mount:** `firealarm/directional/north` at (15,8) has no wall to its north (lint flag verified true — the tile north is a bunk). The only one of the lint's 21 "problems" that reproduced as a real defect; the 19 "door has no through-path" flags were verified false positives (poddoor/window stacks and the pipe-covered glass airlock at (6,7)), as was the "unreachable pocket" at (10,1) (the cycling airlock chamber).
- **Locker room zoned as engineering:** QM (9,12), cargo tech ×2 (9,10–11), bar (11,10) and medical (11,9) lockers all sit on `/area/.../engineering` tiles — they inherit engineering's power/alarm behavior and access expectations. Spawn/crew facilities belong on dorms-area tiles.
- **Spawn count vs crew size:** 3 reusable cryopods for 10 job slots is tolerated by codebase norms (meta: 1, dwayne: 1) but serializes round-start joins; any dormitory module variant should carry at least one pod per 2–3 added job slots.
- **Trader with a doctor but no defibrillator:** medbay is otherwise complete (sleeper, optable, chem master, IV) yet lacks the single most-used revival tool — a loadout checklist per job slot (like this study's §2) should gate module approval.

## Vibe read (render pass)

Render: `ship_luxembourg-1.png` + heuristic lit overlay (`ship_luxembourg-1-lit.png`, no wall occlusion).

**Room-by-room mood**
- **Bridge — corporate showroom menace.** The red plastitanium deck is the single biggest color statement in the fleet: an open executive floor with white mess chairs and the bar counter embedded along its south edge, all of it painted in threat-red. It reads as a boardroom that happens to fly — status through sheer uninterrupted floor area, where every other room aboard is packed.
- **Dormitories — company-town bunkhouse.** Donk-brand carpet, syndicate bedsheets on pod bunks, and the three cryopods glowing green in their strip (15,14-16): cozy in a brand-loyalty way, like sleeping in the merch aisle. The warmest room, and the warmth is entirely corporate.
- **Medbay — clean pocket, company clinic.** White machines and blue siding held inside dark iron; clinical but small-scale, an employee-benefits clinic rather than a hospital.
- **Warehouse — quartermaster's stockroom.** Crate stacks, the freezer wall, the mech tucked in its charging corner, brown tile borders fencing the storage lanes: dense, orderly, inventory-first. Clutter here is stock, not mess.
- **Mining Bay — the work porch.** Dark iron, hazard stripes at the fan-backed loading dock, blue softsuits racked at the wall: the one place the ship admits it does manual labor.
- **Engineering belt — the exposed underside.** The whole south band is bare plating crawling with red/blue pipe runs and yellow cable around the twin PACMAN/SMES core and tank rooms; grimy, dense, and honest. The ship wears its guts along its keel.

**Light** — the lit overlay shows no theatrical darkness: coverage is thin but even, with only mild falloff at the mining-dock mouth and the engineering belt's far corners. As on kilo, the dinge is painted (dirt and oil cleanables), not shadowed — the red deck stays uniformly lit, which suits its showroom pretension.

**Camera moments**
1. Stepping through the engineering airlock at (10,13): plating and pipework give way in one tile to the red expanse running fourteen tiles north to the shuttered bow arc — the corporate reveal, and the ship's defining cut.
2. The cryo strip at (15,14-16): three green-glowing pods against Donk carpet and syndicate linens — waking up owned.

**Contradictions with the study** — none; if anything the render amplifies it. The "red command deck on top, grimy industrial belt below" claim is even stronger visually than written — the red deck is roughly 40 percent of the rendered interior and dominates the composition completely.

**Rules for native-feeling modules**
1. Respect the color caste system: syndicate-red plastitanium is command-only; iron/dark with brown tile borders is labor space; bare plating is machine space; Donk carpet is off-duty. A module picks one caste and uses exactly that floor — mixing castes in one room is how you look foreign here.
2. Brand it or it isn't Luxembourg: every module carries at least two pieces of Donk!/Syndicate merch (posters, bedsheets, donkpocket stock, branded IDs). The register is corporate merchandising, not skull-and-crossbones menace.
3. Every hull window is plasma glass + shutter on the single lockdown circuit (namespaced id, wired to the bridge master cluster); hull openings must be fan-backed or cycle-locked; lighting stays sparse directional singles with dirt/oil grunge in any work zone.

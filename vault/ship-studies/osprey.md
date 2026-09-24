# Ship Study — Osprey-class Exploration Ship (ship_osprey.dmm)

## 1. Identity & role

- **Class:** Osprey-class Exploration Ship (`/datum/map_template/shuttle/voidcrew/osprey`, `voidcrew/mapping/shuttles/osprey.dm:1`). Short name "Osprey-Class".
- **Unlock cost:** `part_requirements = list(PART_CLASS_SCIENCE = 3)` — 3 science-class parts.
- **Crew complement (18 slots):** Captain ×1 (officer), First Officer ×1, Medical Doctor ×1, Paramedic ×1, Scientist ×2, Station Engineer ×1, Atmospheric Technician ×1, Quartermaster ×1, Cargo Technician ×1, Shaft Miner ×1, Cook ×1, Janitor ×1, Assistant ×5.
- **Docking port:** `/obj/docking_port/mobile/voidcrew/osprey` at tile **(1,8)** on the west (port) hull edge; `port_direction = 8` (west), `preferred_direction = 4` (east) — same values as Bogatyr/Box/Delta (`voidcrew/mapping/shuttles/osprey.dm:91`).
- **NPC ship:** No. No osprey references anywhere under `voidcrew/modules/npc_ships/`; the only `suffix = "osprey"` match in the tree is the player template.
- **Layout vs. role:** This is a full-spectrum department ship rather than a niche hull — it carries a medbay, a science/robotics wing, a cargo office + warehouse + QM suite, a mining dock with an EVA gantry, and a cafeteria/dorms crew deck, for a generalist "fly anywhere, do a bit of everything" exploration profile. Map footprint is 31×56 (1,007 ship tiles: 714 floor + 293 wall), making it one of the larger player hulls; the silhouette is a rocket with wide engine pods aft and a tapering mining-dock prow at the north end.

## 2. Systems inventory

Counts verified by programmatic expansion of the TGM grid (638 key defs, 31×56 grid).

- **Mobile docking port:** 1 × `/obj/docking_port/mobile/voidcrew/osprey` at **(1,8)**, inside the port airlock vestibule, stacked with the outer external airlock and a cyclelink helper.
- **Cryopods (spawn points):** 2 × `/obj/machinery/cryopod` at **(30,21)** and **(30,20)** in the dormitories, plus 1 × `/obj/machinery/computer/cryopod` (oversight console) pixel-nudged onto the wall above them at (30,21). Per `voidcrew/modules/cryo/machine.dm:21` these self-register as the ship's only spawn points. **Note: 18 job slots share 2 pods** (spawn is sequential `pick()` from the pod list, so it works, but roundstart egress funnels through one dorm nook). 16 legacy `/obj/effect/landmark/start/*` are also mapped (assistant ×5 in dorms, captain (17,19), HoP (15,19), etc.) — inert under voidcrew's cryo-spawn system.
- **Helm/ship consoles:** 1 × `/obj/machinery/computer/helm` at **(17,20)** (bridge); 1 × `/obj/machinery/computer/communications` (14,20); 1 × ID console (15,20); 1 × `/obj/machinery/computer/voidcrew_cargo` (23,43) in the cargo office; 1 × holopad (16,19); fax "Osprey Fax Machine" (13,20). Second rdconsole sits oddly on the bridge at (18,20).
- **Engines/thrusters:** 12 total, in mirrored aft banks at y=1 — 6 × `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` at (2–4,1) and (28–30,1); 6 × `/obj/machinery/power/shuttle_engine/ship/electric` at (5–7,1) and (25–27,1). Each plasma bank is backed by 3 × `shuttle/heater/tank` units at y=2 (e.g. (2,2)–(4,2)) and fed from 4 × `/obj/machinery/atmospherics/components/tank/plasma` at (2,6), (30,6), (30,14), (30,15) via orange pipes.
- **Power chain:** 5 × PACMAN generators — 2 × `port_gen/pacman/pre_loaded` (14,10),(18,9) and 1 × `port_gen/pacman/super` (14,9) in engineering, 2 × basic `port_gen/pacman` (25,4),(26,4) in starboard maintenance. 8 × `power/smes/engineering` — three per maintenance wing at y=2 behind reinforced-plasma-glass "Engine Access" windoors, two in engineering proper at (20,9),(20,10). 8 × `power/terminal`. 19 × APCs covering **every area except Atmospherics** (see below). Cable layer runs through all halls/maintenance.
- **Atmospherics:** 25 × vent pumps (`vent_pump/on/layer4`) + 25 × scrubbers (`vent_scrubber/on/layer2`) — every one of the 20 ship areas has ≥1 of each (verified per-area). Smart-manifold supply (layer4) and scrubber (layer2) loops ship-wide. 2 × `dp_vent_pump/layer2` for the airlock vestibules at (3,8) and (29,8). 23 × air alarms (≥1 per area). Tanks: 2 × `tank/air` (30,10),(30,11) in the atmos room; O₂ tank dispensers at both airlocks (8,8),(24,8) and the mining dock (13,50); `/obj/machinery/pipedispenser` (27,14) and a `portables_connector` (27,15) in atmos. 2 × atmos-alert consoles (12,9),(30,12).
- **External airlocks (+fans):** 2 cyclelinked pairs — port **(1,8)+(5,8)**, starboard **(27,8)+(31,8)**, each pair tagged with `cyclelink_helper` and a dp-vent in the 3-tile vestibule between them; hazard-stripe decals and internals posters + O₂ dispensers at the inner doors. The mining dock's north wall is 5 × `poddoor` "Cargo Bay Blast Door" (id `ospreydoors`, (14,53)–(18,53)) each with a `/obj/structure/fans/tiny`, opening onto an airless railed gantry at y=54 (plating/airless, 2 anchored emergency closets at (13,54),(19,54)). A disposals mass driver (2,14) + blast door (1,14) + fan ejects trash overboard (id `osprey_disposals`).
- **EVA/emergency gear:** 8 suit storage units — 6 × standard ((8,6),(8,7) at the port airlock; (24,6),(24,7) at starboard; (12,52),(13,52) in the mining dock), 1 × engineering (22,9), 1 × atmos (27,10). 2 × anchored emergency closets on the gantry + 1 × emcloset in dorms (28,22) + 1 × firecloset (29,22); internals crate (20,45). No loose jetpacks or hardsuits mapped (SSU contents only).
- **Defenses:** None — zero turrets, guns, or armor anywhere on the hull. Protection is entirely the shutter grid: 33 reinforced-shuttle-window tiles under `poddoor/shutters` id `ospreywindows`, a bridge lockdown arc id `ospreybridge` (9 shutters, preopen), science front shutters id `ospreysci`, cargo front shutters id `ospreycargo`, and the 5 dock blast doors — all with bridge-side buttons at (13,19),(16,20),(19,19) and local buttons in science (15,36), cargo (17,36), and the dock (11,51),(21,51).
- **Department facilities:** Medbay — stasis bed (13,28), operating table + computer (14,30),(13,30), defib mount (14,30), IV drip (14,27), medical kiosk (19,28), records laptop (16,27), surgery duffel + latex gloves (13,29), blood freezer (15,29), 2 medical lockers, bodybags; **no chem dispenser, sleepers, or medical cryo**. Kitchen (in cafeteria) — microwave (2,16), oven (2,19), griddle (3,19), sink, kitchen freezer/fridge closets, dinnerware vendor (5,16); **no food processor/fryer and no hydroponics anywhere**. Research — 2 rdconsoles, autolathe (16,39), science wardrobe; **no R&D server, protolathe, circuit imprinter, experimentor, or doppler**. Robotics — AI-core board, borg/AI upload boards, cyborg-recharger board, 10 camera wallframes, robot suit + hyper cell, 2 computer frames, a decorative ripley wreck (9,44): a build-a-borg/AI kit, but **no exosuit fabricator**. Cargo — voidcrew cargo console, ore silo (17,36), ore redemption machine (19,49), ore box; mining — 2 miner lockers (KAs inside), pickaxe/scanner/hardhat rack (21,51).
- **Missing-essentials flag:** **Atmospherics area has no APC** (bounds (26,10)–(31,16); all 19 APCs fall outside it) while `/area/shuttle/voidcrew` sets `requires_power = TRUE` (`voidcrew/mapping/areas.dm:2`) — the atmos tech's room (pipedispenser, atmos console, pumps) starts unpowered. Cryopods (2 for 18 slots) are technically present but thin. Everything else essential is present.

## 3. Layout structure

Tile counts are per-area tiles (wall ring included, since walls carry the room's area).

| Zone | Bounds (x1,y1)–(x2,y2) | Tiles | Function |
|---|---|---|---|
| Maintenance (port) | (1,1)–(9,7) | 49 | Aft engine pod: 3 plasma + 3 electric engines, 3 SMES, plasma tank |
| Maintenance (starboard) | (23,1)–(31,7) | 49 | Mirror pod + 2 spare PACMANs |
| Engineering | (9,6)–(23,13) | 110 | Power core: 3 PACMANs, 2 SMES, power/atmos monitors, fueltanks |
| Atmospherics | (26,10)–(31,16) | 42 | Air/plasma tank farm, pipedispenser, atmos SSU |
| Port hallway | (1,6)–(9,15) | 38 | West flank artery, port airlock vestibule at y=8 |
| Starboard hallway | (23,6)–(31,15) | 38 | East flank artery, starboard vestibule |
| Custodial closet | (1,10)–(6,15) | 36 | Janitor kit, disposals/mass-driver ejection, pet lizard (4,13) |
| Cafeteria | (1,16)–(9,23) | 68 | Galley + diner, west window arc |
| Bridge | (12,16)–(20,21) | 54 | Cockpit + command; twin curtained officer bunks |
| Aft hallway | (9,14)–(23,25) | 86 | Horizontal artery wrapping the bridge |
| Dormitories | (23,16)–(31,23) | 62 | Cryopods, "Head" bathroom (29,19), laundry, east window arc |
| Medbay | (12,24)–(16,31) | 40 | Treatment/surgery |
| Medbay lobby | (17,24)–(20,31) | 32 | Triage/waiting, wood floor |
| Central hallway | (12,32)–(20,34) | 27 | Spine between medbay and the sci/cargo band |
| Research | (9,35)–(16,41) | 39 | RD consoles, autolathe |
| Robotics | (8,42)–(16,50) | 73 | Borg/AI construction workshop |
| Cargo office | (17,35)–(23,41) | 32 | Cargo console, ore silo |
| Warehouse | (17,42)–(24,49) | 44 | Crates, ORM |
| Quartermaster | (21,45)–(24,49) | 20 | QM office + pod-bed |
| Mining dock | (10,50)–(23,56) | 68 | Miner staging, SSUs, blast-door EVA gantry at y=53–54 |

**Corridor topology:** a vertical stack. Engineering deck (y≈1–13) → flank halls rising along x=1–9 and x=23–31 past the y=8 airlocks → crew deck (y≈14–23: cafeteria / bridge / dorms) → medbay (y≈24–31) → central hall (y≈32–34) → science-vs-cargo band (y≈35–49) → mining dock prow (y≈50–56). The aft hallway is the one cross-axis artery, so the bridge sits in a hallway ring amidships rather than at the nose.

**Adjacency choices:** medbay is sandwiched between bridge and science (paramedic central to all); science (port) and cargo (starboard) face each other across the upper band, separated by firedoors + the `ospreysci`/`ospreycargo` shutter lines at y=35; the ore chain is linear — gantry → dock → warehouse (ORM at (19,49)) → ore silo (17,36) in the cargo office; the janitor's closet sits between the cafeteria kitchen and the port hall so its disposals line picks up both; cryopods live in the dorms on the crew deck, two tiles from the bathroom and laundry — the "wake up, shower, eat" loop is one deck.

**Entry points:** main dock = port vestibule (1,8); starboard vestibule (27,8); mining gantry blast doors (north); trash-only mass-driver chute (1,14). All crew-relevant movement between decks passes the two flank halls — there is no central stair/lift, so the y=8 deck and aft hallway are the chokepoints.

## 4. Visual language & vibe

### (a) Inventory

- **Floor palette by zone** (top turfs per area, from grid expansion): cafeteria = wood ×23 + showroomfloor (checkered white) ×19; dorms = grimy iron ×16 + carpet ×9; medbay lobby = wood ×18; medbay = white ×13 + iron; research = white ×12 + textured ×6; robotics = dark ×11 + white ×10 + circuit/off ×9; bridge = dark/smooth-edge iron + royal-blue carpet bunks ×4; engineering = plating ×25 + dark ×19 with titanium/interior feature walls ×17; atmos = plating ×18; both maintenance wings = plating ×31 each; mining dock = dark iron ×31 + airless plating ×7; warehouse = smooth ×14 + dark ×10 + catwalk ×4; QM = wood ×5 + orange carpet ×2; janitor = plating ×13 + iron ×10; hallways = iron with plating/dark patches.
- **Walls/windows:** hull is titanium — 204 nodiagonal + 72 smoothing + 17 interior. Exterior glazing is exclusively reinforced-shuttle-window spawners: 46 tiles, of which 33 sit under `ospreywindows` blast shutters; SMES closets get reinforced *plasma* glass + windoors.
- **Decals (5.73 per 10 tiles):** hazard stripes at every airlock, dock door, and the gantry; `tile/neutral` wayfinding blocks in halls; dark-blue half/anticorner tiles and NT logos in the bridge; blue filled + dark-blue warning trimlines in medbay; wood siding in dorms/cafeteria; thinplating-light siding in medbay/science; `bot` path decals in the dock/warehouse.
- **Lighting (0.84 per 10 tiles, 60 fixtures):** full tubes in bridge/medbay/research/robotics; small bulbs in halls, dorms, maintenance, dock. Maintenance is deliberately dim (2–3 bulbs per 25-tile wing) with dust decals and contraband posters.
- **Clutter (2.90 per 10 tiles; 1.30 pixel-nudged):** storytelling is tabletop-arranged, not floor-scattered — captain's desk set (cigars, lighter, taperecorder, ship-area-editor) at (19,19); stamps+pens on office desks; surgery duffel on the medbay glass table; pickaxe/hardhat rack in the dock; a pet lizard and a coffin in the janitor's closet. 24 posters (4 contraband, all in maintenance). Flora ~0.
- **Density character:** 2.90 objects per floor tile — busy workrooms against plain corridors; the stats' per-room table shows robotics/research/medbay running 3–4+ obj/tile while halls sit at ~2.

### (b) The read

- **Bridge — "corporate gunboat."** Dark deck, navy accent tiles, NT logos, a railing-railed command row, and the lockdown button row. The signature move is the two officer bunks aft of the consoles — captain and HoP sleep behind fancy curtains on royal-blue carpet, two tiles from the helm. Martial-neat, slightly vain.
- **Cafeteria — "truck-stop diner."** Warm wood floor, checkered kitchen tile, red bar stools at a counter, vending glow, a window arc over the port void. This is the ship's warm room; the only cozy public space.
- **Dormitories — "barracks, slightly worn."** Grimy iron, a carpet island, lamp-lit wooden tables, laundry machine, the Head. The cryopod nook with its oversight console reads as the crew's actual bedroom — people live out of cryo here.
- **Medbay — "clean clinic, thin shelves."** White tile, blue trimlines, glass tables, one stasis bed and one op table. Clinical but visibly under-equipped (no chemistry), which suits a two-medic exploration ship patching miners.
- **Research/Robotics — "garage lab."** White floors giving way to circuit-off workshop tile, half-built computer frames, a dead ripley in the corner, boards and camera frames in piles. A tinkerer's bench, not a pristine lab — reinforced by there being no server or protolathe.
- **Engineering/Atmos/Maintenance — "honest machinery."** Plating, visible pipe/cable runs, caution signage, tank farm, PACMANs squatting on the floor, plasma tanks glowing behind glass in the dim pods. The ship's muscle and proud of it.
- **Cargo/Warehouse/QM — "company store."** Yellow-brown crate stacks, catwalk strip, ore silo humming in the office; the QM nests in orange carpet and wood with an actual bed pod — the one person besides command with private quarters.
- **Mining dock — "airlock cathedral."** Dark iron, hazard stripes, SSU row, and the five-fan blast-door wall opening onto the railed black gantry with its two emergency closets. The most cinematic threshold on the ship.
- **Color story:** pale blue-grey titanium against neutral iron everywhere, with each zone claiming one accent — navy command, white/blue medical, warm wood service, orange QM, yellow cargo, black industry. Light follows the same code: bright where work is precise, dim where it is dirty.
- **Camera moments:** (1) the bridge from the aft hallway — shutter arcs, NT logos, twin curtained bunks glowing royal blue behind the consoles; (2) the mining-dock blast wall from inside — five striped doors and fans, then nothing but the railed gantry and space.
- **Asymmetry note:** the hull is mirrored in plan (engine pods, airlocks, window arcs) but deliberately asymmetric in dressing — no two mirrored rooms share a palette, which keeps the symmetry from reading as laziness.

**Module-author rules for a native-feeling swap:**
1. **Hold the base register:** grey iron/plating floors + titanium walls; give the module exactly one accent (floor hue *or* decal family), never two. No carpeted labs, no white clinical cargo bays.
2. **Keep the hull hardware grammar:** exterior glazing = reinforced shuttle windows under `ospreywindows`-style blast shutters; thresholds = stripe decals; corridors = small bulbs, workrooms = full tubes, anything maintenance-flavored stays dim with dust.
3. **Dress with tabletops, not piles:** pixel-nudged desk arrangements and one or two story objects per room (a rack, a wreck, a pet) — the hull's density is ~2.9 obj/tile and its clutter is curated, so scattered junk reads as foreign immediately.

## 5. Modularization assessment

The hull absolutely merits conversion: at 1,007 tiles and 18 jobs it is large, and its departments are already physically self-contained blocks with single-hallway frontages — near-slot-shaped. Reference slot pattern: `/obj/modular_map_root/ship_upgrade` markers (4 in `ship_scarab_a.dmm`), modules anchored by `/obj/modular_map_connector` on `/area/template_noop` (`voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`).

Proposed slots (bounds from area expansion):

1. **Medbay suite** — (12,24)–(20,31), 9×8 (72 tiles incl. lobby). Variants: surgery-forward medbay (current), chemistry lab, psych/paramedic bay, cryo/medevać pod bay.
2. **Science wing** — (9,35)–(16,50), 8×16, splitting naturally into research (8×7) + robotics (9×9) sub-slots or one combined slot. Variants: current garage-lab, real R&D (server/protolathe), xenobio pen, exosuit fab bay.
3. **Cargo suite** — (17,35)–(24,49), 8×15 (office + warehouse + QM). Variants: current trade office, expanded warehouse, smuggling/vault, mining-refit (furnace/magmite handling).
4. **Cafeteria** — (1,16)–(9,23), 9×8. Variants: current galley-diner, bar/lounge, hydroponics galley (fixes the cook's missing supply chain), chapel/library.
5. **Dormitories** — (23,16)–(31,23), 9×8. Variants: current barracks+cryo, private cabins, expanded cryo bay. **Hard constraint: every variant must keep ≥1 cryopod + the oversight console** — this room holds the ship's only spawn points.
6. **Mining dock** — (10,50)–(23,56), 14×7. Variants: current mining staging, salvage bay, hangar/pod rack, secondary cargo pad. Keep the gantry blast-door wall as the permanent module/hull interface.

**Must stay permanent hull:** bridge (sole helm, comms, ID console, all lockdown buttons), the engineering core + atmos room (power/atmos spine), both maintenance engine wings (all 12 thrusters + SMES banks), the y=8 docking spine with both vestibule pairs and the mobile docking port, and the hallway skeleton. The cryopod nook either stays permanent or is contractually required in every dorms variant (see slot 5). Slot ids should follow the existing convention (`osprey_med`, `osprey_sci`, `osprey_cargo`, `osprey_cafe`, `osprey_dorms`, `osprey_dock`) to match this hull's already-namespaced door ids.

## 6. Patterns worth copying / anti-patterns

**Worth copying:**
- **Complete airlock kit:** cyclelinked external pair + dp-vent vestibule + tiny fans + stripes + internals poster + O₂ dispenser at the door (both y=8 vestibules). Self-contained and reusable as a module fragment.
- **Compartmentalized lockdown grid:** ship-wide window shutters on one id (`ospreywindows`), per-department shutter lines on their own ids (`ospreysci`, `ospreycargo`), a preopen bridge arc (`ospreybridge`), dock doors (`ospreydoors`) — all buttons labeled and duplicated locally + on the bridge. Ids are uniformly hull-prefixed, so **zero collision risk** when this hull's modules are mixed with others.
- **Redundant power:** 5 PACMANs in two rooms + 8 SMES in three rooms; no single fire kills the ship. Engine pods put SMES behind plasma glass with named windoors — serviceable without exposing the bank.
- **Mirrored plan, asymmetric dressing:** structural symmetry (cheap to reason about) with per-room palettes (never feels copy-pasted). Good template for module variants that must fit mirrored slots.
- **Trash-to-space done right:** disposals trunk → outlet → conveyor → mass driver → dedicated blast door + fan (ids `osprey_disposals`/`osprey_conveyor`).
- **EVA staging discipline:** SSUs at *both* airlocks *and* the mining gantry, anchored emclosets on the airless side of the gantry — gear lives where it is used.

**Anti-patterns (with evidence):**
- **Spawn-point count vs. crew size:** 18 job slots vs. 2 cryopods at (30,20)/(30,21). Works (spawn is sequential `pick()`, `voidcrew/edits/mobs/new_player.dm:142`) but roundstart egress serializes through one 2-tile nook. A hull this size should carry 3–4 pods (Luxembourg, a comparable hull, has 3). Modules that add job slots must add pods proportionally.
- **Dead spawn landmarks:** 16 `/obj/effect/landmark/start/*` remain mapped even though voidcrew spawns exclusively at cryopods — inert clutter that misleads anyone reading the map for spawn logic. Strip on conversion.
- **Jobs without facilities:** 2 Scientist slots with no R&D server/protolathe/imprinter/experimentor (only rdconsoles + an autolathe); robotics boards for borgs/AI but no exosuit fabricator; a Cook with no food processor/fryer and zero hydroponics; medbay with no chemistry. Crew can *exist* in these roles but not *progress* in them. The modular program should treat "job slot ⇒ functional workplace" as a checklist item.
- **Unpowered room:** Atmospherics has no APC while voidcrew areas require power — the one room an atmos tech must use starts dark. Watch for exactly this when modules are swapped: a module without its own APC in a `requires_power` area is a silent defect.
- **Cosmetic mount errors:** fire alarm at (4,6) and (24,21) and the extinguisher cabinet at (19,20) are rotated away from any wall; bare 5-tile smooth-wall run at (14,6)–(18,6). Minor, but they are the kind of thing automated lint flags and humans stop trusting lint over.
- **Lint heuristic lesson:** all 16 "door has no through-path" warnings were false positives — 14 are window+shutter stacks, and the 2 maintenance hatches at (5,6)/(27,6) are passable because atmos machinery is non-dense (verified in DM source: no `density = TRUE` on pumps/pipes/vents). The "unreachable pockets" at (2,1) and (25,1) are the engine wings, correctly reachable through those hatches. Density guessed from type paths alone is unreliable for this content; verify by reading the tiles, as done here.


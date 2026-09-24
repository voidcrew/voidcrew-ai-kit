# Ship Study — Phalanx-Class Super Battlecruiser (ship_nano_phalanx.dmm)

Sources: `_maps/voidcrew/ships/ship_nano_phalanx.dmm` (56×30 = 1680 tiles; 562 `/turf/template_noop` space, ~1118 hull tiles), template `voidcrew/mapping/shuttles/nanotrasen/phalanx.dm`, full-grid programmatic expansion of the TGM (all counts below are exact object counts), render `data/minimaps/ship_nano_phalanx-1.png`, plus lint/stats inputs (verified individually, see §3/§6). Coordinates are BYOND (x right, y up, origin 1,1 bottom-left).

## 1. Identity & role

- **Class/name**: "Phalanx-Class Super Battlecruiser" (`/datum/map_template/shuttle/voidcrew/phalanx`, `voidcrew/mapping/shuttles/nanotrasen/phalanx.dm`), short_name "Phalanx-Class", suffix `nano_phalanx`. Nanotrasen-aligned hull (NT signs at (30,2)-ish and (29,28), `/obj/structure/sign/nanotrasen` ×2).
- **Unlock cost**: `part_requirements = list(PART_CLASS_COMBAT = 3)` → purchase string "3 combat" (`voidcrew/mapping/_mapping.dm:216-226`). This is the highest combat cost of any ship in `voidcrew/mapping/shuttles/` (all others cost 1–2 parts). It is a monolithic legacy template: no `has_upgrade_slots`, no themes, zero `modular_map` objects in the DMM.
- **Crew complement**: 20 job slots — Captain ×1, Chaplain ×1, Station Engineer ×1, Atmospheric Technician ×1, Medical Doctor ×2, Cook ×1, **Security Officer ×10**, Assistant ×3. This is a troop/security platform: half the crew is security.
- **Actual combat fit**: no ship-mounted weapons at all (no `porta_turret`, no turret control — compare `ship_delta.dmm`/`ship_meta.dmm`, which mount `/obj/machinery/porta_turret/centcom_shuttle/weak`). The Phalanx's "battlecruiser" budget is spent on people and gear: a full armory (8 armory closets), 4 `/obj/machinery/vending/security/marine/solgov` marine vendors (46,12-14),(46,19), ERT hardsuit units, and 19 cameras. It fights by boarding, not by guns.
- **Namesake gimmick**: a complete nanite lab (purple room, x20-31 y17-21) — nanite chamber (24,20), cloud controller (21,19), chamber control (23,20), program hub (21,20), programmer (21,18). "Nano" Phalanx. Notably there is **no scientist job slot** to run it.
- **Layout serving the role**: symmetric marine carrier — two huge blast-doored hangar bays (mining north, cargo south) for away teams, a central 2-wide spine for fast east-west movement of a 10-man squad, armory and security flanking the spine next to the bridge.
- **NPC ship**: not an NPC ship — no reference under `voidcrew/modules/npc_ships/` (grep for `phalanx` there: no match). Other "phalanx" hits (`voidcrew/modules/loot/*/armory.dm`) are the unrelated "Phalanx buckler" loot item; `voidcrew/edits/machinery/camera.dm:15` cites this hull's 19 bare cameras as the motivation for per-ship camera networks.

## 2. Systems inventory

**Docking port** — 1× `/obj/docking_port/mobile/voidcrew/phalanx` at (24,30), in the north mining bay (placement is cosmetic). Template: `port_direction = 8` (WEST), `preferred_direction = 4` (EAST), `area_type = /area/shuttle/voidcrew/phalanx`.

**Cryopods (spawn points)** — **1×** `/obj/machinery/cryopod` (42,24, dorms), with `/obj/machinery/computer/cryopod` pixel-shifted onto the same tile. Cryopods self-register into `docking_port.spawn_points` (`voidcrew/modules/cryo/machine.dm:18-22`); joiners spawn at `pick(spawn_points)` (`voidcrew/edits/mobs/new_player.dm:142`) and a ship with zero pods is unjoinable (`voidcrew/edits/mobs/ship_join_menu.dm:41`). One pod is *legal* but all 20 crew file out of a single pod. ⚠ Also present: 4 inert legacy `/obj/effect/landmark/start` (captain (51,23), chaplain (33,8), cook (34,19), assistant (37,22)) — voidcrew join logic never consults them; dead cruft.

**Helm/consoles** — 1× `/obj/machinery/computer/helm` (55,16, bridge). Bridge also carries an R&D console (55,15), atmos-alert (54,18), camera monitor (53,18), security console (53,13), holopad (54,14). Elsewhere: 2× operating computers (21,11),(30,11); 2 nanite computers; cryo console (42,24).

**Engines/thrusters** — 12 total, all on the aft (west) wall x=1: 8× `/obj/machinery/power/shuttle_engine/ship/electric` at (1,10-13),(1,18-21) and 4× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` at (1,14-17). Bow faces east (bridge at x52-56). Plasma thrusters are fed by `/obj/machinery/atmospherics/components/tank/plasma` (5,10) via orange pipe run (3,15-16),(5,11-15).

**Power chain** — 8× `/obj/machinery/power/smes/engineering` each with an adjacent `/obj/machinery/power/terminal`: 4 in engineering (2,10),(2,13),(2,18),(2,21), 4 in engineering storage (7,12),(7,13),(12,12),(12,13). Generation is **only** 4× `/obj/machinery/power/port_gen/pacman` (2 of them `/pre_loaded`) at (5,17-20) — no emitter, turbine, solar, TEG, or RTG anywhere. 219 `/obj/structure/cable`. 20 APCs, all `/obj/machinery/power/apc/auto_name/directional/*` (7 north, 5 east, 4 south, 4 west); every major room covered; small windowed booths (surgery theaters, nanite cell) share parent-room APCs, matching tg practice.

**Atmospherics** — Atmos room x6-13 y15-20: O₂ canister (8,19), N₂ canister (12,19), siphon output vents (7,18) O₂ / (11,18) N₂, inlet injectors (8,18),(12,18) inside plasma-glass tank cells (13 reinforced-plasma window spawners at y18 and x2), O₂ filter (10,15), N₂ filter (11,15), airmix mixer (12,16), 3 pumps (4,15),(8,17),(12,17), visible green/cyan pipe stubs, passive vent (10,8) in eng storage. Distribution: 181 hidden layer-4 supply manifolds + 159 hidden layer-2 scrubber manifolds, 24× `vent_pump/on/layer4`, 23× `vent_scrubber/on/layer2`, 20 directional air alarms ship-wide. 3× `shuttle/heater/tank` (2,15-17). ⚠ Gap: the engine room proper (x1-6 y9-22) has **zero** supply/scrub pipes — it has an air alarm (4,21) and APC but cannot be repressurized from distro.

**External airlocks (+fans)** — 4× `/obj/machinery/door/airlock/external` on the west face, arranged as two cyclelinked pairs with `/obj/machinery/atmospherics/components/binary/dp_vent_pump/layer4` chambers between them: (14,9)+(14,11) around (14,10), and (14,20)+(14,22) around (14,21) — proper in-line cycling airlocks (cyclelink helpers present); exterior approach at x14 y7-8 is open space. 23× `/obj/structure/fans/tiny`: 11 under each hangar blast row (y=1 and y=30, x18-28) plus 1 at the chapel mass-driver hatch (44,6).

**EVA/emergency gear** — 7 suit storage units, ERT-themed per department: commander (46,21, captain's), 2× security (51,17-18), 2× medic (24,13),(27,13), 2× engineer (2,19-20); inquisitory MODsuit (32,9, chapel office); 2× O₂ tank dispensers (17,5),(17,26); 4 double-emergency-O₂ on the mining rack (29,26); fireaxe cabinet (5,14); 2 loaded defibrillators (22,13),(29,13); 13 fire alarms; 44 firedoors (31 regular + 13 heavy) at nearly every threshold.

**Defenses** — no turrets/ship guns (see §1). Physical security: 4× `/obj/machinery/door/airlock/highsecurity` (45,15),(45,16),(48,11),(49,11); 4× command airlocks (48,20),(49,20),(52,15),(52,16); armory closets `armory1` ×3 (51,8-10), `armory2` ×3 (46,8-10), `armory3` ×2 (49,7-8); warden (48,8) + contraband (48,7) closets; 4 sec lockers (48,14-17); bomb closet (49,15); L3 closet (49,16); wall peppertank (51,18); 2 rechargers (51,19); 14 bridge-arc blast doors over windows (x53-56 y12-19); 19 cameras.

**Missing/flagged essentials** —
- Only **1 cryopod for 20 job slots** (legal, but a spawn bottleneck).
- **No brig/holding cells** for 10 security officers — the only cell-like space is the nanite-chamber nook behind a `brigdoor` windoor (27,19).
- **No disposals system at all** (0 disposal machinery/pipes).
- **No permanent power generation** — a 20-crew warship runs on 4 portable PACMANs.
- **No hydroponics/botany** despite Cook slot; kitchen is fully tooled otherwise (gibber (35,23), processor (34,21), deepfryer (35,24), griddle (35,21), oven (32,21), 2 microwaves, 3 fridges, freezer airlock (33,22), dinnerware vendor (35,25)).
- **No bathrooms** (0 toilets/showers/sinks/mirrors).
- No crematorium, though 5 crematorium access helpers are mapped on morgue/chapel doors.
- Comms OK: `telecomms/allinone` (46,7, inside the armory), fax (46,22).

## 3. Layout structure

Bilateral symmetry about the horizontal spine (central hall, y15-16). Engines west (aft), bridge east (bow). 19 interior areas + 2 hallway areas:

| Room | Area path suffix | Bounds | Tiles | Function |
|---|---|---|---|---|
| Engine room | `engineering` | x1-6, y9-22 | 72 | 12 thrusters, 4 SMES, 4 PACMANs, plasma tank, heaters |
| Engineering storage | `engineering/storage` | x6-13, y8-14 | 49 | 4 SMES, tool lockers, pipe dispenser |
| Atmospherics | `engineering/atmospherics` | x6-13, y15-20 | 48 | O₂/N₂ tanks, filters, mixer, canisters |
| Medical Equipment (west corridor) | `medbay/storage` | x13-17, y9-22 | 50 | corridor + med lockers/vendors, med techfab (17,12), the two docking airlock stacks |
| Aft Hall | `hallway/aft` | x15-30, y7-24 | 119 | west ring corridor; hallway vendors at (30,7-9),(30,22-24); sofa nook (26-28,24) |
| Mining Bay (north) | `cargo/mining` | x16-30, y25-30 | 90 | ORM (18,25), autolathe (17,28), pickaxe/scanner racks (28-29,26), ore boxes |
| Cargo Bay (south) | `cargo` | x16-30, y1-6 | 90 | mostly empty warehouse, ore boxes, O₂ dispenser |
| Nanite Lab (north) | `nanites` | x20-31, y17-21 | 60 | nanite suite + chem corner (dispenser (30,19), master (30,20), heater (30,18)) |
| Medbay (south) | `medbay` | x20-30, y10-14 | 55 | two glass-fronted surgery theaters, 2 stasis beds, ERT medic suits |
| Central Hall | `hallway/central` | x20-44, y15-16 | 50 | 2-tall east-west spine, stair decal tiles mid-hall, plaque (44,16) |
| Kitchen (north) | `kitchen` | x31-36, y17-26 | 55 | full kitchen + cold room |
| Cafeteria (north) | `cafeteria` | x37-41, y17-25 | 45 | diner seating |
| Dormitories (north) | `dorms` | x42-45, y17-25 | 28 | 4 curtained bunks, **the cryopod**, plants, a loose combat shotgun |
| Morgue (south) | `medbay/morgue` | x31-36, y11-14 | 24 | 3 morgue trays |
| Chapel (south) | `chapel` | x37-44, y6-14 | 72 | pews, altar (40,8), mass-driver funeral launcher (44,8) |
| Chapel Office (south) | `chapel/office` | x31-36, y6-10 | 30 | nullrod, soulstone, MODsuit, nexus |
| Security Equipment (east) | `security` | x45-51, y12-19 | 56 | sec lockers, 4 marine vendors, suits, rechargers |
| Armory (southeast) | `security/armory` | x45-52, y6-11 | 47 | 8 armory closets, telecomms, highsec doors |
| Captain's Office (northeast) | `bridge/captain` | x45-52, y20-24 | 40 | fax, display case (50,21), captain's bunk (51,23), Renault + dogbed (46,23) |
| Bridge (far east) | `bridge` | x52-56, y12-19 | 38 | helm (55,16), consoles, window/blast arc |

**Corridor topology**: one load-bearing spine (central hall y15-16, x20-44) + the aft-hall ring around the med/nanite block + the med-storage column (x13-17) linking the west wing. The west wing chains: central hall → aft hall → windoor checkpoint (17,15),(17,16) → med-storage column → engineering airlocks (13,15),(13,16) → atmos → eng storage (doors (9,14),(10,14)) → engine room (doors (6,15),(6,16)). Public glass airlocks (20,15),(20,16) gate the spine at the aft hall.

**Entry points**: (1) two west-face cycling airlock stacks (x14); (2) north hangar blast row (y30, x18-28, 11 poddoors+fans) with inner blast row (y25, x21-25) and 6 control buttons; (3) south hangar blast row (y1, x18-28) with inner row (y6, x21-25, id group `phcargooneblastdoor3` at (25,6)); (4) chapel mass-driver hatch (44,6). The bays can be opened fully to space while fans hold ship pressure.

**Lint verification** (38 warnings, mostly false positives as the brief predicted):
- "Unreachable pocket: 91 tiles at (1,10)" — **false**. My own BFS (airlocks/windoors/firedoors passable, walls/windows/machines not) yields a single connected component of 653 open tiles spanning x3-55 y1-30; the only true pockets are 1-tile service cells at (7,19),(10,8),(11,19) (canister/injector cells in atmos — fine).
- 18 "door has no through-path" — all false: (53-56,12-19) are the bridge blast-door/window arc; (25,6),(14,9),(14,11),(14,20),(14,22) are poddoor/external-airlock stacks; (10,14),(13,16) are one leaf each of double engineering airlocks whose other leaf ((9,14),(13,15)) clears.
- 4 "furniture-locked" tiles — real but trivial: loot on enclosed glass surgery tables (21,13),(30,13) and cornered mining racks (29,26),(32,18); items remain clickable, just not stand-on-able.
- Mount warnings — 2 real (cosmetic): `firealarm/directional/south` at (28,5) floats over open floor; another at (40,18) is mounted on a window (40,17). The 8 chair/stool "no wall" flags are nonsense — stools are free-standing.

## 4. Visual language & vibe

### (a) Inventory

- **Hull**: 265 titanium walls (143 `nodiagonal` + 122 regular) — the standard grey NT shuttle hull.
- **Floor palette per zone** (exact turf counts): halls = plain iron grey (88 aft + 48 central) with a 24-tile **neon-purple carpet runner** in the aft hall; cargo/mining = bare iron (69+68) with yellow/black "danger" thinplating at blast rows; engineering = raw dark plating (60); eng storage/atmos = dark `floor/engine` (26+22) with 4 O₂-blue and 4 N₂-green accent engine tiles; medbay + med storage = **blue titanium tiles** (42+32); nanites = **purple titanium tiles** (42); kitchen = white + freezer-floor checker (10 white, 13 freezer); cafeteria = white/iron checkerboard (15+15) over 9 plating patches; dorms + captain's = warm wood (22+20) with 32 wood-siding + 9 corner decals; chapel = dark iron (31) + **red carpet aisle (15) flanked by blue carpet (8)**, office black carpet (12); morgue = dark iron (15); security/armory = dark `floor/engine` (48+25); bridge = executive-blue carpet (18) over plating (14).
- **Walls/windows**: 44 reinforced-shuttle window spawners (surgery theater fronts x21-29 y10/y14, chapel/cafeteria south+north rows, bridge arc), 13 reinforced-**plasma** spawners (atmos tank cells + engineering west face x2 y14-17), 4 tinted dorm windows (43,18-24), 34 directional reinforced panes flanking security/armory locker rows, 2 grilles (39,17),(40,17).
- **Decals**: 70 thinplating sidings, 41 wood sidings/corners, 8 yellow filled warning trimlines + 5 white warning + 6 white corners (hangar thresholds), 6 blue sidings (medbay boundary), "danger" icon_state sidings under every bay blast door.
- **Lighting**: 77 fixtures = 0.90/10 tiles: 47 full tubes, 19 small bulbs, 11 directional. Chapel, morgue, and armory run deliberately sparse (small bulbs); surgery and kitchen are bright full-tube.
- **Clutter/greebles**: 0.97 clutter/10: 13 posters (incl. contraband "Atmosia Independence" and "hacking guide" in engineering), 16 department signs (6× science directions for one nanite lab, 4× medbay, 2× holy, 2× NT), 8 kirbyplants (0.09 flora/10), golden plaque in eng storage (8,13), static plaque in the central hall (44,16), cobwebs ×3 + oil stain in engineering, dogbed + Renault in the captain's office, candle boxes ×4 + bibles ×3 in the chapel.
- **Density character** (stats file): 1.86 obj/floor-tile, 1.64 decals/10 — a medium-dense ship with polarized rooms: chapel office and kitchens are packed (lint: 4.55 obj/t for the chapel office), surgery/security ~2.1, and the two hangar bays are near-empty (1.10-1.35) aircraft-carrier decks.

### (b) The read

- **Engine room / west wing** — *grungy, lived-in machine shop*. Raw plating, exposed orange plasma line, PACMANs parked against the wall, cobwebs and an oil stain in the corners, a golden plaque over the SMES bank like an old ship's yard plate. The only room with visible decay — the mapper's nod to "this boat is old".
- **Atmos** — *competent engineer's closet*: glass tank cells (plasma windows), color-coded O₂/N₂ canisters, cyan/green visible pipes. Readable at a glance; the plasma-glass cells are the room's jewelry.
- **Med-storage corridor** — *cool, clinical antechamber*: blue titanium floor, med vendors and lockers, windoor checkpoint. It feels like walking through the ship's dispensary to get to the greasy end.
- **Medbay** — *sterile showcase surgery*. Two identical glass-fronted operating theaters facing the aft hall, blue tile, white glass tables, stasis beds in orange. **Camera moment #1**: looking down the hall at the twin windowed surgeries — cleanest composition on the ship.
- **Nanite lab** — *the mad-science jewel box*. Saturated purple tile (the only purple room), black greebled machines, the nanite chamber behind a brigdoor windoor like a holding cell — the room literally frames human experimentation. **Camera moment #2**: the purple lab glowing against the grey spine.
- **Hangar bays** — *military freight decks*. Huge, empty, chevron-trimmed blast rows with fans; racks of 10 pickaxes and scanners by the ORM read as a mustering line for away teams. The emptiness is the point — these rooms are for staging.
- **Central/aft halls** — *utilitarian artery* with one vanity: a neon-purple carpet runner down the west corridor, as if someone tried (and failed) to make a warship feel like a station.
- **Kitchen/cafeteria** — *retro diner*: checkerboard floor, red stools, green lamp, plants. The warmest public space; asymmetric clutter (bar stools along the west counter, tables east) keeps it casual.
- **Dorms** — *cramped but personal*: wood floor, four curtained bunks, tinted windows, a plant per bunk, and a combat shotgun left on the floor by the cryopod — one item telling you exactly who sleeps here.
- **Chapel** — *gothic solemnity*: near-dark room, red carpet aisle with blue borders, twin pew columns facing the altar, candle boxes, dim small bulbs — and a mass-driver funeral rail firing out the south wall. The deliberate darkness is the mood.
- **Security/armory** — *martial, red-on-black*: dark engine flooring, rows of red sec lockers and marine vendors, highsec doors. Reads as a barracks armory because it is one.
- **Bridge + captain's office** — *old-Navy formality*: executive blue carpet, the full window arc behind blast doors (the bridge's own camera moment), wood office with poker table, fax, display case, and a pet fox.

**Rules a swapped-in module MUST follow to feel native**:
1. **Color-code by department, and only by department** — blue = medical, purple = science, white = kitchen, wood = living quarters, dark engine-floor = security/engineering, dark+red = chapel. A module that introduces a new hue (or mixes palettes within one room) will read as foreign immediately; the whole hull's wayfinding is chromatic.
2. **Match the military-warehouse contrast** — workrooms dense and greebled (2+ obj/tile, layered pipe/cable underfoot), hangars/transit spaces near-empty with chevron/danger trimlines at every blast threshold. No cozy clutter in corridors or bays.
3. **Seal every opening the hull's way** — window arcs are always `reinforced/shuttle` window spawner + `poddoor` on the same tile, and any space-facing bay door gets a `fans/tiny` under it; department thresholds get firedoors. A module with bare glass or unfanned space doors breaks both the look and the air logic.

## 5. Modularization assessment

The hull merits conversion: it's large (1118 tiles), department-complete, and already zoned into near-rectangular, door-isolated blocks with a permanent spine. No `modular_map_root/ship_upgrade` markers exist yet (0 in DMM); the pattern to follow is `ship_scarab_a.dmm` + `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md` (slot markers in hull, module DMMs anchored by `/obj/modular_map_connector` on `/area/template_noop`).

Candidate slots (bounds, WxH, variants):

1. **North hangar — Mining Bay** x16-30 y25-30, 15×6 (90 tiles). Already a self-contained box behind its own blast rows, vents, fans, and APC. Variants: mining outfitting (current), cargo warehouse, small-craft hangar pad, mech bay, hydroponics bay.
2. **South hangar — Cargo Bay** x16-30 y1-6, 15×6 (90 tiles). Mirror of slot 1; keeping the two bays as independent slots doubles the combination space. Variants: warehouse (current), trade dock, vehicle bay, brig/prisoner transport (fills the no-brig gap), firing range.
3. **Nanite Lab** x20-31 y17-21, 12×5 (60 tiles). The gimmick room; single entrance off the aft hall, own APC/vents. Variants: nanite lab (current), xenobio, genetics, robotics (a robotics vendor already sits in the hall at (30,7)), chemistry lab (chem machines already here at (30,18-20)).
4. **Medbay surgery block** x20-30 y10-14, 11×5 (55 tiles). Twin-theater block with glass fronts. Variants: surgery suite (current), medical+chemistry ward, cloning/body bank (morgue next door), psych/dorm ward.
5. **Chapel block (chapel + office + morgue)** x31-44 y6-14, ~14×9 (~126 tiles across three areas). Variants: chapel+funerary (current, keep the mass-driver hatch as permanent hull — it pierces the south hull at (44,6)), bar/lounge, library, dojo/gym, arcade/theater.
6. **Kitchen + cafeteria** x31-41 y17-26, ~11×10 (~100 tiles). Variants: kitchen+diner (current), hydroponics+kitchen, cantina/bar, galley-less vending food court.
7. **Armory** x45-52 y6-11, 8×6 (47 tiles). Highsec-doored box off security. Variants: armory (current), brig/holding wing (fixes the ship's biggest functional hole), evidence/forensics, firing range. Caveat: `telecomms/allinone` (46,7) lives inside it — comms must move to permanent hull or be mandated per-variant.

**Must stay permanent hull**: engine room + SMES bank (x1-6 y9-22), eng storage + atmos (x6-13 y8-20), the med-storage corridor with both docking airlock stacks (x13-17 y9-22 — this *is* the docking spine), aft hall ring, central hall, bridge (x52-56 y12-19), captain's office, security equipment room (the 10-officer identity), all power/atmos trunks, and the **sole cryopod**. The cryopod currently sits in the dorms (42,24) inside what would be slot territory: either relocate it onto the permanent spine, leave the dorms out of the slot set, or make "≥1 cryopod per variant" a hard module requirement (the join flow hard-blocks ships with zero pods).

## 6. Patterns worth copying / anti-patterns

**Copy**:
- **Fan-backed hangar blast rows**: 11 `poddoor` + `fans/tiny` stacks per bay edge (y1/y30, x18-28) let entire bays open to space without depressurizing the ship — the cleanest hangar pattern in the fleet; ideal as a standard module boundary.
- **In-line cycling airlocks**: external-airlock / dp-vent chamber / external-airlock stacks ((14,9)-(14,11), (14,20)-(14,22)) with cyclelink helpers — a proper 3-tile cycling vestibule, rare on ships.
- **Full-coverage hidden atmos**: layer-4 supply + layer-2 scrubber manifolds under every room (181+159 pipes) with per-room vent/scrubber/alarm triplets (24/23/20) — module authors should be required to extend exactly this pattern.
- **Chromathic wayfinding**: every department owns one floor hue (§4); players navigate a 56-tile ship by color alone.
- **Blast-door-over-window arcs**: 40 window spawner + poddoor stacks give big space views that seal on command — the bridge arc is the ship's signature shot.
- **Firedoors on every threshold** (44) and `auto_name/directional` APCs everywhere (20) — zero naming labor, full coverage.
- **One-item storytelling**: shotgun by the cryopod (43,24), golden plaque in the SMES bank (8,13), dogbed + fox in the captain's office, cobwebs only in engineering.

**Avoid**:
- **Spawn budget vs crew size**: 20 job slots, 1 cryopod (42,24). Legal (join only requires ≥1 pod), but a 20-player crew single-file through one pod is a hard spawn bottleneck; every 20-slot hull should map pods ≈ ⅓–½ of slots. Modular conversion must never let a variant drop the count to zero.
- **Dead legacy landmarks**: 4 `/obj/effect/landmark/start` (captain/chaplain/cook/assistant) that voidcrew's join code never reads — pure misdirection for future mappers. Strip them during conversion.
- **Orphan and partial blast-door ids**: the "phpublicblastdoors" button at (53,14) controls **no** poddoor (id count: button 1, doors 0); only 4 of the 14 bridge-arc poddoors carry `phbridgeblastdoors`, so "Bridge Blastdoor Control" opens less than a third of the arc; cargo ids are fragmented into four groups (`phcargooneblastdoor` ×4, `...2` ×7, `...3` ×6, `...4` ×3) spanning both bays. Module slicing must re-namespace ids per slot or doors will cross-trigger (or, as here, never trigger).
- **Name/loadout mismatch**: "Super Battlecruiser" at the fleet's top combat price (3 parts) with zero ship-mounted weapons while cheaper combat hulls (`ship_delta`, `ship_meta`) mount turrets. If the class fantasy is guns, the map must deliver guns — or the template should say "Marine Carrier".
- **No permanent generator**: 8 SMES + 8 electric thrusters on 4 PACMANs; when the plasma runs out the ship goes dark. A battlecruiser needs a real engine (TEG/emitter/RTG) or documented fuel logistics.
- **Unventilated engine room**: x1-6 has an air alarm but no supply/scrub pipes — a leak there is permanent. Modules containing engines should mandate at least one vent/scrubber pair.
- **Jobs without facilities / facilities without jobs**: 10 sec officers, no brig (only the nanite cell's brigdoor (27,19)); mining bays with 10 pickaxes + ORM, no miner slot; a full nanite lab + R&D console + robotics vendor, no scientist slot. Template job lists and mapped departments should be audited as a pair.
- **Buried/odd maintainables**: telecomms all-in-one locked inside the armory (46,7); a `/obj/item/areaeditor/shuttle` (a shuttle-creation debug item) left on the bridge floor (55,14); morgue/crematorium access helpers with no crematorium mapped; two floating fire alarms ((28,5) mid-floor, (40,18) on a window). Small, but each is the kind of legacy cruft a module converter will otherwise faithfully propagate.


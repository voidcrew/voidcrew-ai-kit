# Ship Study — Thunderbird-class Emergency Military Vessel (ship_nano_thunderbird.dmm)

- Map: `_maps/voidcrew/ships/ship_nano_thunderbird.dmm` (TGM, 20×19 = 380 tiles; 212 open floor, 98 walls, rest `/turf/template_noop`)
- Template: `voidcrew/mapping/shuttles/nanotrasen/thunderbird.dm` (`/datum/map_template/shuttle/voidcrew/thunderbird`)
- All coordinates below are BYOND (x right, y up, origin 1,1 bottom-left), verified by programmatic expansion of the TGM grid.

## 1. Identity & role

- **Class/purpose**: "Thunderbird-class Emergency military vessel" (`short_name = "Thunderbird-Class"`), a Nanotrasen response ship (`nanotrasen/` template dir, SolGov marine vendor aboard).
- **Unlock cost**: `part_requirements = list(PART_CLASS_COMBAT = 2)` — costs 2 combat-class ship parts (`thunderbird.dm:5`; format documented in `voidcrew/mapping/shuttles/_shuttle.dm:9-14`).
- **Crew (9 slots)**: Captain ×1 (officer), Station Engineer ×1, Atmospheric Technician ×1, Scientist ×2, Medical Doctor ×2, Security Officer ×2 (`thunderbird.dm:7-45`).
- **Docking port**: `/obj/docking_port/mobile/voidcrew/thunderbird` at (13,1), `port_direction = 8` (WEST), `preferred_direction = 4` (EAST) — see anti-patterns: the actual airlock is on the *south* edge, so `port_direction` looks stale.
- **NPC ship?** No. `grep -ri thunderbird voidcrew/modules/npc_ships/` returns nothing; the only repo match for `nano_thunderbird` is the template itself.
- **Modular readiness**: template does not set `has_upgrade_slots` (default `FALSE`); the map contains **zero** `/obj/modular_map_root` markers (compare `ship_scarab_a.dmm`, which has 4).
- **How the layout serves the role**: the hull is a gun-deck with a crew attached. West band is engines/power; the hallway spine is flanked by a security equipment room and a separate armory holding 11 guns; 7 ERT-grade MOD suit units are distributed by department. The cargo bay doubles as a mining bay, giving the "emergency" vessel a self-sufficiency side role.

## 2. Systems inventory

**Docking & spawn**
- Mobile docking port ×1: `/obj/docking_port/mobile/voidcrew/thunderbird` (13,1), stacked with `/obj/machinery/door/airlock/external` + `/obj/structure/fans/tiny` on the map's only `/turf/open/floor/iron` tile. This is the ship's **only personnel entrance**.
- Cryopods ×2: `/obj/machinery/cryopod{dir = 4}` at (11,7) and (11,6) — the spawn points; they self-register with the port's `spawn_points` list and are reusable (`voidcrew/modules/cryo/machine.dm:18-31`). Plus `/obj/machinery/computer/cryopod` at (12,7), wall-mounted via `pixel_y = 32`.

**Command**
- Helm ×1: `/obj/machinery/computer/helm` (19,10). Supporting: crew monitor (19,11), R&D console (19,9), holopad (18,11), intercom (17,9). One office chair (18,10). Single point of failure: exactly one helm.

**Propulsion** (all thrusters `dir = 4`, a line along the west hull)
- 6 × `/obj/machinery/power/shuttle_engine/ship/electric` (`engine_power = 10` each): (1,7), (1,8), (1,12), (1,13), (2,4), (2,16).
- 2 × `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` (`engine_power = 25`, `fuel_use = 20`): (2,5), (2,15), each paired with a `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` at (3,5) / (3,15) (heater latching requires cardinal adjacency + matching dir, `voidcrew/modules/shuttle/engine/fuel.dm:82-94` — both satisfied).
- Total installed engine power: 6×10 + 2×25 = **110**.
- Fuel chain: `/obj/machinery/atmospherics/components/tank/plasma` (7,11) → visible orange pipe via (6,11) → "engine fuel pump" `/obj/machinery/atmospherics/components/binary/pump{dir = 8}` (5,11) → orange trunk running the full height of column x=4 → both heaters.

**Power**
- Generation: 5 × `/obj/machinery/power/port_gen/pacman` at (2,9), (2,10), (2,11), (5,12), (6,12), all on cable; fuel crate with 30 plasma sheets at (6,8). No SMES-free backup generator type, no solar.
- Storage: 5 × `/obj/machinery/power/smes/engineering` — four racked behind window/windoor enclosures at (2,7), (2,13), (3,4), (3,16), one open at (5,10); 5 × `/obj/machinery/power/terminal` at (3,7), (3,13), (4,4), (4,10), (4,16).
- Distribution: 74 cable pieces; 7 × APC, exactly one per room — engineering (6,8), security (10,16), armory (9,4), hallway (12,9), cargo (15,13), bridge (18,11), dorms (17,6).

**Atmospherics**
- Source: `/obj/machinery/atmospherics/components/tank/air{piping_layer = 4}` (7,9) → supply trunk (7,10) → (8,10) under the maintenance hatch → hallway trunk at y=9–11 → all rooms. Waste: scrubber loop runs to a hidden pipe **inside the wall** at (10,18) → `/obj/machinery/atmospherics/components/unary/passive_vent/layer2` at (10,19), a 1-tile plating pocket open to space. (This is the lint file's "unreachable pocket (10,19)" — a false positive; it's the deliberate waste outlet.)
- 6 × vent pumps: bridge (18,10), hallway (11,9), security (7,16), armory (7,5), dorms (14,6), cargo (15,14).
- 6 × scrubbers: bridge (18,9), hallway (15,11), security (8,14), armory (9,4), dorms (13,3), cargo (14,16).
- 6 × air alarms: hallway (11,11), dorms (11,2), armory (6,3), security (10,13), cargo (12,14), bridge (18,9).
- **Engineering has no vent, no scrubber, no air alarm** — distro/scrubber lines pass through it but never open into it.
- Portables: 1 × O₂ canister (10,15), 1 × O₂ tank dispenser (6,15), both in security.

**External openings**
- Main airlock (13,1) + tiny fan — single-door, no cycling.
- Cargo bay north edge: 4 × `/obj/machinery/door/poddoor{id = "cargodoors"}` each with a tiny fan at (12–15,19), controlled by button "Blast Door Control" at (15,17). No other external exits.

**EVA / emergency gear**
- 7 × suit storage units (all ERT responsory MOD suits, `voidcrew/machinery/suit_storage_unit.dm`): 3 × security (6–8,17), 2 × engineer (2,8), (2,12), 1 × medic (16,4), 1 × commander (17,11). 1 × security jetpack (10,13).
- **Zero** fire alarms, **zero** extinguisher cabinets, **zero** emergency closets or toolboxes anywhere on the hull.

**Defenses**
- Armory (x5–10, y2–8): 4 × laser gun (7,3), 2 × e-gun (9,3), 3 × disabler (8,3), 2 × riot shotgun (6,3), 4 × boxes of rubbershot (6,6), pepperspray tank (7,6), recharger (8,7).
- Security room: 5 × sechailer SWAT masks (10,14), recharger (7,14), `/obj/machinery/vending/security/marine/solgov` (9,17), sec wardrobe (10,17). Bridge recharger (17,9). No brig/cell, no sec records console.
- Ship-class weapons: none mapped — combat capability is the `PART_CLASS_COMBAT = 2` unlock, not installed ship guns.

**Missing-essentials verdict**: docking port ✓, cryopods ✓, helm ✓, engines ✓, full power chain ✓, distro+waste atmos ✓, APC in every room ✓. Flagged gaps: engineering atmos triad absent; no fire-response equipment; single helm; single personnel airlock.

## 3. Layout structure

Room-by-room zoning (open-tile counts from the TGM parse; windows/doors counted in their room):

| Room | Bounds (x, y) | Open tiles | Function |
|---|---|---|---|
| Engineering | x1–8, y3–17 | 55 | Engines (x1–2), SMES racks (x2–3), PACMAN row, atmos tanks (x7), fuel trunk (x4) |
| Security Equipment | x5–11, y13–19 | 28 | Suit storage, vendor, wardrobe, O₂ supplies; 3 shuttle windows on y18; space-exposed vent pocket (10,19) |
| Armory | x5–10, y2–8 | 19 | Gun racks (y3, y6–7), recharger |
| Hallway | x9–15, y9–11 | 21 | Central spine; pipe/cable trunk; APC+air alarm |
| Cargo Bay | x12–17, y12–19 | 36 | Mining bay: ORM (14,12), ore silo (17,13), autolathe (17,14), mech charger (12,15), blast doors y19 |
| Dormitories | x11–17, y1–7 | 40 | Cryo (11–12,6–7), mess (x11–12, y2–5), gym (14,7), medical corner (x14–17, y2–7), main airlock (13,1) |
| Bridge | x16–20, y8–12 | 13 | Helm/crew/R&D consoles facing 3 nose windows (20,9–11) |

**Topology**: strict hub-and-spoke. Every room touches *only* the hallway via exactly one door — security `/obj/machinery/door/airlock/security/glass` (9,12), armory same type (9,8), engineering `/obj/machinery/door/airlock/maintenance_hatch` (8,10), cargo `/obj/machinery/door/airlock/mining/glass` (13,12), dorms `/obj/machinery/door/airlock{name = "Dormitories"}` (13,8), bridge `/obj/machinery/door/airlock/command/glass` (16,10). No room-to-room adjacencies exist anywhere.

**Flow**: dock at the south airlock → dorms → north into the spine → branch west (armory/engineering/security) or east/north (bridge/cargo). The bridge nose is a dead end; engineering is a dead end; security and armory are dead ends. Roundtrip traffic is unavoidable.

**Adjacency choices worth noting**: cryopods sit one wall away from the armory's gun racks; the medical corner is as far as possible from the security spaces it presumably serves; the cargo bay's blast-door row shares a wall band with security's exterior windows, putting the two most breach-prone surfaces on the same north face.

## 4. Visual language & vibe

### (a) Inventory

- **Floor palette**: `/turf/open/floor/mineral/titanium` (light grey) for every civilized space; bare `/turf/open/floor/plating` only in engineering and the window/vent pockets; exactly one iron tile at the dock airlock (13,1).
- **Walls**: titanium mineral walls throughout, with `/nodiagonal` variants marking specific rooms (98 wall tiles). Glazing: 10 reinforced shuttle-window spawners (exterior), plasma windows screening the engine heaters (3,5)/(3,15), and reinforced window + east-facing windoor enclosures used as see-through security grilles in front of the SMES racks and the dorms servery.
- **Decals**: 17 total and 100% `/obj/effect/turf_decal/tile/blue` — 8 on the bridge, 9 in the dorms' medical corner. Blue is used strictly as a command/medical function code, never decoratively.
- **Lighting**: 16 plain tube lights (0.75 per 10 tiles), no small bulbs, no colored fixtures, no dark-corner staging. Sparse but even.
- **Clutter**: 3.16 items/10 tiles on average, but extremely concentrated — most floors are bare while storage tiles are stacked deep: 4 rubbershot boxes on one rack (6,6), 5 sechailers on one rack (10,14), 13 atoms on the food-crate tile (11,4) with pixel-nudged beans/beer/rations. Pixel-nudged atoms overall: 0.47/10 tiles. Zero flora; signage/wall-gear 0.38/10.
- **Density character**: 1.95 objects per floor tile — lean military fit-out with dense "supply moment" tiles.

### (b) The read

- **Engineering** is the industrial stern and proud of it: dark plating, the orange fuel trunk laid visibly across the room like an exposed artery, generators and battery racks in disciplined rows, plasma glass letting you stare at the thruster heaters. Mood: martial-industrial, machine-first.
- **Security + armory** is the ship's thesis statement. Racks stacked 4–5 deep with ordnance, SWAT masks, and armor against flat grey-on-grey, punched by red sec airlocks. The armory's south wall — lasers, disablers, e-guns, shotguns in a row at y3 — is **camera moment #1**: a gun wall that reads instantly at spawn-in.
- **Cargo bay** reads as a working dock: pickaxes, scanners, ORM, silo and a mech charger lined up under a 4-wide blast maw. **Camera moment #2** is those poddoors opening onto fan-glow and raw stars.
- **Dormitories** is deliberately split-brained: west half is lived-in cozy (microwave with donkpockets, a raw pizza, beer and beans, corner sofas, a weightlifter), east half snaps clinical with blue decals, stasis bed and operating table. It implies a crew that eats, lifts, and patches each other up in the same 40 tiles.
- **Bridge** is the clean nose: blue decal grid, three consoles, three windows, commander's MOD suit standing in the corner like a ceremonial guard. Ordered, professional, slightly sterile.
- **Hallway** is pure utility — the one space with no story, and it doesn't need one.

**Rules a swapped-in module must follow to feel native**:
1. Titanium floors and walls; blue tile decals are reserved for command/medical functions — a module that carpets itself or decals everything breaks the code.
2. Clutter must be stacked storage on racks/tables with a supply or ordnance story, never scattered decoration; bare floor is the default state.
3. Plain tube lights only, evenly placed; if the module is engineering-flavored, switch to bare plating and show one visibly colored pipe trunk instead of hiding it.

## 5. Modularization assessment

This hull **merits conversion**. 212 floor tiles in six clean rectilinear blocks around a single corridor is close to the ideal carving case, and the template already has the `has_upgrade_slots` / `upgrade_slot_ids` machinery waiting (`_shuttle.dm:22-33`).

**Must stay permanent hull**:
- Engine wall + engineering core (x1–8, y3–17): all 8 thrusters, heaters, fuel tank/pump, 5 SMES, 5 PACMANs. This is the ship's irreducible machine room.
- Hallway spine (x9–15, y9–11): carries the distro/scrubber/cable trunk every module taps into.
- Bridge (x16–20, y8–12): sole helm.
- Docking airlock + mobile port tile (13,1).
- **Both cryopods (11,6–7)**: they currently live inside the dorms block. If dorms becomes a slot, the spawn points must be re-homed into permanent hull (e.g., a 2-tile cryo nook off the hallway) — otherwise a module swap silently deletes the ship's only spawn points.

**Candidate slots** (bounds are current walls; sizes are WxH of the walled footprint):

1. **Security block (NW)** — x5–11, y13–19, 7×7, 28 open tiles. Variants: security equipment (current), medbay (frees medical from the dorms), science lab (gives the 2 scientist slots an actual workplace), brig+holding.
2. **Armory block (SW)** — x5–10, y2–8, 6×7, 19 open tiles. Variants: armory (current), workshop/mech bay, holding cells, shield/generator room.
3. **Cargo bay (NE)** — x12–17, y12–19, 6×8, 36 open tiles. Variants: mining bay (current), freight warehouse, hydroponics/galley, hangar nook. The blast-door row at y19 and its button (15,17) should remain permanent hull — it's the hull opening; the module supplies only the interior.
4. **Dormitories (SE)** — x11–17, y1–7, 7×7, 40 open tiles. Variants: barracks+mess+med (current), cryo hotel, recreation/bar, expanded medbay. Keep the (13,1) airlock tile and cryopods permanent (above).

Module-connection convention this hull already suggests: every room carries its own APC + vent + scrubber fed from the hallway trunk, so each module should terminate its power/atmos at fixed tap tiles on the spine (existing taps at (9,9–11) and (13,9–11)).

## 6. Patterns worth copying / anti-patterns

**Worth copying**
- **One APC, one vent, one scrubber, one air alarm per room, no exceptions** (6 of 7 rooms — coordinates in §2). This is exactly the coverage a module validator should enforce per-module.
- **SMES racks behind reinforced window + windoor** (Ns tiles at (2,7), (2,13), (3,4), (3,16)): readable, theft-resistant, looks engineered. Cheap pattern, big payoff.
- **Poddoor + tiny-fan stacks for space doors** (cargo row (12–15,19)) and a fan under the main airlock (13,1): the voidcrew-standard cheap seal; modules with hull openings should reuse it verbatim.
- **Scrubber waste dumped via hidden pipe through a wall to a space-exposed passive vent** (pipe-in-wall (10,18) → vent (10,19)): no pump, no power, works. Note the lint heuristic flags this as an "unreachable pocket" — verifiers should whitelist the pattern.
- **Visible colored fuel trunk** (orange pipes, column x4): engineering you can read at a glance.
- **Single-spine topology**: one corridor, all doors face it — trivially modularizable and easy to keep atmos/power coherent.

**Anti-patterns (avoid / lint for)**
- **Engineering has no air alarm, no supply vent, no scrubber** while housing the only atmos tanks and 5 open PACMANs: an unmonitored fire box. Don't let "utility room" exemptions creep into module standards.
- **Zero fire-response gear ship-wide** (0 fire alarms, 0 extinguisher cabinets, 0 emergency closets) on a 9-crew combat ship.
- **Job/facility mismatch**: 2 Scientists get only an R&D console on the bridge (no lab); 2 Doctors get a 4-tile medical corner inside the dorms; 2 Security officers get no brig and no records console; meanwhile a full mining bay (ORM, silo, mech charger, 4 pickaxes, 4 scanners) supports **zero** mining/cargo job slots. Module variants and job lists must be paired, or this exact skew replicates.
- **2 cryopods for 9 job slots**: pods are reusable spawn points (`machine.dm:18-31`) and sister ships are even leaner (`ship_scarab_a.dmm` has exactly 1 pod), so this is within fleet norms — but it's a roundstart queue, and any dorm-replacement module must carry ≥2 pods.
- **Single points of failure**: one helm console (19,10), one personnel airlock (13,1), one atmos source tank (7,9). A military hull with no backup helm and one door is one breach away from helpless.
- **Stale metadata after rotation**: `port_direction = 8` (WEST) on the docking port while the airlock sits on the south edge — the hull was clearly rotated at some point and the port vars didn't follow. Worth a lint rule for the modular program.
- **Balance outlier as "standard"**: 7 ERT-grade responsory MOD suits and 11 guns on a 2-combat-part hull. Modules harvested from this ship should not treat its armory/suit level as the baseline.
- **Pixel-offset wallmounts are fragile**: the cryopod console (12,7) hangs on the wall via `pixel_y = 32` rather than a directional subtype — in stamped modules, offset and wall position must travel together or the console ends up floating.


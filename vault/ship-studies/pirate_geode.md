# Ship Study — Geode-class Crystal Vessel (ship_pirate_geode.dmm)

## 1. Identity & role

- **Class**: "Geode-class Crystal Vessel" (`short_name = "Geode-class"`), template `/datum/map_template/shuttle/voidcrew/pirate_geode` in `voidcrew/mapping/shuttles/pirate_geode.dm`. Header comment: *"TG Pirate Ship (Lustrous Geode) — Mutated Ethereals who have adopted bluespace technology in strange ways."*
- **Unlock cost**: `part_requirements = list(PART_CLASS_SCIENCE = 1)` — 1 science-class ship part (`PART_CLASS_SCIENCE = "science"`, `code/modules/ship_purchase/ship_economy_database.dm:22`). Cheapest tier (compare bogatyr/energia at 2, lamia at 3+1).
- **Crew**: 5 job slots — 1× **Radiant** (officer/captain, `/datum/outfit/job/captain/lustrous`) and 4× **Scintillant** (`JOB_CAT_ASSISTANT`, `/datum/outfit/job/assistant/lustrous`).
- **Role**: pirate raider. The fit-out is unambiguous: `/obj/machinery/piratepad` (14,10) + `/obj/machinery/computer/piratepad_control` (14,12) for fencing loot, `/obj/machinery/shuttle_scrambler` (10,12), `/obj/machinery/loot_locator` (10,10), boarding kit (3× bear traps + 3× C4 at (10,11), 3× syndicate climbing hooks at (11,8)), mining kit (3× kinetic accelerators + 5 indoors modkits at (8,10), mining scanner at (8,5)), and a full ship-combat suite (§2). Bluespace crystal sheets scattered on 9 tiles (15 sheets total) are both loot and Lustrous food/lore.
- **NPC double**: yes. `/obj/structure/overmap/ship/npc/pirate/lustrous` ("geode crystal vessel", `voidcrew/modules/npc_ships/code/faction_pirates/faction_pirate_ships.dm:182`) uses this exact template — crew_min 2 / crew_max 4 (lustrous captain + melee/ranged troopers), 1–2 boarding pods, negotiation demand 500–10000, phased boss waves.
- **Ghost-role spawners on the hull**: 3 × `/obj/effect/mob_spawn/ghost_role/human/pirate/lustrous{,/gunner,/captain}` at (11,15) "Scintillant", (13,15) "Coruscant", (17,16) "Radiant" (`code/modules/antagonists/pirate/pirate_roles.dm:174-193`). They exist in the player-purchasable DMM too — on a crewed ship they remain live ghost spawns unless something disables them.

## 2. Systems inventory

All coordinates verified by programmatic TGM expansion (map 21×19, origin 1,1 bottom-left).

- **Mobile docking port**: 1 × `/obj/docking_port/mobile/voidcrew/pirate_geode` at **(11,2)**, instance-overridden `port_direction = 4`. Template says `port_direction = 2, preferred_direction = 4`. Per `code/modules/shuttle/mobile_port/mobile_port.dm:36` port_direction is *relative to the nose*; with nose EAST and the airlocks on the south face, starboard = 4, so the override looks deliberate/correct (and it is the only map-level `port_direction` override in `_maps/voidcrew/ships/`).
- **Cryopods (spawn points)**: **1** × `/obj/machinery/cryopod` at **(14,15)** + `/obj/machinery/computer/cryopod` embedded in an iron wall at (15,15). One pod for 5 slots: `pick(joined_ship.shuttle.spawn_points)` (`voidcrew/edits/mobs/new_player.dm:142`) and pods are reusable (`JoinPlayerHere` → `close_machine`, occupant climbs out), so it works, but all joins serialize through a single pod.
- **Helm / ship consoles**: `/obj/machinery/computer/helm` (18,12) facing west to a wooden chair (17,12); `/obj/machinery/computer/camera_advanced/ship_combat` (18,10) + chair (17,10); shutter button "Window Shutters Control" id `geodebridge` (17,13); two "External Bolt Control" buttons at (12,5).
- **Engines**: 7 × `/obj/machinery/power/shuttle_engine/ship/electric` (ion thrusters) at x=1, y∈{6,7,9,10,11,13,14}, on airless plating; 7 × `/obj/machinery/power/shuttle_engine/heater` mirroring at x=3, each behind a hollow survival-pod window + crude wooden barricade with a power terminal. Ion engines burn powernet charge and report SMES charge as fuel (`voidcrew/modules/shuttle/engine/electric.dm`).
- **Power chain**: 7 × `/obj/machinery/power/smes/full` at x=2, y∈{6,7,9,10,11,13,14} (airless, sealed trench, rock dividers at (2,8),(2,12)); 1 × anchored `/obj/machinery/power/port_gen/pacman` at (4,9) with 10 plasma sheets on the rack at (4,10); 1 × APC `/obj/machinery/power/apc/auto_name/directional/west` at (5,12) (cut-AI-wire helper). Cables lace the west wing/trench; two segments are buried in wall turfs at (17,14) and (18,8). Every mapped tile has `requires_power = 0` on the area.
- **Atmospherics**: distro = hidden smart 4-way supply manifolds (~14 tiles) through west wing → hall → south room; source 1 × `/obj/machinery/atmospherics/components/tank/air` at (4,7); 5 × `vent_pump/on` at (5,10),(12,6),(13,10),(13,14),(17,11); **0 scrubbers**; 1 × air alarm (all-access) at (10,8); O₂ tank dispenser at (4,13).
- **External airlocks**: two independent 1-wide, 2-deep vestibules on the south face — x=11 (`pirateportexternal1`) and x=13 (`pirateportexternal2`): outer `airlock/external/glass/ruin` at y=2 (with `/obj/structure/fans/tiny`, cyclelink helper, locked, cut-AI-wire) + inner at y=4.
- **EVA/emergency**: 3 × `/obj/machinery/suit_storage_unit/pirate` at (8,12-14) preloaded with blue syndicate space suits; medkit rack (brute, fire, syringes) at (8,11); climbing-hook crate at (11,8).
- **Defenses/offense**: 2 × `/obj/machinery/ship_combat/shield_generator` (exterior mounts (5,16),(20,6)); 2 × `/obj/machinery/ship_combat/missile_launcher` embedded in plastitanium wall nubs at (20,9),(20,13); `/obj/machinery/ship_combat/interdictor` (16,4); `/obj/machinery/ship_combat/cloak_device` (18,4); 6 × pirate porta-turrets — west exterior (2,4),(2,16), south hull wall turfs (10,2),(12,2),(14,2), north nest (13,18) — with a turret control panel at (17,9) set `lethal=1, locked=0, req_access=null`.
- **Missing/weak essentials**: no scrubbers; one APC; SMES bank permanently sealed (no door, no space exposure — unreachable even by EVA); single cryopod (above). Everything else a working voidcrew ship needs is present.

## 3. Layout structure

One `/area/shuttle/voidcrew/pirate_geode` (with `requires_power = 0`) covers all 321 ship tiles; rooms are walled, not zoned. 168 open floor turfs total (74 plating, 64 dirt, 14 airless plating, 11 dark iron, 2 catwalk, 2 stairs, 1 light floor).

| Zone | Bounds | ≈Tiles | Function |
|---|---|---|---|
| Engine trench (sealed, airless) | x1–3, y6–14 | 23 | 7 ion engines / 7 SMES / 7 heaters; catwalks (1,8),(1,12) |
| West wing | x4–8, y6–14 | 36 | Engineering (PACMAN, APC, air tank, O₂ dispenser) + berthing/mess, suit storage, KA/medkit racks; door (7,7) |
| South room + vestibules | x8–14, y5–8 (+ x11/x13 y2–4) | 27+6 | Galley (microwave (10,8), water/fuel tanks (14,7-8)), mining-crate storage, dock lobby with stripe decals |
| Central hall | x10–14, y10–12 | 15 | Raid ops: piratepad, scrambler, loot locator, trap table |
| Crystal chamber | x10–14, y14–17 | 17 | Spawn shrine: cryopod, 2 ghost crystals, telescience manual + candle; windows (11,17),(13,17); door (12,13) |
| East suite | x16–18, y4–16 | 34 | Bridge (y9–16: helm, combat console, turret panel, captain crystal (17,16)) over systems bay (y4–7: interdictor, cloak, light floor); sole door (15,11); shuttered window arc (19,10-12) |
| Exterior nooks | (5,16),(11,18),(13,18),(20,6) | 4 | Shield gens, barricade, turret nest |

**Topology**: a single linear chain, west→east, each link bottlenecked by one iron mineral door: west wing →(7,7)→ south room →(12,9)→ central hall →(12,13)→ crystal chamber, and hall →(15,11)→ east suite. Entry is only via the twin south vestibules (y2–4) into the south room. The bridge is the deepest room behind the last door — a defensible keep-within-a-den layout, very pirate. Stair turfs at (16,8),(16,14) mark the thresholds into the east suite. Verified by flood fill: all interior floor is one connected region through the doors; the lint "unreachable" hits are the sealed trench (by design), exterior mounts, and the window-shutter arc.

## 4. Visual language & vibe

**(a) Inventory.** Floor palette by zone: dirt (`/turf/open/misc/dirt/station`, 64t) for lived-in rooms, plating (74t) for corridors/engineering, airless plating in the trench, dark iron (11t) + one glowing `/turf/open/floor/light` in the command bay. Walls: 85 iron-ore mineral walls wrapped in a 63-tile jungle-rock (`space_safe`) asteroid skin, with 6 plastitanium nubs reserved for turret/missile mounts and west-wing fire breaks. Decal density is very high (10.24/10 tiles): nearly every tile carries pale `lunar_sand/plating` plus `weather/dirt` scuffs; white stripes/box-corner trim marks the dock lobby and systems bay. Lighting is the signature: only 9 fixtures, all small **blacklight** bulbs (0.54/10 tiles) plus the light-floor tile — the ship is deliberately dark with UV pools. Clutter 3.99/10: random trash/mess spawners, cleanable shreds, energybar wrappers, 7 wooden tables + 5 wooden chairs, 3 racks, 8 fluff mineposts, 9 crude wooden barricades (7 armor the trench windows), 3 lunar plants, 3 contraband posters, loose ore (gold, silver, coal), and the 15 glowing bluespace crystal sheets. Pixel-nudged atoms are rare (0.89/10) — mostly stock parts arranged on tables.

**(b) The read.** This is a **hollowed-asteroid squatter den with a crystal-cult shrine**: derelict-industrial shell, lived-in scav-cozy interior, eerie UV-lit chapel at the top. The color story is brown dirt and gray plating scuffed pale with lunar sand, against which the teal/cyan crystal glow and purple blacklight pools read as the only "clean" luxury the crew owns. Darkness is the default; light exists to spotlight crystals and spawns, not to make rooms comfortable. The dark-iron systems bay flips the scheme — white box-corner trim, stock parts laid out like relics, and a single glowing blue floor tile as a centerpiece — the one room where the pirates act like professionals. Clutter tells the day: energybar wrappers by the microwave, bear traps and C4 on the raid table, KAs and a scanner by the door, a broken TV and a candle by the telescience manual — squatters with pretensions. Sethron the faction-tagged bat at (6,10) ("lives rent free") is the pet. Symmetry is reserved for the engine bank and twin airlocks; everything else is organically asymmetrical. **Camera moments**: (1) the crystal chamber — two softly glowing ethereal crystals flanking the cryopod under blacklight; (2) the command pit's blue light-tile glowing in the dark behind the shuttered window arc; (3) the south face from outside — twin red ruin airlocks under white stripe markings, flanked by hull turrets.

**Rules a swapped-in module must follow to feel native:**
1. Stay dark: sparse small bulbs (blacklight accents over anything crystal or important), never a grid of full tubes; keep the `lunar_sand` + `weather/dirt` decal layering on every floor tile.
2. Respect the material grammar: dirt = living, plating = working, dark iron + white trim = command/high-tech; furniture is wood, crates, racks and mineposts — no sleek steel or carpet.
3. Stay scrappy and asymmetric: clutter should read as lived-in trash and raid gear; the only polished objects allowed are glowing crystals.

## 5. Modularization assessment

The hull merits conversion: at 21×19 with ~166 open tiles, its zones are rectilinear, door-bottlenecked, and functionally distinct. Candidate slots:

1. **West wing (berthing/engineering)** — x4–8, y6–14 (8×9, ~36t), door (7,7). Current: mixed engi+crew. Variants: bunkhouse (adds the cryopods this ship lacks), armory/suit bay, medbay, hydroponics. Must keep the PACMAN/APC/air-tank feed points or move them into a contract.
2. **South room (galley/dock services)** — x8–14, y5–8 (7×4, ~28t). Variants: galley+storage (current), cargo bay, brig/boarding-prep. The vestibule columns (x11/x13, y2–4) and the docking port (11,2) must stay permanent **dock spine**.
3. **Spawn shrine** — x10–14, y14–17 (5×4, ~17t), door (12,13). Variants: cryo+crystal shrine (current), expanded cryo bank, dorms. Contract must guarantee ≥1 cryopod (voidcrew spawn requirement) and decide whether the ghost-role spawners ride along (needed for NPC-version parity).
4. **Systems bay** — x16–18, y4–7 (3×4, ~12t). Variants: cloak+interdictor (current), weapons bay, shield-harmonizer bay. The bridge above it (y9–16: helm, combat console, shutters, captain crystal) stays permanent.
5. **Central hall (ops)** — x10–14, y10–12 (5×3, 15t). Variants: raid ops (current: piratepad/scrambler/loot locator), trophy hall, trade stall. Keep only if the program tolerates role-critical machines living in a swappable slot.

**Permanent hull**: engine trench (structurally integrated, sealed SMES bank), bridge, dock spine + both vestibules, and the mineral-wall/rock skin. **Caveats**: the ship is a single area with `requires_power = 0` and one APC, so modules cannot carry their own area power without a rezoning pass — the modular conversion should introduce the (already defined but unused, see §6) subareas. Slot pattern per `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`: `/obj/modular_map_root/ship_upgrade` markers in-hull, module DMMs anchored by `/obj/modular_map_connector` on `/area/template_noop`.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- *Externalized engine/SMES trench behind windows* — reads industrial, frees the interior, and the heater+window+barricade stack is a nice "shielded machinery" idiom. (But see the sealing caveat below.)
- *`requires_power = 0` + single token APC* — pragmatic for small pirate hulls; the power grid only has to matter for the engines.
- *Twin independent 1-wide airlocks with tiny fans, cyclelinks, and interior bolt buttons (12,5)* — compact, redundant docking spine.
- *Door-bottlenecked linear room chain with the bridge deepest* — defensible, thematic, and gives natural module seams.
- *Spawn-room-as-shrine* — putting the cryopod in the most atmospheric room instead of a clinical bay is a strong tonal choice.

**Avoid:**
- *Sealed unserviceable SMES*: the trench has no door and no space exposure — 7 SMES can never be repaired, upgraded, or salvaged (lint pocket "9 tiles e.g. (1,6)" is real). Leave at least an EVA-accessible seam.
- *Machines on closed wall turfs*: cryopod console (15,15), three turrets (10,2),(12,2),(14,2), both missile launchers (20,9),(20,13). Breaks reachability linting and repairs; the lint "machine at (3,9)"/door warnings trace back to this habit.
- *Cables buried in wall turfs* ((17,14), (18,8)) — untraceable wiring.
- *1 cryopod for 5 job slots* — legal (pods are reused, `new_player.dm:142`) but every join serializes through one pod; a 5-crew ship should ship ≥2-3 pods. The NPC variant fields 2-4 crew plus 3 mapped ghost spawners, outpacing the player version's spawn furniture.
- *Defined-but-unused subareas*: `bridge`, `crystal_chamber`, `commons`, `engineering` exist in `pirate_geode.dm` yet the map uses only the base area — dead defs today, but exactly the zoning a modular conversion needs; use them or delete them.
- *Zero scrubbers* on the distro loop (5 vents, 1 alarm) — waste gas has nowhere to go; module contracts should require one scrubber minimum.
- Lint false positives confirmed by eye, for the record: (19,10-12) "blocked doors" are pre-open window shutters; (5,16),(11,18),(20,6) "unreachable pockets" are intentional exterior mounts/nooks.


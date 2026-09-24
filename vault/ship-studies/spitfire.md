# Ship Study — Spitfire-class Search and Rescue Vessel (ship_spitfire.dmm)

Map: `_maps/voidcrew/ships/ship_spitfire.dmm` (TGM, 23×18 = 414 tiles; 216 floor, 87 wall, 111 `/area/template_noop`). Template: `voidcrew/mapping/shuttles/spitfire.dm`. Coordinates are BYOND (x right, y up, origin 1,1 bottom-left).

## 1. Identity & role

- **Class/name:** "Spitfire-class Search and Rescue Vessel", `suffix = "spitfire"`, `/datum/map_template/shuttle/voidcrew/spitfire` (`voidcrew/mapping/shuttles/spitfire.dm:1-5`).
- **Unlock cost:** `part_requirements = list(PART_CLASS_SCIENCE = 2)` — 2 Science parts. Notable: the hull contains **zero** science facilities; the part class is pure unlock currency here.
- **Crew (6 slots, all 1-slot jobs):** Chief Medical Officer (officer, command), Medical Doctor, Paramedic, Station Engineer, Shaft Miner, Assistant (`spitfire.dm:7-45`). A 3-medical core with an engineer and a miner as rescue-support muscle.
- **NPC ship:** No. No reference to "spitfire" anywhere under `voidcrew/modules/npc_ships/` (grep, case-insensitive, 0 hits).
- **Role read:** This is a syndicate-flavored field hospital. The bridge floor carries a 9-piece `/obj/effect/turf_decal/syndicateemblem` logo (tiles (11,15)–(13,17)), plastitanium/red flooring, syndicate SSUs, `/obj/machinery/vending/medical/syndicate_access` vendors ×2 ((8,14),(15,7)), syndie bedsheets, a cabinet with 11 tacticool uniforms (12,2), an emag on the bridge table (10,15), a combat wrench (11,13), a tactical medkit (14,16), and a toy grievous secbot named "Protector of Doctors" (12,4). The SAR gameplay is real though: crew monitor console (11,17) to locate casualties, compact defib (21,10), surgery duffel (21,8), two surgery stations, and a huge 5-tile boarding door straight into cargo.
- **Layout serves the role:** rescue flow is west bay door → cargo triage → glass medical airlock (8,9) directly into the Operating Theatre → central hallway → medbay ward. Patients can go from vacuum to operating table in ~6 tiles.

## 2. Systems inventory

| System | Object(s) | Location / count |
|---|---|---|
| Mobile docking port | `/obj/docking_port/mobile/voidcrew/spitfire{dir=2}` | (12,18) on the bridge nose; template `port_direction=8`, `preferred_direction=4` (`spitfire.dm:49-53`) |
| Spawn points | `/obj/machinery/cryopod` ×1 + `/obj/machinery/computer/cryopod` (pixel_y=26) | **(10,5) dormitories — one pod for 6 crew.** Pods self-register to the port (`voidcrew/modules/cryo/machine.dm:19-22`) |
| Helm | `/obj/machinery/computer/helm` | (12,17) bridge |
| Other consoles | `/obj/machinery/computer/crew` (11,17); `/obj/machinery/computer/operating` ×2 (9,12),(22,8) | bridge + both surgery spots |
| Engines | `/obj/machinery/power/shuttle_engine/ship/liquid/oil` ×6 (`engine_power=20`, burns 50u oil/burn, 1000u tank, plumbing simple_demand — `voidcrew/modules/shuttle/engine/liquid.dm:16-23`) | west trio (6,2),(7,2),(8,2) cargo area; east trio (16,2),(17,2),(18,2) maintenance; both rows behind south-facing pod windows at the map edge |
| Power generation | `/obj/machinery/power/port_gen/pacman` + terminal{dir=1} + 5 plasma sheets | (16,4) maintenance |
| Power storage | `/obj/machinery/power/smes/engineering` | (16,5) maintenance |
| APCs | `/obj/machinery/power/apc/auto_name/directional/*` ×7 | production (5,10), cargo (8,6), operating (9,11), hallway (11,8), bridge (14,15), medbay (16,7), maintenance (19,5). **Dormitories has none** — harmless since `/area/shuttle` has `requires_power = FALSE` (`code/game/area/areas/shuttles.dm:7`) |
| Cabling | `/obj/structure/cable` ×47 | full loop through all rooms |
| Atmos source | `/obj/machinery/atmospherics/components/tank/air{piping_layer=4}` (19,4) + `/obj/machinery/atmospherics/components/binary/pump/layer4` (17,5) | maintenance |
| Distro/scrub | smart manifold4w supply ×46 (layer 4), scrubbers ×40 (layer 2); vents `/.../vent_pump/on/layer4` ×8; scrubbers `/.../vent_scrubber/on/layer2` ×8 | all eight rooms covered (vent/scrubber pairs e.g. cargo (4,5)/(6,6), bridge (11,15)/(13,15), dorms (11,4)/(13,4)) |
| Waste exhaust | `/obj/machinery/atmospherics/components/unary/passive_vent/layer2` | (3,2) — isolated exterior tile, ties into the scrubbers line via the manifold under the window at (3,3) |
| Air alarms | **None anywhere.** Vents/scrubbers are `/on` subtypes running defaults; with `requires_power=FALSE` this works | — |
| Fire alarms | ×5 | (8,3) cargo, (9,10) OR, (11,12) hallway, (14,5) dorms, (20,11) medbay |
| External airlocks | **None (no cycling airlock).** Sole egress: 5×`/obj/machinery/door/poddoor{id="syndie3doors"}` each stacked with `/obj/structure/fans/tiny`, west cargo wall x=1, y=4–8, button at (2,4) | fans hold atmosphere when open — walk-out EVA/triage bay |
| EVA/emergency gear | `/obj/machinery/suit_storage_unit/syndicate` ×3 (5,8),(6,8),(7,8); O2 tank dispenser (2,8); gas mask (18,12); bodybags (18,12); miner closet (3,8) | cargo west wall + chem locker |
| Medical machines | chem dispenser (16,14), chem master (17,13), chem heater (15,13), chem mass spec (15,11), reagent grinder (15,12), chem fridge (17,12), blood freezer (17,11), stasis (9,11), optables (9,13) & (22,7), compact defib (21,10) | full chemistry + 2 surgery sites |
| Engineering/plumbing | plumbing synthesizers ×3 — fuel, carbon, hydrogen (20,4)–(22,4) + plumbing constructor & 50-duct stack (18,4) | **exactly the oil recipe** (`/datum/chemical_reaction/oil`: fuel+carbon+hydrogen, `code/modules/reagents/chemistry/recipes/others.dm:521`) feeding the engines through 30 ducts — a closed fuel loop |
| Cargo/production | autolathe (3,10), ore redemption (3,6), ore silo (5,12), ore boxes (2,4),(3,4), iron+glass 50-stacks (4,4) | production wing + cargo |
| Defenses | None. No turrets, no weapons; the toy secbot (12,4) is decoration | — |
| Comms | holopad (12,4), intercom (10,16), 1 camera (11,5) | minimal |

**Missing essentials:** only the single cryopod is a genuine thin spot (6 jobs, 1 spawn). No external airlock is a design choice (fans+poddoor bay) but means docking egress is always through the big bay. Everything else required (port, helm, engines, power, atmos, vents) is present and connected; flood fill confirms one 179-tile interior with only intentional isolate (3,2).

## 3. Layout structure

Area-tile counts include wall/window tiles (from the TGM census; open floor ≈ 216 total).

| Zone | Area path suffix | Bounds (x, y) | Tiles | Function |
|---|---|---|---|---|
| Bridge | `bridge` | x9–15, y14–18 | 30 | helm, crew monitor, CMO locker, command table row |
| Operating Theatre | `medbay/operating` | x6–10, y10–15 | 25 | OR: optable, stasis, op console, med lockers |
| Production | `cargo_bay/production` | x2–5, y10–13 | 13 | autolathe, silo, ORM annex |
| Cargo Bay | `cargo_bay` | x1–10, y2–9 | 73 | triage/EVA bay, poddoor wall, SSUs, ore line, west engine row |
| Central Hallway | `hallway` | x11–13, y7–13 | 21 | spine; engie lockers at top (11,13),(13,13) |
| Dormitories | `dormitories` | x10–14, y1–6 | 28 | cryopod, 3 pod beds, microwave, wardrobe |
| Medbay | `medbay` | x14–23, y6–15 | 71 | chemistry lab (north half) + ward/treatment alcove (south) |
| Maintenance | `maintenance` | x15–23, y2–6 | 41 | pacman, SMES, air tank, plumbing farm, east engine row |

**Topology:** a vertical 3-wide spine (hallway, x11–13) with rooms hung off it: bridge N (highsec door (12,14)), dorms S (hatch (12,6)), OR W (glass airlock (10,10)), medbay E (glass airlocks (14,8),(14,10)), cargo SW (mining airlock (10,7) + grunge airlock (4,9)), maintenance SE (hatch (17,6) from medbay). Cargo↔OR get a direct shortcut at (8,9) — the trauma-intake route. Production only connects through cargo ((4,9) grunge airlock).

**Adjacency choices:** quiet/medical zones (OR, medbay) sit NE; dirty zones (cargo, production) SW; engineering is a single cramped strip along the SE exterior; the bridge window-nose (window+grille stacks (10,17)–(14,18)) overhangs the OR. The engine rows are exterior-mounted behind south pod windows at y=2, ducts running one tile north of each trio ((7,3),(8,3) west; (16,3)–(18,3) east).

## 4. Visual language & vibe

### (a) Inventory

- **Floor palette:** `/turf/open/floor/iron/dark` everywhere (135 tiles) as the base; zone accents: red neon carpet (`carpet/neon/simple/red`, 19) dorms, plastitanium + plastitanium/red (4+9) bridge, bare plating (46) maintenance/production edges, `/turf/open/floor/pod` under two doorways.
- **Walls/glazing:** titanium walls (49) exterior, titanium interior (38) partitions. Two glazing dialects: 22× `spawner/structure/window/reinforced` + grille stacks (bridge nose, big room windows) and 15× directional `/window/reinforced/survival_pod/spawner` (dark glass, white cross-frame) used on dorms, engine rows, and medbay's south alcove.
- **Decals (3.8/10 tiles):** color-coded per zone — blue tile/anticorner/half sets in medbay & OR, brown halves/anticorners in cargo, yellow accents marking the chemistry benches, the 9-piece syndicate emblem in the bridge.
- **Lighting (0.74/10 tiles — dark):** only 16 tube lights, one or two per room, wall-directional; large dark floor expanses in cargo and medbay ward.
- **Clutter (2.36/10):** storytelling clutter concentrated at workstations (medkits ×8 total, bottles with pixel offsets (21,9), syringes/beakers (15,12)); dorms get the personality items (nukeplushie (11,2), donk pockets (10,3), tacticool cabinet).
- **Density character:** 2.42 objects/floor-tile; heaviest stacks are infra triplets (cable+supply+scrubber, 15×) and window+grille (20×). Rooms read furnished-but-spare, not crammed.

### (b) The read

- **Bridge — martial command chapel.** Black plastitanium ring around a blood-red carpet bearing a huge syndicate hawk; three comfy chairs in a row facing the full-width window nose; dark beyond the glass. The single red-on-black composition is the ship's thesis statement. *Camera moment #1:* standing behind the chairs at (12,16) looking north over the emblem into space.
- **Operating Theatre — clinical jewel box.** Glass tables, stasis unit, blue clinic decals on dark iron; bright by contrast with the hall. The glass tables + white gear on black floor reads "back-alley surgeon with standards."
- **Medbay ward — dim military clinic.** Two-tone blue decal lane guiding you down the ward, chem lab glowing yellow-decal'd at the north, and a south treatment alcove ((21,7)–(22,10)) walled in dark pod windows with a second optable — the "we do mass casualties" corner. Low light keeps it grim, not sterile.
- **Cargo bay — working triage deck.** Brown decal strips, ore boxes, crates with maintenance loot spawners, three red SSUs lined against the wall like a firehouse locker row, and the whole west wall ready to fold open. *Camera moment #2:* the five poddoors open, tiny fans holding the air, a suited miner silhouetted in the bay.
- **Dorms — seedy syndicate barracks.** Neon red carpet, pod beds with syndie sheets behind bounty curtains, a microwave and donk pockets, a plush nuke on the nightstand, and the ship's only cryopod glowing in the corner. Cozy in an aggressively ideological way.
- **Maintenance — machine-room crawl.** Bare plating, exposed ducts/cable/pipes, the humming plumbing farm (three colored synthesizers) and pacman+SMES crammed in a 2-wide strip. Oppressive by geometry, honest about it.
- **Asymmetry:** the hull is a jagged, winged silhouette (cargo wing W, medbay wing E, nose N); symmetry is reserved for the bridge emblem and the twin engine trios.

**Rules for a swapped-in module to feel native:**
1. Keep the black-floor/red-accent syndicate palette: `iron/dark` base, red neon carpet or plastitanium/red for prestige floors, blue decals only in medical spaces, brown in industrial ones. No whitemed/whitewall turfs.
2. Stay dark: 1–2 wall-mounted tubes per room max; use directional pod windows (dark, white-cross) for exterior glazing, reinforced+grille stacks for interior/borrowed light.
3. Clutter must tell a field-medic story (medkits, bottles, bodybags, syndie gear) — a clean, empty module will read as a foreign body immediately.

## 5. Modularization assessment

The hull is small (216 floor tiles) but well-zoned with clean rectangular wings and a central spine — it merits **light conversion (3–4 slots)**, not full modularization. The permanent core is obvious and compact.

**Candidate slots:**

| Slot | Bounds | Size | Current content | Variant ideas |
|---|---|---|---|---|
| A — Production wing | x2–5, y10–13 | 4×4 (13 tiles) | autolathe, silo, ORM feed | mining refinery (default), science lab (fixes the "science parts, no science" mismatch), armory, hydroponics pod |
| B — Operating Theatre | x6–10, y10–15 | 5×6 (25 tiles) | full OR | surgical suite (default), barracks/2nd dorms, brig+medsecure, cloning bay, virology |
| C — Medbay treatment alcove | x19–22, y6–8 (+windoor row) | ~4×3 | 2nd optable, defib/surgery tables | trauma annex (default), pharmacy expansion, patient ward, cryo annex (2nd cryopod!) |
| D — Cargo bay west section | x2–9, y3–8 | ~8×6 | triage floor, SSU row, ore staging | hangar/triage deck (default; variants must keep the poddoor wall behavior or rebuild it), mech bay, smuggler hold |

**Must stay permanent hull:**
- Bridge (x9–15, y14–18): docking port (12,18), helm, crew console — non-negotiable.
- Hallway spine (x11–13, y7–13): the only circulation graph; all doors key off it.
- Dormitories with the **sole cryopod (10,5)** — until a second spawn exists elsewhere, dorms is load-bearing. (Slot C's "cryo annex" variant is the natural fix.)
- Maintenance strip (x15–23, y2–6) + both engine rows (y=2): pacman/SMES/air tank/plumbing farm and all six thrusters live here; this is the ship's machine room and shouldn't be swappable.
- The poddoor+fans west wall (x1, y4–8): the ship's only egress and its signature feature.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **Closed-loop engine fuel via plumbing.** Three synthesizers output exactly the oil recipe (fuel+carbon+hydrogen, (20,4)–(22,4)) into 30 ducts; oil thrusters pull via `plumbing/simple_demand` from adjacent duct tiles ((7,3),(8,3),(16,3)–(18,3)). Elegant, self-refueling, gives the engineer a real job. (`liquid.dm`, `others.dm:521`)
- **Fan-stacked poddoor bay.** 5×`poddoor`+`/obj/structure/fans/tiny` stacks (x1, y4–8) give a huge boarding/triage door that never vents the room. The correct way to do a SAR/shuttle bay.
- **Trauma shortcut.** Direct glass airlock cargo→OR at (8,9): layout expresses the ship's mission. Modules should preserve at least one such role-critical shortcut.
- **`/area/shuttle` with `requires_power = FALSE`** (shuttles.dm:7) means modules don't strictly need APCs to function — but this hull still wires 7 APCs + full cable, keeping local power control where it counts.
- **Zoned decal language** (blue=medical, brown=industrial, yellow=chemistry) — cheap, readable, and module-friendly.
- **Exterior passive vent (3,2)** as a single isolated waste tile tied to the scrubbers line — the lint's "unreachable pocket" is intentional design.

**Avoid:**
- **Legacy door IDs.** The bay doors use `id = "syndie3doors"` (5 poddoors + button (2,4)) — a hand-me-down from whatever syndicate map this hull was derived from, and the family tree continues: `ship_syndicate_geneva.dmm` carries `id = "spitfireshutters"` (9 instances). Door IDs should be namespaced per ship class on creation, not inherited through copy-paste; collisions cross-trigger doors when maps share a z-level.
- **One spawn point for six job slots.** Single cryopod (10,5) for 6 crew (machine.dm adds each pod as a spawn point). It works — joins queue through the pod — but one destroyed/blocked pod strands the whole crew. 2 pods minimum on 5+ crew hulls.
- **Missing amenities in one room.** Dormitories has no APC (all 7 other rooms have one) and no fire alarm coverage gap is minor, but the inconsistency itself is the smell; harmless only because `requires_power = FALSE`.
- **Cramped machine placement.** SMES (16,5) has exactly one usable adjacent tile ((17,5); N=wall, W=wall, S=pacman). The lint's "unusable machine" was a false positive, but barely — leave 2 open faces on maintainables.
- **Window-mounted camera.** Camera/directional/north at (11,5) hangs on a window+grille tile ((11,6)), not a wall — cosmetic quirk the lint correctly eyeballed; mount cameras on real walls.
- **Unlock-cost/theme mismatch.** Charging 2 *science* parts for a medical hull with no science content is confusing economy signaling; if slots are added, a science-lab variant (Slot A) would justify it retroactively.
- **Zero defenses + no external airlock** is acceptable for SAR flavor but worth documenting per-hull: modules shouldn't assume turrets or a cycling airlock exist.

**Lint verdicts (verification of provided warnings):** "unreachable pocket (16,2)" — false positive, maintenance connects via hatch (17,6); flood fill shows one 179-tile interior. "door (17,6) no through-path" — false positive, open floor both sides. "unreachable (3,2)" — true but intentional (exterior waste vent). "machine (16,5)" — false positive, usable from (17,5). "camera (11,5) no north wall" — technically true (window, not wall), cosmetic only.


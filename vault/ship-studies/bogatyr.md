# Ship Study — Bogatyr-class Explorator (ship_bogatyr.dmm)

Map: `_maps/voidcrew/ships/ship_bogatyr.dmm` (TGM, 17×20 grid, 340 tiles: 177 floor, 96 wall, 67 `/area/template_noop` border). Template: `voidcrew/mapping/shuttles/bogatyr.dm`. Render cross-checked against `data/minimaps/ship_bogatyr-1.png`.

## 1. Identity & role

- **Class/name:** "Bogatyr-class Explorator" (`/datum/map_template/shuttle/voidcrew/bogatyr`, `voidcrew/mapping/shuttles/bogatyr.dm:1-5`). Soviet/Russian-themed exploration/science-mining hull ("Bogatyr" = Slavic folk hero; all job titles are Russian).
- **Unlock cost:** `part_requirements = list(PART_CLASS_SCIENCE = 2)` — 2 Science parts (consumed as ship-selection requirements per `voidcrew/mapping/_mapping.dm:216-218`).
- **Crew complement (10 slots, `bogatyr.dm:7-45`):** Captain ×1 (officer), Uchenyy (Scientist) ×1, Shakhter (Miner) ×2, Vrach (Doctor) ×1, Gruzovoy Tekhnik (Cargo Tech) ×1, Pomoshchnik (Assistant) ×4.
- **Layout vs. role:** the hull is a forward command/lab block, a central mess-hall spine, and an aft working deck (cargo/mining + maintenance/engines). Mining support is real (public ore redemption at (4,9), 2 improvised pickaxes/2 scanners/2 ore bags at (5,5)); science is only *nominal* — the Laboratory is a pre-trashed crime scene with flat-pack machine frames and a box of R&D boards (see §2/§6). Four assistant slots plus beds for only two (dorms (11,12),(12,12)) says "rowdy expendable crew", which the vodka, rationpacks and gore reinforce.
- **NPC-ship doubling:** no. `bogatyr` appears only in `voidcrew/mapping/shuttles/bogatyr.dm`; zero matches under `voidcrew/modules/npc_ships/` or anywhere else in the tree.

## 2. Systems inventory

All counts from a full programmatic expansion of the TGM grid (171 keys → 340 tiles); coordinates are BYOND (x right, y up).

| System | Type path | Count | Locations / notes |
|---|---|---|---|
| Mobile docking port | `/obj/docking_port/mobile/voidcrew/bogatyr` | 1 | (1,6), `dir = 4`, west face of Cargo, behind 3 poddoors + fans. Template sets `port_direction = 8`, `preferred_direction = 4` (`bogatyr.dm:49-53`) |
| Cryopod (spawn point) | `/obj/machinery/cryopod` | **1** | (13,14) Dormitories. Registers into `docking_port.spawn_points` (`voidcrew/modules/cryo/machine.dm:18-21`); join code does `pick(shuttle.spawn_points)` (`voidcrew/edits/mobs/new_player.dm:142`) |
| Cryo oversight console | `/obj/machinery/computer/cryopod` | 1 | (12,14), `pixel_y = 28` wall-mounted beside pod |
| Helm console | `/obj/machinery/computer/helm` | 1 | (5,19) Bridge |
| Communications console | `/obj/machinery/computer/communications` | 1 | (7,19) Bridge |
| Command modular console | `/obj/machinery/modular_computer/console/preset/command` | 1 | (6,19) Bridge |
| Holopad | `/obj/machinery/holopad` | 1 | (3,13) Central |
| Ion thrusters | `/obj/machinery/power/shuttle_engine/ship/electric` | 3 | (10,1),(11,1),(12,1), `dir = 1`, aft (south) edge |
| Generator | `/obj/machinery/power/port_gen/pacman/pre_loaded` | 1 | (12,4); starts with 15 plasma sheets (`code/modules/power/port_gen.dm:281-282`, base `sheet_path` = plasma) |
| SMES | `/obj/machinery/power/smes/engineering` ×3, `/obj/machinery/power/smes` ×1 | 4 | (10-12,2) glassed-in bank; (10,4) |
| Power terminals | `/obj/machinery/power/terminal` | 4 | (10,3),(11,3),(11,4),(12,3) |
| APCs | `/obj/machinery/power/apc/auto_name/directional/*` | **8** | (9,3) Maint, (12,8) Armory, (14,12) Infirmary, (3,5) Cargo, (8,18) Bridge, (14,17) Lab, (2,15) Central, (10,13) Dorms — exactly one per room |
| Cables | `/obj/structure/cable` | 90 | full-ship trunk |
| Air tank (distro source) | `/obj/machinery/atmospherics/components/tank/air` | 1 | (3,3) Maint, `dir = 4; piping_layer = 4`, white box decal |
| Supply vents | `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4` | 7 | (6,6) Cargo, (6,15) Central, (6,18) Bridge, (11,6) Armory, (11,13) Dorms, (12,18) Lab, (15,11) Infirmary — **every room except Maintenance** |
| Scrubbers | `/obj/machinery/atmospherics/components/unary/vent_scrubber/on/layer2` | 8 | (3,6),(7,7) Cargo, (6,11) Central, (8,18) Bridge, (11,7) Armory, (11,17) Lab, (12,14) Dorms, (15,9) Infirmary — **none in Maintenance** |
| Waste terminus | `/obj/machinery/atmospherics/components/unary/outlet_injector/on/layer2` | 1 | (9,1), `dir = 1` — blows scrubber-line waste **back into Maintenance**, not to space; ship has no space exhaust |
| Pipe manifolds | supply layer4 ×53, scrubbers layer2 ×60 | 113 | run under nearly every floor tile |
| Air alarms | `/obj/machinery/airalarm/directional/*` | 8 | one per room: (5,3) Maint, (5,8) Cargo, (10,8) Armory, (10,14) Dorms, (16,11) Infirmary, (10,18) Lab, (5,18) Bridge, (3,16) Central |
| External airlock | `/obj/machinery/door/airlock/external` | 1 | (7,2) Maint south edge, with `/obj/structure/fans/tiny` (only EVA door) |
| Atmos fans | `/obj/structure/fans/tiny` | 4 | (1,5),(1,6),(1,7) cargo dock, (7,2) EVA airlock |
| Poddoors | `/obj/machinery/door/poddoor` | 11 | (1,5-7) `id = "blastdoors"` cargo dock; (1,12-14) + (17,10) `id = "bogatyr_windows"`; (5-8,20) `id = "bogatyr_bridge"` |
| Door buttons | `/obj/machinery/button/door` | 3 | "Cargo Bay Blast Doors" (2,8); "Window Lockdown" + "Bridge Lockdown" stacked on (5,18) |
| Interior airlocks | mining/glass "Cargo" (3,9), engineering "Engines" (4,4), command "Bridge" (7,17), science "Laboratory" (9,16), plain "Dormitories" (9,14), medical "Infirmary" (13,10), vault "Armory" (11,9) | 7 | — |
| EVA/emergency gear | `/obj/machinery/suit_storage_unit/standard_unit` ×3 (8,5-7), `/obj/structure/closet/crate/internals` (5,7), `/obj/structure/tank_dispenser` (8,8) | — | **No fire extinguisher or extinguisher cabinet anywhere on the hull** |
| Armament | TOZ-1 double-barrel (10,8), bolt-action rifle + 2× a762 boxes (10,7), russian revolver (5,14, on Central table), 3 hunting knives (10,6), chain of command (12,6), 3 russian armor vests (12,7), laser/improvised shells | — | Armory behind vault door (11,9) |
| Ship blueprints | `/obj/item/areaeditor/shuttle` | 1 | inside captain's locker stack (8,19) — hull expansion item |
| Mining/industry | `/obj/machinery/mineral/ore_redemption` `req_access = null` (4,9), `/obj/machinery/autolathe` (2,10), pickaxes/scanners/ore bags ×2 each (5,5), 2×5 uranium sheets (6,7) | — | uranium does **not** fit the plasma-burning PACMAN (see §6) |
| Medical | 2 beds (16,9),(16,11), IV drip (15,10), medkits regular/toxin/O2 (14,8),(15,8), surgery duffel (16,10), blood freezer crate (15,12) | — | no defibrillator, no operating table, no chemistry |
| Food/service | microwave (5,12), 7 rationpacks + vodka ×4 in "authentic russian cuisine crate" (6,5), sovietsoda (8,11), sustenance (8,12), cigarette (8,13) vendors | — | — |

**Missing/thin essentials:** only 1 cryopod for 10 job slots (functional — `pick()` reuses it — but serial same-pod spawns); no firefighting gear; no space exhaust on the waste line; Maintenance has an APC/air alarm but no vent/scrubber coverage; spare "fuel crate" uranium incompatible with the generator.

## 3. Layout structure

Hull occupies x1-17, y1-20 inside a noop border; nose north (bridge forward, thrusters aft). Area tile counts include each room's own walls.

| Room (area) | Approx bounds | Tiles (incl walls) | Function |
|---|---|---|---|
| Bridge | x4-9, y17-20 | 24 | helm/comms/command consoles (y19), captain's locker + blueprints (8,19), 4-wide window+lockdown arc at y20 |
| Laboratory | x9-15, y15-19 | 32 | derelict R&D set-piece: gore, dead "Chief Science Officer" blankbody (13,17), 2 machine frames, computer frame, table frame, science crate w/ `/obj/item/storage/box/rndboards` "russian science program" + iron/glass 50 (14,16), door barricaded (9,16) |
| Dormitories | x9-14, y11-14 | 21 | 2 beds, clothes closet "mastercraft traditional russian clothes" (10,12), cryopod (13,14) + console (12,14) |
| Infirmary | x13-17, y7-13 | 27 | compact medbay, east hull window+shutter (17,10) |
| Central | x1-12, y10-17 | 63 | mess/rec spine: tables (y12-14), vendors x=8, autolathe (2,10), holopad (3,13), wolf "Anastasia" (7,14) + dogbed (8,15), west window-shutter row (1,12-14) |
| Cargo | x1-8, y4-9 | 41 | dock (1,5-7), ORM (4,9), fuel/engineering crates, suit storage (8,5-7), corgi+glockroach (4,7) |
| Armory | x9-13, y6-9 | 20 | 6 racks of weapons/armor, vault door |
| Aft Maintenance | x2-13, y1-5 | 45 | engine trench y1 (3 ion thrusters + injector), glassed SMES bank y2, terminals y3, SMES+PACMAN y4, air tank (3,3), EVA airlock (7,2) |

- **Corridor topology:** hub-and-spoke. Central hall is the only spine; Bridge (7,17), Lab (9,16), Dorms (9,14), Infirmary (13,10), Armory (11,9), Cargo (3,9) all hang off it. Maintenance is reachable **only** through Cargo's "Engines" door (4,4) — a single interior chokepoint between the crew and the generator/SMES/air tank.
- **Adjacency choices:** Armory sits between Cargo and Infirmary (weapons near the dock, defensible); medbay far from the lab (odd for a science ship — dead CSO aside); dorms adjacent to both lab and infirmary.
- **Entry points:** primary dock = west cargo blast doors (1,5-7) + fans, aligned with the mobile port (1,6); EVA = maintenance airlock (7,2). Three shuttered window arcs (bridge y20, central 1,12-14, infirmary 17,10) give sightlines out but no access.
- **Flow:** dock → cargo → central → everywhere; aft engineering is deliberately "below decks" and out of the way.

## 4. Visual language

- **Floor palette per zone:** Central = `plastitanium/red` (33) + `plastitanium` (20) checker-ish red/dark; Cargo = `titanium/yellow` (22) with 11 plastitanium; Lab = `titanium/purple` (15); Infirmary = `titanium/blue` (13); Dorms/Bridge = plain `plastitanium`; Armory = `plastitanium/red` (10); Maintenance = bare `plating` (22). Classic department-color coding.
- **Walls/windows:** 96 `/turf/closed/wall/r_wall` everywhere — no wall-type variation; 12 reinforced-window tiles (9 via `/obj/effect/spawner/structure/window/reinforced`, 3 `/obj/structure/window/reinforced/spawner` in the SMES display row); window sills use `plating`.
- **Decals/trim:** heavy grime — 76 dirt, 5 old blood + 3 blood + full gib/innards/glass cluster in the lab, 4 oil, 2 cobwebs, 2 cigbutts, egg smudge, dead mouse, syndi-cakes trash, greenglow puddle under the uranium crate. Only 2 structural turf decals (box at PACMAN (12,4), white box at air tank (3,3)). Stats file: 5.65 decals/10 tiles, 1.36 pixel-nudged atoms/10 tiles.
- **Lighting:** sparse and deliberately dim — 0.85 lights/10 tiles; 9 small lights vs 3 tube lights, plus 3 pre-broken fixtures ((6,5),(12,18),(16,11)) reinforcing the derelict mood.
- **Clutter habits:** dense thematic prop-work (4.86 clutter/10): vodka bottles, ushankas, track pants, soviet uniforms, toys/cards on tables, propaganda posters (7 random + 5 specific incl. syndicate-recruitment in the armory).
- **Identity:** a flying Soviet garrison/abracadabra-science derelict — red-steel mess hall, gore-splattered looted lab, caged SMES bank, hazard-striped dock. 3.12 objects/floor-tile overall; the armory and infirmary read densest, central reads like a lived-in bar.

## 5. Modularization assessment

The hull is small (17×20, ~273 ship tiles) but not a joke ship; its rooms are cleanly rectangular, each already has its own APC + air alarm + vent/scrubber, and the palette is zone-coded — it **does merit conversion**, with the caveat that infrastructure (90 cables, 113 manifold segments, wall-mounted APCs/alarms on shared walls) crosses every room boundary and will need trunk-line reconciliation at slot edges. Reference slot pattern: `/obj/modular_map_root/ship_upgrade` markers + `/obj/modular_map_connector`-anchored module DMMs on `/area/template_noop` (`voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`; slot keys e.g. `scarab_cargo` in `ship_scarab_a.dmm`).

**Must stay permanent hull:**
- Bridge (x4-9, y17-20): helm/comms/captain/blueprints + both lockdown buttons; the ship's identity.
- Central spine (x1-12, y10-17): sole corridor; holopad, vendors, autolathe.
- Aft Maintenance/engine strip (x2-13, y1-5): thrusters, SMES bank, PACMAN, terminals, air tank, waste injector, EVA airlock — the entire power/atmos plant.
- West dock wall (x1, y5-7): mobile docking port, blast doors, fans.
- Cryopod corner (x12-14, y14): the **sole spawn point**; either permanent or a mandatory element in every dorms variant.

**Candidate slots (bounds include room walls; WxH):**

1. **Laboratory** — x9-15, y15-19 (7×5, 32 tiles). Natural slot: current content is already a "module" (derelict set-piece). Variants: functional flat-pack R&D (current, as default), stocked chemistry lab, xenobio pen, robotics bay.
2. **Infirmary** — x13-17, y7-13 (5×7, 27 tiles). Variants: basic medbay (default), surgical suite, chemistry/medical-storage mix; keep the (17,10) window-shutter in hull or replicate it per variant.
3. **Armory** — x9-13, y6-9 (5×4, 20 tiles). Variants: armory (default), secure vault/EVA gear room, brig, shooting range. Cheap to swap: racks + vault door only.
4. **Dormitories** — x9-14, y11-13 (6×3 after reserving the cryo row y14), or full x9-14 y11-14 (6×4) if variants must each place ≥1 cryopod. Variants: barracks with 3-4 pods (fixes the 10-slot/1-pod gap), brig, rec-room/banya.
5. **Cargo interior** — x2-8, y4-8 (7×5) keeping the x1 dock wall permanent. Variants: mining refinery (current ORM default), hydroponics bay, trade/market stalls, expanded EVA/suit room.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **One APC + one air alarm per room, directional/auto_name subtypes pixel-shifted onto walls** (8+8, verified per-room above) — exactly what per-room module slots need.
- **Two-layer atmos with smart manifolds everywhere** (layer 4 supply ×53 / layer 2 scrubbers ×60, single air tank source (3,3)): simple, legible, full coverage with 7 vents + 8 scrubbers — a good baseline loop for small ships.
- **Shuttered window arcs as the ship's "defense system"**: 4-wide reinforced-window + poddoor arcs (`id = "bogatyr_bridge"` (5-8,20)) driven by named lockdown buttons stacked on one tile with pixel_y offsets (5,18) — cheap, thematic, no turrets needed.
- **Fan-backed dock:** 3 poddoors + tiny fans on the docking face (1,5-7) — atmos-safe docking without a cycling airlock.
- **Zero-code theming:** Russian job names (`Uchenyy`, `Shakhter`, `Vrach`…) + prop density (ushankas, track pants, vodka, soviet posters) give a strong identity at zero code cost; the trashed-lab set-piece (gore + blankbody "Chief Science Officer" (13,17) + barricaded door (9,16)) shows a room can ship as *story*, not just function.
- **Flat-pack science seed:** science crate with `/obj/item/storage/box/rndboards` + iron/glass 50 + machine/computer frames (14,16),(11,18),(13,16),(10,17) — a nice "build your lab" default module.

**Avoid:**
- **Spawn-point starvation:** 1 cryopod vs 10 job slots. `pick(shuttle.spawn_points)` (`voidcrew/edits/mobs/new_player.dm:142`) means every late-joiner serially spawns in the same pod; even the reference modular ship only runs 1 pod for ~6 slots, so 1-for-10 is the extreme of an accepted pattern, not a bug — but module variants should add pods.
- **Fuel mismatch:** generator is a plasma-burning `/pacman/pre_loaded` (15 plasma sheets, `code/modules/power/port_gen.dm:81-90,281-282`) but the mapped spare "fuel crate" (6,7) holds **uranium** sheets (2× five), which `attackby` rejects (`istype(O, sheet_path)`). The only compatible fuel aboard is what's preloaded.
- **No waste exhaust:** the scrubber line terminates in an outlet injector (9,1) with `dir = 1` blowing unfiltered waste back into Maintenance (if a space exhaust was intended at the south edge, the dir is simply wrong — it would need to face south). CO2 has nowhere to go.
- **Zero firefighting equipment:** no extinguisher/cabinet/fire closet on the entire hull (verified in the full object inventory).
- **Job/facility mismatch:** a Doctor slot with no defibrillator, operating table, or chemistry; a Scientist slot whose lab is non-functional until machines are built from frames; 4 assistants with 2 dorm beds.
- **Buried maintainables:** the entire engineering plant (PACMAN, SMES, air tank, engine APC (9,3)) is reachable only through Cargo's (4,4) door — one breach/hostile locks out all maintenance.
- **Legacy id collision risk:** cargo poddoors use the generic `id = "blastdoors"` (1,5-7) + button (2,8) while the other two groups are properly namespaced (`bogatyr_windows`, `bogatyr_bridge`); a generic id can cross-link with any other map loaded in the same world using the same string.
- **Lint-note verification (for the record):** all six heuristic warnings are false positives — (13,14) is the dense cryopod tile itself; (5-8,20) and (17,10) are poddoor-over-window lockdown stacks opened by their buttons, not walkable doors.

## Vibe read (render pass)

From `data/minimaps/ship_bogatyr-1.png` + heuristic lit overlay `ship_bogatyr-1-lit.png` (no wall occlusion).

- **Central mess (x1-12, y10-17)** — grim soviet canteen. The red/dark plastitanium checker reads as rust-and-soot, not "security red"; the long table run at y12-14 is loaded with bread, an open bottle, cards and toys, with dirt smudges on nearly every walkable tile. Vendors glowing along x8 and the autolathe corner keep the walls busy. Going for: lived-in, boozy, slightly squalid — a barracks bar that happens to be the only corridor. The wolf + dogbed at (7-8,14-15) is the single warm note in the room.
- **Laboratory (x9-15, y15-19)** — crime scene, full stop. Purple department floor almost disappears under blood smears, gibs and glass; the frames-not-machines and the sprawled body at (13,17) sell "science program that ended badly." The lit overlay leaves the lab's east and north corners near-black (one of the 3 pre-broken fixtures is here), so the gore is discovered, not displayed. Going for: derelict-horror set-piece.
- **Infirmary (x13-17, y7-13)** — wants to be clinical (clean blue titanium, tidy bed/IV column on the east wall) but the render shows blood splatter on the blue floor too (~(16,12) and (16-17,8)), so it reads as "field hospital after the incident" rather than sterile.
- **Cargo (x1-8, y4-9)** — honest work deck: yellow titanium stained with oil around the crates and canisters, hazard-striped dock wall at x1. Going for: greasy, functional, unglamorous.
- **Armory (x9-13, y6-9)** — a dense martial closet: dark red floor, six racks packed shoulder-to-shoulder, no floor space to spare. Reads as a gun locker, not a security department.
- **Aft Maintenance (x2-13, y1-5)** — the industrial underbelly. Bare plating, exposed red/yellow pipe trunks, thruster row and the glassed SMES bank; the lit overlay shows this strip as the darkest region of the ship with only small pools near machinery. Going for: oppressive, below-decks.
- **Bridge (x4-9, y17-20)** — the one composed room: symmetric three-console row at y19 on plain dark plastitanium, almost no clutter. Quiet authority above the mess.

**Camera moments:** (1) standing in the barricaded lab doorway (9,16) looking east — purple floor, gore trail, machine frames, then the dead "Chief Science Officer" at (13,17); the ship's story in one sightline. (2) From the holopad (3,13) looking east down the mess tables toward the glowing vendor column at x8, wolf at (7,14) mid-frame.

**Contradiction with study:** §4 locates the blood/gib cluster "in the lab", but the render shows blood on the Infirmary's blue floor as well — the gore is a two-room story that includes medbay. All other visual-language claims (department floor coding, sparse dim lighting, grime density) are confirmed on the render.

**Rules for module authors:**
1. Ship grime with the module: several dirt decals per 10 tiles plus at least one soviet story prop (vodka, ushanka, propaganda poster). A clean floor reads as non-native here.
2. One department hue per room (colored titanium/plastitanium block) against uniform r_wall — no accent striping, no white or wood floors.
3. Light sparsely with small fixtures and leave a dark corner (or a pre-broken light); bright even lighting breaks the derelict-garrison mood.

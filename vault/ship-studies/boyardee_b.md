# Ship Study — Boyardee-Class Type B "Entertainement" Vessel (ship_boyardee_b.dmm)

Coordinates are BYOND (x right, y up, origin 1,1 bottom-left). Map is 29×19 = 551 tiles: 361 floor, 129 wall, 61 `/turf/template_noop` padding (matches `boyardee_b_stats.txt`).

## 1. Identity & role

- Template: `/datum/map_template/shuttle/voidcrew/bogardee_b` in `voidcrew/mapping/shuttles/boyardee_b.dm`. `name = "Boyardee-Class Type B Entertainement Vessel"` (typo is verbatim in the source), `short_name = "Boyardee-class (B)"`. The typepath is misspelled `bogardee_b`; the Type A file (`boyardee.dm:43`) carries the comment "I'm not correcting this, it's funny."
- Unlock cost: `part_requirements = list(PART_CLASS_MISC = 1)` — 1 misc ship part.
- Crew (7 slots, all from `boyardee_b.dm`): Clown ×1 (`officer = TRUE` — the clown is the captain), Cook ×2, Bartender ×1, Janitor ×1, Security Officer ×2.
- Sister hull: Type A (`boyardee.dm`) swaps the 2 Security Officers for 2 Botanists and has hydroponics areas instead of the armory/vault wing. Type B is the "armed" variant.
- Role: flying restaurant/casino. The bar (117 area tiles, largest block) holds a casino corner (3 slot machines at (10,9),(10,10),(10,11), 8 poker tables, jukebox); kitchen, reception, dorms, and a stocked pantry of canned beans and ration packs (the Chef Boyardee gag) support the theme. Medbay and armory/vault make it self-sufficient.
- Not an NPC ship: no references in `voidcrew/modules/npc_ships/`.

## 2. Systems inventory

- **Docking port**: 1× `/obj/docking_port/mobile/voidcrew/bogardee_b` at (1,14), placed on an external airlock on the west face (`port_direction = 2`, `preferred_direction = 4`, map `dir = 4`).
- **Spawn points**: 2× `/obj/machinery/cryopod` at (10,3),(10,4), plus cryo console `/obj/machinery/computer/cryopod` at (10,7). No `/obj/effect/landmark/start` (correct for voidcrew; pods self-register via `voidcrew/modules/cryo/machine.dm:21`). Only `/obj/effect/landmark/observer_start` at (12,5). **2 pods for 7 job slots** — join code `pick()`s from `shuttle.spawn_points` (`voidcrew/edits/mobs/new_player.dm:142`), so late joiners spawn into occupied pods and climb out. Flagged.
- **Helm**: 1× `/obj/machinery/computer/helm` at (28,10) (dir=8) in the "Kitchen-Bridge"; 1× `/obj/machinery/computer/helm/viewscreen` at (10,11) (`pixel_x = -30`, density 0) hanging on the casino's west wall; requests console "Cockpit" + three door buttons at (27,12). A loose anchored `/obj/structure/frame/computer` sits at (28,11) — unfinished clutter on the bridge.
- **Engines**: 3× `/obj/machinery/power/shuttle_engine/ship/electric` (ion, `engine_power = 10` each) at (2,7),(2,8),(2,9); 2× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` at (2,5),(2,6), each adjacent to a `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` at (3,5),(3,6), fed by an orange fuel line (5 segments: (4,5),(4,6),(6,5),(7,5),(8,5)) from the plasma tank at (8,3) through digital valve (8,4) and "engine fuel pump" (5,5). All engines `dir = 4`, on the west face.
- **Power chain**: `/obj/machinery/power/port_gen/pacman` at (7,8) with 5 plasma sheets; 4× `/obj/machinery/power/smes/engineering` at (3,7),(3,8),(3,9),(8,7) with 4 terminals at (4,7),(4,8),(4,9),(7,7); 98 cable pieces; **10 APCs** covering every area **except Reception**: bar (9,15), quarters (13,7), restroom (7,12), medbay (28,15), vault (24,5), armory (28,4), maintenance (7,4), backroom (15,6), cargo (19,15), kitchen (21,7). `/area/shuttle/voidcrew` sets `requires_power = TRUE` (`voidcrew/mapping/areas.dm:2`), so the Reception area (45 tiles, including all four docking airlocks) runs unpowered — **flagged as a defect**.
- **Atmospherics**: 2× `/tank/air` at (2,11),(3,11) feeding distro via "Air to Distro" pumps at (3,13),(5,7); a third air tank at (5,9); plasma tank at (8,3); 87 supply (layer4) + 85 scrubber (layer2) hidden manifold segments; 13 supply vents `/on/layer4`; 12 scrubbers `/on/layer2`; waste handling via siphon vents (4,3),(2,15), plain vents (2,14),(5,3), and a passive vent on the open cargo porch (21,19); 11 air alarms (3 N, 5 S, 3 E). The dock vestibule's vents (2,14),(2,15) are not `/on` subtypes and the vestibule has no air alarm — it is a passive double-door, not a true cycling airlock.
- **External airlocks**: 6 total — dock pair (1,14),(1,15); glass pair (4,14),(4,15) between vestibule and reception; engineering cycling airlock (3,3)+`/obj/machinery/door/airlock/external` (6,3) with siphon (4,3)/supply (5,3) vents in the chamber between. 3× `/obj/structure/fans/tiny` at the cargo blast doors (21,18),(22,18),(23,18).
- **EVA/emergency gear**: suit storage units — 1× standard (2,16) at the dock, 2× mining/eva (20,15),(21,15) in cargo, 3× syndicate (26,5),(27,5),(28,5) in the armory; O₂ tank dispenser (22,15); 3 extinguisher cabinets (9,17),(13,9),(20,8); 8 fire alarms; medkits in reception (4,16), kitchen (23,11), medbay rack (28,15: advanced/toxin/tactical).
- **Defenses**: 33 poddoors in 4 groups (see below). Armory: 3× retro laser (26,3), scatter laser + taser (27,3), 2× pistol + 4× .38 boxes (28,3), all on racks behind windoors; SecTech vendor (24,5) — but it sits **in the Vault**; recharger (23,9) in the kitchen. Bartender's `secure_closet/bar` at (18,8) with combat shotgun, 2× lethal + 2× rubbershot boxes, bandolier — **and `/obj/item/card/emag`, with `req_access = null`** (free for anyone).
- **Missing essentials**: nothing outright absent, but flag: only 2 cryopods for 7 crew; Reception has no APC; janitor has no closet/cart (only the watertank nook (8,8) with mop+buckets); security has no brig/lockers beyond armory racks.

Poddoor groups (all with `/obj/effect/spawner/structure/window/reinforced` window bands):

| id | tiles | button(s) |
|---|---|---|
| `windowlockdown` | 13: reception N (5,17),(6,17),(6,18),(7,18); bar N (11-16,18); quarters S (12,2),(13,2),(14,2) | (27,12) bridge |
| `cargoblastdoors` | 3: (21,18),(22,18),(23,18) | (23,17) cargo, (27,12) bridge |
| `bridgelockdown` | 9: (28,7),(28,8),(28,12),(28,13),(29,8-12) | (27,12) bridge |
| `bclassmedbaywindows` | 8: (26,19),(27,19),(28,19),(29,15-19) | (26,18) medbay |

## 3. Layout structure

Room zoning (area tiles incl. walls, from the TGM area layer):

| Room | Bounds | Tiles | Function |
|---|---|---|---|
| Reception | x1-8 y10-18 | 45 | Dock vestibule (x1-3), front desk (6,16), SSU, atmos nook (x2-3 y11-13) |
| Restroom | x4-8 y10-13 | 16 | 2 urinals, sink+mirror, toilet stall; APC (7,12) |
| Maintenance (engineering) | x2-9 y1-10 | 72 | Engines, SMES bank, PACMAN, fuel line, cycling airlock, watertank |
| Bar | x9-19 y7-18 | 117 | Casino west (slots/poker), lounge east (counter x16, back-bar x18), jukebox |
| Bar Backroom | x14-17 y5-7 | 11 | Pantry (3 crate tiles (14-16,6)), wall fridge (17,7) |
| Service Quarters | x10-17 y2-7 | 36 | 6 curtained beds (12-17,3), cryopods (10,3-4), autolathe, wardrobes |
| Kitchen-Bridge | x20-29 y7-13 | 66 | Kitchen (x20-26) + bridge corner (x27-29: helm, chairs, buttons) |
| Cargo Bay | x19-24 y13-19 | 36 | Ore redemption (24,16), mining rack (19,14), blast-door porch (y19) |
| Vault | x18-24 y2-7 | 36 | Ore silo, bank machine (23,3), gold/silver (20,3), cash+budget ID (22,3), games vendor (19,6), SecTech (24,5), catwalk strip y4 |
| Medbay | x25-29 y14-19 | 30 | Stasis (26,18), op table (28,17), op computer (28,18), defib (26,16), blood freezer (27,18) |
| Armory | x25-29 y2-6 | 25 | 3 syndicate SSUs, gun racks, APC |

- **Topology**: a central bar spine (x9-19) with pods hung off it: reception/restroom NW, engineering SW, quarters+backroom S, cargo/kitchen E, vault+armory SE, medbay NE. The "Kitchen-Bridge" is the working hub: it alone touches medbay (glass medical door (26,14)), cargo (glass airlocks (23,14),(24,14)), vault (vault door (23,6)), and bar (hatch (19,10)).
- **Flow**: main path = west dock → vestibule → reception → bar → kitchen hub → branch to medbay/cargo/vault. Service loop: quarters ↔ backroom (hatch (17,5)) ↔ bar ↔ kitchen. Secure spine: quarters → vault (18,4) → armory (25,4) — the armory's **only** door is through the vault.
- **Entry points**: west dock pair (1,14-15); engineering cycling airlock (3,3)+(6,3) exiting onto an exterior airless plating ledge (x2 y2-4); cargo blast doors (21-23,18) onto the open porch (x20-24 y19).
- Walls between pods are 1-thick and doors are full-thickness hatches/airlocks sitting in the wall line, every one carrying supply+scrubber pipes and cable under it.

## 4. Visual language

- **Floor palette per zone**: bar — black carpet west (casino, 29 tiles of `/carpet/black`), red carpet + wood east (lounge, 16 `/wood`); reception — red carpet + dark iron with 4 beige `/carpet` accents; kitchen/bridge — `/iron/dark`; quarters/vault/armory — `/mineral/plastitanium` + `/plastitanium/red` (the "money/secure" red floor, 35 tiles); medbay — `/iron/white`; cargo — `/pod/dark` (18); maintenance/exterior — plating + `/plating/airless` (15).
- **Walls/windows**: red `/r_wall/syndicate/nodiagonal` (72) shells engineering, reception, vault, armory, cargo; `/wall/mineral/plastitanium/nodiagonal` (55) for bar/restroom/medbay/maintenance partitions; 2 plain `/turf/closed/wall` (one at (17,7) holding the embedded smartfridge). 30 reinforced window spawners, nearly all stacked under lockdown poddoors; directional reinforced windows for the SMES bay (3,7-9), armory racks, and medbay tables; plasma windows only around the engine fuel bay (3,5),(3,6).
- **Decals**: 50 total (17 box, 14 hazard stripes, 12 neutral tile, 6 blue tile, 1 stripe corner) = 1.39/10 tiles. Blue/neutral tile decals concentrate at the helm corner and front desk; box decals mark work/storage tiles; stripes mark cargo and airlock thresholds.
- **Lighting**: 22 fixtures (15 tube, 6 small, 1 floor light in the vault (22,4)) = 0.61/10 tiles — deliberately dim; reception gets only 2 small lights.
- **Clutter**: 4.21 items/10 tiles (high) — food, drinks, toys (toy nuke (16,13), syndicate cards (16,12), syndicake (24,11)), pets Pun Pun (22,9) and Cayenne (22,11); flora 0; signage 1.08/10; pixel-nudged atoms 1.25/10.
- **Identity**: red syndicate walls + black/red casino carpet + wood lounge reads as "sleazy orbital casino-restaurant"; the red plastitanium secure wing and the bean-can pantry complete the joke. Overall density 2.41 objects/floor-tile.

## 5. Modularization assessment

This hull **merits conversion**: at 490 ship tiles with clean 1-wall pod boundaries and single-hatch connections, the blocks are already near-modules. Candidate slots:

| # | Slot | Bounds | Size | Variants |
|---|---|---|---|---|
| 1 | Medbay wing | x25-29 y14-19 | 5×6 (30) | Surgery suite (stock), clinic/cryo, chemistry lab |
| 2 | Secure wing (vault + armory) | x18-29 y2-7 | 12×6 (72), or split at x24/x25 | Armory+vault (stock), brig, treasury, secure cargo |
| 3 | Cargo bay + porch | x19-24 y13-19 | 6×7 (42) | Mining bay (stock), trade hangar, mech bay, hydroponics |
| 4 | Bar | x9-19 y7-18 | 11×12 (117) | Casino (stock), diner, nightclub, chapel — big enough to split into two slots |
| 5 | Service quarters | x10-17 y2-7 | 8×6 (48) | Dorms (stock), passenger cabins, hydroponics bay (nod to Type A) |

**Must stay permanent hull**: the west docking spine (docking port (1,14), vestibule, reception, atmos tanks (2,11),(3,11) + distro pumps); the engineering pod (engines (2,5-9), SMES bank, PACMAN, fuel line, cycling airlock); the bridge corner (helm (28,10), lockdown buttons (27,12), requests console) — i.e. the kitchen-hub stays as the spine; and the cryopods (10,3),(10,4) — with only 2 pods for 7 crew, either they stay permanent or every quarters variant must guarantee ≥ crew-count pods. Slot edges must preserve the under-door pipe/cable runs (every inter-pod hatch carries them). Anchor modules on `/area/template_noop` — the hull already uses 61 noop tiles of irregular padding, so there's room.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **Under-door utility runs**: every hatch/airlock tile carries supply + scrubber + cable (e.g. (9,12),(19,10),(23,14)) — distribution follows door lines, no extra floor cost. Ideal for module boundaries.
- **Lockdown bands**: poddoor + window-spawner stacks per zone, and the medbay one is properly ship-namespaced (`bclassmedbaywindows`, button (26,18)) — do this for *all* ids.
- **Engineering cycling airlock** ((3,3)+(6,3) with siphon (4,3)/supply (5,3) vents in the chamber) — a real 2-door airlock to an exterior plating ledge.
- **Open cargo porch**: blast doors + tiny fans + airless plating + passive vent (21,19) — cheap, functional unpressurized deck.
- **Engine layout**: fueled engines adjacent to their heater tanks (2,5-6 ↔ 3,5-6), dedicated orange fuel line with valve and named pump; mixed ion + plasma engines give power/fuel redundancy.
- **EVA gear at every exit**: dock SSU (2,16), cargo EVA suits (20-21,15), armory hardsuits (26-28,5).
- **Wall-embedded smartfridge** (17,7) serving both bar and backroom; **bar viewscreen** (10,11) letting patrons watch the flight — cheap flavor with real function.

**Avoid (verified defects):**

- **Spawn starvation**: 2 cryopods vs 7 job slots; join picks randomly from `spawn_points`, so pods are reused and players spawn into occupied pods.
- **Legacy numeric access**: all 3 vault airlocks ((18,4),(23,6),(25,4)) use `req_one_access = list(25,1)`. Accesses in this codebase are strings (`code/__DEFINES/access.dm`); `check_access_list` (`code/modules/jobs/access.dm:58`) compares raw values, and no legacy conversion exists — **no ID in the game can open these doors**. Since the armory's only entrance is through the vault, Security cannot reach their weapons round-start without hacking. The medbay shutter id was namespaced but these were never updated.
- **Unpowered Reception**: the only area without an APC while `/area/shuttle/voidcrew` has `requires_power = TRUE` — the ship's main docking airlocks, SSU charger, and 2 small lights start dead.
- **Inconsistent poddoor ids**: `windowlockdown`, `bridgelockdown`, `cargoblastdoors` are generic strings; when two ships share a z-level after docking, matching ids can cross-trigger. Namespace them like `bclassmedbaywindows`.
- **Free contraband**: `secure_closet/bar` at (18,8) has `req_access = null` and contains a combat shotgun, lethal shells, and an emag.
- **Buried maintainables**: backroom APC sits on the middle crate tile (15,6), walled in on two sides and boxed by dense crates (lint's "furniture-locked" is accurate; reachable only by climbing/dragging crates); watertank (8,8) is boxed by SMES/PACMAN/walls — usable only diagonally from (7,7).
- **Cosmetic slips**: unfinished anchored computer frame at (28,11) on the bridge; newscaster at (21,12) is `/directional/south` with open floor south — it renders floating mid-kitchen; the isolated 2-tile airless plating skirt at (3,1),(4,1) (lint's "unreachable pocket") is intentional hull greeble, not a defect.
- **Lint false positives confirmed**: all 16 "door has no clear through-path" entries are poddoor+window lockdown stacks; the stool "mount" warnings ((11,9-11),(15,9-13)) are freestanding casino/bar stools facing slot machines and the counter.

## Vibe read (render pass)

From `data/minimaps/ship_boyardee_b-1.png` + heuristic lit overlay `ship_boyardee_b-1-lit.png` (no wall occlusion).

- **Bar/casino (x9-19, y7-18)** — the render reads sleazy after-hours casino, exactly as the study's identity line claims. The west half is a black-carpet pit with the red slot-machine bank glowing along x10 and rows of wooden chairs around poker tables; the east half warms into wood-and-counter lounge. With only 0.61 lights/10 tiles the lit overlay shows this whole block sitting in half-shadow — the dimness is mood lighting, not neglect, and the black carpet drinks what little light there is. Going for: nocturnal, smoky, a little disreputable.
- **Kitchen-Bridge (x20-29, y7-13)** — big open dark-iron work floor, machines on the perimeter, pets loose mid-room (Pun Pun at (22,9)); the helm corner at x27-29 with its blue tile decals is the one "official" gesture. Reads as backstage-utilitarian: the room where the staff actually live.
- **Vault (x18-24, y2-7)** — heist-glitz strongroom: red secure floor, gold and silver stacked in the open, bank machine, a single floor light at (22,4) and a catwalk strip. The render sells "score waiting to happen" more than "bank."
- **Armory (x25-29, y2-6)** — paramilitary red closet: red plastitanium, three syndicate suit units in a row, gun racks behind windoors. Cold and mean, tonally continuous with the vault it hides behind.
- **Medbay (x25-29, y14-19)** — the only white-floored space on the hull, boxed behind its own shutter band. On the render it is a startling clean island in the top-right corner — clinical by contrast, which makes it feel almost out of place, i.e. exactly like a casino's legally-required first-aid room.
- **Reception (x1-8, y10-18)** — shabby foyer: red carpet scraps on dark iron, front desk, two small lights; the lit overlay shows it among the dimmest crew spaces (fitting, since it also has no APC). Going for: faded lobby glamour.
- **Maintenance (x2-9, y1-10)** — same dense exposed red/blue/yellow pipe underdeck as Type A; greasy, cramped, honest.

**Camera moments:** (1) from (13,10) looking west — the slot-machine bank glowing red against black carpet with stools pulled up; the ship's sleaze in one frame. (2) the vault interior at (20-23,3-4): precious-metal stacks on red floor under the lone floor light — the shot every antagonist will screenshot.

**Contradictions with study:** none material — palette, dimness, syndicate-red secure wing and clutter density all confirm on the render. Worth stating plainly: the render makes the Type A/Type B split legible at a glance — A is warm diner reds/woods, B is black-carpet-and-syndicate-red noir; they are not interchangeable dressings of one hull.

**Rules for module authors:**
1. Keep it dim: tube/small fixtures well under 1 per 10 tiles, no bright-white even lighting anywhere except a medical variant. Shadow is this hull's dress code.
2. Palette discipline: black carpet / wood for guest space, red plastitanium + syndicate red walls for secure/back rooms, white floor only behind medbay shutters. No neutral station-gray rooms.
3. Every zone-facing hull wall gets a poddoor-over-window lockdown band with a ship-namespaced id (`bclassmedbaywindows` is the pattern; `windowlockdown` is the mistake), and vice clutter (cards, dice, chips, contraband) should dress any new room's tables.

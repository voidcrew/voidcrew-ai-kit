# Ship Study — HighTide-Class Entrepreneur Ship (ship_hightide.dmm)

Sources: `_maps/voidcrew/ships/ship_hightide.dmm` (TGM, 18×29, 522 tiles, parsed programmatically), `voidcrew/mapping/shuttles/hightide.dm`, `voidcrew/mapping/shuttles/_shuttle.dm`, `voidcrew/modules/cryo/machine.dm`, `voidcrew/edits/mobs/new_player.dm`, `voidcrew/edits/mobs/ship_join_menu.dm`, plus the provided stats/lint inputs. Coordinates are BYOND (x right, y up, origin 1,1 bottom-left).

## 1. Identity & role

- **Class**: HighTide-Class Entrepreneur Ship (`/datum/map_template/shuttle/voidcrew/hightide`, `voidcrew/mapping/shuttles/hightide.dm:1-4`). The class name is a grey-tide pun and the map delivers on it: the entire interior is zoned as *maintenance* areas, including the bridge ("Fore Maintenance").
- **Unlock cost**: free starter. `hightide.dm` sets no `part_requirements`, and the parent `/datum/map_template/shuttle/voidcrew/New()` (`_shuttle.dm:35-40`) zero-fills all classes.
- **Crew complement** (`hightide.dm:6-20`): 1× **Head Assistant** (officer, `/datum/outfit/job/assistant/corporate`, `JOB_CAT_COMMAND`) + 7× **Assistant** (`JOB_CAT_ASSISTANT`) = **8 slots**. There are no departmental jobs and no departmental facilities to match — the design is coherent for an all-assistant crew.
- **Docking**: `/obj/docking_port/mobile/voidcrew/hightide` at (18,22) dir=8, `port_direction = 4` (east) — the ship docks starboard/east through a single hatch on the x=18 hull edge.
- **NPC ship?** No. `voidcrew/modules/npc_ships/` references NPC hulls only via explicit `shuttle_template` in faction files (all pirate faction ships); nothing references hightide.
- **How layout serves role**: it's a starter/joke hull — a derelict warren of maintenance tunnels with engines welded on. Low power, no defenses, loot scattered via 11 random maintenance spawners, and narrative gags (a pirate locked in the kitchen, boarded-up doors). It serves 8 players who are expected to leave the ship and make trouble, not operate a serious vessel.

## 2. Systems inventory

**Mobile docking port** — 1× `/obj/docking_port/mobile/voidcrew/hightide` at (18,22), stacked on the external hatch tile. ✓

**Cryopods (spawn points)** — 2× `/obj/machinery/cryopod` dir=4 at (4,24) and (4,25), in the fore cryo-dorm. Two `/obj/machinery/computer/cryopod` consoles: one pixel-offset onto the west wall of the pod tile (4,24, `pixel_x = -32`), one at (5,23, `pixel_y = -32`). Mechanically sound: pods self-register into `linked_ship.spawn_points` (`cryo/machine.dm:18-21`) and joining picks a random pod (`new_player.dm:142`), so pods are reused — but see §6 for the 8-crew/2-pod caveat.

**Helm** — 1× `/obj/machinery/computer/helm` at (6,28), bridge. Plus a holopad (7,28) and the ship's only intercom (5,27).

**Engines** — 4× `/obj/machinery/power/shuttle_engine/ship/electric` dir=1 at (5,1), (6,1), (12,1), (13,1): two twin-engine nacelles on the south edge with a 3-tile open gap at (8–10,1). Each engine tile carries a cable.

**Power chain** — Generation: 2× `/obj/machinery/power/port_gen/pacman` at (12,9), (13,9) (starboard generator nook). Storage: 4× `/obj/machinery/power/smes/engineering` dir=1 at (5,2), (6,2), (12,2), (13,2), each behind a reinforced window spawner on the same tile; 1× plain `/obj/machinery/power/smes` at (13,6). Distribution: 5× `/obj/machinery/power/terminal` at (5,3), (6,3), (12,3), (13,3), (13,7); 74 `/obj/structure/cable` segments; 6 APCs, **exactly one per area** — Fore (7,26), Port (3,13), Kitchen (6,8), Central (9,18), Starboard (11,8), Cargo (15,20). Note: no plasma/uranium fuel is mapped for the PACMANs.

**Atmospherics** — 10× `vent_pump/on/layer4`, 9× `vent_scrubber/on/layer2`, 109 pipe segments (mostly smart manifold4w hidden supply/scrubber pairs running under the spine; one visible `layer_manifold/supply` at (7,3) and visible supply at (6,3)); 6 air alarms — Fore (4,17)? verify: east alarms at (4,17),(6,24),(9,10),(14,13), west at (4,9),(13,22). 3 canisters: air (7,19), oxygen (15,17), plain (2,16); tank dispenser (15,18); 1× `outlet_injector/on/layer2` dir=8 at (17,20) sealed in a 1-tile hull pocket (scrubber exhaust to space — see §6).

**External airlocks** — 2 total. Functional: east dock hatch `/obj/machinery/door/airlock/maintenance_hatch` (18,22) with `/obj/structure/fans/tiny` just inside at (17,22). Decorative: west hatch (2,23) with a crude wooden barricade on the door tile and another barricade inside at (3,23) — boarded up. Interior: 14 more maintenance hatches (incl. one named "Wrench Storage" at (10,7)) + 1 engineering airlock (9,5).

**EVA / emergency gear** — 2× `/obj/machinery/suit_storage_unit/mining/eva` at (12,20), (12,21) beside the open deck; tank dispenser (15,18); mining crate "tide package" (13,23) with 2 emergency pickaxes, 2 mining scanners, 2 ore bags, 2 shovels. **Zero fire extinguishers, zero emergency closets, zero fire alarms** (grep-verified).

**Medical** — op table (14,12), medical kiosk (14,11), `/obj/structure/closet/secure_closet/medical2` + `/obj/item/defibrillator/loaded` (14,13).

**Kitchen** — microwave (4,10), deepfryer (6,10), `/obj/machinery/grill/unwrenched` (11,6 — deliberately broken), cooking-oil tank (6,9), beer keg (6,6), meat freezer (4,6), cream-pie freezer (4,8), 2 donk-pocket spawners, 1 pizza-party spawner.

**Comms** — holopad (7,28), 1 intercom (5,27), photocopier (2,15). No comms console, no cargo/requests console, no cameras, no newscaster (grep-verified).

**Defenses** — none. No weapons, turrets, or shield generators. Closest: `/obj/structure/closet/bombcloset` (12,15), fueltank (4,18), RCD in engineering closet (12,4), and "Timothy" (see §3).

**Missing-essentials verdict**: nothing hard-required is absent — port, spawn, helm, engines, per-area APCs, and full atmos loops all exist. Soft gaps: no generator fuel, no extinguishers/fire alarms, one light fixture (§4).

## 3. Layout structure

All interior is `/area/shuttle/voidcrew/hightide/maintenance/*`. Tile counts include wall tiles (total interior 372 tiles: 236 floor, 137 wall, minus door/window composites counted as floor; 150 `template_noop` tiles outside).

| Zone | Bounds | Tiles | Function |
|---|---|---|---|
| Fore Maintenance | x2–8, y22–29 | 45 | Bridge (y27–29): helm (6,28), holopad (7,28), office chair (6,27), reinforced table + APC (7,26). Cryo-dorm (y23–25): 2 cryopods, 2 beds with bedsheets behind tinted windows (5,24–25), boarded west hatch (2,23) |
| Port Maintenance | x1–7, y12–22 | 61 | West lounge: wood tables (4–5,13–14), chairs, photocopier (2,15), crates (2,20–21), machine frame (2,19), locked secure closet with R&D server board + "research equipment" box (2,18, `req_access = list(11)`), fueltank (4,18), canister (2,16) |
| Kitchen Maintenance | x2–7, y5–11 | 35 | Kitchen (gear above) + holding cell: `/mob/living/basic/trooper/pirate/ranged` "Timothy" (health 25) at (5,9) — desc says the previous owner locked him in; the room's only hatch (7,7) has a crude barricade on it |
| Central Maintenance | x7–10 y16–23 spine + x3–14 y1–4 engine room | 108 | Transit spine (cable + both pipe loops run its length), engine room with the 4 windowed SMES/terminal rows, and the catwalk balcony (x8–10, y20–23) |
| Starboard Maintenance | x11–16, y5–16 | 69 | Bathroom (toilet 11,15; showers 11,11–12; sink 11,14 — behind tinted windows), gym (2 athletic closets 12,11/12,14; boxing closet 12,12; bombcloset 12,15), med alcove (14,11–13), PACMAN nook (12–13,9), SMES (13,6), engineering/atmos secure closets + RCD (12,4),(13,4), "Wrench Storage" hatch (10,7), falsewall secrets at (12,5),(12,10),(12,16) |
| Cargo Maintenance | x11–18, y16–27 | 54 | Cargo bay: EVA SSUs (12,20–21), O₂ canister (15,17), tank dispenser (15,18), "tide package" mining crate (13,23), glowstick party crate (14,23), stools (15–16,26), broken-floor tile (14,22), dock hatches (16,22),(18,22), fan (17,22), injector pocket (17,20) |

**Topology**: a south→north spine. Engine room (y1–4) → central corridor (y16–22) flanked by kitchen (west, y5–11) and the starboard block (east, y5–16) → the corridor forks at the top: fore bridge/cryo (north) and cargo bay (east, y16–27). Entry points: the east dock hatch (18,22) lands in cargo; the only other hull opening is the boarded west hatch (2,23). Signature feature: **"the plank"** — the central balcony's north edge at y24 (x8–11) is open to space with only lattice, continuing as a 15-lattice external deck at y23–27, x9–13; catwalk floors at (8,23),(9,20–23),(10,23) and airless plating at (10,21) confirm the room is intentionally unpressurized. EVA suits sit one room away.

**Adjacency choices**: spawn (cryo, 4,24–25) is 2 tiles from the helm (6,28) — join-to-flying in seconds. The generator nook sits inside starboard living space, not the engine room — deliberate jank. Falsewalls ((8,16),(9,16) central; (12,5),(12,10),(12,16) starboard) hide 1–2 tile stash rooms.

## 4. Visual language

- **Floors**: 100% raw plating — 227 `/turf/open/floor/plating` + 6 catwalk + 3 airless plating. Zero tiled/carpeted floors; the ship never pretends to be finished.
- **Walls**: 137 wall tiles = 45 `r_wall` + 44 `r_wall/rust` + 25 `wall` + 23 `wall/rust` — 49% rusted, 65% reinforced. Hull reads as patched derelict.
- **Windows**: reinforced window *spawners* (full-tile window+grille) form the bridge arc (4,27),(4,28),(5–7,29),(8,26–28) and glaze the SMES row (5,2),(6,2),(12,2),(13,2); cheaper girder + directional-window composites (4 stacks) at (1,19),(3,8),(14,26),(16,20); tinted windows as privacy gags on the bunks (5,24–25) and bathroom (11,11–15).
- **Decals**: 107 total → 4.49/10 tiles (matches stats file): 78 dust, 18 broken glass, 4 slippery oil slicks, 5 glitter, 1 greenglow (under Timothy), 1 robot debris, 1 `broken_floor` helper (14,22).
- **Lighting**: 0.04/10 tiles — literally **one** `/obj/machinery/light` in 236 floor tiles, and it's inside the cargo crate pile at (13,23). Darkness *is* the lighting design; rooms are lit by machine glow and airlock lights.
- **Clutter/greebles**: 3.09 items/10 tiles — 6 stools, 6 chairs, 2 loose `/obj/item/chair`, trash (semki, cheesie honkers, beans, can), 3 glowstick spawners on one crate (14,23), 10 wooden barricades, 5 falsewalls, 4 cockroaches, 15 external lattices, signage ~0.30/10.
- **Identity**: overall density 2.39 objects/floor-tile. What makes this hull itself is the commitment to bit: a monolithic maintenance tunnel with engines, where every "room" is junk, and the jokes (boarded door, locked-in pirate, unwrenched grill, walk-the-plank deck) are built from stock parts at zero area cost.

## 5. Modularization assessment

Marginal candidate. At 236 interior floor tiles with a free price tag and a joke premise, conversion is optional — but the hull has clean rectangular blocks that would take slots without surgery, and modular variants would directly fix its weakest point (2 pods for 8 crew).

**Must stay permanent hull**:
- Fore block (x2–8, y22–29): bridge + the *sole* cryopods, helm, holopad. Never slottable.
- Engine room (x3–14, y1–4): twin nacelles, windowed SMES row, terminals — the visual signature.
- Central spine (x7–10, y16–23): carries the 74-cable power trunk and both atmos loops; also the plank balcony (x8–13, y20–27), the ship's identity feature.
- Dock approach (x14–18, y19–24) and the east hatch/fan/docking-port stack (17–18,22).

**Candidate slots**:
1. **Cargo bay** — x11–17, y19–27 (~7×9, currently 54-tile Cargo Maintenance). Variants: warehouse, mining bay (the "tide package" crate and pickaxes already point this way), trade-stall bazaar (fits "Entrepreneur"), bar/casino.
2. **Starboard amenities block** — x11–16, y5–16 (6×12, 69 tiles). Variants: current gym/bath/med mix, bunkhouse module (4–6 extra cryopods — the highest-value variant), brig, workshop.
3. **Kitchen block** — x2–7, y5–11 (6×7, 35 tiles). Variants: kitchen/bar (current), hydroponics, chapel/library, "holding cell" module formalizing the Timothy gag.
4. **Port lounge** — x1–7, y12–22 (~7×11, 61 tiles). Variants: lounge/arcade, dorms, R&D nook (the rdserver board + research box at (2,18) seed this), market stalls.

**Harvest-worthy if never converted**: the plank lattice deck, the boarded-door stack (2,23)/(3,23), the windowed-SMES nacelle rows (y2), falsewall stash rooms, tinted-privacy-glass bathroom/bunks, the Timothy locked-cell recipe (mob + barricaded sole door + custom desc).

## 6. Patterns worth copying / anti-patterns

**Worth copying**
- **Self-sufficient zones**: all 6 areas each have their own APC, air alarm, vent pump, and scrubber (coordinates in §2) — exactly the granularity module DMMs need to not depend on the host hull.
- **Windowed machinery alcoves**: SMES behind reinforced window spawners (y2) with terminals in the room (y3) — protected, readable, and good-looking; a reusable engine-room idiom.
- **Identity through silhouette**: the twin nacelles with a hull gap (8–10,1) read on the overmap without a single custom sprite.
- **Spawn suite next to the helm**: cryo (4,24–25) → helm (6,28) in ~4 tiles; consoles pixel-offset onto walls (`pixel_x = -32`) to save floor tiles in a 2-tile-wide room.
- **Zero-area storytelling**: 1-tile gags (boarded hatch, injector pocket, locked-in pirate) add lore at no mapping cost — ideal filler for module interiors.
- **Tiny fan inside the sole external hatch** (17,22): one tile buys safe cycling for the whole dock.

**Anti-patterns (verify lint before believing it)**
- **8 job slots vs 2 cryopods in one room**. It works (join picks a random registered pod, `new_player.dm:142`; pods aren't consumed), but both pods share one 2×3 compartment — destroying it removes every spawn point and the ship vanishes from the join menu (`ship_join_menu.dm:41`). Modular hulls should split pods across ≥2 compartments.
- **1 light per 236 floor tiles** (0.04/10). Atmosphere, yes; playable, barely. The module program should enforce a per-module lighting quota so converted hulls don't inherit this.
- **No extinguishers, fire alarms, or emergency closets anywhere** (grep-verified 0/0/0); 2 SSUs and a tank dispenser serve 8 crew. Modules must carry their own emergency kit.
- **PACMAN-only generation with no mapped fuel** (12,9),(13,9): a plasma run is mandatory before the first flight; the 4 engineering SMES only buffer the spiral.
- **Climb-gated sole entrances**: crude barricades on the kitchen hatch (7,7), the west hatch (2,23), and the balcony hatch (8,21). Funny once; lint flags these as unreachable pockets/furniture-locked tiles. (Its (12,10) "furniture-locked" hit is a false positive — that's a falsewall, which opens; the (5,1)/(12,1) "pockets" are the dense engine tiles; (2,23) misjudges the non-dense cryo console as blocking, matching the brief's warning.)
- **Unmaintainable machinery in sealed pockets**: the layer-2 outlet injector at (17,20) is walled in on all four sides (wall N, girder-window W, space S/E) — a clever scrubber-to-space exhaust that can never be wrenched or repaired.
- **Everything zoned "maintenance"**: even the bridge is Fore Maintenance. Fine as the joke, but it costs the hull distinct area power alarms/identity — real hulls in the program should not copy the single-area-family trick.
- **Flavor without facility**: "Entrepreneur" ship with a cargo bay and mining crate but no cargo/requests console (grep-verified) — acceptable for assistants, a mismatch to avoid in role-focused modules.

## Vibe read (render pass)

From `data/minimaps/ship_hightide-1.png` + heuristic lit overlay `ship_hightide-1-lit.png` (no wall occlusion).

- **The overlay is the whole story:** near-total blackness end to end, with a single faint glow around the cargo crate pile (~(13,23)) — the ship's one light fixture, buried inside a crate, working as a punchline. Even without wall occlusion the hull renders as a cave. Every other ship in the fleet is a place; hightide is a flashlight crawl.
- **Whole-hull impression** — one continuous junk warren, and the render commits: raw plating everywhere, rust-streaked walls, dust and broken-glass speckle drifting across the floors, wooden barricade X-planks at the boarded hatches ((2,23),(3,23),(7,7)), and rainbow "?" markers (the 11 random maint-loot spawners, drawn as markers per renderer quirk) scattered like trash presents through every room. The red/blue pipe loops and yellow cable running the full length of the spine are effectively the ship's only "decor" — its arteries are showing.
- **Fore block (x2-8, y22-29)** — a squat's idea of a bridge: helm and office chair behind a scavenged window arc, bunks and cryopods behind tinted privacy glass one room back, boarded-up west door. Cozy in a condemned-building way; command as squatters' loft.
- **Kitchen + holding cell (x2-7, y5-11)** — greasy galley (fryer, keg, pie freezer) sharing a wall with Timothy's cell: a pirate locked behind the hull's only barricaded interior hatch with a greenglow puddle under him. The ship's best single gag, staged entirely with stock parts.
- **Port lounge (x1-7, y12-22)** — broken-glass drifts over plating, wood tables, a photocopier, crates; hangout-in-a-ruin energy.
- **Starboard amenities (x11-16, y5-16)** — bathhouse, gym and med alcove behind tinted glass, PACMANs humming in the living space; grimy but genuinely lived-in — the warren's "nice part."
- **Cargo bay + the plank (x8-18, y16-27)** — EVA suits, the tide-package crate, glowstick crate, red stools at (15-16,26), and then the balcony's north edge just... stops: open lattice over vacuum running out to y27. The transition from junk-room to bare space with no door is the hull's boldest compositional move.
- **Engine room (x3-14, y1-4)** — the one competent-looking frame: twin nacelles with windowed SMES rows glowing behind glass, giving the south edge a real silhouette.

**Camera moments:** (1) standing at (9,23) facing north — plating gives way to naked lattice over the void, EVA suits visible one room behind you; walk the plank. (2) Timothy's cell door at (7,7): barricade boards, and a pirate pacing in the dark behind them.

**Contradictions with study:** none — the study called every beat, including "darkness *is* the lighting design," which the overlay confirms to an almost comic degree. One addition the render makes vivid: the random-loot "?" spawners are so dense they read as the hull's dominant furnishing, which is exactly right for a loot-warren starter.

**Rules for module authors:**
1. Floors are raw plating, walls at least half rusted, and dust/broken-glass decals mandatory — a finished tile, carpet, or clean wall run instantly reads as another ship grafted on.
2. Do not add lighting. Rooms are lit by machine glow, window spill and player flashlights; one hidden or absurdly placed fixture per module is the ceiling, and it should feel like an accident.
3. Every module owes the warren at least one of: a random maint-loot spawner, a falsewall stash, a barricade, or a 1-tile stock-parts gag. Purpose-built, fully-equipped facilities are off-theme — everything here is scavenged, broken, or locked in a room it shouldn't be in.

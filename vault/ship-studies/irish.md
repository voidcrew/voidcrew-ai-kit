# Ship Study — Resistance-Class IRA Safehouse (ship_irish.dmm)

## 1. Identity & role

- **Class / name:** "Resistance-Class IRA Safehouse" (`short_name = "Resistance-class"`, `suffix = "irish"`), template `/datum/map_template/shuttle/voidcrew/resistance` in `voidcrew/mapping/shuttles/irish.dm:1-5`.
- **Unlock cost:** `part_requirements = list(PART_CLASS_COMBAT = 2)` — costs 2 combat-class ship parts; the purchase list renders it as "Resistance-Class IRA Safehouse (2 combat)" (`voidcrew/mapping/_mapping.dm:215-226`).
- **Crew (6 slots):** 1× "IRA Leader" (`officer = TRUE`, `JOB_CAT_COMMAND`) + 5× "IRA Member" (`JOB_CAT_ASSISTANT`), both using `/datum/outfit/job/assistant/provo` ("Assistant (IRA)": sec beret, balaclava, black gloves, red tie, black suit, laceup shoes — no ID/belt/backpack overrides, `voidcrew/modules/outfits/misc.dm:1-9`). Door access is a non-issue: player ships strip all door `req_access` via `clear_door_access()` (`voidcrew/modules/overmap/code/modules/overmap/ship.dm:591-605`), so the stock tg airlock types used below are cosmetic.
- **Docking port:** `/obj/docking_port/mobile/voidcrew/resistance` with `port_direction = 8` (west), `preferred_direction = 4` (east) (`irish.dm:25-28`); the physical port object sits at (8,1) on the *south* edge blast-door row (see §2/§3 — apparent direction-vs-geometry mismatch, worth verifying if this hull is regenerated; voidcrew's overmap code does not consume `port_direction` directly).
- **NPC ship usage:** none. No reference to this template or "irish" anywhere under `voidcrew/modules/npc_ships/`; the only reference to the template path is its own file. Player-purchasable hull only.
- **Role vs layout:** a paramilitary gimmick hull that is nonetheless a complete combat-workshop ship: a bomb lab (ordnance + chemical ordnance + burn chamber), a sniper/molotov armory on the bridge, and a mining-equipped cargo bay to feed it. The "safehouse" theme is carried by loot, not mechanics: balaclavas/camo rack (16,11), 4 molotovs + beer (16,10), and a punching bag explicitly named "Margaret Thatcher" (18,7).

## 2. Systems inventory

All counts verified by programmatic expansion of the TGM grid (19×17 = 323 tiles; 261 hull tiles, 62 `/turf/template_noop`).

- **Mobile docking port:** 1 × `/obj/docking_port/mobile/voidcrew/resistance` @ (8,1), stacked on a cargo blast-door tile.
- **Cryopod (spawn):** 1 × `/obj/machinery/cryopod` @ (15,13) in the *ordnance* area, with `/obj/machinery/computer/cryopod` (cryo oversight) on the same tile. This is the ship's only spawn point for 6 job slots; join code picks from `shuttle.spawn_points` (`voidcrew/edits/mobs/new_player.dm:142`), so serial spawns from one pod work mechanically.
- **Helm / consoles:** 1 × `/obj/machinery/computer/helm` @ (18,9); 1 × `/obj/machinery/computer/crew` @ (18,8); holopad @ (17,9); intercom @ (18,11) — all bridge.
- **Engines:** 5 × `/obj/machinery/power/shuttle_engine/ship/electric` (ion thrusters) @ (1,7)–(1,11), `dir = 4`, each on plating with a cable. They form a sealed 1-wide bank on the west map edge behind the SMES/window row at x=2 (see anti-patterns, §6).
- **Power chain:** 2 × `/obj/machinery/power/port_gen/pacman` @ (6,7), (5,6); fuel: 60 plasma sheets (2 × `/obj/item/stack/sheet/mineral/plasma/thirty`) @ (5,7); 4 × `/obj/machinery/power/smes/engineering` @ (2,7), (2,9), (2,11), (6,8); 4 × `/obj/machinery/power/terminal` @ (3,7), (3,9), (3,11) (`dir=8`), (5,8) (`dir=4`); 6 × APCs, one per ship area — maintenance (3,12)W, storage (9,11)N, ordnance (10,13)S, cargo (10,5)E, chemistry (13,5)N, bridge (17,7)S.
- **Atmospherics:** distro source is a single `/obj/machinery/atmospherics/components/tank/air` @ (6,11) → `/obj/machinery/atmospherics/pipe/layer_manifold/supply` @ (6,10) → hidden layer-4 manifolds. 5 × `vent_pump/on/layer4` @ (11,14) ordnance, (13,11) storage, (12,4) chemistry, (9,5) cargo, (17,10) bridge. 5 × `vent_scrubber/on/layer2` @ (14,16) ordnance, (11,7) storage, (13,5) chemistry, (8,3) cargo, (17,8) bridge. 5 × `/obj/machinery/airalarm` @ (11,13), (8,11), (12,4), (9,5), (17,11) — same five rooms. **Maintenance has no vent, no scrubber, no air alarm** (APC only); the scrubbers loop runs through it in walls/pipes and terminates in 1 × `outlet_injector/on/layer2` @ (5,2) dumping waste gas to space from an isolated exterior tile.
- **Portable atmos:** 6 × oxygen canisters @ (3,4)–(4,6); 4 × plasma canisters @ (3,13)–(4,14); 2 × portable pumps @ (10,16), (11,16); freezer (12,16) + heater (13,16); tank dispenser (15,14); 3 × fueltanks @ (11,13), (5,4), (5,5).
- **External airlocks / exits:** no conventional external airlock. The crew exit is a 4-wide poddoor row: 4 × `/obj/machinery/door/poddoor` `id = "irishdoors"` ("Cargo Bay Blast Door") @ (7,1), (8,1), (9,1), (10,1), each stacked with `/obj/structure/fans/tiny` (walk-through, atmos-blocking); button `id = "irishdoors"` ("Cargo Bay Shutters") @ (10,3). A 5th poddoor `id = "irishvent"` ("Ordnance Vent") @ (6,16) is the burn-chamber exhaust to space; its button + the ignition button (`id = "toxins"`) share tile (10,16), driving `igniter id = "toxins"` @ (7,16). (5th fan of 5 total is on the incinerator airlock tile (9,15).)
- **Interior doors:** maintenance hatch (7,9), mining/glass (8,6), research (12,12), medical (12,6), command/glass (15,9), research/glass/incinerator + tiny fan (9,15). One door per room boundary, all onto storage (see §3).
- **EVA / emergency gear:** 5 suit storage units — 3 × `/obj/machinery/suit_storage_unit/mining/eva` (mining MODsuits) @ (7,3), (7,5), (10,3) in cargo by the exit; 1 × `/suit_storage_unit/engine` (engineering MOD) @ (5,14); 1 × `/suit_storage_unit/rd` (research MOD) @ (13,13). 2 × full engi toolbelts (12,10), mechanical toolbox (15,16), autolathe + 50 iron + 50 glass (10,4), ore redemption machine (10,6), mining rack (7,4): 3 ore bags, 3 silver pickaxes, 3 lesser adv. mining scanners, 2 extraction packs.
- **Defenses / armament:** no turrets, shields, or mounted ship weapons. Crew-scale armament only: 2 × sniper rifles (18,10) with 2 lethal + 4 soporific magazines (18,11); 2 suppressors (17,11); 4 molotovs (16,10). Bomb lab stock: 2 empty syndicate bombs + 4 C4 (14,3); 3 pyro + 3 cryo grenades (14,5); 5 large chem grenades + cable coil + screwdriver (14,4); assembly racks with 4× igniters (9,10), 4× prox sensors (13,10), 4× timers (13,8), 4× infrared (10,10), 4× voice analyzers (12,8), 8× signalers (9,8)+(10,8); 3 TTVs + 2 pipe dispensers (15,16); chem dispenser (13,2), ChemMaster (12,2), chem heater (14,2), 6 large beakers (12,3); doppler array (10,13).
- **Missing essentials:** none structurally — port, cryopod, helm, engines, generator, SMES, APCs, distro, vents, scrubbers, alarms, exit, EVA gear all present. Soft gaps: no medbay/medical supplies, no beds/dorms, no hygiene, one comfy chair (13,3) for 6 crew.

## 3. Layout structure

19×17 map; orientation: x→east, y→north. Floor-tile counts are exact open-turf tiles per area (window tiles on plating included).

| Room | Area (`/area/shuttle/voidcrew/resistance/...`) | Bounds | Floor tiles |
|---|---|---|---|
| Aft Maintenance | `/maintenance` | x1–7, y2–15 (west third, L-shaped) | 50 |
| Ordnance | `/ordnance` | x6–15, y13–17 (north block) | 41 |
| Ordnance Storage | `/ordnance/storage` | x8–14, y7–11 (center) | 35 |
| Cargo Bay | `/cargo` | x6–11, y1–6 (south-center) | 22 |
| Bridge | `/bridge` | x15–19, y6–12 (east) | 21 |
| Chemical Ordnance | `/ordnance/chemistry` | x12–15, y1–6 (south-east) | 20 |

- **Burn chamber (sub-zone of Ordnance):** interior x7–8, y13–16 — 9 `/turf/open/floor/engine` tiles total including the vent poddoor (6,16) and igniter (7,16) tiles; entered via incinerator airlock (9,15); walls otherwise complete.
- **Topology:** pure hub-and-spoke, zero corridor tiles. Ordnance Storage (x8–14, y7–11) is the sole hub; every other room touches it by exactly one airlock: bridge ←(15,9)→, ordnance ←(12,12)→, cargo ←(8,6)→, chemistry ←(12,6)→, maintenance ←(7,9)→. Any room to any room is ≤2 door hops.
- **Entry points:** the south blast-door row (x7–10, y=1) is the only crew exit and contains the docking port (8,1); burn-chamber vent (6,16) and waste injector (5,2) are atmos-only hull openings.
- **Internal flow:** spawn at cryopod (15,13, ordnance) → south through research airlock (12,12) → storage hub → bridge east via (15,9), cargo/mining south via (8,6), out through the blast doors. Power/atmos work happens in the maintenance crescent (west), reachable only via the hatch (7,9).
- **Adjacency choices:** cryopod placed in the ordnance lab beside the food crate (15,15) and tank dispenser (15,14) rather than on the bridge; armory racks line the bridge north wall (y=10–11); EVA suits sit in cargo within 2 tiles of the exit; chemistry (bomb chems) is two door-hops from the ordnance assembly benches via the storage x=12 column — deliberately not directly connected.

## 4. Visual language

- **Floor palette:** `/turf/open/floor/iron` (109 tiles) for all habitable rooms; `/turf/open/floor/plating` (71) for maintenance, under every full window, under all poddoors, and the engine bank; `/turf/open/floor/engine` (9) exclusively in the burn chamber. Walls are uniformly plain `/turf/closed/wall` (72) — not a single reinforced wall on the hull.
- **Windows:** 20 × full reinforced window spawners marking the hull silhouette: ordnance north face (x12–15, y17), bridge east face (x19, y7–11), chemistry south (x12–14, y1) and east (x15, y2–5) faces, storage north face (13–14, 12), and the engine-bank/SMES strip (x2, y7–11). 15 × directional reinforced window spawners, mostly corner windows on the storage assembly racks (x9–13, y8/10) and the SMES row (x2).
- **Decals/trim:** **zero turf decals** (stats: 0.00 per 10 tiles) — no trimlines, corner tiles, or warning stripes anywhere, not even at the blast doors or burn chamber. The single floor ornament is a bare `/obj/structure/plaque/static_plaque` (16,9), which floor-mounts itself.
- **Lighting:** 13 × small lights only (0.69/10 tiles), one per room plus machine-adjacent spots (chem dispenser (13,2), SMES hall (3,10), cargo workbench (10,4)); no light switches, no full-size tubes.
- **Clutter/greebles:** 5.93 clutter items per 10 tiles, dominated by functional rack stacks — the 4×-stacked bomb assemblies are the room's texture. Pixel-nudged atoms are rare (0.58/10): the food-crate beans/water bottles (15,15) and wall-mounted intercom/buttons. Overall density 2.16 objects per floor tile.
- **Identity:** utilitarian "hidden arms cache" — bare iron, plating, and plain walls, with the theme carried entirely by loot (balaclavas, camo, molotovs, beer, the Thatcher punching bag). It reads as a workshop, not a home; that austerity plus the windowed hull silhouette is the hull's visual signature.

## 5. Modularization assessment

The hull is small (189 floor tiles) but fully featured, and its hub-and-spoke plan gives it unusually clean seams — every candidate room already hangs off the storage hub by a single airlock. It merits conversion. Proposed slots:

1. **Ordnance Lab — x6–15, y13–17 (10×5).** Current content: TTV/bomb lab + burn chamber + cryopod corner. Door anchor (12,12). Variants: bomb lab (current), empty workshop, medbay, armory. Note: the west-edge exhaust poddoor (6,16) is a hull-edge feature inside this slot — variants inherit or blank it.
2. **Chemical Ordnance — x12–15, y1–6 (4×6).** Current: chem lab. Door anchor (12,6). Variants: chem lab (current), kitchen/bar (fits the beer-and-beans provisioning theme), hydroponics, brig.
3. **Cargo/Mining Bay — x6–11, y2–6 (6×5), with the y=1 docking spine kept permanent.** Current: mining bay + autolathe + ore redemption + EVA suits. Door anchor (8,6). Variants: mining bay (current), hangar/MechBay, market/trade stall, engineering bay. The docking port (8,1), blast-door row (7–10,1), fans and shutter button (10,3) must stay permanent hull — they are the ship's only exit.
4. **(Optional) Bridge armory wall — not a room slot.** The rack row at y=10–11, x16–18 is furniture-level content; better handled as a loot theme than a module.

**Must stay permanent hull:** the storage hub (x8–14, y7–11) — every module door lands on it; the bridge (x15–19, y6–12) with helm (18,9) and crew console (18,8); the maintenance power crescent (x1–7, y2–15) holding all 5 engines, 4 SMES, both PACMANs, terminals, and the air tank; the south docking spine (y=1, x6–11).

**Blockers to fix during conversion:**
- The **sole cryopod (15,13) sits inside slot 1** — it must move into permanent hull (bridge or hub) before ordnance can be swappable. This is the hull's single structural relocation.
- Each candidate room currently owns its APC/vent/scrubber/air alarm (e.g. ordnance: (10,13), (11,14), (14,16), (11,13)) — convenient: modules can carry their own area-scoped systems as the MAPPER_GUIDE pattern expects, with only the hub's pipe/cable spine needing permanent anchors.

If the hull were *not* converted, the ordnance block (x6–15, y13–17) is the piece most worth harvesting as a standalone "bomb lab" module for other ships: self-contained, single-door, with its own burn chamber, exhaust vent, and ignition controls already wired.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **Hub-and-spoke around a 7×5 storage hall with one airlock per room** — creates natural modular seams and ≤2-hop navigation without a single corridor tile (verified: all five spokes listed in §3).
- **Poddoor + tiny-fan stacking on the docking row** (x7–10, y1): a 4-wide walk-through exit that never depressurizes the bay, with the docking port centered on the row (8,1) and one shutter button (10,3). Clean, cheap, robust.
- **Burn chamber done right:** engine-floor turf, id-linked igniter (7,16) + ignition button and vent poddoor (6,16) + vent button co-located on one control tile (10,16), and an incinerator airlock with a tiny fan (9,15) so the lab doesn't vent when the chamber is opened.
- **One APC + air alarm + vent + scrubber per room, room-scoped** — exactly the systems boundary a module needs; storage/bridge/cargo/chemistry/ordnance each form a self-contained atmospheric unit.
- **Consumable redundancy:** air tank (6,11) backed by 6 O₂ canisters; 2 PACMANs + 60 plasma sheets; toolbelts + autolathe. A safehouse that can actually stay hidden.
- **EVA gear at the exit:** 3 mining MOD SSUs in cargo within 2 tiles of the blast doors.

**Anti-patterns / risks:**
- **Spawn-point vs crew mismatch:** 6 job slots, 1 cryopod — and the pod is in the ordnance lab (15,13), not near bridge or the exit. Mechanically tolerated (join picks from `spawn_points`, `new_player.dm:142`) but it serializes round-start spawns into the most hazardous room and currently blocks modularizing that room.
- **Sealed engine bank:** the x=1 thruster strip has no interior door — the SMES/full-window row at x=2 (dense) is the only boundary, so engine maintenance requires an EVA lap around the hull from the south blast doors. Electric engines rarely need hands-on service, but it's a maintenance dead end by design.
- **Maintenance atmos gap:** the largest room (50 floor tiles) has no vent, scrubber, or air alarm — pass-through pipes only — and its waste line ends at an outlet injector on an isolated exterior tile (5,2) fed by a pipe buried *inside* a wall (5,3) (lint-confirmed unreachable pocket). Unmaintainable without an RCD: a buried maintainable.
- **Furniture-locked tiles (lint true positives):** bridge rack row (16,11) and (18,11) are fully enclosed by walls/racks — contents are diagonal-click only; corner canisters (3,4), (4,4), (3,14), (4,14) are boxed in (still draggable from an adjacent tile, so cosmetic-severity). Don't template rack rows against walls without an access tile.
- **Zero-decal, sparse-light aesthetic:** no warning stripes at the blast doors, burn chamber, or engine edge; 13 small lights total. Fine for this gimmick hull, but the module style baseline should not inherit it — hazard edging is cheap legibility.
- **Bare exterior wall run** (x=16, y12–17): six plain wall tiles on the ordnance east face, no windows or greebles (lint cosmetic flag; matches the hull's austerity but reads unfinished from outside).
- **Legacy id hygiene is acceptable here:** `irishdoors`, `irishvent`, `toxins` are map-unique poddoor/button/igniter ids (poddoor ids are scoped to the map), but note `toxins` reuses tg's generic toxins-lab convention — rename to a hull-prefixed id if this chamber is extracted into a shared module to avoid collisions.
- **Theme content embedded in systems rooms:** the "Margaret Thatcher" punching bag (18,7) and plaque (16,9) live on the bridge; strip or theme-gate such items before reusing the bridge as a generic command module.

## Vibe read (render pass)

Render: `ship_irish-1.png` + heuristic lit overlay (`ship_irish-1-lit.png`, no wall occlusion).

**Room-by-room mood**
- **Maintenance crescent (west) — smuggler's bilge.** Dark plating with exposed yellow cable and red pipe runs; the only color story is canister block-stacking — orange plasma quartet up top (3-4,13-14), blue O2 rank below (3-4,4-6), blue SMES faces at x=2. It reads greasy, improvised, back-of-house — the "hidden" half of the safehouse.
- **Ordnance Storage hub (center) — quartermaster's showroom.** Two symmetric rack rows (y8, y10) with glass corner windows casing the 4x-stacked bomb components read as a tidy arms catalog. Its neatness against the grungy west side is the ship's central visual tension: militia discipline over squat conditions.
- **Ordnance lab (north) — clinical, with a black punchline.** Grey iron and blue-white machines (freezer/heater, pumps, dispenser) feel lab-sterile until the eye hits the matte-black engine-floor burn chamber in the northwest corner — the one non-grey floor on the ship, and it's for fire.
- **Bridge (east) — clubhouse, not command.** Sniper racks along the north wall, the plaque (16,9) and the Thatcher punching bag (18,7) make it a den with a helm in it; the bare east wall run behind reads unfinished from outside, exactly as the lint flagged.
- **Chemistry (southeast) — the one domestic pocket.** Comfy chair (13,3) beside the chem line; with the beer/beans provisioning nearby it's the closest thing to a living room on a hull with no dorms.
- **Cargo (south) — staging lane.** Tan mining SSUs and the autolathe face the hazard-chevroned blast-door row (7-10,1); pure mudroom energy — gear up, walk out.

**Light** — the lit overlay confirms the study's sparse-light read: workbench pools with genuinely murky room edges, the bridge east face and ordnance northeast corner falling off into gloom, maintenance lit only around the SMES hall. The dimness is load-bearing for the safehouse fantasy — low-key lighting as concealment.

**Camera moments**
1. Standing in the hub at ~(11,9), sighting down either rack row: symmetric glass-cased component stacks receding both ways — the arms-cache money shot.
2. The burn-chamber doorway (9,15): black engine floor, igniter at (7,16), and the exhaust poddoor (6,16) framing raw space beyond.

**Contradictions with the study** — none of substance. "Workshop, not a home" verifies, with the footnote that chemistry's chair-and-beer corner is a deliberate homey pocket, not an accident; the bottom-row hazard chevrons are the poddoor sprites themselves, so the "zero decals" claim stands.

**Rules for native-feeling modules**
1. Bare iron + plain walls, zero turf decals: no warning stripes, no colored trim. Theme is carried by loot on racks, never by turfs.
2. Dim by default — one small light per room, placed over the workbench, and let the edges go dark; a tube-lit module will glow like a searchlight here.
3. Hang the room off the storage hub with exactly one airlock, carry your own APC/vent/scrubber/alarm, display stock behind rack + directional-window corners — and leave one access tile so racks are never wall-locked.

# Ship Study — Libertatia-class Hauler (ship_libertatia.dmm)

Source files: `_maps/voidcrew/ships/ship_libertatia.dmm` (18×25 grid, 450 tiles, expanded programmatically), template `voidcrew/mapping/shuttles/libertatia.dm`. All coordinates are BYOND (x right, y up, origin 1,1 bottom-left). Of the 450 tiles, 177 are `/area/template_noop` (outside the hull), leaving **273 ship tiles: 162 open floor, 111 wall** (matches lint stats).

## 1. Identity & role

- **Class**: "Libertatia-class Hauler" (`/datum/map_template/shuttle/voidcrew/libertatia`, `voidcrew/mapping/shuttles/libertatia.dm:1`), short name "Libertatia-Class". Libertatia is the legendary pirate colony — this is voidcrew's pirate-themed mid-size hauler.
- **Unlock cost**: `part_requirements = list(PART_CLASS_TRADE = 2)` (libertatia.dm:5) — costs 2 trade-class ship parts (`PART_CLASS_TRADE = "trade"`, `code/modules/ship_purchase/ship_economy_database.dm:23`).
- **Crew complement: 10 slots** (libertatia.dm:7-45), all with `/datum/outfit/job/*/pirate` outfits:
  - Captain ×1 (officer), First Mate ×1 (HoP outfit), Buccanner [sic — typo for "Buccaneer" in the template] ×2 (security), Motorman ×1 (engineer), Ship's Doctor ×1 (medical), Deckhand ×4 (assistant).
- **Role served by layout**: a symmetric pirate freighter. South face is a 4-wide shuttered cargo dock (y1, x8-11) opening into a cargo bay with ore redemption + autolathe for the Deckhands; the waist (y15-21) is a full-width armory/gundeck with hardsuits, shotguns and two mass-driver loot launchers; a needle bridge sits on the north tip. The layout says "haul cargo, board others, shoot back".
- **NPC ship**: not doubled as an NPC ship — no reference to `libertatia` under `voidcrew/modules/npc_ships/` or elsewhere outside the template and map.
- **Spawning**: crew spawn from cryopods (`voidcrew/edits/mobs/new_player.dm:142` picks from `docking_port.spawn_points`, populated by `/obj/machinery/cryopod/connect_to_shuttle` in `voidcrew/modules/cryo/machine.dm:18-21`). Note the map still contains 10 legacy `/obj/effect/landmark/start/*` markers (see §6).

## 2. Systems inventory

**Mobile docking port** — 1× `/obj/docking_port/mobile/voidcrew/libertatia` at **(9,1)**, on the south dock shutters row; `port_direction = 2` (south), `preferred_direction = 4` (libertatia.dm:49-53). The dock mouth is 4 shutter tiles (8-11,1), each stacked with `/obj/structure/fans/tiny` — the ship's primary airlock.

**Cryopods (spawn points)** — **1×** `/obj/machinery/cryopod` at **(11,10)** in the dormitory, with the `/obj/machinery/computer/cryopod` stacked on the same tile. One pod for 10 job slots — flagged in §6.

**Helm/ship consoles** — 1× `/obj/machinery/computer/helm` at **(10,24)** (bridge); 1× `/obj/machinery/modular_computer/console/preset/id` at **(9,24)**. That's the entire computer set — no cargo/crew-monitoring consoles.

**Engines** — 4× `/obj/machinery/power/shuttle_engine/ship/electric`: **(2,1), (3,1)** port and **(16,1), (17,1)** starboard, i.e. paired at the aft corners flanking the dock.

**Power chain** — generation is 2× `/obj/machinery/power/port_gen/pacman/pre_loaded` at **(2,7)** and **(17,7)** (one per wing). Storage: **6× `/obj/machinery/power/smes/engineering`** — (2,2),(3,2),(16,2),(17,2) behind windoor+directional-window kiosks, plus (2,5),(17,5). 6× `/obj/machinery/power/terminal` under/near SMES ((2,3),(3,3),(16,3),(17,3),(2,6),(17,6)). **6× APCs** (`/obj/machinery/power/apc/auto_name/directional/*`): port maint (3,6), starboard maint (16,6), lounge (7,8), med nook (8,10), armory corridor (11,19), bridge (10,21). 64 `/obj/structure/cable` pieces. No SMES-to-engine hardwiring issues expected — electric engines draw from the grid the pacmans feed.

**Atmospherics** — 80 pipe segments of smart manifold4w supply (layer4) + scrubbers (layer2) running a central spine; **8 vent pumps** ((2,3),(16,3),(11,4),(11,12),(10,17),(9,21) `/on/layer4`; (6,14) `/siphon` for the EVA chamber; (7,14) plain `/layer2`), **6 scrubbers** `/on/layer2` ((3,3),(17,3),(8,4),(10,12),(8,19),(10,21)), **2 air tanks** `/obj/machinery/atmospherics/components/tank/air` at (3,7),(16,7) feeding the distro via `/binary/pump/on` at (3,6),(16,6). **6 air alarms** (`/obj/machinery/airalarm/directional/*`): bridge (9,21), armory (8,16), dorm (12,12), lounge (12,8), port maint (3,4), starboard maint (16,4). Plus 1 passive vent at (15,19) and 1 oxygen tank dispenser at (12,3). Coverage is genuinely per-room (lint agrees: every ≥4-tile room except the two 4-tile window pockets has vent+scrubber).

**External airlocks & fans** — main dock: 4× `poddoor/shutters` + `fans/tiny` at (8-11,1). EVA airlock: cyclelinked pair of `/obj/machinery/door/airlock/hatch` at **(5,14)** (outer) and **(8,14)** (inner) with `/obj/effect/mapping_helpers/airlock/cyclelink_helper`, chamber at (6-7,14) holding the siphon vent — **no tiny fans here**, so cycling relies on the siphon to reclaim air. Cargo launchers: `poddoor` + `fans/tiny` at **(6,20)** and **(13,20)** behind `/obj/machinery/mass_driver` at (6,19),(13,19) with deathsposal warning signs, fired by 4 `/obj/machinery/button/massdriver` ((7,19),(12,19), and 2× on the bridge table at (10,22)).

**EVA/emergency gear** — 3× `/obj/machinery/suit_storage_unit/security` (hardsuits) at (8,16),(8,17),(8,18); 2 extinguisher cabinets ((8,19),(12,8)); 2 fire alarms ((11,16),(12,10)); 7 firedoors; defibrillator mount (7,10); wallmed vendor (7,12); fireaxe cabinet (10,19).

**Defenses** — small arms only, no turrets/ship weapons: guncase with 3× double-barrel shotguns at (11,16), mini e-gun (10,21), .38 revolver + sabre belt (10,22), 3 hunting knives (11,18), sec vending machine (10,16), plus a mapped `/mob/living/simple_animal/bot/secbot/genesky` in a critter crate at (9,3). Real defense is the shutter system: 17 `poddoor/shutters` id `"pirateshutters"` sealing every hull window and the dock, toggled by 2 door buttons at (9,23).

**Missing/weak essentials** — only one cryopod for 10 slots; no chemistry/sleeper for the Doctor; no MULEbot despite 3 navbeacons ((9,14),(7,5),(12,5)); no external-airlock fans except at the dock.

## 3. Layout structure

The hull is a north-pointing dart: twin aft engine pods, a wide waist, and a 4-wide bridge needle. Area claims (from the dmm):

| Zone | Area path | Bounds | Tiles | Function |
|---|---|---|---|---|
| Bridge | `.../libertatia/bridge` | x8-11, y20-25 | 24 (≈9 walkable) | Helm, ID console, captain's table/loot |
| Armory / gundeck | `.../libertatia/armory` | x2-17, y15-21 | 64 | Waist corridor, hardsuit/gun room, mass-driver pods |
| Crew lounge | `.../libertatia/crew_lounge` | x5-13, y10-15 | 45 | Mess, dorm (cryopod), med nook, bath |
| Cargo bay | `.../libertatia/cargo_bay` | x6-13, y1-9 | 64 | Dock, ORM, autolathe, storage |
| Port maintenance | `.../maintenance/port` | x1-6, y1-9 | 38 | Port engine/SMES/pacman/atmos pod |
| Starboard maintenance | `.../maintenance/starboard` | x13-18, y1-9 | 38 | Mirror of port |

**Corridor topology**: a straight 1-wide north-south spine on **x9** (catwalk floor y10-17) linking dock → cargo (grunge airlock (9,9)) → lounge → armory (grunge airlock (9,15)) → bridge (grunge airlock (9,20)). Every compartment hangs off this spine; lateral movement happens in the cargo bay (y2-8, x7-12), the armory waist corridor (y19, x6-13), and the maintenance wings.

**Adjacency choices**: engineering is pushed to the extreme aft corners (engines y1, SMES y2, terminals y3, pacman/atmos y6-7) in mirrored pods separated from cargo by maintenance hatches ((6,5),(13,5)); wings are also split mid-way by internal hatches ((4,5),(15,5)). The med nook (x6-8, y10-12) borrows window walls ((8,10),(8,12)) instead of solid walls to feel bigger. The bathroom (toilet (11,14), shower (12,14), sink (12,13)) is windowed off at (11-12,14). Mass-driver pods cap both ends of the armory waist.

**Entry points**: south dock shutters (8-11,1); port EVA hatch (5,14); two launch poddoors (6,20),(13,20); plus shutter-sealed hull windows at (6,11),(13,11),(13,13),(5,19),(14,19) that can be opened as emergency exits. Internal flow is entirely door/button-controlled from the bridge ("pirateshutters").

## 4. Visual language

- **Walls**: exclusively `/turf/closed/wall/mineral/plastitanium` (70) + `/nodiagonal` (41) — the dark blue-grey "spaceship" wall, no reinforced-wall variety.
- **Floors per zone**: bridge/crew areas use `/turf/open/floor/pod/light` (48, the pale pod floor) with `/pod/dark` accents (5); armory and cargo use `/turf/open/floor/mineral/plastitanium` (33); maintenance and dock mouth use bare `/turf/open/floor/plating` (45); catwalk grating (7) marks the x9 spine; `/turf/open/floor/engine/hull` + `/reinforced` (8+6) pave the mass-driver pods; grimy iron (6) and 4 stair tiles ((10-12,7-8)) dress the lounge.
- **Windows**: hull glazing is one repeated stack — `/obj/effect/spawner/structure/window/reinforced/plasma/plastitanium` + `poddoor/shutters` ("Blast Shutters") — 13 tiles (the 12 flagged in stats plus (13,13)); SMES sit behind directional reinforced windows + windoors.
- **Decals/trim**: 118 decal atoms over 162 floors (7.28/10, per stats) — heavy dust (58 `dirt/dust`), `turf_decal/stripes` warning borders around the dock and launcher pods, `box` decals marking console/storage tiles, `bot` decals in cargo. This is a deliberately grimy, lived-in pirate hull.
- **Lighting**: sparse fixtures — 14 `/obj/machinery/light/small` (0.86/10 tiles) — supplemented by 4 shuttle status displays ((10,21),(10,16),(10,14),(10,8)) and lit signage; the waist and needle rely on window light. Distinctive.
- **Clutter**: 6.05 items/10 tiles with 3.89 pixel-nudged/10 — cigarettes, cards and sailor uniforms strewn in the dorm (10-12,11-13), a beer-and-beans ration pile (10,5), radios-by-the-crate at (10,4) (10 loose hand radios), contraband posters in maintenance. Signs are functional: 8 total, mostly vacuum/deathsposal warnings at the launcher pods and EVA chamber, plus "ALL ACCESS"-style door labels.
- **Identity**: perfect bilateral symmetry, hazard-striped dock and gunports, shuttered window nose — it reads as a rusty pirate barge with a battleship waist. The rendered minimap (`data/minimaps/ship_libertatia-1.png`) confirms the dart silhouette with gray grating gunport "wings".

## 5. Modularization assessment

The hull merits conversion: it has six cleanly-bounded, functionally separable zones and a strong permanent core. Total interior is small (162 floors), so slots should be few and large. Proposed slots (bounds are the current area claims):

1. **Port engineering pod** — x1-6, y1-9 (6×9 envelope, 38 area tiles, ≈16 walkable). Variants: current pacman/SMES engineering; TEG or turbine setup; smuggler's hidden hold; extra fuel/ammo storage. Must keep the 2 engine tiles at y1 as part of the module contract (engines are inside this zone).
2. **Starboard engineering pod** — x13-18, y1-9 (mirror of slot 1). Same variant family; the existing mirror symmetry means one module DMM + a mirrored variant covers both.
3. **Cargo bay** — x6-13, y1-9 (8×9, 64 tiles). Contains the docking port (9,1) and dock shutters, so the slot contract must fix the south dock row (x7-12, y1-2) as a connector. Variants: current mining-cargo (ORM/autolathe); hydroponics galley; brig/prisoner hold; mech/vehicle bay.
4. **Crew deck** — x5-13, y10-15 (9×6, 45 tiles). Variants: current dorm+med+bath; medbay-forward (sleeper/chemistry for the Doctor); bar/casino lounge; extra cryopod bank (fixes the 1-pod problem as a theme choice).
5. **Armory waist (optional)** — x6-13, y15-19 core (8×5; the full 64-tile area including gunports is structural). Variants: current gundeck; brig+armory mix; boarding-pod bay.

**Must stay permanent hull**: the bridge needle (x8-11, y20-25) with helm, ID console and "pirateshutters" button logic; the x9 door spine with its three grunge airlocks ((9,9),(9,15),(9,20)) since it stitches the slots together; the dock row (x7-12, y1) with the mobile docking port; the mass-driver pods (x2-6/x14-17, y19-20) which carry the hull silhouette; and the sole cryopod (11,10) unless a crew-deck variant replaces it. Reference pattern: `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md` and `_maps/voidcrew/ships/ship_scarab_a.dmm` (4 `modular_map_root` markers).

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **One-button lockdown**: all 13 hull window+shutter stacks and the dock share id `"pirateshutters"` toggled from the bridge (buttons at (9,23)) — simple, robust, very pirate. Modular slots should expose a shutter id convention like this.
- **Mirrored redundant engineering**: two independent pacman+SMES+APC+atmos pods ((2-3,y1-7) vs (16-17,y1-7)) mean a single breach can't kill the ship; 6 SMES on a 162-floor hull is generous but failure-proof.
- **Mass-driver loot launchers** ((6,19),(13,19)) with poddoor+fan stacks, warning signs, and duplicate fire buttons on the bridge (10,22) and in the waist ((7,19),(12,19)) — a signature cargo-handling feature worth templating as a module gadget.
- **Cyclelinked EVA hatch pair** ((5,14)/(8,14)) with a siphon vent (6,14) in the chamber — cheap airlock without fans.
- **Central service spine**: atmos manifolds, cables and the catwalk all share the x9 column — trivially extensible when slots are added above/below.
- **Navbeacons pre-placed** ((9,14),(7,5),(12,5)) for future delivery bots.

**Avoid:**
- **One cryopod for 10 job slots** ((11,10)). Voidcrew spawns pick randomly from `spawn_points` and the join menu rejects players when a ship has none (`ship_join_menu.dm:41`), so one pod is both a join bottleneck and a single point of failure. Match pods to at least half the slot count.
- **10 vestigial `/obj/effect/landmark/start/*`** (captain (10,23), HoP (10,21), 2× security (8,19),(11,19), doctor (8,11), engineer (8,5), 4× assistant) — inert under voidcrew spawning and exactly equal to the slot count, i.e. copied from a station-era map. They mislead tooling and readers (this repo-wide habit also appears in 10 other ship maps, worst is ship_osprey with 17).
- **Floating wall-mounts** (verified against `MAPPING_DIRECTIONAL_HELPERS`, `code/__DEFINES/directional.dm:32` — dir points at the wall): extinguisher (8,19) dir S with open floor S; extinguisher (12,8) dir S with floor S; firealarm (11,16) dir N with floor N; firealarm (12,10) dir W with floor W. Cosmetic but systematic — the mapper consistently picked the wrong helper direction in the lounge/armory.
- **Dense-object stacking**: cryopod computer shares the cryopod's dense tile (11,10) — works, but blocks the pod's front and confuses reachability linters.
- **Lint false positives to expect**: the 7 "door has no clear through-path" warnings ((8,24),(8,25),(9,25),(10,25),(11,22),(11,24),(11,25)) and the "unreachable pocket" at (8,24) are the bridge's window+shutter shell (floor turfs under full windows), not real doors/pockets; the 4 single-tile "pockets" ((2,6),(3,7),(16,7),(17,6)) are the SMES/pacman kiosks behind windoors and `broken_floor` tiles ((2,6),(17,4)) — all reachable in-game. Verify by eye before reporting.
- **Zone/function mismatch**: the `armory` area spans the entire 64-tile waist corridor (x2-17, y15-21), so one APC (11,19) and one air alarm (8,16) cover the ship's main hallway; fine electrically, but it defeats per-room power/fire control and will confuse module accounting — split corridor vs armory when modularizing.
- **Template typo**: job name "Buccanner" (libertatia.dm:22) — fix to "Buccaneer" when the template is next touched.

## Vibe read (render pass)

Render: `ship_libertatia-1.png` + heuristic lit overlay (`ship_libertatia-1-lit.png`, no wall occlusion).

**Room-by-room mood**
- **Bridge needle — conning tower, not command deck.** Pale pod floor boxed inside the shuttered window shell; from above it reads as a gun-slit periscope, cramped and defensive. The captain's loot table crammed beside the helm keeps it personal — a raider's crow's nest.
- **Armory waist — martial and proud.** The gundeck is the widest space aboard: SSU rank along the wall, guncase and sec vendor on the center line, and the two grating gunport wings running out to hazard-striped mass-driver pods. Warning signs and stripe borders make this the most decal-disciplined zone — the ship takes its weapons more seriously than its crew comforts.
- **Crew lounge / dorm — messy berth deck.** Strewn sailor uniforms, cards and cigarettes around the bunks, the cryopod wedged in a corner, stairs down to the mess: below-decks clutter that reads as ten crew in five beds' worth of space. The med nook is a curtain-of-windows afterthought with blood nearby — field-hospital energy, matching the study's "no sleeper for the Doctor" gap.
- **Cargo bay — working hold.** Bot-decal pads, mixed crates, the ORM/autolathe line, and the hazard-striped 4-wide dock mouth: honest freighter floor with the loose-radio and beer-and-beans piles as pirate provisioning color.
- **Engineering pods — mirrored machine crypts.** Identical port/starboard pods, cable-yellow and pipe-red against plating, white air tanks glowing in the gloom. The perfect mirroring is the render's strongest impression: the hull is disciplined even where it's dirty.

**Light** — the lit overlay is the moodiest of the fleet so far: the x9 spine and room cores hold small pools while the wings, needle flanks, and maintenance pods fall off into real darkness. Sparse small-fixture lighting plus dark walls gives genuine below-decks murk; this hull has intentional shadow, and it flatters the boarding-action fantasy.

**Camera moments**
1. From the dock mouth (~9,2) looking north: the catwalk spine running door-after-door the full length of the keel to the bridge needle — one straight 20-tile sightline that explains the whole ship.
2. Standing at a mass-driver pod (6,19) or (13,19): hazard stripes converging on a poddoor to open space, deathsposal signage, fire button at hand — the broadside station.

**Contradictions with the study** — one tonal correction: "rusty pirate barge" undersells the render. The dark plastitanium hull, bilateral symmetry, and stripe-bordered gunports read as a disciplined little warship first; the piracy is carried by clutter (uniforms, contraband, loot table), not by the palette. The study's dart-silhouette and grimy-lived-in claims verify.

**Rules for native-feeling modules**
1. Dark shell, coded floors: plastitanium walls always; pale pod floor only for living space, dark plastitanium for fighting/working space, bare plating for service. Bright white station tile is an instant tell.
2. Symmetry is sacred — anything placed off the x9-10 centerline must mirror to the other wing, or sit on the centerline. An asymmetric module breaks the dart.
3. Keep the murk and the shutter discipline: small fixtures only, let corners go dark, and every new hull window is plasma glass + blast shutter on a namespaced "pirateshutters"-style id so the one-button lockdown still closes the whole skin.

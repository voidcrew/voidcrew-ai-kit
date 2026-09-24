# Ship Study — Kilo-class Mining Ship (ship_kilo.dmm)

All coordinates are BYOND tile coordinates (x right, y up, origin 1,1 bottom-left), verified against `_maps/voidcrew/ships/ship_kilo.dmm` (24×13 grid) and `voidcrew/mapping/shuttles/kilo.dm`. Density figures from the provided stats file; lint heuristics were verified against the source before being reported.

## Identity & role

- **Class/name:** `/datum/map_template/shuttle/voidcrew/kilo` — "Kilo-class Mining Ship" (`short_name = "Kilo-Class"`), `suffix = "kilo"` (`voidcrew/mapping/shuttles/kilo.dm:1-4`).
- **Unlock cost:** `part_requirements = list(PART_CLASS_TRADE = 3)` — 3 Trade-class ship parts, same tier as Meta/Luxembourg (kilo.dm:5).
- **Role:** asteroid-mining barge with a side of freight. In-hull branding is "NTMS-037" (airlock names, GPS tag at (3,6), turret panel at (7,4)). Flavor is deliberately western/frontier: Captain/Foreman/Engineer/Miner outfits are the `/western` variants, and dorm lockers hold 6 cowboy hats, 3 pairs each of cowboy/work boots (14,3), (15,3), (19,5).
- **Crew complement (9 slots, kilo.dm:7-45):** Captain ×1 (officer), Foreman ×1, Ship's Doctor ×2, Ship's Engineer ×1, Asteroid Miner ×2, Deckhand ×2.
- **Docking port:** `/obj/docking_port/mobile/voidcrew/kilo` — `port_direction = 8`, `preferred_direction = 4`, `area_type = /area/shuttle/voidcrew/kilo` (kilo.dm:49-53). Placed at (11,13) with `dir = 2`, embedded in the north freight airlock.
- **NPC ship doubling:** No. No reference to kilo anywhere under `voidcrew/modules/npc_ships/` (grep over code/ returns nothing).
- **Layout serving the role:** west third is a mining dock with its own cyclelinked EVA airlock, suit storage, autolathe and ore crates; north-center cargo bay has a conveyor loading ramp under the docking port; bridge sits behind a shuttered window arc; engineering/engine column runs the full east edge. The mining workflow (suit up → airlock → ore boxes → autolathe) is short and self-contained.

## Systems inventory

**Command/control**
- 1 × `/obj/machinery/computer/helm` at (3,4) in the bridge — the only helm console.
- 1 × `/obj/docking_port/mobile/voidcrew/kilo` at (11,13).
- Bridge aux: security telescreen "NTMS-037 Monitor" (6,2, `network = list("ntms")`), turret control panel (7,4), holopad (6,5), intercom (6,6), recharger (6,6), status displays (6,5), (19,5), (11,3), (12,8).

**Spawn**
- 1 × `/obj/machinery/cryopod` at (14,6) in dorms, with `/obj/machinery/computer/cryopod` stacked on the same tile (`pixel_y = 32`). **One spawn point for 9 job slots** — see anti-patterns.
- Beds: 2 — (16,6) random bedsheet, (19,4) captain's bedsheet.

**Propulsion** (all on the east hull column x=24)
- 4 × `/obj/machinery/power/shuttle_engine/ship/electric` at (24,5), (24,6), (24,8), (24,9).
- 2 × `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` at (24,4), (24,10).
- Fuel chain: `/obj/machinery/atmospherics/components/tank/plasma` (21,4), binary pump "engine fuel pump" (21,5), 2 × `/shuttle/heater/tank` (23,4), (23,10), orange visible manifold pipe loop through engineering ((21,6)-(22,10) etc.). Both engine types are registered with the helm via `engine_list` (`voidcrew/modules/shuttle/helm/_helm.dm:461`).

**Power**
- Generation: 1 × `/obj/machinery/power/port_gen/pacman` anchored, with wrench, at (19,8). No other generator — the PACMAN is the sole source; charge buffer is the SMES bank.
- Storage: 5 SMES — 4 × `/obj/machinery/power/smes` in a dedicated airless bay at (23,5), (23,6), (23,8), (23,9), each fronted by a west-facing windoor, plus 1 × `/obj/machinery/power/smes/engineering` pre-charged to 1e6 at (19,10).
- Distribution: `/obj/structure/cable` on ~40 tiles spanning every room; 4 `/obj/machinery/power/terminal` in engineering ((19,9), (22,5), (22,6), (22,8)/(22,9)).
- APCs: 6 × `/obj/machinery/power/apc/auto_name`, exactly one per room — bridge (5,6)N, mining dock (4,11)W, cargo (10,10)W, engineering (17,8)S, cafe (9,2)W, dorms (15,4)N.

**Atmospherics**
- Pipes: ship-wide dual loop of `/pipe/smart/manifold4w/supply/hidden/layer4` + `/scrubbers/hidden/layer2` through mining dock, cargo, bridge, cafe, dorms; engineering uses `/manifold4w/orange/visible` for the fuel loop.
- Vents: 10 × `/vent_pump/on/layer4` — (2,9), (6,10), (11,12), (12,8), (20,8), (14,6), (16,6), (10,4), (15,3), (18,4).
- Scrubbers: 10 × `/vent_scrubber/on/layer2` — (2,10), (5,10), (12,9), (10,5), (5,4), (18,8), (14,6), (16,6), (15,3), (18,4).
- 1 × `/outlet_injector/on/layer2` on airless plating at (14,12) (cargo ramp vent).
- Sources: air tank (18,10), plasma tank (21,4), O2 canister + visible portables connector (17,10), huge portable scrubber (22,10).
- Air alarms: 6 × `/obj/machinery/airalarm` — (3,5) bridge, (7,8) mining dock, (9,8) cargo, (20,9) engineering, (10,2) cafe, (15,3) dorms.

**External airlocks** (2 sets, both cyclelinked; **no `/obj/structure/fans` anywhere on the hull**)
- West mining airlock: outer pair (1,9), (1,10) "NTMS-037 Mining Airlock", `id_tag = "ntms_exterior"`, `/airlock/locked` helpers; inner pair (3,9), (3,10); 2-tile vestibule (2,9)-(2,10); override button "NTMS-037 External Lock" at (2,11).
- North freight airlock: outer (11,13) "External Freight Airlock" + docking port, inner (11,11), vestibule (11,12), cyclelink dir 1.

**EVA/emergency gear**
- 2 × `/obj/machinery/suit_storage_unit/mining/eva` at (6,8), (6,11) beside the mining airlock.
- 1 × `/obj/machinery/suit_storage_unit/engine` at (20,7).
- 2 × `/obj/structure/closet/emcloset/anchored` (2,8), (2,11); internals crate with 2 O2 tanks + 2 breath masks (12,7); `/obj/structure/tank_dispenser/oxygen` (7,8); extinguisher cabinets (13,10), (4,11); 2 fire extinguishers' worth of cabinets; 7 fire alarms.

**Defenses**
- 4 × `/obj/machinery/porta_turret/centcom_shuttle/weak` "Old Mining Turret" embedded in hull wall turfs: (1,12), (1,7) west, (12,1) cafe south, (17,2) dorms south.
- Control: `/obj/machinery/turretid` at (7,4), `lethal = 1`, `locked = 0`, `req_access = null` — anyone can flip the ship's turrets to lethal.
- Small arms: 2 × mini e-gun in dorm lockers (14,3), (15,3); retro laser in captain's locker (19,5); kinetic accelerator in mining crate (12,9).

**Mining/cargo work**
- Autolathe (5,11); 2 × ore box (11,9), (14,10); mining crate with pickaxe/shovel/scanner/KA (12,9); materials table with 50 iron/glass/rods + high-cap cells (7,11), (7,7).
- **Ore redemption exists only as a loose circuitboard** on a rack at (9,8) — no machine.
- Loading ramp: 2 conveyor lanes at the north edge — "on ramp" `id = "NTMSLoad2"` (10,11), (10,13) and "off ramp" `id = "NTMSLoad"` (12,11), (12,13), plastic flaps at (10,12), (12,12), bay poddoors `id = "whiteship_port"` at (10,11), (10,13), (12,11), (12,13), button "Cargo Bay Control" (10,10). **No `/obj/machinery/conveyor_switch` exists on the map** — the belts have no controls.

**Service/other**
- Boozeomat (10,6), microwave (9,2), fridge w/ beer + food (11,2), reagent grinder (12,3), donkpocket table (10,2), washing machine (16,3), water tank + mop/bucket (17,8), shower (4,11) in the mining dock, cell charger (16,10), GPS "NTMS-037" (3,6), 2 × `/obj/item/areaeditor/shuttle` ((3,6), (22,7)).
- Livestock: 2 neutral `/mob/living/basic/migo` — "maurice" (5,10, damage-nerfed) and "timothy" (5,5).

**Flagged gaps:** only 1 cryopod for 9 slots; **zero medical equipment of any kind** (grep over the dmm finds no sleeper/stasis/defib/medical — nothing) despite 2 Ship's Doctor slots; no atmos fans; no conveyor switch; ore redemption board without machine.

## Layout structure

Room table (areas from kilo.dm:60-88; tile counts enumerated from the grid, including floor under doors/windows; ship total per stats file: 178 floor, 77 wall):

| Room | Function | Approx bounds | Tiles |
|---|---|---|---|
| Mining Dock | EVA/mining prep, west airlock | x1-8, y8-12 | ~28 |
| Bridge | helm, ship control | x2-8, y1-7 | ~32 (incl. window arc) |
| Cargo Bay | freight, loading ramp, dock | x9-14, y7-13 | ~32 |
| Cafeteria | bar/kitchen/lounge | x9-13, y1-6 | ~19 |
| Dormitories | bunks A/B, cryopod, captain's quarters | x14-19, y2-6 | ~20 |
| Engineering | power, atmos, engines | x15-24, y3-11 | ~49 |

**Topology:** a bent chain, not a loop. West→east: Mining Dock —(door (8,9))→ Cargo —(door (11,6) "Ship Saloon")→ Cafe —(door (13,4) "Ship Lockers")→ Dorms. Cargo —(door (15,9))→ Engineering. Bridge hangs off the middle with two doors: (4,7) "Ship Control" north into the mining dock, (8,3) "Ship Control" east into the cafe. Engineering and dorms have no direct connection — each is a single-door dead end off the chain.

**Adjacency choices:** noisy/dirty mining dock is buffered from living spaces by the bridge and cargo; cryopod sits in the dorm corridor one door from the cafe; engineering occupies the entire east wing with the airless SMES bay (x23) and engine column (x24) as a hull-edge sub-zone behind windoors. The captain's quarters (x17-19, y3-5, locked door (17,4)) is the most interior, most protected room.

**Entry points:** west 2-wide cyclelinked mining airlock (x1-3, y9-10); north freight airlock + docking port (x11, y11-13). Internal flow for mining: dock airlock → SSU row (x6, y8-11) → ore boxes in cargo → autolathe (5,11). Freight flow: docking port → conveyor ramps → cargo floor → saloon door.

## Visual language

- **Floor palette per zone:** mining dock = `/turf/open/floor/mineral/titanium/yellow` with plastitanium ringing the airlock; bridge = `titanium/blue`; cargo & engineering = raw `/turf/open/floor/plating` (airless variant in the SMES/engine bays and at the ramp injector); cafe = `/turf/open/floor/wood` with `/iron/white` kitchen tiles carrying red `/turf_decal/tile/red` corner pairs; dorms = a patchwork of carpet, `iron/showroomfloor`, and wood.
- **Walls/windows:** `/turf/closed/wall/mineral/titanium/nodiagonal` as the default; plastitanium walls around the engine bay corners (x23-24); plain titanium at the four turret emplacements. Signature treatment: **21 stacks of `/obj/effect/spawner/structure/window/reinforced/shuttle` + poddoor "Exterior Window Blas Door" (`id = "whiteship_windows"`)** — every exterior window on the ship is shuttered and bridged to one button (bridge, (4,3)). This is the single most common object stack on the hull (stats file top entry).
- **Decals/trim:** very heavy — 17.58 decals/10 tiles. `trimline/neutral/warning` on every door threshold, stripes + stripe corners routing foot traffic, `bot`/`bot_white` scuffs, `box/corners` marking cargo storage pads.
- **Grime layer:** dirt, dust, old blood, cobwebs, greenglow and oil cleanables are spread across every room, plus `/obj/effect/mapping_helpers/broken_floor` in the cafe — the "derelict barge" read is done almost entirely with cheap cleanables, not objects.
- **Lighting:** sparse (1.12/10 tiles, ~20 fixtures), full tube lights in work areas, `/light/small` in dorms/cafe, one `small/built` in engineering; 3 light switches ((18,8), (12,5), (7,4)).
- **Clutter:** 5.06 clutter items/10 tiles; pixel-nudged atoms 2.25/10 (posters offset ±32, offset cigars/lighter/donkpockets, `pixel_y = 5` appliances). Signage 1.74/10 (warning signs, random contraband posters).
- **Density character:** 4.75 objects/floor tile overall; the stats file's dominant stacks after the window shutters are the engine column tile (4×) and supply+scrubber pipe pairs under stripes — i.e., density comes from infrastructure, not furniture.
- **Identity:** NTMS-037 branding, western wardrobe, two pet migos, and a lore paper on the bridge table (3,6) about a gold strike at "Centurai-II" — a working derelict with a frontier-crew story told through props.

## Modularization assessment

The hull merits conversion, but modestly: at 24×13 / ~180 floor tiles it supports a few mid-size slots, not a scarab-style skeleton. Hard constraint discovered during enumeration: **the sole cryopod (14,6), the helm (3,4), the docking port (11,13), the engine column (x24) and the SMES bay (x23) must all stay permanent hull**, together with the west airlock vestibule and the power/cable trunk.

Candidate slots (bounds include interior walls where the module would own them):

1. **Cafeteria slot** — x9-13, y1-6 (5×6, ~19 interior tiles). Self-contained, two doors ((11,6), (13,4)), one APC/vent/scrubber/alarm already inside. Variants: galley/bar (current), **medbay** (fixes the 2-doctors-no-medbay defect), hydroponics, workshop/machining.
2. **East dorms slot** — x16-19, y2-6 (4×5, ~14 tiles). Variants: expanded bunkroom, crew lounge, brig/secure storage, small medical annex. Requires the cryopod nook (x14-15, y2-6, Bunk A) and captain's quarters door line to stay permanent; moving the cryopod into a permanent spine tile is a prerequisite.
3. **Mining dock north strip** — x4-8, y10-12 (5×3, ~13 tiles: autolathe (5,11), SSU (6,11), materials table (7,11), shower (4,11)). Variants: mining prep (current), mech/vehicle bay, ore-processing line (gives the orphaned ore-redemption board a home), EVA/hardsuit bay. Keep the x1-3 airlock vestibule and the southern SSU row permanent.
4. **Cargo ramp flanks** — x9-10 and x12-14, y10-13 (two 2-3×4 strips). The center column x11 (freight airlock + docking port) stays permanent; the flanks carry the conveyor lanes and poddoors. Variants: conveyor loader (current), trade/console pad, fenced impound storage. Poddoor/button ids must be namespaced per module (see anti-patterns).

**Keep permanent:** bridge (helm, turret panel, blast-door buttons), engine column x24 + heaters, SMES bay x23, PACMAN nook (19,8), docking spine x11/y11-13, west airlock, cryopod tile, main cable/pipe trunks.

Harvestable even if full conversion is skipped: the shuttered-window + single-button pattern, the 2-door cyclelinked vestibule with interior override button, and the conveyor ramp assembly are all clean, copyable module content.

## Patterns worth copying / anti-patterns

**Copy**
- **Shuttered exterior windows on one id:** 21 window+poddoor stacks on `id = "whiteship_windows"` with a single bridge button (4,3) — one-click hull lockdown; ideal for swappable hull sections.
- **Cyclelinked 2-door vestibules:** outer doors locked via mapping helper, inner pair cyclelinked (dirs 4/8 west, 1 north), plus an interior override button (2,11) — airlock discipline without fans.
- **Uniform life-support coverage:** all 6 rooms have exactly 1 APC, 1 air alarm, ≥1 vent and ≥1 scrubber (counts above). The lint file's per-room table confirms coverage; this is the baseline every module should inherit.
- **Job-gear adjacency:** mining SSUs sit on the airlock wall (6,8), (6,11); ore boxes between airlock and autolathe; engineer SSU inside engineering (20,7).
- **Cheap identity layer:** dereliction conveyed by cleanables/decals (17.58/10) instead of object spam — overall density stays 4.75 obj/tile.

**Avoid**
- **Spawn undersizing:** 1 cryopod (14,6) vs 9 job slots — 8 crew cannot spawn or cryo. The modular program must scale cryopods to `job_slots` and never let the only cryopod live inside a swappable slot.
- **Jobs without facilities:** 2 Ship's Doctor slots and zero medical equipment anywhere on the hull (verified by grep — no sleeper/stasis/defib/medical items). Slot offerings should be validated against room content.
- **Copy-paste door naming:** three airlocks named "Captain's Quarters" — (8,9) actually connects mining dock↔cargo, (15,9) cargo↔engineering, only (17,4) is the real one. Also "Blas Door" typos on all bay/window poddoors.
- **Legacy id collisions:** poddoor/button ids `whiteship_port`, `whiteship_windows`, `whiteship_bridge` are inherited from tg's whiteship. Generic ids like these will collide across modules; worse, the "NTMS-037 Bridge Blast Door Control" button (`id = "whiteship_bridge"`, (4,3)) controls nothing — **no poddoor with that id exists on the map** (dead button).
- **Half-finished content:** ore redemption circuitboard on a rack (9,8) with no machine; two conveyor lanes (NTMSLoad/NTMSLoad2) with **no conveyor switch** anywhere on the map.
- **Dead/secret geometry:** falsewall (20,5) is boxed in by walls and dense objects on both sides (captain's locker (19,5), fuel pump (21,5)) — a secret passage to nowhere; decor nook (8,11) is orthogonally sealed by walls/tables (lint's "furniture-locked" flag confirmed, though it's intentional set dressing).
- **Fragile stacking:** cryopod console `pixel_y = 32` on the cryopod's own tile (14,6) — fine on a static ship, easy to lose when a section is extracted into a module.
- **Unlocked lethal turret control:** turret panel (7,4) with `req_access = null`, `locked = 0`, `lethal = 1` — any deckhand can weaponize the hull turrets.
- **Lint false positives (verified, not defects):** all 15 "door has no clear through-path" entries ((2,3), (2,4), (2,6), (3,2), (3,3), (4,1), (4,2), (5,1)-arc tiles, (6,12), (7,1), (7,12), (9,1), (11,1), (14,2), (17,11)) are window+poddoor stacks, and the two fire-alarm mount warnings ((16,8), (18,5)) are `directional/east` subtypes with `dir = 8` overrides that actually mount on west walls (15,8) and (17,5) — both have walls. The lint heuristics misfire on exactly the patterns the brief predicted.

## Vibe read (render pass)

Render: `ship_kilo-1.png` + heuristic lit overlay (`ship_kilo-1-lit.png`, no wall occlusion).

**Room-by-room mood**
- **Mining dock (NW) — hard-hat mudroom.** Safety-yellow titanium floor edged in hazard trim, blue "SPACE" emergency closets on the vestibule wall, scuffs and old blood ground into the yellow. It reads as the dirty end of a working shift, and the cobweb up in the corner says nobody sweeps here.
- **Bridge (SW) — trucker cab, not command deck.** Duty-blue floor with the same grime layer as everywhere else; the shuttered window arc and the turret panel give it teeth, but the bloodstains and clutter keep it blue-collar. Timothy the mi-go wandering through (5,5) undercuts any remaining formality — on purpose.
- **Cargo bay (center) — bare-metal freight.** Raw plating, box-corner pads, and the red-arrowed conveyor lanes running up into the hazard-striped ramp; the most honest industrial space on the ship.
- **Cafeteria (S center) — saloon gone to seed.** Warm wood against white kitchen tile with red corner trim — a genuinely cozy palette — then the broken floorboard and old blood by the bar flip it to "the good room of a ship that's seen things". Best single tonal beat on the hull.
- **Dorms (SE) — patchwork boarding house.** Carpet/wood/showroom-floor quilt, cowboy-hat lockers, a washing machine: lived-in frontier domesticity, deliberately mismatched.
- **Engineering (E) — greasy but honest.** The orange visible fuel loop is the wing's color story against plating; the SMES arcade behind windoors on x=23 with plastitanium corners reads as the one carefully-kept place aboard — the machines get better housekeeping than the crew.

**Light** — the lit overlay shows no dramatic dark pockets; fixture radii tile the small hull fairly evenly. The dinge here is painted, not shadowed: grime decals and cleanables do the derelict work while the lighting stays flat and workmanlike. (Consistent with the study; worth knowing that adding dark corners would actually be off-brand for this hull.)

**Camera moments**
1. Standing at ~(11,10) looking north up the freight ramp: twin conveyor lanes with red arrows flanking the docking spine, hazard stripes converging on the airlock — the working-barge postcard.
2. The saloon at ~(10,3): wood floor, broken board, old blood by the boozeomat, a mi-go shuffling past the kitchen's red-trimmed white tile.

**Contradictions with the study** — none. The per-zone floor palette, heavy decal/trimline routing, and cleanable-driven dereliction all verify exactly as written; the render confirms grime (not lighting) carries the mood.

**Rules for native-feeling modules**
1. Floor-code your zone: one saturated identity hue (safety yellow, duty blue, wood) per room, with neutral trimline warnings on every threshold. An unpainted or single-grey module reads foreign here.
2. Weathering is mandatory: seed dirt, scuffs, and old blood at roughly kilo's density (about 1-2 cleanables per 10 tiles minimum). A pristine module breaks the twenty-year-old-barge story instantly.
3. Every exterior window is the shuttered window+poddoor stack tied to a (namespaced!) blast-door id, and every room carries its own APC, air alarm, vent, and scrubber — kilo's life-support coverage is uniform and modules must not dilute it.

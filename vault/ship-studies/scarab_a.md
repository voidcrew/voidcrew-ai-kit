# Ship Study — Scarab-class Frigate, Hospital Variant (ship_scarab_a.dmm)

## 1. Identity & role

- **Class:** Scarab-class Frigate (`/datum/map_template/shuttle/voidcrew/scarab`, `voidcrew/mapping/shuttles/scarab.dm`). The header comment: "It's shaped like a Scarab... Designed for 5-8 players. Fairly standard layout... cargo bay, med bay, and basic engineering." The 33×20 hull read from the DMM bears the beetle shape out: engine block west, twin cargo/engineering "elytra" mid-body, horn-tip plating with cerulean marker beacons at (9,19), (15,18), (24,18), (24,3), (9,2), (31,14), (31,7).
- **This suffix is one theme of three.** The template's `suffix = "scarab_a"` is only the default; theme datums in `voidcrew/modules/ship_upgrades/ships/scarab.dm` map `"medical"` → scarab_a (this map, Hospital Variant, `is_default = TRUE`), `"syndicate"` → scarab_b (Reinforced/chemistry, costs 1 Science part), `"mining"` → scarab_c (Security/patrol, costs 1 Combat part).
- **Unlock cost:** free. The medical theme has no `part_cost` and the template defines no `part_requirements`.
- **Crew complement (from `/datum/ship_theme/scarab/medical`):** 19 slots — Chief Medical Officer ×1 (officer/command), Medical Doctor ×4, Ship Engineer ×3, Atmospheric Technician ×2, Resource Acquisition Specialist ×4, Resident ×5 (blue-scrubs assistant outfit `/datum/outfit/job/assistant/resident/a`). Note the header comment says "5-8 players" — 19 is the slot ceiling, not the intended population; the med-heavy roster is the role statement.
- **Role served by layout:** an emergency-response clinic ship. Medbay sits dead-center-south with a direct door to the commons (19,9); the commanding officer is the CMO, whose suite (SE quadrant) has a private command airlock straight onto the bridge at (26,7). Medical dressing is everywhere: department medbay signs at (14,19), (14,2), (30,7), (30,14), scrubs pre-stocked in every dorm closet (26–28,15).
- **NPC ship:** no. No reference to scarab exists under `voidcrew/modules/npc_ships/`.
- **Already modular:** this hull is the reference implementation of the ship-upgrade program — `has_upgrade_slots = TRUE`, four `/obj/modular_map_root/ship_upgrade` markers in the DMM, and 30 module DMMs already exist under `_maps/voidcrew/ship_modules/scarab/` (3 variants × 10 module/theme combos).

## 2. Systems inventory

All coordinates from a full programmatic expansion of the TGM (33×20, 660 tiles, 199 keys).

**Docking & control**
- 1× `/obj/docking_port/mobile/voidcrew/scarab/a` at (32,16) `dir = 8`, stacked on the outer glass airlock of the east docking arm, with a window-shutter (`id = "scarab_a_airlocks"`) and a tiny fan on the same tile.
- 1× `/obj/machinery/computer/helm` at (28,11) `dir = 8`, facing the west-facing helm chair at (27,11).
- 1× `/obj/machinery/computer/monitor` "main power monitoring console" at (28,12). No cameras anywhere on the hull (0 `/obj/machinery/camera`), so no camera console needed.

**Spawn points (critical)**
- **1× `/obj/machinery/cryopod` at (22,15), dorms** — the only registered spawn point (`voidcrew/modules/cryo/machine.dm:21` adds cryopods to `docking_port.spawn_points`; `voidcrew/edits/mobs/new_player.dm:142` picks from that list). One pod for 19 job slots: everyone wakes at the same tile.
- 1× `/obj/machinery/computer/cryopod` at (23,16), `pixel_x = -32` (wall-mounted beside the pod).
- 8 legacy `/obj/effect/landmark/start/*` exist (CMO (28,5); doctors (20,6),(20,8); engineer (7,9); atmos (5,9); miner (26,17); assistants (27,17),(28,17)) but are inert under the voidcrew join flow — dead weight.

**Propulsion / power**
- 4× `/obj/machinery/power/shuttle_engine/ship/electric` at (3,17),(3,18),(3,3),(3,4), behind directional glass.
- 3× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` at (3,8),(3,9),(3,10), each backed by a `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` at (4,8–10) behind plasma glass.
- Fuel: 2× `/obj/machinery/atmospherics/components/tank/plasma` at (6,3),(7,3); 1× air canister (5,3); 1× O₂ canister (11,11); 1× portable pump (12,11).
- 4× `/obj/machinery/power/smes/ship` at (4,17),(4,18),(4,3),(4,4), all varedited `input_level = 25000; output_level = 100000; charge = 5e+007` (start full), each behind a brigdoor windoor "engine access", with terminals at (5,17),(5,18),(5,3),(5,4).
- **No generator in the hull.** Power production lives entirely in the engineering slot module — `scarab_engineering_basic` (8×6) contains the generator set + its own SMES; `scarab_engineering_teg` has the TEG. Without a module the ship runs on SMES charge only. This is deliberate, but it means the engineering "module" is not optional in practice.
- 82 cable tiles; 5 APCs (see coverage below).

**APC coverage (5 hull APCs / 8 areas)**
- Engines (7,6); Medbay (21,8); Bridge (26,13); Dorms (28,15); CMO office (26,6).
- Cargo bay, commons, and engineering bay have **no hull APC** — each 7×6/8×6 slot module brings its own (`apc: 1` in every module DMM except the 3×4 med modules, which correctly have none since the hull medbay APC covers them). The docking arm tiles (30–32,15–17) are zoned into `dormitories/a`, so the arm rides the dorms APC.

**Atmospherics**
- 11 vent pumps + 11 scrubbers (all `/on/layer4`/`/on/layer2`), 48 supply + 48 scrubber pipe segments forming loops that dead-end at the engineering slot; **the air supply source is module-provided** (`scarab_engineering_basic` desc: "supplying the ship with breathable air and power").
- Hull vent/scrubber pairs: engine room (7,17)/(7,18) and (7,7)/(7,9); west airlock chamber (5,13)/(5,14); medbay (20,7)/(19,7); dorms (24,15)/(23,16), (27,16)/(28,16); bridge (26,10)/(26,11); CMO (28,5)/(26,5), (31,5)/(31,4); docking arm (31,16)/(31,17); commons bathroom only (16,16)/(17,15) — the rest of commons/engi/cargo interiors are module-covered.
- 6 air alarms: engines (6,18),(6,3); medbay (18,8); bridge (27,13); dorms (27,15); CMO (26,4). Cargo/commons/engineering have none hull-side.
- 7 fire alarms, 14 firedoors (window/door partitions at (8,10),(10,9),(10,10),(12,9),(15,11), door stacks at (8,17),(8,7),(16,9),(19,9),(25,16),(26,7) etc.).

**External airlocks (2)**
- **West EVA airlock** in the cargo bay: outer pair (4,13),(4,14) + inner pair (7,13),(7,14), chamber at (5–6,13–14) with its own vent+scrubber, tiny fans on the outer doors, `/obj/effect/mapping_helpers/airlock/cyclelink_helper_multi` `cycle_id = "scarab_rear_airlock_a"` on all four doors, burgundy beacons (3,12),(3,15) and docking-warning signs marking the approach. Proper 2-door cycling airlock.
- **East docking arm**: inner glass external (30,16), outer glass external + docking port (32,16) with fan, 1-tile chamber (31,16) with vent+scrubber. **No cyclelink helper** on this pair — doors don't cycle-link.
- Both airlocks are covered by lockdown window-shutters under `id = "scarab_a_airlocks"` ((4,13),(4,14),(32,16) + the mismatched-but-tagged (29,10),(29,11) bridge windows actually use `scarab_a_shutters`).

**Emergency / EVA gear**
- 7 suit storage units: 2× engine (5,10),(7,10); 1× medical (21,6); 4× standard (9,10),(9,11),(14,10),(14,11) — an EVA fitting row flanking the cargo slot.
- 2 emergency closets (5,5),(25,9); 2 fire closets (5,7),(25,10); 4 extinguisher cabinets (7,10),(25,9),(28,15),(29,4); **no fire-axe cabinet**. Rack with emergency toolbox + gas masks at (12,10); tank dispensers at (6,10) and O₂ at (11,10).

**Defenses**
- None. Zero guns, zero turrets — a hospital ship. Passive protection only: 29 preopen window-shutter poddoors `id = "scarab_a_shutters"` over every hull window, firedoors, and SMES windoors. Two bridge buttons stacked on the table at (28,8) (`pixel_y = ±6`): "window shutters" and "external airlock lockdown shutters".

**Gravity, comms, misc**
- No gravity generator — gravity comes from `/area/shuttle` `default_gravity` (per brief; consistent with 0 gravgen objects in the map).
- 9 intercoms; no holopad, no requests console, no status displays, no disposals (0 disposal pipes/bins).

**Missing essentials:** none structurally — cryopod, helm, docking port, engines, SMES, APC/vent coverage all present *given the default modules load*. But flag: the hull is **not self-sufficient without its default modules** (no generator, no air source, no food, no APC/atmos in three rooms). If module loading ever fails, the ship spawns unpowered and airless-by-drain with empty plating rooms.

## 3. Layout structure

Room zoning (tile counts include walls; bounds are min–max of area tiles):

| Room | Area path | Approx bounds | Tiles | Function |
|---|---|---|---|---|
| Engine Room | `scarab/engines/a` | (2,2)–(8,19) | 97 | Thrusters, SMES bank, fuel, W hull spine |
| Cargo Bay | `scarab/cargo_bay/a` | (3,9)–(15,19) | 95 | NW hold; west airlock, EVA row, autolathe; 7×6 cargo slot |
| Dormitories | `scarab/dormitories/a` | (21,14)–(32,18) | 55 | NE: cryopod nook, bunk room, dressing corner, **docking arm** |
| Engineering Bay | `scarab/engineering/a` | (9,2)–(16,9) | 49 | SW empty shell; 8×6 engineering slot fills it |
| Common Room | `scarab/commons/a` | (16,10)–(23,17) | 49 | Center; bathroom corner; 8×6 common slot |
| Medical Bay | `scarab/medbay/a` | (17,3)–(24,9) | 43 | S-center clinic; 3×4 med slot |
| CMO Quarters | `scarab/cmos_office/a` | (25,3)–(32,7) | 39 | SE captain-equivalent suite (office + bedroom nook) |
| Bridge | `scarab/bridge/a` | (24,8)–(29,13) | 36 | E-center command deck, window arc |
| (noop) | `/area/template_noop` | hull exterior | 197 | Beetle silhouette cutout |

**Topology:** no corridor ring — the ship is two room-chains hinged on the engine spine and the commons:
- North chain: engines →(8,17)→ cargo →(15,12) & (16,14)→ commons →(23,14)→ dorms → docking arm (E tip).
- South chain: engines →(8,7)→ engineering →(16,9)→ medbay/commons junction; medbay →(19,9)→ commons; CMO suite →(26,7 command)→ bridge; commons →(24,12 command)→ bridge.
- Cargo and engineering are window-separated (reinforced/plasma windows with firedoors at (10,9),(10,10),(12,9),(15,11)) — visual connection without a door; you route through engines or commons.

**Adjacency choices worth noting:**
- The medbay touches commons (public), engineering (16,9), and is two doors from the CMO — casualties flow commons→medbay without crossing command space.
- The bridge is a command enclave: only entrances are the command airlocks (24,12) from commons and (26,7) from the CMO suite. No direct dorms→bridge door despite the shared wall.
- Cryopod nook (x≤24 in dorms) is partitionable from the bunk room by the airlock+firedoor at (25,16) — late joiners don't tramp through the bedroom, though they do share the room.
- The CMO suite is split by an internal command airlock at (30,5) into office (W) and bedroom nook (E); the suite's command airlock is named "Captain's Quarters" (key "bG"), and the bed at (31,4) carries `/obj/item/bedsheet/captain` + a survival/combat knife — the map quietly states the CMO *is* the captain.
- Entry points: docking arm (E, ship-to-ship), west cycling airlock (EVA). Both land in working space (dorms/dock arm and cargo), not in corridors.

**Lint-flag verification (all 15 flags checked against tile contents):**
- "Unreachable pockets" (2,17),(2,3): sealed decal-edged plating columns west of the thrusters — cosmetic dead space inside the hull skin, harmless. (9,19),(15,18),(24,18),(24,3),(9,2) + (23,17),(24,18): airless horn-tip plating with cerulean beacons — exterior silhouette decoration, unreachable by design.
- "Doors with no through-path" (19,5),(23,17),(27,3),(29,11),(29,12): all preopen window-shutter poddoors on hull windows, not passage doors — false positives, as the brief predicted.
- "Furniture-locked (28,13)": bridge corner table (emergency toolbox, flare, megaphone) bracketed by the donut table (27,13), the power monitor (28,12), and the window line — dressing, not a defect.
- "Machine at (8,10) unusable": a firedoor under a plasma window between engines and cargo — false positive.

## 4. Visual language & vibe

### (a) Inventory

- **Density character** (stats file): 2.13 objects/floor tile, 3.65 decals/10, 0.58 lights/10, 1.79 clutter/10, 1.25 signage/10, 0.43 pixel-nudged/10, flora ~0.06/10 (exactly 2 plants). A **low-clutter, decal-driven** hull: the decoration budget is spent on floor edging and wall signage, not on scattered props.
- **Floor palette by zone:** engine room & cargo & engineering shells — raw `/turf/open/floor/plating` (dark grey), with yellow tiled accents at engine work pads; medbay — `titanium/tiled/blue` + white; bridge & CMO suite — `titanium/white` + `tiled/white` (clinical); dorms — plain `titanium` + `tiled` with `pod/light` in the docking arm; airlock chambers `pod/light`; horn tips `plating/airless`.
- **Walls/windows:** `/turf/closed/wall/mineral/titanium` (+`/nodiagonal`, 134 wall tiles); hull windows from `/obj/effect/spawner/structure/window/reinforced/shuttle` (29, all with preopen shutters), plasma-glass variants around the plasma engines and cargo/engineering partition.
- **Decals (108):** the signature move — white `siding/white` + `stripes/line` edging tracing every room boundary and hull contour (top stacks in the stats file: 7× and 7×+beacon combos); red stripe accents at airlocks and corners (`stripes/red/corner`, `stripes/red/line`, `stripes/red/full`); `stripes/box` under SMES; `bot/right` under both bridge consoles; hazard striping implied by signage in the engine room.
- **Lighting (23):** mostly **small directional bulbs**, zone-tinted: 6× small **red** in the engine room, 1× **cold** in medbay (18,7), small warm whites in dorms/CMO, 2× `/obj/machinery/light/floor` uplights on the bridge (26,9),(26,12). Light switches in medbay (21,8), dorms (26,15), CMO (28,6). Deliberately dim: 0.58 lights/10 tiles.
- **Clutter habits:** functional storytelling only — medkits, belts, HUDs, bodybags in medbay; backpacks + scrubs sets in each dorm closet; donut box + megaphone on bridge; NT mug, pill bottle, paper bin, stethoscope on the CMO's wooden tables; 12 dust cleanables, all in the engine room; 19 signs/posters (warnings in engineering, NT official posters elsewhere, one contraband "principles" poster hidden in the dorms at (24,16)).

### (b) The read

- **Engine room (W):** *industrial menace.* Dark plating, red pin-lighting, plasma thrusters glowing behind tinted glass, dust on every work pad, and a wall of hazard signage (no-smoking (5,3),(5,10), engine-safety (6,10), gas-mask (7,4),(7,9), plasma-effects poster (7,3)). The SMES pairs sit behind "engine access" windoors like something you're not meant to touch. It reads as the ship's beating, slightly illegal heart.
- **Cargo bay & engineering shells (NW/SW):** *deliberate emptiness.* Bare plating, white siding tracing the room edge, a row of four EVA suits, an autolathe, two jokey NT posters (get-your-legs (14,10), soft-cap pop-art (14,16)). These rooms are stages waiting for the module to set the scene — the vibe is "unused freighter hold," which is exactly what a swappable slot should feel like.
- **Medbay (S-center):** *compact clinic.* Blue tiles, the cold light over the single stasis bed, defib and wallmed at arm's reach, blood freezer with formaldehyde, moth-epi poster. One bed for five medical staff — it reads as triage, not a hospital ward: patch them, move them out.
- **Commons (center):** *institutional transit.* The only furnished corner is the bathroom (toilet, sink+mirror, curtained shower, soap on the floor) — a slightly sad, very lived-in touch. The rest waits for the module (mess hall or cryo bay).
- **Dorms (NE):** *cozy barracks.* Three bunk-bed stacks, personal closets pre-packed with backpacks and fresh blue scrubs, dresser and mirrors, small warm bulbs, and that contraband principles poster somebody smuggled aboard. Mood: overworked residents making a home.
- **CMO suite (SE):** *quiet authority.* White clinical floor but **wooden** tables, NT mug, epinephrine bottle, paper bin, plant, vintage anniversary poster, "bless this spess" — and behind the second command door, a private bunk with the captain's bedsheet and a combat knife under the pillow, effectively. The most narratively dense room on the ship.
- **Bridge (E-center):** *the showroom.* White tile, floor uplights, four comfy shuttle chairs in a row, a potted plant, donut box on the side table, and the full window arc east with shutters ready to drop. 
- **Camera moments:** (1) standing at the helm looking east through the shuttered window arc — white floor, bot decals under the consoles, uplights, space beyond; (2) the engine room from (6,10): three plasma thrusters behind tinted glass, red bulbs, dust, and the SMES bank — the shot that sells the ship's name.
- **Symmetry:** rough north/south mirror around the y≈10 axis (electric engines top & bottom, SMES pairs top & bottom, horn tips mirrored), broken deliberately by the asymmetric commons/dorms vs medbay/CMO split on the east half.

**Rules a module author MUST follow to feel native here:**
1. **Dark plating default, color by function.** Only medbay gets blue, only command areas get white. A module that lays white tile in cargo or commons will instantly read as foreign. Edge the room with white siding + grey stripe lines exactly as the hull does, red accents reserved for airlocks/hazard.
2. **Small, directional, mood-lit fixtures — never full-tube grids.** Match 0.58 lights/10: a few small bulbs, tinted if the room has an industrial mood, corners left dark. Floor uplights are a bridge-only privilege.
3. **Dress functionally, not decoratively.** Every prop on this hull implies work (medkits, toolboxes, SSUs) or off-duty life (bunks, soap, donut box). No ornamental clutter, no plants outside bridge/CMO, and keep dust cleanables confined to engineering-flavored spaces. Modules must also bring their own APC + vent/scrubber pair, since the hull provides neither inside slot regions (the 3×4 med slot excepted — it rides the hull medbay APC).

## 5. Modularization assessment

This hull **is the program's reference implementation** — conversion already happened. The four existing slots, verified in the DMM and against the module DMMs:

| Slot key | Root tile | Module size | Default module | Existing variants (per theme) |
|---|---|---|---|---|
| `scarab_cargo` | (11,13), cargo bay | 7×6 | `scarab_cargo_basic` (crate hold) | `cargo_engi` EVA bay (1 Combat), `cargo_med` extra medical (1 Misc) |
| `scarab_engineering` | (11,6), engineering bay | 8×6 | `scarab_engineering_basic` (air + power) | `engineering_teg` TEG (2 Trade) |
| `scarab_common` | (19,10), commons | 8×6 | `scarab_common_basic` (mess: microwave, tables) | `common_cryo` cryo-healing bay (1 Science) |
| `scarab_med` | (23,7), medbay | 3×4 | `scarab_med_basic` (med storage) | `med_surgery` suite (1 Misc), `med_chem` lab (1 Science) |

Assessment of the partition: the slots are **the four big empty plating rooms**, which is exactly right — the hull keeps all load-bearing identity and the modules supply function. What must stay permanent hull, and does:

- **Bridge (24–29,8–13)** — helm, power monitor, shutter buttons; the ship's face.
- **Engine core (x≤8)** — thrusters, SMES bank, fuel: propulsion and storage. (Generation is delegated to the engineering module — a defensible choice since TEG-vs-basic is a real player decision, but see §6.)
- **Docking spine** — east arm (30–32,16) with the mobile port, and the west cycling airlock.
- **Sole cryopod (22,15)** + cryo console — the single spawn point must never be inside a swappable region; it isn't.
- **Medbay core** — stasis bed/defib/IV stay hull-side; the 3×4 slot only swaps the *specialty* (storage/surgery/chem). Smart: the ship never stops being a clinic no matter the module choice.

If the program wants a 5th–6th slot from this hull, the only honest candidates are small: the **dorms bunk room** (26–31,15–17, ~6×3 — bunk variants: more beds vs. a gym/washroom) and the **commons bathroom corner** (16–17,14–17, ~2×4 — head vs. laundry vs. hydroponics nook). Both are marginal; the current four slots already cover every room that has swap-worthy volume. Do not slot the bridge, engine spine, cryo nook, or CMO suite — they carry the hull's identity and its only spawn.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **Slot-as-empty-shell discipline.** The four slots are bare, decal-edged plating rooms with zero hull machinery inside them; each module brings its own APC, vent, and scrubber (verified in module DMMs). Power/atmos loops terminate cleanly at slot boundaries. This is the cleanest possible contract between hull and module.
- **Spawn safety:** the single cryopod sits in permanent hull, self-registers with the docking port (`machine.dm:21`), and needs no landmark maintenance.
- **Identity anchored in permanent rooms.** CMO-as-captain storytelling (captain bedsheet, "Captain's Quarters" door name, private bridge door (26,7)) means theme identity survives any module swap.
- **Window shutter system as standard kit:** every hull window gets `window spawner + poddoor/shutters/preopen`, one `id` per ship, one bridge button. One-button lockdown is a great player-facing feature.
- **Real cycling airlock:** the west airlock (outer (4,13–14), inner (7,13–14), chamber vent+scrub, fans, `cyclelink_helper_multi`) is the correct template for EVA-capable module airlocks (the `cargo_engi` EVA variant adds another).
- **Decal-led theming on a budget:** white siding + stripe edging gives every room definition at near-zero object cost — cheap for modules to replicate (rule 1 above).
- **Stacked pixel-offset buttons** at (28,8): two controls on one table tile via `pixel_y = ±6`, clearly named. Compact and legible.

**Avoid / fix:**

- **One spawn point for 19 job slots.** `pick(spawn_points)` has one entry; a full crew round-starts on a single tile. Either add a second cryopod in permanent hull or accept pile-ups — but don't copy the 1-pod pattern onto larger-crew ships. (Slot count 19 vs. docblock "5-8 players" also drifts; keep header comments in sync with theme job_slots.)
- **Dead legacy landmarks:** 8 `/obj/effect/landmark/start/*` are inert under voidcrew's cryo-join flow (new_player.dm:142) and mislead any mapper reading the map. Strip them from derived hulls.
- **Hull cannot survive module-load failure.** No generator and no air source outside the engineering module; three rooms have no APC, no vents, and no air alarms hull-side. The default-module fallback (`get_default_module_for_ship_slot`) makes this safe in practice, but a hull with zero baseline generation is one config typo away from a brick. A token hull-side backup (e.g., a single pacman crate) would cheapen nothing.
- **Docking arm without cyclelink:** the east arm doors ((30,16),(32,16)) have no `cyclelink_helper_multi`, unlike the west airlock — inconsistent; docking procedures will vent the arm. Also the arm is zoned into `dormitories/a`, so its power follows the dorms APC; a dedicated tiny area would be cleaner for atmos alarms.
- **Id-namespace sloppiness:** three conventions on one ship — `scarab_a_shutters` (29), `scarab_a_airlocks` (4), `scarab_rear_airlock_a` (4). Harmless within one z-level, but theme DMMs (scarab_b/c) copying these must rename consistently; standardize on `scarab_<system>` before propagating the pattern.
- **Minor oddities:** medbay department signs on the outer hull tips (14,19),(14,2) read as misplaced; no fire-axe cabinet anywhere despite fire closets; no disposals at all (acceptable at this size, but note it as a deliberate omission, not an accident).


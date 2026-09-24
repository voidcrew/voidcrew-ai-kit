# Ship Study — Box-class Hospital Ship (ship_box.dmm)

Sources: `_maps/voidcrew/ships/ship_box.dmm` (TGM, 182 keys, 30×17 grid, 510 tiles), `voidcrew/mapping/shuttles/box.dm` (template), `data/minimaps/ship_box-1.png`, provided stats/lint inputs. Coordinates are BYOND (x right, y up, origin 1,1). Grid was expanded programmatically; every count below comes from the tile census, which reproduces the stats file exactly (219 floor, 119 wall tiles).

## 1. Identity & role

- Template: `/datum/map_template/shuttle/voidcrew/box` — "Box-class Hospital Ship" (`voidcrew/mapping/shuttles/box.dm:1-5`). Unlock cost: `part_requirements = list(PART_CLASS_SCIENCE = 1)` — one science-class ship part. Registered in the default purchasable-ship list at `voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm:53`.
- Crew complement (template `job_slots`, total **9**): 1 Chief Medical Officer (officer), 3 Medical Doctors, 2 Paramedics, 3 Assistants.
- Docking port: `/obj/docking_port/mobile/voidcrew/box` at **(23,17)** with `dir = 2`; `port_direction = 8` (west), `preferred_direction = 4` (east). Five ship areas: `engine`, `medbay`, `bridge`, `crew_quarters`, `cargo`.
- Heritage: this is a hospital refit of tg's BoxStation whiteship. `_maps/shuttles/whiteship_box.dmm` shares the 30-tile-wide canvas and the exact poddoor id strings `whiteship_windows` / `whiteship_bridge`; "Box-class" names the whiteship variant. The `emergencybay_blastdoors` id is a voidcrew addition (absent from whiteship_box.dmm).
- NPC use: none. Grepping `voidcrew/modules/npc_ships/` for `ship_box`/`voidcrew/box` finds no references; it is a player-purchased hull only.
- Layout serves the role: a central medbay hub with surgery, cryo, and stasis; a north patient ward directly inside the docking bay (walk patients off the dock into beds); crew dorms and the spawn cryopod in the south arm; bridge at the east nose; engines west.

## 2. Systems inventory

**Docking / entry**
- Mobile docking port: 1, at (23,17), sitting on the bay's north edge tile.
- Docking throat ("Emergency Bay"): y=17, x=19–23 — 5 poddoors (`id = "emergencybay_blastdoors"`) each stacked with `/obj/structure/fans/tiny`, on `/turf/open/floor/engine` with hazard-stripe decals. Controlled by buttons at (23,15) in the bay and (27,8) on the bridge.
- External airlocks: 4. (4,8) and (4,10) are a cyclelinked pair (`cyclelink_helper`) forming a 1-tile EVA lock around the airless plating tile (4,9) (passive vent, open to space), with vacuum warning signs at (5,7)/(5,11). (8,7) and (8,11) carry firedoors and function as internal atmo-room separators between the pod section and engineering proper.

**Spawn**
- Cryopods: **1** at (27,5) in crew quarters, with `/obj/machinery/computer/cryopod` on the same tile. Cryopods self-register as spawn points (`voidcrew/modules/cryo/machine.dm:21`, `linked_ship.spawn_points += src`); latejoins pick a random entry (`voidcrew/edits/mobs/new_player.dm:142`). **Flag: 1 spawn pod for 9 job slots** — functional (pod ejects and reopens) but a hard bottleneck, and the join menu hard-requires `spawn_points > 0` (`ship_join_menu.dm:41`), so this pod is single-point-of-failure for the whole ship.

**Command**
- Helm console: 1, `/obj/machinery/computer/helm` at (29,8). Crew monitor: (29,10). Requests console (28,11), intercom (29,9), holopads (18,9) and (28,9), fax "Box Ship Fax Machine" (20,5).

**Propulsion** (`voidcrew/modules/shuttle/engine/`)
- 2× plasma thrusters `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` (engine_power 25 each) at (1,7) and (1,11) — the twin west nacelles, on airless plating. Each has a `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` directly east of it at (2,7)/(2,11) behind directional reinforced plasma windows, fed by orange pipe from the plasma tank (10,12).
- 1× ion thruster `/obj/machinery/power/shuttle_engine/ship/electric` (engine_power 10) at (7,9) — center nacelle; burns 50 kJ/burn from the powernet and reports SMES charge as "fuel".

**Power chain**
- Generation: **1 anchored PACMAN** `/obj/machinery/power/port_gen/pacman` at (13,5) (+wrench, +fueltank at (11,6)). That is the *only* generator on the ship — no engine-room generator, no solars.
- Storage: 2× `/obj/machinery/power/smes/engineering` (charge 1e6 each) at (8,9) (behind a directional window + windoor) and (13,7); 2 terminals at (9,9) and (13,6); 49 cable pieces.
- APCs: 5, one per area — engine (11,6), medbay (16,14), cargo (22,13), crew quarters (15,5, *inside the restroom*), bridge (27,10).

**Atmospherics**
- Distro: 55 supply manifolds (hidden, layer 2), 62 scrubber manifolds (hidden, layer 4), 19 orange + 2 purple manifolds (engine fuel/waste). 7 vent pumps (`on/layer2`), 7 scrubbers (`on/layer4`), **7 air alarms** — (12,11), (16,4), (21,13), (21,7), (12,7), (22,5), (27,10). Every lint-verified room has vent+scrub coverage.
- Stored gas: air tank (13,11), plasma tank (10,12), 2 O₂ canisters (13,13), (15,8), portable scrubber + 2 portables connectors (9,12)/(13,13), cryo freezer thermomachine (15,11).
- **Fire alarms: 0** (grep-verified) despite 10 firedoors — firedoors will only drop on atmos alarm, never manually.

**EVA / emergency gear**
- 2 anchored emergency closets in the nacelles (3,7), (3,11); 2 medical suit storage units (25,15), (26,14); 1 CMO SSU (23,2); 2 extinguisher cabinets (12,12), (13,12); emergency toolbox (23,8); 10 firedoors; bodybag box (22,11).

**Medical outfit** (the ship's purpose)
- Surgery: operating table (19,7) + operating computer (20,7) + charging defib mount (20,7). Stasis bed (22,7). Cryo tube (14,9) + 2 cryoxadone beakers + freezer (15,11). 2 IV drips (18,7), (18,11). Chem master (16,4). Chemistry smartfridge (19,12) and organ smartfridge (20,12) — **both mapped onto closed titanium wall turfs** (see §6). Blood freezer crate (19,11), surplus-limbs crate (20,11). NanoMed vendor (27,13), medi wardrobe (26,6), medical kiosk (20,9), loose loaded defib (23,10), 5 medkits stacked on (15,13), 4 folded roller beds stacked on (23,13), 3 medical belts.
- Beds: 4 pod beds (20,14), (20,15), (22,14), (22,15) in the ward; 2 dorms beds (24,3), (25,3); 1 dogbed.

**Defenses**
- 1 mini e-gun, inside the CMO locker at (28,7). No turrets, emitters, or other weapons. This hull cannot fight.

**Notable clutter/odd stock**
- Autolathe (26,12); mining crate at (9,9) (pickaxe, ore bag, scanner, 50× iron + glass); **3 loose ore-redemption circuit boards** (9,9), (10,6), (11,6) with no ORM built; 2 cell charger / recharger (15,7), (28,11).

## 3. Layout structure

Tile counts are open-floor turfs per area from the census (sum = 219, matches stats file):

| Zone (area) | Bounds | Floor tiles | Function |
|---|---|---|---|
| Engine | x1–14, y5–13 | 49 (45 plating, 4 airless) | Twin plasma nacelles (x1–4, y7 & y11), center ion nacelle (x7,y9), atmo tank farm, SMES/PACMAN room, mining stash |
| Medbay | x13–25, y7–16 | 63 (35 white, 26 dark, 2 plating) | Central hall, surgery/stasis south side, cryo+chem nook, CMO touchpoints |
| Cargo (ward + dock) | x18–27, y12–17 | 40 (15 white, 11 dark, 8 iron, 5 engine, 1 plating) | Patient ward (4 pod beds), SSU nook, autolathe, docking bay strip y17 |
| Crew quarters | x15–27, y1–6 | 46 (16 wood, 12 dark, 6 freezer, 6 plating, 4 white, 2 blue carpet) | Dorms, restroom (15–17,5), chem corner (16,4), cryo room (27,5) |
| Bridge | x26–30, y6–12 | 21 (12 dark, 9 plating) | Helm, crew monitor, shutter control, CMO locker |

- Topology: a plus-sign. Medbay is the hub and touches all four arms; each arm is one door away from the hub. The corridor topology has essentially no corridors — the medbay hall *is* the corridor.
- Entry points: the north docking bay (y17, fan-sealed) and the west EVA gap (4,9). That's it; two ways in.
- Flow: dock → ward (triage) → medbay hall → surgery/cryo on the south edge; crew spawn at (27,5) and exit north through quarters into the hall; bridge is behind a single command airlock "Bridge" (26,9) with a firedoor.
- Adjacency choices: engineering is deliberately isolated — separated from the nacelles/atmo by the two "external" airlocks at (8,7)/(8,11) and a wall with the SMES visible through a window at (8,9). The ward is placed *inside* the dock so patient transfer never crosses crew space.
- Flood-fill rooms (lint) confirm 8 rooms ≥4 tiles; the 55-tile medbay hall is the densest (3.67 obj/tile), the nacelles the sparsest.

## 4. Visual language

- Walls: a single wall type everywhere — 119 × `/turf/closed/wall/mineral/titanium` (shuttle-gray). Identity comes from floors and windows, not wall variety.
- Floor palette per zone: medbay = white iron tile with dark-iron treatment rooms; ward = white/iron mix; dorms = wood with blue carpet accents; restroom/chem corner = freezer floor (cold white-blue); engineering = bare plating (airless in the nacelles); bay = dark engine floor with hazard stripes; bridge = dark iron over plating (unfinished-deck look, 9 of 21 tiles plating).
- Decals: 148 total (6.76/10 tiles). Dominant motif is medical tiling — 38 `tile/neutral` + 34 `tile/blue` (+ full/anticorner/half variants) edging the medbay and ward floors. 15 `bot` scorch/wear decals in engineering, 15 `stripes` at the bay and pod thresholds, wood siding (10 + 4 corners) framing the dorms, 6 blue siding strips under cables/pipes.
- Lighting: 18 fixtures (0.82/10) — mostly small bulbs (6 small, 5 small/built, 2 built, 5 wall-directional), 4 light switches. Slightly dim character; engineering relies on sparse small bulbs.
- Clutter/greebles: 3.52 clutter items/10 tiles — medkit stacks, IV drips, crates, the mining crate; one random poster (25,3), six medbay department signs bolted to the hull corners at (18,17), (18,1), (24,17), (24,1), (28,13), (28,5), one old blood decal on the bridge (28,10). Pixel-nudged atoms 1.51/10 (buttons, signs, the cryo console).
- Overall density: 2.97 objects per floor tile — busy in the medbay hall (3.67) and bridge (4.00), sparse in the nacelles (~1.6–2.3).
- What gives it identity: the tg-whiteship silhouette (twin red-lit plasma nacelles + stub center ion) wrapped around a sterile white/blue hospital core, with 19 blast-doored window stacks (`window/reinforced/shuttle` + poddoor) letting the medbay show through the hull. It reads as "ambulance converted from a surplus whiteship," because that is literally what it is.

## 5. Modularization assessment

The hull is small (30×17 canvas, 219 floor tiles) but coherent and role-pure; it merits **light** conversion — 3 slots — rather than full dissection. Slot pattern reference: `/obj/modular_map_root/ship_upgrade` (exists at `voidcrew/modules/ship_upgrades/modular_map_root_ship.dm`; in use in `ship_scarab_a.dmm`).

- **Slot A — Patient ward** (x18–26, y12–16; ~9×5, ~30 tiles). Currently 4 pod beds + SSUs + smartfridge access. Variants: cargo hold (autolathe at (26,12) seeds it), hydroponics garden, extra cryo bay, brig/triage isolation. The y=17 docking strip (fans, poddoors, mobile port at (23,17)) must **stay permanent hull** — it carries the docking port itself.
- **Slot B — Crew quarters arm** (x15–27, y1–6; 13×6, 46 tiles). Currently dorms + restroom + chem corner. Variants: rec lounge/bar (wood floor already sells it), expanded dorms, chemistry lab annex. **Hard caveat:** the sole cryopod/spawn point sits at (27,5) inside this arm — either carve out a permanent cryo nook at the arm's east end or contractually require every variant to supply ≥1 cryopod, or the ship becomes unjoinable.
- **Slot C — Engineering annex** (x9–14, y5–13; 6×9, ~30 floor tiles). Currently PACMAN + SMES + mining stash. Variants: burn-chamber atmo lab, plumbing/chemistry, shield-gen/tech room. **Hard caveat:** contains the ship's only generator (13,5) and both SMES — module variants must reproduce the power contract or the slot should be limited to the northern half (y9–13).
- **Permanent hull:** bridge (helm, crew monitor, the 3-button shutter bank), medbay core with surgery/stasis/cryo-tube (the ship's identity), the y17 docking strip, both plasma nacelles + center ion + atmo tank farm, and the main cable/pipe spine through the medbay hall.
- If conversion ROI is judged too low at this size, the piece most worth harvesting as a module for *other* ships is the ward+bay unit: a 5-wide fan-sealed docking throat feeding a 4-bed white-tile ward is a ready-made "medical intake module."

## 6. Patterns worth copying / anti-patterns

**Copy**
- Fan-sealed docking throat: 5 × (poddoor + `fans/tiny`) on engine flooring with hazard stripes (x19–23, y17) — an atmos-safe entrance with no cycling airlock and no moving parts beyond blast doors.
- Centralized shutter control: three labeled, pixel-offset door buttons on one bridge tile (27,8) group all 24 poddoors into three ids (`whiteship_windows`, `whiteship_bridge`, `emergencybay_blastdoors`), with a local duplicate button in the bay (23,15). Every hull window on this ship has a blast door.
- 1-tile EVA lock: cyclelinked external airlocks (4,8)/(4,10) around an airless gap with a passive vent and vacuum signage — the cheapest possible working airlock.
- Atmos coverage on a budget: full 4-way manifold distro/scrubber loops with 7 vents + 7 scrubbers + 7 air alarms over 219 tiles; every room passes vent/scrub coverage.
- Self-registering cryopod + co-located cryo console as the only spawn infrastructure — zero landmarks needed.
- Plasma thruster idiom: heater tank directly behind the thruster, separated by a plasma window ((1,7)+(2,7)) — serviceable, readable, compact.
- SMES behind a window+windoor (8,9): visible for diagnosis, access-restricted.

**Avoid**
- One spawn point for nine job slots (1 cryopod at (27,5)). Join code picks randomly from `spawn_points`; with one entry the entire crew funnels through a single pod in a dorm corner, and losing that one machine makes the ship unjoinable.
- Machines on wall turfs: chemistry fridge (19,12) and organ fridge (20,12) sit on `/turf/closed/wall/mineral/titanium` in the wall band between medbay and ward. It "works" only because object sprites render over the wall and remain clickable from (19,11)/(19,13); it breaks density/passability assumptions and any tool that trusts turfs.
- Legacy id inheritance: poddoor/button ids still say `whiteship_*`, copied from `whiteship_box.dmm` — which still exists and is loadable as a whiteship ruin (`code/modules/shuttle/stationary_port/port_types.dm:90` lists `whiteship_box`). If both are ever in one round, the buttons cross-fire. Rename ids during conversion.
- Area/function mismatch: the patient ward is zoned `cargo` (pod beds at (20,14) etc.), the chemistry corner and fax are zoned `crew_quarters` (chem master at (16,4)), the autolathe sits in `cargo` (26,12). Per-area reasoning (APCs, power, alarms) misleads; the lint room table already shows the confusion (ward APC credited to "cargo").
- APC for all of crew quarters mounted inside the 6-tile restroom (15,5), sharing the tile with the toilet.
- Zero fire alarms against 10 firedoors; no manual trigger exists for the firelocks.
- Sole generation is one portable PACMAN while the ion thruster drains the same grid; one missed refuel blacks out the ship mid-burn.
- Stack-as-storage: 4 roller beds on (23,13), 5 medkits on (15,13), and 3 orphan ore-redemption boards with no machine to use them — reads as loot drop, inflates density metrics.
- Verified lint hits worth fixing: extinguisher cabinet (13,12) is directional/north with no wall at (13,13) (floating mount). The other 13 lint "problems" are false positives — window blast doors (`whiteship_bridge` stacks at e.g. (30,7)–(30,11), (17,16), (23,1)) and the 1-tile window alcove at (25,16) (plating + window + poddoor, decorative by design).

## Vibe read (render pass)

From `data/minimaps/ship_box-1.png` + heuristic lit overlay `ship_box-1-lit.png` (no wall occlusion).

- **Medbay hall (x13-25, y7-16)** — the ship's heart and it reads exactly as intended: clinical-bright. White tile with blue-tile edging, machines lined against walls, floor kept clear for gurney traffic. The lit overlay shows this as the single biggest light pool on the ship — an operating-theater glow the rest of the hull orbits.
- **Surgery / treatment row (south edge of the hall, dark iron)** — deliberately graver than the white hall: dark floor under the operating table, stasis bed and IV drips. Going for: serious-procedure gravity, a tonal step down from the bright triage space.
- **Ward + docking throat (x18-27, y12-17)** — ambulance bay. Hazard-striped engine flooring at y17 gives way immediately to four white pod beds; the transition from warning-stripe to bedsheet in three tiles is the whole "patients come straight off the dock" story. Blue medical-cross signs bolted to the hull corners read from outside like roadside hospital signage.
- **Engineering arm (x1-14, y5-13)** — the most colorful region of the ship, ironically: red, blue, yellow and orange pipe trunks run exposed over bare plating, twin red-glowing plasma nacelles symmetric about the y9 axis. Going for: honest, diagram-legible machinery — a cutaway drawing you can walk through. The lit overlay leaves the nacelle tips near-black; the arm feels colder and lonelier the further west you go.
- **Crew quarters (x15-27, y1-6)** — a warm domestic pocket: wood floor, blue carpet accents, two beds, fax nook. The only brown on an otherwise white/gray ship, so it lands as cozy off-shift refuge. The mint/freezer-tile restroom and chem corner beside it read as scrubbed and municipal, not luxurious.
- **Bridge (x26-30, y6-12)** — cramped and dim, dark iron over visible plating, with the single old blood decal at (28,10) giving it a faint "previous owner" noir note against the hospital cleanliness elsewhere.

**Camera moments:** (1) standing in the dock throat at (21,17) looking south — hazard stripes, then the white pod-bed ward, then the glowing medbay hall in one axial sightline; the ship's mission statement. (2) the y9 engineering corridor looking west from (9,9): SMES window, converging colored pipes, and the twin nacelle throats burning red at the far end.

**Contradictions with study:** none material. One refinement: §4 calls the lighting "slightly dim character" overall — the lit overlay shows it is actually strongly bimodal: a bright medbay/ward core against genuinely dark engineering and bridge extremities. The dimness is peripheral, not global. All floor-palette and decal claims are confirmed on the render.

**Rules for module authors:**
1. Respect the tonal gradient: white+blue-edged tile for anything patient-facing, dark iron for procedure/work rooms, wood only inside the quarters arm. Never bring white tile into the engineering arm or plating into medbay.
2. In the engineering arm, leave utilities exposed — surface pipes and cables over plating are the aesthetic; boxing them behind walls or finished floors breaks the cutaway look.
3. Every hull-edge window must carry a poddoor blast stack, and medical spaces must be lit bright and even; save dark corners for the arm extremities.

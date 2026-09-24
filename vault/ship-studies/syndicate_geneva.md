# Ship Study — Geneva-class Search and Rescue Vessel (ship_syndicate_geneva.dmm)

Subject files: `_maps/voidcrew/ships/ship_syndicate_geneva.dmm` (23×18, 414 tiles, 193 keys), template `voidcrew/mapping/shuttles/syndicate/geneva.dm`. Coordinates are BYOND (x right, y up, origin 1,1 bottom-left), extracted by mechanically expanding the TGM grid; all 23 columns verified uniform height 18.

## 1. Identity & role

- **Class:** "Geneva-class Search and Rescue Vessel" (`/datum/map_template/shuttle/voidcrew/geneva`), short name "Geneva-class". The name and red-cross hull riff on the Geneva Convention — a Syndicate hospital/SAR ship.
- **Unlock cost:** `part_requirements = list(PART_CLASS_SCIENCE = 2, PART_CLASS_MISC = 1)` (geneva.dm:5) — mid-tier, science-flavored.
- **Crew (9 slots, geneva.dm:7-45):** Chief Medical Officer ×1 (officer, command), Medical Doctor ×2, Paramedic ×1 (gorlex outfit), Botanist ×1, Station Engineer ×2, Rescue Specialist ×2 (miner outfit). Command is medical, not military: the "captain" is the CMO.
- **Docking port:** `/obj/docking_port/mobile/voidcrew/geneva` at (12,18), `port_direction = 8`, `preferred_direction = 4`; areas under `/area/shuttle/voidcrew/geneva/*` (10 sub-areas).
- **Role-vs-layout fit:** the hull is literally built as a red cross — white medbay band amidships, surgery below, ward beds on the spine — with mining/rescue gear in cargo (Rescue Specialists), a garden lab (Botanist), and a full engine/fuel wing (Engineers). Every job has a home.
- **NPC ship:** No. No reference to `geneva`/`Geneva` anywhere under `voidcrew/modules/npc_ships/`; this hull is player-only.

## 2. Systems inventory

- **Mobile docking port:** 1 — `/obj/docking_port/mobile/voidcrew/geneva` at (12,18) on the north face, embedded in the shuttered window strip.
- **Cryopods (spawn points):** **1 total** — `/obj/machinery/cryopod` at (16,14) in Dormitories, with `/obj/machinery/computer/cryopod` at (17,13). Cryopods self-register as ship spawn points (`voidcrew/modules/cryo/machine.dm:21`). **9 job slots share one spawn point** — players cycle through it sequentially at launch. Functional, but a bottleneck (see §6).
- **Helm:** 1 — `/obj/machinery/computer/helm` at (12,17), directly aft of the docking port. Bridge also holds crew monitor (11,17), `/obj/machinery/computer/rdconsole` (13,17), `/obj/machinery/ore_silo` (14,16).
- **Engines:** 6 × `/obj/machinery/power/shuttle_engine/ship/liquid/oil` (engine_power 20 each): port bank (2,3),(3,3),(4,3) in Engineering; starboard bank (20,3),(21,3),(22,3) zoned inside **Paramedic's Quarters** (plating row behind south-facing survival-pod windows + shutters). Oil thrusters burn `/datum/reagent/fuel/oil` (50u/full burn, 1000u tank, plumbing `simple_demand`, start empty — liquid.dm:16-31).
- **Fuel loop:** 3 × `/obj/machinery/plumbing/synthesizer` in Engineering — carbon (4,6), hydrogen (2,5), welding fuel (4,5) — plus 33 `/obj/machinery/duct` shipwide. Oil is produced *inside the duct network* (fuel+carbon+hydrogen → oil, recipes/others.dm:521) and demand-pumped to both engine banks. Rack at (2,6) holds plumbing RCD + 50 duct stack for repairs.
- **Power chain:** `/obj/machinery/power/port_gen/pacman` at (3,10) with 5 plasma sheets on-tile → `/obj/machinery/power/terminal` (3,9) → `/obj/machinery/power/smes/engineering` (4,9, starts 50% charged, smes.dm:543) → 55 cable pieces → **10 APCs, one per area**: Engineering (4,7), Medbay (7,8), Operating (13,4), Breakroom (9,5), Hydroponics (9,13), Bridge (14,15), Dorms (15,13), Cargo (18,6), CMO (20,7), Paramedic (22,5).
- **Atmospherics:** distro source `/obj/machinery/atmospherics/components/tank/air` (2,8) → `/binary/pump/layer4` (3,8) → 52 supply manifolds (layer 4) + 54 scrubber manifolds (layer 2); **12 vent pumps, 12 scrubbers** (every room has both); waste exhaust `/unary/passive_vent` (3,2) under the port engine bank. 10 air alarms, 8 fire alarms, 15 firedoors at thresholds.
- **External airlocks:** 2 poddoor exits with `/obj/structure/fans/tiny` (atmosphere-holding, no chamber): Breakroom south (7,2),(8,2) + button (8,2) id `syndie3doors`; Cargo south (16,2),(17,2) + button (17,2) id `syndie4doors`. Everything else on the hull edge is armor, not egress: **26 × `/obj/machinery/door/poddoor/preopen` id `spitfireshutters`** laid over reinforced-window spawners, all driven by one bridge button at (14,16).
- **EVA/emergency gear:** 3 suit storage units — 2 × `/obj/machinery/suit_storage_unit/syndicate` (nuclear MOD + syndie gas mask + O2 harness, suit_storage_unit.dm:138) at (18,4),(18,6) Cargo; captain's SSU with elite MOD + magboots at (20,9) CMO office. Rescue specialist locker (15,5): syndie gas mask, mesons, upgraded resonator, C4 duffel named "bag of rescue charges". O2 tank dispenser (18,3).
- **Medical kit:** 3 stasis beds ((8,9),(16,9) ward; (12,2) OR), operating table (13,3) + operating computer (13,2) + surgery duffel (11,2), medical techfab (10,6), autolathe (14,9), medical kiosk (11,6), 2 IV drips (9,9),(15,9), blood freezer crate (15,6), vendors: MediVend (11,4), NanoMed Plus-style drugs vendor (13,9).
- **Defenses:** none. Closest things to weapons: a toy grievous secbot named "Protector of Doctors" (17,12), an emag in the professor's locker (22,7), and the rescue C4. This is a non-combatant hull.
- **Missing essentials:** none structurally — helm, docking port, spawn, engines, power, atmos, APCs all present. Soft gaps: single cryopod (above), and **no medical chemistry** (chem dispenser/master/smartfridge are all in Hydroponics, not Medbay).

## 3. Layout structure

Area tile counts include the walls/windows zoned to that area; bounds from the expanded grid.

| Room (area) | Tiles | Bounds (x,y) | Function |
|---|---|---|---|
| Bridge | 45 | 9–15, 10–18 | Command deck + syndicate-emblem antechamber + north shutter/dock strip |
| Engineering Wing | 43 | 1–5, 2–11 | Generator, SMES, air distro, oil synthesis, port engine bank |
| Medbay Central | 38 | 6–18, 6–9 | East–West spine corridor + ward beds; the ship's hub |
| Hydroponics | 36 | 4–10, 9–15 | "Natural Sciences Lab" garden/chem room |
| Dormitories | 33 | 14–20, 9–15 | Bunks, cryopod, laundry, mess nook |
| CMO's Office | 28 | 19–23, 6–12 | "Professor's Office" — command suite, wood floor |
| Operating Theatre | 25 | 10–14, 1–5 | Surgery, south-center |
| Cargo Bay | 25 | 15–19, 2–7 | Mining/rescue staging, ORM, suit storage |
| Breakroom | 22 | 5–9, 2–7 | Bar/lounge, SW corner |
| Paramedic's Quarters | 12 | 20–23, 3–5 | Abandoned bunk room + starboard engine row |

**Topology:** two hubs. The **Medbay band (y6–9)** is the east–west artery: Engineering via "Engineering Bay" (5,8), Breakroom south of its west end, Operating Theatre south via (12,5), Cargo at its southeast end, CMO office east via "Professor's Office" (19,8), and north to the second hub. The **emblem antechamber** (bridge area, x11–13 y11–13) is the north–south hub: "Medical Center" door (12,10) up from medbay, "Natural Sciences Lab" (10,12) west to Hydroponics, "Crew Quarters" hatch (14,12) east to Dorms, high-security "Bridge" door (12,14) north to the helm deck. Everyone crosses the syndicate logo to go anywhere.

**Adjacency choices:** noisy/grimy rooms (Engineering, Cargo) are pushed to the hull's SW/SE corners against the engines; clean rooms (Medbay, Hydroponics, Dorms, Bridge) cluster north-center; the two "prestige" rooms (Bridge, CMO office) occupy the NE quadrant with the only exterior shuttered windows that aren't engine glass. The sealed Paramedic room hangs off Cargo/CMO with two `abandoned`-helper doors: "Paramedic's Quarters" (19,5, + wooden barricade) and the joke-labeled "Irrelevant Room" maintenance hatch (21,6).

**Entry points:** docking port north (12,18); walkable exterior exits only via the two fan-backed poddoor pairs on the south edge (Breakroom and Cargo). Internal flow is fully connected at roundstart except the Paramedic room, whose doors are randomized by the abandoned helper and physically barricaded on the cargo side.

## 4. Visual language & vibe

### (a) Inventory

- **Floor palette (221 floor tiles):** white iron 51 (Medbay/OR), dark iron 47 (Breakroom/Cargo/Engineering/Paramedic), plating 39 (window/shutter strips, engine rows), red neon carpet 31 (Bridge, Dorms), grass 20 (Hydroponics), circuit 14 (Engineering core), wood 10 (CMO office), plastitanium red 9 (emblem hall).
- **Walls/windows:** 86 plain `/turf/closed/wall`; exterior is overwhelmingly **window + preopen blast-shutter stacks** (22 reinforced spawners + 10 plain spawners + 10 survival-pod window spawners) — an armored-glass silhouette rather than a solid hull.
- **Decals:** 55 turf decals — 20 yellow tile marks + 4 red warning trimlines (Engineering/Cargo), 14 brown tile/anticorner marks (Cargo/Paramedic), 8 red tile marks (Medbay), and a 9-piece `/obj/effect/turf_decal/syndicateemblem` 3×3 logo at (11–13, 11–13). 50 cleanables: 25 dust, 17 dirt, 4 blood (incl. old), 2 oil, 1 vomit, 1 cobweb.
- **Lighting:** sparse — 16 fixtures over 221 tiles (0.72/10): 14 standard tubes, 1 directional, 1 deliberate `/light/dim` (Paramedic (22,4)). The red neon carpet is phosphorescent (fancy_floor.dm:573), so the prestige rooms are lit partly by their floors.
- **Clutter/density:** 3.04 objects per floor tile, 4.39 clutter items per 10 — dressed but not crowded. 4 kirbyplants, exactly 1 poster (contraband "REBELS UNITE", Paramedic room), almost no pixel-nudging (0.23/10).

### (b) The read

- **Bridge:** martial-corporate chapel. Red-on-red: neon carpet bleeding into plastitanium, the 3×3 syndicate emblem set into the floor like a altar, comfy shuttle chairs behind a high-sec blast door. Dark walls, shuttered glass on three sides — command as a bunker with a logo.
- **Emblem hall:** the checkpoint. You literally walk across the syndicate crest under armored windows to reach the helm. Most ceremonial 9 tiles on the ship.
- **Medbay Central:** a working ER, not a showroom — white tile, red cross floor marks, glass tables, medkits left out, blood flecks on the corridor (12,7),(13,8), an arcade cabinet's worth of gurneys (stasis beds). The room *is* the red cross: seen top-down the white band plus the OR stem reads as a giant medical insignia.
- **Operating Theatre:** clinical with a wink — old blood and a bar of syndie soap on the instrument table (11,3), surgery duffel ready, vending machine in the corner.
- **Hydroponics:** pocket greenhouse. Grass floor, an actual puddle (7,13), dirt tracked everywhere, watering can on a glass table. "Natural Sciences Lab" on a wooden door — the syndicate pretending to be botanists.
- **Dormitories:** cozy barracks. Red neon warmth, pod beds with syndie sheets and a nuke plushie (19,11-12), cabinet of turtlenecks and blood-red pajamas (18,13), microwave + four donkpocket spawners (16,11), washing machine, and the toy secbot "Protector of Doctors" standing guard. People *live* here.
- **Breakroom:** dive bar. Dark floor, Booze-O-Mat, syndicate cigarette machine, the **amputation arcade** (9,6), and one old vomit stain nobody cleaned (9,3). Asymmetric, slack, perfect.
- **Engineering:** grime lab — circuit tile, yellow hazard stripes, oil stains, three reagent synthesizers humming next to a PACMAN in a closet. Pure function, honest dirt.
- **Cargo Bay:** dock floor — brown guide marks, warning trim at the shutters, pickaxes and ore bags on a rack, a freezer full of blood packs. Rescue staging, lived-in.
- **CMO's Office:** the professor's wood-paneled den — records laptop, syndicate-network fax, an elite MODsuit in the "captain's" SSU, and a locker with carapace armor, a beret, a tactical medkit, and an emag. The boss is a gangster academic.
- **Paramedic's Quarters:** the ghost room. Barricaded door, welded-maybe doors, cobweb, dust drifts, old blood, one dim bulb, "REBELS UNITE" poster — and three engine bells behind glass at the foot of the bed. Something happened to the last paramedic.

**Camera moments:** (1) stepping from the helm deck onto the glowing red emblem pit, blast shutters grinding open on the glass around you; (2) prying into the paramedic's tomb — dim light, blood, poster, engines behind the window.

**Rules a module must follow to feel native:**
1. **Palette discipline.** Workrooms: dark iron + brown/yellow hazard trim. Medical: white iron + red marks. Prestige: red neon carpet or wood. Grass only for gardens. No foreign colors (blue carpet, ballroom, free goon tiles) — they'd read as decals from another ship.
2. **Stay dim.** Roughly one fixture per room plus glow sources (carpet, machines); no full-tube grids. Darkness at the edges is the hull's default state.
3. **Every room tells one story.** A named prop, a stain pattern, a poster, a barricade — this hull has zero blank rooms, and a module that ships a bare rectangle will stick out immediately. Also: any module edge facing space must keep the reinforced-window + preopen-shutter stack, or the armored-glass silhouette breaks.

## 5. Modularization assessment

This hull merits conversion: 10 distinct rooms, clean hub topology, and several fully self-contained room-units. Proposed slots (bounds = current area footprint incl. walls; modules anchor via `/obj/modular_map_root/ship_upgrade` + `/obj/modular_map_connector` per `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`):

1. **Hydroponics / "Natural Sciences Lab"** — x4–10, y9–15 (7×7). Self-contained behind its own door. Variants: garden lab (default), pharmacy/chem lab (already half-built: dispenser + chem master + smartfridge), virology isolation, kitchen+hothouse.
2. **Operating Theatre** — x10–14, y1–5 (5×5). Single door to the spine. Variants: surgical suite (default), robotics/cyborg bay, morgue/forensics, extra stasis ward.
3. **Breakroom** — x5–9, y2–7 (5×6). Variants: syndie dive bar (default), galley kitchen, gym/dojo, arcade den. Caveat: the south edge carries one of the hull's two EVA fan-exits (7–8, 2) — the slot boundary must preserve or relocate it.
4. **Cargo Bay** — x15–19, y2–7 (5×6). Variants: mining/rescue staging (default), salvage bay, secure vault, mech nook. Same caveat for the cargo fan-exit (16–17, 2); keep the ORM reachable from the spine.
5. **Paramedic's Quarters** — x20–23, y3–5 (4×3). Natural "mystery room" slot: abandoned bunk (default), brig cell, vault, shrine. **Hazard: the y=3 row of this area holds 3 of the ship's 6 oil thrusters.** The engine row must be rezoned to permanent hull (or the slot drawn above it) before this slot is safe to swap.
6. **CMO's Office** — x19–23, y6–12 (5×7). Variants: professor's office (default), captain's suite, VIP patient ward, records/vault.

**Must stay permanent hull:** Bridge + emblem antechamber + north docking strip (helm (12,17), docking port (12,18), shutter master button (14,16), ore silo, RD/crew consoles — and the antechamber is the circulation hub for three other rooms); the Medbay spine (six rooms hang off it; techfab + autolathe); Engineering (sole generator, SMES, air distro source, fuel synthesis); Dormitories (sole cryopod (16,14) + cryo console (17,13) — the only spawn point); both y=3 engine rows; both south fan-exits. If the Dorms ever becomes a slot, the cryopod alcove (x16–17, y13–14) must be carved out as permanent first.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **Hub-antechamber topology.** A 9-tile branded hall (emblem pit) joins Medbay, Hydroponics, Dorms, and Bridge with zero corridor waste (doors at (12,10),(10,12),(14,12),(12,14)). On small hulls, make the centerpiece room do circulation duty.
- **One-button armored shell.** 26 preopen shutters over window spawners on a single bridge button ((14,16), id `spitfireshutters`): glass hull for views, armor for fights, one switch.
- **Fan + poddoor exits.** Tiny fans under plain poddoors ((7–8,2),(16–17,2)) give working EVA exits with no airlock chamber — cheap tiles, correct atmos behavior.
- **Full coverage discipline.** 10/10 areas have APC + vent + scrubber; 10 air alarms, 8 fire alarms, firedoors at every threshold; on-board reagent synthesis feeding the engines by duct. A module baseline worth templating.
- **Zero-code storytelling.** The abandoned paramedic room uses only stock helpers (`abandoned` on both doors), a barricade, a `/light/dim`, and decals (cobweb, dust, blood, poster) to create the ship's most memorable room. Modules should budget the same trick.
- **Named airlocks as wayfinding** — "Professor's Office", "Natural Sciences Lab", "Crew Quarters", "Medical Center", "Engineering Bay" — on a 10-room hull you navigate by door names alone.
- **Every job has a facility** (botanist→hydro, engineers→engine bay, rescue→cargo/mining, medical→ward+OR) — matched to the 9-slot manifest.

**Avoid:**

- **Spawn-point starvation.** 1 cryopod for 9 job slots ((16,14); slots in geneva.dm). Launch-day spawning serializes through one pod. Comparison: `ship_luxembourg.dmm` runs 3 pods, `ship_osprey/midway/hightide` run 2; most single-pod ships field ~5 slots. Budget ≥1 pod per 3–4 slots when writing modular hulls.
- **Legacy/generic door ids.** `spitfireshutters` (26 doors) is copy-paste lineage from the Spitfire lineage; `syndie3doors` is also used verbatim by `ship_spitfire.dmm` (4 doors). Collisions are neutralized at runtime — poddoors and buttons get `id = "[shuttle_id]_[id]"` on shuttle connect (poddoor.dm:211-212, buttons.dm:82-85) — so this is cruft, not a live bug; still, ship-unique ids cost nothing and prevent mapper confusion.
- **Buried maintainables.** The PACMAN sits in a 1×1 nook (3,10) walled on three sides, reachable only by standing on its terminal tile (3,9; terminal is non-dense, so it *works* — the lint "unreachable pocket" is a false positive, but the UX is bad). The distro air tank (2,8) is boxed in by walls, a locker, and its own pump. The starboard engine bank is zoned *inside* a room whose doors are `abandoned`-randomized and barricaded — half the ship's thrust can start the round behind a welded door.
- **Facility mismatch (minor).** A medical ship with zero medical chemistry: dispenser, chem master, and smartfridge all live in Hydroponics ((8,13),(9,12),(7,14)); Medbay runs on vendors, stasis, surgery, and the techfab. Defensible as design, but a module program should treat "chem access matches medical headcount" as a checklist item.
- **Lint adjudication (verified, not assumed):** all 19 "door has no clear through-path" flags are the poddoor+window shutter stacks — intended armor, false positives. Both "unreachable pockets" ((22,10) shutter tile; (3,9) terminal tile) and the "furniture-locked" air tank (2,8) are false positives: `/obj/machinery` is non-dense by default, terminals and atmos pumps set no density, so those tiles are standable. Only real takeaways are the cramped PACMAN nook and the engine-in-a-welded-room zoning noted above.


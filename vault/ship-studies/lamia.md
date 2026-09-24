# Ship Study — Lamia-class Magery Ship (ship_lamia.dmm)

## 1. Identity & role

- **Class:** Lamia-class Magery Ship (`/datum/map_template/shuttle/voidcrew/lamia`, `voidcrew/mapping/shuttles/lamia.dm:1-4`), short name "Lamia-Class".
- **Unlock cost:** `part_requirements = list(PART_CLASS_SCIENCE = 3, PART_CLASS_MISC = 1)` — 3 Science parts + 1 Misc part (`lamia.dm:5`).
- **Crew complement:** 9 slots across 7 jobs (`lamia.dm:7-51`). Every job is a tg service/civilian outfit behind a fantasy title:
  - Alchemist ×1 (officer/command, bartender outfit) — the de facto captain
  - Gastronomer ×1 (cook), Lorekeeper ×1 (curator), Geomancer ×1 (miner), Allomancer ×1 (engineer), Scholar ×1 (scientist)
  - Apprentice ×3 (assistant)
- **Purpose:** a wizard-flavored service/social hull — bar + kitchen + library + game room + cult "Study", with mining as the income loop. There is no medbay, no security, no real science lab; the "Scholar" gets a candle-lit den with an autolathe.
- **Layout serves role:** the fore half is public space (bridge, archive, game room, bar), the aft/south half is back-of-house (kitchen, cargo, mining dock, engines) joined by one east–west spine; the officer's facilities (bar) sit dead center.
- **NPC ship:** no. No reference to `lamia` anywhere under `voidcrew/modules/npc_ships/` (grep, 0 hits).
- **Provenance:** adapted from tg's wizard ship — shutter id `"wizardship_bridge"` (`ship_lamia.dmm` keys `ab`/`ag`), wizard den loot (soulstone, codex gigas, wizard showcase), and enchantment-style area names ("Cockpit Of Infernal Thrust +3", "Restroom Of Hoptoad +20", `lamia.dm:66-126`).
- Map extent 19×31; 278 floor tiles, 139 wall tiles (stats file; matches my parse: 417 area tiles total). Monolithic — no `/obj/modular_map_root/ship_upgrade` markers present.

## 2. Systems inventory

All coordinates BYOND (x right, y up, origin 1,1 bottom-left), from programmatic expansion of the TGM grid.

| System | Count | Type / locations |
|---|---|---|
| Mobile docking port | 1 | `/obj/docking_port/mobile/voidcrew/lamia` at **(1,18)**, west hull edge of the Study; `port_direction = 8` (WEST/port side), `preferred_direction = 4` (`lamia.dm:55-59`). Tile is stacked with a fulltile reinforced window (green) + fancy curtain on plating (key `qN`). |
| Cryopods (spawn) | 1 | `/obj/machinery/cryopod` (bscanner reskin) at **(11,10)** in the Dorm, with `/obj/machinery/computer/cryopod` on the same tile (pixel_y = 27). Self-registers via `connect_to_shuttle` → `spawn_points` (`voidcrew/modules/cryo/machine.dm:18-21`); joining players pick a random pod (`voidcrew/edits/mobs/new_player.dm:142`). **Sole spawn point for 9 slots.** |
| Helm / ship consoles | 1 helm + 1 comms | `/obj/machinery/computer/helm` (10,30); `/obj/machinery/computer/communications` (11,30); `/obj/machinery/holopad` (10,28). Shutter button (12,29), id `wizardship_bridge`. |
| Thrusters | 3 | `/obj/machinery/power/shuttle_engine/ship/electric` dir=1 at (9,1), (10,1), (11,1), each on a cable tile (key `cl`). Ion thrusters, `engine_power = 10` each, draw from powernet, fuel readout = SMES charge (`voidcrew/modules/shuttle/engine/electric.dm`). |
| Power generation | 1 | `/obj/machinery/power/port_gen/pacman` (12,6); `/obj/structure/reagent_dispensers/fueltank` (12,4); 2× plasma/five in engineering crate (7,9). |
| SMES | 4 | 1 plain `/obj/machinery/power/smes` (9,6); 3 `/obj/machinery/power/smes/engineering` (9,2), (10,2), (11,2) mounted behind reinforced window spawners + windoors (key `ck`). |
| Terminals | 4 | (10,6) dir=8; (9,3), (10,3), (11,3). **None sit on SMES tiles** — SMES auto-creates its own terminal (`code/modules/power/smes.dm:67`), so these are dead legacy objects on cable runs. |
| Cable | 93 pieces | Full ship coverage; bridge fed down x=10, engine bank along y=1-3. |
| APCs | 13 | One per area: bridge (8,29), archive (3,23), game room (15,25), fore hall (11,23), study (4,20), bar (8,20), kitchen (15,20), aft hall (9,14), cargo (5,10), dorm (9,10), restroom (15,10), mining dock (7,4), engines (9,4). Complete coverage. |
| Atmos distro | 12+12 | 12 `vent_pump/on/layer4` + 12 `vent_scrubber/on/layer2` — a pair in effectively every room **except the Engine Bay (no vent, no scrubber)**. Supply feed: 1 `/obj/machinery/atmospherics/components/tank/air` (11,6). 1 `passive_vent/layer2` (12,1) on the aft edge. Hidden `manifold4w` supply+scrubber pairs run under most floors (top object stack, 29×). |
| Air alarms | 11 | All rooms **except Study and Engine Bay** (verified against grid). |
| External airlocks | 1 | "External Airlock" (4,5) mining dock west hull, `/obj/structure/fans/tiny` on the same tile; vacuum warning sign (4,6). This is the only conventional walk-out exit. |
| Internal airlocks | 12 | All use the uranium (green) airlock icon: Cockpit (10,27), Archives (8,24), Game Room (12,24), Study ×2 (3,21), (3,15), Bar ×2 (10,21), (11,15), Kitchen (14,18), Cargo (6,11), Personal Quarters (10,11), Bathroom (14,11), Engine (8,5). |
| Poddoors / windoors | 5 + 5 | Preopen bridge shutters (9,31), (10,31), (11,31), (9,27), (11,27), id `wizardship_bridge`; windoors: bar counter (9,20), cargo counter (6,8) `survival_pod`, SMES bank ×3 (9-11,2). |
| EVA / emergency | 3 SSUs | `/obj/machinery/suit_storage_unit/open` (5,4), (6,4), (7,4), each holding `/obj/item/mod/control/pre_equipped/enchanted` + engi emergency O2 tank; `/obj/structure/tank_dispenser/oxygen` (5,7). **0 fire extinguishers, 0 firelocks/firedoors, 0 emergency closets ship-wide** (grep counts). |
| Defenses | minimal | mini e-gun on bridge table (9,30); double-barrel shotgun + beanbags + armor vest in bar cabinet (7,20); wizard melee/artifact toys in the Study. No turrets or ship weapons. |
| Medical | 1 crate | Medical crate (5,10) with 3 medkits + surgery duffel. No medbay. |
| Misc machines | — | ORM with `req_access = null` (7,7); autolathe (2,20); library console (6,22), scanner (4,22), bookbinder (7,23); jukebox (12,20); arcade (12,16); HoochMaster condimaster (7,19); boozeomat (7,16), beer/soda dispensers (7,18), (7,17); microwave (17,18), grinder (17,19), processor (15,16), fridges (17,16), (18,17); magic mirror (15,10). |

**Missing-essential flags:** only 1 cryopod for 9 crew; Engine Bay is an atmos dead zone (no vent/scrubber/air alarm); Study has no air alarm; zero fire-safety equipment; docking-port tile is windowed (see §6).

## 3. Layout structure

Tile counts from area expansion (walls included, matching the template's 13 sub-areas):

| Zone | Approx bounds (x,y) | Tiles | Function |
|---|---|---|---|
| Bridge | x7-13, y27-31 | 33 | Helm, comms, holopad, shuttered window arc at bow |
| Archive | x2-8, y22-27 | 36 | Library (bookcases, console, scanner, bookbinder) |
| Fore Hall | x9-11, y22-26 | 15 | Junction + snack/cola vending nook (9,22), (11,22) |
| Game Room | x12-18, y22-27 | 36 | Poker tables, tarot, dice, games vendor |
| Study | x1-6, y15-21 | 42 | Cult-floored mage den, autolathe; docking port on west wall (1,18) |
| Bar | x7-13, y15-21 | 45 | Tavern; counter at x9 y16-19 with stools at x10 |
| Kitchen | x14-19, y15-21 | 42 | Cook line along x16-18; gibs/blood decals |
| Aft Hall | x2-19, y12-14 | 53 | Main east–west spine |
| Cargo | x4-8, y7-11 | 20 | Crate storage (med/mining/engineering/science/radios/"alchemical supplies") |
| Dorm | x9-11, y8-11 | 12 | 2 beds, wizard wardrobe (9,10), cryopod (11,10) |
| Restroom | x12-15, y8-11 | 23 | Toilet, urinal, shower, sink + magic mirror |
| Mining Dock | x4-8, y3-7 | 20 | SSUs, O2 dispenser, ORM, external airlock |
| Engine Bay | x8-13, y1-7 | 40 | 3 ion thrusters, SMES bank, PACMAN, fuel |

**Topology:** single deck, two junction halls. Fore Hall links bridge→archive→game room→bar; Aft Hall (y12-14) is the spine linking study→bar→cargo→dorm→restroom. **Adjacency choices:**

- Kitchen is reachable *only through the Bar* — service door (14,18) flanked by fulltile windows (14,17), (14,19): a true back-of-house.
- Engine Bay is reachable *only through the Mining Dock* ("Engine" door (8,5)); Mining Dock in turn via the cargo counter windoor (6,8) or the external airlock. Deepest room on the ship.
- Study has two doors — (3,21) into the Archive, (3,15) into the Aft Hall — both passing north–south through wall bands.
- Bar has two doors ((10,21) fore, (11,15) aft), making it the mid-ship thoroughfare.
- **Entry points:** docking port (1,18) into the Study (west); external airlock (4,5) into the Mining Dock (west). Both are on the port side; there is no starboard/bow exit.

## 4. Visual language

- **Floor palette per zone** (tile counts from parse): bridge = `carpet/stellar` 14 + plating 5; archive = `carpet/orange` 11 + wood 9; game room = `carpet/royalblack` 19; fore hall = wood 12 + `carpet/green` 3; bar = wood 22 + `carpet/purple` 15; kitchen = wood 21; study = `floor/engine/cult` 20 + plating 3; aft hall = wood 36 + `carpet/royalblue` 7; cargo = iron 9; mining dock = `floor/bronze` 13; dorm = `carpet/royalblue` 10; restroom = `iron/white` 9; engines = plating 25. Zoning is done purely by floor color — no trimline/edging decal system anywhere.
- **Walls/windows:** 100% `/turf/closed/wall/mineral/iron` (139 tiles). Fulltile reinforced windows tinted `#008000` (green), almost always paired with `/obj/structure/curtain/cloth/fancy` (13 window+curtain stacks, stats line 12); all 13 airlocks use the green `uranium.dmi` icon; survival-pod windows at the cargo counter. The iron + emerald-glass + uranium-door combo is the hull's core identity ("emerald-plated vessel", per the grimoire flavor text at (5,22)).
- **Decals:** grime-as-weathering — `cleanable/dirt` dominates the top stacks (9× + 6× + 4×), blood/gibs in the kitchen, old vomit in bar/restroom, cobwebs + stickywebs + dust in the Study, cigbutts in bar/game room. Cargo uses `turf_decal/bot` + `stripes` floor guides (no other room uses turf decals).
- **Lighting:** 23 fixtures (0.83/10 tiles), standard + small mix, wall-mounted with dirs; one pre-broken tube (6,14). **The Study has zero light fixtures** — deliberately candle-lit (candle box + matches at (5,19), trash candles on the floor).
- **Clutter/greebles:** 3.96 clutter items/10 tiles, 1.29 pixel-nudged atoms/10 — tabletop items (tarot, dice bag, shaker, dankpocket), ~17 posters incl. contraband, kirbyplants in halls, plushies on beds, dog bed "Melchom's bed" (13,14), statue bust (7,22), wizard showcase (12,28), and an angry monkey bartender's pet at (8,18).
- **Signature move — flavor by rename:** stock items with custom name/desc: "staff of sustenance" (shovel, (16,19)), "wand of hair slaying" (razor, (15,10)), "gloves of shock resistance" (insuls, (7,9)), "The Grimoire of Rock Revelation" (mining scanner, (5,22)), "beer wizard hat" (7,20), "emergency engine ignition wand" (wand of nothing, (11,5)). Zero new types, total theme commitment.

## 5. Modularization assessment

**This hull merits conversion.** 19×31 with 13 rooms in clean rectangular blocks hanging off two hallway spines; rooms are already near-self-contained with single-door connections, which is exactly the slot shape the `/obj/modular_map_root/ship_upgrade` + `/obj/modular_map_connector` system wants (`voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`).

**Must stay permanent hull:**
- Bridge block (x7-13, y27-31) — helm, comms, holopad, shutter network.
- Fore Hall (x9-11, y22-26) and Aft Hall (x2-19, y12-14) — the docking/circulation spine every module hangs off.
- Dorm (x9-11, y8-11) — contains the **sole cryopod** (spawn point); keep Restroom (x12-15, y8-11) permanent with it (too small to be a slot, 4×4 interior).
- Engine Bay core (x8-13, y1-7) — thrusters, SMES bank, PACMAN.
- The docking-port tile (1,18) and external-airlock throat (4,5) — either pinned as permanent one-tile-wide hull strips or contractually required in any module occupying those walls.

**Candidate slots (5):**

| # | Slot | Bounds | Size (W×H) | Current content | Variant ideas |
|---|---|---|---|---|---|
| 1 | `lamia_study` | x1-6, y15-21 | 6×7 (42 t) | Cult den / autolathe lab | Arcane den (default), alchemy lab, real RnD bay, library annex. **Constraint:** west wall holds the docking port (1,18). |
| 2 | `lamia_archive` | x2-8, y22-27 | 7×6 (36 t) | Library | Library (default), sickbay, command annex, chapel. |
| 3 | `lamia_gameroom` | x12-18, y22-27 | 7×6 (36 t) | Game room | Game room (default), casino (roulette beacon already in bar cabinet), gym, lounge. |
| 4 | `lamia_service` | x7-19, y15-21 | 13×7 (~87 t) — or split at x13/14 into bar 7×7 + kitchen 6×7 | Bar + kitchen | Tavern+galley (default), nightclub, hydroponics galley, mess hall. Splitting gives two cheap slots but forces a bar↔kitchen door contract. |
| 5 | `lamia_cargo` | x4-8, y3-11 | 5×9 (40 t) | Cargo + mining dock | Mining dock (default), trade bay, armory, smuggler hold. **Constraint:** every variant must keep an external airlock at the west wall — it is the ship's only walk-out exit. |

Each candidate has exactly one or two existing door connections to the spine, so connector placement is unambiguous. Door/button ids (e.g. `wizardship_bridge`) are z-level-global, so module DMMs must namespace their ids per ship to avoid colliding with hull buttons.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **Flavor by rename, not by type** — ~8 renamed/described items carry the entire wizard theme at zero code cost (see §4). Cheapest identity technique in the hull.
- **Unified material palette** — one wall type + one window color (`#008000`) + one airlock icon (uranium) + matching curtains, ship-wide. Reads as a single designed vessel.
- **Service-counter bands** — kitchen↔bar window/door/window run (14,17-19) and cargo↔mining-dock survival-pod windows + windoor counter (5-7,8): staff passes items without opening the room.
- **Display-case SMES bank** — 3 engineering SMES behind reinforced window spawners + windoors (9-11,2): visible, protected, still reachable.
- **Coverage discipline** — 13 APCs / 13 areas; vent+scrubber pairs in 12 rooms; atmos manifolds hidden under door tiles (29× stack) so pipes survive doorways.
- **Bridge blast-shutter arc** — preopen poddoors stacked on the bow window run and door flanks (9-11,31 and 9/11,27), one button (12,29), one id. (Lint flags these as "no through-path" — confirmed false positive, it's the window arc.)
- **Spawner-based vending** — random snack/cola spawners (9,22), (11,22) instead of hardcoded machines: free variety per round.

**Avoid / flagged defects:**

- **One cryopod for 9 job slots** (11,10). Joining picks a random registered pod (`new_player.dm:142`), so it *works* — and 1 pod is the current codebase norm (ship_meta, ship_kilo, ship_scarab_a each have 1) — but it is a single point of failure and a spawn queue. The modular program should require ≥1 pod in permanent hull and ≥2 pods for crews ≥8.
- **Docking port stacked under a fulltile window + curtain** (1,18). Survey of all `ship_*.dmm`: 15+ ships stack the mobile port on an external airlock or poddoor (walk-through when docked); only goon/honk/spitfire also window-stack. Treat the window-stack as a defect risk — modules should airlock-stack their port tiles.
- **Dead legacy terminals** — 4 `/obj/machinery/power/terminal` at (10,6), (9-11,3), none on SMES tiles; SMES spawns its own (`smes.dm:67`). Harmless, but pure wiring clutter.
- **Pipe buried in a wall** — scrubber manifold on the solid iron wall at (12,2) (key `ee`). Unmaintainable; never route distro through closed turfs.
- **Atmos dead zones** — Engine Bay has no vent, no scrubber, no air alarm; the Study has no air alarm (and no lights). Both rooms only exchange air when a door opens. The program's linter should treat missing-alarm rooms as warnings, not silent passes.
- **Zero fire safety** — 0 extinguishers, 0 firelocks, 0 emergency closets; 3 MODsuits for 9 crew.
- **Hostile mob in crew space** — `/mob/living/carbon/human/species/monkey/angry` loose in the Bar (8,18). Funny once; a spawn-time hazard the mob-orchestrator side of the program should know about.
- **Legacy id provenance** — `wizardship_bridge` and the tg wizard-den loot reveal the copy-paste origin; harmless map-locally, but ids must be namespaced before this hull's rooms become modules (see §5).
- **Console stacked on machine tile** — cryo console shares the cryopod tile (11,10) via pixel shift; works, but module templates should give consoles their own tile.
- **Lint verification results** — bar stools (10,16-19) correctly face the counter at x9 (no wall needed; false positive); bare wall run (11-15,7) is real but cosmetic (dorm/restroom south wall band).

## Vibe read (render pass)

Render: `ship_lamia-1.png` + heuristic lit overlay (`ship_lamia-1-lit.png`, no wall occlusion).

**Room-by-room mood**
- **Bridge — planetarium cockpit.** Stellar carpet under the shuttered bow arc, wizard showcase at the flank: command as observatory. The mystical register survives the render even with the shutters drawn as plain blocks.
- **Archive — reading-room warmth.** Orange carpet against wood, bookcase ranks, the white bust at (7,22): the coziest, most sincere room aboard — scholarly rather than arcane.
- **Game room — velvet den.** Royal-black carpet, scattered wooden chairs, the FUN vendor glowing in the corner; with the cigarette butts it reads as a smoky back-parlor casino, deliberately looser and darker than the archive across the hall.
- **Bar — rowdy tavern heart.** Wood and purple carpet, stool line at the counter, jukebox — then the old vomit splat and the angry monkey (8,18) tip it from "elegant lounge" to "pub at closing time". This is the ship's social gravity well and it is scruffy on purpose.
- **Kitchen — horror back-of-house.** The heaviest gore on the ship: blood and gibs across warm wood behind the bar's service window. A butcher-shop punchline the customers never see, and a real tonal choice, not stray grime.
- **Study — occult chapel.** Cult-pattern floor, webs, dust, zero light fixtures; the lit overlay shows it as the dimmest room on the hull, exactly matching the candle-box-and-matches intent. Guests literally dock into this room through a curtained window (1,18) — arrival-as-séance.
- **Restroom — comic relief.** Clinical white tile, magic mirror, and the NO ERP / Skub posters: one deadpan joke room to vent the pressure of the theme.
- **Mining dock / engine bay — backstage.** Bronze and bare plating, pipes and SMES bank; the wizard theme visibly stops at the service threshold, which makes the front-of-house feel more like a stage set — fittingly.

**Palette note** — from above, the "emerald-plated vessel" actually reads as a warm rust-brown brick manor: the iron walls render brick-toned, and the green identity is carried entirely by the uranium doors, tinted windows, and curtains. Worth knowing before recoloring anything: the green only works as an accent against all that brown.

**Camera moments**
1. Across the bar counter at ~(9,17): purple carpet, stool line, monkey on the back bar, jukebox glow — the tavern postcard.
2. The Study at ~(4,18): dark cult floor receding to the curtained docking window on the west wall — the shot that sells "magery ship" in one frame.

**Contradictions with the study** — none of substance. Floor-color zoning, grime-as-weathering, and the candle-lit Study all verify; the brick-brown dominant tone above is an addition, not a correction.

**Rules for native-feeling modules**
1. Zone by floor color only — a carpet hue or themed turf per room, zero trimline/hazard decals; thresholds are green uranium airlocks, and every exterior window is emerald glass with a fancy curtain.
2. Flavor by rename: carry your theme with 2-3 stock items given wizard names/descs and a layer of dirt, webs, or candle props — never new types, never clean.
3. Respect the light script: public rooms get warm sparse fixtures, ritual or intimate spaces stay unlit with candles as set dressing. Installing bright tube lighting in a den-type module is the fastest way to break this hull.

# Ship Study — Silverscale-class Noble Vessel (ship_pirate_silverscale.dmm)

Analyzed: `_maps/voidcrew/ships/ship_pirate_silverscale.dmm` (27×17, 459 tiles: 323 ship-area, 136 `/area/template_noop`, 221 open floor, 101 walls) against `voidcrew/mapping/shuttles/pirate_silverscale.dm`, `voidcrew/modules/npc_ships/code/faction_pirates/faction_pirate_ships.dm`, and `data/minimaps/ship_pirate_silverscale-1.png`. All coordinates BYOND (x right, y up, origin 1,1).

## 1. Identity & role

- **Class**: Silverscale-class Noble Vessel (`/datum/map_template/shuttle/voidcrew/pirate_silverscale`, `voidcrew/mapping/shuttles/pirate_silverscale.dm:5`). Flavor: aristocratic lizard pirates who "seek tribute from plebeians".
- **Unlock cost**: `part_requirements = list(PART_CLASS_COMBAT = 1, PART_CLASS_TRADE = 1)` — 1 combat part + 1 trade part.
- **Crew (6 slots)**: Captain ×1 (officer), First Mate ×1, Hunter ×2 (security category), Servant ×2 (assistant category); all `/datum/outfit/job/*/silverscale`.
- **NPC ship**: yes — `/obj/structure/overmap/ship/npc/pirate/silverscale` (`faction_pirate_ships.dm:16`) reuses this exact template with 2–4 crew (silverscale captain + melee/ranged troopers), 1–2 boarding pods, negotiation demands 800–15000 cr, and a phased "Highlord" boss (`boss_type`). Any hull edit affects both the player ship and the NPC encounter.
- **Layout serves the role**: this is a pirate *hunter* hull, not a freighter — full ship-combat suite (6 laser turrets, 2 missile launchers, 3 shield generators, cloak, interdictor, data siphon), an armory with longarms and eswords, a piratepad for selling loot, and a credit-siphon for draining victims (`ship_siphon`, `pirate_siphon.dm` — steals bank credits from locked targets, recoverable as holochips by boarders). The aristocratic half (carpeted hall, hearth lounge, bar, private suites) is pure faction theater.

## 2. Systems inventory

| System | What/where |
|---|---|
| Mobile docking port | 1× `/obj/docking_port/mobile/voidcrew/pirate_silverscale` at **(1,4)**, stacked on the starboard external airlock; `port_direction=8`, `preferred_direction=4` — nose faces east, docks tail-first on its west face |
| Cryopods (spawn) | **1×** `/obj/machinery/cryopod` at **(18,3)** + `/obj/machinery/computer/cryopod` at (18,2). ⚠ 6 job slots, one pod — see §6 |
| Helm/consoles | `/obj/machinery/computer/helm` (14,9); `/obj/machinery/computer/camera_advanced/ship_combat` (14,10); `/obj/machinery/computer/piratepad_control` (5,9) + `/obj/machinery/piratepad` (6,9) |
| Engines | 7× `/obj/machinery/power/shuttle_engine/ship/electric` ("ion thruster", `engine_power=10`, draws from powernet) in a column at x=2, y=6–12; 4 decorative propulsion/heater pairs at wing roots (2,16)(3,16), (20,16)(21,16), (2,2)(3,2), (20,2)(21,2) |
| Power | 7× `/obj/machinery/power/smes/full` (x=3, y=6–12) + 1× `/obj/machinery/power/smes/ship` (6,16); 1× anchored `/obj/machinery/power/port_gen/pacman` (5,15) with 10 plasma sheets on the rack at (7,16); 8 terminals (x=4 y=6–12 behind the windows, + 6,15); 35 cable pieces; **1 APC** (7,16) — decorative, since every ship tile's area sets `requires_power = 0` |
| Atmospherics | 13× `/obj/machinery/atmospherics/components/unary/vent_pump/on`; **0 scrubbers**; 1× `/obj/machinery/atmospherics/components/tank/air` (5,3) + meter (6,3) feeding 32 hidden supply manifolds; 5 air alarms, all with `all_access` helpers ((7,4),(7,10),(9,8),(18,3),(18,15)) |
| External airlocks | 4× `/obj/machinery/door/airlock/external/glass/ruin` in two cyclelinked pairs: port pair (1,14)+(4,14) id `pirateportexternal`, bolt button (5,14); starboard pair (1,4)+(4,4) id `piratestarboardexternal`, bolt button (5,4). `/obj/structure/fans/tiny` on both outer doors (1,14),(1,4); all ship airlocks have `cutaiwire` |
| EVA/emergency | 3× `/obj/machinery/suit_storage_unit/pirate` (5,10–12) stocked with silverscale suits + tophat helmets; brute+fire medkits (11,9); custom medbot "Mortimer" (12,9, pirate faction). ⚠ **no extinguishers, no internals/emergency closets anywhere** |
| Defense/offense | 6× `/obj/machinery/ship_combat/laser_turret` ((15,12),(15,6),(22,15),(22,3),(27,13),(27,5)); 2× `/obj/machinery/ship_combat/missile_launcher` ((18,17),(18,1)); 3× `/obj/machinery/ship_combat/shield_generator` ((7,8),(7,9),(7,10)); `/obj/machinery/ship_combat/cloak_device` (14,8); `/obj/machinery/ship_combat/interdictor` (13,12); `/obj/machinery/shuttle_scrambler/ship_siphon` (13,6); 4 wall-embedded `/obj/machinery/porta_turret/syndicate[/energy]/pirate` ((1,15),(1,3),(4,17),(4,1)) |

No missing hard essentials (docking port, helm, engines, power, vents all present), but the ship is thin on crew-scaled soft essentials: 1 cryopod / 3 space suits / 3 beds for 6 crew, and zero firefighting/internals gear.

## 3. Layout structure

The hull is bilaterally symmetric about the y=9 axis (N/S mirrored), nose east, engines west, with a pinched waist at x=16–17 (y=6–12 is open space) splitting the east end into two pods; two 1-tile wall booms run east at y=13 and y=5 to turret tips at x=27.

| Zone | Bounds (x,y) | Floor tiles | Function |
|---|---|---|---|
| Engine/SMES bay | 2–3, 6–12 | 14 | 7 ion thrusters + 7 SMES on airless plating, open to space on the west; viewed through shuttered window wall (x=4) with 7 terminals |
| NW utility | 5–7, 14–16 | 8 | PACMAN generator, ship SMES, APC, engineering rack (toolbox/multitool/bulbs/plasma) |
| West spine | 5–7, 5–13 | 23 | Armory (esword rack (5,6), rifle rack (5,7), shotgun rack (5,8), guncase (7,6)), 3 SSUs, piratepad, 3 shield gens |
| SW utility | 5–7, 2–4 | 8 | Air tank + meter, water tank, fuel tank |
| N lounge | 9–13, 13–16 | 20 | Fireplace, 4 red corp sofas, 2 bookcases, piano + stool |
| Central hall | 9–12, 6–12 | 28 | Carpeted trophy/commons hall: tribute table (gold/silver/money bag (9,6)), C4 table (10,6), wine/cigar/medkit glass tables, Mortimer |
| Bridge | 13–15, 7–11 | 15 | 3 comfy chairs (x=13) facing console row (x=14: cloak/helm/combat), shutter button table (13,7), window arc (x=15 + diagonals) |
| S bar | 9–13, 2–5 | 20 | Boozeomat, beer + liquor dispensers, bottle-laden glass tables |
| NE pod | 15–21, 14–16 | 14 | Captain's quarters: bed + secure safe (18,15), personal cabinet w/ shotgun shells (16,16), dresser, boozeomat, 1×1 bathroom (20,14) via door (19,14) |
| SE pod | 15–21, 2–4 | 14 | Crew quarters: 2 beds, dresser, cryopod + console, 1×1 bathroom (20,4) via door (19,4) |

**Flow**: both external airlocks (west face, y=4/y=14) empty into the west utility/spine corridor (x=5–7); two silver airlocks in the x=8 wall ((8,11),(8,7)) open into the central hall; glass airlocks (8,15),(8,3) branch to the NW utility and S bar. The hall feeds the bridge east (open plan, chairs are the partition) and the lounge/bar through interior window walls at y=13/y=5 via single glass doors (11,13),(11,5). The two east pods are reachable *only* through silver airlocks (14,15),(14,3) — each pod is a dead end, good for private quarters, bad as escape routes (each pod's only other "exit" is its shuttered exterior windows).

## 4. Visual language & vibe

### (a) Inventory

- **Floor palette** (per zone): royalblack carpet (41 tiles) = hall, bridge seating, both pods — the "noble" signal; `/turf/open/floor/iron/dark` + `/textured` (47) = lounge, bar, hall rim — the "clubroom" signal; pod/dark (43) + pod/light (17) = west working deck and airlock vestibules; plating/airless (40+33) = engine bay, exterior ribs, turret pads.
- **Walls/windows**: 101 titanium walls; 38 reinforced shuttle-window spawners, 25 of them stacked with preopen shutters (all `id="silverbridge"`).
- **Decals/trim**: 25 yellow warning trimlines confined to exterior plating (engine pods, turret bases, wing tips); `bot`/`bot_red` markers under equipment; two `caution/stand_clear` at engine bay corners; a single blue trimline under the piratepad (6,9).
- **Lighting**: 20 fixtures on 221 tiles (0.72/10 — deliberately dim). Full tubes only over utility corners and the siphon/interdictor (6,2),(6,16),(13,6),(13,12); everything habitable gets small directional bulbs.
- **Clutter**: 2.53 items/10 tiles, 1.54 pixel-nudged/10 — bottles and glasses arranged on tables, cigars fanned by pixel offsets, ammo boxes staggered on racks. Overall density 2.06 obj/tile: furnished, not crammed. Zero flora, minimal signage (4 newscasters, no posters).

### (b) The read

- **Central hall** — *lived-in gentlemen's club under arms*. Royal-black (reads deep blue-purple) carpet against gunmetal titanium, warm small bulbs, comfy shuttle chairs ringed around glass tables set with wine and three cigar brands. The storytelling objects do the work: a tribute table with gold bars, silver bars and a bag of money (9,6) sits one tile from a table with three C4 charges (10,6) — piracy as accounting. Mortimer the medbot-butler (12,9), custom-described as "manservant/butler/coat rack", is the thesis statement: violence staffed by servants.
- **N lounge** — *cozy, firelit aristocracy*. The fireplace (11,16) flanked by random-fiction/nonfiction bookcases and four red corporate sofas is the warmest composition on the ship; textured dark-iron floor keeps it a study, not a bedroom. Piano + west-facing stool (9,12)/(10,12) just outside the window wall implies recitals for the hall.
- **S bar** — *decadent but dark*. Two boozeomats, beer and liquor dispensers, and seven bottle types pixel-arranged on glass tables; still small-bulb lit, so it reads as a private cellar, not a pub.
- **Bridge** — *martial command theater*. A rigid 3-chair row facing the console triptych (cloak / helm / combat camera), wrapped in a 7-tile shuttered window arc; one button (13,7) drops every blind on the ship before a fight. Symmetric, sparse, no carpet under the consoles — the one room where the warship fully wins over the mansion.
- **West spine** — *the working pirate ship*: pod-dark floors, suit units, weapon racks, shield generators stacked three-high, generator hum. Zero decoration beyond hazard trim; the contrast with the hall one wall away is the point.
- **Pods** — *mirrored staterooms*: carpet, beds with pirate sheets, dressers, a secure safe and boozeomat for the captain (NE), cryopod and bunks for the help (SE). Hierarchy expressed in furniture.
- **Camera moments**: (1) sitting center chair at (13,9) — helm ahead, wing booms and turrets framed through the arc as the shutters roll; (2) standing in the hall looking north through the interior window wall at the fireplace glow behind red sofas; (3) the engine bay seen through its shuttered glass — seven SMES humming in vacuum behind yellow trimline.
- **Rules for module authors**: keep the two-register palette (royalblack carpet / dark iron for living space, pod-dark for work space) and silver doors; light sparingly with small warm bulbs — no full-tube washes and no bright flooring; every module should pair one indulgence (carpet, glass table, booze, art) with one instrument of piracy (rack, console, warning trim) — pure luxury or pure utility both read off-hull.

## 5. Modularization assessment

The hull merits conversion: it's a real combat ship with cleanly rectangular, door-pinched sub-volumes and 137 template_noop padding tiles already around it. 221 floor tiles is mid-size; the pattern (`/obj/modular_map_root/ship_upgrade` slot markers + module DMMs on `/area/template_noop` per `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`) fits.

**Must stay permanent hull**: engine/SMES bay and its window wall (x=2–4, y=6–12) — thrust and power are the ship's identity; the west docking face with both airlock pairs, bolt buttons and the docking port (x=1–4); the bridge core incl. console row, chair row and shutter arc (x=13–15, y=7–11); wing booms and all turret/missile pads; and **the sole cryopod** — currently inside candidate slot B, so it must either move into permanent hull (recommended: west spine near the SSUs) or slot B's cryo corner must be excluded from the slot bounds.

Candidate slots:

| Slot | Bounds (x,y) | WxH | Current content | Variant ideas |
|---|---|---|---|---|
| A — Captain's suite | 15–21, 14–16 | 7×3 (+1×1 bath) | NE pod: bed, safe, cabinet, boozeomat, bath | Officer suite (base) / treasure vault / brig + interrogation / VIP ransom stateroom |
| B — Crew quarters | 15–21, 2–4 | 7×3 (+1×1 bath) | SE pod: bunks, cryopod, bath | Cryo barracks (base) / 2-bed medbay / hydroponics galley / holding cells |
| C — Hearth lounge | 9–13, 13–16 | 5×4 (+window row y=13) | Fireplace, sofas, bookcases, piano | Noble lounge (base) / kitchen+galley / trophy gallery / chapel-shrine / briefing room |
| D — Bar | 9–13, 2–5 | 5×4 | Boozeomat, dispensers, bottle tables | Pirate bar (base) / mess hall / casino / black-market shop |
| E — Armory/EVA row | 5–7, 6–12 | 3×7 | SSUs, weapon racks, shields, piratepad | Armory+EVA (base) / workshop / boarding-pod bay / expanded cargo |
| F — Utility closets | 5–7, 14–16 and 5–7, 2–4 | 3×3 each | Generator/APC (N), tanks (S) | Gen room + atmos (base) / shield bay / battery bank / server-siphon room |

Caveats: slots A/B mirror each other, so one module DMM rotated 180° could serve both; E contains all three shield generators and the piratepad — variants must either keep equivalents or accept capability loss; the pods' only doors are (14,15)/(14,3), so module layouts must keep those door tiles clear.

## 6. Patterns worth copying / anti-patterns

**Copy**

- **Airlock vestibules done right**: cyclelinked external pairs + tiny fan on the outer door + labeled interior bolt buttons ((5,14),(5,4)) + `cutaiwire` everywhere — a complete, consistent entry kit.
- **Shuttered window walls as armor**: 25 preopen shutters over reinforced windows let the hull fight with "blinds" down; interior window walls (y=13/y=5) divide rooms without killing sightlines.
- **Chair-row cockpit**: three chairs (13,8–10) serve three consoles (14,8–10) in a 3×5 room — maximal bridge function per tile.
- **Vacuum engine bay behind glass**: SMES/thrusters on airless plating, terminals tapped through the window wall — zero atmos plumbing for the power core, full visibility.
- **Bilateral mirroring**: N/S symmetry (pods, lounges, engine pods, turrets) halves mapping effort and reads as intentional naval architecture.
- **Storytelling props with mechanical hooks**: Mortimer (custom faction medbot that actually heals), the tribute table next to C4, the guncased `luxurypaywall` laser (7,6) that charges 20 cr/shot — flavor objects players can use.

**Avoid**

- **Spawn/crew mismatch**: 1 cryopod for 6 job slots (18,3), 3 suits for 6 EVA candidates, 3 beds — late joiners and evac will bottleneck. Crew-scaled essentials should meet or exceed slot count.
- **One shutter id to rule them all**: all 25 shutters share `id="silverbridge"`, so the bridge button also opens the SMES bay windows and both pods' exterior glass. Namespace shutter ids per room/group.
- **No scrubbers, no firefighting, no internals**: 13 vents but 0 scrubbers (air alarms can't clear contaminants), 0 extinguishers, 0 emergency closets — one plasma fire ends the round.
- **Dead-end single-exit pods**: both east pods hang off one airlock each; a module variant that adds a second exit (or an emergency shutter) is safer.
- **Defined-but-unused sub-areas**: the .dm declares `/bridge`, `/trophy_room`, `/commons`, `/engineering` sub-areas, yet all 323 ship tiles use the base area (with `requires_power = 0`), leaving a decorative APC (7,16). Per-room areas would scope alarms/power and make module boundaries cleaner.
- **Lint false-positive profile (verified benign)**: the 13-tile "unreachable pocket" at (1,6) is the open engine bay + west deco spine; the 1-tile pockets ((18,17),(21,16),(27,13),(27,5),(22,15),(22,3),(2,16),(2,2),(18,1),(21,2)) are exterior turret/engine tips; all 20 "door has no through-path" hits are window/shutter stacks, not doors; the (5,9) light mounts on the fulltile window at (4,9), and the (10,12) stool correctly faces the piano at (9,12).


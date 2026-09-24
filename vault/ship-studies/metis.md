# Ship Study — Metis-class Experimental Extrasolar Pathfinder (ship_metis.dmm)

Evidence base: full TGM parse of `_maps/voidcrew/ships/ship_metis.dmm` (36×26 grid, 469 tile keys, expanded programmatically), template `voidcrew/mapping/shuttles/metis.dm`, `voidcrew/modules/cryo/machine.dm`, minimap render `data/minimaps/ship_metis-1.png`. Coordinates are BYOND (x right, y up, origin 1,1 bottom-left). Map totals cross-check against the provided stats file: 521 open floor tiles, 243 wall tiles — both match my parse exactly.

## 1. Identity & role

- **Class**: "Metis-class Experimental Extrasolar Pathfinder" (`short_name = "Metis-Class"`), template `/datum/map_template/shuttle/voidcrew/metis` in `voidcrew/mapping/shuttles/metis.dm:1`.
- **Unlock cost**: `part_requirements = list(PART_CLASS_SCIENCE = 2)` — 2 science parts. No themes, no `has_upgrade_slots` — it is a plain monolithic hull today.
- **Crew complement** (9 slots, all with gag job titles, `metis.dm:7-39`):
  - 1× officer — Extraterrestrial Exploratory Project Supervisor (EEPS), RD outfit, Command
  - 4× Invertebrate Xenofauna Morphology Analyst (scientist, Science)
  - 1× Mechatronic Hydraulics Calibration Engineer (roboticist, Science)
  - 1× Ionic Dynamo Engineer (engineer, Engineering)
  - 2× Percussive Acquisitions-Focused Minerologist (miner, Cargo)
- **Role**: the science capital-ship of the roster. The largest room by far is xenobiology (105 open tiles, ~20% of the hull), backed by a full R&D chain, robotics/mech bay, nanite lab, and a turret-guarded AI core.
- **Gimmick**: the ship is *half-wrecked and half-unfinished*. It spawns with hostiles loose — an alien sentinel at (12,7) in the aft hallway, hivebots at (16,6), (22,7), (22,13), (26,7), (28,9), a glockroach at (14,3) — plus 4 scientist corpse spawners ((6,21), (16,13), (17,10), (27,10)), 31 blood decals, gibs, xenoblood, 7 broken lights, and improvised wooden barricades in xenobiology. Simultaneously, several core machines exist only as loose circuit boards (protolathe, BEPIS, nanite programmer + hub, AI core, AI upload) with empty machine/computer frames waiting. Crew must clear and rebuild their own ship.
- **NPC ship**: No. `grep -ri metis voidcrew/modules/npc_ships/` returns nothing; the only references to "metis" in the tree are `voidcrew/mapping/shuttles/metis.dm` and the DMM itself.

## 2. Systems inventory

- **Docking port**: 1× `/obj/docking_port/mobile/voidcrew/metis` at (21,1), stacked with the ship's only true external airlock (`/obj/machinery/door/airlock/external`) and 1× `/obj/structure/fans/tiny`. `port_direction = 8` (WEST), `preferred_direction = 1` (NORTH) (`metis.dm:43-47`). A 3-tile vestibule (21,2–21,4) leads to a second external-type airlock (`/maintenance/external`) at (21,5) opening into the aft hallway. No airlock cycling — two doors and one fan.
- **Cryopods (spawn points)**: **1×** `/obj/machinery/cryopod` at (14,16) in dorms, plus `/obj/machinery/computer/cryopod` at (15,17). Per `voidcrew/modules/cryo/machine.dm:18-21` pods self-register into `shuttle.spawn_points` and `new_player.dm:142` picks one at join — pods are reusable, not consumed. Spot-check: scarab_a, boyardee, libertatia, kilo all also map exactly 1 pod, so 1 pod for 9 slots is the voidcrew norm, not a defect. Zero redundancy, though: the pod is `INDESTRUCTIBLE` (`machine.dm:11`), so this is acceptable but brittle by design.
- **Helm/consoles**: 1× `/obj/machinery/computer/helm` at (17,25) bridge. Also on bridge: `/obj/machinery/computer/security/research` (16,25), `/obj/machinery/computer/mecha` (18,25), and a smashed `/obj/structure/frame/computer` + shards at (19,25). `/obj/machinery/computer/robotics` is in the EEPS office (29,23), and a `/obj/machinery/modular_computer/console/preset/research` at (29,22).
- **Engines**: 3 thrusters on the south hull face (y=1): 1× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` (12,1), 2× `/obj/machinery/power/shuttle_engine/ship/electric` (14,1), (16,1) — mixed fuel + electric propulsion. Fuel bay: plasma tank (13,2), `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` (12,2), binary pumps (8,4), (12,3).
- **Power chain**: generation = 2× `/obj/machinery/power/port_gen/pacman` at (15,4) (`/pre_loaded`) and (16,4), with 2× 30-sheet plasma stacks adjacent — PACMANs are the *only* generators. Storage = 3× `/obj/machinery/power/smes/engineering` at (9,5), (14,2), (16,2) with 3 terminals (9,4), (14,3), (16,3). Distribution = 12 APCs (auto_name, all four directions; covers bridge, dorms, AI core, xenobio, engineering, office, R&D, robotics, nanites, maintenance, both hallways via (14,7)/(18,13)… lint agrees every room ≥20 tiles has one). 130 cable segments. Quirk: the y=2 SMES row and plasma tank share tiles with fulltile reinforced window spawners (13,2), (14,2), (16,2) — glazed in, usable through glass, not directly touchable.
- **Atmospherics**: distro source = 3× stationary `components/tank/air` at (8,2), (10,2), (10,3) in engineering. 117 supply layer-4 manifolds + 126 scrubbers layer-2 manifolds (nearly every floor tile carries both). 15 vent pumps (14 `/on/layer4`, 1 plain `/on` at (2,4), 1 high-volume siphon at (4,4) in the xenobio coldroom), 18 vent scrubbers `/on/layer2`, 1 passive vent at (31,5) — a space-exhaust pocket (see §6). 15 air alarms, 10 fire alarms. Coldroom freezer `thermomachine/freezer/on/coldroom` at (7,5). 1× nitrogen canister (9,12).
- **External airlocks + fans**: one true external (21,1) with the only atmos fan on the ship. The (21,5) `/maintenance/external` is an interior vestibule door. Everything else with a hull opening is a window arc.
- **EVA/emergency gear**: 3 suit storage units in the aft hallway by the vestibule — 2× `/standard_unit` (18,3), (18,4), 1× `/open` (22,3) — plus `/obj/machinery/suit_storage_unit/rd` in the office (25,24). Internals crate + engi O2 tank (31,9), 4 extinguisher cabinets, 2 medkits, 1 health analyzer, 1 emergency glowstick. **No medbay, no sleeper, no cryo-tube.**
- **Defenses**: 2× `/obj/machinery/porta_turret/ai` in the AI core (14,12), (20,12) with `/obj/machinery/turretid` (17,13), flasher (17,11) + flasher button (16,13); the core is sealed by a locked `/obj/machinery/door/airlock/vault` (17,8) and heavy firedoors. Offense for crew: 2 laser guns ((16,23) bridge, (26,20) R&D), 2 handheld flashes. 26 autoname cameras feed the research security console. No ship-to-ship weapons.
- **Science machines**: R&D console (25,16), destructive analyzer (25,17), circuit imprinter (25,15), `/obj/machinery/rnd/server/ship` (29,16) — **but the protolathe is only a circuit board** at (25,6) with empty frames at (25,18), (33,11), (33,14); the chain cannot run until crew builds it. Xenobio: slime processor (9,13), monkey recycler (9,14), preloaded extract fridge (9,15), 2 monkey-cube boxes (4,16), slime scanner, reagent grinder. Robotics: exosuit fabricator (25,12), mech-bay recharge port (26,6) + power console (28,6), borg recharge station (29,12), full robot part set + robot suit, 2 posibrains, Durand wreckage (27,6). Nanites: chamber (31,11) + control console (32,11), but programmer/hub are boards at (33,8)/(17,11). AI: aicore board (16,13), aiupload board (28,22), intellicard (18,10).
- **Mining support**: ore silo (35,8), ore box (32,7), 2 resonators + 2 lesser mining scanners + 2 ore bags inside maintenance crates (33,9). **No ORM, no furnace, no mining vendor** — 2 miner slots have no way to redeem ore.
- **Comms/other**: 3 holopads, fax (25,23), 5 intercoms (1 command), disposals (4 bins, 3 pen outlets, 4 pre-broken pipe segments, pipe dispenser (15,2)), 4 vending machines + cola spawner, jukebox (35,7), drone ghost-role spawn (32,12), 1 cat (16,15).
- **Missing essentials flag**: nothing structurally fatal (docking port, pod, helm, engines, gen/SMES/APC, full atmos all present). Gaps: no medical facility, no kitchen/food production, no ORM — see §6.

## 3. Layout structure

Open-tile bounds from the parse (walls excluded):

| Room (area) | Bounds | Tiles | Function |
|---|---|---|---|
| science/xenobiology | (2,4)–(10,19) | 105 | Slime pens (west column x2–4, three shuttered cells with brigdoor windoors at (4,8)/(4,11)/(4,14) and disposal outlets (2,8)/(2,11)/(2,14)), lab bench row x9, SW coldroom (x2–5, y4–5) |
| hallway/fore | (3,10)–(23,25) | 95 | Northern ring corridor; vending nook (7,24)/(8,24); corpse (6,21) |
| hallway/aft | (11,1)–(23,16) | 61 | Central east-west spine (y≈6–7) + docking vestibule strip x21 |
| science/robotics | (24,6)–(29,13) | 39 | Robotics + mech bay, SE quadrant |
| engineering | (6,1)–(16,5) | 38 | Engine bay + power + atmos tanks, SW aft corner |
| science (R&D) | (24,14)–(29,20) | 38 | RnD lab, E quadrant |
| ai_core | (14,8)–(20,13) | 34 | Turret-guarded core, dead center; circuit-green floor |
| eepsoffice | (21,21)–(29,25) | 30 | EEPS (RD) office, NE fore corner |
| bridge | (15,22)–(20,26) | 24 | Bridge, N center, window arc y=26 |
| dorms | (14,15)–(20,18) | 22 | 3 bed pods, the sole cryopod, bathroom fixtures |
| science/nanites | (30,11)–(35,16) | 18 | Nanite lab strip, far E |
| maintenance | (30,5)–(35,9) | 17 | Loot/junk crawl, SE corner |

**Topology**: a ring. Fore hallway runs across the north and down the west side to xenobio; aft hallway crosses the middle; they join on both flanks (west at (11–13, ~19–21), east at (22–23, ~14–16)). The AI core sits in the donut hole, ringed by dorms (N), aft hallway (S), xenobio-side corridor (W), R&D/robotics (E).

**Adjacency choices**: dorms sits directly aft of the bridge (door (17,18) → hallway → bridge door (17,22)) so the cryopod is ~5 tiles from the helm. Xenobiology is quarantined on the west wing with only two airlocks ((8,19), (10,19)) plus a maintenance hatch (8,6). Nanites is a far-east annex entered through a locked science airlock (30,15). Maintenance is a cul-de-sac off robotics via hatch (30,7). Engineering occupies the aft port corner wrapped around the engines.

**Entry points / flow**: single external door (21,1) → vestibule → aft hallway → ring. Every crew member passes the hivebot/alien-sentinel tiles on first walk. A false wall (`/obj/structure/falsewall/titanium`, (20,23)) secretly links bridge → EEPS office.

## 4. Visual language

- **Floor palette by zone** (verified per-area turf counts): white titanium tile (199 total) = hallways, R&D, xenobio lab — the sterile NT-lab base. Plain titanium tile (100) = dorms, robotics, nanites. Plating (115) = engineering, maintenance, engine/docking strip, and as "damage" patches inside rooms. Purple titanium tile (54) = accent fields in xenobio pens, AI core ring, R&D/robotics trim. Purple carpet (25) = EEPS office (the only carpet). Circuit green (16) + circuit telecomms (6) = AI core chamber + xenobio SW coldroom. Blue titanium tile (6) = bridge command pads.
- **Walls/windows**: titanium walls (200) + nodiagonal (43). 21 reinforced shuttle-window spawners form the hull arcs and the bridge's y=26 panorama; 8 plasma-reinforced spawners glaze the office interior and engine fuel bay. Window arcs everywhere are doubled with `poddoor/shutters/preopen` (23 preopen + 6 closed) — the ship's signature "glass with blast shutters" look.
- **Decals**: 3.93 per 10 tiles, and it's narrative grime, not random dirt: 115 dirt, 31 blood, 17 xenoblood/gibs, 7 oil, 9 glass shards, vomit, cobwebs. Concentrated in the fore (44) and aft (39) hallways, xenobio (35), robotics (23) — the "containment breach" trail.
- **Lighting**: 0.69/10 tiles (36 fixtures) — deliberately dark; 9 fixtures spawn broken (`light/broken` ×7, `small/broken` ×1, plus the smashed console), mostly fore hallway (4) and xenobio (2). 3 floor lights mark the AI core.
- **Clutter habits**: 2.74/10. Kirby plants ×10 (one dead, naturally), ~17 posters (lusty xenomorph and lamarr in a science officer's office, no_erp in the AI core), toys/plushies/figures, 10 loose radios — 5 of them stacked on one maintenance tile (32,8) — cigbutts, trash. Pixel-nudged atoms are rare (0.33/10); the notable pair is the twin shutter buttons at (6,7).
- **Identity in one line**: a pristine white-and-purple NT research vessel *after* the specimens got out — sterile lab tiling under blood trails, smashed glass, broken lights, and wooden barricades.

## 5. Modularization assessment

The hull merits conversion: it is large (521 floor tiles), has cleanly separable wings each behind 1–2 doors, and its identity (bridge + engine spine + AI core) survives without any single lab. Proposed slots (footprints include the room's own walls; sizes are WxH):

1. **Xenobiology wing** — bounds (2,4)–(11,19), ~10×16, 105 tiles. The obvious flagship slot: self-contained, own APC (9,12), own lockdown shutter grid. Variants: xenobiology (default), hydroponics/food bay (fixes "no kitchen"), virology, genetics/cloning, containment/brig.
2. **Robotics & mech bay** — (24,6)–(29,13), 6×8, 39 tiles. Variants: robotics (default), armory/security bay, cargo warehouse, mining refinery with ORM + furnace (fixes "miners with no facilities").
3. **Dorms** — (14,15)–(20,18), 7×4, 22 tiles. Variants: dormitory (default), medbay/surgery (fixes "no medical"), cafeteria/kitchen, crew quarters+. **Caveat**: contains the sole cryopod (14,16) and cryo console (15,17) — either relocate the pod to permanent hull (e.g. aft hallway) or mandate that every dorms-variant module ships its own pod, or the ship becomes unjoinable.
4. **EEPS office** — (21,21)–(29,25), 9×5, 30 tiles. Variants: command office (default), CIC/vault, VIP suite, records/library.
5. **Nanites annex** — (30,11)–(35,16), 6×6, 18 tiles. Variants: nanite lab (default), chemistry, server/telecomms room, small medbay.
6. **Maintenance pocket** — (30,5)–(35,9), 6×5, 17 tiles. Variants: junk stash (default), TEG/atmos annex, EVA/mining gear bay.

**Must stay permanent hull**: bridge (helm, ship's only pilot seat), engineering + the y=1 engine/SMES/PACMAN row (sole power chain and sole fuel bay), both hallway spines including the docking vestibule (21,1–5) and the mobile docking port, and the AI core (turret/vault infrastructure is hull identity). Keep the (31,5) space-exhaust pocket attached to permanent scrubber plumbing regardless of which module owns maintenance. Note the template already defines an unused `/area/shuttle/voidcrew/metis/cafeteria` (`metis.dm:95`) — a free, correctly-named area for a kitchen module.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **Shuttered window arcs with local buttons**: every exterior/interior window run pairs `spawner/structure/window/reinforced/shuttle` with `poddoor/shutters/preopen` under a named id, controlled from a button on the command table — `foreshutter` at (15,25), `rdshutter` at (25,22). Module standard should be: windows + preopen shutters + one button per id.
- **Hazard-pen lockdown design**: xenobio pens use fulltile windows + preopen shutters (`slimelock`) + brigdoor windoors + per-pen disposal outlets, plus a dedicated coldroom (freezer (7,5), high-volume siphon (4,4), `slimekill` shutter) — a complete, copyable containment kit.
- **Passive-vent space exhaust**: (31,5) is a plating pocket open to space on two sides, pipe-fed through the wall from the scrubber network — a zero-machinery waste-gas dump. Verified: N/W are walls, S/E are `template_noop` space. Cheap and effective.
- **Mixed propulsion**: 1 fueled plasma engine + 2 electrics gives a fuel-vs-power tradeoff instead of a single-mode drive.
- **Dual-layer atmos everywhere**: supply (layer 4) + scrubbers (layer 2) manifolds on ~80% of floor tiles; every room ≥4 tiles has vent+scrubber coverage (lint confirms). Do this in modules by default.
- **Environmental storytelling via damage**: pre-broken lights, smashed console frame + shards (19,25), broken grille with glass on the bridge-side (18,22), corpse spawners, barricades. Strong identity — but see the balance caveat below.

**Avoid:**

- **Template/map drift**: `/area/shuttle/voidcrew/metis/cafeteria` is defined in `metis.dm:95-97` but appears zero times in the DMM (verified by grep). Dead area definitions confuse exactly this kind of analysis; modules must keep template areas in sync.
- **Loose hostiles on the only spawn route**: 9 crew emerge from one pod at (14,16) into hallways containing an alien sentinel (12,7) and four hivebots ((16,6), (22,7), (22,13), plus (26,7)/(28,9) in robotics), with no medical beyond 2 medkits. If a module system adopts "infested" variants, gate mob count to crew size.
- **Core progression machines as loose boards**: the R&D chain physically cannot complete — protolathe is a bare board (25,6) — and the BEPIS, nanite programmer/hub, AI core, and AI upload are also boards. A ship whose defining department must be hand-built before use is a bold gimmick; never do it to a module's *primary* function.
- **Jobs without facilities**: 2 miner slots, zero ore-redemption (no ORM/furnace/vendor; silo (35,8) can't pay out); no medbay for 9 crew; no kitchen despite the cafeteria area. Every job slot in a module needs its toolchain present.
- **Furniture-locked loot tiles**: (32,9), (33,8), (33,9) are ringed on all four sides by crates/closets/walls (verified neighbor dump) — reachable only by climbing. Cramped even for a maint crawl.
- **Mis-mounted wall gear**: fire alarm `directional/north` at (22,23) has a random bookcase, not a wall, at (22,24). Lint's only confirmed mount defect.
- **Clutter stacks that read as accidents**: 5 identical `/obj/item/radio` on (32,8). One is flavor; five is a mapping slip.
- **Glazed-in machinery**: SMES and the plasma tank sit *on* fulltile window tiles ((13,2), (14,2), (16,2)). Interaction through glass works, but panels and cabling are sealed behind the window — keep maintainables touchable in modules.
- **Two door buttons on one tile**: (6,7) holds both `slimelock` and `slimekill` buttons, saved only by pixel offsets. Split controls for different systems onto separate tiles.
- **Shutter id hygiene**: ids (`foreshutter`, `rdshutter`, `slimelock`, `slimekill`) are bare strings local to this hull; in a modular system these collide across modules unless namespaced per slot.

**Lint false-positive notes** (verified against tiles): the "unreachable" tiles (12,1)/(14,1)/(16,1) are the thrusters themselves; (26,25) is an office window-shutter; (31,5) is the intentional exhaust pocket above. All eight "door has no clear through-path" warnings ((4,6), (7,25), (8,25), (15–18,26), (26,25)) are shutter-over-window stacks, a known heuristic blind spot. The "bare wall run (7,1)–(11,1)" is the exterior hull face between the engines — cosmetic at most.

## Vibe read (render pass)

Render: `ship_metis-1.png` + heuristic lit overlay (`ship_metis-1-lit.png`, no wall occlusion).

**Room-by-room mood**
- **The hull as a whole — sterile lab, post-incident.** The render sells the study's one-liner instantly: white titanium and purple accent fields underneath, and over them a continuous layer of dust smudges, blood trails, xenoblood, and glass. Crucially the grime is *directional* — it runs in trails along the hallways and pools at doorways — so the eye reads an event, not neglect. Hostile sprites (the dark sentinel silhouette near (12,7), hivebots standing among the benches in robotics) are visible in the composition like figures in a diorama.
- **Xenobiology wing — breached containment.** Purple pen fields behind windoor grids, wooden barricades thrown up mid-room, xenoblood and gibs, the blue-grid coldroom in the corner: the ship's disaster epicenter, and its most art-directed space.
- **AI core — profaned sanctum.** Dead center of the donut: green circuit tiles in a purple ring, turret domes at both flanks, skeletal remains on the floor, and the NO ERP poster deadpanning over it all. Reads as a reliquary the crew died defending — the strongest single room on any of the nine hulls.
- **Bridge — abandoned control.** Blue command pads, the smashed console frame with shards at (19,25): command interrupted mid-shift.
- **EEPS office — untouched vanity.** Purple carpet, wood furniture, smutty posters, fax: the one room that feels unscarred, which lands as dark comedy — the boss's office survived the incident intact.
- **R&D / robotics / nanites — interrupted work.** Empty frames, loose boards, Durand wreckage, a recharge bay with bots loitering in it: labs frozen mid-project, half crime scene and half construction site.
- **Engineering — the basement still hums.** Teal and orange pipe runs, glazed SMES row, PACMAN pair, CAUTION signage: the only zone where the machines outrank the story, quietly keeping the wreck alive.

**Light** — the heuristic overlay cannot reproduce the darkness the map intends: 36 fixtures with 9 pre-broken should play far gloomier in-game than the flat fullbright-ish overlay suggests (no occlusion, generous radii). Treat the render as palette/composition evidence only; the study's "deliberately dark" claim stands unverified but plausible, and the broken-fixture placement (fore hallway, xenobio) matches where the horror beats are.

**Camera moments**
1. The first walk: from the vestibule (21,2-4) into the aft hallway, blood trail underfoot, the alien sentinel silhouetted down the western corridor — every new spawn's opening shot, by design.
2. Inside the AI core (~17,11): green circuit floor, twin turrets, corpses, vault door — the ship's dark heart in one frame.

**Contradictions with the study** — none of substance; the lighting claim is merely untestable from this overlay (noted above). The narrative-grime, palette, and hostiles-on-the-spawn-route claims all verify visually.

**Rules for native-feeling modules**
1. Keep the caste palette: white titanium base, purple accent fields for science identity, blue only for command pads, circuit green reserved exclusively for the AI core. No other hull uses this scheme — do not import wood, carpet (office excepted), or colored trimlines.
2. Damage must tell the same story: grime and blood in trails and pools aligned to the containment-breach timeline, plus one micro-beat per module (a broken light, shards, a barricade, a corpse spawner) — never uniform dusting, and never pristine.
3. Hazard content ships the full containment kit (fulltile windows + preopen shutters on a namespaced id, windoors, disposal outlet, local lockdown button), and any added hostiles must be scaled to crew size and kept off the sole spawn-to-helm route.

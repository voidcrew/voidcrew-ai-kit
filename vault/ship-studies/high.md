# Ship Study — High-class Corporate Luxury Ship (ship_high.dmm)

Source files: `_maps/voidcrew/ships/ship_high.dmm` (24×40 TGM, 960 tiles, 373 keys), template `voidcrew/mapping/shuttles/high.dm`. Canvas is 285 `/area/template_noop` tiles + 675 hull tiles (490 floor, 185 wall per `high_stats.txt`; my parse confirms 93 `/turf/closed/wall` + 92 `/turf/closed/wall/r_wall` = 185). Coordinates are BYOND (x right, y up, origin 1,1 bottom-left).

## 1. Identity & role

- **Class/name:** `/datum/map_template/shuttle/voidcrew/high` — "High-class Corporate Luxury Ship" (`short_name = "High-class"`), defined in `voidcrew/mapping/shuttles/high.dm:1-5`.
- **Unlock cost:** `part_requirements = list(PART_CLASS_TRADE = 1)` — one Trade-class ship part (`PART_CLASS_TRADE = "trade"`, `code/modules/ship_purchase/ship_economy_database.dm:23`), i.e. the cheapest paid tier (compare kilo/luxembourg at 3 trade, hightide free).
- **Crew complement (9 slots, `high.dm:7-39`):** Chief Executive Officer ×1 (officer, `/datum/outfit/job/captain/corporate`), Chief Supply Officer ×1 (corporate QM), Corporate Security ×2, Contracted Engineer ×2, Business Associate ×3 (corporate assistant).
- **Docking port:** `/obj/docking_port/mobile/voidcrew/high` at **(24,26)**, east hull edge; `port_direction = 4` (EAST) in code, map instance `dir = 8` (`high.dm:43-46`).
- **Role & layout fit:** a corporate executive transport with trade capability. The top third is a panoramic command deck (bridge, CEO office, reception); the west middle is a boardroom suite; the east middle is the entrance hall + security checkpoint guarding the docking arm; dorms/cryo and a lounge-kitchen sit center; trade operations (cargo bay with `/obj/machinery/computer/voidcrew_cargo` at (4,7), ore redemption, autolathe, mining gear) and engineering occupy the south. It is a "space office tower" — vertically stacked, engines south, bridge north.
- **NPC ship doubling:** no. No reference to `ship_high` or `voidcrew/high` exists under `voidcrew/modules/npc_ships/` or anywhere in code/config outside `high.dm` itself (only hits are local runtime logs).

## 2. Systems inventory

**Command/spawn**
- Helm: `/obj/machinery/computer/helm` ×1, (10,39) bridge north row, named "Helm".
- Cryopods (spawn points): `/obj/machinery/cryopod` ×3 at (13,19), (16,19), (19,19) — dorms north wall. Pods self-register into the port's `spawn_points` (`voidcrew/modules/cryo/machine.dm:21`); joining picks a random pod (`voidcrew/edits/mobs/new_player.dm:142`), so pods are **not** consumed per player — 3 pods mechanically serve all 9 crew.
- Cryo oversight console: `/obj/machinery/computer/cryopod` ×1, (15,16) dorms.
- Other consoles: modular command console (7,32), engineering console (11,35), civilian consoles (7,36) & (11,37), civilian laptops ×2, fax "High Fax Machine" (5,34), holopad (9,38), intercoms ×2 ((6,32), (7,38)), cargo console (4,7).

**Propulsion & power**
- Engines: `/obj/machinery/power/shuttle_engine/ship/electric` — **7 objects on 6 tiles** at y=1: (7,1), **(8,1) ×2 stacked**, (9,1), (14,1), (15,1), (16,1). Two 3-wide clusters flanking a windowed catwalk strip at (11–12,1). The (8,1) stack is a genuine duplicate-object defect.
- SMES: `/obj/machinery/power/smes/engineering` ×5 — (7,2), (9,2), (14,2), (16,2) behind the engines, (9,6) mid-room — each with a `/obj/machinery/power/terminal` on the adjacent tile ((7,3), (9,3), (14,3), (16,3), (9,5)).
- Generation: 3× `/obj/machinery/power/port_gen/pacman/pre_loaded` at (8,2), (12,2), (15,2); fuel sheets uranium ×5 and plasma ×5 stacked together at (11,2). A `/obj/structure/reagent_dispensers/fueltank` sits far away at (5,13) in cargo (legacy/welding fuel; PACMANs burn sheets).
- Distribution: 103 `/obj/structure/cable` segments from the y=1–3 engine grid ship-wide.
- APCs: 10× `/obj/machinery/power/apc/auto_name/directional/*` — bridge (5,35), captain (4,27), boardroom (6,20), reception (7,28), main hall (11,20), hallway (15,23), security (19,21), dorms (16,16), cargo (4,11), engineering (10,7). Every named room has one.

**Atmospherics**
- Distro loop: fully hidden dual-layer smart manifolds — 83 supply `manifold4w/supply/hidden/layer4` + 84 scrubbers `manifold4w/scrubbers/hidden/layer2` segments under floors; 18 tiles carry the cable+supply+scrubber triple stack.
- Room endpoints: 11× `vent_pump/on/layer4` + 11× `vent_scrubber/on/layer2`, covering every major room; 11 air alarms; 7 fire alarms; 22 firedoors.
- Supply plant (engineering, y4–8, on `/turf/open/floor/engine` pad (13–18,7–8)): canisters air (13,8), O2 (15,8), N2 (17,8) → monitored outlet injectors (14,7), (16,7), (18,7) → pumps (13,6), (15,6), (17,6) → airmix mixer (15,5), O2/N2 filters (16,4), (18,4) → layer manifolds (12,4), (12,5); named siphon outputs "Air to Distro" (13,7), "O2 to Airmix" (15,7), "N2 to Airmix" (17,7); passive vent (20,4); bridge pipes (16,5). No gas miners — atmos is finite-stock (3 canisters).

**External access & EVA**
- External airlocks: exactly 2 — the cyclelinked docking pair (22,26) + (24,26), each with `cyclelink_helper`, enclosing a 1-wide tube (23,26–27) fitted with its own cycling vents (`vent_pump/layer2` (23,26), `vent_pump/siphon/layer4` (23,27)). The mobile port sits on the outer airlock.
- Cargo hatch: 3× `/obj/machinery/door/poddoor` "Cargo Bay Blast Door" id `corpcargobay1` at (3,8–10) on the west hull edge, each stacked with a `/obj/structure/fans/tiny` (the ship's only 3 atmos fans) + hazard stripes. A matching interior blast-door set id `corpcargobay2` at (9,8–10) (with firedoors) separates cargo from the engineering strip. Buttons on both sides: (3,10), (4,10) for set 1; (8,10), (10,10) for set 2.
- EVA/emergency gear: suit storage ×3 — mining/eva (7,9) cargo, atmos (12,6) engineering, standard (21,27) inside the docking arm; tank dispenser (11,11); fire-axe cabinet (16,3); extinguisher cabinet (11,19); medkits ×4 ((6,16), (11,31), (17,10), (19,16)). Mining kit: ore redemption (5,11), autolathe (3,13), 2× adv mining scanners/mesons/mini pickaxes/ore bags on racks (8,11–12), iron/glass ×50 (5,12).

**Defenses**
- No turrets, no weapons lockers. The entire "lockdown" is shutter-based: 41 exterior window cells carry `/obj/machinery/door/poddoor/shutters/preopen` id `chwindow` ("External Shutters"), all slaved to one "External Lockdown" button (8,38) on the bridge.
- Security checkpoint (18–22,20–25): 2 officer gear sets on tables (18,23–24) & (21,23–24) — sec belts, pepperspray, sechud sunglasses, combat boots/gloves, berets; `/obj/machinery/vending/security` (21,21); recharger (18,23); brig windoor (18,24); checkpoint shutters id `corpcp1` (14,21–22) and `corpcp2` (18,26–27) + window shutters id `corpseclockdown` ((18,23), (18,24), (19–21,25)) run from **three door-buttons pixel-stacked on one tile (19,24)**. Flavor weapon: russian revolver on the boardroom table (6,18).

**Missing/flagged essentials:** nothing build-critical — port, pods, helm, engines, SMES+gens, APCs, full distro all present. Thin spots: 3 EVA suits and a single external airlock pair for 9 crew; finite atmos stock; engine duplicate at (8,1).

## 3. Layout structure

Room zoning (area tiles incl. walls / floor tiles; bounds of area polygon):

| Room | Area path suffix | Bounds | Tiles (area/floor) | Function |
|---|---|---|---|---|
| Bridge | `high/bridge` | (3,29)–(13,40) | 100/82 | Command deck: helm row north, railed dais, conference table, fax/holopad |
| Captain's Office | `high/bridge/captain` | (2,23)–(6,31) | 45/24 | CEO suite: bed (3,30), captains closet (5,29), desk |
| Boardroom | `high/bridge/boardroom` | (1,14)–(9,23) | 79/52 | Long wood tables (4–6,16–19), west window (1,21) |
| Reception | `high/bridge/reception` | (7,24)–(11,28) | 25/20 | Wood-floored antechamber between office, hall, bridge |
| Main Hall | `high/hallway/main` | (7,15)–(12,24) | 28/26 | Central corridor spine |
| Entrance Hall | `high/hallway` | (13,21)–(24,31) | 77/61 | Arrival concourse + docking arm east |
| Security Checkpoint | `high/security` | (18,20)–(22,25) | 30/19 | Checkpoint on the docking path |
| Dormitories | `high/dorms` | (12,9)–(22,20) | 114/64 | Cryopods y19, wardrobe, lounge, kitchen (17–21,13–15), restrooms y10–12 |
| Cargo Bay | `high/cargo_bay` | (2,2)–(9,13) | 73/53 | ORM/autolathe/racks, west loading hatch |
| Engineering | `high/engineering` | (6,1)–(20,14) | 104/89 | Engines y1, SMES/gens y2–3, atmos plant y4–8, storage y9–11 |

**Topology:** strictly vertical — engineering/cargo (south) → dorms/lounge (mid) → command deck (north). One spine ties it together: from the docking arm (24,26) you cross the entrance hall westward, pass the security checkpoint shutters (18,26–27), enter the main hall at x≈12–14, then reception (8–9,24), then the bridge through twin command airlocks "Bridge" (8,29) & (9,29). Named glass doors "Main Hall" (12,21–22) and "Corporate Lounge" (12,15–16) connect the spine to the dorms wing.

**Adjacency choices:** the security checkpoint physically straddles the only route from the airlock to the rest of the ship (shutter-gated chokepoint) — appropriate for a corp ship with 2 officers. Captain's office touches both reception ("CEO's Office" (6,26)) and the bridge directly ("CEO's Room" glass airlock (5,31)). Cryopods sit deep in the dorms, so newly spawned crew walk out through the lounge toward the checkpoint. A falsewall at (20,20) hides a 1-tile secret passage between security and the dorms lounge ((20,19) is open black-carpet floor).

**Entry points:** the cyclelinked docking airlock (east, y26) is the only crew entrance; the cargo west hatch (3,8–10) is a poddoor loading port with fans, not a personnel door.

## 4. Visual language

- **Silhouette/hull:** a non-rectangular rounded-diamond/tower footprint carved out of `template_noop`; exterior shell is r_wall (92), interior partitions plain white wall (93). 45 fulltile reinforced window spawners form continuous **window arcs** — bridge north/west/east (y36–40, x4–13), captain west (x2), boardroom west (1,21), entrance hall east/south (y25–31), dorms east (21,14–15), engineering south (18–19,3–5); 41 of them carry the preopen `chwindow` shutters, so the hull reads as dark glass bands in the render.
- **Floor palette per zone (exact turf counts):** bridge = mixed luxury — blue neon 19, plain carpet 16, red neon 13, wood 12, stair turf dais (8–9,32–36); boardroom = red neon 39 + stellar 12 (conference-table inlay); captain & reception = wood (20 + 18); main hall & cargo = dark iron (24, 36); entrance hall = grey iron 28 + catwalk strips 8; dorms = bamboo 19 + black neon 15 + white iron 10 (restrooms/kitchen) + red carpet 6; security = red neon 15; engineering = bare plating 59 + engine-floor atmos pad 12.
- **Decals:** 2.14/10 tiles. Siding edge-trim sets in red (24), blue (12), white (9), wood (9) + corner pieces, used as room borders; hazard stripes ×11 (cargo pad (5–7,5–7), hatch (3,8–10)); bot pathing ×6 (5–6,11–13); diagonal-centre tile trim ×9 in the dorms lounge.
- **Lighting:** sparse and moody — 44 fixtures for 490 floor tiles (0.90/10): 30 tubes, 9 small (dorms pods row, engineering), 5 floor lights (boardroom (5,16),(5,19); bridge (11,36); hall (17,31),(22,31)). Stats confirm ~1 light per room minimum.
- **Clutter:** 2.55 items/10 tiles, office-themed — paper bins ×5, papers, pens/fountain pens, folders, clipboards, stamps on nearly every table; wardrobe sets (3 lawyer black, 3 lawyer purple, 5 black suits, white/burgundy/charcoal/checkered suits) in dorms cabinets; wine ×4, cigars, beer keg (6,13), donk pockets; posters incl. "High Class Martini", "NO ERP", contraband lusty xenomorph; 1.24 pixel-nudged atoms/10 tiles (wall gear + the (19,24) button stack).
- **Identity:** "NT corporate tower in space" — neon carpets and wood offices up top, utilitarian plating below, glass everywhere the executives are. Density is moderate (2.03 objects/floor tile) with furnishing concentrated in the command deck and boardroom.

## 5. Modularization assessment

This hull **merits conversion**: it is mid-size (490 floor tiles), has cleanly bounded rooms with per-room APC/vent/scrubber coverage, and its rooms are thematically swappable "corporate facilities". Reference pattern: `/obj/modular_map_root/ship_upgrade` + `/obj/modular_map_connector` on `/area/template_noop` (`_maps/voidcrew/ships/ship_scarab_a.dmm`, `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`). Note the hull already uses `template_noop` as its exterior fill, which matches the module-anchoring convention.

Candidate slots (bounds are current area polygons, WxH):

1. **Boardroom suite** — (1,14)–(9,23), 9×10. Self-contained (APC (6,20), vent (4,13)/(3,15), scrubber (2,22), own west window). Variants: boardroom (current), ballroom/casino, briefing theater, chapel. Interface: "Boardroom" door (6,22) + "Main Hall" doors (12,21–22) side.
2. **Dormitory wing** — (12,9)–(22,20), 11×12. Largest residential block. Variants: crew dorms+cryo (current), passenger suites, hydroponics, gym/medical. **Constraint:** it holds the ship's only cryopods (13–19,19) and cryo console (15,16) — either the y19 pod row stays permanent hull, or every variant must supply ≥1 pod. Kitchen (17–21,13–15) and restrooms (13–17,10–12) could instead be carved out as a separate service sub-module.
3. **Cargo bay** — (2,2)–(9,13), 8×12. Variants: mining ops (current: ORM/autolathe), trade depot, hangar, secure vault. Constraint: the west hatch column (3,8–10) with fans + the hazard pad are hull-edge features; a module must preserve or deliberately replace the hatch.
4. **Security checkpoint** — (17,20)–(23,25), 7×6. Position is fixed by the docking chokepoint (corpcp shutters at (18,26–27) gate the only path), but contents are swappable: checkpoint (current), customs office, armory, small brig, medical triage.
5. **Captain's office** — (2,23)–(6,31), 5×9. Variants: CEO suite (current), owner stateroom, office+bar. Keep its bridge door (5,31) as the interface.

**Must stay permanent hull:** bridge (3,29)–(13,40) — helm (10,39), command console (7,32), the `chwindow` lockdown button (8,38); reception + main hall spine (7,15)–(12,28) — the only north–south route; the entire engineering block (6,1)–(20,14) — engines y1, SMES/gen grid y2–3, atmos plant y4–8 and the layer-manifold trunks (12,4–5); the docking arm (21,24)–(24,28) — mobile port (24,26), cyclelinked airlocks, standard SSU (21,27); entrance hall (13,21)–(24,31) as the docking concourse.

**Conversion caveats:** the rounded silhouette means module rectangles overlap noop margins differently per row (e.g. slot 1's west edge is the hull arc at x1–2); exterior slots inherit `chwindow` shuttered window cells whose lockdown wiring is global; and the hidden layer2/layer4 manifolds + cables run under nearly every floor (18 triple-stack tiles), so modules must either keep the trunk lines or the conversion needs a per-module pipe/cable overlay.

## 6. Patterns worth copying / anti-patterns

**Copy**
- *Cyclelinked docking pair with dedicated cycling vents* — (22,26)+(24,26) with helpers and tube vents (23,26–27): a real two-door airlock, plus a standard SSU (21,27) one step inside the entrance.
- *One global lockdown id* — 41 exterior shutters on id `chwindow` + a single bridge button (8,38): cheap, instant, ship-wide shutter lockdown.
- *Cargo hatch done right* — poddoors + tiny fans + hazard stripes on the hull edge (3,8–10), duplicated interior blast doors (9,8–10), and paired buttons inside and out ((3,10),(4,10) / (8,10),(10,10)).
- *Compact, legible atmos plant* — canister → monitored injector → pump → mixer/filter → named distro outputs, all on a visually distinct engine-floor pad (13–18,7–8).
- *Hidden dual-layer manifolds everywhere* — full-room atmos coverage (11+11 endpoints for 490 tiles) with zero visible pipes; per-room `auto_name` directional APCs in all 10 rooms.
- *Job↔facility match* — 2 engineers get a real engine+atmos room, the QM gets cargo + trade console, the CEO gets office/command console/fax; no job lacks a workplace.

**Avoid (verified defects)**
- *Stacked duplicate machinery* — two `/obj/machinery/power/shuttle_engine/ship/electric` on (8,1) (7 engine objects on 6 tiles).
- *Sealed dead pockets* — (3,3), (4,3), (3,4), (3,5) form a 4-tile room with no door, one tile carrying `/obj/effect/mapping_helpers/broken_floor`; (5,2) is a 1-tile pocket. Both are walled by r_walls and `template_noop` — dead weight that also distorts per-room area accounting.
- *Pod count vs crew size mismatch* — 3 cryopods for 9 slots only works because joining picks a random registered pod (`new_player.dm:142`); thematically thin, and a trap if a module variant assumes pods gate capacity. Related: only 3 EVA suits for 9 crew on a hull ringed with glass.
- *Pixel-stacked buttons* — three door buttons (`corpseclockdown`, `corpcp1`, `corpcp2`) crammed on (19,24); functional but fragile and unportable into modules.
- *Legacy id soup* — `corpseclockdown`, `corpcargobay1/2`, `corpcp1/2`, `chwindow` are inherited, non-namespaced ids; button/shutter ids are map-global, so combining modules from different hulls risks collisions. Module content should use hull-prefixed ids.
- *Floating wall-mount* — extinguisher cabinet (11,19) faces south onto open floor (11,18) (real defect). By contrast, lint's firealarm flags at (13,14) and (16,24) are false positives: both are `/directional/east` types overridden to `dir = 8` (west) and do have walls at (12,14)/(15,24) — a reminder that lint must honor map dir overrides, not type paths.
- *Odd legacy placement* — fueltank at (5,13) in cargo, far from the PACMAN row (8,2),(12,2),(15,2) it nominally serves; air alarm (20,21) mounted on a falsewall (works while closed, floats when the secret door opens). The falsewall itself (20,20) is a deliberate, copy-worthy secret passage — the mount on it is not.
- *Lint false-positive classes confirmed on this hull* — the 28 "door has no clear through-path" warnings are overwhelmingly the exterior shutter+window cells (e.g. (5,37), y40 bridge arc, (17–22,30–31) hall arc), which are window bays, not walkable doors; and "unreachable pockets" at (7,1)/(14,1) are just dense engine tiles.

## Vibe read (render pass)

From `data/minimaps/ship_high-1.png` + heuristic lit overlay `ship_high-1-lit.png` (no wall occlusion).

- **Bridge (top deck, (3,29)-(13,40))** — executive penthouse. The neon/carpet mix renders near-black, so command reads as a dark, hushed suite: railed dais with stair turf climbing to the helm row, conference table, fax and holopad, all wrapped in the continuous (shuttered) window arc. Going for: power, quiet, altitude — the least cluttered floor of the tower, which itself signals status.
- **Boardroom ((1,14)-(9,23))** — "the deal went long." Long dark table runs flanked by chairs, floor lamps at (5,16)/(5,19) as intimate light sources, and paper scatter everywhere — folders, pens, loose sheets, an armchair, and the revolver lying on the table at (6,18). The render's paper-strewn darkness gives it a noirish, late-night-negotiation mood the study's inventory only hints at.
- **Captain's office + reception (west, wood floors)** — warm wood paneling in an otherwise cool hull; the executive-comfort pocket between bridge and boardroom.
- **Entrance hall + security checkpoint (east, (13,21)-(24,31))** — airport concourse: gray iron with catwalk lanes and red siding trim funneling arrivals from the docking arm straight into the shutter-gated checkpoint. Institutional, surveilled, deliberately unwelcoming compared to the floors above; the red-neon checkpoint floor marks the ship's one hard boundary.
- **Dorms + lounge ((12,9)-(22,20))** — corporate retreat after hours: black neon carpet and bamboo, a green sofa, suit wardrobes, the "NO ERP" poster legible on the render, and the three cryopods glowing green along the y19 wall like amenities. The white-tiled kitchen and restroom pocket beside it is clean hotel-service space.
- **Cargo bay ((2,2)-(9,13))** — logistics floor: dark iron, crates, yellow bot lanes and the big black hazard-bordered pad at (5-7,5-7), which reads on the render like a painted loading square — graphic and purposeful. No luxury pretensions down here.
- **Engineering (south, (6,1)-(20,14))** — the boiler room: bare plating, engine row along y1, and the color-coded atmos plant (blue/cyan/yellow canisters, red/blue/purple pipe runs) that is the most colorful thing on the ship — the tower's guts, kept in the basement.

**Camera moments:** (1) climbing the bridge dais stairs (8-9,32-36) toward the helm under the panoramic arc — the penthouse ascent. (2) the boardroom table run at (4-6,16-19): lamplight, scattered papers, and a revolver — one frame of corporate menace.

**Contradictions with study:** none — §4 already predicted the "dark glass bands" render. One tonal refinement: "Corporate Luxury" suggests bright opulence, but the render's neon carpets read near-black; this hull's luxury is dark, muted, banker's-office luxury, and the only saturated color aboard is in the basement pipework and the concourse warning trim. Module authors should aim for sombre wealth, not gloss.

**Rules for module authors:**
1. Material hierarchy is vertical and non-negotiable: wood/carpet/neon on the command decks, plain and dark iron with siding trim on the mid decks, bare plating only below y14. A module must dress to its deck's station.
2. Clutter is white-collar: papers, folders, pens, stamps, wine, cigars on tables; suits in wardrobes. No industrial grime, tools or dirt above the engineering deck — and one discreet vice or menace prop (revolver, contraband poster) per room is on-brand.
3. Exterior walls carry the continuous window arc with `chwindow`-family shutters, and room edges use colored siding trim as borders; new door/shutter ids must be hull-prefixed — the existing `corpcp*`/`chwindow` id soup is the documented hazard.

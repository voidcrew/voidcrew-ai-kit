# Ship Study — Toolbox-class Salvage Vessel (ship_pirate_grey.dmm)

## 1. Identity & role

- **Class/name:** "Toolbox-class Salvage Vessel" (`short_name = "Toolbox-class"`), template `/datum/map_template/shuttle/voidcrew/pirate_grey` at `voidcrew/mapping/shuttles/pirate_grey.dm:5`. Flavor: former Nanotrasen assistants turned pirates — "The Grey Tide rises."
- **Unlock cost:** `part_requirements = list(PART_CLASS_MISC = 1)` — one MISC-class ship part, the cheapest tier (same as `boyardee.dm`, `honk.dm`).
- **Crew (template `job_slots`):** 6 total —
  - 1× **Tide Leader** (`officer = TRUE`, `JOB_CAT_COMMAND`, outfit `/datum/outfit/job/captain/greytide`)
  - 5× **Tider** (`JOB_CAT_ASSISTANT`, outfit `/datum/outfit/job/assistant/greytide`)
  - Both greytide outfits are just an ancient grey jumpsuit + black sneakers (`voidcrew/modules/outfits/pirate_factions.dm:81-90`) — deliberately no-gear.
- **Doubles as an NPC ship:** yes. `/obj/structure/overmap/ship/npc/pirate/grey` uses this exact template (`shuttle_template = /datum/map_template/shuttle/voidcrew/pirate_grey`, `voidcrew/modules/npc_ships/code/faction_pirates/faction_pirate_ships.dm:124-157`): NPC crew 3–5 greytide troopers (captain + melee/ranged), boarding pods 2–5 enabled, deliberately weak flight stats (`speed_limit = 0.4`, `thrust_power = 0.25`), negotiation demand 200–5000.
- **How the layout serves the role:** this is a mobile pawnshop/loot-hoard. The hull carries a pirate selling pad (`/obj/machinery/piratepad` (23,12) + `/obj/machinery/computer/piratepad_control` (23,13)), a `/obj/machinery/shuttle_scrambler/ship_siphon` (19,15) for bleeding victims, and a full pirate combat suite (§2). The interior is one big open warehouse for stacking stolen crates. The derelict, filthy fit-out *is* the fantasy: a flying maintenance tunnel crewed by assistants.
- The template has **no** `has_upgrade_slots` / `upgrade_slot_ids` — not yet modular.

## 2. Systems inventory

Verified by full TGM grid expansion (map is 27×17; hull occupies x1–25, `template_noop` fills x26–27 and edge tiles).

- **Mobile docking port (1):** `/obj/docking_port/mobile/voidcrew/pirate_grey` at **(1,4)**, sitting on the starboard external-airlock tile, west face. Map instance overrides `port_direction = 2`, `dir = 4` (template default: `port_direction = 8`, `preferred_direction = 4`). Quirk: the ship docks engine-first — docking port and thrusters are on the same (west) face.
- **Spawn points — CRITICAL:** **zero `/obj/machinery/cryopod`** (0 matches in the DMM). Crew spawn in voidcrew is cryopod-only (`voidcrew/modules/cryo/machine.dm:18-21` registers pods into `port.spawn_points`), and the join menu hard-blocks ships with none: `"That ship has no spawn points available."` (`voidcrew/edits/mobs/ship_join_menu.dm:107`). What the map has instead is **6 ghost-role sleepers** `/obj/effect/mob_spawn/ghost_role/human/pirate/grey/shitter` (rank "Tidemaster", non-dense, `code/modules/antagonists/pirate/pirate_roles.dm:141`) at **(4,9), (5,16), (13,4), (15,16), (22,4), (24,9)** — these serve the NPC/ghost-role life, not player jobs. Also 1 vestigial `/obj/effect/landmark/start/hangover` at (6,14). **As mapped, the player-purchased hull is unjoinable despite offering 6 job slots.**
- **Helm/ship consoles:** `/obj/machinery/computer/helm` at **(18,14)** (1 total); `/obj/machinery/computer/camera_advanced/ship_combat{dir=1}` at **(19,12)** for the weapon systems; `/obj/machinery/computer/atmos_alert` at (6,5); `/obj/machinery/computer/security/telescreen/entertainment` at (11,3).
- **Engines/thrusters:** 7× `/obj/machinery/power/shuttle_engine/ship/electric{dir=4}` at **(2,6)–(2,12)**, 2× `/propulsion{dir=8}` at **(2,2), (2,16)**, 2× `/heater{dir=8}` at **(3,2), (3,16)** — a full-width engine nacelle on the west face.
- **Power chain:** 7× `/obj/machinery/power/smes/full` at **(3,6)–(3,12)** (on airless plating, each behind a west-facing reinforced window spawner — the "SMES gallery"); 1× `/smes/magical` (21,11); 1× `/smes/ship` (21,8). Generation: 3× `/power/port_gen/pacman/pre_loaded` at **(4,8), (7,12), (9,2)** and 1× `/pacman/super` at **(17,11)** — plasma-fueled (30-sheet plasma stack at (8,2), fueltank at (16,13)). 9× `/machinery/power/terminal` (7 lining x=4, y6–12 opposite the SMES bank; (20,8), (20,11) feeding the two east SMESes); 87 cable tiles. **APC: exactly 1** — `/machinery/power/apc/auto_name/directional/north` with a bluespace-battery cell + cut-AI-wire helper at **(15,13)**; 2 spare APC electronics sit as loot on a table at (21,10). One APC for the entire 383-tile single-area hull (see §6).
- **Atmospherics:** distro source `/machinery/atmospherics/components/tank/air` at **(11,16)**; 39 supply-pipe tiles, 25 scrubber-pipe tiles (layer4/layer2 manifolds underfloor). Vents: 3× `/vent_pump/on/layer4` at **(7,15), (10,7), (14,10)** + 3× `/vent_pump/on` at **(2,4), (2,14)** (airlock vestibules) and **(20,4)** (bathroom) — i.e. only 3 supply vents serve the ~205-tile main hall. Scrubbers: only **2** `/vent_scrubber/on/layer2` at **(8,9), (21,12)**. Canisters: 4 empty (4,12), (8,5), (9,13), (9,14); 2 air (4,5), (16,2); 1 oxygen (7,16); 9 portables connectors; 1 trinary filter (9,15); 1 meter (4,14). Air alarms ×3: **(16,13)** (with `all_access` helper), **(21,9)**, **(23,6)** — the last is inside the sealed vault wing (§3) and useless. Fire alarms ×2: (11,16), (19,12).
- **External airlocks (2):** `/obj/machinery/door/airlock/external/glass/ruin` at **(1,14)** (`id_tag = "pirateportexternal"`) and **(1,4)** (`id_tag = "piratestarboardexternal"`) — **both on the west face** despite the port/starboard names. Each has a `cyclelink_helper{dir=4}` (no second door shares either id — single-door cycling), `cutaiwire`, and `/obj/structure/fans/tiny`. Vestibule tiles (2,14)/(2,4) are `pod/dark` floor with vent pumps and `caution/stand_clear` decals.
- **EVA/emergency gear (scattered, no EVA room):** 6× `/obj/item/clothing/head/helmet/space/eva` + 7× firefighter firesuits loose on floors/racks — e.g. (6,15), (5,9), (16,16), (23,8), (21,4), (13,3); 7 flashlights + 1 flashdark (14,9); 1 emergency toolbox on a rack at (14,5) — which is furniture-locked and unreachable without climbing (§6); box of mixed lights at (13,12).
- **Defenses/offense:** 4× `/obj/machinery/ship_combat/laser_turret` at **(1,6), (1,12), (21,2), (21,16)** (all exterior/airless); 1× `/missile_launcher` at **(18,17)** (1-tile exterior blister, sealed); 2× `/shield_generator` at **(24,11), (24,12)**; 1× `/cloak_device` **(22,13)**; 1× `/interdictor` **(24,8)**; 4× `/obj/machinery/porta_turret/syndicate/pirate` at **(1,3), (1,15)** (embedded in rust walls flanking the airlocks), **(10,17)** (on a wall), **(11,1)**. Note: shields/cloak/interdictor are all inside the sealed east wing (§3).
- **Flagged missing/weak essentials:** no cryopods (blocker, above); single APC + single area; 3 vents / 2 scrubbers for the whole hull; disposal stub (19 segments + delivery decals, **no disposal bin**); plumbing stub (`/obj/machinery/duct` at (16,5), (20,6)–(23,6) + plumbed dispenser (15,5)) that dead-ends inside the sealed wing.

## 3. Layout structure

One area type covers everything: `/area/shuttle/voidcrew/pirate_grey` = 383 tiles; the four subareas defined in `pirate_grey.dm:40-54` (bridge/cargo/commons/engineering) are **never used** on the map. Two tiles carry a hand-patched `requires_power = 0` area var-edit: (11,16) and (13,12). Flood-fill (walls/windows/grilles/dense machinery blocked, doors passable) gives: a **205-tile main region**, a **sealed 11-tile east wing**, two 1-tile furniture-locked pockets, and exterior catwalk slivers.

| Zone | Bounds (x,y) | ~Tiles | Function |
|---|---|---|---|
| Engine nacelle (exterior, airless) | x1–3, y2–16 | ~40 incl. walls | 7 electric thrusters + 2 propulsion + 2 heaters (x2–3); SMES gallery (3,6–12) behind glass; standable catwalk slivers (1,7–8), (1,10–11), split by a 1-tile gap at (1,9); **reachable only by EVA** out the airlocks |
| Main hall / cargo hold | x4–16, y6–16 | ~110 | Open warehouse: 3 PACMANs, crate/rack/closet spawners, distro tank (11,16), APC core (15,13), canister cluster x8–9 y13–15, steam-vent spawners |
| Bridge nook | x17–19, y11–15 | ~12 | Helm (18,14), combat camera console (19,12), ship siphon (19,15), engineering-manuals rack (19,11); **no door** — open elbow of the hall, backed by walls at y16/x17 |
| SW games corner | x5–6, y2–5 | ~8 | 2 bar stools (5,3), (6,3); 2 arcade spawners (5,2), (6,2); atmos-alert console (6,5) |
| South wooden den | x10–13, y3–5 | ~12 | Wood floor, stools (10,4)–(12,4), wood tables (12,5), entertainment telescreen (11,3), **boozeomat embedded in wall (13,5)**, ghost-sleeper (13,4) |
| SE dorms + washroom | x17–22, y2–5 | ~16 | 2 beds (17,3), (18,3); toilet+sink+mirror+vent (20,4) behind airlock "Toilet Unit 2" (10,9)... the *second* toilet is (11,9) with lock button; silver airlock (19,4) whose north side is a wall (decorative divider); EVA pile (21,4); chem-master board in machine frame (18,5) |
| SE sealed nook | x14–16, y2–5 | ~6 | Space heater (15,2) + air canister (16,2) sealed behind broken grille (15,3) and r_walls — deconstruction-only access |
| **East vault wing — SEALED** | x19–24, y6–13 | 11 walkable | Pirate pad (23,12) + control console (23,13), cloak (22,13), 2 shield gens (24,11–12), interdictor (24,8), EVA suits (23,8), air alarm (23,6), ghost-sleeper (24,9). Bounded by walls and tinted reinforced windows (22,8), (22,11); pad/console usable only diagonally from the nook at (22,12) |
| Exterior blisters | (18,17); x1 slivers | — | Missile launcher (18,17) sealed 1-tile pocket; thruster catwalk |

- **Corridor topology:** none. It is an open-plan squat — one big hall with furniture archipelagos; all "circulation" cuts through the warehouse. The only internal doors are the two toilet airlocks ((10,9) "Toilet Unit 2" + lock button (11,9); bathroom open) and the decorative silver airlock (19,4).
- **Entry points:** both external airlocks on the west face — (1,4) is the "main" door (docking port, turret-guarded), (1,14) the EVA door. Interior flow: airlock → vestibule (2,4)/(2,14) → straight into the hall.
- **Adjacency choices:** bridge elbow touches the hall (fast helm access, zero security); den touches dorms across the hall; vault wing deliberately touches nothing — it is the "treasure room" you look at through tinted glass.

## 4. Visual language & vibe

### (a) Inventory

- **Floor palette (279 floor tiles):** plating 173 + airless plating 25 + rust plating 8 (~74% — bare metal is the default); iron 43 + dark iron 8 + dark corners 3 + 1 showroom tile (~20%, used for "built" spots: bar counter, bridge, vault walkway); wood 11 (the den only); pod-floor 7 (airlock vestibules).
- **Walls (104):** rust wall 41 + rust r_wall 17 (56% rusted) vs plain wall 35 + r_wall 11 — the rust reads as "hull is corroding".
- **Decals (5.41/10 tiles):** 62 dirt cleanables, 22 `burnt_floor` + 11 `broken_floor` helpers + 4 `broken_flooring` structures, yellow warning trimlines ringing the engine nacelle and exterior blisters, neutral fourcorners/half tiles and stripes parceling the hall into "lots", delivery decals under the disposal stub.
- **Lighting (0.39/10 = 11 fixtures):** exclusively `/obj/machinery/light/small` directional bulbs — 4 north, 3 south, 3 west, 1 east. No full tubes anywhere. One light switch (19,8). This is a deliberately *dim* ship; consoles, arcades and the boozeomat do much of the practical lighting.
- **Clutter (6.31/10):** 27 maintenance-loot spawners, 19 trash spawners, 10 crate + 6 closet + 6 tank-holder + 6 steam-vent structure spawners, 8 toolbox spawners (of course), 7 costume spawners, 9 coffee cups, 7 flashlights, 3 flash assemblies, 9 posters (3 of them contraband "missing gloves"), graffiti, cobwebs. Flora: exactly 2 kirbyplants. Pixel-nudged atoms 0.36/10 (stacked manuals at (19,11), offset APC boards (21,10)).
- **Density character:** 2.59 objects per floor tile — hoarder-tier; the stats' top stacks are the SMES gallery, dirt piles, and crate spawners.

### (b) The read

- **Main hall — "derelict pawnshop."** Bare plating, dirt, burnt and broken floor patches, crates and loot spawners shoulder to shoulder with humming PACMANs. The yellow fourcorner "lot" markings turn the floor into parking spaces for stolen goods. Mood: lived-in hoard; the color story is grey-on-grey with rust edges, punctuated by whatever the random spawners roll — the chaos *is* the palette.
- **South den — the one corner anyone cares about.** The only wood floor on the ship, stools pulled up to wood tables, a telescreen, and a boozeomat jammed into the wall like it was crowbarred out of a station bar and welded in here. Still filthy (coffee cups, dirt), but this is where the Tide actually *lives*. Warm-by-contrast: wood brown against rust grey.
- **SW games corner — dive-bar rec room.** Dark-iron floor, two bar stools, two arcade cabinets, dim single bulbs. Martial-tinged clutter (gas-mask sign, atmos console) sells "paramilitary frat house".
- **Bridge nook — stolen command.** Dark iron, a single red half-tile under the helm (18,14), engineering manuals stacked on a rack, the siphon behind the captain's chair. It tries to look serious and can't — which is the point.
- **Dorms/washroom — crash pads.** Two bare beds on plating with random bedsheets; a surprisingly complete little bathroom (toilet, sink, mirror, its own vent and lock) that is the most "domestic" 2 tiles on the ship, next to a chem-master board in a bare machine frame — someone's meth-lab project.
- **Vault wing — the trophy case.** Seen only through tinted glass: shield generators, cloak, interdictor and the loot pad glowing in the dark behind warning signs. Oppressive, covetous — the ship's treasure room and its best composition.
- **Camera moments:** (1) Stepping out the airlock onto the west catwalk — seven thrusters and seven SMESes behind glass in one long gallery, warning trimlines underfoot, space behind you. (2) The hall at night-light level: islands of rolled random loot under 11 small bulbs, with the vault's tinted windows faintly glowing at the back. (3) The uranium table (18,9): 50 sheets of uranium in ten neat stacks next to a telecrystal prod (18,8) — pure greytide still-life.
- **Rules for module authors (must-follow to feel native):**
  1. **Stay poor:** plating floors and rust walls are the default; finished tile/wood appears only in small "cared-for" corners, and anything nice must look *stolen* (contraband posters, mismatched warning signs, wall-embedded machines).
  2. **Stay dim:** small directional bulbs only, no full tubes; let corners go dark and let machines/vendors glow.
  3. **Clutter via spawners, not placement:** mess should come from maintenance/trash/crate spawners plus dirt/burnt/broken floor helpers — never clean, never symmetrical, never hand-polished.

## 5. Modularization assessment

The hull merits conversion, with one precondition: **fix spawns first.** Zero cryopods makes the player ship unjoinable today (§2); any modular pass that doesn't add pods (or mandates a cryo module for a 6-slot ship) converts a broken hull. Second precondition: **unseal the east wing** (one door in the x19–22 y6–7 wall band) or accept that every module placed there is decorative. Third: **split the single area** — the `.dm` already defines unused `/bridge`, `/cargo`, `/commons`, `/engineering` subareas (`pirate_grey.dm:40-54`); modular conversion is the natural time to apply them.

The open-plan hall is actually ideal slot territory: big rectangular furniture archipelagos, no corridors to preserve. Reference module footprints in-repo: scarab uses 3×4 to 8×6 (`_maps/voidcrew/ship_modules/scarab/*.dmm`), anchored by `/obj/modular_map_root/ship_upgrade` with a `key` (e.g. `ship_scarab_a.dmm:344`).

Proposed slots (bounds in current-hull coordinates):

| Slot | Bounds | Size (WxH) | Current contents | Candidate module variants |
|---|---|---|---|---|
| A "den/mess" | x10–13, y3–5 (pad to 5×4) | 5×4 | Wood den, boozeomat wall, telescreen | Bar/mess (current), kitchen (plumbed dispenser at (15,5) adjacent), dormitory, hydroponics corner |
| B "rec corner" | x4–7, y2–5 (pad to 4×4) | 4×4 | Bar stools, 2 arcades, atmos console | Arcade/rec (current), gym, chapel (nullrod knife (9,9) as seed), library |
| C "dorms/services" | x17–22, y2–5 | 6×4 | 2 beds, washroom, EVA pile, chem frame | Dorms+washroom (current), **cryo bay (the spawn fix)**, medbay (chem-master board seed), brig |
| D "vault wing" | x19–24, y6–13 | 6×8 | Pirate pad, cloak, shields, interdictor | Loot vault (current, unsealed), armory, shield/cloak bay, trophy hall; pad+console adjacency must be preserved or the pad relocates into the hull |
| E "north cargo strip" | x9–16, y13–16 | 8×4 | Canisters, distro tank (11,16), racks, ghost sleepers | Cargo racks (current), atmos/engineering annex (tank already here), secure armory, smuggling hold |

**Must stay permanent hull:** the west engine nacelle (x1–3: thrusters, heaters, SMES gallery, catwalk), the docking spine (both airlocks + docking port (1,4) + x4 terminal wall), the bridge elbow (helm (18,14), combat console (19,12), siphon (19,15)), the APC core (15,13) and main cable/pipe trunks, and the hull silhouette itself. Note the hull currently has **no sole cryopod to preserve** — that shortage is the conversion's first job, not a constraint.

If the program judges this hull too joke-tier to convert: harvest (i) the engine-nacelle gallery (thruster column + SMES-behind-glass on airless plating) as an engineering module for other ships, (ii) the wall-embedded-boozeomat wood den as a bar module, and (iii) the tinted-glass vault as a "secure bay" module pattern.

## 6. Patterns worth copying / anti-patterns

**Worth copying:**

- **Engine gallery silhouette:** SMES row (3,6–12) behind west-facing reinforced window spawners on airless plating, thrusters outside that — the whole power train is visible from space and reads instantly. Airless turf as the "this is exterior" signal.
- **Airlock kit:** external glass ruin airlock + `cyclelink_helper` + `cutaiwire` + `/obj/structure/fans/tiny` + stand-clear decals and a vestibule vent (both (1,4) and (1,14)) — copy wholesale into module airlocks.
- **Spawner-driven clutter:** 27 maintenance + 19 trash + 10 crate spawners mean the ship restocks differently every round — the right way to fill cargo/commons modules.
- **Wall-embedded vending:** boozeomat on a `/turf/closed/wall` at (13,5) serving the den — cheap, characterful, zero floor cost.
- **Count parity:** 6 ghost-role sleepers vs 6 job slots — the mapper did count heads; the *type* of spawn is what's wrong (below).
- **Non-dense ghost sleepers** (`density = FALSE`, `pirate_roles.dm:141`) — they never block a tile.

**Anti-patterns (all verified against the map/code):**

- **No cryopods, 6 job slots → unjoinable player ship.** 0 `/obj/machinery/cryopod` in the DMM; join menu blocks on empty `spawn_points` (`ship_join_menu.dm:107`). The headline defect.
- **Sealed functional wing:** the 11-tile east vault (x19–24, y6–13) has *no door* — pad, pad console, cloak, both shield generators, interdictor, an air alarm and one ghost-sleeper (24,9) are all inside; console/pad usable only diagonally from (22,12), and anyone spawning at (24,9) must smash a tinted window (22,8)/(22,11) to leave. Don't seal rooms that contain required machinery.
- **One area, one APC:** 383 tiles on a single `/area/shuttle/voidcrew/pirate_grey` with one APC (15,13); the `.dm` defines four subareas the map never uses; two tiles ((11,16), (13,12)) got ad-hoc `requires_power = 0` var-edits instead of area work. Modules will need real area boundaries.
- **Legacy id collisions / dead ids:** toilet door + button use `id = "Arrivals_Toilet2"` ((10,9), (11,9)) — tgstation arrivals-station leftovers; 6 preopen shutters with `id = "silverbridge"` ((9,17), (12,17), (13,17), (10,1), (12,1), (13,1)) have **no matching button anywhere** — untoggleable decoration on the outer hull edges. Airlock ids claim "port"/"starboard" but both doors are on the same west face.
- **Buried/blocked maintainables:** emergency-toolbox rack at (14,5) is furniture-locked (walls + crate (14,4) + plumbed dispenser (15,5) on all four sides — lint confirmed by eye); space heater + air canister at (15,2)/(16,2) sealed behind a broken grille (15,3); magical SMES (21,11) and `/smes/ship` (21,8) hemmed in by walls and tables; the spare APC boards are table loot (21,10).
- **Floating wall-mounts (real, lint-verified):** light + gas-mask sign at (6,5) face open floor (6,6); bathroom light at (20,4) faces open floor (20,3); electric-shock sign at (20,11) faces open floor (20,12); door button at (11,9) faces open floor (11,8). (The lint's stool/chair "no wall" notes are false positives — stools don't wall-mount; the bare-wall run at x25, y8–12 is exterior filler, cosmetic only.)
- **Half-finished networks:** 19 disposal segments + delivery decals with no disposal bin; plumbing ducts (16,5) → (20,6)–(23,6) that dead-end inside the sealed wing; 3 supply vents + 2 scrubbers for a ~205-tile hall, and one of the three air alarms (23,6) sits in the sealed wing doing nothing.
- **Vestigial landmarks:** `/obj/effect/landmark/start/hangover` at (6,14) — station-trait leftover with no function on a ship.


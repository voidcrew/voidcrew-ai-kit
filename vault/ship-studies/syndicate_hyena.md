# Ship Study — Hyena-class Wrecking Tug (ship_syndicate_hyena.dmm)

## 1. Identity & role

- **Class:** Hyena-class Wrecking Tug (`/datum/map_template/shuttle/voidcrew/hyena`, `voidcrew/mapping/shuttles/syndicate/hyena.dm`). Syndicate-flavored salvage tug: a wrecking crew that cuts into derelicts and drags the loot home.
- **Unlock cost:** `part_requirements = list(PART_CLASS_TRADE = 2)` — 2 trade-class parts (`PART_CLASS_TRADE = "trade"`, `code/modules/ship_purchase/ship_economy_database.dm:23`).
- **Crew complement (9 slots):** Captain ×1 (officer, `/datum/outfit/job/captain/syndicate`), Foreman ×1 (CE outfit), Mechanic ×1, Atmospheric Mechanic ×1 (both engineering), Wrecker ×2 (miner outfit, cargo), Junior Agent ×3 (assistant).
- **NPC ship:** No. No reference to the hyena map or its docking port anywhere under `voidcrew/modules/npc_ships/`.
- **Modular upgrades:** Template does not set `has_upgrade_slots` (default `FALSE`, `_shuttle.dm:23`); no `/obj/modular_map_root/ship_upgrade` markers in the DMM.
- **How the layout serves the role:** everything orbits the cargo bay (59 tiles): a 5-wide exterior blast-door intake wall with atmos fans (x24, y4–8), a hazard-striped wrecking/sorting pen (x21–23, y10–12), ore redemption + autolathe + cell charger, and a mining-prep equipment room (drills, crushers, scanners, ore bags, 4 suit units). The armory doubles as a demolition store ("bag of mining charges" C4 duffel + grenade belt at (15,12)), and the Foreman's office overlooks the bay through a window wall. The map reads as a working tug first, a home second.

## 2. Systems inventory

Map is 28×18 (504 tiles): 420 hull tiles (280 floor, 140 wall per stats) + 84 `/turf/template_noop` outside-hull filler (normal TGM practice, **not** module markers).

- **Mobile docking port:** 1× `/obj/docking_port/mobile/voidcrew/hyena` at (18,18), north edge, in a proper 1-tile cyclelock vestibule: hatch airlocks at (18,16) and (18,18) each with `/obj/effect/mapping_helpers/airlock/cyclelink_helper`, and a `dp_vent_pump/layer2` at (18,17) between them. Code: `port_direction = 8`, `preferred_direction = 4`.
- **Cryopods (spawn):** **1×** `/obj/machinery/cryopod` + `/obj/machinery/computer/cryopod` stacked at (13,4) in dorms. Cryopods self-register into `shuttle.spawn_points` (`voidcrew/modules/cryo/machine.dm:21`), and latejoin picks a random pod (`voidcrew/edits/mobs/new_player.dm:142`). **9 job slots share 1 pod** — functional (pod is `INDESTRUCTIBLE`, occupants climb out) but a roundstart bottleneck and single point of failure. See §6: the map also carries 7 dead `/obj/effect/landmark/start/*` spawns voidcrew never uses.
- **Consoles:** helm `/obj/machinery/computer/helm` (27,14, bridge) with "Helm" comfy chair (26,14); `/obj/machinery/modular_computer/console/preset/command` (27,16); `/obj/machinery/computer/voidcrew_cargo` (18,5, Foreman's office); fax (26,17); holopad (25,15); 2× shuttle status displays (10,11), (25,13). No other ship consoles.
- **Engines/thrusters:** 6× at x=1 (aft/west face): 4× `/obj/machinery/power/shuttle_engine/ship/electric` (1,17), (1,15), (1,4), (1,2); 2× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` (1,16), (1,3), each fed by a `shuttle/heater/tank` at (2,16)/(2,3) and an "engine fuel pump" at (3,16)/(3,3) drawing from the plasma tank (7,13). Pods are sealed behind window+SMES+poddoor+windoor stacks at x=2: port poddoors (2,15),(2,17) id `wrecker_engine_port` with button "Thruster Doors" at (5,13); **starboard poddoors (2,2),(2,4) id `wrecker_engine_stbd` have no button anywhere on the ship** (verified by id grep: `wrecker_engine_stbd` appears only on those 2 poddoors).
- **Power chain:** 1× `/obj/machinery/power/port_gen/pacman/pre_loaded` (7,17) (uranium, 15 sheets preloaded, 30 kW — `code/modules/power/port_gen.dm:281`); 6× `/obj/machinery/power/smes/engineering` (pre-charged, 90 kW output each) at (2,17), (2,15), (5,17), (6,17) port side and (2,4), (2,2) starboard; 6× terminals (3,17), (3,15), (5,16), (6,16), (3,4), (3,2); **11× APCs — exactly one per named area**, maints included; cable + terminal stack under nearly every floor (stats top stacks).
- **Atmospherics:** air tank `/obj/machinery/atmospherics/components/tank/air` (8,13) → "Input to Air" pump (7,15) → "Distribution" pump (7,14) → hidden layer-4 supply manifolds; 11× `vent_pump/on/layer4`, 11× `vent_scrubber/on/layer2` (every room except the sealed fore pocket and hall cavity), waste "Input to Waste" pump (5,15); plasma tank (7,13); portable scrubber + `portables_connector` (5,13); 10× `/obj/machinery/airalarm` (all rooms but fore maint); 8× firealarms; 14× firedoors on room thresholds.
- **External airlocks / openings:** docking vestibule (18,16–18, north, fans-free but cyclelocked); cargo intake blast wall x24 y4–8: 5× `poddoor` id `wreckercargobay` each stacked with `/obj/structure/fans/tiny` — the ship's only fan-guarded opening. Buttons at (23,4), (17,4), (27,15).
- **EVA/emergency gear:** 7× suit storage units — 4× `/obj/machinery/suit_storage_unit/syndicate` ((5,10), (5,11) equipment; (15,5) Foreman; (21,16) Captain, pre-loaded elite MODsuit) and 3× `standard_unit` var-edited to syndicate suits ((5,8), (5,9) equipment; (17,17) by the dock); O₂ tank dispenser (19,17); 2× medkits (8,4); **0 fire extinguishers on the entire ship** (grep-verified); no defibrillator. Gravity from `/area/shuttle` defaults (no gravity generator, by design).
- **Defenses:** no turrets, no cameras. Passive: 13× "Blast Shutters" (`wreckerwindows`) over exterior windows (button (27,15) on helm table); 6× "Security Shutters" (`wreckerarmory`) sealing the armory's two 3-wide faces (buttons (15,12) inside, (15,9) cargo, (19,14) hallway, armory access-restricted). Arms: 2× `/obj/machinery/vending/security/marine` (19,11), (19,12); armor locker + explosives locker (15,11), (15,12); recharger (17,12); rack with 3× 10mm pistols + 9 mags + 2 c10mm boxes (19,9); Captain's HoS locker (21,17) with .357 revolver + thermal eyepatch + capcarapace; Foreman's pistol + AP mag (15,4).

**Flagged gaps:** 1 cryopod / 9 crew; 0 extinguishers; starboard engine blast doors unopenable by design oversight; sealed Fore Maintenance (see §3).

## 3. Layout structure

| Room (area) | Bounds (x,y) | Tiles | Function |
|---|---|---|---|
| Cargo Bay | 14–24, 4–12 | 59 | Salvage intake, processing (ORM (18,7), autolathe (17,7)), stores; wrecking pen x21–23 y10–12 |
| Bridge | 20–28, 12–18 | 57 | Helm, command, Captain's bunk nook (x21–23, y16–17 behind frosted glass + windoor (22,16)) |
| Port Maintenance | 1–9, 13–18 | 49 | Atmos plant (tanks/pumps x5–8 y13–17), PACMAN, SMES bank, port engine pod (x1–2) |
| Equipment Room | 3–9, 6–12 | 47 | Locker/EVA/mining prep; includes sealed hull cavity x3 y7–12 |
| Hallway ("Port Hallway") | 10–19, 14–18 | 38 | North spine: vendors, dock vestibule, armory control |
| Starboard Maintenance | 1–9, 1–5 | 36 | Starboard engine pod, water/fuel tanks, PACMAN-side access |
| Dormitories | 8–13, 3–7 | 28 | 4 bunk alcoves, washroom (x8–9, y4–6), cryopod (13,4), clothes pile |
| Armory | 14–20, 10–13 | 27 | Shutter-sealed weapons/demolition store |
| Commons | 10–13, 8–13 | 24 | Kitchenette, sofas/cards, weight machine, beer-nuke |
| Foreman's Office | 14–19, 3–6 | 20 | Office + cargo console, overlooks bay via window wall x15–19 y3–6 |
| Fore Maintenance | 16–28, 1–3 | 35 in bounds | **Only 5 open tiles (19–23, y2) — a fully walled-in pocket** (stickyweb + secure loot crate (19,2), human remains + wine + cobwebs (23,2)); reachable only by breaking plastitanium |

- **Topology:** barbell along a north–south axis. North spine = hallway (y14–16) linking port maint → commons/dorms block (center-west) → bridge (top-right). Mid band (y8–13) chains equipment → commons → armory → cargo. South band (y3–7) chains starboard maint → dorms → Foreman's office → cargo.
- **Entry points:** the sole crew entrance is the north docking vestibule (18,16–18); the only other hull opening is the cargo intake blast wall (x24). All other exterior glazing carries blast shutters.
- **Adjacency choices:** armory interposed between hallway and cargo bay as a lockable buffer; Foreman's office window-walled against the bay it manages; dorms+commons fused into one crew block with the cryopod; engine pods at the aft extremity behind maintenance; airlocks (hatch (6,12) "Port Thrusters", (6,5) "Starboard Thrusters") put the engine pods on the crew path without exposing rooms.

## 4. Visual language & vibe

### (a) Inventory

- **Walls:** 140 plastitanium (`nodiagonal` 124 + diagonal 16) throughout — dark syndicate hull as the universal backdrop.
- **Floor palette by zone:** work/circulation in light tones — `iron/white` dominates hallway (22) and cargo (26); private/industrial in dark — `iron/dark` leads bridge (23), port maint (14), equipment (14), cargo checker (14); `plating` (57 total) marks maintenance, the Foreman's office (7), and cargo edges; `carpet/red` (21) is reserved for comfort — dorms (9), commons (6), Foreman's office (6); `carpet/black` (6) only in the Captain's nook; armory gets `mineral/plastitanium` floor with a 6-tile `plastitanium/red` center; the wrecking pen is `floor/engine` (9) with stripe decals; `engine/hull` (6) marks the sealed cavity; `catwalk_floor` (11) runs as exposed-deck strips in equipment and port maint.
- **Decals/trim:** `bot_white` (34) edges cargo/hallway lanes; `stripes` (28+1 full) mark the pen, intake lane, and hazard borders; `arrows` (4) point into the intake lane; `tile/bar/diagonal_centre` (6) and `tile/red` (2) accents. Grime layer: **127 cleanable decals** (dirt, dust, oil streaks/slicks) — 7.29 decals/10 tiles.
- **Lighting:** 24 fixtures on 280 floor tiles (0.86/10): 15 small bulbs (bunks, desks, lockers), 7 full tubes (hallway, bridge, Foreman's desk), 2 floor lights flanking the cargo intake lane (23,4), (23,8). Deliberately dim; light pooled over work surfaces.
- **Clutter:** 178 loose items, 16 tables, 16 closets, 12 signs/posters (mostly `contraband/random`), 6 navbeacons for patrol bots, pixel-nudged items at 1.82/10 tiles. Density 3.50 objects/tile; heaviest in equipment (6.81) and commons.

### (b) The read

- **Commons** — the ship's heart: red carpet, corner-sofa ring, a card table with syndicate cigarettes and a lighter (11,11), donk pockets and a syndicake by the microwave, a weight machine in the corner — and the punchline: a decommissioned warhead converted to a beer keg (13,12), "VICTORY OVER NANOTRASEN" in sloppy paint, under its own air alarm. Mood: **dive-bar break room**; affectionate, rowdy, lived-in.
- **Dorms** — four identical bunk alcoves: black sheets, "blood-red curtains", frosted privacy windows, red carpet; a washroom with a rubber duck on the shower (8,6) and a pile of syndicate uniforms + radios on the floor (13,5). Mood: **barracks communal** — nobody has anything personal except the duck.
- **Bridge / Captain's nook** — the one place black carpet and a wood table appear: whiskey bottle, shot glass, Cohiba cigars, lighter (23,17); HoS locker with revolver and thermals; "David's bed" — a dog bed "dusted with ash" (24,16); frosted-glass bunk behind its own windoor; helm console flanked by a 6-window plastitanium arc under blast shutters. Mood: **warlord's den** — cramped luxury with ash on the floor. *Camera moment #1:* standing at the helm, shutters cycling open on the window arc.
- **Cargo bay** — white/black checker deck with bot_white edging, gun rack, food crate with scattered beans and water bottles, a fueltank under a NO SMOKING sign, and the pen: engine-floor pit ringed in hazard stripes, oil streaks, and viewing windows. *Camera moment #2:* the intake lane — two floor lights leading the eye to a 5-wide blast wall with fans, arrows on the deck. Mood: **oily working salvage deck**.
- **Armory** — red plastitanium centerpiece behind two shuttered faces, marine vendors, a toy nuke on the table (17,11) as barracks humor. Mood: **martial, secure**.
- **Equipment room** — racks of drills/scanners/lanterns, syndicate toolboxes, hacking-guide contraband poster, four suit units in a row, catwalk strip over pipes. Mood: **paramilitary mudroom**.
- **Maintenances** — exposed plating, visible pipe runs as greeble, tank farm (plasma + air), PACMAN, space heater, fuel crate; starboard holds water/fuel tanks under no-smoking signs. **Fore Maintenance is the horror beat:** a sealed tomb with human remains, a wine bottle, and cobwebs. Mood: **industrial bowels with one ghost**.
- **Hallway** — white tile, cig and cola vendors, contraband posters, small bulbs; transitional and dim by design.

**Module-author rules to stay native:** (1) keep the tonal hierarchy — white floors only for circulation/work decks, dark iron/plating for industrial and command, red carpet strictly for crew-comfort spots; a module that carpets a workshop reads as off-ship. (2) Light in pools: small bulbs over tables/bunks/desks, tubes only on spines; never a uniform tube grid. (3) Every room needs one storytelling prop cluster (pixel-nudged drinks, posters, a toy, remains) plus dirt/dust decals — clean, sterile modules will clash with 127-grime hull.

## 5. Modularization assessment

At 420 hull tiles with 11 areas, the hull is mid-size and **merits conversion**; its rooms are already near-rectangular blocks with single-door thresholds and per-room APCs — a good substrate.

| Slot | Bounds | WxH | Candidate variants |
|---|---|---|---|
| S1 Commons | x10–13, y8–13 | 4×6 | galley/bar (default), gym, chapel, medbay nook |
| S2 Dorms | x8–13, y3–7 | 6×5 | bunkroom (default), brig cells, hydroponics bay, cryo annex |
| S3 Armory | x14–20, y10–13 | 7×4 | armory/demolitions (default), workshop, trophy/vault, holding cell |
| S4 Cargo intake + pen | x20–24, y4–12 | 5×9 | salvage intake (default), ore refinery, mech bay, disposals/crusher line |
| S5 Foreman's office | x14–19, y3–6 | 6×4 | office (default), secondary quarters, security post |

**Must stay permanent hull:** bridge + helm block (x20–28, y12–18) including the Captain's nook; the docking vestibule (18,16–18); both engine pods and SMES banks (x1–2 y1–5 / y14–18) plus the atmos/power cluster in port maintenance (x5–8, y13–17); the hallway spine (y14–16) as the docking–bridge corridor; equipment room as the role-defining EVA/mining prep (S-candidates could swap it only with same-function modules). **Cryopod caveat:** the sole pod sits at (13,4) inside S2 — either hoist it into permanent hull (hallway wall) or require every S2 variant to supply one.

**Conversion caveats:** shutter/blast-door ids (`wreckerwindows`, `wreckerarmory`, `wreckercargobay`, `wrecker_engine_*`) are ship-global; buttons controlling a slot's shutters must live inside that slot's DMM, and per the MAPPER_GUIDE pattern each module DMM anchors on `/obj/modular_map_connector` over `/area/template_noop`. S3/S4 currently share button pairs across rooms (armory shutters are also controlled from cargo (15,9) and hallway (19,14)) — those cross-room controls need re-homing per slot.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **Dock as a 1-tile cyclelock:** hatch + cyclelink helper both sides, `dp_vent` between (18,16–18) — compact, safe, no fan spam.
- **Fan-backed intake wall:** 5× poddoor + tiny fans (x24) gives a huge salvage opening without venting the bay; floor lights + arrows stage it.
- **One APC per named area, maints included** (11/11 rooms) — no dark zones.
- **Role→facility mapping is complete:** every job has a home — Wreckers→equipment/cargo/pen, Atmospheric Mechanic→the tank-and-pump farm (x5–8, y13–17), Foreman→office + cargo console overlooking the bay, Captain→bridge. Nothing orphan.
- **Atmos as visible greeble:** catwalk strips over pipe runs, tank farm on display in maintenance — functional machinery doubling as set dressing.
- **Patrol navbeacons** at cargo/dorms/crew/storage/bridge — cheap life for bots.

**Avoid:**
- **1 spawn point for 9 slots** — one cryopod (13,4) forces sequential wake-ups; with `pick(spawn_points)` a second pod also spreads spawns. Size spawn count to crew.
- **Legacy dead landmarks:** 7 `/obj/effect/landmark/start/*` (captain (23,16), CE (17,5), engineer (8,10), miners (7,9)/(8,9), assistants (10,11)/(11,12)) are never read by voidcrew spawn code — dead weight that misleads mappers into thinking they matter.
- **Unmatched button ids:** `wrecker_engine_stbd` poddoors (2,2)/(2,4) have no button anywhere — the starboard SMES bank is sealed behind blast doors that can only be opened round-start-unpowered or by admin/emag. Every controlled id needs an owner button on the same hull.
- **Zero fire extinguishers** on a ship with plasma engines, two fueltanks, and a pen full of oil decals — basic safety gear is not optional set dressing.
- **Buried maintainables:** SMES/terminals sandwiched in window+poddoor+windoor stacks at x2 are only clickable through glass; keep round-start serviceables on standable tiles or clearly intentional behind-glass.
- **Sealed loot pocket:** the Fore Maintenance tomb (5 tiles, remains + secure loot crate) is great flavor but the loot is unreachable without demolishing plastitanium — if a secret rewards exploration, give it at least one breakable-but-possible approach (web/grille/false wall), or accept it as pure scenery.
- **Lint-verification note:** the lint tool's 13 "door has no clear through-path" flags (e.g. (15,3), (25,18), (28,14–16), (4,8)) are all window+shutters wall stacks, and its (17,17) "unusable machine" flag is the dock-side suit unit reachable from vestibule tile (18,17) — false positives, as predicted; the real defects are the ones above.


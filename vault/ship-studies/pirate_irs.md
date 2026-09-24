# Ship Study — Auditor-class Enforcement Vessel (ship_pirate_irs.dmm)

## 1. Identity & role

- **Class/name:** "Auditor-class Enforcement Vessel", short name "Auditor-class" (`voidcrew/mapping/shuttles/pirate_irs.dm:6-8`, `suffix = "pirate_irs"`). File header comment: *"TG Pirate Ship (Space IRS) … Space IRS agents collecting unpaid taxes. Heavy threat."*
- **Unlock cost:** `part_requirements = list(PART_CLASS_COMBAT = 2)` — costs 2 combat-class ship parts, no credit price (`pirate_irs.dm:9`).
- **Crew (7 slots):** 1× Head Auditor (officer, `/datum/outfit/job/captain/irs`), 1× Senior Agent (`/hop/irs`), 3× Field Agent (`/security/irs`), 2× Junior Agent (`/assistant/irs`) (`pirate_irs.dm:11-37`; outfits at `voidcrew/modules/outfits/pirate_factions.dm:96-125`). A pure command/security/assistant roster — no engineer, no medic.
- **NPC double life:** yes. The same template is flown by `/obj/structure/overmap/ship/npc/pirate/irs` ("auditor enforcement vessel", `voidcrew/modules/npc_ships/code/faction_pirates/faction_pirate_ships.dm:282-337`): territory range 2, crew 3–5 IRS troopers, 2–4 boarding pods, negotiation demand 1000–20000 cr, boss = Chief Auditor. The hull is laid out like the tg pirate ship it descends from: an aggressive, self-locking boarder's den.
- **Layout ↔ role fit:** the map is a bureau welded to a gunboat. Center-south is the money-making "treasury" (pirate pad, loot locator, shuttle scrambler at y=3); west wing is leisure/paperwork (bar, Auditing Office); east wing is coercion (medbay/surgery, armory/vault, torture chamber); north tip is a shuttered panic-room bridge. Everything is access-locked to syndicate/IRS credentials, which suits a ship whose job is extracting payment from unwilling hosts.

## 2. Systems inventory

All coordinates BYOND (x right, y up, origin 1,1). Map is 23×23; ~276 floor tiles, 123 wall tiles, 130 `/turf/template_noop`.

- **Mobile docking port:** 1× `/obj/docking_port/mobile/voidcrew/pirate_irs` at (17,1), south face; `port_direction = 2` (SOUTH), `preferred_direction = 4` (EAST) (`pirate_irs.dm:41-45`).
- **Cryopods (spawn points):** 2× `/obj/machinery/cryopod` at (15,12),(16,12); cryo console `/obj/machinery/computer/cryopod` embedded in the wall behind them at (16,13) (confirmed on a titanium wall turf — wall-mount trick, still clickable from (17,12); the lint "blocked" flag here is a false positive). Pods self-register as `spawn_points` (`voidcrew/modules/cryo/machine.dm:18-21`). **Only 2 spawn points for 7 job slots** — latejoin picks a random pod (`voidcrew/edits/mobs/new_player.dm:142`), so this works but is tight, and cryo-storage for 7 is impossible.
- **Helm/consoles:** `/obj/machinery/computer/helm` (12,22); `/obj/machinery/computer/camera_advanced/ship_combat` (13,22); crew monitor (8,19); syndie medical records (9,20); monitor console (17,19); APC control (16,20); recharger (14,21).
- **Engines:** 6× `/obj/machinery/power/shuttle_engine/ship/electric` ("ion thruster") at (4-6,1) and (19-21,1), on two **airless exterior pods** (plating/airless floors). Ion thrusters require a live powernet (`voidcrew/modules/shuttle/engine/electric.dm:19-23`), so the grid below is load-bearing, not decorative.
- **Power chain:** 6× `/obj/machinery/power/smes/full` in the engine pods (4-6,2),(19-21,2) with terminals+tinted windows at y=3; 1× `/obj/machinery/power/smes/ship` (4,4); 1× pre-loaded PACMAN (6,4) with large fueltank (6,6) + plasma sheet (3,6); 1× advanced RTG overridden to `power_gen = 608000` (3,4) in a plasma-window brigdoor booth; 1× `/obj/machinery/power/apc/auto_name` (6,6) — **the only APC on the ship**, in maintenance. 71 cable pieces. Caveat: every ship tile overrides `requires_power = 0`, so area power channels are always on; the grid matters only for the thrusters.
- **Atmospherics:** full hidden dual-loop: 56× supply manifolds (layer4) + 59× scrubber manifolds (layer2); 10× vent pumps (`on/layer4`); 9× vent scrubbers (`on/layer2`); 1× air tank (4,6); waste exhaust via 1× outlet injector on a lone exterior plating tile at (1,5). **Zero air alarms anywhere** (9 fire alarms instead).
- **External airlocks:** 2 cyclelinked pairs — port (8,1)+(8,4), starboard (17,1)+(17,4) — each `/obj/machinery/door/airlock/external/glass/ruin` with `cyclelink_helper`, `locked`, `access/any/syndicate`, `cutaiwire`, tiny fan, and "External Bolt Control" buttons at (9,5)/(16,5); `stand_clear/white` decals in both 2-tile vestibules (8,2-3),(17,2-3).
- **EVA/emergency:** 3× suit storage units (8-10,6); tank dispenser (17,6); 2× emergency roller beds + curtains + IV drips (21,9-12); blood freezer + O−/random blood (21,8); defib mount (16,8); brute/fire medkits (19,8).
- **Defenses:** 4× `/obj/machinery/porta_turret/syndicate/irs` embedded **in hull wall turfs** at (2,3),(11,2),(14,2),(23,3) — 10mm AP anti-boarding turrets, faction `FACTION_PIRATE` (`portable_turret.dm:817-823`), controlled by a lethal preset `turretid` at (7,14); ship-combat fit: 4× `laser_turret` (7,21),(9,22),(16,22),(18,21), 2× `missile_launcher` (3,13),(22,13) — all wall-embedded — plus 2× `shield_generator` (21,4),(21,6), `cloak_device` (17,20), `interdictor` (18,17); 18 poddoor shutters (`pirate_irs_bridge`) over reinforced window spawners ringing the bridge; privacy shutters for bar (id `pirate_irs_bar`) and office (id `pirate_irs`); 2 vault airlocks (`id_tag = "pirate_irs_vault"`) + "Vault Lockdown" button (18,17).
- **Flagged gaps:** 2 cryopods vs 7 slots; 1 APC; no air alarms; SMES are EVA-only (pods open to space); ghost-role sleeper on a player ship (below).

## 3. Layout structure

Rooms derived by flood-fill (doors/windows as boundaries; the map uses a single area, see §6):

| Room | Bounds (interior) | Tiles | Function |
|---|---|---|---|
| Bridge | x8-17 y19-22 (+shutter ring to x7-18 y23) | 28 | Helm, ship-combat console, records/monitors |
| Command spine | x12-13 y14-17 | 8 | Corridor, treasury→bridge, firedoors at y13 |
| Treasury / commons hall | x8-17 y3-12 | 40 | Pirate pad suite (y3), EVA storage (y6), catwalk |
| Bar & galley | x4-10 y8-12 | 33 | Bar counter y9, kitchen y8-9, poker corner y11-12 |
| Auditing Office | x5-10 y14-17 | 22 | Head Auditor's office (paperwork, stamps, copier) |
| Medbay + Cryo | x15-21 y8-12 | 35 | Surgery (15-17,8-9), recovery (21,8-12), cryo (15-16,12) |
| Armory / Vault | x15-20 y14-17 | 16 | Safe+mateba (15,14), grenades/shotgun (15,16-17), WT550 case + 2 PMC loadout closets (20,14-16), interdictor |
| Interview Chamber | x19-22 y4-6 | 12 | Torture/"auditing" room; also holds both shield generators |
| Maintenance | x3-6 y4-6 | 11 | PACMAN, ship SMES, APC, air tank, RTG booth (3,4), janitor rack |
| Engine pods ×2 | x4-6 y1-2; x19-21 y1-2 | 6+6 | 3 thrusters + 3 SMES each, airless, EVA-only |
| Airlock vestibules ×2 | (8,2-3); (17,2-3) | 2+2 | Cyclelinked entry pairs, docking port at (17,1) |

**Topology:** a strict centerline. The 2-wide spine (x12-13) runs from the south airlock vestibules through the treasury, through firedoors at (12-13,13), up the command corridor, to the twin "Bridge" glass airlocks at (12-13,18). West and east wings hang off the spine as mirrored blobs (leisure/office west, medical/security east), each exactly one door deep — the spine is the only path anywhere, so every room is a dead end. Entry points: only the two south airlock pairs. The bridge is a citadel: every perimeter tile y19-23 is a shutter-over-window poddoor, opened from inside by the "Bridge Shutters" button (10,21).

**Adjacency choices:** torture chamber next to the starboard airlock (drag prisoners straight in); medbay across the hall from the armory; bar across from maintenance; office (with privacy shutters) directly opposite the armory across the command corridor. Engine pods are bolted to the stern corners flanking the docking throat.

## 4. Visual language & vibe

### (a) Inventory

- **Floor palette:** bridge = flat `iron` (28) with dark-blue trimline borders and blue/yellow accent lines; spine = `iron/edge` with `dark_blue/half` tile decals (22 ship-wide); treasury = `pod/dark` (18) + `catwalk_floor/iron_dark` (10) + `iron/edge`; bar = warm `wood` (15) against `iron/grimy` (8) and checkered `iron/kitchen` (7) with dark-green siding decals; office = bright `iron/white` (10) with `glass` strips (10 of the map's 13 glass floors); medbay = `iron/dark` (22) + catwalk + 3 plastitanium; armory = `iron/smooth` + catwalk with hazard stripes; interview chamber = `pod/light` fully tiled with `dark/full` decals plus red stripes/arrows/box; engine pods = `plating/airless`.
- **Walls/windows:** titanium (115 + 8 nodiagonal); 18 reinforced window spawners stacked under poddoor shutters (the signature assembly); tinted directionals facing the SMES pods and around armory/medbay; survival-pod windows along the y4 face; plasma windows on the RTG booth and bar back corner.
- **Decals:** 6.12/10 tiles — heavy. Trimlines (dark-blue filled around medbay, blue/yellow on the bridge lip), `dark/full` tiles under the pad and in the torture room, stripes in armory/maintenance, `stand_clear` at vestibules, bot/bot_red markers.
- **Lighting:** 0.62/10 tiles (17 total) — deliberately dim: 7 small bulbs, ~5 full tubes, 3 red fixtures (2 dim reds over the pad tables at (11,3),(14,3); 1 red in the chamber (22,5)), 2 floor lights on the bridge (10,19),(15,19).
- **Clutter/greebles:** 4.31 clutter/10, 2.17 pixel-nudged/10, flora 0.14 (4 kirby plants), signage 0.83/10. Wall-embedded machines (boozeomat (5,7), cryo console (16,13)) used as paneling; railings (16) and catwalks as the main greeble habit.

### (b) The read

- **Treasury (y3-6):** the ship's altar. Two dim red bulbs over reinforced tables, money bag on one, gold+silver ingots on the other, pad/locator/scrambler lined up on dark pod floors with `dark/full` tile decals — mood: *counting-house by candlelight*, cramped and greedy. The catwalk + railings just north make it feel like a pit you look down into.
- **Interview Chamber (x19-22 y4-6):** the ship's id. Pale pod floors under full dark tiling, old blood/gibs/splatter decals, an e_chair parked on a red box decal, lead pipe, flamethrower, electropack, straight jacket, blindfold, muzzle, tape recorder, and a toilet in the corner, all under one red light. Mood: *methodical cruelty with paperwork*. The joke lands because it's named "Enhanced Auditing Interview Chamber".
- **Bar & galley:** the only warm room — wood floors, green siding, poker tables with cards and a contraband poster, a golden HOP statue (6,12) as a shrine to bureaucracy, jukebox, boozeomat. Mood: *lived-in break room for armed accountants*; the asymmetry against the sterile east wing is the ship's whole personality.
- **Auditing Office:** white tile and glass floor strips, photocopier, filing cabinet, `stamp` + `stamp/denied`, fountain pen, paper bin — then shot glasses, ritual wine, cohiba cigars and a skull lighter on the same table (5,16). Clinical on first read, corrupt on second.
- **Medbay/cryo:** dark iron, dark-blue trimline square around the cryo pair, operating suite with the IRS advanced-surgery disk — clean, cold, vaguely threatening ("clinical" as a threat, not a comfort).
- **Bridge:** light gray, floor lights, comfy chairs, donut box — deliberately mundane, but it's a bunker: 18 shutters seal it into a dark shell. Symmetry is near-total here (helm/combat console centered at y22), which reads as martial discipline against the lopsided wings.
- **Camera moments:** (1) standing at the south vestibule looking up the spine — dark treasury under two red lights straight ahead, shuttered bridge glowing faintly beyond; (2) the interview chamber from the hatch — one red bulb, e_chair on its red box, blood already dry.
- **Rules for module authors:** 1) keep the palette dark and cool (titanium walls, iron/dark or pod floors) and reserve bright floors (white, wood) for one deliberately contrasting "human" room per wing; 2) light sparingly with small bulbs — never full-tube grids — and use a single red fixture to mark any space where the IRS does violence; 3) every room must carry one piece of bureaucratic storytelling (stamps, forms, filing, DENIED) and should default to shutter-over-window closures rather than plain walls.

## 5. Modularization assessment

This hull merits conversion: it has six cleanly-bounded, single-door side rooms hanging off an independent spine — close to ideal slot geometry. Proposed slots (bounds include room walls):

1. **West Commons slot** — x3-11 y7-13 (~9×7, bar/galley). Variants: mess hall, casino, dorms, hydroponics, gym.
2. **Office slot** — x4-11 y14-18 (~8×5, Auditing Office). Variants: captain's quarters, records office, briefing/war room, brig annex.
3. **Medbay slot** — x14-21 y7-13 (~8×7). **Complication:** holds both cryopods (the only spawn points) — either keep this permanent hull or write "every variant must include ≥2 `/obj/machinery/cryopod`" into the slot contract.
4. **Chamber slot** — x18-22 y3-7 (~5×5, interview chamber). Variants: brig, holding cells, cargo/evidence storage, armory annex. Must relocate the 2 shield generators (21,4),(21,6) into permanent hull.
5. **Armory/Vault slot** — x14-21 y14-18 (~8×6). Variants: armory, treasury vault, trophy room, secure lockup. Must relocate the interdictor (18,17) or include it in the contract.

**Permanent hull:** bridge + shutter ring + helm/combat consoles (x7-18 y18-23); both engine pods and their SMES/terminal/window row (y1-3); maintenance power core (x3-6 y4-6 — PACMAN, ship SMES, APC, air tank, RTG booth); the full x12-13 spine with its firedoors; both cyclelinked airlock pairs + docking port; the treasury/pad suite (y3) — it *is* the ship's economic identity.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **Dual cyclelinked airlock pairs** (fans + locked + stand-clear decals + interior bolt buttons, (8,1/4),(17,1/4)) — redundant, atmos-safe entries on the docking face.
- **Shutter-over-window assemblies** (18× `window/reinforced spawner` + `poddoor/shutters`, all lint "no through-path" flags at y19-23 and x3-4 are false positives — verified closed-poddoor stacks with working named buttons) — gives per-room lockdown and a battle-stations bridge without opaque corridors.
- **Exterior engine pods:** thrusters+SMES on airless platforms, read through tinted windows with terminals stacked on the window tiles — compact, legible engineering that costs zero interior tiles.
- **Wall-embedded armament** (4 laser turrets, 2 missile launchers, 4 auto-turrets on closed wall turfs) — hull-flush weapons that don't eat floor space.
- **Clutter as fiction:** the office's stamp/DENIED/paper_bin trio and the chamber's tape recorder + straight jacket do more world-building per tile than any decal.

**Avoid / fix:**

- **Spawn math:** 2 cryopods vs 7 job slots (`pirate_irs.dm:11-37` vs census) — latejoin works (random pod pick, `new_player.dm:142`) but cryo-escapes and simultaneous spawns are cramped. Modular variants should scale pods to slots.
- **Single-area hull:** the .dm defines `bridge/armory/office/commons/engineering` sub-areas (`pirate_irs.dm:49-70`) but the dmm uses only the base area on all 399 tiles — dead area definitions, no room-level fire/air zoning (and zero air alarms). Either use the sub-areas or delete them.
- **`requires_power = 0` stamped per-tile** on every map key instead of once on the area type — noisy, and it hides the fact that the ion thrusters still need a real powernet.
- **EVA-only SMES:** all 6 SMES sit in space-open pods (lint "unreachable pockets" at (4,1),(19,1) confirm) — power tuning requires a suit; fine for NPC use, hostile for players.
- **Ghost-role leftover:** `/obj/effect/mob_spawn/ghost_role/human/pirate/irs/auditor` ("Head Auditor" sleeper) at (5,15) — a tg pirate-antag spawner (`pirate_roles.dm:170`) shipped on a player-purchasable hull; ghosts can join mid-round as an extra Head Auditor.
- **Critical gear in flavor rooms:** both shield generators in the torture chamber, interdictor in the armory — a single locked vault door strands the ship's defenses; ship-critical machines belong on the permanent spine.
- **Total access lockdown:** all 13 interior airlocks carry `access/any/syndicate` + `cutaiwire` — correct for the hostile NPC version, but on a player crew it means anyone without syndicate access is sealed out of even the commons door (11,10); and the hull turrets (`faction = FACTION_PIRATE`) will engage non-pirate visitors. Player-facing variants need an access/turret-faction pass.
- **Fragile poddoor ids:** bare `id = "pirate_irs"` for the office shutters alongside `pirate_irs_bridge`/`pirate_irs_bar`/`pirate_irs_vault` — globally-namespaced strings; the un-suffixed one is a collision waiting to happen. Always scope ids per room.


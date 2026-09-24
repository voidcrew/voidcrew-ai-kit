# Ship Study — Blackbeard-class Heavy Boarder (ship_syndicate_blackbeard.dmm)

## 1. Identity & role

- **Class:** `Blackbeard-class Heavy Boarder` (`/datum/map_template/shuttle/voidcrew/blackbeard`, `voidcrew/mapping/shuttles/syndicate/blackbeard.dm`), syndicate faction (file lives under `voidcrew/mapping/shuttles/syndicate/`).
- **Unlock cost:** `part_requirements = list(PART_CLASS_COMBAT = 1)` — 1 combat part.
- **Crew (6 slots):** 1× Syndicate Strike Captain (officer, command), 1× Medical Doctor, 4× Syndicate Marine (`job_slots` in the template).
- **Hull stats (verified by grid expansion):** 39×13 map, 393 hull tiles = 268 floor + 125 wall, matching the stats file exactly.
- **Role and how the layout serves it:** this is a purpose-built boarding torpedo. Everything is arranged on a west→east conveyor: cryopod spawn and four MOD-suit storage units in the Equipment Room (x19–24), armory tables at the west wall of the Cargo Bay (x32), and a **7-tile-wide poddoor boarding gate across the entire bow (x39, y4–10)** with tiny fans on every gate tile so the bay can open to vacuum without depressurizing. The bridge sits *behind* the bay and overlooks it through a blast-shuttered window arc — the helmsman literally watches the boarding party stack up. Ship-combat fit (2 laser turrets, 2 missile launchers, shield generator, interdictor) supports forcing a target to stop and be boarded.
- **NPC ship:** No. Nothing under `voidcrew/modules/npc_ships/` references blackbeard (its faction file covers pirates only), and no other file references the template.

## 2. Systems inventory

All coordinates verified by programmatic TGM expansion (BYOND coords, origin 1,1 bottom-left).

**Docking / spawn**
- Mobile docking port: `/obj/docking_port/mobile/voidcrew/blackbeard` at **(13,13)** (north edge), stacked on an external airlock; map instance sets `dir = 2`, template sets `port_direction = 8`, `preferred_direction = 4`.
- Cryopods (spawn points): **1×** `/obj/machinery/cryopod` + `/obj/machinery/computer/cryopod` at **(23,6)** (Equipment Room). One pod for 6 slots is codebase-normal — joining picks `pick(shuttle.spawn_points)` (`voidcrew/edits/mobs/new_player.dm:142`) — but all six crew spawn stacked on one tile.
- Legacy leftover: `/obj/effect/landmark/start/captain` at **(29,7)** (bridge helm chair) — dead weight, voidcrew spawns via cryopods.

**Helm / control**
- 1× `/obj/machinery/computer/helm` at **(30,7)**, helm chair ("Helm") at (29,7), holopad at (29,8), navbeacon "bridge" at (29,7).
- **No weapons console.** `/obj/machinery/computer/camera_advanced/ship_combat` does not appear anywhere in the map (verified by grep). Every mounted weapon requires it (see below).

**Propulsion (west edge)**
- 3× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` at **(1,5),(1,7),(1,9)**, each paired with a `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` at **(2,5),(2,7),(2,9)** on the orange fuel loop (fueled thrusters burn gas from the adjacent heater — `voidcrew/modules/shuttle/engine/fuel.dm`).
- 2× `/obj/machinery/power/shuttle_engine/ship/electric` at **(1,6),(1,8)**.

**Power chain (engineering x1–8)**
- Generation: **2×** `/obj/machinery/power/port_gen/pacman/pre_loaded` at (5,6),(5,8) — the *only* power source.
- Storage: **4×** `/obj/machinery/power/smes/engineering` at (2,6),(2,8),(7,6),(7,8), with 4 `/obj/machinery/power/terminal` at (3,6),(3,8),(6,6),(6,8).
- Distribution: **7× APC, exactly one per ship area** — Engineering (4,9), Aft Hallway (9,9), Medbay (13,8), Equipment (20,7), Fore Hallway (25,6), Bridge (29,6), Cargo (33,10). Full coverage, no room without APC.
- Trunk: 63 tiles of the shared `cable + supply manifold + scrubber manifold` stack run under every catwalk corridor tile — one combined power/atmo spine.

**Atmospherics**
- Source: 1× `/obj/machinery/atmospherics/components/tank/air` at **(7,9)** (walled in behind SMES units — see §6).
- Vents: 10 room `/obj/machinery/atmospherics/components/unary/vent_pump` (e.g. (3,8),(9,4),(9,10),(18,7),(22,6),(26,8),(28,8),(36,9)) + 4 siphon cycling vents at (13,2),(13,12),(14,2),(14,12).
- Scrubbers: 10× `/obj/machinery/atmospherics/components/unary/vent_scrubber/on/layer2` across all rooms; plus scrubber manifolds buried under walls at (3,3),(4,3).
- 2× binary pumps (4,5),(6,9); 1× passive vent in a sealed 1×1 plating pocket at **(2,3)** (exhaust dump).
- **Zero air alarms and zero fire alarms shipwide** (verified by grep) — rooms have vents but no way to configure or alarm them.

**External access & defenses**
- 8× `/obj/machinery/door/airlock/external` with cyclelink helpers = **4 proper cycling airlocks**: north pair (13,13)+(13,11) and (14,13)+(14,11), south pair (13,1)+(13,3) and (14,1)+(14,3), each with a siphon-vent chamber tile between; invisible tiny fans on the south inner doors (13,3),(14,3).
- Blast doors, three independent circuits:
  - `blackbeardblastdoor1`: bridge window arc, 5 poddoors over windows at (31,5)–(31,9), button at (29,8).
  - `bbwindowblastdoors1`: hull window strips, 24 poddoors at y2/y12 (x8–11, x16–19) and y3/y11 (x24–27), button at (29,8).
  - `bblastdoors2`: bow boarding gate, 7 poddoors + fans at (39,4)–(39,10), interior buttons at (37,4),(37,10).
- Ship combat: 2× `laser_turret` (31,3),(31,11); 2× `missile_launcher` (30,3),(30,11); 1× `shield_generator` (30,6, bridge); 1× `interdictor` (12,8, **medbay**). All four types auto-link only to a combat console — with none mapped, **the entire armament is inert round-start** (shield even boots at power 0). All 8 pirate ships map the console; no syndicate ship does, but Geneva/Hyena mount no weapons at all — Blackbeard uniquely mounts dead ones.

**EVA / emergency gear**
- 5× `/obj/machinery/suit_storage_unit`: 4 in Equipment (20–23,8) with traitor MODsuits + syndicate masks + jetpack harnesses; 1 in Bridge (28,8) with the captain's **elite** MODsuit.
- Oxygen tank dispenser (34,10, cargo). No fire extinguishers, no intercoms, no newscasters (grep-verified).

**Medical (Medbay x11–16)**
- `/obj/machinery/stasis` (12,6), `/obj/machinery/sleeper/syndie` (13,6), operating table (15,7) + operating computer (15,6), surgery duffel (15,8), and a fully stocked syndicate closet at (13,8): combat defib, tactical medkit, 5 specialized medkits, 3 gauze, MODsuit, medical belt. Interdictor also sits here at (12,8).

**Cargo/armory (Cargo Bay x31–39)**
- Armory: rocket launcher (32,6), SABR SMG + AR + 5 mags (32,7), combat shotgun + shells + C4 duffel (32,8), all on reinforced tables behind railings; APS pistol rack (22,6) and 2 marine vendors (20,6),(21,6) in Equipment; emag on the bridge table (30,8).
- Industry: ore redemption machine + 2 pickaxes + 2 scanners (32,9), autolathe (32,5), engineering crate with uranium/toolboxes (4,6).
- Comforts: microwave + 3 donk-pocket boxes (35–36,10).

**Missing essentials flagged:** weapons console (critical for this hull's role), air/fire alarms, extinguishers, intercoms, second cryopod (tolerable per codebase norms).

## 3. Layout structure

| Zone | Area | Bounds (x,y) | Tiles | Function |
|---|---|---|---|---|
| Engineering | `.../blackbeard/engineering` | x1–8, y4–10 | 56 | Thrusters, heaters, PACMANs, SMES bank, air tank |
| Aft Hallway | `.../hallway/aft` | x2–20, y1–13 (ring) | 122 | Corridor ring + 4 airlock shafts |
| Medbay | `.../medbay` | x11–16, y5–9 | 30 | Surgery/triage + interdictor |
| Equipment | `.../equipment` | x19–24, y5–9 | 30 | Spawn/cryo, suit-up, vendors |
| Fore Hallway | `.../hallway/fore` | x20–30, y3–11 (ring) | 54 | Corridor ring around bridge |
| Bridge | `.../bridge` | x27–31, y5–9 | 25 | Helm, shield gen, captain's kit |
| Cargo Bay | `.../cargo` | x31–39, y3–11 | 76 | Armory + boarding staging + bow gate |

- **Topology:** two ring corridors joined by two hatches (`Pi` at (20,4),(20,10)). The aft ring (columns x10/x17, rows y4/y10 around medbay, plus long rows y3/y11) is punctured at x13–14 by the four airlock shafts — the corridor runs *through* the inner airlock doors. The fore ring is a 2-wide catwalk (x25–26) with arms at y4/y10.
- **Adjacency choices:** every room has exactly one personnel door — Engineering via "Engine Access" hatch (8,7), Medbay via "Medical Access" (11,7), Equipment via "Crew Quarters" (24,7), Bridge via "Bridge Access" (27,7); Cargo gets two hatches (31,4),(31,10) plus the bow gate. Chokepoint-heavy, defensible, and trivial to lock down — appropriate for a combat hull, restrictive for module inserts.
- **Entry points:** 4 cycling airlocks (2N, 2S at x13–14), the docking-port airlock (13,13), and the 7-wide bow gate. Flow for the intended loop: spawn (23,6) → SSU line (20–23,8) → armory tables (x32) → gate (x39). The doctor has the longest commute (Equipment → fore ring → (20,4/10) → aft ring → medbay), but medbay sits directly between the four EVA airlocks — good for recovering spaced boarders, far from boarding-bay casualties.
- Lint cross-check: the five "door has no clear path" flags at (31,5–9) are the bridge's poddoor-over-window arc — false positives, they are windows, not passage doors. The "unreachable" (7,9) is the dense air-tank tile; (2,3) is the sealed exhaust pocket; (15,8) is reachable through the surgery windoor at (14,7). The two bare 6-tile wall runs ((19–24,9) equipment north wall, (11–16,5) medbay south wall) are real but purely cosmetic.

## 4. Visual language & vibe

**(a) Inventory**
- Floors: 117 dark `/turf/open/floor/mineral/plastitanium`, 93 grey `catwalk_floor` (+8 iron catwalk in engineering), 47 raw `plating` (engine block, gate, blast-door sills), 3 red plastitanium accents — all in cargo.
- Walls: 125 plastitanium walls (66 smooth + 59 nodiagonal) — uniformly dark purple-grey; windows are reinforced plasma spawners, full-tile on the engineering window bay (7,5) and directional elsewhere.
- Decals: almost none (0.22/10) — 8 `broken_floor` helpers and 6 old/bubblegum blood decals, **all** in the cargo bay; contraband/official posters (10 total) scattered through hallways/engineering/medbay.
- Lighting: 15 fixtures for 268 floor tiles (0.56/10) — deliberately dim; small bulbs in Equipment/bridge, sparse full tubes in corridors, only **2 lights in the entire 76-tile cargo bay** (35,4),(35,10).
- Density: 2.24 obj/tile overall, clutter 1.83/10, zero flora. The dominant stack (63 tiles) is the invisible utility trunk: cable + two pipe manifolds under catwalks.

**(b) The read**
This ship is going for **martial, cramped, and mean** — a boarding torpedo, not a home. The palette does the work: black-purple plastitanium against grey catwalk, with the only saturated color being damage — red broken tiles and dried blood exactly where the violence happens (the bay). Symmetry is total: the hull is near-mirror about y7, engines 3+2, airlocks 2+2, weapon mounts top-and-bottom pairs. It reads as military hardware, not a lived-in ship; the only domestic notes are the microwave-and-donk-pockets corner (35–36,10) and a toppled office chair in medbay (14,7) — small "crew eats and bleeds here" beats.
- **Engineering** is the most cluttered zone (2.7+ obj/tile lint): purple PACMANs, white SMES cylinders, orange waste pipe — hot, industrial, working.
- **Medbay** is the bright, clinical outlier: stasis + sleeper + glassed-off surgery nook behind a windoor partition (x14) — a clean white box bolted into a warship, with one old blood splat under the partition for seasoning.
- **Equipment** is the locker room: four SSUs in a row, two marine vendors, gun rack — the "suit up" rhythm is the room.
- **Cargo bay** is the personality: near-dark, bloodied, red-cracked floor, guns laid out behind railings like a museum of bad intentions, hazard-striped gate as the east wall.
- **Camera moments:** (1) standing at the helm as `bblastdoors2` grinds the whole bow open through the bridge window arc; (2) the four-SSU suit-up line before a breach; (3) first walk into the bay — darkness, blood, and a rocket launcher on a pedestal table.

**Rules for a native-feeling module:**
1. Stay on plastitanium/catwalk/plating floors and plastitanium walls; reserve red floor, blood, and broken-floor decals for spaces expecting combat — nowhere else.
2. Keep light density ≤1 per 10 tiles and favor small bulbs; a brightly lit module will read as a foreign station graft.
3. Continue the combined cable+supply+scrubber trunk under corridor floors; rooms here are dense with function, and visible bare floor is only "clean" in medbay.

## 5. Modularization assessment

The hull merits conversion: 268 floor tiles with four cleanly-bounded, self-similar room blocks hanging off a permanent spine. Proposed slots (bounds given as interior module footprints):

1. **Boarding Bay — x32–38, y4–10 (7×7).** The flagship slot. Keep the gate wall x39, its buttons, and the bridge window arc permanent. Variants: armory/staging bay (current), prisoner brig bay, loot vault, breaching-pod rack, mech/vehicle bay.
2. **Medbay — x11–16, y5–9 (6×6).** Clean rectangle, single west door; the airlock shafts at x13–14 lie outside the footprint. Variants: surgery suite (current), cryo/revival bay, triage + stasis ward, syndicate chem/drug lab.
3. **Equipment Room — x19–24, y5–9 (6×6).** Variants: MOD-suit locker (current), crew dorms, briefing/war room, armory annex. **Caveat:** it holds the ship's only cryopod (23,6) — either relocate the pod to permanent hull or require every variant to include one.
4. **Engineering interior — x3–7, y5–9 (5×5), low priority.** Thrusters (x1) and heater tanks (x2) must stay permanent; variants could swap PACMAN farm ↔ SMES/battery bank ↔ burn-chamber setup.

**Must stay permanent:** bridge block (helm, shield generator, blast-door arc), engine column and heaters, docking port + all four airlock shafts (they puncture the aft ring and can't move without re-plumbing the corridor), the bow gate and its fan/poddour stack, and the catwalk utility trunk (the 63-tile cable+pipe spine is the ship's circulatory system — modules should tap it, never replace it).

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **One APC per area, 7/7** — matches lint coverage exactly; the modular program should enforce this per module.
- **Four real cycling airlocks** (siphon chamber + cyclelink + fans) on a 268-tile ship — generous but it's the EVA-heavy boarding doctrine; module boundaries must respect their shafts.
- **Fans stacked on every gate poddoor (39,4–10)** — the bow can open to vacuum safely; any bay module variant must preserve this.
- **Blast-shuttered window arcs** (bridge (31,5–9); hull strips y2/y12) — combat hardening without losing sightlines; single-button control from the helm (29,8).
- **Single combined utility trunk** (cable+supply+scrubber on one catwalk stack) keeps 63 corridor tiles maintainable and gives modules one obvious tie-in layer.

**Avoid:**
- **Mounting weapons with no console.** Six ship-combat machines, zero `/obj/machinery/computer/camera_advanced/ship_combat` — the hull's defining feature is inert until crew build one. A module-slot system should validate "weapon mounted ⇒ console present."
- **Legacy spawn landmark** at (29,7) — voidcrew spawns at cryopods; the leftover `/obj/effect/landmark/start/captain` is misleading dead content.
- **Wall-locked maintainables:** the ship's only air tank (7,9) is sealed behind SMES units and walls (lint "unreachable pocket") — can't be wrenched without deconstruction; the (2,3) passive vent sits in a permanently sealed 1×1.
- **No air or fire alarms anywhere** — vents/scrubbers exist in every room but can't be configured or monitored; cheap to add, big usability gap.
- **Odd system placement:** the interdictor — a bridge-adjacent weapon system — sits in medbay (12,8); keep ship-combat hardware in command/engineering zones.
- **Zero extinguishers/intercoms** on a ship expecting fires and boarding actions; a boarding-bay module template should bake both in.


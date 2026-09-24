# Ship Study — Pubby-class Light Carrier (ship_pubby.dmm)

Map: `_maps/voidcrew/ships/ship_pubby.dmm` (25×12 = 300 tiles; 268 hull tiles + 32 `/turf/template_noop` cutouts). Template: `voidcrew/mapping/shuttles/pubby.dm`. Grid parsed programmatically; all counts below are exact object/tile counts from the TGM source; coordinates are BYOND (x right, y up, origin 1,1 bottom-left).

## Identity & role

- **Class/name:** "Pubby-class Light Carrier" (`/datum/map_template/shuttle/voidcrew/pubby`, `pubby.dm:1-5`). Docking port type `/obj/docking_port/mobile/voidcrew/pubby` (`pubby.dm:49-53`), `port_direction = 8`, `preferred_direction = 4`; the map instance sits at (15,12) with `dir = 2`.
- **Unlock cost:** `part_requirements = list(PART_CLASS_TRADE = 2, PART_CLASS_MISC = 1)` — 2 trade-class + 1 misc-class salvaged ship parts (`voidcrew/modules/shuttle/ship_parts/` economy).
- **Crew complement:** 8 job slots — Captain ×1 (officer), Quartermaster ×1, Medical Doctor ×1, Station Engineer ×1, Shaft Miner ×2, Assistant ×2 (`pubby.dm:7-45`).
- **Role:** light combined freighter/mining carrier. The layout serves it directly: a huge central open hold (138 area tiles, the ship's largest zone by far) with four 4-wide blast-door loading bays, flanked by a full mining loop (ore redemption machine at dead center (15,7), mining order console (20,5), two mining EVA suit storage units (17,5)/(17,8), crate of 2 KAs + 2 drills (18,8), 2 scanners/belts/ore bags (18,5), 3 ore boxes (18,4)/(19,4)/(20,4)).
- **Lineage:** this is the classic tg "whiteship" (PubbyStation's derelict NT recovery ship) adapted to voidcrew: poddoor ids are still `whiteship_windows` / `whiteship_bridge`, and the bridge GPS is tagged `NTREC1` (23,4). Areas are renamed to `/area/shuttle/voidcrew/pubby/{bridge,cargo,engineering}` — the only three areas used.
- **NPC ship:** no. No reference to pubby anywhere under `voidcrew/modules/npc_ships/`.

## Systems inventory

| System | Count | Type paths & locations |
|---|---|---|
| Mobile docking port | 1 | `/obj/docking_port/mobile/voidcrew/pubby` (15,12) on the north edge, inside a glass external airlock with `cyclelink_helper` + firedoor |
| Cryopods (spawn) | **1** | `/obj/machinery/cryopod` (22,4) dir=4, + `/obj/machinery/computer/cryopod` on the same tile (`pixel_x=-32`, drawn over the west wall). Self-registers into `port.spawn_points` via `connect_to_shuttle` (`voidcrew/modules/cryo/machine.dm:18-21`) |
| Helm / ship consoles | 4 | `/obj/machinery/computer/helm` (24,7); `/obj/machinery/computer/crew` (24,8); `/obj/machinery/computer/station_alert` (24,5); `/obj/machinery/computer/rdconsole` (24,6) — legacy whiteship loot, no protolathe aboard |
| Engines | 4 | 2× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` (1,4),(1,9), `engine_power=25`, dir=4; 2× `/ship/electric` (1,3),(1,10), `engine_power=10`, dir=4. Total thrust 70 |
| Engine fuel chain | — | 2× `atmospherics/components/unary/shuttle/heater/tank` (2,4),(2,9) dir=4 — dir matches their thrusters, satisfying `set_heater()`'s `found.dir != dir` skip (`engine/fuel.dm:82-94`); heaters sealed behind full plasma windows; fed by plasma tank `components/tank/plasma` (8,4) through 11 orange manifold tiles + 2 named binary pumps "engine fuel pump" (4,4),(4,9) |
| Power | — | 3× `/obj/machinery/power/smes/engineering` (2,3),(2,10),(8,5) with terminals (3,3),(3,10),(7,5); 2× anchored `/obj/machinery/power/port_gen/pacman` (5,10),(6,10); 36 cable tiles; 3 APCs: engineering (8,8), cargo (20,8), bridge (22,9). Solid fuel reserve: exactly one 5-sheet plasma stack in a crate (10,4) |
| Atmospherics | — | 9 vents / 8 scrubbers covering all 3 areas; 43 supply + 42 scrubber pipe tiles; `pipe/layer_manifold/supply` (8,8); 2× `components/tank/air` (7,10),(8,10) — **finite air supply, no refill source**; 3 air alarms (8,5),(20,5),(23,4); exhaust: scrubber line runs through a pipe hidden in wall (7,11) to `passive_vent/layer2` (7,12) — but (7,12) is a sealed 1-tile pocket walled on 3 sides + map edge, so waste gas dead-ends into a tiny buffer |
| External airlocks | 8 doors / 3 systems | West EVA: 2×2 double airlock, solid externals (3,6),(3,7) + (5,6),(5,7), cyclelinked, firedoors, chamber floor (4,6),(4,7). North dock arm: glass externals (15,12)+(15,10), vestibule (15,11). South vestibule: glass externals (15,1)+(15,3), chamber (15,2). **Zero atmos fans on the whole map** — cycling dumps chamber gas |
| Cargo loading shell | 16 poddoors | Four 4-wide banks on the north/south faces: NW (10-13,12) id `pubbywspodnw` btn (10,11); NE (17-20,12) `pubbywspodne` btn (20,10); SW (10-13,1) `pubbywspodsw` btn (10,2); SE (17-20,1) `pubbywspodse` btn (20,3). Banks sit on `/turf/open/floor/engine` with no firedoors/fans — opening one vents the entire hold |
| Window shutters | 26 poddoors | 16× id `whiteship_windows` over fulltile shuttle windows flanking the dock arms and the cargo west windows (9,3),(9,4),(9,9),(9,10), button on captain's desk (23,9); 10× id `whiteship_bridge` forming the bridge window arc (24,3),(24,4),(24,9),(24,10),(25,4-9), second button same desk (23,9) |
| EVA/emergency | — | 2× `/obj/machinery/suit_storage_unit/mining/eva` (17,5),(17,8); 2× CO₂ jetpacks (12,5); tank dispenser (19,8). **Missing: 0 fire extinguishers, 0 fire/emergency closets, 0 fire alarms, 0 flashlights, 0 defibrillators** (verified by path count) |
| Defenses | — | Bridge shutter arc + window shutters (above); secure weapon crate with 2 retro laser guns (20,8) (shares its tile with the cargo APC). No turrets or weapon hardpoints |
| Comms/misc | — | Holopad (22,6); intercom (22,9); recharger + APC on reinforced table (22,9); cell charger + hyper cell (8,3); autolathe (13,8); microwave (10,8); shower (7,3); GPS `NTREC1`, laser pointer, radio (23,4); **stale item** `/obj/item/areaeditor/shuttle` (23,4) — the type no longer exists anywhere in `.dm` code (live type: `/obj/item/shuttle_blueprints`, `code/modules/shuttle/mobile_port/variants/custom/blueprints.dm`), so the item silently fails to spawn at mapload. The same stale path appears in 28 voidcrew ship maps |

Missing-essentials verdict: ship is flyable as mapped (docking port ✓, cryopod ✓, helm ✓, engines+fuel ✓, power ✓, per-area APC/air alarm/vent/scrubber ✓). The genuine gaps are fire response (none), medical (2 medkits for a Doctor slot), and the 1-cryopod spawn bottleneck.

## Layout structure

300 tiles total; areas: cargo 138, engineering 86, bridge 44, template_noop 32. Three zones in a straight east–west line: engineering (x1-9) → hold (x9-21) → bridge (x21-25). There are **no corridors** — the hold is the circulation space; each zone pair meets at one 2-wide door.

| Zone | Bounds | Area tiles | Function |
|---|---|---|---|
| Engine nacelles ×2 | x1-2, y3-4 (S) / y9-10 (N) | 8 | External thruster pods on the west tip: 1 plasma + 1 ion thruster each; inboard SMES alcove behind "Engine Access" windoor (2,3)/(2,10), heater sealed behind plasma windows (2,4)/(2,9) |
| Fuel-pump rooms ×2 | x3-4, y3-4 / y9-10 | 8 | "engine fuel pump" + terminal + orange feed line, one per nacelle |
| West EVA vestibule | x3-5, y6-7 | 6 | 2×2 cyclelinked airlock in the notch between the nacelle arms |
| Main engineering | x5-8, y3-10 | ~40 | PACMAN pair north (5,10),(6,10); open pipe/cable spine down x6; atmos/power room x7-8: air tanks (7,10),(8,10), plasma tank (8,4), SMES (8,5), APC (8,8), cell charger (8,3), shower (7,3), chair (8,9). Hull-fin greebles (7,1) `/turf/open/floor/engine/hull`, (7,12) passive vent |
| Cargo hold | x9-21, y1-12 | 138 | One open warehouse. Shell: blast-door banks + window fins N/S, west wall x9, east wall x21. Storage bays along west wall (x10-13) and east wall (x17-20) in two bands (y8-11, y2-5). Center spine x15: ORM (15,7) dead center, dock vestibules N (15,10-12) and S (15,1-3) |
| Bridge | x21-25, y1-11 | 44 | Rounded prow: console row x24 (alert/R&D/helm/crew, S→N), 4 comfy chairs x23 facing them, captain's desk (23,9) with both shutter buttons + paperwork, second desk (23,4) with GPS/laser pointer/radio, cryopod corner (22,4), holopad (22,6), APC+recharger (22,9) |

- **Entry points (exterior):** north docking arm (15,12); south airlock (15,1); west EVA airlock (3,6-7); four cargo blast banks (16 door tiles total) — more independent ways out than any other system on the ship.
- **Internal doors:** engineering↔hold double titanium (9,6),(9,7); hold↔bridge double titanium glass (21,6),(21,7); hold↔dock vestibules (15,10),(15,3). Windoors (14,4),(14,9),(16,4),(16,9) stand alone in the open hold as lane markers beside the spine.
- **Flow:** spawn (22,4) → bridge → hold (everything routes through it) → engineering via (9,6-7). Miners suit up at (17,5)/(17,8) and exit via the nearest blast bank or south airlock; ore returns to the ORM at (15,7) without crossing any door from the banks.
- **Symmetry:** the shell is near-perfectly mirror-symmetric about the horizontal axis y=6.5 (66 of 150 mirror tile-pairs byte-identical; most others are direction-mirrored equivalents). Furnishing deliberately breaks the mirror (fuel/water tanks NW vs ore boxes SE, medkits SW (13,5) vs autolathe NW (13,8), cryopod only on the bridge's south side).

## Visual language & vibe

**(a) Inventory.** Floor palette by zone: engineering is raw — 55 plating, 2 dark iron, 28 titanium walls (10 diagonal + 18 nodiagonal); cargo is 64 dark `engine` floor, 40 dark iron, 16 light iron (reserved for the storage-bay table tiles under the wall windows), 12 plating (under the window fins); bridge is 18 dark iron + 10 plating under the window arc. Walls are exclusively titanium/titanium-nodiagonal. Windows: 26 fulltile reinforced shuttle windows (all shutter-stacked), 18 directional reinforced (nacelle alcoves + the 12 storage-bay table tiles), 4 plasma (heater bays). Decal language: 32 full `box` + 16 `box/corners` (framing storage tiles and threshold corners), 20 `stripes` (lane/threshold marking at every door bank and the EVA chamber), 2 `caution/stand_clear` (at the SMES), and — dominating everything — **281 dirt + 161 dust cleanables, ~2 grime decals per floor tile** (the top stacks in the stats file are all dirt+dust combos). Lighting: exactly 12 full-size tubes for 218 floor tiles (0.55/10); no small bulbs; the hold's middle band has zero fixtures and reads as a dark warehouse. Clutter is low (1.61/10), signage/wall-gear 0.46/10, flora zero, pixel-nudges sparse and purposeful (0.69/10: toolboxes, radio, GPS, pen/paper bin on the captain's desk, wall buttons).

**(b) The read.** This is a *derelict recovery ship that never got cleaned* — lived-in, worn, working-class. The monochrome shell (charcoal engine-floor and dark iron against flat gray titanium) is broken only by yellow hazard stripes and, in engineering, a saturated tangle of red/blue/orange pipe and yellow cable that screams "the machines are the decor." The grime is the single loudest statement: dirt on essentially every tile says decades of boots and no janitor. Lighting sells neglect too — pools of tube light at the workstations (the two x10/x20 wall rows, the bridge consoles, the PACMANs) with big dark floor between them. The strict port/starboard mirror of the shell against deliberately un-mirrored contents reads as "same bones, stuff landed where it landed," which is exactly how a real freighter accumulates character. The bridge is the one "nice" room: four dark consoles, four comfy shuttle chairs, a paperwork desk with pen and folders — the captain's pretension of civilization, one door away from the dirt. Camera moments: **(1)** standing at the helm (24,7) looking east through the 10-window shuttered arc — the only panoramic view on the ship, especially in the second the shutters grind open; **(2)** mid-hold at the ORM (15,7) with a blast bank open to space — hazard-striped dark floor, sparse light, the ship reduced to raw volume. Rules a swapped-in module must follow to feel native:

1. **Stay dirty and dim:** dirt/dust on nearly every floor tile, full tubes only at workstations, never uniform bright lighting, no clean white/medical flooring anywhere.
2. **Speak the existing decal grammar:** `box`/`corners` to frame storage, `stripes` at thresholds, yellow-on-charcoal only; titanium walls; dark iron/engine floors in working spaces, light iron only under wall-window storage tables.
3. **Furnish asymmetric, prop-working-class:** crates, ore, tools, tanks — the most domestic objects aboard are a microwave and a donk-pocket spawner; anything plush, scientific, or clinical will read as off-ship.

## Modularization assessment

The hull merits conversion, but carefully: at 300 tiles the *hold is the identity*, so slots should carve up the hold's storage bays, never the spine or shell. All bays are ~4×4 (16 tiles) and currently hold exactly the kind of content modules would replace (tables, gear crates, a console or two):

| Slot | Bounds | Size | Current content | Variant ideas |
|---|---|---|---|---|
| NW bay | x10-13, y8-11 | 4×4 | fuel/water tanks, microwave, toolbox table | galley/mess, fuel & propellant store, smuggler's stash |
| NE bay | x17-20, y8-11 | 4×4 | KA/drill crate, tank dispenser, autolathe-adjacent, weapon crate + APC at (20,8) | armory, EVA/suit store, workshop |
| SW bay | x10-13, y2-5 | 4×4 | medkits, utility belts, plasma-sheet crate, multitools | medbay nook, tool crib, passenger bunks |
| SE bay | x17-20, y2-5 | 4×4 | mining gear crate, SSU-adjacent, ore boxes, order console at (20,5) | mining outfitter, ore processing, vendor corner |

- Optional coarser scheme: merge N+S per side into two 4×10 side slots (x10-13 / x17-20, y2-11).
- **Must stay permanent hull:** the bridge (sole cryopod (22,4), helm, all ship consoles); the engineering core x1-8 (engines, heaters, fuel line, SMES/PACMAN, atmos tanks); the center spine x15 (docking port (15,12), both vestibules, ORM); the entire shell including blast banks, window fins, and shutter ids/buttons.
- **Traps a conversion must handle:** the bays are not self-contained — each quadrant holds poddoor buttons (10,2),(10,11),(20,3),(20,10), vents/scrubbers ((11,3),(11,10),(13,2),(13,11),(17,2),(17,11),(19,3),(19,10)), and the NE bay holds the **only cargo APC (20,8) and an air alarm (20,5)**. The main atmos/cable trunk is the y=7 row across x9-21 plus the x15 spine, entering engineering/bridge through the (9,7)/(21,7) door tiles — module edges must preserve or reroute it. Shutter ids (`pubbywspod*`, `whiteship_*`) must stay unique if bays are duplicated as modules.

## Patterns worth copying / anti-patterns

**Copy:**

- **Shutter-over-window stacks as the hull's "armor" idiom:** 26 poddoor+fulltile-window tiles under three independent ids (`whiteship_windows`, `whiteship_bridge`, + 4 cargo-bank ids) give one-button lockdown per face from the captain's desk (23,9). Splitting ids per face/room is exactly the granularity a modular system needs.
- **Engine/heater dir discipline:** both plasma thrusters (1,4),(1,9) and their heaters (2,4),(2,9) share dir=4, which is what `set_heater()` requires (`engine/fuel.dm:82-94`) — a cheap, verifiable convention for any engine module.
- **Real airlocks everywhere:** all 3 exterior passages are double-door, cyclelinked, firedoor'd (8 external airlocks on a 300-tile ship). The west 2×2 vestibule using paired external airlocks on both faces is a tidy small-hull pattern.
- **Decal signage instead of objects:** box/corner-framed storage bays and stripe lanes make the hold self-explaining without a single sign object.
- **Closed gameplay loop placed by hand:** ore box/SSU/gear crates (E bays) → ORM at dead center (15,7) → points spent at the order console (20,5) two tiles from the gear — mining works out of the box; both miner slots have matched gear pairs.

**Avoid:**

- **Stale typepaths in maps:** `/obj/item/areaeditor/shuttle` (23,4) no longer exists in code (superseded by `/obj/item/shuttle_blueprints`); the item silently never spawns, and 28 ship maps share the rot. The modular program should lint every dmm path against compiled types.
- **Spawn capacity vs crew size:** 1 cryopod (22,4) for 8 job slots — late joiners queue behind a 5-second wake-up stun (`machine.dm:37-41`). Any converted variant should scale pods to slots.
- **Jobs without facilities:** a Medical Doctor slot backed by exactly 2 medkits (13,5) — no defib, bed, or medical machinery; the R&D console (24,6) is legacy loot with no protolathe. Either facility or job slot should give.
- **Zero fire response:** 0 extinguishers, 0 fire closets, 0 fire alarms, 0 airlock fans — on a ship carrying a fueltank (10,10), a plasma tank (8,4), and plasma sheets, whose hold is deliberately vented to space.
- **Dead-ended atmos:** scrubber exhaust terminates in a sealed 1-tile pocket (7,12) that back-pressures once full, and ship air is finite (2 air tanks, no refill). Modules with atmos should vent to actual space or add margin.
- **Buried maintainables:** heaters fully sealed behind plasma windows (2,4),(2,9) and SMES in windoor+window alcoves (2,3),(2,10) can't be wrenched/replaced without deconstruction; the (7,12) vent needs a spacewalk. Keep serviceables reachable in module design.
- **Lint false-positive confirmation:** the lint's 13 "door has no through-path" warnings are all poddoor-over-window stacks (9,3-4),(9,9-10),(24,3-4),(24,9-10),(25,4-9), and its "unreachable pockets" are the 4 external thruster tiles, 2 sealed heater bays, and 2 hull-fin greebles (7,1),(7,12) — all by design, not defects.


# Ship Study — Midway-class Atmospherics Mining Vessel (ship_midway.dmm)

- Map: `_maps/voidcrew/ships/ship_midway.dmm` (TGM, 32×18 = 576 tiles, 463 hull/floor tiles, 113 `/area/template_noop` space tiles)
- Template: `voidcrew/mapping/shuttles/midway.dm`
- Evidence base: full TGM parse (249 tile keys expanded programmatically), template .dm, render `data/minimaps/ship_midway-1.png`, lint/stats inputs (verified where cited)

## 1. Identity & role

- **Class:** "Midway-class Atmospherics Mining Vessel" (`short_name = "Midway-Class"`), `/datum/map_template/shuttle/voidcrew/midway`.
- **Unlock cost:** `part_requirements = list(PART_CLASS_TRADE = 2, PART_CLASS_MISC = 1)` — 2 Trade-class + 1 Misc-class ship parts.
- **Crew complement (9 slots):** Captain ×1 (officer), Quartermaster ×1, Medical Doctor ×1, Atmospheric Technician ×2, Cargo Technician ×2, Assistant ×2 (`midway.dm:7-45`).
- **Docking port:** `/obj/docking_port/mobile/voidcrew/midway`, `port_direction = 8`, `preferred_direction = 2`; map instance at **(24,18)** with `dir = 2`, stacked with the north external airlock + tiny fan — the ship's primary dock hatch is on the north face of the Mining Dock.
- **NPC ship:** No. No reference to `midway` anywhere under `voidcrew/modules/npc_ships/`.
- **Role as built:** a self-contained gas-refinery + plasma-mining workhorse. The layout closes a resource loop: Mining Dock (NE) brings in ore/plasma → Atmospherics (N-center) filters/bottles gas on color-coded pads → plasma tanks (5,2)/(5,17) feed both the two anchored PACMAN generators and the two plasma thrusters via named "engine fuel pump"s (4,3)/(4,16). Jobs match facilities exactly on paper: 2 atmos techs get a real gas lab, 2 cargo techs get a freight bay + mining dock + cargo console, QM gets command-adjacent oversight, MD gets a small medbay.
- **Lineage:** this hull is a conversion of the /tg/ whiteship family. All 59 poddoors carry `whiteship_*` ids identical to `_maps/shuttles/whiteship_box.dmm` et al., and the captain's GPS is tagged `"NTREC1"` (31,10) — the same recycled tag found in `ship_box.dmm` and `ship_boyardee.dmm`. Treat it as a derelict-hull refit, and see §6 for why the recycled ids are a live hazard.

## 2. Systems inventory

All coordinates BYOND (x right, y up, origin 1,1 bottom-left).

| System | Count | Type / locations |
|---|---|---|
| Mobile docking port | 1 | `/obj/docking_port/mobile/voidcrew/midway` (24,18) |
| Cryopods (spawn points) | 2 | `/obj/machinery/cryopod` (18,3), (18,4) dorms; `/obj/machinery/computer/cryopod` wall-nudged at (18,4). Pods self-register as spawn points (`voidcrew/modules/cryo/machine.dm:21`); join picks a random pod (`voidcrew/edits/mobs/new_player.dm:142`), so 2 reusable points serve all 9 slots — functional but tight. |
| Helm / ship consoles | 1 helm | `/obj/machinery/computer/helm` (31,8) `dir=8`, `/obj/machinery/computer/monitor` (31,11), `/obj/machinery/computer/crew` (30,12), `/obj/machinery/holopad` (29,9), `/obj/machinery/computer/voidcrew_cargo` (22,16) in Mining Dock |
| Thrusters | 4 | West wall: `/obj/machinery/power/shuttle_engine/ship/electric` (1,2), (1,17); `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` (1,3), (1,16), all `dir=4`, on `/turf/open/floor/plating/airless` nacelles with `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` (2,3), (2,16) and "Engine Access" windoors (2,2), (2,17) |
| Power generation | 2 | `/obj/machinery/power/port_gen/pacman` (3,5), (3,6), both `anchored = 1`. **No other generation** — ship runs on mined plasma. |
| Power storage | 3 SMES | `/obj/machinery/power/smes/engineering` (2,2), (2,17), (5,6 — `charge = 1e6`, precharged); 3 `/obj/machinery/power/terminal` (3,2), (3,17), (5,5); 78 `/obj/structure/cable` segments |
| APCs | 9 | One per area: (3,5) Eng, (4,8) Cargo, (6,13) Eng Storage, (16,14) Atmos, (25,14) Mining, (16,5) Dorms, (17,10) Hallway, (25,5) Medbay, (28,8) Bridge — all `auto_name` directional variants |
| Distro/waste net | full ship | Supply layer-4 + scrubber layer-2 smart manifolds run the hallway spine (y=9, x5–29) into every room; 10 `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4`, 9 `/.../vent_scrubber/on/layer2`, 9 `/obj/machinery/airalarm` (5 north, 3 south, 1 west) |
| Gas lab (Atmospherics) | 1 loop | `mixer/airmix` (14,15), `filter/atmos/flipped/o2` (15,14), `.../n2` (17,14), pump `"Air to Distro"` (11,15), cyan air pipe spine y=15; 3 canister pads on color-coded floors: air (x11–12, y16–17, `floor/engine/air`), O2 (x14–15, `floor/engine/o2`), N2 (x17–18, `floor/engine/n2`), each with monitored output vent + input injector pair; waste orange manifolds (3,3), (3,16), (5,3), (5,16); `passive_vent` (18,12) |
| Gas storage | 3 tanks | `components/tank/plasma` (5,2), (5,17); `components/tank/air` (7,16) — all in the engineering blocks, not in Atmospherics |
| External airlocks | 4 | (6,9), (6,10) — Cargo bay inner pressure doors (the bay's west face is 4 `poddoor`+`fans/tiny` tiles (2,8)–(2,11), id `whiteship_port`); (24,18) north dock hatch + fan; (24,1) south Medbay hatch + fan. 6 `/obj/structure/fans/tiny` total |
| EVA / emergency gear | — | 2 `suit_storage_unit/atmos` (4,2), (7,17); 2 `suit_storage_unit/mining/eva` (22,17), (26,17); `closet/firecloset/full` (4,17); `closet/emcloset/anchored` (22,5); `crate/internals` (4,11); `tank_dispenser/oxygen` (26,14); `space_heater` (6,13) |
| Defenses | 0 weapons | No turrets, no guns mapped. The armor is shutters: 59 `/obj/machinery/door/poddoor` over full-tile reinforced shuttle window spawners — 41× id `whiteship_windows`, 14× id `whiteship_bridge`, 4× id `whiteship_port` — driven by 4 `/obj/machinery/button/door`: cargo "Blast Door Control" (3,8), (3,11); bridge "Windows Blast Door Control" + "Bridge Blast Door Control" both at (28,11) |

**Flags / gaps:**

- **No built ore redemption machine** — only `/obj/item/circuitboard/machine/ore_redemption` lying at (25,17). Two cargo techs + a mining dock with pickaxes/scanners (22,15) but nowhere to redeem ore. Same pattern in Medbay: `/obj/item/circuitboard/computer/operating` (23,3) next to a built `table/optable` (26,3) — boards instead of machines.
- **No firelocks anywhere** (zero `/obj/machinery/door/firedoor`), no disposals, no T-comms, no extinguishers mapped outside the firecloset. Gravity is area-default as usual for voidcrew.
- **Atmospherics has zero light fixtures** (10 working + 10 broken lights ship-wide; none in AT).
- Lint's 20 "door has no clear through-path" flags are **all false positives** — every one is a poddoor+window hull shutter, not a walkable door (verified e.g. (13,1), (32,9): `window/reinforced/shuttle` spawner + poddoor on plating).
- Lint's "furniture-locked tile (7,3)" is a **true positive**: the rack holding `pipe_dispenser` + electrical toolbox + light tubes is boxed in by walls (7,2)/(8,3), a fueltank (6,3), and a second rack (7,4). Contents are unreachable.

## 3. Layout structure

Four wing blocks around a central east–west hallway spine, with a bridge pod on the east tip and a cargo blister on the west. Strong north/south symmetry: engineering stack west, atmos/dorms center, mining/medbay east.

| Zone | Area path suffix | Bounds (x, y) | Floor tiles | Function |
|---|---|---|---|---|
| Engineering | `/midway/engineering` | x1–8, y1–7 | 50 | SW block: PACMANs, SMES, plasma tank, both south thrusters, tool racks |
| Engineering Storage | `/midway/engineering/storage` | x1–8, y12–18 | 51 | NW block: mirror power plant (SMES/tank/thrusters) + janitorial (mop cart, watertank, shower), suit storage |
| Cargo Bay | `/midway/cargo` | x2–6, y8–11 | 20 | West blister: engine-floored freight bay, blast-door face to space |
| Central Hallway | `/midway/hallway` | x7–26, y8–11 | 67 | Spine; carries cable + both pipe networks at y=9 |
| Atmospherics | `/midway/atmospherics` | x10–19, y11–18 | 69 | N-center: tank gallery (y13–18) behind plasma windows, canister pads, filter loop |
| Dormitories | `/midway/dorms` | x10–19, y1–8 | 66 | S-center: mess hall + kitchen + 4-tray hydroponics + 2 beds + both cryopods |
| Mining Dock | `/midway/cargo/mining` | x21–27, y11–18 | 47 | NE: cargo console, autolathe, mining EVA SSUs, **main dock hatch (24,18)** |
| Medbay | `/midway/medbay` | x21–27, y1–8 | 47 | SE: optable, medkits, emergency closet, south hatch (24,1) |
| Bridge | `/midway/bridge` | x27–32, y6–13 | 46 | East pod: helm, crew monitor, captain's locker, shutter controls |

**Topology & flow:**

- Single-load-bearing corridor: everything connects through the y8–11 spine. There is no loop; the bridge is a dead end past command airlocks (27,9)/(27,10), and each wing is a dead end off the spine.
- Door hierarchy (all named): `"Engineering"` airlocks (7,7), (7,12); `"Atmospherics Tank"` atmos airlocks (14,13), (15,13) + atmos airlocks (14,11), (15,11); `"Crew Quarters"` public glass (15,6), (15,8); mining airlocks (24,11), (24,13); medical glass (24,6), (24,8); `"Bridge"` command (27,9), (27,10). Cargo connects via two *external* airlocks (6,9)/(6,10) used as interior doors.
- Wing interlocks: each atmos/dorms room pair enters through a 2-wide vestibule off the spine; the atmos tank gallery is a second inner door deep — a deliberate two-door airlock logic for the gas farm.
- Adjacency logic: dirty/loud rooms (engineering, atmos, cargo) sit on the west/center; clean/crew rooms (dorms, medbay) south/east; the two industrial pairs mirror each other across the spine. The dorms north wall notches into the spine with window shutters (14,7) — the mess hall borrows light/view from the corridor.
- Entry points: north dock hatch (24,18) → Mining Dock; south hatch (24,1) → Medbay; cargo west face (blast bay); every other hull face is wall or shuttered window.

## 4. Visual language & vibe

### (a) Inventory

- **Floor palette:** `/turf/open/floor/iron` 183 tiles (default grey), `/turf/open/floor/plating` 109 (work zones, under shutters), `floor/engine` 12 (cargo bay's hazard-yellow industrial floor), plus 12 color-coded gas pads (`engine/air`/o2/n2 ×4 each). Walls: `titanium` 101 + `titanium/nodiagonal` 42.
- **Zone trim decals** (4.59 decals/10 tiles — heavy): green `tile/green` + anticorner borders in Dorms (x11–18, y2–5); blue `tile/blue` borders in Medbay (x22–26, y2–5) and Bridge checkering (x28–31, y7–12); brown in Mining Dock (x22–26, y14–17); yellow `stripes` at the cargo blast doors (3,8)–(3,11).
- **Windows:** full-tile reinforced *shuttle* windows under every exterior shutter (55 spawner stacks); reinforced **plasma** windows (14 directional spawners) forming the atmos tank-gallery face at y15–17 and the engine-room peek windows (2,3), (2,16).
- **Lighting:** 0.62 lights/10 tiles — sparse — and exactly half (10/20) are pre-broken `/obj/machinery/light/broken`. Working lights are single-tube, wall-pinned, one or two per room; Atmospherics has none at all.
- **Clutter:** 1.91 clutter items/10 tiles, 0.94 pixel-nudged atoms/10 — nudging is reserved for table dressing (salt/pepper/plates/forks at (14,4), knife/rollingpin/glasses at (14,2), toolbox offsets at (7,3)/(7,4)) and wall gear (cryo console, buttons, intercom at (28,12)).
- **Decay layer:** 62 dust decals + 14 blood splatters ship-wide, concentrated in the mess hall (12,3)/(13,5), medbay (22,5)/(26,4), bridge (29,8)/(30,10), and along the spine.
- **Density character:** 2.31 objects/floor-tile overall; lint's densest rooms are the dorms (2.94 obj/t) and engineering storage (2.55), the emptiest is Atmospherics (1.32) — big open industrial floor.

### (b) The read

- **Atmospherics (N):** the ship's showpiece and its mood-setter — a *cathedral of gas*. The purple plasma-window gallery across y15–17 glows against bare titanium, cyan air pipes run exposed down y15, and the three color-coded pads (dark air tiles, blue O2, green N2) read like altar steps. Zero light fixtures: the room is lit by its own pipework and window glow. Clinical-industrial, slightly sacred.
- **Dormitories (S):** *lived-in mess hall gone feral.* Green homestyle trim, a four-tray hydroponics wall (11,2–5), a fully dressed dinner table (plates, forks, salt, pepper at (14,4)), fridge left `open` (16,2), synthmeat and flour out — and then blood splatters across the dining floor and two cryopods parked against the east wall next to brown-sheeted beds. The story: a crew that cooks, farms, and bleeds in the same room.
- **Engineering (SW) + Storage (NW):** *working bilge.* Bare plating, anchored PACMANs on the floor, racks of toolboxes, a fueltank next to a welding tool (6,3), one working and one broken tube per room. The north block doubling as the janitor's closet (mop cart (5,13), watertank (3,13), shower (3,15)) is pure workboat pragmatism.
- **Cargo Bay (W):** *loading dock.* Hazard-striped engine flooring, blast-face to space, a single loose hyper-capacity cell (5,9) and crates. Martial-industrial, no wasted tiles.
- **Mining Dock (NE):** brown-trimmed mudroom — EVA/mining suit units flanking the north hatch, pickaxes and scanners dumped on a rack (22,15), autolathe and cargo console along the west wall. The airlock *is* the room's front door: this is where the ship meets the world.
- **Medbay (SE):** *back-alley clinic.* Sterile blue trim and an operating table, but the computer is a loose circuit board, medkits sit on tables, an emergency closet stands in the corner, and there's blood on the floor tiles. Reads under-equipped by design, not by omission.
- **Bridge (E):** *gunboat cockpit.* Blue-check deck, two comfy shuttle chairs behind a console bank, and the entire east face (x32, y7–12) is one panoramic shuttered window. Blood and dust on the command deck undercut the formality — a warship's bridge on a tramp freighter.
- **Camera moments:** (1) standing on the bridge as the `whiteship_bridge` shutters retract to reveal open space through the x32 window wall; (2) the atmos gallery — purple plasma glass, cyan pipe spine, three color-coded pads — the one composition every player will screenshot.
- **Symmetry:** the plan is mirror-symmetric (N/S wings, twin engine nacelles), but the dressing is deliberately asymmetric (blood, broken lights, clutter) — order in the hull, entropy in the rooms.

**Rules a swapped-in module MUST follow to feel native:**

1. Keep the grime: dust decals, at least one pre-broken light, and sparse single-tube lighting. A clean, fully-lit module will read as foreign immediately.
2. Respect the trim language: one floor-decal accent color per zone, bordered (tile + anticorner), against plain grey iron and titanium — no full-tile fancy floors outside engine/hazard pads.
3. Expose the work: visible cable/pipe runs, floor-level machinery on plating, and hand props that imply a shift routine (tools, food, fuel) — nothing decorative-for-its-own-sake.

## 5. Modularization assessment

This hull merits conversion: it's a mid-size, well-zoned workhorse whose four wing blocks are already cleanly separated by the spine, and it has no existing modular markers (zero `/obj/modular_map_root` in the map). Reference pattern: `/obj/modular_map_root/ship_upgrade` slot markers + module DMMs on `/area/template_noop` (`_maps/voidcrew/ships/ship_scarab_a.dmm`, `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`).

**Must stay permanent hull:**

- Bridge pod (x27–32, y6–13) — helm, shutter controls, command airlocks.
- The hallway spine (x7–26, y8–11) — it carries the entire power cable run (y=9), both pipe networks, and the only inter-room paths.
- Engine core: both west nacelles (x1–5, y1–7 and y12–18 edges) with thrusters, plasma tanks, PACMANs, SMES.
- Docking hatch (24,18) and the docking port object itself.
- Atmospherics gas loop — it *is* the ship class; modularizing it would orphan the "Atmospherics Mining Vessel" identity. (Option: keep the filter loop permanent, make only the tank gallery y15–18 a display slot.)
- Spawn contract: the ship's only cryopods sit in the dorms — if the dorms become a slot, **every dorms-variant module must ship ≥2 cryopods** or the ship becomes unjoinable (`ship_join_menu.dm:107` rejects ships with zero spawn points).

**Candidate slots:**

| Slot | Bounds | Size (W×H) | Module variant ideas |
|---|---|---|---|
| A — Dormitories | x10–19, y1–8 | 10×8 | Default mess+farm+cryo; Barracks (4+ cryopods, fixes the 2-pods/9-slots squeeze); Bar & kitchen; Medical ward annex |
| B — Medbay | x21–27, y1–8 | 7×8 | Default clinic; Surgical suite (built operating computer, stasis beds); Chemistry/lab; Psych + dorm overflow |
| C — Mining Dock | x21–27, y11–18 | 7×8 | Default dock; Ore processing (built ORM + furnace — fixes the board-only gap); EVA/expedition bay; Robotics/salvage |
| D — Engineering Storage | x1–8, y12–18 | 8×7 | Default stores/janitorial; Power upgrade (TEG or second SMES bank); Secure armory/gear room |
| E — Cargo blister | x2–6, y8–11 | 5×4 | Default freight bay; Hangar/drone pad; Hydroponics annex; Guest bunks |

Slots A–C are the high-value trio: they swap cleanly along the spine edge, each already has its own APC/air alarm/vents inside the bounds, and their variants directly patch this hull's facility gaps. Slot E is small but self-contained (own APC, blast face). Slot D must preserve the north nacelle column (x1–5) — only the x6–8, y13–18 interior is truly swappable, so treat D as a 3×6 mini-slot inside those bounds.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **Color-coded gas pads** (`floor/engine/air`/o2/n2 at y16–17) with matched monitored vent/injector pairs — instant legibility for atmos players; cheap to reuse in modules.
- **Shuttered-window hull**: 55 window-spawner + poddoor stacks give an armored hull with zero weapons and one-button lockdown (bridge buttons (28,11)). Great civilian-ship defense idiom.
- **One APC + one air alarm + vent & scrubber per named area** (9/9 areas covered) — the lint table confirms full coverage; make this a module acceptance test.
- **Closed resource loop as layout**: mining → atmos → fuel → engines is readable from the floorplan alone. Modules that plug into the loop (ore processing, power upgrade) will feel native.
- **Named airlocks everywhere** ("Crew Quarters", "Atmospherics Tank", "Engine Access") — near-zero cost, big navigation win.
- **Precharged SMES** (`charge = 1e6` at (5,6)) so round-start ships aren't dark.

**Avoid:**

- **Legacy id reuse**: all 59 poddoors use `whiteship_*` ids shared verbatim with `_maps/shuttles/whiteship_*.dmm` and at least one ruin (`wasteland_crash_cult.dmm`). If two hulls with matching ids ever share a z-level, blast buttons can cross-trigger. Modular conversion must namespace ids per hull (e.g. `midway_windows`) — and module DMMs should take the slot id as their own namespace.
- **Recycled GPS tag `"NTREC1"`** (31,10) duplicated in `ship_box.dmm` and `ship_boyardee.dmm` — duplicate tags poison GPS lists. Unique tag per hull.
- **Circuit boards in place of machines**: ORM board (25,17) and operating computer board (23,3) leave the QM/miners and the MD without functioning core facilities despite dedicated job slots. Map the machine or don't map the board.
- **Spawn capacity vs crew size**: 9 job slots against 2 cryopods and 2 beds. Pods are reusable spawn points so it *works*, but two players picking the same pod spawn stacked. A module slot contract should scale pods to slots.
- **External airlocks as interior doors** (6,9)/(6,10) — cargo traffic pays exterior-door cycle behavior for an internal path; use a double-door vestibule or glass airlock instead.
- **Genuinely sealed storage**: rack (7,3) is walled in on all four sides (walls (7,2)/(8,3), fueltank (6,3), rack (7,4)) — its pipe dispenser and toolboxes are unreachable. Verify reachability by adjacency, not by eye.
- **Half the lights pre-broken** (10/20) — evocative once, but as a pattern it punishes modules with no janitor; if a module uses broken-light dressing, ship a light replacer nearby (the hull does: (6,5)).
- **No firelocks**: 59 blast shutters and zero firedoors means any breach is whole-wing. Modules should place firedoors at their spine-facing thresholds.


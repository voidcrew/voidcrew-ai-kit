# Ship Study — Test Modular Ship (ship_test_modular.dmm)

**Scope note.** This is not a playable ship; it is the demo/test harness for voidcrew's modular-upgrade system (`voidcrew/modules/ship_upgrades/`). Every claim below was verified against `_maps/voidcrew/ships/ship_test_modular.dmm`, `voidcrew/mapping/shuttles/test_modular.dm`, `voidcrew/modules/ship_upgrades/ships/test_modular.dm`, `ship_upgrades.toml`, the module DMMs, and `data/minimaps/ship_test_modular-1.png`. Map is 8×9 tiles (72 total; 47 floor, 25 wall — matches the stats file).

## 1. Identity & role

- **Class:** Test-class — `/datum/map_template/shuttle/voidcrew/test_modular` (`voidcrew/mapping/shuttles/test_modular.dm:8`). The file header says it plainly: "A simple test ship template that demonstrates the modular upgrade system."
- **Purpose:** minimal hull that proves the upgrade-slot loader works. It is the smallest possible "ship with slots," not a designed vessel.
- **Unlock cost:** free — `part_requirements = list()` with the comment `// Free ship for testing` (`test_modular.dm:12`).
- **Crew complement:** 4 total — 1× "Test Captain" (officer, `/datum/outfit/job/captain`, `JOB_CAT_COMMAND`) + 3× "Test Crew" (`/datum/outfit/job/assistant`, `JOB_CAT_ASSISTANT`) (`test_modular.dm:17-31`).
- **Upgrade slots:** `has_upgrade_slots = TRUE`, `upgrade_slot_ids = list("cargobay", "engineroom")` (`test_modular.dm:14-15`).
- **Theme variant:** `/test_modular/pirate` (`theme = "pirate"`, suffix `test_modular_pirate`) with a real map on disk (`ship_test_modular_pirate.dmm` — wood floors, `/turf/closed/wall/mineral/wood` walls, wooden airlocks). Both DM files are in `tgstation.dme` (lines 6813, 7140).
- **NPC ship:** no. A recursive grep for `test_modular` over the entire `voidcrew/` tree hits only the four system files (template, module defs, loader, TOML) — nothing under `voidcrew/modules/npc_ships/`.

The layout serves the role by being nearly nothing: one open cabin, a helm, and two marked 3×3 patches where modules land. Its job is to exercise the loader, not to be flown.

## 2. Systems inventory

This hull is missing almost every "required part" of a working ship. Inventory of what exists:

| System | Present? | Evidence |
|---|---|---|
| Mobile docking port | 1× `/obj/docking_port/mobile/voidcrew/test_modular` at **(8,6)**, `dir = 1` (NORTH). Template sets `port_direction = SOUTH`, `preferred_direction = NORTH` (`test_modular.dm:35-39`) | dmm key `"d"` |
| Helm console | 1× `/obj/machinery/computer/helm` at **(6,5)** | key `"c"` |
| Cryopods (spawn points!) | **NONE** | not in dmm; cryopods self-register via `/obj/machinery/cryopod/connect_to_shuttle` (`voidcrew/modules/cryo/machine.dm:16-18`), so with zero pods the 4 job slots have no spawn point. Fallback spawn behavior with no pod is unverified — likely broken/undefined |
| Engines / thrusters | **NONE** — not on the hull, and the `engine_*` modules contain no thruster objects either (see §5) | dmm + `_maps/voidcrew/ship_modules/test_modular/engine_basic.dmm`, `engine_advanced.dmm` |
| Power chain | **NONE** — no generator, SMES, APC, or cable anywhere | stats file (0 APCs), dmm |
| Atmospherics | **NONE** on hull — no distro pipes, vents, scrubbers, air alarms. `engine_advanced` module adds 2 loose `/obj/machinery/portable_atmospherics/canister/oxygen`, unconnected | module dmm |
| External airlocks | 2× `/obj/machinery/door/airlock/shuttle` at **(8,5)** and **(8,7)**, flanking the docking port | key `"h"` |
| Atmos fans / holofans at airlocks | **NONE** | dmm |
| EVA / emergency gear | **NONE** on hull; modules add wall extinguisher holders (`/obj/structure/tank_holder/extinguisher`: 1 in `engine_basic`, 2 in `engine_advanced`) | module dmms |
| Defenses | **NONE** | dmm |
| Lighting | **NONE** — 0.00 lights/10 tiles (stats file) | dmm |

**Flagged essentials missing:** cryopods (critical — 4 jobs, 0 spawns), all power, all atmos, all lighting, engines. Note the power situation is worse than it looks: `/area/shuttle/voidcrew` sets `requires_power = TRUE` (`voidcrew/mapping/areas.dm:2`), overriding base `/area/shuttle`'s `requires_power = FALSE` (`code/game/area/areas/shuttles.dm:7`). With no APC anywhere, the helm console is permanently unpowered. Gravity is fine (`default_gravity = STANDARD_GRAVITY`, `shuttles.dm:9`). The ship "works" as a loader test only because the loader doesn't need a live helm.

## 3. Layout structure

One undifferentiated cabin inside a titanium shell; there are no rooms in the mapping sense (single area, single open space). The lint pass agrees: 1 room, 42 tiles.

| Zone | Function | Bounds (x,y) | Tiles |
|---|---|---|---|
| Cabin | everything: bridge, living space, slot pads | (2,2)–(7,8) | 42 (6×7) |
| — `cargobay` slot footprint | module load zone, root marker at (3,7) | (2,6)–(4,8) | 9 (3×3) |
| — `engineroom` slot footprint | module load zone, root marker at (3,3) | (2,2)–(4,4) | 9 (3×3) |
| Docking face | port + airlocks on east wall | (8,5)–(8,7) | 3 |
| Helm nook | chair (5,5) + helm console (6,5), dead center | (5,5)–(6,5) | 2 |

- **Hull shell:** west wall is a solid 9-tile titanium run (x=1); north/south walls (y=9, y=1) are titanium except a window at (5,9) and (5,1) (grille + reinforced shuttle window via `/obj/effect/spawner/structure/window/reinforced/shuttle`, `code/game/objects/effects/spawners/structure.dm:163-166`, on plating); east wall is titanium except the 3-tile docking assembly.
- **Topology:** trivially open. Every interior tile is reachable from every other; the only "flow" is center (helm) → east (airlocks).
- **Adjacency choices:** the two slot pads are stacked along the west wall with a 1-tile gap (y=5) between them, leaving the east half of the cabin clear for the helm and the walk path to the airlocks. The slot pads touch the west wall, so a 3×3 module loaded there forms a natural alcove.
- **Entry points:** the two shuttle airlocks at (8,5)/(8,7) are the only way in/out. Both open directly onto the docking-port tile (8,6) — the standard voidcrew mating triptych, though scarab does it fancier (port `dir = 8` plus pre-open poddoor shutters with `id = "scarab_a_airlocks"`, `ship_scarab_a.dmm:483-489`).

## 4. Visual language & vibe

**(a) Inventory.** The palette is as flat as it gets: `/turf/open/floor/iron` everywhere inside (45 of 47 floor tiles), plating only under the two windows, `/turf/closed/wall/mineral/titanium` for all 25 walls. Per the stats file: 0.19 objects per floor tile, and a perfect row of zeros — 0 decals, 0 lights, 0 clutter, 0 flora, 0 signage, 0 pixel-nudged atoms. The lint's lone flag is a bare 7-tile wall run at (1,2)–(1,8): the entire interior face of the west wall has nothing on or against it. The pirate variant swaps in wood floors, wooden mineral walls, wooden airlocks, and directional east/west window pairs — same geometry, warm brown palette.

**(b) The read.** There is exactly one "room" and it is going for *nothing* — this is a greybox, a developer wireframe. The color story is mid-grey on dark-grey (iron floor against blue-black titanium), the light level is effectively "engine default with no fixtures," and the clutter story is one chair and one console. And yet two tiny compositions betray intent:

- The chair at (5,5) faces **north** (`dir = 1`) — not at the helm console to its east, but at the grille window at (5,9). Read generously, the one seat on the ship is aimed at the only view; the helm is a stand-up station beside it. On a hull with zero decoration, that's the closest thing to a camera moment: a lone chair pointed out a window at space.
- The east docking face — airlock, port, airlock in a strict vertical triptych — is the only symmetrical composition and the only place the hull has any "designed" rhythm. It's what a player would actually remember: the airlock pair.

Mood in one word: **sterile** — not clinical-sterile (which takes white floors and lights to sell), but placeholder-sterile. Nothing here implies inhabitants.

Rules a module author must follow to feel native to this hull:

1. **Bring your own everything.** The hull contributes no lighting, decals, or trim; a module that assumes ambient dressing (as scarab modules can) will float in a void. Any light, decal, or atmosphere must ship inside the module.
2. **Match the flat industrial palette** — plain iron floors, no fancy turfs — or the module will read as a foreign patch on a 6×7 grey field. (For the pirate theme, match wood-on-wood instead, as `cargo_basic_pirate.dmm` correctly does.)
3. **Stay in the 3×3 footprint with a center connector.** The pads are sized exactly for it; anything larger would overwrite the cabin's walk path or the west wall.

## 5. Modularization assessment

This hull does not *merit* conversion — it **is** the conversion system's own minimal reference implementation, already fully modular:

- Two `/obj/modular_map_root/ship_upgrade` markers in the dmm: `key = "cargobay"` at **(3,7)**, `key = "engineroom"` at **(3,3)**.
- Four module DMMs in `_maps/voidcrew/ship_modules/test_modular/`, all 3×3, all on `/area/template_noop`, all with `/obj/modular_map_connector` at the center (2,2):
  - `cargo_basic.dmm` (default, free): 1 crate
  - `cargo_expanded.dmm` (1 trade part): 2 crates + 2 secure crates
  - `engine_basic.dmm` (default, free): 1 extinguisher holder
  - `engine_advanced.dmm` (1 science part): 2 extinguisher holders + 2 O₂ canisters
  - plus `cargo_basic_pirate.dmm`, the themed auto-discovered variant (`load_module()` rewrites `cargo_basic.dmm` → `cargo_basic_pirate.dmm` when `theme = "pirate"`, `modular_map_root_ship.dm:84-90,105-110`).
- Loader semantics verified: player selection wins, else the slot's `is_default = TRUE` module loads (`modular_map_root_ship.dm:52-57`); the TOML lists both modules per slot; module footprints anchored at the markers are (2,6)–(4,8) and (2,2)–(4,4) — non-overlapping, fully inside the hull, 1 tile clear of each other.

**More slots?** No. The interior is 6×7 and the two 3×3 pads already consume 18 of 42 tiles; a third pad cannot fit without blocking the center helm or the path to the docking face. If the program wants a 3–6-slot demo hull, it needs a bigger canvas (scarab is the existing example, with 4 slots).

**Worth harvesting from this hull:**
- The **docking triptych** (port + two flanking shuttle airlocks, (8,5)–(8,7)) as a compact, reusable airlock module pattern for small ships.
- The **3×3 slot convention** itself: small enough that any 3×3 room fragment (closet, bathroom, cryo nook with 1–2 pods, mini-SMES closet) is a viable module variant for other small hulls.
- The **cryo-module precedent** (from scarab: `scarab_common_cryo.dmm`) is directly relevant here — the cleanest fix for this hull's zero-spawn problem would be a cryo module, proving modules can carry spawn infrastructure.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **Default-module guarantee.** Both slots have an `is_default = TRUE` module, so an unconfigured launch still produces a "complete" ship (`modular_map_root_ship.dm:55-57`). Every modular hull should do this.
- **Theme-by-filename convention.** `get_themed_filename()` auto-discovers `{base}_{theme}.dmm` and silently falls back to the base file — zero config per themed variant (`modular_map_root_ship.dm:105-110`). Cheap and robust; adopt it program-wide.
- **Marker/key/TOML/module consistency.** dmm `key`, template `upgrade_slot_ids`, module `slot`, and TOML `[rooms.test_modular.*]` all agree, and both DM files are in the DME. This hull is the one place where the whole chain is verified wired end-to-end.
- **Center-anchored 3×3 modules on `template_noop`** — dead simple to author, impossible to misalign by more than a tile.

**Avoid:**

- **Job slots without spawn points.** 4 crew slots vs 0 cryopods. Any hull (or its default modules) must provide ≥ crew-size cryopods; this hull demonstrates the failure mode, not the standard.
- **Zero power on a `requires_power = TRUE` area.** The helm is dead on arrival. Either give test/demo hulls a token power source (or `always_unpowered`) or ship power in a default module — but don't leave a powered-area hull with no APC.
- **Zero lights.** `static_lighting = TRUE` on `/area/shuttle` (`shuttles.dm:8`) means this ship is dark except around the windows. Even test hulls should carry minimal lighting so module screenshots/renders are readable.
- **Misleading module names.** `engine_basic`/`engine_advanced` contain extinguishers and O₂ canisters — no engines or thrusters of any kind. A mapper copying these as "engine room" examples would propagate a ship with no propulsion. Name demo content after what it contains.
- **Invisible slot boundaries.** The markers sit on bare open floor; nothing in the map (decals, borders, sub-areas) shows where the cabin ends and the slot begins. On a real hull, wall off or trim the slot footprint so a swapped module reads as a room, not a hole patched with different floor.
- **Minor:** the helm-adjacent chair faces north (window) rather than east (console) — fine as a vista seat, but on a serious hull the pilot chair should face the console. And the whole hull is a single area, against MAPPER_GUIDE's own per-section-area advice (`MAPPER_GUIDE.md:50-58`) — acceptable at 72 tiles, wrong at real-ship scale.

**Bottom line:** treat `ship_test_modular.dmm` as the executable spec for the slot/loader machinery, and as a checklist of what a *real* minimal hull must add on top: cryopods equal to crew slots, one APC+power source, lights, actual thrusters, and visible slot boundaries.


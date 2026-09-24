# Ship Study — Test Modular Ship (Pirate) (ship_test_modular_pirate.dmm)

## Identity & role

- **Class**: "Test-class (Pirate)" — full name "Test Modular Ship (Pirate)". Template: `/datum/map_template/shuttle/voidcrew/test_modular/pirate` (`voidcrew/mapping/shuttles/test_modular.dm:57-61`), a subtype of the base `/test_modular` ("Test-class", lines 8-15).
- **Purpose**: not a playable ship — a dev fixture. The file docstring says it outright: *"A simple test ship template that demonstrates the modular upgrade system. This ship has two upgrade slots: cargobay and engineroom."* (test_modular.dm:1-6). The pirate subtype exists specifically to demonstrate **themed module lookup**: `theme = "pirate"` makes the loader try `cargo_basic_pirate.dmm` before `cargo_basic.dmm` (test_modular.dm:50-56, 61; loader logic in `voidcrew/modules/ship_upgrades/modular_map_root_ship.dm:84-90`).
- **Unlock cost**: free — `part_requirements = list()` (test_modular.dm:12), zero-filled for all part classes in `New()` (`voidcrew/mapping/shuttles/_shuttle.dm:35-40`).
- **Crew/jobs** (inherited from base, test_modular.dm:17-31): 1× **Test Captain** (officer, `/datum/outfit/job/captain`, COMMAND) + 3× **Test Crew** (`/datum/outfit/job/assistant`, ASSISTANT) = **4 job slots**. This is nominal only — see Systems: the hull has **zero cryopods**, so no crew can actually spawn on it as-mapped.
- **Theme mechanism note**: the pirate variant is a hardcoded *template subtype* with `theme = "pirate"`, **not** a `/datum/ship_theme`. The base template sets no `available_themes`, so this ship sits outside the Scarab-style theme-datum system documented in `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`; base and pirate appear as two separate catalog entries (only the root `/datum/map_template/shuttle/voidcrew` is `abstract`, _shuttle.dm:20).
- **NPC ship**: no — no reference to `test_modular` anywhere under `voidcrew/modules/npc_ships/`.
- **Layout ↔ role fit**: the layout is the minimum viable sandbox for the upgrade system: one open room, a helm + chair so it can be "flown" when admin-spawned, and two slot markers. Every other ship system is deliberately absent.

## Systems inventory

The hull is 8×9 (72 tiles; 47 floor, 25 wall per the stats file). Verified object counts from the TGM:

| System | Status | Evidence |
|---|---|---|
| Mobile docking port | 1 | `/obj/docking_port/mobile/voidcrew/test_modular/pirate` at **(8,6)**, `dir = 1` (NORTH). Inherits `port_direction = SOUTH`, `preferred_direction = NORTH` (test_modular.dm:38-39). |
| Cryopods (spawn points) | **0 — MISSING** | None on hull; none in any of the 4 modules (contents verified below). Cryopods self-register into `linked_ship.spawn_points` (`voidcrew/modules/cryo/machine.dm:18-21`), so this ship has zero spawn points for its 4 job slots. |
| Helm / ship console | 1 | `/obj/machinery/computer/helm` at **(6,5)** (the real voidcrew piloting console, `voidcrew/modules/shuttle/helm/_helm.dm:18`). One chair `/obj/structure/chair{dir=1}` at **(5,5)**, facing north. |
| Engines / thrusters | **0 — MISSING** | No thruster objects anywhere — including inside the "engineroom" modules (engine_basic: one `/obj/structure/tank_holder/extinguisher`; engine_advanced: that ×2 plus 2 `/obj/machinery/portable_atmospherics/canister/oxygen`). The slot is an engine room in name only. |
| Power chain | **0 — MISSING** | No generator, SMES, APC, or cable on the hull (lint APC column: `-`). Modules add none. The helm console effectively runs on nothing. |
| Atmospherics | **0 on hull** | No distro pipes, vents, scrubbers, air alarms (lint: `-` across vent/scrub). Only atmos content anywhere is the 2 O2 canisters in engine_advanced. |
| External airlocks | 2 | `/obj/machinery/door/airlock/wood` at **(8,5)** and **(8,7)**, flanking the docking port on the east face. **No atmos/holofans anywhere** — cycling either door dumps the single room to space. |
| EVA / emergency gear | 0 on hull | Engine modules contribute fire-extinguisher tank holders (basic ×1, advanced ×2); nothing else. |
| Defenses | 0 | None. |
| Gravity | OK | Via area: `/area/shuttle` sets `default_gravity = STANDARD_GRAVITY` (`code/game/area/areas/shuttles.dm:9`); no machinery needed. |
| Lighting | **0 fixtures** | Stats: 0.00 lights/10 tiles. The room would run unlit in-game (minimap renders ignore lighting). |

**Missing-essentials flag**: no cryopod (fatal for playability), no APC/power, no thrusters, no atmos, no lights, no holofans. Acceptable only because this is a test fixture; as a "ship" it is a brown box with a steering wheel.

## Layout structure

- **Bounds**: 8 wide × 9 tall. Hull perimeter of `/turf/closed/wall/mineral/wood`, punctured at: windows **(5,9)** & **(5,1)** (each a full pane built from paired `/obj/structure/window/reinforced/spawner/directional/east` + `/west` on one tile), doors (8,5)/(8,7), port (8,6).
- **Room table** (one room — single area `/area/shuttle/voidcrew/test_modular/pirate`, name "Pirate Test Ship", inherits `icon_state = "station"`):

| Zone | Bounds | Tiles | Contents |
|---|---|---|---|
| Multi-purpose hold | x=2..7, y=2..8 | 42 | Everything |
| — cargobay module footprint | x=2..4, y=6..8 (NW corner) | 9 | slot marker `key="cargobay"` at (3,7) |
| — engineroom module footprint | x=2..4, y=2..4 (SW corner) | 9 | slot marker `key="engineroom"` at (3,3) |
| — helm nook | (5,5)-(6,5) | 2 | chair + helm console |
| — docking row | x=8, y=5..7 | 3 | airlock / mobile port / airlock |

- **Corridor topology**: none — a single open rectangle. Internal flow is trivial: board through the east airlocks into the hold; helm is 2 tiles west of the doors; both module corners touch the west wall with a 1-tile gap row (y=5) between their footprints, which is exactly where the helm pair sits.
- **Adjacency choices**: slot markers stacked on the same west column (x=3) keep module content on one side and leave the east half as clear deck in front of the doors. Symmetric window placement (north/south at x=5) mirrors the 3-wide door row — the box reads balanced from outside.

## Visual language & vibe

**(a) Inventory.** Monomaterial: floors are 100% `/turf/open/floor/wood` (all 47 floor tiles, including under doors/port/windows); walls 100% `/turf/closed/wall/mineral/wood` (25); doors wooden airlocks; windows reinforced full panes via paired directional spawners. Stats file: objects/floor-tile 0.23, and **zeros across the board** — decals 0.00, lights 0.00, clutter 0.00, flora 0.00, signage 0.00, pixel-nudges 0.00. There is no trim pattern, no lighting placement, no greeble habit to inventory; the only "decoration" is structural (windows, doors).

**(b) The read.** The one idea here is *"wooden space-galleon, arrr"* — pirate-ness expressed purely through material: log-wall brown on plank-floor brown, wooden doors. Mood: **barebones test-fixture with a nautical joke attached**. The color story is a single brown chord; the only deviation is the teal/blue glow of the helm console, which becomes the automatic focal point. Symmetry is near-bilateral around the x=5 axis (mirrored windows, centered door row), deliberately broken by the off-center helm-and-chair pair — the composition a player remembers is the minimap shot: a brown shoebox with one glowing console and a single empty chair facing the north wall like a pew. Clutter-as-storytelling is absent by design; whatever story gets told comes from the loaded modules. Note the tonal split in the module set: `cargo_basic_pirate.dmm` (wood floors + `/obj/structure/closet/crate/wooden`) is the **only** module that continues the material story; the other three pave grey `/turf/open/floor/iron` into the brown box.

Rules a module author **must** follow to feel native to this hull:
1. **Match the material story**: wood floors and wooden furnishings on the pirate theme. Iron turf instantly reads as a foreign patch (3 of 4 existing modules fail this — only the `_pirate` variant gets it right).
2. **Modules are wall-less 3×3 dressing, not rooms**: they re-turf and furnish existing hull floor with the connector as anchor. Keep contents low and self-contained (crates, canisters), don't stack dense objects that block the 1-tile paths around the footprint, and keep the connector where the anchor math expects it.
3. **Assume zero hull infrastructure**: no power, no atmos, no lights, no spawn points. Anything your module needs must be inside the 3×3 — and conversely, any fixture you place becomes the room's *entire* dressing, so place lights/decals deliberately.

## Modularization assessment

Not applicable as a conversion target — **this hull is already the modular program's own test bench** (template `has_upgrade_slots = TRUE`, `upgrade_slot_ids = list("cargobay", "engineroom")`, test_modular.dm:14-15). It is the minimal working reference, not a candidate.

- **Existing slots**: markers at (3,7) and (3,3). All modules are 3×3 with `/obj/modular_map_connector` at module-local (2,2) on `/area/template_noop`, so the connector lands on the marker and footprints resolve to x=2..4 × y=6..8 (cargobay) and x=2..4 × y=2..4 (engineroom) — modules **overlay** hull floor rather than docking as walled annexes.
- **Registered content** (`voidcrew/modules/ship_upgrades/ships/test_modular.dm`, mirrored in `ship_upgrades.toml:7-11`): cargobay → `cargo_basic` (default, free; 1 crate) / `cargo_expanded` (1 TRADE part; 2 crates + 2 secure crates); engineroom → `engine_basic` (default, free; extinguisher holder) / `engine_advanced` (1 SCIENCE part; 2 extinguisher holders + 2 O2 canisters). Only `cargo_basic` has a pirate-themed DMM variant.
- **Must-stay-permanent**: the helm (6,5), the east docking row (8,5)-(8,7) incl. the mobile port, and the slot markers themselves. There is no cryopod to preserve — that is a gap, not a feature.
- **Harvest value for other ships**: (1) the pirate wood-material kit (mineral wood walls / wood floors / wooden airlocks / wooden crate) as the tonal seed for a real wooden-galleon hull; (2) the themed-filename convention `{base}_{theme}.dmm` with fallback, demonstrated end-to-end here; (3) the module set itself as a smoke-test fixture for any module-loading tooling.
- If this skeleton were ever promoted to a playable minimal hull it would need, at 4 job slots: ≥4 cryopods (or 2 + reduced slots), an APC + power source, thrusters, light fixtures, and holofans at both airlocks.

## Patterns worth copying / anti-patterns

**Copy:**
- **One string namespace, four touchpoints, kept consistent**: slot key `"cargobay"` appears identically as template `upgrade_slot_ids`, DMM marker `key`, module `slot =`, and TOML section — verified matching across all four here. Cheap and auditable.
- **Themed-file fallback** (`get_themed_filename`, modular_map_root_ship.dm:105-110): themes override only the modules they care about (pirate overrides cargo only; engine falls back to base). Good economics for theme authors.
- **Default-module chain**: no player selection → `get_default_module_for_ship_slot` → `is_default` module loads (modular_map_root_ship.dm:52-62). The ship can never spawn with holes in it.
- **Connector-centered 3×3 convention**: module footprints are trivially predictable from marker position; the whole fixture fits in one screen and can be eyeballed in the minimap.

**Avoid / anti-patterns (each with evidence):**
- **Jobs without spawn points**: 4 job slots vs 0 cryopods. Nothing in the template pipeline cross-checks `spawn_points` against job slots — the modular program should lint exactly this, since voidcrew crew spawn *only* at cryopods.
- **Name/content mismatch in slots**: a slot called `"engineroom"` whose modules contain zero engine or thruster objects (extinguisher holders and O2 canisters only) teaches module authors the wrong lesson. Slot names should promise what the content delivers.
- **Two parallel theme mechanisms**: hardcoded `theme =` on a template subtype (here) vs the `/datum/ship_theme` datum system (Scarab). The subtype route forks an entire hull DMM for a palette swap and bypasses `available_themes`/theme-UI — fine for a test, a trap if copied for real variants.
- **Modules stomping hull palette**: 3 of 4 modules lay iron turf over the wood floor. Theme variants fix it, but base modules default to iron regardless of host hull — consider hull-matched base turfs or mandatory themed variants for themed ships.
- **Zero-fixture hull as template**: no lights, APC, atmos, or holofans — anything generated or copied from this hull inherits empty systems. It should carry explicit "test fixture, non-playable" metadata (today that fact lives only in a docstring).
- **Lint false-positive class confirmed**: the lint's one flag — bare wall run of 7 tiles at (1,2)..(1,8) — is the west wall of an 8-wide box; tiny/test hulls will always trip bare-wall and density heuristics. Verified by eye: expected geometry, not a defect. Treat such flags as noise on hulls this small.


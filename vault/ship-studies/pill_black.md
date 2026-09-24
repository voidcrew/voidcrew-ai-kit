# Ship Study — Pill-class-B(lack) Suicide Device (ship_pill_black.dmm)

- Map: `_maps/voidcrew/ships/ship_pill_black.dmm` — 3 tiles total, a 3×1 single-file hull at z=1. TGM keys: `a`=(1,1), `b`=(2,1), `c`=(3,1).
- Template: `voidcrew/mapping/shuttles/pill_black.dm` (only other repo reference: the `tgstation.dme` include).

## Identity & role

- Class/name: "Pill-class-B(lack) Suicide Device", short name "Blackpill-class" (`pill_black.dm:2-4`). It is the black reskin of `ship_pill.dmm` ("Pill-class Torture Device", 4 crew). Both are deliberate joke hulls: a flying prison cell.
- Unlock cost: `part_requirements = list(PART_CLASS_MISC = 1)` — the cheapest tier in the purchase menu, shared with other gag/starter hulls (`pill`, `honk`, `pirate_grey`, `nanotrasen/bead`).
- Crew complement: 3 slots, all `/datum/outfit/job/prisoner`, category `JOB_CAT_ASSISTANT`:
  - "Head Prisoner" — 1 slot, `officer = TRUE` (the de facto captain)
  - "Prisoner" — 2 slots
- Area: single `/area/shuttle/voidcrew/pill_black` named **"The Fringe"** covering all 3 tiles; gravity inherited from `/area/shuttle` `default_gravity` (no machinery needed).
- Docking port: `/obj/docking_port/mobile/voidcrew/pill_black`, `port_direction = 1` (north), `preferred_direction = 8` (west heading on the overmap).
- NPC ship: **no.** No reference under `voidcrew/modules/npc_ships/`; player-purchased only.
- How the layout serves the role: it is the role. One tile to sleep/pilot, one tile to cryo, one tile that is engine and bomb at once. Every system is reduced to its cheapest possible form (windoor airlock, PACMAN power, tank-based breathing, dense engine as the hull cap). The scarcity is the punchline, and the loot on (3,1) is exactly matched to a crew of 3.

## Systems inventory

| System | Object(s) | Location | Notes |
|---|---|---|---|
| Mobile docking port | 1× `/obj/docking_port/mobile/voidcrew/pill_black` (dir=2) | (3,1) | Abstract marker; sits on the bridge tile under everything else. |
| Spawn points | 1× `/obj/machinery/cryopod` (dir=4, **dense** — no `density=0` override, unlike the white pill) | (2,1) | Self-registers into `linked_ship.spawn_points` (`voidcrew/modules/cryo/machine.dm:21`); join picks `pick(shuttle.spawn_points)` (`voidcrew/edits/mobs/new_player.dm:142`), so one pod serially serves all 3 crew. Cryo console `/obj/machinery/computer/cryopod` (pixel_y=9) on the same tile. |
| Helm | 1× `/obj/machinery/computer/helm` (`density = 0`, dir=8, pixel_x=5) | (3,1) | Embedded at the head of the bed; the captain pilots lying down. |
| Engine | 1× `/obj/machinery/power/shuttle_engine/ship/electric` ("ion thruster", dir=4) | (1,1) | `engine_power = 10`; burns 50,000 kJ/burn from the powernet (`voidcrew/modules/shuttle/engine/electric.dm`); no SMES, so its fuel gauge reads `avail()`. Structural too: dense + `can_atmos_pass = ATMOS_PASS_DENSITY` (`code/game/shuttle_engines.dm:18-20`) — **the engine is the west wall**. |
| Power generation | 1× `/obj/machinery/power/port_gen/pacman/pre_loaded` (`density = 0`; spawns with 15 plasma sheets, `code/modules/power/port_gen.dm:281-282`) + reserve `/obj/item/stack/sheet/mineral/plasma/thirty` | (3,1) / (2,1) | No SMES. Generator → cable → APC, direct. |
| Power distribution | `/obj/structure/cable` on all 3 tiles; 1× `/obj/machinery/power/apc/auto_name/directional/west` | (1,1)-(3,1); APC at (2,1) | APC auto-names to "The Fringe APC". `directional/west` (via `MAPPING_DIRECTIONAL_HELPERS`, `apc_mapping.dm:9`) pixel-hangs it toward (1,1) where **no wall exists** — it floats (lint-confirmed), works regardless. |
| Atmospherics | `/obj/machinery/atmospherics/components/unary/vent_scrubber/on` (dir=8) → `/obj/machinery/atmospherics/pipe/smart/manifold4w/scrubbers` (dir=8) → `/obj/machinery/atmospherics/components/unary/outlet_injector/on` (dir=4) | (3,1), (2,1), (1,1) | CO2-only loop: default scrubber filter is `list(/datum/gas/carbon_dioxide)` (`vent_scrubber.dm:24`); it pumps scrubbed gas into tile (1,1), which the dense engine seals on all four edges — a CO2 tomb pocket. **No O2 supply, no air alarm, no distro, no canisters.** Breathing is 6× `/obj/item/tank/internals/emergency_oxygen` + 3× `/obj/item/clothing/mask/gas` at (3,1). Finite air by design. |
| External airlock | **None.** Exit = 1× `/obj/machinery/door/window` (dir=1, north edge) + 1× `/obj/structure/fans/tiny` | both (3,1) | Windoor blocks movement/atmos only across its facing edge (`windowdoor.dm:196-217`); no `req_access` mapped, so ID-less prisoners can always cycle it. The fan (density FALSE, blocks atmos — `fans.dm:24-30`) holds pressure while it's open. |
| EVA/emergency | 3× `/obj/item/clothing/suit/space/orange`, 3× `/obj/item/clothing/head/helmet/space/orange`, 3× gas masks, 6× emergency O2 | (3,1) | One full EVA set per crew slot, plus 3× mining scanner, 3× `/obj/item/pickaxe/improvised`, toolbox, autolathe circuitboard, 3× large beaker, `/obj/item/areaeditor/shuttle` (shuttle blueprints — they can rename/expand their own coffin). |
| Defenses | None | — | No turrets, no weapons. The only ordnance is pointed inward. |
| Self-destruct | 1× `/obj/machinery/syndicatebomb/self_destruct`, renamed **"Alternative Bluespace Jump Device"**, `timer_set = 180`, `minimum_timer = 180` | (1,1) | Payload `/obj/item/bombcore/syndicate/large` — heavy 5 / medium 10 / light 20 / flame 20 (`syndicatebomb.dm:392-397`) against a 3-tile ship: total annihilation. `can_unanchor = FALSE`: the crew cannot throw it out. |

Missing by normal standards (SMES, air alarm, O2 resupply, real airlock, food/medical) but nothing the prisoner job actually requires to spawn, fly, cryo, and explode. The one genuine oversight vs. its sister hull: the cryopod is left dense (white pill sets `density = 0`), and the APC has no wall.

Lint report verdict: "unreachable pocket (1,1)" — true but by design (dense engine + dense bomb; the engine is still clickable/serviceable from (2,1) over the window, or from EVA). "APC has no wall to west" — true, cosmetic only.

## Layout structure

| Zone | Bounds | Tiles | Function |
|---|---|---|---|
| Propulsion/ordnance | (1,1) | 1 | Ion thruster + self-destruct + CO2 injector. Enterable by nobody: sealed by the dense engine, blocked by the dense bomb. |
| Cryo/power control | (2,1) | 1 | Cryopod (sole spawn), cryo console, APC, plasma reserve. Walk-in is blocked by the dense pod; you spawn inside it and walk off. |
| Bridge/quarters/airlock | (3,1) | 1 | Bed + helm + PACMAN + windoor exit + the entire loot pile (~38 of the ship's ~51 mapped objects are on this tile). This is the whole habitable ship. |

- Corridor topology: none. Single-file; effectively a one-tile living room with two machine closets.
- Adjacency logic: west tile is thrust+bomb (things that kill you), middle is birth (cryo), east is living and the only door. Reading the hull west→east is death→birth→life, which is either accidental or the best sight gag on the overmap.
- Entry/exit: single point — the north-edge windoor on (3,1). Docking side is north (`port_direction = 1`), so the "door" faces the dock.
- Internal flow: spawn inside pod → emerge on (2,1) → step east onto (3,1) → live there. Flow ends; there is nowhere else.

## Visual language & vibe

**(a) Inventory.** Floor palette: `/turf/open/floor/iron/dark` on all 3 tiles (the white pill uses red neon carpet — the black pill deletes the only color). Walls: zero wall turfs; the hull is directional `/obj/structure/window/reinforced/tinted` (5 panes: S/W/N on (2,1), S/E on (3,1)), the windoor, and the engine itself. Decals: 0. Signage/wall-gear: 0. Flora: 0. Lighting: 1 mapped fixture — a `/obj/machinery/light/floor` on (3,1) (3.33 lights/10 tiles); the rest is screen-glow from the helm and cryo console. Clutter: 96.67 items/10 tiles — one of the densest loot piles in the fleet, all on one tile. Pixel-nudged atoms: 2 (cryo console pixel_y=9, helm pixel_x=5). Overall density character: monolithic machines west, pure hoard east.

**(b) The read.** This is a nihilist dorm room. The mood is *resigned, gallows-funny, monastic*: three prisoners, one bed, no view worth tinting, and a bomb for a co-pilot. The color story is black-on-black — dark iron floor, dark tinted glass, black bedsheet — with the only saturation coming from the functional orange of the EVA gear and the cryo console's glow: color exists only where survival does. The single floor light is a cell lamp, not illumination; the ship's lit "room" is literally wherever you're standing. The clutter is the storytelling: everything the crew owns is dumped on one tile in exact triplicate — three suits, three masks, three pickaxes, three beakers — the inventory of a chain gang that expects to dig. The autolathe board with no frame and the shuttle blueprints are cruel hope: the tools of expansion in a ship that cannot expand. Symmetry: the 3-tile file is compositionally a triptych (machine / sleeper / hoard), and the camera moments are (1) the exterior profile — a glass sliver whose west end is just a thruster nozzle, a coffin with an engine; and (2) the examine-text gut-punch of "Alternative Bluespace Jump Device" on an unanchorable bomb bolted next to the cryopod.

Rules a swapped-in module would have to follow to feel native here:
1. Stay near-black: dark iron floors, tinted glass, no decals, no carpet, no signage. Any warm or colored accent must come from a functional object (suit, screen, warning stripe would already be too cheerful).
2. Dump, don't decorate: gear in loose piles in multiples of the crew count; no tables, racks, or arranged displays. One piece of furniture maximum per tile.
3. Hardship is the brand: any comfort, redundancy, or safety system reads as off-hull. Joke object names in the same deadpan register ("Alternative Bluespace Jump Device") are the only permitted ornament.

## Modularization assessment

**Do not convert.** At 3 tiles the entire hull is smaller than a single existing module (the scarab module DMMs under `_maps/voidcrew/ship_modules/scarab/` are bigger than this ship), and it has exactly one room, one area, and one area boundary — there is nothing to cut a `/obj/modular_map_root/ship_upgrade` slot into without deleting the ship. Its value as a joke is also inseparable from being monolithic: "your ship has swappable sections" is a different, worse joke than "your ship is a bed."

What must stay permanent is moot, but for the record: all three tiles are load-bearing — the engine tile is the hull cap, the cryo tile is the only spawn, the helm tile is the only living space and only exit.

Harvestable as module content for other hulls:
- The **(1,1) pattern** (dense electric engine as a structural, atmos-tight hull endcap — no wall/window needed) for micro-ships and pods.
- The **windoor + tiny-fan airlock** on a 1-wide hull edge — zero-width, public-access, atmos-safe. (Already the idiom in scarab engineering modules; this hull proves it works at the smallest scale.)
- The hull itself, as a **"prison pod" / drop-pod / escape-capsule module**: a 3×1 cryo-cell with its own APC, generator fuel, and one spawn point is a legitimately useful drop-in brig or emergency pod for a large ship — the one form of "modularization" that makes sense is making the Pill a module, not a host.

## Patterns worth copying / anti-patterns

**Worth copying:**
- **Density-zero stacking:** helm (`density = 0`, pixel_x=5), PACMAN (`density = 0`), bed, and docking port share (3,1), making one tile serve as bridge, quarters, engineering, and airlock. Extreme but legal space compression for tiny builds.
- **Engine as hull cap:** relying on `can_atmos_pass = ATMOS_PASS_DENSITY` + density (`code/game/shuttle_engines.dm:18-20`) to seal a hull end saves wall/window tiles on micro hulls.
- **Gear matched to headcount, verifiably:** 3 slots → 3 suits / 3 helmets / 3 masks / 3 pickaxes / 3 scanners / 6 tanks, plus 2 spare tanks. The crew:equipment ratio is exactly the kind of invariant a module generator can check.
- **One cryopod is enough:** spawn selection is `pick(shuttle.spawn_points)` per latejoin (`voidcrew/edits/mobs/new_player.dm:142`), so micro ships do not need per-slot pods.
- **Access matched to the job:** the public windoor (`req_access` empty) is mandatory design — prisoners spawn with no ID. A locked exit here would strand the entire crew; the mapper noticed.
- **Self-contained micro power chain:** `pacman/pre_loaded` (15 sheets loaded) + 30-sheet reserve co-located with cable + one APC runs the whole ship with no SMES.

**Avoid (anti-patterns):**
- **Dense cryopod in a 3-tile hull:** the black pill dropped the white pill's `density = 0` on its pod (`ship_pill.dmm` (2,1) vs `ship_pill_black.dmm` (2,1)), walling off the middle tile and forcing all life onto one tile. On a hull this small that's 33% of floorspace lost to a bollard — and it costs the black pill nothing to fix.
- **APC mounted on a nonexistent wall:** `apc/auto_name/directional/west` at (2,1) pixel-hangs toward open floor (1,1); lint flags it, and it's real — it floats. Cosmetic, but it teaches a bad habit; wall mounts need walls.
- **One-tile hoard:** ~38 objects share (3,1) with only 2 pixel-nudges. Clicking through the pile to the helm or windoor is genuinely bad UX; spread or layer loot even when going for the "hoard" look.
- **Life support with no refill path:** the CO2→sealed-pocket scrubber loop is fine as a joke (and the tomb pocket is a good joke), but as a pattern it has no O2 source, no air alarm, and no way to notice failure. Never template this into a serious hull or module.
- **Unremovable lethal joke machinery:** `can_unanchor = FALSE` on a 180-second large-payload bomb inside the hull is correct *for this ship's bit*; as reusable content it's a grief button. Keep it quarantined to the pill.
- **Don't lint-trust heuristics blindly:** the lint "unreachable pocket" at (1,1) is the engine/bomb tile being deliberately sealed and dense — verified non-defect. On micro hulls, unreachable-by-walking tiles are a design tool, not a bug.


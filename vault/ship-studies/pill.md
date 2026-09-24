# Ship Study — Pill-class Torture Device (ship_pill.dmm)

## 1. Identity & role

- **Class / name:** "Pill-class Torture Device" (`/datum/map_template/shuttle/voidcrew/pill`, `voidcrew/mapping/shuttles/pill.dm:1-5`); in-game area name "The Pill" (`/area/shuttle/voidcrew/pill`, pill.dm:34-36).
- **Unlock cost:** `part_requirements = list(PART_CLASS_MISC = 1)` — one misc-class ship part (general loot-area components, `voidcrew/modules/shuttle/ship_parts/ship_item.dm:51-53`). The cheapest possible unlock tier.
- **Crew complement:** 4 slots, both jobs using `/datum/outfit/job/prisoner` under `JOB_CAT_ASSISTANT` (pill.dm:7-21):
  - Head Prisoner — officer, 1 slot
  - Prisoner — 3 slots
- **Purpose:** This is voidcrew's signature joke ship — a 3×1-tile capsule (map is literally three keys `a`/`b`/`c`, `_maps/voidcrew/ships/ship_pill.dmm:92-100`). The layout serves the role by *withholding*: prisoners get one bed, one cryopod, one pile of shared gear, and an engine they must spacewalk to reach. It is a "seed ship": it carries an `/obj/item/areaeditor/shuttle`, an autolathe circuit board, and a box of stock parts (all at (3,1)) so the crew is expected to *build the ship out in-round* (blueprints link at the helm, `voidcrew/objects/items/blueprints.dm:18-24`).
- **NPC ship:** No. No reference to `pill` under `voidcrew/modules/npc_ships/` (grep, 0 hits).
- **Sibling:** `ship_pill_black.dmm` / `pill_black.dm` — "Pill-class-B(lack) Suicide Device" (area "The Fringe"), same 3×1 footprint, dark iron floor, tinted windows, orange softsuits, and a `/obj/machinery/syndicatebomb/self_destruct` renamed "Alternative Bluespace Jump Device" (timer 180) at (1,1). Same 1+3 prisoner jobs. This is the existing proof that the pill concept already supports "variants."

## 2. Systems inventory

Coordinate frame: map is x=1..3, y=1. (1,1) = west tile (engine deck), (2,1) = middle tile (cryo/power), (3,1) = east tile (bridge/living/entry). All floors `/turf/open/floor/carpet/neon/simple/red`; **zero wall turfs** (stats file: 3 floor, 0 wall).

| System | Present? | Type / location / count |
|---|---|---|
| Mobile docking port | Yes | 1× `/obj/docking_port/mobile/voidcrew/pill` at (3,1), `dir = 2`; `port_direction = 1` (north), `preferred_direction = 8` (west) (pill.dm:25-29) |
| Cryopod (spawn) | Yes — **exactly 1** for 4 slots | `/obj/machinery/cryopod{density = 0}` at (2,1) + `/obj/machinery/computer/cryopod{pixel_y = 8}` same tile |
| Helm console | Yes | 1× `/obj/machinery/computer/helm{density = 0; dir = 8; pixel_x = 5}` at (3,1) |
| Engine | Yes | 1× `/obj/machinery/power/shuttle_engine/ship/electric` ("ion thruster", `engine_power = 10`, 50 kJ/burn, `voidcrew/modules/shuttle/engine/electric.dm:5-17`) at (1,1), `dir = 4` — on the unpressurized exterior deck |
| Power chain | Minimal but complete | PACMAN `/obj/machinery/power/port_gen/pacman/pre_loaded{anchored = 1; density = 0}` (2,1) → `/obj/structure/cable` on all 3 tiles → APC `/obj/machinery/power/apc/auto_name/directional/west` (2,1) + engine. Fuel: `/obj/item/stack/sheet/mineral/plasma/thirty` (2,1). **No SMES** (engine `return_fuel()` falls back to `avail()`, electric.dm:41-51) |
| Atmospherics | **Decorative only** | `outlet_injector/on{dir = 4}` at (1,1) with **no pipe under it**; `vent_scrubber/on{dir = 8}` at (3,1) with **no pipe**; one orphan `pipe/smart/manifold4w/scrubbers{dir = 8}` under (2,1) connected to nothing on either side. **No air alarm, no fire alarm, no distro, no tanks/canisters** |
| External airlock | None | Entry = `/obj/machinery/door/window{dir = 1}` + `/obj/structure/fans/tiny` on the north edge of (3,1), aligned with `port_direction = 1`. 1 atmos fan total |
| EVA / emergency gear | Yes — **in 3s for 4 crew** | 3× `/obj/item/clothing/suit/hooded/carp_costume/spaceproof/old`, 3× `/obj/item/clothing/mask/gas`, 3× `/obj/item/tank/internals/oxygen`, all (3,1). Medical: 4 kits (toxin, advanced, o2, surgery duffel) |
| Defenses | None | No weapons, shield, or sec gear anywhere in the 3 keys |
| Other | Growth kit | `/obj/item/areaeditor/shuttle`, `/obj/item/circuitboard/machine/autolathe`, `/obj/item/storage/box/stockparts/basic`, `/obj/item/storage/toolbox/mechanical/old`, experimental welding tool + welding helmet; mining set 3× drills / 3× scanners / 3× ore bags; 1× `/obj/structure/bed`; 1× `/obj/machinery/light/floor` (all (3,1)) |

**Missing-essential flags:** (a) atmospherics cannot refill or scrub — cabin air is whatever it spawns with; (b) no SMES buffer, so a PACMAN stall browns out the engine mid-burn; (c) one spawn pod for four job slots — functional only because join code does `pick(joined_ship.shuttle.spawn_points)` and reuses pods (`voidcrew/edits/mobs/new_player.dm:142`); (d) the cryopod, PACMAN and helm are all `density = 0`, which is required for walkability but means the "machines" are really floor stickers.

## 3. Layout structure

One "room," three functional zones on a single east-west spine; total 3 tiles, all one area (`/area/shuttle/voidcrew/pill`).

| Zone | Bounds | Tiles | Function |
|---|---|---|---|
| Exterior engine deck | (1,1) | 1 | Ion thruster + disconnected air injector. **No windows on N/S/W edges — open to space.** Sealed from the cabin by the west-facing reinforced window on (2,1). Reachable only by EVA |
| Cryo/power cell | (2,1) | 1 | Cryopod, cryo console, PACMAN, APC, plasma fuel, orphan scrubber manifold. Windows on N, S, W edges |
| Bridge / dormitory / airlock | (3,1) | 1 | Helm, bed, all loose gear, floor light, entry windoor (N edge) + tiny fan. Windows on E and S edges |

- **Corridor topology:** none — the cabin *is* the corridor; interior tiles (2,1)↔(3,1) share an open edge.
- **Adjacency logic:** the most hostile object (the thruster) is exiled outside; the two most-used objects (helm, entry) share one tile so the pilot is also the doorman; cryo sits between them as a buffer.
- **Entry points / flow:** single door — north windoor of (3,1), matching the north-facing docking port. Docked flow: step out of cryopod → one step east → helm/door. Undocked flow to the engine: suit up in carp costume, exit windoor, spacewalk around the hull to (1,1). Lint's "unreachable pocket: (1,1)" is **verified true and by design** — it is only unreachable *from inside*.
- Lint's second flag, "APC at (2,1) has no wall to the west," is a **false positive**: the APC is pixel-hugged against the west-facing reinforced window, which serves as the mount surface; standard for window-hulled micro ships.

## 4. Visual language & vibe

**(a) Inventory**

- **Floor palette:** 100% `/turf/open/floor/carpet/neon/simple/red` on all 3 tiles. The neon carpet is *emissive-only* — it adds an `EMISSIVE_PLANE` decal (alpha 150) but sets no `light_range` (`code/game/turfs/open/floor/fancy_floor.dm:489-511`), so it glows in the dark without illuminating.
- **Walls/windows:** no wall turfs; hull is directional reinforced windows (map-placed `/obj/structure/window/reinforced/spawner`, default dir = south) — 3 on (2,1), 2 on (3,1), 0 on (1,1). Glass is the entire envelope.
- **Decals/trim:** 0.00 per 10 tiles; signage/wall-gear 0; flora 0 (stats file). No turf decals of any kind.
- **Lighting:** 1 fixture for the ship (3.33/10 tiles) — a `/obj/machinery/light/floor` on (3,1); the rest is the carpet's red self-glow.
- **Clutter/density:** 17 objects per floor tile, clutter 96.67/10 tiles — the pile *is* the décor. 2 pixel-nudged atoms (helm `pixel_x = 5`, cryo console `pixel_y = 8`) to fake console-against-glass placement. Density character: maximal — this is the densest possible ship per tile.

**(b) The read**

The mood is **sardonic claustrophobia** — a prison cell designed by someone with a sense of humor. Everything sells it: the floor is *bordello-red neon carpet* under reinforced glass on all sides, so the cabin reads as a lit display case floating in black space; the prisoners are the exhibit. The emissive-only floor means the ship is perpetually dim, lit by one harsh floor tube and its own red glow — cockpit-moody, not cozy. The clutter is the storytelling: mining drills, ore bags, medkits, an autolathe board and ship blueprints dumped in one heap say "nobody lives here yet — this is a starter kit for people with nothing." Three spaceproof *carp costumes* (not real voidsuits) for four prisoners is the punchline that names the ship: someone is always left without, and you will fight over it. Asymmetry is total (one bed, off-center consoles pixel-shifted to the glass), which is correct — symmetry would imply comfort. Camera moments: (1) the external view of three glass-walled red-lit tiles with a thruster bolted to the open left end — instantly readable as "the pill"; (2) four newly-thawed prisoners piling out of a single walk-through cryopod onto one tile of gear.

**Rules for a swapped-in module to feel native (if anyone ever builds one):**

1. Keep the palette brutally simple: one neon-carpet color, glass (not wall) perimeter, emissive-glow lighting with at most one real fixture — no decals, no trim, no plants.
2. Clutter must be *functional scarcity*: gear in heaps, counted in 3s for 4 crew — never symmetrical furniture arrangements or comfort objects.
3. Machinery stacks share tiles via `density = 0` and pixel nudges; a module with honestly-dense machine placement would look spacious and wrong.

## 5. Modularization assessment

**Do not convert.** At 3×1 (3 tiles) the hull is smaller than any sensible module slot; it *is* a module. There is no internal volume to partition — the "bridge," "cryo bay," and "engineering" already occupy one tile each, and two of the three tiles are load-bearing for the joke (the single cryopod tile, the helm/door tile). Permanent hull, were it ever carved up, would be all three tiles: the docking port + helm + sole entry on (3,1), the sole cryopod + power on (2,1), the engine on (1,1).

**Worth harvesting as module content instead:**

- **The capsule pattern itself** — a 3-tile `density = 0`-stacked, window-hulled escape-pod/cryo-annex module (cryopod + PACMAN + APC on one tile is a proven working stack) for larger ships wanting a bolt-on lifeboat or brig pod.
- **The variant precedent** — `ship_pill_black.dmm` demonstrates the exact "same hull, swapped theme" operation the modular program wants (red carpet→dark iron, carp suits→orange softsuits, medkit→self-destruct bomb). The pill twins are a ready-made test case for module *variant* swapping on a trivial scale.
- **The windoor + tiny-fan airlock** on (3,1) — the cheapest functional dock-facing entrance in the codebase; reusable on any module edge that must open to a dock.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **Density-0 machinery stacking** (cryopod, PACMAN, helm at (2,1)/(3,1)) — how you fit a room's worth of function on one tile; essential technique for capsule-size modules. Verified working: spawn, power, and flight all function.
- **Exterior deck by omission** — tile (1,1) has no windows on three edges, which *is* the airlock-free "outside." Paired with spaceproof suits, an unreachable-by-foot tile becomes a feature (EVA-only engine access). Lint will flag it ("unreachable pocket"); that's a known false positive for deliberate open decks.
- **North-aligned door and dock** — windoor on the docking-port edge (`port_direction = 1`), so the single door always faces the dock. One convention, zero airlock machinery.
- **In-round growth kit** (areaeditor + autolathe board + stock parts at (3,1)) — the honest answer to "how does a 3-tile ship modularize": it expands itself in-game.

**Avoid / watch:**

- **Spawn-point deficit as a joke** — 1 cryopod vs 4 job slots works only because `pick(spawn_points)` recycles pods (new_player.dm:142) and join is serialized; on any ship where simultaneous spawning or pod-claiming matters, this is an anti-pattern. Count pods ≥ slots on real hulls.
- **Decorative atmos** — injector (1,1) and scrubber (3,1) sit on tiles with no pipes, with one orphan manifold segment (2,1) between them connecting to neither. It *looks* like life support and does nothing; it also generates lint noise. In modules, either pipe it or omit it.
- **Gear-count mismatch** — 3 suits/masks/tanks/drill sets for 4 slots. Funny here ("Head Prisoner rates himself above EVA"); a defect anywhere else.
- **No SMES on an electric-engine net** — the ion thruster draws 50 kJ/burn straight off the PACMAN's net with no buffer (electric.dm:30-39); a fuel hiccup = lost burn. Acceptable for a capsule, not for modules feeding real engines.
- **APC mounted on a window edge** — works, but tools that assume "APC implies wall" (like the provided linter) will flag it; expect and whitelist this in module linting.
- **No air alarm / fire alarm / firedoors** — survivable at 2 pressurized tiles, but don't let capsule minimalism leak into multi-room modules.


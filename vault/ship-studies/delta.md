# Ship Study — Delta-class Frigate (ship_delta.dmm)

Analyzed: `_maps/voidcrew/ships/ship_delta.dmm` (28×17, 476 defined tiles) against `voidcrew/mapping/shuttles/delta.dm`, engine/turret code under `voidcrew/modules/shuttle/engine/` and `code/game/machinery/porta_turret/portable_turret.dm`, and the rendered minimap `data/minimaps/ship_delta-1.png`. All coordinates are BYOND (x right, y up, origin 1,1 bottom-left), verified by programmatic expansion of the TGM grid.

## 1. Identity & role

- **Class:** Delta-class Frigate (`/datum/map_template/shuttle/voidcrew/delta`, `voidcrew/mapping/shuttles/delta.dm:1-5`). Described in code as a frigate; layout reads as a **derelict NT general-purpose frigate** — dusty, partially stripped, with a combat slant.
- **Unlock cost:** `part_requirements = list(PART_CLASS_COMBAT = 2, PART_CLASS_MISC = 1)` — 2 Combat parts + 1 Misc part, the second-priciest requirement class mix in the catalog (compare Boyardee's 1 Misc, Box's 1 Science).
- **Crew complement (9 slots):** Captain ×1 (officer), Quartermaster ×1, Medical Doctor ×1, Station Engineer ×1, Shaft Miner ×2, Assistant ×3 (`delta.dm:7-45`).
- **Docking port:** `/obj/docking_port/mobile/voidcrew/delta` at (17,17), `dir = 2`, on the north-edge port airlock; template sets `port_direction = 8`, `preferred_direction = 4`, `area_type = /area/shuttle/voidcrew/delta` (`delta.dm:49-53`).
- **No themes, no upgrade slots:** the template has no `has_upgrade_slots`, no `/datum/ship_theme` — a legacy monolithic hull (contrast `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`).
- **Not an NPC ship:** no reference to "delta" anywhere under `voidcrew/modules/npc_ships/` (case-insensitive grep over all 26 files).
- **Role served:** the layout is a jack-of-all-trades frigate — big cargo wing, big mess wing, small medbay, dorms, and six hull turrets — but it under-serves its own job list: two Shaft Miner slots with no mining facilities beyond two hand scanners, and a QM with no cargo console (see §6).

## 2. Systems inventory

| System | Count | Type paths / locations |
|---|---|---|
| Mobile docking port | 1 | `/obj/docking_port/mobile/voidcrew/delta` (17,17), stacked with external airlock + cyclelink + firedoor |
| Cryopods (spawn points) | **1** | `/obj/machinery/cryopod` (14,16) in dorms, with `/obj/machinery/computer/cryopod` on the same tile — **one spawn point for 9 job slots** |
| Helm console | 1 | `/obj/machinery/computer/helm` (10,9) bridge; no other ship consoles exist (no cargo requests, no crew monitor) |
| Engines | 4 | 2× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` (1,12),(1,6), `engine_power = 25` each; 2× `/obj/machinery/power/shuttle_engine/ship/electric` (1,11),(1,7), `engine_power = 10` each → 70 total thrust, all dir=4 on the west face |
| Engine fuel chain | 2+2 | `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` (2,12),(2,6) dir=4, directly east of each plasma thruster (latching per `fuel.dm:82-94`); 2× `/obj/machinery/atmospherics/components/tank/plasma` (3,15),(3,3) |
| Power generation | 1 | `/obj/machinery/power/port_gen/pacman` (4,5) — the **only** generator on the ship |
| SMES / terminals | 3 / 3 | `/obj/machinery/power/smes/engineering` (2,11),(2,7),(4,8); 3 terminals; 75 cable tiles |
| APCs | 7 | Engineering (5,8), bridge (7,9), medbay (13,2), central hallway (13,9), dorms (13,14), cargo (20,3), cafe (20,15). **No APC** in the port or starboard airlock arms (vents/scrubbers there run on the hallway net) |
| Atmos supply | — | 12× `vent_pump/on` + 1 layer-4 vent (13 total), 13× `vent_scrubber/on/layer2`, 149 pipe segments; dual-layer supply (L4) + scrubber (L2) loop with visible orange pipe runs in engineering; `/tank/air` (3,10), O2 canister (3,12), portable pump (4,10), portable scrubber (4,13) |
| Air alarms | 13 | 1× `/obj/machinery/airalarm/all_access` (14,16) + 3 each directional; every room ≥4 tiles has vent+scrubber+alarm per lint |
| External airlocks | 8 | Cyclelinked pairs: port arm (17,15)+(17,17), starboard arm (17,1)+(17,3); 4× `external/glass` named "E.V.A Access" at (15,4) medbay, (15,14) dorms, (19,4) cargo, (19,14) cafe — all with firedoors |
| Atmos fans | 3 | `/obj/structure/fans/tiny` under the cargo-bay poddoors (27,3),(27,4),(27,5) — the only fan-backed opening |
| EVA / emergency | 2 SSUs | `/obj/machinery/suit_storage_unit/standard_unit` (17,5),(17,13) — one per airlock arm; 3× anchored emclosets (14,6),(16,2),(16,16); 1 firecloset; 1 internals crate |
| Defenses | 6 turrets | `/obj/machinery/porta_turret/centcom_shuttle/weak` ("Old Laser Turret", weak penetrator beams, anti-fauna faction list — `portable_turret.dm:909-916`) embedded in titanium wall tips at (8,1),(8,17),(27,1),(27,7),(27,11),(27,17); turret control on bridge (8,11) |
| Blast doors | 26 poddoors | 16× id `whiteship_windows` over exterior window spawners, 7× id `whiteship_bridge` on the bridge window arc, 3× id `cargobaydoors` cargo hatch (27,3-5); control buttons at (8,7) ×3 on the bridge wall and (24,6),(28,5) for the cargo hatch |
| Loose armament | 4 | Retro laser (8,9) + mini egun (9,11) on the bridge (recharger (9,11)); shotgun (24,13) in the cafe; secure weapon crate + second retro laser (26,6) in cargo |

**Missing / thin essentials:** only one cryopod (spawn) and one bed (12,16) for nine crew; no dedicated generation beyond the PACMAN; no mining equipment for the two miner slots; no cargo/ORM console for the QM. Everything else a ship needs is present and plumbed.

## 3. Layout structure

Footprint: ~404 ship tiles (253 floor, 151 wall) inside a 28×17 canvas with 72 `/area/template_noop` tiles; engines on the west face, docking arms north/south of center, two big wings east. Shape is a central spine with four projecting arms.

| Zone (area) | Bounds | Area tiles | Function |
|---|---|---|---|
| Engineering | x1–7, y2–16 | 87 | West block. Thrusters on x1 face, SMES row behind "Engine Access" windoors (2,11)/(2,7), plasma heaters x2, tank farm x3 (plasma ×2, air ×1, O2 canister), PACMAN (4,5), shower (3,14). Circuit-floor tank nook at (3,15) |
| Bridge | x6–14, y6–12 + 6 wall tips | 44 | Central command spine. Helm (10,9), shutter/turret controls (8,7),(8,11), command airlocks "Bridge" (8,6),(8,12), holopad (8,9), loot table with RD-server board/camera/photo album (7,9). Six 1-tile `bridge`-area stubs exist solely to host turret wall tips |
| Central Primary Hallway | x11–15, y6–12 | 27 | East–west connector from bridge to both airlock arms and both wings; APC (13,9), vendors (11,6),(11,12) |
| Dormitories | x8–15, y13–17 | 39 | North-center. Cabin 1 (14,15), Cabin 2 (12,15), one bed (12,16), cryo room with the sole cryopod (14,16), "Crew Quarters" glass doors (12,13),(13,13), restroom (10,15–16), shower (9,16). Wood floors in cabins |
| Medbay | x8–15, y1–5 | 39 | South-center. Stasis bed (14,3), operating table (11,3), IV drip (13,2), medvendor (8,3), white floors, three glass medical doors (10,4),(12,5),(13,5) |
| Port Airlock | x16–18, y12–17 | 15 | North docking arm; docking port at the tip (17,17), SSU (17,13), emcloset (16,16), vacuum warning sign (17,16) |
| Starboard Airlock | x16–18, y1–6 | 15 | South docking arm; cyclelinked pair (17,1)/(17,3), SSU (17,5), emcloset (16,2) |
| Cafeteria | x18–28, y11–17 | 69 | North-east wing. Kitchen/bar: microwave (20,12), fridge (23,12), boozeomat (19,16), bar decals; autolathe workshop (24,15); **deliberately ruined east tip** (x25–28, y13–16): airless plating, girders, displaced girder (26,14), grille+shard (27,14), broken computer frame (25,14), candy-strewn crate (26,16), cobwebs |
| Cargo Bay | x18–28, y1–7 | 69 | South-east wing. Open storage, crates, autolathe-adjacent cell charger (20,6), secure weapon crate (26,6), blast-door hatch to space at x27 with tiny fans and inside/outside buttons (24,6),(28,5) |

**Flow:** single central corridor; bridge sits mid-spine with shuttered windows on both sides; every room except the cabins is reachable from the hallway. Entry points: two cyclelinked docking arms (port = main dock), four EVA glass airlocks (one per wing quadrant), and the cargo blast hatch. Lint's "door has no through-path" hits at (10,7),(10,11),(11,7),(11,9),(11,11) are the bridge window-arc poddoor stacks (window + poddoor + firedoor) — **false positives**, as are the window-shutter "doors" (12,1),(14,1),(14,17),(21,7),(21,11),(21,17),(25,1),(25,17). Cabin doors (14,15) and airlock doors (17,6),(17,12) are dead-end doors by design.

## 4. Visual language

- **Walls:** titanium throughout — 130 `/turf/closed/wall/mineral/titanium/nodiagonal` + 21 plain titanium; reinforced shuttle-window spawners (23×) with poddoor shutters for all exterior glazing; plasma-glass windows around the engine/SMES bay (2,11),(2,12),(2,6),(2,7).
- **Floors per zone:** dark iron on the bridge and in the ruined cafe tip; plain iron in hallway/cargo/medbay-corridor; white iron in medbay (8 tiles); wood in dorm cabins (4); circuit floor under the tank farm (4); raw plating (79) + airless plating (11) in engineering, airlocks, and damaged sections.
- **Decals:** heavy — 14.58 per 10 tiles. Blue tile decals on the bridge, neutral tile decals in the cafe, `bar/diagonal_centre` at the bar, box corners and stripes elsewhere, `bot` decals under tanks. Dirt/dust cleanables are the dominant stack in the stats file (7 tiles are pure dust; nearly every room has some) plus cobwebs in the ruined corner — this is a *lived-in, decaying* hull, not a fresh one.
- **Lighting:** 37 small fixtures (9 `/light/small` + 28 `/light/small/built`), only 1.46 per 10 tiles — sparse, moody pools of light rather than full coverage.
- **Clutter:** 5.53 items/10 tiles, 2.02 pixel-nudged atoms/10 — scattered candy/cookies (26,16), water bottles (25,16), a photo album and camera on the bridge table, loose titanium/rods/cable in the ruined tip. Overall density 4.21 objects/floor-tile.
- **Identity:** "derelict NT frigate you salvaged" — dust everywhere, a physically ruined wing tip sealed off by its own damage, mismatched loot, old weak turrets, legacy `whiteship_*` shutter ids inherited from tg's whiteship. The six turret-tipped wall spikes give it a distinctive spiky silhouette on the overmap.

## 5. Modularization assessment

The hull merits conversion: it's a mid-size, well-zoned ship with two self-contained east wings that already read as bolt-on sections. All measurements below are area-bounds WxH; slot markers would use `/obj/modular_map_root/ship_upgrade` per `MAPPER_GUIDE.md`.

**Must stay permanent hull:**
- Bridge spine incl. helm (10,9), shutter buttons (8,7), turret control (8,11) — command identity.
- Engine block x1–5 (thrusters, heaters, SMES row, PACMAN, tank farm) — the ship's power and thrust are too cross-connected to swap.
- Port airlock arm — it carries the only docking port (17,17). Starboard arm could theoretically swap, but its SSU/emcloset pair makes it better as permanent EVA infrastructure.
- Central hallway (the spine every wing hangs off) and the **sole cryopod (14,16)** — until a second cryopod exists somewhere, cryo must be permanent or guaranteed by every dorms-module variant.

**Candidate slots (4):**

1. **`delta_cargo` — cargo wing, x18–28 y1–7 (11×7, 69 tiles).** Detaches cleanly at the x16–18 airlock neck; already has its own APC, hatch, and fans. Variants: empty hold (default), mining bay (KA locker, ore box, mining vendor — fixes the 2-miner-slots-no-gear gap), armory/secure storage (builds on the existing weapon crate), trade/ORM bay with a cargo console.
2. **`delta_cafe` — cafe wing, x18–28 y11–17 (11×7, 69 tiles).** Same clean neck. Variants: diner/bar (current), galley + hydroponics, workshop (formalize the autolathe corner), and a "ruined section" variant preserving the derelict tip as flavor — the damaged x25–28 tip is essentially a pre-built alternate module state.
3. **`delta_med` — medbay, x8–15 y1–5 (8×5, 39 tiles).** Variants: basic clinic (current stasis + op table), surgical suite, chemistry lab. South edge already has an EVA airlock (15,4) that each variant inherits or deletes.
4. **`delta_dorms` — dorms, x8–15 y13–17 (8×5, 39 tiles).** Variants: cabins + cryo (current), barracks with more beds, cryo bay (2–3 pods — would fix the spawn bottleneck). Constraint: every variant must place ≥1 cryopod, enforced by review, not code.

A 5th slot (`delta_engineering` tank nook) is possible but not recommended — the fuel chain's adjacency rules (`fuel.dm:82-94`, heater must be cardinal-adjacent to its thruster) make partial swaps fragile.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **Full atmos coverage:** every room ≥4 tiles has vent + scrubber + air alarm (lint table), on a dual-layer smart-manifold loop. This is the baseline every module should be held to.
- **Airlock discipline:** both docking arms are cyclelinked external-airlock pairs with firedoors, vacuum signage (17,16), an SSU and emcloset per arm, and the cargo hatch uses tiny fans + inside/outside buttons (24,6),(28,5). Modules with exterior doors should reuse exactly this kit.
- **Defense-in-depth:** exterior windows are shuttered (`whiteship_windows`), the bridge arc separately shuttered (`whiteship_bridge`), all controllable from the bridge — cheap, mapper-friendly ship hardening.
- **Storytelling through damage:** the ruined cafe tip (airless plating, displaced girder (26,14), grille+shard (27,14), broken computer frame (25,14)) costs nothing mechanically and gives the hull its identity. Good template for "derelict variant" modules.

**Avoid:**
- **Spawn capacity ≠ crew size:** 1 cryopod + 1 bed for 9 job slots. Voidcrew crews spawn at cryopods (`voidcrew/modules/cryo/machine.dm`), so latejoiners queue on a single pod. Rule for modules: cryopods ≥ ⌈slots/2⌉.
- **Jobs without facilities:** 2 Shaft Miner slots with only two mining scanners (6,3),(20,5) — no KAs, no ore handling; a QM with no cargo console or ORM. Job list and hull content drifted apart; module variants should be audited against `job_slots`.
- **Fragile power budget:** the only generator is one PACMAN (4,5) feeding 3 SMES, while the two ion thrusters *draw* 50 kJ per burn each from the same grid (`electric.dm:17,30-39`) — thrust competes with life support, and if the PACMAN dies the ship both loses power and half its thrust. Plasma thrusters burn tank plasma but generate nothing.
- **Loose weapons as furniture:** shotgun on a cafe table (24,13), lasers loose on the bridge (8,9),(9,11) — arm them via a crate/armory module instead of floor loot.
- **Buried maintainables:** the bridge APC (7,9) sits under a table stacked with a photo album, camera and RD-server board; medbay's surgery-duffel table (11,2) and cargo's cell-charger table (20,6) are furniture-locked (lint confirmed — reachable only by climbing). Keep APCs/alarms climb-free.
- **Floating directional mounts:** lint flags 7 firealarms with no backing wall ((6,6),(6,12),(7,10),(11,4),(13,7),(20,5),(23,16)), a bar stool (21,15) and a sink (10,16) — mounts hung on window arcs; mostly cosmetic in BYOND but sloppy ground truth for module extraction.
- **Legacy id baggage:** shutter/poddoor ids `whiteship_windows`, `whiteship_bridge`, `cargobaydoors` are tg-whiteship hand-me-downs; harmless per-map, but module conversion should namespace ids per ship (`delta_windows`, …) to avoid collisions when slots load side by side.
- **One-tile area stubs:** the six turret tips are each a 1-tile `/area/shuttle/voidcrew/delta/bridge` island (e.g. (27,17),(8,1)) just to give wall-embedded turrets a ship area — works, but it's a hack that complicates area-based power/atmos reasoning; prefer a dedicated hull/spike area.

**Lint false-positive note (verified):** all 16 "door has no through-path" and 4 of 6 "unreachable pocket" warnings are window+poddoor stacks, dead-end cabin/airlock doors, the piped plasma-tank nook (3,15), or the airless engine exhaust injector (1,9) — not defects. The "machines with no clear adjacent tile" at (26,14),(27,14) are ruin greebles (girder/grille), not machines.

## Vibe read (render pass)

From `data/minimaps/ship_delta-1.png` + heuristic lit overlay `ship_delta-1-lit.png` (no wall occlusion).

- **The overlay is the headline:** delta is by far the darkest hull in this batch. Only the engineering block stays properly lit; the central spine, both east wings and the docking arms sit in deep shadow with isolated small-bulb pools. Combined with the 28 pre-`built` fixtures, the ship plays as "power's on, but barely" — a salvage you re-lit yourself. The study's "sparse, moody pools" line undersells how committed the map is to it.
- **Engineering (x1-7, y2-16)** — the living heart: dense red/blue/orange pipework over plating, hazard-stripe borders, cyan circuit-floor nooks under the tank farm, thruster row on the west face. Busy, warm-lit, functional — the one room that feels crewed.
- **Bridge / central hallway (x6-15, y6-12)** — unsettling command deck. Blue tile decals say "NT frigate bridge," but the render shows old blood smears and a gnawed human-remains pile in the pooled shadow just off the helm (~x9-10, y7-9). Going for: quiet horror under procedural normalcy — you fly the ship from the room where the last crew died.
- **Cafeteria wing (x18-28, y11-17)** — a rust-red checkered diner that decays left-to-right: bar and kitchen intact at the west end, blood on the checker mid-room, then the fully ruined east tip (girders, displaced grille, broken computer frame, cobwebs, spilled candy on airless plating). One room telling a before/after story along a single axis.
- **Cargo wing (x18-28, y1-7)** — cavernous dark hold, yellow bot-markings and scattered crates, mostly unlit; reads as emptied-out rather than stocked. Salvager's melancholy.
- **Medbay (x8-15, y1-5)** — small white-tile pocket, one of the only clean-bright surfaces aboard; a modest field clinic, not a hospital.
- **Dorm block (x8-15, y13-17)** — wood-floored cabins and the lone cryopod; intimate, slightly forlorn given nine crew share one pod and one bed.

**Camera moments:** (1) the flashlight moment at ~(9,8): gnawed remains and old blood at the edge of a light pool beside the glowing helm console — the hull's thesis shot. (2) standing at (24,14) in the cafe looking east: checkered diner floor giving way to girders and vacuum where the wing tip used to be.

**Contradiction/omission vs study:** §4 frames the wear as dust, cobwebs and clutter ("lived-in, decaying") — but the dmm contains 4× old blood, old gibs, and two human-remains piles described as "clearly been gnawed at" (bridge/hallway and cafeteria), all visible on the render. The hull isn't just dusty salvage; it is the site of past violence, and the study's visual-language section understates that. Everything else (palette, decal density, damage-as-storytelling) is confirmed.

**Rules for module authors:**
1. Light with small pooled fixtures (many pre-`built`), never full tube coverage — leave real dark stretches between pools; an evenly lit module reads as foreign here.
2. Every module ships worn: dust decals, at least one broken or damaged prop, muted titanium palette. Pristine rooms break the "re-lit derelict" fiction; a hint of the old crew's fate (stain, remains, barricade) is on-theme.
3. Keep zone accents muted and small (white only in medical, wood only in cabins) and namespace all shutter/poddoor ids (`delta_*`) — the inherited `whiteship_*` ids are legacy baggage, not the pattern.

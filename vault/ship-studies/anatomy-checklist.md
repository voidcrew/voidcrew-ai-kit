# Ship Anatomy Checklist

The "required parts" standard for voidcrew hulls and modules. Synthesized 2026-07-22
from the 41 hull studies ([[index]]), the [[systems-matrix]] (exact per-hull counts
computed from the dmms), and code-verified mechanics. This is the lint standard for
phase-4 modular ships: new hulls and modules are reviewed against it.

## Code-verified mechanics (design around these)

- **Spawning**: no landmarks. Crew spawn at `/obj/machinery/cryopod`, which
  self-register with the ship's docking port (`voidcrew/modules/cryo/machine.dm` →
  `linked_ship.spawn_points += src`); join code does `pick(spawn_points)`
  (`voidcrew/edits/mobs/new_player.dm:142`), so pods are reused, not consumed. Legacy
  tg `/obj/effect/landmark/start/*` markers are dead weight (dwayne carries 9, osprey
  16 — all inert). **Zero cryopods = unjoinable ship** (the join menu requires
  `spawn_points > 0`); pirate_grey and test_modular_pirate are broken this way today.
- **Gravity**: free from `/area/shuttle` `default_gravity = STANDARD_GRAVITY`. No
  machinery needed, ever.
- **Power**: `/area/shuttle/voidcrew` sets `requires_power = TRUE` — any area without
  an APC starts dead (osprey's atmos room, boyardee_b's reception, energia's
  maintenance are live examples of the bug).
- **Plasma thrusters** (`ship/fueled/plasma`) latch onto an **adjacent**
  `shuttle/heater/tank` with matching dir (`voidcrew/modules/shuttle/engine/fuel.dm`);
  heater/tank spawns with a full internal plasma tank (`use_tank = TRUE`), so a
  heater-adjacent plasma engine works with zero piping. **Ion thrusters**
  (`ship/electric`) draw straight from the powernet via their cable tile — no APC
  involvement.
- **Docking port**: exactly one `/obj/docking_port/mobile/voidcrew/<ship>` in the dmm.
  Two = runtime warning + one qdel'd (pirate_medieval today).

## MUST — ship is broken without these

| # | Requirement | Fleet norm / evidence |
|---|---|---|
| M1 | 1 mobile docking port, on the hull face matching template `port_direction` | 44/44 have one; medieval has two (bug) |
| M2 | ≥1 cryopod in the **permanent hull**, target ≥1 per 4-5 job slots | Endemic shortfall: 1 pod/20 slots (phalanx), 1/10 (bogatyr, libertatia); best practice: high (3/9), goon (2/8) |
| M3 | 1 helm console | 44/44 |
| M4 | Thrust: plasma engines each with adjacent same-dir heater, and/or ion engines on cable | Norm: mixed bank, 25 thrust/plasma + 10/ion; nacelles on `plating/airless` outside the pressure hull (meta, box, dwayne) |
| M5 | Power: (generator OR solars) + ≥1 SMES + terminal + cable trunk | Norm: PACMAN + 3× SMES; dwayne is solar-primary (21 panels, but see defect D7) |
| M6 | 1 APC per area, no exceptions | One-per-area is the fleet norm (meta 6/6, dwayne 5/5); gaps are live bugs (D1-D3) |
| M7 | Atmos: air source (tank/canister) on distro + supply(L4)/scrubber(L2) manifolds + ≥1 vent, ≥1 scrubber, ≥1 air alarm per habitable room | meta 16v/15s/7a over 6 areas; lint checks coverage |
| M8 | Pressure boundary: every hull opening is a cyclelinked external-airlock chain (outer/chamber/inner) or poddoor + `/obj/structure/fans/tiny` | 3-tile chamber norm (meta, box, high); fans under every freight poddoor |
| M9 | Walkable egress from every cryopod to the docking port | goon has an entombed pod (D8) |

## SHOULD — fleet-wide gaps the program fixes going forward

- **Fire response**: fire alarms + extinguishers/firecloset. Absent on most hulls
  (hightide, honk, lamia, blackbeard, thunderbird, pubby all flag zero).
- **A facility for every job slot**: meta ships an MD with no medbay; delta ships
  2 miners with no mining gear; metis has no food source. If the slot exists, the
  room exists — or the slot doesn't.
- **EVA gear scaled to crew** (norm: SSU per airlock arm + internals crate; goon's
  1 suit/8 crew is the anti-pattern), defib wherever there's a doctor slot.
- **Waste exhaust to space** (passive vent/outlet injector on an exterior tile) — not
  back into a room (bogatyr vents its waste line into Maintenance).
- **Blast-door ids namespaced per ship** (`osprey_*`, `bogatyr_*`). meta and delta
  still run tg's `whiteship_*` ids — a cross-trigger hazard if co-loaded ids ever
  share a namespace.
- **No duplicate-object stacks** (high has 2 engines on one tile).

## Module-specific rules (the scarab lessons)

1. **The bare hull must fly.** Scarab today is *not* self-sufficient if module
   loading fails: no generator, no air source, APC/atmos missing in three rooms —
   it spawns as an unpowered, draining shell. Phase-4 hulls keep M1-M9 satisfied
   with every slot empty; modules only ever *add*.
2. **Modules own their room's coverage**: an APC, vent, scrubber, and air alarm
   ship inside the module dmm (or the slot's coverage stays in hull corridor space).
3. **Pipes and cables enter at the door tile.** The hull publishes one standard
   boundary stub per slot; every module lands its pipe/cable on the same coordinates
   (meta's door stacks — cable + supply L4 + scrubber L2 through the doorway — are
   the pattern to standardize).
4. **Never put the sole cryopod, the helm, or the docking spine inside a module.**
5. **A module that adds a job adds its facility and its bed/pod share.**
6. Author **unthemed base module dmms** (loader falls back from `<base>_<theme>.dmm`
   to `map_file`); themed reskins only where identity demands.

## Size-tier norms (from the matrix)

| Tier | Floors | Crew | Cryo | APC/areas | Vents+Scrubs | Engines | Example |
|---|---|---|---|---|---|---|---|
| XS (pill/test) | ≤75 | ≤4 | 1 | 1 | 1+1 | 1 | pill |
| S | ~130-280 | 6-8 | 2 | 4-5 | 5+5 | 4 | goon, kilo |
| M | ~280-520 | 8-10 | 2-3 | 6-8 | 8-16 | 4-5 | meta, box |
| L | ~520-960 | 10-12 | 3 | 8-11 | 11-16 | 5-8 | scarab, high |
| XL | ~1300+ | 18-20 | 4+ | 19+ | 25+ | 12 | osprey, phalanx |

Cryo columns are the *standard going forward* (M2), not today's fleet reality.

## Defect register (existing hulls, from the studies)

- D1 osprey: atmos area has no APC → starts unpowered.
- D2 boyardee_b: Reception (45 tiles incl. all 4 docking airlocks) has no APC.
- D3 energia: Maintenance (111 tiles, biggest zone) has no APC.
- D4 pirate_grey: **zero cryopods** — unjoinable; single APC; sealed plumbing stub.
- D5 pirate_medieval: duplicate mobile docking port; disconnected air tank/vents; no
  scrubbers; no generation; sealed cryo console.
- D6 bogatyr: waste line exhausts into Maintenance; no firefighting gear; uranium
  "fuel" incompatible with its plasma PACMAN.
- D7 dwayne: 21 solars but no solar control computer and no dir overrides (north
  array faces into the hull); 9 dead tg spawn landmarks.
- D8 goon: one cryopod entombed (climb-only); zero defib/extinguisher.
- D9 high: duplicate engine object at (8,1); finite 3-canister atmos stock.
- D10 meta/delta: legacy `whiteship_*` blast-door ids; meta's lethal turret control
  unlocked (`locked=0`, no access req).
- D11 scarab: hull not self-sufficient without default modules (see module rule 1);
  no unthemed module dmms on disk.
- D12 lamia: engine bay + study are atmos dead zones; windowed docking-port tile.
- D13 nano_phalanx: 1 cryopod for 20 slots; no brig for 10 security officers.

Fixing D1-D13 on live hulls is optional phase-5 cleanup; the checklist's real job is
keeping the four phase-4 modular ships (and their modules) from repeating them.

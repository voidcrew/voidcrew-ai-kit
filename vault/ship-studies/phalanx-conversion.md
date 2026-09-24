# Phalanx conversion — modular refit + nerf (2026-07-29)

Third hull on the phase-4 modular ladder (kilo → goon → phalanx), built overnight
2026-07-29 on `antag-dispersal`, uncommitted. Companion study: [[nano_phalanx]]
(pre-conversion state; its §5 modularization assessment is what shipped, refined).
Binding standard: [[kilo-conversion]] + [[anatomy-checklist]].

## What shipped

**Code (compiles 0 errors):**
- `voidcrew/mapping/shuttles/nanotrasen/phalanx.dm` rewritten: template
  `suffix = "nano_phalanx_a"`, `has_upgrade_slots`, 5 slots, 4 themes, job_slots
  moved to themes; docking ports /a-/d; every area gets /a-/d subtypes with
  per-theme display names (Wheelhouse, The Long Table, The Bower, Tea Hall...).
  Slot-hosting areas renamed module-neutral: Laboratory / North Hangar / South
  Hangar / Security Annex.
- `voidcrew/modules/ship_upgrades/ships/phalanx.dm` (new, dme'd): 14 modules +
  4 themes, slot-geometry header in the goon convention. Module job adds:
  Botanist (garden), Chemist (chem), Xenobiologist (xenobio), Triage Nurse
  (ward), Warden (brig).

**Maps:** `ship_nano_phalanx_{a,b,c,d}.dmm` generated from the master by
`phalanx_convert.py` (local script, not in the repo; rerunnable; master git rm'd at the end —
script falls back to `git show HEAD:`). 14 module dmms + 6 themed bay reskins
in `_maps/voidcrew/ship_modules/phalanx/`.

## The nerf (user mandate: "it can't be as OP as it is")

| Was                                                                                     | Now                                                                                    |
| --------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| 20 job slots, 10 Security                                                               | 11 slots, 3 Security (theme a)                                                         |
| 4x solgov marine vendor (each: 5 C4, 5 frag, e-saber, combat hypo, 5 nuke screwdrivers) | 0 on hull; exactly 1 inside the paid Ship Armory module (COMBAT 2)                     |
| 8 armory closets + bomb + L3 + warden + contraband in a fixed armory                    | armory room is a slot; free default = Watch Post (3 disablers, riot shields, evidence) |
| 7 ERT suit storage units                                                                | standard dept units (captain/engine/atmos/security x2; medical in Theatre module)      |
| combat shotgun loose in dorms                                                           | double-barrel, same tile (story kept, tier dropped)                                    |
| chem_dispenser/fullupgrade                                                              | base dispenser, and only in the paid Chemistry module                                  |
| L3 + bomb closets in security room                                                      | moved into Ship Armory module                                                          |

Kept deliberately: 12 engines (thrust 180 vs ~1118-tile mass is already the
fleet's worst accel-per-mass — the ship is a slow fortress), 8 SMES + 4 PACMAN,
COMBAT 3 price (capstone unlock).

## Slots

| Slot | Pocket | Type | Modules (default first) |
|---|---|---|---|
| `phalanx_bay_north` | x18-28 y27-29 (11x3) | open, in North Hangar | Muster Deck · Mech Garage (COMBAT 1) · Greenhouse Deck (TRADE 1, +Botanist) |
| `phalanx_bay_south` | x18-28 y2-4 (11x3) | open, in South Hangar | Freight Hold · Salvage Workshop (TRADE 1) · Deck Gym (MISC 1) |
| `phalanx_lab` | x21-30 y18-20 (10x3) | enclosed, own area | Nanite Lab · Chemistry (SCIENCE 1, +Chemist) · Xenobiology Pen (SCIENCE 1, +Xenobiologist) |
| `phalanx_medical` | x21-30 y11-13 (10x3) | enclosed, own area | Twin Theatres · Recovery Ward (MISC 1, +Triage Nurse; real cryo on a self-contained loop) |
| `phalanx_armory` | x46-51 y7-10 (6x4) | enclosed, own area | Watch Post · Ship Armory (COMBAT 2) · Brig Wing (COMBAT 1, +Warden) |

Open-bay contract: the y26/y5 service rows are permanent hull (buttons, APC,
air alarm, fire alarm + NEW hull vent (22,26)/(22,5) and scrubber
(24,26)/(24,5) riding the existing riser under the inner blast line); pockets
are clean rectangles, no template_noop reserves needed. Enclosed contract: the
kilo one — module ships APC/air alarm/fire alarm/vent/scrubber + pipe/cable to
the door stubs; stubs on door tiles assigned to the powered neighbor area.
NEW to this conversion: **stub umbilicals** — the lab-north and med-south door
stubs were dead 2-tile fragments (original rooms were fed through what became
pocket), fixed with cable+supply+scrub risers up x25 to the y24/y7 aft-hall
trunks. The continuity audit (BFS per net on the EMPTY hull) is now built into
the convert driver and asserts 1 component per net on every hull.

## Themes ("a place you want to call home", not gimmicks)

| Theme (id)                         | Cost      | Hull | One-line                                                                                                                                                                                                                                                                                                                                                                                         |
| ---------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Fleet Surplus (`surplus`), default | free      | a    | The decommissioned battlecruiser her veteran crew never left: navy grey, blue parade runner, everything regulation and gently worn                                                                                                                                                                                                                                                               |
| Hearthship (`hearth`)              | TRADE 1   | b    | Three generations of one family bought her at auction: timber decks, the Long Table, grandmother's chair by the griddle, laundry lines in the bay margin, kids' crayon on the deck. Crew: Family Head / Hearthkeeper / Ship's Fixer / Boilerhand / House Medic / Family Cook x2 / Door Warden x2 / Cousin x3                                                                                     |
| Verdant (`verdant`)                | SCIENCE 1 | c    | A terraforming detachment retired without giving the ship back and planted her: grass Greenway down the spine, the Bower (chapel grove with a real tree), potting room, 15 soil beds. Crew: Caretaker / Arborist x2 / Groundskeeper / Climate Technician / Herbalist / Cook / Ranger x2 / Fieldhand x2                                                                                           |
| The Springs (`springs`)            | MISC 1    | d    | A retired atmos tech re-plumbed the gun decks into a travelling bathhouse: hot-spring pools (`/turf/open/water/hot_spring`, planetary_atmos=FALSE, native steam), tea hall, the fleet's only real showers/toilets, and the Boiler House celebrated as the heart of the ship. Crew: Proprietor / Shrinekeeper / Boilermaster / Steamfitter / House Physician / Tea Master / Doorman x2 / Guest x3 |

Reskins: bay defaults only (muster + freight x hearth/verdant/springs = 6
files); loader falls back `<base>_<theme>.dmm` -> base automatically — **no
registration needed** (an early assumption was that they register; they don't).

## Defects fixed on all hulls (the "clean up the ship" mandate)

1. **Ghost types that never spawned** (found via tightened path sweep):
   `/obj/structure/altar_of_gods` -> `/obj/structure/altar/of_gods` (the
   chapel's altar had NEVER spawned — this fork renamed the type),
   `/obj/item/storage/book/bible` x3 -> `/obj/item/book/bible`,
   `/obj/item/bedsheet/random` x4 -> `/obj/effect/spawner/random/bedsheet`.
2. Blast-door id chaos: "Bridge Blastdoor Control" secretly ran the cafeteria +
   chapel window rows (all shared `phbridgeblastdoors`), and the
   `phpublicblastdoors` button controlled nothing. Now: `phalanx_bridge_blast`
   (14 arc doors) + `phalanx_public_shutters` (9 cafe/chapel doors, on the
   orphan button, renamed) + per-bay `phalanx_bay_{north,south}_{outer,inner}`.
3. 4 dead `/obj/effect/landmark/start/*` (voidcrew join never reads them),
   `/obj/item/areaeditor/shuttle` debug item on the bridge floor, and the
   telecomms/allinone{tempfreq=1337} (zero voidcrew references — ship radio is
   telecomms-free) all deleted.
4. Cryopods 1 -> 4 (three dorm bunks converted; ~1/3 of the 11-14 crew).
5. Floating fire alarms: (28,5) flipped onto the real wall, (40,18)
   window-mount deleted (coverage overlaps).
6. Engine room had NO distro at all — added vent+scrubber piped under the
   airlocks to the x13 mains.
7. Crematorium added to the morgue at (32,12) (button id `phalanx_crema`) —
   the chapel doors' crematorium access helpers finally point at something
   real; office doors swapped to chapel_office access.
8. Turf cleanup: security/armory `floor/engine` -> `iron/dark` (engine floor
   outside engineering), fake decorative stairs in the central hall -> iron,
   cafeteria's 9 plating patches -> completed checkerboard, bridge plating ring
   -> iron/dark, 24-tile neon-purple aft-hall runner -> blue parade carpet.
9. Divine nexus fluff removed from the chapel office (it boxed the candle
   table against the wall — no free orthogonal neighbor).
10. 13 legacy corner cameras (diagonal dirs) left as-is deliberately —
    functional, and converting them would change coverage.

## Verification (all gates run)

- Per-dmm: render read + `map_stats.py` stats/lint + lightmap (hulls: 99%
  well-lit on b/c; modules: lint 0 problems x14).
- **Composite lint matrix** (`phalanx_composite.py`, simulates the loader:
  connector-onto-marker, template_noop skip, hull area persists): hull a x
  {defaults, alts1, alts2} + hulls b/c/d x defaults-with-reskins. Caught 4 real
  integration defects per-module lint could not see: muster AND mech modules
  each entombed the hull's external blast button at (17,29); ward + armory_full
  had boxed SW-corner tiles. All fixed; every combo now lints at/below the
  documented false-positive baseline of the original hull.
- Path sweep (`path_sweep.py`): every mapped path on all 4 hulls + 20 module
  files greps to a declaration or is an individually-verified macro/nested
  decl. **Rule learned: "an existing map used it" proves nothing** — the old
  master carried 3 dead paths for years; only swept maps count as baseline.
- Continuity audit: cable/supply/scrub 1 component each, on every hull, with
  every slot EMPTY (the bare hull flies).
- dm.exe compile 0 errors; previews regenerated (`tools/ship_previews/`).
- NOT run: headless smoke test, live playtest (same status as kilo v3).

## Fleet-wide follow-ups found tonight (not fixed here)

- `ship_box.dmm` + `ship_pirate_interdyne.dmm` map the dead
  `/obj/machinery/atmospherics/components/unary/cryo_cell` — their cryo tubes
  silently never spawn (modern path `/obj/machinery/cryo_cell`).
- `ship_bogatyr.dmm`, `ship_boyardee.dmm`, `ship_boyardee_b.dmm` map dead
  `/obj/item/bedsheet/random`.
- Fleet sweep for `altar_of_gods` / `storage/book/bible` ghosts recommended —
  any pre-fork chapel likely has both.
- `/obj/effect/turf_decal/siding` silently mis-renders combined cardinal dirs
  (3, 12) — only single cardinals + diagonals are valid (the hearth theme hit it).

## Post-ship audit (2026-07-29, day after)

Full re-audit of wiring + content. Verified clean: dme includes, preview
manifest (4 hulls + 14 modules), slot markers/keys and docking-port letters on
all hulls, module machinery contract (enclosed = APC/air alarm/fire alarm/
vent/scrubber ×1, open bays = none), brig timer↔windoor↔locker ids, workshop
conveyor↔switch id, ward cryo loop (freezer + cryoxadone beakers), garden
water tank, autolathe + helm survive all 4 themes, dock-rotation invariant
(ROT 0 on all four hulls per dockcheck.py), no stale refs to the old master
suffix. Fixed: **Xenobiology Pen shipped with no slimes** (monkey cubes and
processing gear but nothing to feed — added a `/mob/living/basic/slime` to
each pen, desc updated); template doc comment said 5 cryopods, hulls have 4.
Lesson for module briefs: a livestock/creature module must MAP the creatures —
path sweep and lint can't see an empty pen.

## Traps for the next conversion (Meta/Osprey)

- Composite lint is not optional: 4 of tonight's 5 real integration defects
  were invisible to per-fragment lint. The (17,29)-class — module dense
  furniture entombing a hull wallmount just OUTSIDE the pocket — needs a brief
  line: "check every hull interactable orthogonal to your pocket border".
- The convert driver asserting exact master-state counts (suit swaps, ghost
  types) catches silent drift when the master changes underneath.
- Editing the shared driver while theme transforms are in progress works IF they
  match on both pre- and post-fix forms.
- Enclosed slots whose rooms were fed through the pocket need stub umbilicals —
  audit with the per-net BFS before modules exist, not after.

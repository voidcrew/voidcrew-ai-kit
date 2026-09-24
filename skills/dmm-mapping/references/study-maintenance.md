# Maintenance tunnels — the random-spawner grammar (Meta port-aft, Meta starboard-lesser, Delta port)

Studied crops: `meta_maint_portaft` (400 maint floor tiles), `meta_maint_starblesser`
(124), `delta_maint_port` (257). All typepaths below appear literally in those crops.
Maint is the one region that *inverts* several universal rules from `study-index.md`:
no wall-gear kit, scrubber pipes dropped, decals near-zero on Meta, and almost all
loot is authored *randomness* — spawners, not items.

## What maint IS, structurally

- **Substrate is plating**: 69–81% `/turf/open/floor/plating` on Meta maint; Delta
  runs a "finished maint" style (34% plating, rest `/turf/open/floor/iron` +
  `iron/dark`) and compensates with heavy dirt. Theme rooms swap in `/turf/open/floor/wood`
  (Meta's abandoned bar) or `/turf/open/floor/carpet/black` (Delta's gambling den).
- **Infrastructure duo, not trio**: maint tunnels carry `/obj/structure/cable`
  (18–48% of tiles) + `manifold4w/supply/hidden/layer4` (28–43%) — **scrubbers are
  confirmed dropped** (1–10%, and those hits are dept-threshold tiles). Meta port-aft
  also routes a `manifold4w/cyan/hidden/layer5` aux loop through the tunnel.
  `/obj/structure/disposalpipe/segment` transits maint on 11–35% of tiles — disposals
  visibly cross the tunnels. `/obj/machinery/duct` runs appear where plumbing crosses.
- **No wall-gear kit**: cameras 0%, airalarms 0–3%, APCs ~1 per whole region.
  `vent_pump` sparse (2–3%), `vent_scrubber` essentially absent. Maint air is stale
  *by construction*. The signage rhythm rule does NOT apply inside maint.

## THE SPAWNER ECONOMY TABLE (centerpiece)

Density: **1 spawner per 4–7 maint floor tiles** (Meta portaft 85 spawners/400 tiles,
starblesser 34/124, Delta 38/257). Frequencies below are pooled counts across all
three crops. "Placement" is where the spawner sits in the tile stack.

| spawner typepath (`/obj/effect/spawner/random/...`) | n | tier | placement grammar |
|---|---|---|---|
| `maintenance` (+`/two` ×9, `/three` ×2) | 30 | THE maint loot tier | on `/obj/structure/rack` and `/obj/structure/closet` tiles (loot lands inside), or bare plating over cable/pipe runs |
| `structure/grille` | 13 | broken construction | dead-ends, wall-adjacent, stacked with `/obj/structure/girder` = collapsed wall reading |
| `trash/garbage` | 12 | trash | bare plating mid-corridor, often on cable+pipe tiles — litter in the walkway |
| `structure/crate` | 10 | container loot | alcoves and dead-ends, sometimes on `turf_decal/bot` or `delivery` |
| `trash/mess` | 8 | trash/habitation | next to sinks, stools, seating — "someone lived here" spots |
| `structure/steam_vent` | 8 | atmosphere dressing | ON visible pipe/cable run tiles (it reads as a leaking fitting) |
| `structure/closet_maintenance` | 7 | container | bare plating against walls; usually stacked with `maintenance/two` or `/three` on the same tile |
| `food_or_drink/booze` | 7 | flavor | on `/obj/structure/table/wood` or inside `/obj/structure/closet/cabinet` (booze stash: 3 on one tile) |
| `engineering/atmospherics_portable` | 5 | engineering | corners, often on `mapping_helpers/broken_floor` tiles |
| `structure/closet_empty/crate` | 5 | container (empty) | open floor, occasionally with a `maintenance` spawner stacked in |
| `structure/girder` | 4 | broken construction | with `structure/barricade` stacked = blocked passage |
| `engineering/tank` | 4 | engineering | wall corners, on `burnt_floor` tiles, near contraband posters |
| `entertainment/deck` | 3 | den flavor | on `/obj/structure/table/wood/poker` or carpet-room tables |
| `structure/barricade` | 3 | blockage | doorways (stacked ON a maint hatch tile) and with girders |
| `food_or_drink/donkpockets` | 2 | stash flavor | bare plating or inside hangover closets |
| `decoration/ornament` | 2 | gag | on tables |
| `entertainment/toy` | 2 | gag | ×2 on one carpet-den table |
| `structure/crate_loot` | 1 | container loot (Delta) | plating + dirt |
| `trash/mopbucket`, `trash/moisture_trap`, `trash/box`, `trash/caution_sign`, `trash/grille_or_waste` | 1 ea | trash variety | mopbucket by a kitchen sink; moisture_trap bare plating |
| `entertainment/arcade`, `entertainment/musical_instrument`, `entertainment/dice`, `entertainment/cigarette_pack`, `entertainment/wallet_storage` | 1 ea | den flavor | tables and closets in theme rooms |
| `engineering/vending_restock`, `engineering/flashlight` | 1 ea | engineering | bare plating; flashlight on a table with a toolbox |
| `food_or_drink/snack`, `food_or_drink/condiment` | 1 ea | flavor | den table; stash closet |
| `medical/patient_stretcher` | 1 | story beat | with `cleanable/blood/old` + a plushie + `broken_floor` — a scene |
| `bureaucracy/paper` | 1 | filler | stacked on a rack with `maintenance` |
| `clothing/twentyfive_percent_cyborg_mask` | 1 | gag | with cardborg costume items (see gags) |
| `structure/tank_holder`, `structure/furniture_parts` | 1 ea | structure | dept edge; on a decorations crate |

Reading of the table — the tier mix per region is roughly: **~35% maintenance-tier
loot, ~25% structure (grille/girder/crate/closet), ~20% trash, ~10% engineering,
~10% flavor/entertainment/food**. The `maintenance` family is the actual loot
economy; everything else is scenery that happens to be random.

**Stacking idiom**: container spawner + content spawner on ONE tile —
`structure/closet_maintenance` + `maintenance/two` (4 occurrences),
`structure/closet_empty/crate` + `maintenance`. The spawned items land inside the
spawned container. Racks are the other loot mount: rack + 2-3 literal items
(`/obj/item/wrench`, `/obj/item/stack/cable_coil`, `/obj/item/crowbar/red`,
`/obj/item/screwdriver`) + a `maintenance` spawner.

Also 2–6 `/obj/effect/landmark/generic_maintenance_landmark` per region (runtime
random loot points) and 2–11 `/obj/effect/landmark/event_spawn` + `blobstart` —
maint is the station's designated event volume.

## Broken-floor and grime language

- **Damage is helpers, not turf variants**: `/obj/effect/mapping_helpers/broken_floor`
  (up to 8% of Meta maint tiles, 20 in portaft alone) and
  `/obj/effect/mapping_helpers/burnt_floor` (2–3%). Scatter singles; cluster 2-3 at
  a "something happened here" spot.
- **Dirt**: `/obj/effect/decal/cleanable/dirt` is THE maint decal. Meta plating style:
  0.6–1.4/10. Delta tiled style: 5.9/10 (dirt compensates for finished floors —
  the dirtier the floor material looks clean, the more dirt you paint).
- **Story stains**: `cleanable/blood/old` (9 total, always at a readable scene),
  `cleanable/blood/oil` (machine corners), `cleanable/cobweb` + `cobweb2` (room
  corners, 2-6 per region), one `cleanable/food/flour` gag.
- **Turf decals barely exist in Meta maint** (1.2–1.5/10, mostly `stripes/line` at
  hazard edges) — the decal-grammar rule from study-index applies only where maint
  borders a department. Delta's finished-floor maint uses dept grammar throughout
  (`tile/neutral/fourcorners`, `bot`, `delivery` under crates) at 6.9/10.
- **Lighting is deliberately below rubric**: 0.15–0.31 lights/10 (one per ~30–65
  tiles vs dept 1-per-16). Type mix: `/obj/machinery/light/small/directional/*`
  dominant, `light/small/dim/directional/*` (7 across crops),
  `light/small/broken/directional/north` (1), and — Meta signature —
  `/obj/structure/light_construct/directional/*` (10 in portaft): unfinished light
  frames that give darkness a diegetic reason. `light_switch/directional/*` appears
  at theme-room doors only.
- **Posters are contraband here**: `/obj/structure/sign/poster/contraband/random/directional/*`
  (18 across crops, vs 4 `poster/random` and 1 `poster/ripped/directional/south`).
  Plus loose `/obj/item/poster/random_contraband` on racks/floors (6). Departments
  hang official posters; maint hangs contraband. ~1 poster per 20-25 tunnel tiles.

## Tunnel topology

- **Corridors are 1 tile wide** as the default, widening to 2 at junctions and
  along main runs (Delta favors 2-wide spines). The cable+supply-pipe run traces
  the tunnel spine; the corridor IS the utility chase.
- **Alcove rhythm**: a 1-2 tile pocket or a 3x3-ish side room roughly every 6-10
  tiles of corridor. Pockets hold: crate spawner, canister
  (`/obj/machinery/portable_atmospherics/canister/oxygen` etc.), closet, or a
  grille spawner. Side rooms hold theme content.
- **Dead-ends are loot punctuation**: `structure/grille` spawners, girder+barricade
  stacks, `/obj/structure/closet/emcloset/anchored` +
  `/obj/structure/sign/warning/vacuum/external/directional/west` before external
  airlocks (`/obj/machinery/door/airlock/external` with `cyclelink_helper` /
  `cyclelink_helper_multi`).
- **Theme rooms** (~1 per 300-400 tiles of maint, the memorable set-pieces):
  Meta's abandoned bar (wood floor, `/obj/structure/table/wood/poker`,
  `/obj/machinery/vending/boozeomat`, bar stools, booze + deck spawners, contraband
  posters, `/obj/machinery/door/airlock/wood`); Delta's gambling den
  (`carpet/black`, tables with deck/dice/cigarette_pack/snack spawners,
  `/obj/machinery/light/floor`). Meta also embeds free-range pets:
  `/mob/living/basic/pet/dog/corgi`, `/mob/living/basic/goose/vomit`,
  `/mob/living/basic/slime` (Delta).
- **Gag placements**: cardborg stash — `/obj/item/clothing/suit/costume/cardborg` +
  `/obj/item/clothing/head/costume/cardborg` + `clothing/twentyfive_percent_cyborg_mask`
  spawner on one plating tile; blood freezer crates
  (`/obj/structure/closet/crate/freezer/blood`, `freezer/surplus_limbs`); a
  `closet/crate/necropolis` sleeper surprise. ~1 gag per region.

## How maint borders departments (door grammar)

- **Maint-to-maint / maint-to-hall doors**: `/obj/machinery/door/airlock/maintenance`
  (Meta) or `/obj/machinery/door/airlock/maintenance_hatch` (Delta) + firelock-free.
  Standard helper stack: `mapping_helpers/airlock/unres` (opens free from the tunnel
  side) + an `access/any/.../maintenance` helper.
- **Dept back doors** use `any`-access maint helpers:
  `/obj/effect/mapping_helpers/airlock/access/any/medical/maintenance`,
  `any/service/maintenance`, `any/science/maintenance`,
  `any/engineering/maintenance/departmental` — any ID of that dept opens it. Doors
  INTO a specific room inside the dept use `access/all/...` (e.g.
  `all/medical/surgery`, `all/science/robotics`).
- **Dereliction on doors**: `/obj/effect/mapping_helpers/airlock/abandoned`
  (10 across crops) marks dead-zone doors — pair with `unres`.
- **Delta stripes the thresholds**: two `/obj/effect/turf_decal/stripes/line`
  (opposing dirs) on every maintenance_hatch tile. Meta leaves hatch tiles bare
  plating. Either is authentic; pick one per map.
- **Firelocks live at the department side, not in the tunnel**:
  `/obj/machinery/door/firedoor` counts inside maint areas are 0 in all three crops —
  every firedoor sits on the dept-threshold tile. Delta uses
  `/obj/machinery/door/firedoor/border_only` on open dept boundaries.
- One `/obj/effect/spawner/random/structure/barricade` ON a hatch tile = a possibly
  blocked route (authored unreliability).

## Furniture wrecks

- **Racks over tables for loot**: `/obj/structure/rack` (27 total) each carrying
  2-4 loose tools + a `maintenance` spawner. Tables are for theme rooms
  (`table/wood`, `table/wood/poker`, bare `/obj/structure/table` in dens).
- **Closets**: bare `/obj/structure/closet` with 1-2 literal items
  (`/obj/item/stack/sheet/iron`, `stack/sheet/glass`) OR the
  `structure/closet_maintenance` spawner; `/obj/structure/closet/cabinet` as booze
  stash. Literal `/obj/structure/closet/crate/*` variants appear only as flavor
  (cardboard, bin, decorations, freezer) — generic loot crates are always the
  `structure/crate` / `closet_empty/crate` / `crate_loot` spawners instead.
- Wrecked-tech scatter: `/obj/structure/frame/machine`, `/obj/structure/frame/computer`,
  `/obj/structure/girder` (literal, 6), plus `/obj/machinery/space_heater/improvised_chem_heater`.

## Density feel vs departments

Maint sits at the *bottom* of the human band, not below it: 2.15–3.02 objects/floor
tile (dept median ~2.9) — but a much larger share is infrastructure (cable/pipe/
disposals) and spawners. What actually drops: lights (½–¼ of dept rate), decals
(Meta style), wall gear (→ ~0). What rises: spawner share, damage helpers, dirt
(Delta style), contraband posters. Sparse ≠ empty: every 5-ish tiles still has
SOMETHING (spawner, girder, dirt, poster, broken floor).

## Minimum viable maint tunnel — per 10 floor tiles

1. **Turf**: plating; run cable + `manifold4w/supply/hidden/layer4` down the spine
   of every corridor tile. NO scrubbers pipe, no vents, no camera/airalarm/APC kit.
2. **2 spawners**, drawn as: 1× `maintenance` family (on a rack or stacked into a
   `closet_maintenance`), 1× rotating from {`trash/garbage` mid-corridor,
   `structure/grille` at a dead-end, `structure/crate` in an alcove,
   `structure/steam_vent` on the pipe run, `engineering/tank` in a corner}.
3. **1-2 `cleanable/dirt`** (plating style) — or 5-6 if using finished iron floors;
   every ~30 tiles add one `blood/old` or `blood/oil` at a readable scene.
4. **1 damage helper**: `mapping_helpers/broken_floor` (or `burnt_floor` near
   anything scorched); cobweb in one corner per room.
5. **0.2-0.3 lights**: one `light/small/directional/*` per ~8-10 corridor tiles at
   most, swapping every third for `dim` or a `light_construct` frame.
6. **1 alcove or junction** per 8-10 corridor tiles; corridor width 1, junctions 2.
7. **0.5 contraband posters** (`sign/poster/contraband/random/directional/*`).
8. Per REGION, not per 10: one theme room (bar/den/stash), one gag, 2+
   `generic_maintenance_landmark`, 2+ `event_spawn`, dept back doors =
   `maintenance`/`maintenance_hatch` + `unres` + `access/any/<dept>/maintenance`,
   firelocks on the department side only.

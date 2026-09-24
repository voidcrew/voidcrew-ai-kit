# Decoration palette for DMM maps

Verified typepaths for making maps feel lived-in. Everything here was grepped against
this codebase; for variants not listed, grep before use (paths drift upstream).

## Random spawners — the main variety tool

`code/game/objects/effects/spawners/random/` — one file per category. Each spawner
rolls its loot at init, so repeated use doesn't look copy-pasted. Render as markers or
nothing in minimaps; verify in source.

**Trash & grime** (`trash.dm`) — scatter 1 per 4–8 floor tiles in abandoned areas:
- `/obj/effect/spawner/random/trash/garbage` — general refuse
- `/obj/effect/spawner/random/trash/grime` — stains/dirt
- `/obj/effect/spawner/random/trash/mess` — bigger mess
- `/obj/effect/spawner/random/trash/cigbutt`, `.../food_packaging`, `.../crushed_can`
- `/obj/effect/spawner/random/trash/graffiti` — wall-adjacent flavor
- `/obj/effect/spawner/random/trash/hobo_squat` — squatter nest flavor

**Maintenance loot** (`maintenance.dm`) — the classic "explorable reward" filler:
- `/obj/effect/spawner/random/maintenance` (1 item), `/two` … `/eight` (more items)
- `/no_decals` variants skip the dirt decal it normally adds

**Structures** (`structure.dm`) — ruined-furniture variety:
- `/obj/effect/spawner/random/structure/crate_abandoned` — maybe-empty crate
- `/obj/effect/spawner/random/structure/crate_loot`, `.../closet_empty/crate/with_loot`
- `/obj/effect/spawner/random/structure/closet_maintenance`, `.../closet_private`
- `/obj/effect/spawner/random/structure/chair_flipped`, `.../chair_comfy`, `.../chair_maintenance`
- `/obj/effect/spawner/random/structure/table_or_rack`, `.../girder`, `.../grille`, `.../barricade`
- `/obj/effect/spawner/random/structure/steam_vent` — ambience

**Items by theme**: `entertainment.dm` (`.../arcade`, `.../musical_instrument`,
`.../money_small`, `.../plushie`, `.../deck`), `food_or_drink.dm` (`.../booze`,
`.../snack`, `.../dinner`, `.../pizzaparty`, `.../condiment`, `.../cups`),
`contraband.dm` (`.../narcotics`, `.../cannabis`, `.../grenades` — these are real
loot, place deliberately), plus `armory.dm`, `clothing.dm`, `bedsheet.dm`,
`medical.dm`, `engineering.dm`, `techstorage.dm`, `vending.dm`.

## Turf decals (`/obj/effect/turf_decal/...`)

Flat paint on the turf, zero runtime cost, render correctly in minimaps:
- **Tile coloring**: `/obj/effect/turf_decal/tile/<color>` with `/half`, `/contrasted`
  variants (e.g. `tile/yellow/half/contrasted{dir = 4}` — seen in phonebooth ruin).
- **Trimlines**: `/obj/effect/turf_decal/trimline/<color>/line` (+`corner`, `end`,
  variants), directional — borders walkways and pads (ice safehouse uses
  `trimline/dark_blue/line`).
- **Siding**: `/obj/effect/turf_decal/siding/wood` (+`/corner`, `/end`) — clean floor
  transitions, e.g. wood porch edge.
- **Weather edges**: `/obj/effect/turf_decal/weather/snow/corner`,
  `/obj/effect/turf_decal/weather/dirt` — encroaching outdoor material on interior
  floors; dirs blend interiors into the planet. Heavily used in the ice safehouse.
- **Markings**: `caution`, `arrows`, `box`, `loading_area`, `delivery`, `bot`,
  `plaque`, `recharge` (all `/obj/effect/turf_decal/...`).
- **Sand**: `/obj/effect/turf_decal/sand`, `/lunar_sand`.

## Cleanable decals (`/obj/effect/decal/cleanable/...`)

- `dirt`, `dirt/dust` — default grime; on nearly every tile of an abandoned interior
- `ash`, `generic`, `glass` (broken-window aftermath)
- `cobweb` (NW corner) and `cobweb/cobweb2` (NE corner) — abandoned corners
- `blood/old` — dried blood; pair with `/obj/effect/decal/remains/human`

## Damage helpers

- `/obj/effect/mapping_helpers/broken_floor` — breaks the turf it's on at init
- `/obj/effect/mapping_helpers/burnt_floor` — burns it
  Both render invisible in minimaps; prefer these over hand-setting `icon_state`
  (though existing maps also do `icon_state = "wood-broken7"`, `"platingdmg2"`).

## Composition rules of thumb

- Pixel-offset small items on tables (`pixel_x`/`pixel_y` in ±2–14 range) instead of
  centering everything; stack 2–3 items per table tile max.
- Lighting sells mood: `/obj/machinery/light/small/directional/*` sparsely (powered
  areas), `/obj/item/flashlight/lantern` or glowstick spawners for unpowered.
- Break the rectangle: notch corners, vary wall lines, let the planet intrude (a lava
  finger, dust drifts with `weather` decals, a collapsed wall section as floor +
  girder spawner + rubble decals).
- One landmark per room (a statue spawner, a big machine, remains + story decals) and
  grime everywhere else, not uniform clutter.

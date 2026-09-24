# Theming palettes — pre-built material/light/clutter registers

A theme is a *consistent register*: floor + wall + light color + clutter family all
agreeing. Pick (or riff on) one palette in the concept brief, then let every tile
choice answer to it. All typepaths verified in voidcrew 2026-07; light fixtures use
the `/directional/<dir>` mapping subtypes (e.g. `/obj/machinery/light/warm/directional/north`).

Universal knobs that re-skin ANY palette:
- **Dereliction overlay**: dirt decals on ~1/3 of tiles, `light/broken` or `dim`
  variants, `wall/rust` turfs, `mapping_helpers/broken_floor|burnt_floor`,
  `apc/worn_out`. Furnish fully FIRST, then decay.
- **Habitation overlay**: lit bonfire/fireplace, food/drink sets on tables,
  ghost-role spawner, personal clutter.

## 1. Derelict lab (abandoned science, "something escaped")
- Floor `/turf/open/floor/iron/white` + `plating` breaches; walls `/turf/closed/wall`
  + `wall/rust` runs. Accents: `turf_decal/trimline/purple/filled/line`.
- Light: `light/cold/directional/*` (working wings) vs `light/small/broken` + one
  `light/blacklight` anomaly room. Cold = clinical, blacklight = wrongness.
- Clutter: broken beakers (`/obj/item/broken_bottle`), `/obj/effect/decal/cleanable/glass`,
  paper stacks, `/obj/machinery/computer` frames, specimen jars.
- Signature: intact experiment at the center (the loot), corpse-scene kit in the
  observation room. Story: research notes as fluff paper trail.

## 2. Frontier saloon / trading post (wasteland western)
- Floor `/turf/open/floor/wood` + `wood/parquet` stage; walls `/turf/closed/wall/mineral/wood`.
  Terrain apron: worn-trail dust, fences with cut segments.
- Light: `light/warm/directional/*` interior, `/obj/item/flashlight/lantern` on
  tables, `/obj/structure/bonfire` outside, `marker_beacon/burgundy` at the gate.
- Clutter: bottles + rag on the bar, `spawner/random/food_or_drink/booze`, poker
  table set (cards pixel-nudged), `/obj/structure/statue/bone/skull` trophies.
- Signature: service-counter kit as the bar, caged shop shelving, faction guard mob.

## 3. Cult shrine (occult, red/black)
- Floor `/turf/open/floor/engine/cult`; walls `/turf/closed/wall/mineral/cult`.
  Transition ring: normal floor going `plating/rust` as you approach.
- Light: NO fixtures near the altar — `/obj/structure/destructible/cult/pylon`
  (diegetic red glow) + `light/red/dim/directional/*` in antechambers. Candles:
  `/obj/item/flashlight/flare/candle/infinite` clusters, pixel-nudged.
- Clutter: remains + rubble decals, `/obj/effect/decal/cleanable/blood/old` runes-adjacent.
- Signature: symmetric altar room, loot ON the altar with its guardian; approach
  corridor gets darker (fixture spacing 6 → 8 → none).

## 4. Corporate showroom / luxury suite
- Floor `/turf/open/floor/carpet/royalblue` + `iron/dark` walkways, `wood/parquet`
  entry; walls normal + `/obj/structure/sign/poster/official/random`.
- Light: `light/directional/*` + `light/floor` accent columns; even, bright, no gaps
  (wealth = maintained lighting).
- Clutter: displaycases, potted `kirbyplants` in rows, filing cabinets, fax machine,
  cigar + whiskey table set. Decals: `turf_decal/fourcorners` dark-tile formality.
- Signature: one-tile reception (service-counter kit reskinned in wood), boss office
  behind command airlock with the safe/loot.

## 5. Retro arcade / eighties strip
- Floor `/turf/open/floor/eighties` (+ `/turf/open/floor/light` dancefloor pool);
  checker `iron/dark` + `iron/white` diner corner.
- Light: `light/blacklight/directional/*` over the dancefloor, neon-ish `light/floor`
  under tables, `/obj/machinery/jukebox` as diegetic centerpiece.
- Clutter: arcade cabinets (`/obj/machinery/computer/arcade`), vending row, trash
  items pixel-nudged (`/obj/item/trash/*`), contraband posters.
- Signature: the eighties floor IS the theme — use it in one bold room, not everywhere.

## 6. Reclaimed greenhouse (nature ate the structure)
- Floor `/turf/open/floor/grass` bleeding through `plating` (alternate per-tile at
  the boundary); walls part `wall/rust`, part `/turf/open/floor/glass` skylights.
- Light: `/obj/structure/glowshroom` colonies + one surviving `light/small` — mostly
  diegetic. Dark corners are fine here; that's the mood.
- Clutter: `/obj/structure/flora/bush/*` inside, vines, hydro trays gone feral,
  `/obj/effect/decal/cleanable/rubble`.
- Signature: intact seed/plant loot at the deepest overgrown point with a plant or
  mob guardian (seed-vault exemplar grammar).

## 7. Industrial forge / engine hell
- Floor `/turf/open/floor/plating` + `iron/dark` + `/turf/open/floor/fakebasalt`
  glow cracks; reinforced walls, hazard `stripes/line` everywhere machines meet path.
- Light: `light/warm` + open flames (`bonfire`), `light/red/directional/*` warning
  zones. Heat = warm/red palette throughout.
- Clutter: welder fuel tank, pipes/rods stacks, `/obj/machinery/space_heater`,
  wrench/meter sets, girders mid-construction.
- Signature: the machine (SM-chamber-style concentric containment) as the visual
  and loot center.

## 8. Cozy lodge (domestic warmth — or its horror inversion)
- Floor `/turf/open/floor/wood` + `carpet/red` rugs *as area rugs, not wall-to-wall*;
  wood walls; fireplace focus.
- Light: `light/warm/directional/*` + fireplace + table lanterns; small/dim in
  bedrooms. Never cold variants.
- Clutter: full domestic recipe — dresser, bed + pillow, coat rack, kitchen set,
  bookshelf, board-game table w/ pixel-nudged pieces.
- Signature: furnish for a family that lives there, THEN (optionally) run the
  massacre overlay — see `exemplars/ruin-ice-lodge.png` for the master version.

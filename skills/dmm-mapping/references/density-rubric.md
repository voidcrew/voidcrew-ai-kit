# Density rubric — what "finished" looks like, numerically

Measured from all 16 MetaStation department regions, plus (2026-07) shuttles, ruins,
maint, and Delta/IceBox crops — see "Small maps band" below for non-station categories.
Metrics are per *floor* tile (walls excluded); "per 10" = per 10 floor tiles.

## Targets (the human band — every Meta department falls inside it)

| metric                    | human band  | median-ish | our generated outpost (BAD) |
|---------------------------|-------------|------------|------------------------------|
| objects / floor tile      | 2.1 – 3.7   | ~2.9       | 0.18                         |
| decals per 10             | 1.9 – 10    | ~5         | 0.0                          |
| lights per 10             | 0.35 – 0.8  | ~0.6       | 0.36                         |
| clutter items per 10      | 1.3 – 4.3   | ~3.2       | 0.13                         |
| signage/wall gear per 10  | 0.6 – 1.8   | ~1.4       | 0.0                          |
| pixel-nudged atoms per 10 | 0.3 – 1.6   | ~0.9       | 0.0                          |

Per-department extremes worth knowing: hydroponics is the densest (3.68 obj/tile,
10 decals/10 — plumbing + trays + siding); recreation/atmos/library are the sparsest
legitimate rooms (1.5–2.2 obj/tile — big open floors are OK *when the walls and edges
are still dressed*: even sparse rooms keep signage ≥0.6 and decals ≥1.9).

Reading of the numbers:

- **Station-grade interior** (inhabited ship/outpost): aim ≥2 objects per floor tile
  and ≥4 decals per 10 tiles. Roughly a third of object count is invisible
  infrastructure (cable, pipes, disposals) — on maps without infrastructure, aim
  ≥1.3 visible objects/tile instead.
- **Decals are the single biggest tell.** Zero decals = instantly reads as generated.
  See the study-meta-* docs for the actual grammar (trimline rings, siding seals,
  half-contrasted under wall furniture, fourcorners under doors, dirt on staff paths).
- **Ruins/derelicts are NOT sparse** — the ported saloon ruin (a wreck) still measures
  1.39 obj/tile and 4.3 decals/10. Dereliction is *added* mess (dirt, old blood,
  shards, knocked-over `/obj/item/chair` variants) on top of a full furniture recipe.
- **Signage rhythm**: ~1.4 wall-mounted functional items (intercom, airalarm,
  firealarm, camera, sign, newscaster) per 10 floor tiles; no bare wall run >4 tiles.
- **Pixel nudges** (`pixel_x`/`pixel_y` on table items) are cheap life: ~1 per 10 tiles.
- **Lights** ~0.6/10 (one per ~16 floor tiles; every 4-5 corridor tiles). Lamp *type*
  encodes mood: floor lamps = lounge, wall tubes = work, `light/small` = closet/grim.

## Small maps band (shuttles, ruins, maint — measured 2026-07)

Small maps do NOT share the station band. Measured across 9 tg shuttles, 13 tg ruins,
8 voidcrew wasteland ruins, 3 maint crops, and 7 Delta/IceBox department crops:

| category                        | obj/tile   | decals/10 | clutter/10 | lights/10  | nudges/10 |
|---------------------------------|------------|-----------|------------|------------|-----------|
| crewed small ship (whiteship, pirate) | 3.4 – 4.2 | 10.6 – 16.7 | 3.5 – 4.7 | 1.35 – 1.56 | 3.0 – 3.2 |
| utility shuttle (emergency/cargo/mining/arrival) | 0.9 – 2.0 | 0 – 15 | 0 – 3.2 | 0.3 – 0.7 | 0 – 1.2 |
| tg space ruin                   | 0.5 – 2.0  | 2.0 – 6.6 | 1.0 – 3.3  | 0 – 0.65   | 0 – 1.2   |
| planetary ruin (lava/ice/wasteland) | 0.4 – 1.7 | 0.3 – 6.6 | 0.8 – 5.7 | 0 – 0.7   | 0 – 4.5   |
| maintenance tunnels             | 2.3 – 3.2  | 3.2 – 13.1 | 3.5 – 4.4 | 0.27 – 0.67 | 0.6 – 1.2 |

Readings:

- **Crewed ships are DENSER than station departments.** A ship that people live on
  (whiteship 4.19 obj/tile, pirate 3.40) packs full infrastructure + full furnishing
  into a small hull, and pixel-nudge density triples (3+/10 vs station ~0.9). This is
  the band voidcrew player ships should hit.
- **Utility shuttles are legitimately sparse** because they have NO infrastructure —
  no cable, no pipe network, unpowered wall vendors. Don't port the station
  "trio under everything" rule to short-hop shuttles. emergency_box = 1.02 obj/tile
  and still reads human via seating rows, wall gear, and cockpit kit.
- **Ruins run 0.4–2.0 obj/tile** — sparser than the old "ruins are not sparse" note
  suggested, BUT planetary numbers are diluted by terrain apron tiles counted as
  floor. Structure interiors alone track the saloon reference (~1.4 obj/tile,
  4+ decals/10). Ruin decals are *cleanables* (dirt/blood/ash/glass), not turf trim;
  unpowered ruins measure 0 lights and rely on `/lit` turf variants + diegetic light.
- **Maint measures as dense as departments** (infrastructure-heavy stacks + spawner
  clutter at 3.5–4.4/10) but with dimmer, sparser lighting (~0.3–0.5/10).
- **Cross-station check**: Delta hallway/medbay/virology and IceBox engineering/medbay
  crops all fall inside the Meta station band (1.9–3.8 obj/tile, 4.2–11.5 decals/10)
  — the station band generalizes; use it for any inhabited station-grade interior.
- Caveat: maps under ~20 floor tiles (escape pods, modular stubs like
  emergency_scrapheap) produce meaningless ratios — eyeball those instead.

## Measuring

Density scanner (bbox/crop/stats over any .dmm using the repo's mapmerge2):
`scripts/map_stats.py` in this skill. Run `stats <map.dmm> [x1,y1 x2,y2]` after
building a map and compare against the band before calling it done.

Companion pattern docs (distilled from the same regions): `study-meta-*.md` per
department, plus `decoration-palette.md`.

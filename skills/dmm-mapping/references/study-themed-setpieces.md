# Study: tg themed set-pieces (virtual domains, lazy templates, away missions) — 2026-07

The most *authored* maps in the codebase are not stations — they're the small themed
one-offs: `_maps/virtual_domains/*` (bitrunning arenas, README in-dir),
`_maps/templates/lazy_templates/*` (wizard den, nukie base), `_maps/RandomZLevels/*`
(away missions). Mine these for creativity: each commits to ONE theme completely.

## Wizard den (`lazy_templates/wizard_den.dmm`) — the themed-interior masterclass

341 floor tiles, obj/tile 1.00, pixel-nudged 2.14/10 (highest measured anywhere).
- **Mandala plan**: fully symmetric radial layout around a central GRASS courtyard
  (indoor garden with flowers + training dummy), entrance over a LAVA moat with
  catwalk bridges — silhouette drama first, rooms second.
- **Register**: `floor/engine/cult` everywhere + `carpet/red/purple` private rooms +
  checkerboard kitchen + `plastic` bathroom. Cherry-blossom trees INSIDE, bookshelf
  runs as walls. Personality rooms: museum (statue rows on grey tile with hazard
  stripe), rune room, potion lab.
- Density is furniture + clutter (2.93/10) + heavy pixel scatter, NOT infrastructure
  (0.18 signage/10 — no APCs, magic doesn't pay power bills). Confirms rule 11.

## Vaporwave (`virtual_domains/vaporwave.dmm`) — one bold statement

151 tiles total. A single pink-checker `floor/iron/vaporwave` room framed by
`holofloor/beach` strips + palms + venus statues, embedded in bare asteroid; the
approach is a sandstone stair plaza. Nothing else. Lesson: a tiny map with ONE
committed aesthetic (unique turf + 3 signature objects + symmetric approach) reads
stronger than a large generic one. Decals 2.32/10 all `turf_decal/sand` — the theme
decal, not the station grammar.

## Virtual domains generally

Combat arenas run sparse interiors on purpose (pirates 0.44 obj/tile, lights 0.03 —
outdoor daylight turfs) but spend their budget on *stage dressing*: pirates uses
1.58 decals/10 (sand/siding) and 0.96 pixel-nudges (loot piles). `beach_bar` (859
tiles) is a resort diorama: holofloor beach + bar counter kit + hut cluster.
`baseturf_helper/virtual_domain` appears in all — domain-specific plumbing, don't
copy into ruins. Safehouse/exit grammar is domain-specific too.

## Nukie base (`lazy_templates/nukie_base.dmm`) — utilitarian ≠ sloppy

5270 floor tiles but 0.46 obj/tile — a *functional military base*: hangar void
space drags the average down, but rooms follow full station grammar (trio, APCs,
armory racks with spawners). Lesson: faction bases sell theme through uniform
red/dark palette + hazard signage + gear rooms, not clutter density.

## Away missions (`_maps/RandomZLevels/`)

Whole z-levels (SnowCabin: 18k floor tiles, 47k walls — mostly terrain). Structure:
a handful of dense built pockets (cabin, outpost) connected by long dressed-terrain
travel with nav landmarks (trails, marker beacons, bridges). Density lives in the
pockets (cabin interior hits domestic-lodge numbers); the terrain between is the
pacing. Good source for planet-surface content: `SnowCabin`, `moonoutpost19`,
`caves`, `museum`.

## Tramstation (one-line orientation)

Linear multi-z spine: three z-levels stacked, departments strung along the tram
line (~1200 tram/lift atoms) instead of a ring — the counter-example to Meta/Delta
loop plans when you need a "corridor world" layout.

## Where to mine next (unstudied)

- Other forks worth cloning for study: BLACKSTONE (medieval, organic non-boxy plans),
  Nebula, Monkestation; Shiptest (closest cousin for outpost/ship content).
- tg: `_maps/RandomRuins/` themes not yet covered (crashedclownship, oldstation),
  holodeck templates (`_maps/templates/holodeck_*`), mafia minigame maps.

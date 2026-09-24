# Study: lighting grammar (MetaStation departments + tg ruins, surveyed 2026-07)

Lighting is invisible in dmm-tools renders (fullbright) — verify with
`map_stats.py lightmap`. This doc is distilled from fixture counts across the 16
exemplar department crops and every SpaceRuins/IceRuins/LavaRuins dmm.

## The fixture vocabulary (all use `/directional/<dir>` mapping subtypes)

| fixture | range | color | reads as |
|---|---|---|---|
| `light` (tube) | 8 | near-white `#f3fffa` | work, halls, public |
| `light/small` | 4 | tungsten `#FFD6AA` | closet, cell, bedroom, intimate/grim |
| `light/warm` | 8 | `#fae5c1` | domestic, hospitality, lodge |
| `light/cold` | 8 | faint blue `#DEEFFF` | medical, server, containment, morgue |
| `light/dim` | 8 @ 0.6 | `#FFDDCC` | "abandoned yesterday", maint |
| `light/red` / `red/dim` | 8/4 | vivid red | alarm zones, armory, cult antechambers |
| `light/blacklight` | 8 | `#A700FF` | anomaly, dancefloor, wrongness |
| `light/floor` | 8 | near-white | lounge accent, under-table, walkway columns |
| `light/broken`, `/built` | 0 | — | dereliction punctuation (unlit but visible) |

Diegetic sources (ruins lean on these instead of fixtures): `flashlight/lantern`
on tables (24 uses in ice/lava), `glowshroom/single`, `marker_beacon/<color>`
(runway/gate dots), `bonfire/prelit`, `fireplace`. `light_color` var overrides are
RARE in human maps (~8 total across all ruins) — pick the right subtype instead.

## Rules

1. **Station interiors are two-fixture systems**: tubes on work floors + smalls in
   side rooms. Meta uses plain `light` + `light/small` almost exclusively —
   department mood comes from floor/decal color, NOT colored light. Exceptions are
   deliberate: xenobio/virology use `light/cold`, one `light/dim` in hydroponics'
   backroom, `small/dim` + `small/broken` only in maint and warehouse corners.
2. **Ratio runs ~2 smalls per tube** in dense departments (brig 25:16, dorms 14:5,
   chapel 14:3): every cabin/cell/stall gets its own small; tubes only on shared
   floors. Sparse-light rooms read as unfinished — the lightmap should show wall-to-
   wall coverage on stations, with lum >= 0.5 nearly everywhere indoors.
3. **Hall rhythm**: tubes every 4-6 tiles along corridors, alternating walls;
   `light_switch` by the door of nearly every room (counts track room count, not
   tile count).
4. **Ruins invert the register**: `light/small` dominates (364 vs 158 tubes in
   SpaceRuins), and ~1 in 4 fixtures is `broken`/`dim`/`built` — human mappers mix
   working and dead fixtures in the SAME room (2 working + 1 broken is the classic
   trio). IceRuins lead with `light/warm` (56) — cold-planet interiors sell shelter
   by warm light against blue-white terrain.
5. **Color = one-room statements**: blacklight for the single anomaly/party room,
   red/dim for a threat corridor, cold for one clinical wing. Never theme a whole
   map in one accent color; the contrast IS the message.
6. **Mood gradient by spacing**: to make an approach scarier, stretch fixture
   spacing 4 → 6 → 8 → none and let darkness finish the corridor (pair with dirt/
   rust escalation). The lightmap's "dark%" is not a defect score in ruins — check
   that dark zones are WHERE YOU MEANT them (outdoors, breach wings, the horror
   room) and lit pools land on set-pieces and loot.
7. **Lounge/domestic light comes from below eye-line**: `light/floor`, lanterns
   and lamps ON tables, fireplaces — wall tubes off. (Bar: 1 floor + smalls; diner:
   all `light/dim`; lodge: fireplace + warm.)
8. **Powered vs unpowered**: fixtures need a powered area (`/area/ruin/powered` or
   APC). In no-power ruins use `/lit` turf variants for ambient outdoor light plus
   diegetic sources indoors — a fixture in an unpowered area is dead weight.

## Checklist when finishing a map

- Run `lightmap`; read the PNG. Station/ship: no unintended dark pockets. Ruin:
  darkness placed deliberately, set-pieces lit.
- Smalls in every private/small room; tubes never inside 3x3 closets.
- At least one broken/dim fixture per derelict room; none in maintained areas.
- One accent-color statement room max per small map.
- Light switches by doors in crew spaces.

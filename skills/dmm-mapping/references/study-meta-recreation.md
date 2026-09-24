# Study: MetaStation fitness + recreation area (meta_recreation.dmm, 28x16)

Human-made reference for gym / rec-room / holodeck design. All typepaths verified against source.
Layout: gym (west, white floors) -> rec room with central sparring ring (center, iron + dark trim)
-> holodeck (large black `floor/engine` void, east) -> holodeck control closet (far SE), maint fringe.

## 1. Floor language: leisure vs work

Three distinct floor "registers" — the room reads at a glance from flooring alone:

- **Rec room field**: `/turf/open/floor/iron` + `/obj/effect/turf_decal/tile/neutral` (dir 1/4/8 or
  no dir) as quarter-tile edging, `.../tile/neutral/fourcorners` on full-accent tiles. Neutral gray =
  casual public space.
- **Rec room service band**: perimeter row of `/turf/open/floor/iron/dark` + `tile/neutral/fourcorners`
  hosting ALL vendors/closets/racks. Furniture lives on the dark band; the iron field stays walkable.
- **Gym**: white iron family + **dark_red** as the single activity accent color:
  - equipment rows: `/turf/open/floor/iron/white/textured_edge{dir=1}` under machines
  - punching bag tiles: `/turf/open/floor/iron/white/textured_large`
  - lane/track: `/turf/open/floor/iron/white/smooth_edge{dir=4}` and `/iron/white/smooth_half`
  - accents: `/obj/effect/turf_decal/trimline/dark_red/line` (dir varies), `trimline/dark_red`,
    `trimline/dark_red/mid_joiner`, `tile/dark_red/half/contrasted`, `/obj/effect/turf_decal/arrows/red{dir=4}`
- **Wet zone**: `/turf/open/floor/iron/freezer` (shower nook only).
- Maintenance behind = bare `/turf/open/floor/plating` + `mapping_helpers/broken_floor` — contrast sells it.

## 2. Gym recipe (area/station/commons/fitness)

Weight machine tile (exact stack, bottom-up):
```
/obj/structure/weightmachine            (or /obj/structure/weightmachine/weightlifter)
/obj/effect/turf_decal/tile/dark_red/half/contrasted
/obj/effect/landmark/start/assistant    (or /landmark/start/hangover; optional)
/turf/open/floor/iron/white/textured_edge{dir = 1}
```
Two variants placed side by side in a row against the wall; one gets `/obj/machinery/light/directional/north`.

Punching bag tile:
```
/obj/structure/punching_bag
/obj/effect/turf_decal/trimline/dark_red
/turf/open/floor/iron/white/textured_large
```
One bag per tile, 2 in a short row; end tile carries `firealarm/directional/east` + camera.

Running-lane strip (reads as treadmill/track): column of tiles with
`/obj/structure/window/spawner/directional/west` (low divider) + `trimline/dark_red/line{dir=8}` +
`/obj/effect/turf_decal/arrows/red{dir=4}` on `iron/white/smooth_edge{dir=4}`. APC hides on one lane tile.

Hydration/towel corner:
- `/obj/structure/reagent_dispensers/water_cooler` on `iron/white/side{dir=8}` (+ airalarm on same tile)
- Table dressing: `/obj/structure/table` + `/obj/item/rag{pixel_y=14}` +
  `/obj/item/reagent_containers/cup/glass/waterbottle{pixel_x=7; pixel_y=2}` +
  `/obj/item/reagent_containers/cup/soda_cans/monkey_energy{pixel_x=-7; pixel_y=7}`

Entry: `/obj/machinery/door/airlock/public/glass{name="Fitness Room"}` + `/obj/machinery/door/firedoor`
on `iron/dark` + `tile/neutral/fourcorners` (door tile matches the dark band, not the white gym floor).

## 3. Shower nook (2 tiles + door)

- Stall: `/obj/machinery/door/window/left/directional/south{name="Shower"}` +
  `/obj/machinery/shower/directional/south` + `/obj/structure/curtain`, on `iron/freezer`.
- Vanity: `/obj/structure/sink/directional/east` + `/obj/structure/mirror/directional/west` +
  `/obj/machinery/light/small/directional/south` + privacy lock
  `/obj/machinery/button/door/directional/south{id="FitnessShower"; name="Lock Control"; normaldoorcontrol=1; specialfunctions=4}`.
- Door: `/obj/machinery/door/airlock{id_tag="FitnessShower"; name="Fitness Room Shower"}` on freezer tile.

## 4. Rec room + sparring ring (area/station/commons/fitness/recreation)

Sparring ring = 3x5-ish `iron/dark` island (tiles: `tile/neutral/fourcorners`) fenced by **window
spawners on the surrounding tiles' facing edges**: `/obj/structure/window/spawner/directional/north`
(south rim), `/directional/south` (north rim), `/directional/east`, `/directional/west`; corners stack two
(e.g. `directional/south` + `directional/east`). Entrances are windoor pairs on the west rim:
`/obj/machinery/door/window/right/directional/west{name="Fitness Ring"}` + `window/spawner/directional/north`
and `/door/window/left/directional/west{name="Fitness Ring"}` + `window/spawner/directional/south`.
Inside: a `landmark/start/hangover`, one `vent_pump/on/layer4` tile. Spectator chairs (`/obj/structure/chair`
dir 1/4/8) line the outside, sitting on `tile/neutral` edge decals, several with `landmark/start/assistant`.

Ring-side kit on the dark band:
- `/obj/structure/closet/boxinggloves`, `/obj/structure/closet/masks`, `/obj/structure/closet/athletic_mixed`
- Team racks: `/obj/structure/rack` + `/obj/item/clothing/under/color/red` + `/obj/item/clothing/ears/earmuffs`
  + `/obj/item/clothing/neck/tie/red` + `/obj/item/clothing/head/soft/red` (blue rack mirrors with /blue items)
- `/obj/structure/closet/lasertag/red` and `/obj/structure/closet/lasertag/blue`
- Ref table: `/obj/structure/table` + `/obj/item/clothing/under/costume/buttondown/slacks/service` +
  `/obj/item/clothing/mask/whistle`; first-aid table: table + `/obj/item/stack/medical/bruise_pack`

Games corner: `/obj/effect/spawner/random/entertainment/arcade` on dark fourcorners tile (used twice,
far apart — spawner gives variety). Training rig: `/obj/structure/training_machine` + `/obj/item/target`
on plain iron, flanked by tables each with `/obj/item/training_toolbox`. No dartboard/board-game tables here.

Amenity row (dark band, south wall): `/obj/effect/spawner/random/vending/colavend`,
`/obj/machinery/vending/coffee` + `/obj/item/radio/intercom/directional/south`,
`/obj/machinery/vending/cigarette` + `extinguisher_cabinet/directional/east`,
`/obj/machinery/disposal/bin` (+ `/obj/structure/disposalpipe/trunk{dir=8}` + `light_switch/directional/south`),
`/obj/item/kirbyplants/organic/plant14` softening a corner.

## 5. Holodeck pattern

- Deck: uniform `/turf/open/floor/engine{name="Holodeck Projector Floor"}`, `/area/station/holodeck/rec_center`.
  Two corner cameras `{c_tag="Holodeck - Fore/Aft"; name="holodeck camera"}`; a couple of bare
  `landmark/start/hangover` tiles; one `/obj/effect/landmark/firealarm_sanity` (large area exempt from fire alarm lint).
- Wall to rec room: run of `/obj/effect/spawner/structure/window` (plain glass — spectators watch), with TWO
  door tiles: `/obj/machinery/door/firedoor` + `/obj/machinery/door/airlock/public/glass{name="Holodeck Door"}`
  + `/obj/effect/mapping_helpers/airlock/cyclelink_helper_multi{cycle_id="holodeck"}` — cyclelinked so
  both doors never stand open into an active sim. Same pair repeats on the far wall.
- Control room (small, adjacent): `/obj/machinery/computer/holodeck{dir=4}` facing the deck,
  table + `/obj/item/paper/fluff/holodeck/disclaimer`, camera `{c_tag="Holodeck Control"}` + intercom +
  small light on one tile, own airalarm + vent. Just 4 floor tiles — control rooms can be tiny.

## 6. Wall gear & infrastructure census (rec area)

Every public room carries, tucked onto furniture tiles so no floor is wasted:
APC + cable (`power/apc/auto_name/directional/*` stacked on a closet or lane tile), one
`airalarm/directional/*`, one `firealarm/directional/*`, `light_switch/directional/*` beside each exit,
`extinguisher_cabinet/directional/*`, `/obj/machinery/vending/wallmed/directional/west` (near the ring —
thematic), `/obj/machinery/bluespace_vendor/directional/west`, `/obj/structure/sign/poster/official/random/directional/south`
x2, cameras with descriptive c_tags, `/obj/machinery/navbeacon{codes_txt="patrol;next_patrol=...";location="..."}`
on an open corridor tile, `/obj/machinery/holopad` dead center of the rec floor,
`/obj/effect/landmark/event_spawn` x2 on open tiles. Hidden pipe/cable trunks run under the tile/neutral
edge rows (manifold4w supply layer4 + scrubbers layer2 + `/obj/machinery/duct` sharing decal tiles).

## 7. Clutter that sells it

Pixel-offset table litter (rag/bottle/can trio), duplicated emergency oxygen tanks + masks with matching
offsets on maint tables, `landmark/start/hangover` + `/hangover/closet` scattered on ~10 tiles (party
aftermath spawns — very "rec area"), `spawner/random/maintenance` behind the walls, cobweb decals in maint
corners, escape-pod alcove off the rec room (`door/airlock/external{space_dir=1}` + `cyclelink_helper_multi`
+ `closet/emcloset` + `sign/warning/pods{pixel_y=30}` + `turf_decal/stripes/line` on plating).

## 8. Voidcrew takeaways

- Morale room formula: dark furniture band around an open iron field + one interactive centerpiece
  (ring/arcade/training rig) + drinks vendors + plant. Scales down to 5x5 on a ship.
- Use ONE accent color per activity zone (dark_red = exertion here); mix decal families
  (trimline + tile + arrows) in that color rather than adding more colors.
- Window-spawner fences + windoors make cheap "arena" sub-rooms without new areas.
- Holodeck = engine floor + named turf + cyclelinked glass doors; control console can live in a
  4-tile closet. Good template for an outpost VR lounge.
- Random spawners (`entertainment/arcade`, `vending/colavend`) give replay variety for free.

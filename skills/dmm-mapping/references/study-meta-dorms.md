# Study: MetaStation dorms block (dorms / restrooms / locker room / tool storage / garden)

28x31 region. Areas: `/area/station/commons/dorms`, `commons/toilet/restrooms`, `commons/locker`,
`commons/storage/tools`, `service/hydroponics/garden`, ringed by maintenance and corridor fragments.
All typepaths below verified from the source.

## 1. HERO: the personal dorm cabin kit (variety within a template)

Six cabins, every one a **3-wide x 2-deep interior** behind a bolted door. The template is rigid;
the *contents* rotate. This is the recipe for crew quarters that feel individually lived-in.

Fixed skeleton per cabin:
- Door: `/obj/machinery/door/airlock{id_tag = "Cabin6"; name = "Cabin 2"}` on the room's floor turf
  (wood even when interior is carpet — door tile matches corridor-side warmth). No firedoor on cabins.
- Bed tile: `/obj/structure/bed` + `/obj/effect/spawner/random/bedsheet` + `/obj/item/pillow/random`
  + interior bolt button on the same tile:
  `/obj/machinery/button/door/directional/west{id = "Cabin6"; name = "Cabin Bolt Control"; normaldoorcontrol = 1; specialfunctions = 4}`
  (dir faces the wall the bed touches; some cabins use `directional/east`).
- Closet tile: `/obj/effect/spawner/random/structure/closet_private` + one loose garment + usually
  `/obj/machinery/airalarm/directional/north` and `/obj/effect/landmark/start/hangover`.
- Third tile pair: one "personal touch" + one walkable tile carrying the vent.
- Ventilation: exactly ONE `vent_pump/on/layer4` and ONE `vent_scrubber/on/layer2` per cabin,
  dirs pointed into the room; `/obj/machinery/light/small/directional/*` on a walkable tile.

The variety axes (each cabin differs on 2-3 of these):
1. **Floor**: `/turf/open/floor/wood` vs `/turf/open/floor/carpet` — alternates cabin to cabin.
2. **Closet garment**: `/obj/item/clothing/under/suit/tan`, `suit/navy`, `suit/burgundy`,
   or `/obj/item/clothing/under/misc/assistantformal` — one line changes the "owner."
3. **Personal furniture**: `/obj/structure/dresser` + `/obj/machinery/newscaster/directional/north`
   (carpet cabins) vs `/obj/structure/table/wood` + newscaster + `/obj/effect/spawner/random/bureaucracy/paper`
   or `/obj/effect/spawner/random/entertainment/lighter`, vs bare `/obj/structure/chair/wood{dir = 1}`.
4. **Age/dirt**: `/obj/effect/decal/cleanable/cobweb` (or `cobweb/cobweb2`) on the bed tile of 2 cabins only.
5. Door id_tags are scrambled vs display names (Cabin 1 = id "Cabin7") — irrelevant to copy, but keep
   ids unique per door+button pair.

Ship translation: 6-tile cabins are enough. Keep skeleton constant, rotate floor material, one
garment, one accent object, and sparing cobwebs.

## 2. Bathroom / shower block (wet-floor grammar)

Whole area on `/turf/open/floor/iron/freezer` — the white tile IS the wet-room signal; no decals needed.
Entry: `/obj/machinery/door/firedoor` + `/obj/machinery/door/airlock{name = "Unisex Restrooms"}`.

- **Toilet stall** (1 tile + door): `/obj/structure/toilet{pixel_y = 8}` (back-wall mount; side-facing
  variant `toilet{dir = 4}`), `/obj/machinery/light/small/directional/west`,
  `/obj/machinery/newscaster/directional/south` (reading material!), lock button on toilet tile:
  `/obj/machinery/button/door/directional/west{id = "Toilet2"; name = "Lock Control"; normaldoorcontrol = 1; specialfunctions = 4}`,
  plus flavor `/obj/effect/spawner/random/trash/graffiti{pixel_x = -32; spawn_loot_chance = 50}`
  (pixel offset pushes graffiti onto the stall wall). Door: plain airlock `{id_tag = "Toilet2"; name = "Unit 2"}`.
- **Urinal row**: `/obj/structure/urinal/directional/north` on open freezer tiles, 3 in a line.
- **Shower stalls**: `/obj/machinery/shower/directional/east` paired with
  `/obj/structure/mirror/directional/west` on the SAME tile facing opposite walls (biY/xUA pattern),
  behind `/obj/machinery/door/airlock{name = "Unisex Showers"}`.
- **Sink + mirror**: `/obj/structure/sink/directional/west` + `/obj/structure/mirror/directional/east`
  on one tile — sink hugs one wall, mirror renders on the facing wall.
- **Plumbing**: `/obj/machinery/duct` chained under every fixture tile (ducts are the water net;
  don't skip them), alongside the usual supply/scrubber manifolds.
- Center of room: `/obj/machinery/light/floor` + `/obj/effect/spawner/random/trash/soap{spawn_scatter_radius = 1}`.
- One stall repurposed: `/obj/machinery/recharge_station` inside "Unit B" — a cyborg "shower." Good gag/utility.

## 3. Locker room

Perimeter = fixture strip on **dark tile**: fixtures stand on `/turf/open/floor/iron/dark` with
`/obj/effect/turf_decal/tile/neutral/fourcorners`; the walkway is plain `/turf/open/floor/iron` with
one-sided `/obj/effect/turf_decal/tile/neutral{dir = X}` kissing the dark strip. That two-tone border
is the whole room's identity.

- Wardrobe wall: `/obj/structure/closet/wardrobe/grey` (also `/white`, `/black`, `/green`, `/mixed`,
  `/pjs`), each with `/obj/effect/landmark/start/hangover/closet`.
- Personal lockers: `/obj/structure/closet/secure_closet/personal` + loose
  `/obj/item/clothing/under/misc/assistantformal` + `suit/hooded/wintercoat` + `shoes/winterboots`.
- Vendors on the same dark strip: `/obj/machinery/vending/autodrobe`, `/obj/machinery/vending/clothing`.
- Center: tables with small personal props — `/obj/item/razor{pixel_y = 5}`,
  `/obj/item/clothing/head/soft/grey{pixel_x = -2; pixel_y = 3}`, `/obj/item/pai_card`,
  `/obj/effect/spawner/random/entertainment/dice` — plus stools
  (`/obj/structure/chair/stool/directional/south` etc.) and `/obj/machinery/light/floor` + `/obj/machinery/holopad`.
- Utility corner: `/obj/machinery/portable_atmospherics/pump` (and `/scrubber`) parked on
  `/obj/effect/turf_decal/delivery` over `/obj/machinery/atmospherics/components/unary/portables_connector/visible/layer4`
  (scrubber uses `/layer2`) — the "equipment parking space" idiom.
- Wayfinding: `/obj/structure/sign/map/meta/left{pixel_y = 32}` + `/right` pair mounted above lockers.

## 4. Communal garden

Nature pocket inside iron: `/turf/open/floor/grass` + `/turf/open/water/no_planet_atmos` (+`/deep`)
inside normal walls, viewed through `/obj/effect/spawner/structure/window/reinforced/tinted`.

- **Pond**: water turfs edged with `/obj/effect/turf_decal/siding/white{dir = 8}` (dir = corner/edge
  codes 4,5,6,9,10) placed ON the water; `/obj/structure/railing{dir = 4}` only along the `/deep` tiles.
  Fishing bank: wood table + `/obj/item/storage/toolbox/fishing` + 2x `/obj/item/fishing_rod`.
- **Animal pens**: fence with directional windows `/obj/structure/window/spawner/directional/south`
  (+`/west`) on grass, gate `/obj/machinery/door/window/right/directional/west{name = "Animal Pen A"}`;
  inhabitants `/mob/living/basic/chicken{name = "Featherbottom"; real_name = "Featherbottom"}` and
  `/mob/living/basic/cow`; `/obj/structure/water_source/puddle` as trough; scatter
  `/obj/structure/flora/bush/fullgrass`, `/flora/bush/flowers_yw`, `/flora/grass/jungle/b/style_random`, `/flora/rock/pile`.
- **Work edge** stays on iron: `/obj/machinery/hydroponics/constructable` each on
  `/obj/effect/turf_decal/bot`; tool bench on `/obj/effect/turf_decal/stripes/line{dir = 1}` with
  `/obj/item/cultivator`, `/hatchet`, `/plant_analyzer`, `/reagent_containers/cup/watering_can`;
  `/obj/machinery/seed_extractor`, `/obj/machinery/biogenerator`, `/obj/structure/sink/directional/east`.
- Green trim marks the transition: `/obj/effect/turf_decal/tile/green/half/contrasted{dir = 4}` +
  `/obj/effect/turf_decal/siding/wideplating_new{dir = 4}` + railing between walkway and grass.

## 5. Tool storage (yellow room)

Color-coding by decal, floor stays plain iron: `/obj/effect/turf_decal/tile/yellow/half/contrasted{dir = 1}`
along walls, `/tile/yellow/anticorner/contrasted{dir = 8}` at inside corners, threshold
`/tile/yellow/fourcorners` on the entry door tile (`/obj/machinery/door/airlock/public/glass{name = "Auxiliary Tool Storage"}` + firedoor).
Stock: `/obj/structure/rack` with `/obj/item/electronics/apc` + `/electronics/airlock` +
`/obj/effect/spawner/random/maintenance`; tables with `/obj/item/stack/sheet/iron/fifty`,
`/stack/sheet/glass/fifty`, `/stack/rods/fifty`, `/obj/item/storage/box/lights/mixed`, toolboxes;
`/obj/structure/closet/toolcloset`; `/obj/structure/reagent_dispensers/watertank` + `/fueltank` (each on
a decal-marked tile, intercom/firealarm above). Sub-room "Art Storage" behind
`/obj/machinery/door/airlock/public/glass` — `/obj/structure/easel` + `/obj/item/canvas/twentythree_twentythree` x2,
table of `/obj/item/canvas` x6 + `/obj/item/stack/pipe_cleaner_coil/random` x5 — hobby space nested in utility.

## 6. Soft vs work: how "domestic" is expressed

- **Floor is the register**: wood/carpet = private; `iron/freezer` = wet; `iron/dark`+fourcorners =
  fixture strip; plain iron + neutral edge decals = circulation; `iron/cafeteria` +
  `/obj/effect/turf_decal/tile/blue/opposingcorners{dir = 1}` = laundry alcove
  (2x `/obj/machinery/washing_machine` + a table stacked with formal clothes).
- **Light scale = intimacy**: cabins/stalls get `/obj/machinery/light/small/directional/*` only;
  corridors get full `/obj/machinery/light/directional/*`; social centers get `/obj/machinery/light/floor`.
  `/obj/machinery/light_switch/directional/*` inside small private rooms, next to the door.
- **Rec spillover**: dorm commons has tables with `/obj/effect/spawner/random/entertainment/deck`,
  `/dice`, `/obj/item/storage/crayons` + loose stools — play, not work.
- Soft areas still carry light dirt: `/obj/effect/decal/cleanable/dirt` sprinkled on locker/dorm
  walkways (~1 per 6-8 tiles), never in cabins except cobwebs.

## 7. Infrastructure checklist (per room, this map's baseline)

- Pipes under everything: `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4` +
  `.../scrubbers/hidden/layer2` following corridors; each enclosed room gets one `vent_pump/on/layer4`
  + one `vent_scrubber/on/layer2` (dir set toward room center).
- `/obj/structure/cable` runs with `/obj/machinery/power/apc/auto_name/directional/*` one per area.
- Disposals: `/obj/structure/disposalpipe/segment{dir}` trunk lines, `/obj/machinery/disposal/bin` +
  `/obj/structure/disposalpipe/trunk{dir}` per public room, `/obj/structure/disposalpipe/sorting/mail/flip{dir = 4}`
  + `/obj/effect/mapping_helpers/mail_sorting/service/dormitories` where mail branches.
- Wall gear rotation per room: airalarm, firealarm, `/obj/item/radio/intercom/directional/*`,
  `/obj/structure/extinguisher_cabinet/directional/*`, camera with `c_tag`, newscaster,
  `/obj/structure/sign/poster/official/random/directional/*` (contraband variant in maint).
- Landmarks: `/obj/effect/landmark/start/hangover` liberally in dorm/restroom tiles (late-join flavor
  spawns), `/hangover/closet` inside wardrobes, `/obj/effect/landmark/event_spawn` in open centers.
- Area-boundary doors always stack firedoor + airlock; maint doors add
  `/obj/effect/mapping_helpers/airlock/access/all/engineering/maintenance` + `/airlock/unres{dir}`.

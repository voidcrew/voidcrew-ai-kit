# Study: MetaStation service "mood rooms" (chapel, library, hydroponics, theater)

Source: MetaStation, tg-voidcrew. Four small human-made rooms with unusually strong identity —
exactly the register voidcrew ruins/outposts need. Each section: recipe + how the mood is built.
All typepaths verified against the TGM source.

---

## 1. Chapel + funeral parlor + chaplain office

### Floor palette (4 turfs, each a sub-mood)
- Nave: `/turf/open/floor/iron/chapel` — the signature patterned tile. Dir is varied
  (`dir = 1/4/8` per tile) so the pattern reads as laid stonework, not wallpaper.
- Center aisle: `/turf/open/floor/carpet` — a 1-wide carpet runner from door to altar.
- Altar platform + lobby: `/turf/open/floor/iron/dark`, dressed with
  `/obj/effect/turf_decal/tile/neutral/fourcorners` (formal dark-tile look).
- Chaplain office: `/turf/open/floor/iron/grimy` (worn, lived-in). Relic closet and garden:
  `/turf/open/floor/cult` (occult).

### Layout & anchor
- Altar at the head: `/obj/structure/altar/of_gods` + `/obj/item/book/bible` on iron/dark.
- Pews in symmetric ranks flanking the carpet aisle, all facing the altar:
  `/obj/structure/chair/pew/left`, `/obj/structure/chair/pew/right` (dir follows floor dir).
- Edges: `/obj/structure/chair/comfy/black{dir=4/8}` facing inward; wooden side tables
  (`/obj/structure/table/wood`) with `/obj/item/flashlight/lantern{pixel_y=7}`.
- `/obj/structure/bookcase{name = "Holy Bookcase"}` — renamed generic bookcase as prop.

### How the sacred mood is built
1. **Dark + warm, never bright.** Almost all lighting is `/obj/machinery/light/small/directional/*`;
   only two full `/obj/machinery/light/directional` on the nave flanks. Small lights = candlelit.
2. **Candles and flowers as the clutter language.** Wood tables stacked with
   `/obj/item/flashlight/flare/candle{pixel_x=12; pixel_y=4}`, `/obj/item/storage/fancy/candle_box{pixel_y=5}`,
   and 2–5x `/obj/item/food/grown/poppy` / `/obj/item/food/grown/harebell` with small pixel jitter
   (`pixel_x=-11..8, pixel_y=2..12`). Flowers repeat in every sub-room — the unifying motif.
3. **Symmetry.** Pew ranks mirror across the aisle; matching tables both sides of the door.
4. **Age.** `/obj/effect/decal/cleanable/cobweb` and `/cobweb/cobweb2` in wall corners.
5. **Ritual doors.** `/obj/machinery/door/morgue{name="Confession Booth"}` (and a second,
   `req_access = list("chapel_office")`, for the chaplain side — two 1-tile closets sharing a wall).
   Morgue doors are the "hushed/private" door type.

### Funeral parlor specifics
- Memorial tables: `/obj/structure/noticeboard/directional/north{name = "memorial board";
  desc = "A memorial wall for pinning mementos upon."}` above wood tables on carpet.
- Coffin storage nook on bare `/turf/open/floor/plating` (deliberately unfinished = mortuary back room):
  `/obj/structure/closet/crate/coffin` x3 behind `/obj/machinery/door/window/left/directional/east{
  name="Coffin Storage"; req_access=list("chapel_office")}` and `/obj/structure/window/spawner/directional/east`.
- Space burial: `/obj/machinery/mass_driver/chapelgun` + `/obj/machinery/door/poddoor/massdriver_chapel`
  + `/obj/machinery/computer/pod/old/mass_driver_controller/chapelgun{pixel_x=24}`.
- Crematorium (office backroom): `/obj/structure/bodycontainer/crematorium{id="crematoriumChapel"}`
  framed by `/obj/effect/turf_decal/trimline/dark_red/line|mid_joiner|end` (dir 4/8) on
  `/turf/open/floor/iron/dark/smooth_half{dir=8}`; `/obj/machinery/button/crematorium{pixel_x=-26}`.
  Morgue trays `/obj/structure/bodycontainer/morgue` get the same trimline treatment in neutral.
- Chapel garden: 1-tile nook, `/obj/machinery/hydroponics/soil{pixel_y=8}` + harebells on cult floor
  behind `/obj/machinery/door/morgue{name="Chapel Garden"}`.

### Relic closet (loot-room pattern)
`/turf/open/floor/cult` + `/obj/machinery/door/morgue{name="Relic Closet"; req_access=...}` +
one wood table holding themed loot with pixel offsets: `/obj/item/nullrod{pixel_x=4}`,
`/obj/item/reagent_containers/cup/glass/bottle/holywater`, `/obj/item/soulstone/anybody/chaplain`,
`/obj/item/organ/heart`, `/obj/item/book/granter/action/spell/smoke/lesser{name="mysterious old book of cloud-chasing"}`.

### Wall gear
APC/airalarm/firealarm/light_switch all `/directional/*`; `/obj/item/radio/intercom/chapel/directional/east`
(chapel-band intercom); shutters `/obj/machinery/door/poddoor/shutters/preopen{id="chapel_shutters_space"}`
over exterior windows with `/obj/machinery/button/door/directional/south{id=...; pixel_x=-6}` by the
comfy chair — the chaplain can close the room to space.

---

## 2. Library

### Floor palette
- Base: `/turf/open/floor/wood` everywhere.
- Reading lounge: large `/turf/open/floor/carpet` rectangle in the center (comfy chair + low tables live on it).
- Private study: `/turf/open/floor/engine/cult`. Art alcove: `/turf/open/floor/carpet/royalblue`.

### Layout & anchors
- **Stacks wing**: rows of bookcases with 1-wide walking gaps —
  `/obj/structure/bookcase/random/fiction`, `/nonfiction`, `/reference`, `/religion`, `/adult`.
  Random subtypes give shelf variety for free.
- **Front desk**: wood tables in an L; `/obj/machinery/computer/libraryconsole`,
  `/obj/machinery/computer/libraryconsole/bookmanagement{dir=8}`, `/obj/machinery/libraryscanner`,
  `/obj/machinery/bookbinder`, `/obj/machinery/photocopier/prebuilt`; staff gate
  `/obj/machinery/door/window/left/directional/west{name="Library Desk Door"; req_access=list("library"); pixel_x=3}`.
- **Lounge**: `/obj/structure/chair/comfy/black`, `/obj/machinery/holopad`, side tables with
  `/obj/item/flashlight/lamp/green{pixel_x=1; pixel_y=5}` — the green banker's lamp is the
  single strongest "quiet reading" prop.
- **Quiet Room**: 2 rooms of desks + office chairs behind `/obj/machinery/door/airlock/grunge{name="Quiet Room"}`
  — the grunge airlock reads as a heavy, sound-deadening door.

### How the quiet mood is built
1. **Warm materials + dim light**: wood/carpet, `/obj/machinery/light/small/directional/*` only
   (full lights exist only at the perimeter hallway). Table lamps do the "lighting" visually.
2. **Furniture density is low** — wide empty wood floor between stacks and lounge. Quiet = space.
3. **Art on every wall**: `/obj/structure/sign/painting/library{pixel_y = 32 or -32}` repeated along
   corridor walls; `/obj/structure/sign/painting/large/library{dir=1}`, `/library_private{pixel_x=-32; pixel_y=-32}`,
   `/library_secure{pixel_x=32}`. Also `/obj/machinery/digital_clock/directional/north|south` (ticking clock energy).
4. **Hobby corners**: easel cluster (`/obj/structure/easel` + `/obj/item/canvas/nineteen_nineteen`,
   `/twentythree_nineteen`, `/twentythree_twentythree`), `/obj/machinery/vending/games`,
   `/obj/machinery/skill_station`, `/obj/item/pai_card` on a table, `/obj/structure/displaycase/trophy` x3.

### Secure art exhibition (2-tile gallery pattern)
`/turf/open/floor/carpet/royalblue` + `/obj/structure/table/wood/fancy/royalblue` +
`/obj/effect/spawner/random/decoration/statue{spawn_loot_chance=50}` on the table, walled by
`/obj/structure/window/spawner/directional/south|west` + `/obj/machinery/door/window/left/directional/west{
name="Secure Art Exhibition"; req_access=list("library")}`, labeled by `sign/painting/library_secure`.
Reusable as any "museum piece" nook.

### Private study (occult backroom, same trick as chapel)
`/turf/open/floor/engine/cult` + `/obj/machinery/door/morgue{name="Private Study"; req_access=list("library")}`.
Contents: `/obj/structure/bookcase{name="Forbidden Knowledge"}`,
`/obj/structure/destructible/cult/item_dispenser/archives/library`, `/obj/item/book/codex_gigas`,
`/obj/structure/rack/skeletal` + `/obj/item/storage/fancy/candle_box`, `/obj/structure/chair/comfy/brown`,
`/obj/item/pen/invisible` on a paper table, cobwebs. **Pattern: cult floor + morgue door + renamed
furniture + one weird item = instant forbidden room.**

---

## 3. Hydroponics + janitor closet

### Floor: plain iron, identity painted entirely in decals
Base turf is `/turf/open/floor/iron` throughout. The botany identity comes from layered
`turf_decal`s, 1–3 per tile:
- Green/blue tile pairs: `/obj/effect/turf_decal/tile/green{dir=4/8}` + `/obj/effect/turf_decal/tile/blue{dir=1}`
  (or blue with no dir), `/tile/green/opposingcorners{dir=1}`, `/tile/green/fourcorners`.
- Room framing: `/obj/effect/turf_decal/trimline/green/filled/line{dir=...}` / `/corner` runs along
  the storefront in the hallway — the department advertises itself outside its own walls
  (plus `/obj/structure/sign/departments/botany/directional/east` and a kirbyplant).
- Machine pads: `/obj/effect/turf_decal/bot` under every tray; `/obj/effect/turf_decal/stripes/line{dir=...}`
  along equipment/closet strips; `/obj/effect/turf_decal/delivery` on delivery tiles.

### Layout & anchor: the tray ranks
Rows of 3–4 `/obj/machinery/hydroponics/constructable`, each on a `bot` decal with supply piping
run under the row, separated by 1-wide work lanes. Repetition of identical trays = "this room
produces something." Botanist spawns stand in the lanes.

### Support equipment (full working loop, all verified)
`/obj/machinery/vending/hydronutrients`, `/obj/machinery/vending/hydroseeds{slogan_delay=700}`,
`/obj/machinery/seed_extractor`, `/obj/machinery/smartfridge` (set in the service-counter wall),
`/obj/machinery/biogenerator` (mapped INSIDE a wall tile: `/turf/closed/wall` + machine),
`/obj/machinery/chem_master/condimaster{name="SapMaster XP"; desc=...}` (renamed = personality),
`/obj/machinery/reagentgrinder{pixel_y=4}` on `/obj/structure/table/glass`,
`/obj/structure/reagent_dispensers/watertank/high` + `/obj/item/reagent_containers/cup/watering_can`,
`/obj/structure/reagent_dispensers/plumbed` behind glass, `/obj/structure/sink/directional/east|south|west`,
`/obj/structure/closet/secure_closet/hydroponics` x3 on stripe decals.

### Table loadouts (the "someone works here" clutter)
- Tool table: `/obj/item/cultivator`, `/obj/item/plant_analyzer`, `/obj/item/shovel/spade` (in
  `/obj/structure/closet/crate/hydroponics` with wrench/wirecutters/watering can).
- Chem defense table: 3x `/obj/item/reagent_containers/spray/plantbgone{pixel_x=0/8/13; pixel_y=3..8}`
  + `/obj/item/watertank` + `/obj/item/grenade/chem_grenade/antiweed`.
- Harvest display: seeds + produce heap (`/obj/item/seeds/wheat`, `/obj/item/food/grown/pumpkin{pixel_y=5}` etc.).

### How the alive mood is built
1. **Color saturation**: green decals on nearly every tile; adjacent hallway tiles too.
2. **Water everywhere**: sinks, watertanks, watering cans, plumbed dispenser.
3. **Organic mess**: `/obj/effect/decal/cleanable/dirt` liberally, including doubled on one tile.
4. **Living things**: `/obj/item/kirbyplants/organic/plant21` at the door, cut lily/poppy on tables,
   `/mob/living/basic/lizard/wags_his_tail` in the janitor closet next door.
5. **Bright, cool work light**: full `/obj/machinery/light/directional/*`, not smalls — a greenhouse is lit.

### Janitor closet (grimy counterpoint, 8 tiles)
Dirt decals on nearly every tile + `/obj/structure/mop_bucket/janitorialcart`,
`/obj/vehicle/ridden/janicart` + `/obj/item/key/janitor`, `/obj/structure/closet/l3closet/janitor`,
`/obj/machinery/portable_atmospherics/canister/water_vapor`, tables of
`/obj/item/storage/box/mousetraps{pixel_x=-5; pixel_y=14}` and `/obj/item/grenade/chem_grenade/cleaner`,
2x `/obj/item/restraints/legcuffs/beartrap{pixel_x=-5 / 2}` on the floor, `/obj/structure/sink` + mop.
Lighting: `/obj/machinery/light/small/directional/*` and `/small/dim/` — dinginess is lighting + dirt.

---

## 4. Theater

### Floor palette = zones
- **Stage**: `/turf/open/floor/wood/large` (big-plank boards), edge-marked with
  `/obj/effect/turf_decal/siding/wood{dir=1/8/10}` and `/siding/wood/corner{dir=1/4/8}` — the siding
  decal IS the stage edge; no wall needed.
- **Audience/front**: `/turf/open/floor/carpet`.
- **Backstage**: plain `/turf/open/floor/wood`.

### Stage recipe
- `/obj/effect/spawner/random/structure/musician/piano/random_piano` on the stage corner.
- Stage/audience boundary: `/obj/structure/window/spawner/directional/west` line (waist-high rail)
  with `/obj/machinery/door/window/right/directional/west{name="Theater Stage"}` as performer gate;
  backstage access `/obj/machinery/door/airlock{name="Theater Stage"}` from maint.
- Footlight: `/obj/machinery/light/floor` set in the audience carpet at the stage rail — a literal
  stage light, the room's signature lighting move.
- On-stage prop tables (`/obj/structure/table/wood` on the siding-edged tiles):
  `/obj/item/clothing/head/costume/sombrero/green`, `/obj/item/food/pie/cream`,
  `/obj/item/clothing/glasses/monocle`, `/obj/item/lipstick{pixel_y=5}` +
  `/obj/effect/spawner/random/entertainment/musical_instrument`, repair kit
  (`/obj/item/stack/sheet/cloth/ten`, `/obj/item/stack/rods/ten`, `/obj/item/toy/crayon/spraycan`,
  `/obj/item/staff/broom`).

### Audience
`/obj/structure/chair/wood/wings{dir=8}` (and dir=1, plain) on carpet facing the stage,
`/obj/machinery/holopad` center, mime/clown/hangover spawn landmarks scattered.

### Backstage (green room)
- Vanity: `/obj/structure/mirror/directional/west` + `/obj/structure/dresser` +
  `/obj/machinery/vending/autodrobe`.
- Makeup table: `/obj/item/lipstick/purple{pixel_x=-2; pixel_y=-2}`, `/lipstick/jade{pixel_x=2; pixel_y=2}`,
  `/lipstick/black`, `/obj/item/toy/dummy`, `/obj/item/toy/mecha/honk{pixel_y=12}`.
- Gag table: `/obj/item/clothing/mask/animal/pig` + `/obj/item/bikehorn`;
  `/obj/item/clothing/mask/animal/horsehead` + `/obj/item/cigarette/pipe` + `/obj/item/clothing/mask/fakemoustache`.
- `/obj/structure/closet/crate/wooden/toy` in the corner.

### How the playful mood is built
1. **Prop clutter is the mood**: costume pieces, toys, gag items on every table, pixel-jittered.
   Nothing here is useful; everything is a bit. (Contrast: chapel tables hold candles/flowers,
   hydro tables hold tools — the item class on tables defines the room's personality.)
2. **Irreverent walls**: `/obj/structure/sign/poster/contraband/random/directional/*` and
   `/obj/structure/sign/poster/contraband/clown/directional/east` — contraband posters where offices
   would have `poster/official`.
3. **Theatrical geometry**: distinct floor per zone + siding-decal stage edge + window rail +
   floor light = a stage read instantly from the minimap.
4. Small directional lights backstage (intimate), light switches by each exit,
   `/obj/machinery/computer/security/telescreen/entertainment/directional/south` so the station watches.

---

## Theming checklist (transferable to any voidcrew ruin room)

1. **Floor palette first, 2–3 turfs max.** One base + one accent zone (carpet aisle, wood/large
   stage, cult backroom, plating storage nook). Every floor change should mean something.
2. **Paint generic iron with dir'd decals** when a themed turf doesn't exist: colored `tile/*`
   corners for department color, `trimline/*` to frame machines/counters, `bot`/`delivery` pads
   under machinery, `siding/*` for platform edges, `stripes/line` along storage walls.
3. **Choose the light class deliberately.** `light/small/directional` = intimate/somber/backstage;
   full `light/directional` = productive workspace; `light/floor` = feature/stage;
   `light/small/dim` = neglect; table lamps (`flashlight/lamp/green`, candles) carry mood better
   than ceiling lights.
4. **One anchor structure** the room is "about": altar, piano+stage, library desk, tray ranks.
   Place it first; orient seating/decals toward it.
5. **Tables are the mood carrier.** 3–6 small items per table with pixel_x/pixel_y jitter (±2..13).
   The item CLASS sets tone: candles+flowers = sacred; lamps+pens+folders = studious;
   tools+sprays+seeds = industrious; lipstick+masks+horns = playful.
6. **Repetition = institution.** Ranks of identical pews/bookcases/trays/wing-chairs make a small
   room feel purposeful. Symmetry across an aisle doubles the effect.
7. **Wall layer on every room**: APC + airalarm + firealarm + light_switch + intercom (all
   `/directional/`), then FLAVOR walls — paintings, noticeboards (renameable: "memorial board"),
   posters (official vs contraband is a tone dial), department signs, clocks.
8. **Door type is tone**: `door/morgue` = hushed/occult; `airlock/grunge` = quiet/old;
   `door/window` = staff counter/gate; `poddoor/shutters/preopen{id=...}` + `button/door/directional`
   = closable privacy; plain `airlock{name=...}` renamed for every room.
9. **Age and wear**: `decal/cleanable/cobweb`(/`cobweb2`) in disused corners, `decal/cleanable/dirt`
   in worked rooms, `mapping_helpers/broken_floor`/`burnt_floor` in maint fringes.
10. **The secret-room formula** (used twice): cult floor + morgue door + renamed bookcase/rack +
    one genuinely weird item + cobwebs. Ideal for ruin loot rooms.
11. **Rename and re-describe stock objects** (`name=`, `desc=`) — "SapMaster XP", "Holy Bookcase",
    "Forbidden Knowledge", "memorial board" — free flavor, zero new sprites.
12. **Leak the theme outward**: decal trimlines, colored tiles, kirbyplants and signs in the
    corridor outside announce the room before the door opens.

# Design study: MetaStation Medbay (40x40 excerpt)

Source: tg-voidcrew MetaStation, medbay quadrant. Human-made reference for how a /tg/ department
reads as "real". All typepaths below verified against the dmm. Grid coords are (x=col, y=row from top).

## Big-picture layout grammar

- **Spine, not rooms-off-a-square**: a 1-2 tile wide *internal* white corridor (`/area/station/medical/medbay/central`)
  snakes through the department; every sub-room doors onto it. Public station hallway (2 wide) runs along two
  outer edges; the department touches it at exactly 3 controlled points (lobby double-door, clinic foyer, staff entrance).
- **Funnel**: public hallway → lobby (waiting chairs, emergency beds, first-aid table, security checkpoint window)
  → `MedbayFoyer` glass airlocks (id-tagged pair, remote-openable from sec desk) → central corridor → rooms.
  The lobby is a wide (roughly 8x6) buffer, not a closet.
- **Room sizes measured**: treatment center ~10x9 (the showpiece); surgery theatre 5x7; aux surgery 5x4;
  chemistry ~10x6 + 3x4 chem-storage annex; pharmacy ~5x6; CMO office 6x6; morgue ~8x9 (incl. coroner nook);
  psychology 5x5; break room 5x6; storage/paramedic bay 6x7; cryo 5x5 + 4x4 machine room. Small rooms 5x5-6x6
  is the default; only one hero room per department.
- **Sightlines**: public-facing rooms (pharmacy, treatment, CMO, sec post) present *windows with preopen shutters*
  to the corridor, so the department reads as busy glass storefronts, not blank walls.
- **Buffer strips**: where central corridor meets the lobby/public hall there is a 1-tile band of
  `/turf/open/floor/iron/dark` + `/obj/machinery/door/firedoor` + `stripes/line` both sides — a visual airlock-gasket:
```
/obj/machinery/door/firedoor
/obj/effect/turf_decal/stripes/line{dir = 8}
/obj/effect/turf_decal/stripes/line{dir = 4}
/turf/open/floor/iron/dark
```
- Maintenance ring wraps the whole department (plating, cable+pipe trunks, loot racks), with 5+ maintenance
  airlocks (`/obj/machinery/door/airlock/maintenance` + `/obj/effect/mapping_helpers/airlock/access/...`) so every
  room has a back door.

## Decal language (~0.6 decals per floor tile)

Color = ownership: **blue** general medical, **yellow** chem/pharmacy, **dark_blue** morgue/cold storage,
**neutral** morgue bays & break room, **red** security, **green** virology, **brown** cargo/deliveries.

1. **Trimline ring**: rooms and corridor lanes are outlined 1 tile inside the walls with
   `/obj/effect/turf_decal/trimline/blue/filled/line{dir=X}` (dir points at the wall being hugged), turning with
   `trimline/blue/filled/corner`, using diagonal dirs (5,6,9,10) for L-pieces on tiles that border two walls.
   `trimline/blue/filled/warning` (hazard-striped variant) replaces plain line across doorways and where beds/
   equipment jut into the walkway. `trimline/blue/filled/end` caps dead lanes; `trimline/blue/filled/mid_joiner`
   bridges a trimline into a `smooth_large`/`smooth_half` turf (used where vents sit in the lane).
2. **Half-tiles under wall furniture**: any table/machine row against a wall sits on
   `/obj/effect/turf_decal/tile/blue/half/contrasted{dir=toward wall}`. Inner corners of a colored zone get
   `tile/blue/anticorner/contrasted` on a `/turf/open/floor/iron/white/corner` turf. Checkerboard accents:
   `tile/neutral/opposingcorners{dir=1}` on every break-room tile; `tile/yellow/opposingcorners` + `tile/blue`
   pairs mark the chemistry/medbay boundary strip.
3. **Fourcorners under keys**: every airlock tile and every "important machine" tile carries
   `tile/blue/fourcorners` (or yellow in chem) — doors visibly claim their department color.
4. **Holopad box**: holopads sit on `/turf/open/floor/iron/white/smooth_large` with
   `/obj/effect/turf_decal/box/white{color = "#52B4E9"}` (yellow rooms use `"#EFB341"`) — a tinted white box, not
   a colored decal. Same recolor trick on delivery zones: `turf_decal/delivery/white{color = "#52B4E9"}` and
   `turf_decal/bot_white{color = "#52B4E9"}`.
5. **Stripes = machinery/maintenance**: `turf_decal/stripes/line` aprons in front of cryo cells, thermomachines,
   canister hookups, and on the plating side of every maintenance door.
6. **Siding lanes**: storage room uses `turf_decal/siding/white{dir}` on iron/dark to draw an equipment lane
   (suit storage, recharge station, techfab on one side; walkway on the other). Psychology rings its parquet with
   `turf_decal/siding/wood{dir}`. `siding/white/corner` wraps the treatment-center supply table cluster.
7. **Turf-as-decal**: `iron/white/smooth_large` under vents/holopads; `iron/dark/smooth_half{dir}` for morgue
   body-tray bays; `iron/white/textured` in the surgery shower corner; `iron/dark/textured` + `textured_edge{dir}`
   in chem storage and cryo machine room (wet/industrial rooms get texture); `iron/kitchen_coldroom` in cold room;
   `wood/parquet` + `carpet` zoning inside psychology (desk vs couch nook).

## Room recipes

**Treatment bay slot** (repeat 3-5x along one wall, 1 tile apart, glass side-table between):
```
/obj/machinery/stasis{dir = 4}                      (or /obj/structure/bed/medical)
/obj/machinery/defibrillator_mount/directional/north
/obj/effect/turf_decal/tile/blue/fourcorners
/obj/machinery/light/cold/directional/north
/turf/open/floor/iron/white
```
Between slots: `/obj/structure/table/glass` + `tile/blue/fourcorners`, topped with one wall-mount
(status_display, intercom, camera, or shutter button). South edge: supply tables on `iron/white/side` turfs with
`siding/white/corner` — belts (`/obj/item/storage/belt/medical` x4 stacked pixel_y 0/2/4/6), health HUDs x4,
glove/mask/bodybag boxes, `chem_pack`. Add `/obj/machinery/iv_drip` free-standing at bay ends, one
`/obj/machinery/medical_kiosk`, a `/obj/machinery/holopad` center, and a 1-tile `/turf/open/floor/grass` with
`/obj/structure/flora/bush/large/style_random` as organic relief in the big room.

**Surgery theatre (5x7)**: center `/obj/structure/table/optable`; head-end `/obj/machinery/computer/operating{dir}`;
flanking glass tables with `/obj/effect/spawner/surgery_tray/full`; anesthetic corner:
```
/obj/structure/table/reinforced
/obj/item/tank/internals/anesthetic (x3, pixel_x -3/0/3)
/obj/item/clothing/mask/breath/muzzle (x3)
/obj/structure/window/reinforced/spawner/directional/west
```
plus `/obj/machinery/smartfridge/organ` set INTO the wall line (with firedoor + shutter), a supplies window-table
(`door/window/right/directional` "Surgical Supplies" req_access surgery + `stack/sticky_tape/surgical` +
`stack/medical/bone_gel`), shower corner (`/obj/machinery/shower/directional/west` on `iron/white/textured`),
`/obj/structure/sink/directional` inside the door, `closet/crate/freezer/surplus_limbs`. Whole public wall is
window + `poddoor/shutters/preopen{id="main_surgery"}`; buttons on interior glass tables:
`/obj/machinery/button/door/directional/north{id="main_surgery"; name="privacy shutters control"}`.
Doors are SOLID `/obj/machinery/door/airlock/medical` (privacy), not glass.

**Chemistry lab**: perimeter of `tile/yellow/half/contrasted`; machine row against wall:
`/obj/machinery/chem_dispenser`, `/obj/machinery/chem_master`, `/obj/machinery/chem_heater/withbuffer`,
`/obj/machinery/smartfridge/chemistry/preloaded` (fridge sits in the desk/wall line with firedoor).
Worktables (`/obj/structure/table` or glass) hold beaker sets — canonical stack:
```
/obj/item/reagent_containers/cup/beaker{pixel_x = 8; pixel_y = 2}
/obj/item/reagent_containers/cup/beaker/large
/obj/item/reagent_containers/dropper
/obj/item/reagent_containers/cup/bottle/epinephrine{pixel_x = -4; pixel_y = 12}
/obj/item/reagent_containers/cup/bottle/multiver{pixel_x = 7; pixel_y = 12}
```
Chemist chairs: `/obj/structure/chair/office/light{dir}` + landmark + yellow half decal. Emergency shower tile:
`/obj/machinery/shower/directional/south{name="emergency shower"}` + `trimline/blue/end`. Annex (chem storage):
racks on `iron/dark/textured_edge{dir}` turfs, each rack = 3 reagent bottles at pixel_x -5/+1/+7, pixel_y 3;
`sign/warning/chem_diamond/directional` above. Lockdown: all windows are
`window/reinforced + poddoor/shutters/preopen{id="chem_lockdown"}`, button
`button/door/directional/north{id="chem_lockdown"; req_access=list("pharmacy")}`.

**Service desk (pharmacy/chemistry/security pattern)** — one tile does all of it:
```
/obj/structure/table/reinforced
/obj/machinery/door/firedoor
/obj/machinery/door/poddoor/shutters/preopen{dir = 1; id = "pharmacy_shutters"; name = "Pharmacy Shutters"}
/obj/machinery/door/window/left/directional/north{name = "Pharmacy Desk"; req_access = list("pharmacy")}
/obj/structure/desk_bell{pixel_x = -8}
/obj/item/folder/white{pixel_x = 4; pixel_y = -3}  (x2)
/obj/effect/turf_decal/tile/yellow/fourcorners
```
(Security desk variant uses `door/window/brigdoor/.../directional/north` + `poddoor/preopen{id="medsecprivacy"}`.)

**Morgue**: dark iron. Body trays in bays: `/obj/structure/bodycontainer/morgue{dir=1}` on
`iron/dark/smooth_half{dir}` turfs, fronted by a "track" of `trimline/neutral/warning` + `trimline/neutral/mid_joiner`
running the bay row. Corpse intake is remote: aux-surgery has
`/obj/machinery/disposal/bin{name="corpse disposal"}` + `sign/warning/bodysposal/directional/south`, piped to a
morgue `/obj/structure/disposaloutlet{dir=8}` behind a windoor "Corpse Arrivals" (req morgue_secure) with the
tinted delivery decal. Autopsy corner: `table/optable` + `spawner/surgery_tray/full/morgue` on `smooth_edge` turf +
`computer/operating`. Also: `/obj/machinery/smartfridge/organ` on `tile/dark_blue/full`, coroner wardrobe vendor,
`chair/office/tactical` desk, `sign/clock/directional`, cobweb + `mannequin/skeleton` flavor. Doors:
`/obj/machinery/door/airlock/grunge{name="Morgue"}`. Windows: `spawner/structure/window/reinforced/tinted`.
Lighting: all `light/small/directional`.

**Lobby/waiting**: rows of `/obj/structure/chair{dir=1}` on `tile/blue/anticorner/contrasted`; walk-in triage beds
`/obj/structure/bed/medical/emergency` + `trimline/blue/filled/warning{dir=1}` + `tile/blue/half/contrasted`
directly off the walkway; self-serve table `stack/medical/gauze + mesh + suture`; `medbot/autopatrol` and
`cleanbot/medbay` mobs; kirbyplants at corners; disposal bin + `bin/tagger`; department sign
(`/obj/structure/sign/departments/medbay/alt`) on the outside wall, `sign/directions/*` stack on the hallway corner wall
(3 signs one tile: pixel_y 8 / 0 / -8).

**Office (CMO / paramedic dispatch / psych)**: desk = glass/wood table + records laptop
(`/obj/machinery/computer/records/medical/laptop`) or crew monitor (`/obj/machinery/computer/crew{dir}`),
`paper_bin + pen + clipboard + folder` scatter with small pixel offsets, `filingcabinet/chestdrawer`, fax with
custom `fax_name`, requests_console + helpers, photocopier, pdapainter/medbay (CMO), sofa corner
(`chair/sofa/corp/left|right`) for waiting. Psychology swaps palette entirely: parquet + carpet, wood tables,
green banker's lamp (`flashlight/lamp/green{pixel_x=5; pixel_y=14}`), brown sofas + comfy chair facing over carpet,
bookcase, `toy/plush/moth`. Palette swap alone sells "soft room".

## Wall dressing & signage rhythm

Per room checklist (all directional wall-mounts, placed on the tile INSIDE the room facing out from the named wall):
- 1x `/obj/machinery/power/apc/auto_name/directional/X` + `/obj/structure/cable` on its tile
- 1x `/obj/machinery/airalarm/directional/X` (+ `mapping_helpers/airalarm/surgery` or `tlv_cold_room` where apt)
- 1-2x `/obj/machinery/firealarm/directional/X` (rooms >6 tiles get 2, opposite ends)
- 1x `/obj/machinery/light_switch/directional/X` beside the door
- 1x `/obj/machinery/camera/directional/X{c_tag="Medbay <Room>"; network=list("ss13","medbay")}` — every room, plus
  one per ~8 corridor tiles; c_tags are systematic ("Chemistry North/South/East/West").
- 1x `/obj/item/radio/intercom/directional/X` per room + every ~10 corridor tiles.
- Leftover slots: `newscaster`, `status_display/evac`, `status_display/ai`, `noticeboard`, `sign/clock`,
  `digital_clock`, posters. Corridor corners: `extinguisher_cabinet/directional`.
Mounts stack 2-3 per wall tile freely (e.g. firealarm + camera + intercom on one lobby tile). Never a bare wall
longer than ~4 tiles.

## Lighting rhythm

- Corridors: `/obj/machinery/light/directional/X` every 3-4 tiles, alternating walls; wide (2+) halls add
  `/obj/machinery/light/floor` on the centerline.
- Clinical rooms: `light/cold/directional` (blue-white) — always over beds, optables, storage counters.
- Offices/break/psych/morgue: `light/small/directional` for warmth/gloom; `light/cold/dim/directional` in cold room;
  `light/dim` + `light_construct` (broken fixtures) in abandoned/maint areas.
- Lights share tiles with decals/vents; one light per ~12-16 tiles of room area.

## Structure patterns

- **Window + preopen shutter combo** (the department's signature): on plating,
  `/obj/effect/spawner/structure/window` (reinforced for chem/sec) + `/obj/machinery/door/poddoor/shutters/preopen{dir; id}`.
  Used for: pharmacy storefront, chemistry lockdown, surgery privacy, CMO privacy (`poddoor/preopen{id="cmoprivacy"}`),
  security privacy. Interior button somewhere logical, id-matched.
- **Door taxonomy**: `door/airlock/medical/glass` = general staff rooms (Treatment, Storage, Cryo, Break, Pharmacy,
  Aux Surgery); solid `door/airlock/medical` = privacy (Surgery, Psychology, Cold Room); `door/airlock/grunge` = morgue;
  `door/airlock/command` = CMO; `door/airlock/security/glass` = checkpoint; `door/airlock/public/glass` x2 abreast =
  hallway entrance; `door/airlock/maintenance` on plating everywhere behind. EVERY department-boundary door stacks
  `/obj/machinery/door/firedoor` + access helper (`mapping_helpers/airlock/access/all/medical/...`) + fourcorners decal;
  public-approachable doors add `mapping_helpers/airlock/unres{dir}` on the public side and
  `/obj/effect/landmark/navigate_destination`.
- **Window-tables**: `table/reinforced` + `door/window/right/directional/X{req_access}` + `window/spawner/directional`
  on the open sides + 3-4 items pixel-fanned (+3/+3, +3/-3, -3/-3). Medbay storage runs four of these in a row
  (brute/fire/o2/toxin medkit sets), making a self-serve wall.
- **Plasticflaps** (`/obj/structure/plasticflaps/kitchen`) on delivery/cold-room doors; MuleBot access =
  `plasticflaps/opaque` + windoor + `/obj/machinery/navbeacon{codes_txt="delivery;dir=4"; location="Medbay"}`.

## Infrastructure (ships need this; ruins can skip piping but keep decals/walls)

- Corridor tiles stack, invisibly, under the decals:
  `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4` +
  `.../scrubbers/hidden/layer2` + `/obj/structure/cable`, running the full spine and branching into every room.
- Each room: 1x `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4{dir}` + 1x
  `.../vent_scrubber/on/layer2{dir}`, usually opposite corners, on `smooth_large` turfs.
- Disposals: one trunk line down the central corridor; every room's `/obj/machinery/disposal/bin` +
  `/obj/structure/disposalpipe/trunk{dir}` joins via `disposalpipe/segment{dir}` / `junction`; mail sorting
  (`disposalpipe/sorting/mail` + `mapping_helpers/mail_sorting/medbay/*`) lives in the maintenance ring, not in rooms.
- Plumbing ducts (`/obj/machinery/duct`) thread treatment/cryo/storage floors (IV/shower plumbing).
- Cryo is the only room with VISIBLE pipes: `pipe/smart/manifold4w/cyan/visible` loop feeding
  `/obj/machinery/cryo_cell` x2 + `components/unary/thermomachine/freezer` + `portables_connector/visible` with
  `portable_atmospherics/canister/anesthetic_mix` parked on stripes. Visible pipe = "this room is a machine".
- Maintenance ring carries a third pipe (`manifold4w/cyan/hidden/layer5`) plus random loot spawners
  (`spawner/random/maintenance`, `trash/garbage{spawn_scatter_radius=1}`, contraband posters) — texture for explorers.

## Cryo mechanics (verified against tg-voidcrew code + Meta dmm, 2026-07-14)

Meta's cryo room is 5x4 (crop x79..85, y106..111 of MetaStation.dmm): cell row on dark/textured
with stripes, then the visible cyan pipework filling the floor below. What actually makes it WORK:

1. **A cell runs iff**: it has a connected pipe node + >5 total moles in that pipenet
   (`CRYO_MIN_GAS_MOLES`) + a beaker of cryoxadone inserted + power. Mapped cells spawn with NO
   beaker — Meta stocks 4x `reagent_containers/cup/beaker/cryoxadone` (+ dropper + mannitol
   pill bottle) on an adjacent glass table for players to load.
2. **Cells connect on their dir, default SOUTH** (Meta maps them with no dir override): put a
   `/obj/machinery/atmospherics/pipe/smart/manifold4w/cyan/visible` row directly south of the
   cell row. Smart manifolds auto-join; a straight run is one pipenet — Meta's full ring is
   aesthetics/redundancy, not a requirement.
3. **The loop gas must be COLD**: occupant cooling is a temperature share with the pipenet gas
   each tick (cryo.dm), so the loop needs `thermomachine/freezer/on{dir}` inline — the `/on`
   subtype self-sets target_temperature to min at Initialize, so it's hands-off. dir = the side
   its single port faces.
4. **Gas supply**: `portables_connector/visible{dir}` + `portable_atmospherics/canister/
   anesthetic_mix` parked on it (O2 to breathe + N2O to keep the patient under). A canister
   mapped on a connector joins the pipenet at init — no player valve-turning needed.
5. **CO2 disposal**: `filter/atmos/flipped/co2{dir = 8}` sits inline E-W in the loop; its
   FILTERED port faces NORTH (confirmed by Meta: the tile north of it carries the scrubber-net
   pipe it exhausts into). Standalone maps without a scrubber net can point it at a
   `portables_connector` + plain empty canister renamed "carbon dioxide exhaust".
6. Working example outside Meta: the Undertow Exchange medbay wing
   (`voidcrew/_maps/map_files/outposts/trader_outpost_black_market.dmm`) — same recipe compressed to a
   machine row (table/cell/exhaust/cell/freezer/supply) over one manifold row.

## Portable takeaways for small maps

1. Pick ONE hero room; keep everything else 5x6-ish off a 1-2 wide internal spine.
2. Trimline ring + half-contrast under furniture + fourcorners under doors, in one department color, instantly
   reads "finished floor"; budget ~1 decal per 2 tiles.
3. Glass storefront + preopen shutters toward public space; solid doors only where privacy is the point.
4. Wall-mount checklist (APC/airalarm/firealarm/lightswitch/camera/intercom) per room is what makes it feel inhabited.
5. Items on tables in 3-4 piece clusters with +-3..8px offsets; never one lone item, never unoffset stacks.
6. Change floor turf + light temperature together when mood changes (white/cold clinical -> dark/small morgue ->
   parquet/lamp psych).

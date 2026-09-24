# Study: MetaStation command block (bridge / captain / HoP / teleporter / showroom / gateway)

Source: 35x26 crop of MetaStation around the bridge. All typepaths below are verified literal
from the .dmm. Use these as recipes for voidcrew ship bridges, cockpits, trader offices, and outposts.

## 1. HERO: The bridge

### Room shell — "glass wall with blast shutters"
The bridge's north face is not wall: it is window tiles that double as armor.
- Window tile: `/obj/effect/spawner/structure/window/reinforced` + `/obj/machinery/door/poddoor/preopen{id = "bridge blast"; name = "Bridge Blast Door"}` + `/obj/structure/cable` on `/turf/open/floor/plating` (key `ggQ`). Whole window runs get the same poddoor id, so one button armors the room.
- Solid anchors between window runs: `/turf/closed/wall/r_wall` (`mIF`); public-facing r_wall gets `/obj/structure/sign/warning/secure_area` (`kwo`).
- Entry tile stacks THREE doors: `/obj/machinery/door/poddoor/preopen{id="bridge blast"}` + `/obj/machinery/door/firedoor` + `/obj/machinery/door/airlock/command/glass{name="Bridge Access"}` + `/obj/effect/mapping_helpers/airlock/cyclelink_helper_multi{cycle_id="bridge-left"}` + `/obj/effect/mapping_helpers/airlock/access/any/command/general` + `/obj/effect/turf_decal/tile/neutral/fourcorners` (`cye`). Left and right entries get distinct cycle_ids ("bridge-left"/"bridge-right").
- Blast door controls are duplicated: one `/obj/machinery/button/door/directional/west{id="bridge blast"; req_access=list("command")}` inside each entrance, plus one at the command chair.
- Delivery slot in the wall: `/obj/machinery/door/window/left/directional/east{name="Bridge Deliveries"; req_access=list("command")}` + same poddoor + `/obj/effect/turf_decal/delivery` (`rKU`), fed by a maint tile with `/obj/machinery/navbeacon{codes_txt="delivery;dir=4"; location="Bridge"}` + `/obj/structure/plasticflaps/opaque`.

### Console arc — color-coded department clusters
One straight run along the north window wall, consoles facing into the room (mappers rely on
default south facing — no dir set), each sitting on a **department-colored decal**:
- Green (personnel/medical): `/obj/machinery/modular_computer/preset/id` on `/obj/effect/turf_decal/tile/green/anticorner/contrasted{dir=1}`; `/obj/machinery/computer/records/medical` and `/obj/machinery/computer/crew` on `/obj/effect/turf_decal/tile/green/half/contrasted{dir=1}`.
- Brown (engineering): `/obj/machinery/computer/station_alert/station_only`, `/obj/machinery/computer/monitor{name="Bridge Power Monitoring Console"}`, `/obj/machinery/computer/atmos_alert/station_only` — each on `tile/brown/half/contrasted{dir=1}`.
- Red (security/science): `/obj/machinery/computer/security`, `/obj/machinery/computer/records/security`, `/obj/machinery/computer/rdconsole` on `tile/red/half/contrasted{dir=1}` (arc end uses `red/anticorner/contrasted{dir=4}`).
- Blue (command, on the south desk rim): `/obj/machinery/computer/cargo/request` + `/obj/machinery/requests_console/directional/east{department="Bridge"}` on `tile/blue/anticorner/contrasted{dir=4}`; `/obj/machinery/computer/security/mining` + `/obj/machinery/keycard_auth/wall_mounted/directional/north` on `tile/blue/half/contrasted{dir=1}`.
- Cluster separators are glass tables with color-matched paperwork: `/obj/structure/table/glass` + `/obj/item/folder/white` (next to green), `/obj/item/folder/yellow` (brown), `/obj/item/folder/red{pixel_y=3}` x2 (red). Wall-mount pairs with them: `/obj/machinery/vending/wallmed/directional/west` behind the medical table.
- Operator seats one tile south of each cluster: `/obj/structure/chair/office{dir=1}` (dir points AT the console), on plain `/turf/open/floor/iron/dark`.
- Room center: `/obj/machinery/holopad` + `/obj/machinery/status_display/evac/directional/north` + `/obj/machinery/light/directional/north` on one tile — holopad is always the geometric center of the work zone.

### Command chair + council table cluster
A carpet island inside the dark-iron bridge (`/turf/open/floor/carpet` keys `yep`, `hDg`):
- Command chair tile behind it: `/obj/machinery/camera/directional/south{c_tag="Bridge - Command Chair"}` + two stacked buttons: `/obj/machinery/button/door/directional/south{id="bridge blast"}` and a second with `pixel_y = -34` (`id="council blast"`). **Stacking rule: second wall button on the same wall gets pixel_y = -34 (or +34), third splits pixel_x = ±6.**
- Meeting ring: `/obj/structure/chair/comfy/black{dir=1|4|8}` (all dirs face the tables) around `/obj/structure/table/wood` with light dressing — `/obj/item/folder/blue` + `/obj/item/lighter`, or `/obj/item/folder/white{pixel_x=4; pixel_y=-3}`. Head seats: `/obj/structure/chair/comfy/beige`.
- Second holopad on the carpet (`tHA`) — meeting zone gets its own.
- The council alcove has its own door `/obj/machinery/door/airlock/command{name="Council Chamber"}` and its own window blast id (`"council blast"` on the `tds` window tiles).
- South command desk: windoor rampart `/obj/machinery/door/window/brigdoor/left/directional/south{name="Command Desk"; req_access=list("command")}` on `tile/blue/half/contrasted` + full airlock `/obj/machinery/door/airlock/command{name="Command Desk"}` on `neutral/fourcorners` — a desk you can walk through only with access.

### Bridge blue decal language
- `iron/dark` floor everywhere; `/obj/effect/turf_decal/tile/blue` (plain, dir=1, dir=8) as a thin trim line ringing the inner walkway; `blue/half/contrasted` under wall-hugging furniture; `blue/anticorner/contrasted` turns corners. Neutral (gray) `fourcorners` marks door thresholds and vendor tiles.
- Utility rim: rack tiles against side walls — `/obj/structure/rack` + `/obj/item/storage/toolbox/emergency` x2 (`pixel_x=-2; pixel_y=-3` on the second) + `/obj/item/wrench` + `/obj/item/multitool` on `blue/half/contrasted{dir=1}`; another rack with `/obj/item/aicard` + `/obj/item/radio/off` + telescreen `/obj/machinery/computer/security/telescreen/minisat/directional/south`; briefcase rack with `/obj/item/storage/briefcase/secure` + `/obj/item/cigarette/cigar`.
- Vendors nested in window nooks: `/obj/effect/spawner/random/vending/snackvend` / `colavend` + `/obj/structure/window/reinforced/spawner/directional/east` — interior half-glass partitions use `window/reinforced/spawner/directional/X`, not full window tiles.
- Spare corners hold flavor: `/obj/structure/bookcase` on a 1-tile `/turf/open/floor/wood` inset; `/obj/structure/secure_safe/caps_spare` on a glass table.

## 2. HERO: Luxury quarters (captain) — how "high status" reads

Three-zone suite: wood office (front, gated), carpet lounge/bedroom (rear), white-tile bathroom.
- **Floors are the status signal**: `/turf/open/floor/wood` for work, `/turf/open/floor/carpet` for living, `/turf/open/floor/iron/white` for the bath. No iron anywhere.
- Office desk = row of `/obj/structure/table/wood` backed by `/obj/structure/window/reinforced/spawner/directional/south|north`, pierced by `/obj/machinery/door/window/right/directional/south{name="Captain's Desk"; req_access=list("captain")}`. Desk top, one theme per tile: `/obj/item/flashlight/lamp/green{pixel_x=1; pixel_y=5}` (the banker's lamp is THE authority prop, reused on HoP and bridge desks) + `/obj/item/bikehorn/rubberducky`; `/obj/item/paper_bin{pixel_x=1; pixel_y=9}` + `/obj/item/pen`; `/obj/machinery/fax{fax_name="Captain's Office"}`; `/obj/item/folder/blue` + `/obj/item/hand_tele` + `/obj/item/stamp/head/captain`.
- Sit spot: `/obj/effect/landmark/start/captain` + `/obj/structure/chair/comfy/brown` (comfy/brown = head-of-staff chair; plain crew get `chair/office`).
- Signature machines against office walls: `/obj/machinery/computer/communications{dir=8}` + `/obj/machinery/keycard_auth/wall_mounted/directional/east`, `/obj/machinery/modular_computer/preset/id{dir=8}` + requests console, `/obj/structure/displaycase/captain{pixel_y=5}`, `/obj/machinery/suit_storage_unit/captain` behind a window spawner, `/obj/structure/closet/secure_closet/captains`, `/obj/structure/filingcabinet{pixel_x=4}`.
- Lounge (carpet): facing pairs of `/obj/structure/chair/comfy/brown{dir=4}` / `{dir=8}` across wood tables; TV table `/obj/machinery/computer/security/wooden_tv`; the crown jewels casually on a side table — `/obj/item/pinpointer/nuke` + `/obj/item/disk/nuclear` under an entertainment telescreen; pet corner `/obj/structure/bed/dogbed/renault` + `/mob/living/basic/pet/fox/renault`; `/obj/machinery/vending/boozeomat` + `/obj/machinery/vending/cigarette` side by side; `/obj/machinery/holopad/secure` (secure variant for private rooms).
- Bedroom, windoor-gated even from the suite: `/obj/machinery/door/window/left/directional/north{name="Captain's Bedroom"; req_access=list("captain")}`; `/obj/structure/bed` + `/obj/item/bedsheet/captain` + `/obj/effect/landmark/start/captain`; `/obj/structure/dresser` + `/obj/structure/secure_safe/directional/north` + `/obj/machinery/light_switch/directional/east` on ONE tile; vanity table: `/obj/item/razor{pixel_x=-4; pixel_y=2}` + `/obj/item/cigarette/cigar` + `/obj/item/reagent_containers/cup/glass/flask/gold`. Small personal objects with pixel scatter = lived-in wealth.
- Bathroom (2 tiles): `/obj/structure/toilet{pixel_y=13}`, `/obj/machinery/shower/directional/south` + `/obj/structure/curtain`, `/obj/structure/mirror/directional/north` + `/obj/structure/sink/directional/south` + `/obj/effect/spawner/random/trash/soap{spawn_scatter_radius=1}`, door `/obj/machinery/door/airlock/silver{name="Bathroom"}`.
- Escape hatch to maint: `/obj/machinery/door/airlock/command{name="Emergency Escape"}` + captain access helper on plating, with junk rack (`/obj/item/cane`, glowshroom) as camouflage.
- Lighting: `light/small/directional/*` only (never big fixtures in quarters) + `light_switch/directional/*` beside every functional zone.

## 3. HERO: Public service desk (HoP line)

The desk tile itself (`avr`) is a full sandwich on ONE tile:
`/obj/structure/table/reinforced` + `/obj/machinery/door/window/brigdoor/right/directional/north{name="Head of Personnel's Desk"; req_access=list("hop")}` (staff side) + `/obj/machinery/door/firedoor` + `/obj/machinery/door/window/left/directional/south{name="Reception Window"}` (public side, no access) + `/obj/machinery/door/poddoor/preopen{id="hop"; name="Privacy Shutters"}` + `/obj/structure/desk_bell{pixel_x=7}`.
- Flanking wall/window tiles carry the same `id="hop"` poddoor over `/obj/effect/spawner/structure/window/reinforced` so shutters seal the whole face.
- Operator tile behind desk: `/obj/structure/chair/office` + `/obj/effect/landmark/start/head_of_personnel` + off-tile wall controls `/obj/machinery/light_switch{pixel_x=38; pixel_y=-35}` + `/obj/machinery/button/flasher{id="hopflash"; pixel_x=38; pixel_y=-25}`.
- Control cluster on the desk-return table (`xaX`): `/obj/machinery/button/ticket_machine{pixel_x=38}` + `/obj/machinery/button/door/directional/south{id="hop"; pixel_x=-6}` + `/obj/machinery/button/door/directional/south{id="hopqueue"; pixel_x=-6; pixel_y=-34}` + `/obj/machinery/button/photobooth{pixel_x=26}` + `/obj/item/paper_bin/carbon` + `/obj/item/stamp/head/hop{pixel_x=-4; pixel_y=4}`.
- The queue, out in the hallway: `/obj/machinery/ticket_machine/directional/north` on the wall opposite; queue lane gated by `/obj/machinery/door/poddoor/shutters/preopen{id="hopqueue"; name="HoP Queue Shutters"}` over `/obj/effect/turf_decal/loading_area{dir=1}` (arrow points at the desk); riot insurance `/obj/machinery/flasher/directional/east{id="hopflash"; pixel_y=-26}` + `/obj/effect/turf_decal/delivery` at the service point; waiting chairs `/obj/structure/chair{dir=1}` in rows along the hallway wall; `/obj/machinery/photobooth` + `/obj/machinery/bluespace_vendor/directional/east` beside the line.
- Back office props: `/obj/machinery/pdapainter{pixel_y=2}`, `/obj/machinery/vending/cart{req_access=list("hop")}`, `/obj/machinery/fax` on wood table + `/obj/machinery/power/apc/auto_name/directional/north` same tile, `/obj/machinery/photocopier/prebuilt`, `/obj/structure/bed/dogbed/ian` + `/mob/living/basic/pet/dog/corgi/ian`, `/obj/structure/closet/secure_closet/hop`, inner carpet square with `/obj/machinery/holopad`.

## 4. Teleporter room pattern

Machine train on bare `/turf/open/floor/plating` (machines-on-plating = engineering zone), reading in a straight line: `/obj/machinery/computer/teleporter{dir=4}` -> `/obj/machinery/teleport/station` -> `/obj/machinery/teleport/hub`, with the hub flanked by `/obj/machinery/power/shieldwallgen` on `iron/dark` + `tile/neutral/fourcorners` + `/obj/structure/window/spawner/directional/north` (shield gens boxed behind interior windows).
- `/obj/machinery/bluespace_beacon` sits on the room's iron apron, `/obj/effect/turf_decal/stripes/line{dir=8}` fencing the machine zone off from the walkway; corners use `stripes/line{dir=9|10|5|6}`.
- Support rim on dark-iron `neutral/fourcorners` tiles: rack `/obj/item/tank/internals/oxygen` x2 + `/obj/item/radio/off` x2; table `/obj/item/hand_tele` + tracking-beacon spawner; crate `/obj/item/stack/sheet/rglass{amount=50}` + iron + toolbox; packing table `/obj/item/stack/package_wrap` x4 + `/obj/item/hand_labeler`; cell charger table.
- Disposal intake windoor: `/obj/machinery/door/window/left/directional/west{name="Disposals Chute"}` + `/obj/machinery/disposal/delivery_chute{dir=8; pixel_x=5}` + `/obj/structure/disposalpipe/trunk{dir=8}`.
- Public face is a shutter, not a door: `/obj/machinery/door/poddoor/shutters{id="teleshutter"; name="Teleporter Access Shutter"}` + `/obj/effect/turf_decal/delivery` + button `{id="teleshutter"; pixel_y=5; req_access=list("teleporter")}` on the jamb.

## 5. Shared vocabulary (steal these everywhere)

**Decal grammar**
- `tile/neutral` (dir toward the wall) = hallway edge trim; `tile/neutral/fourcorners` on `iron/dark` = "equipment tile" (every vendor, SSU, rack alcove); `tile/blue*` = command interior; dept colors green/brown/red/blue label console clusters.
- `stripes/line` = industrial boundary (EVA, teleporter, gateway, maint thresholds); `delivery` = under every shutter and cargo lane; `bot` / `bot_white` = floor socket for a rack, closet, or machine pad (gateway ring is `bot_white` + `bot_white/left|right`); `loading_area` = queue arrow.

**Wall gear rhythm** — walk any wall, every 2-3 tiles carries exactly one directional mount, rotating through: `/obj/machinery/light/directional/*`, `/obj/machinery/firealarm/directional/*` (often same tile as the light), `/obj/machinery/airalarm/directional/*`, `/obj/item/radio/intercom/directional/*`, `/obj/machinery/status_display/evac|ai/directional/*`, `/obj/machinery/newscaster/directional/*`, `/obj/machinery/camera/directional/*{c_tag="Room - Spot"}`, `/obj/structure/extinguisher_cabinet/directional/*`, `/obj/machinery/power/apc/auto_name/directional/*` (one per room, on cable), `/obj/machinery/digital_clock/directional/*`. Small rooms use `light/small/directional/*`; hallway seating rows get `/obj/machinery/light/floor` instead of wall lights; teleporter uses `light/cold/directional/*`.

**Infrastructure layers (per walkable tile, under everything)**
- Power spine: `/obj/structure/cable` following corridors and into every APC/machine tile.
- Atmos: `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4` + `/obj/machinery/atmospherics/pipe/smart/manifold4w/scrubbers/hidden/layer2` paired down every corridor; per room one `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4{dir=X}` + one `vent_scrubber/on/layer2{dir=X}`.
- Disposals: `/obj/structure/disposalpipe/segment{dir=4|5|6|9|10}` trunk through the hallway, branch into each office ending at `/obj/machinery/disposal/bin` + `/obj/structure/disposalpipe/trunk{dir=X}`.
- Landmarks scattered on plain tiles: `/obj/effect/landmark/event_spawn`, `/obj/effect/landmark/start/hangover` (hallway chairs), `/obj/effect/landmark/navigate_destination` on named doors.

**Door recipes**
- Standard office door: `/obj/machinery/door/firedoor` + `/obj/machinery/door/airlock/command{name="X"}` + `/obj/effect/mapping_helpers/airlock/access/any/command/X` (+ pipes passing under, + `navigate_destination` if it's the canonical entrance).
- Public corridor door: `airlock/public/glass{name="Command Hallway"}` + firedoor, no access helper.
- Maint door: `/obj/machinery/door/airlock/maintenance` + `/obj/effect/mapping_helpers/airlock/unres{dir=X}` (one-way free entry) + access helper.
- Window wall: `/obj/effect/spawner/structure/window/reinforced` on plating (+cable if the wall carries power); add a poddoor/shutter on the same tile for armored or privacy glass.

**Showroom / exhibit micro-pattern** (reusable for trader outposts): display tile = `/obj/effect/spawner/random/decoration/showcase` fenced by `window/reinforced/spawner/directional/south` (+west/east on corners) on carpet; wall art hung high via `pixel_y = 32` (`/obj/structure/sign/picture_frame/showroom/one{pixel_x=-8; pixel_y=32}` paired with `/two{pixel_x=8; pixel_y=32}`); exhibit tables carry one renamed branded item each (`/obj/item/pai_card`, `/obj/machinery/nuclearbomb/beer{pixel_x=2; pixel_y=6}`); privacy via `/obj/machinery/door/poddoor/shutters/preopen{id="corporate_privacy"}` over the window band; disuse flavor = `/obj/effect/decal/cleanable/dirt`, `/obj/effect/decal/cleanable/cobweb`, `/obj/effect/mapping_helpers/broken_floor`.

**Sign posts**: direction signs stack three to a wall tile with `pixel_y = 8 / 0 / -8` (`/obj/structure/sign/directions/command{dir=4; pixel_y=-8}` etc.) at every junction.

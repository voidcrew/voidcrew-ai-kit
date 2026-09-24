# Study: MetaStation engineering block (40x36 crop)

Source: tg MetaStation, engineering/main + supermatter + CE office + break room/foyer +
tech/tcomms/shared storage + engi checkpoint + transit tube + surrounding maint.
All typepaths below verified literally against the dmm. Coordinates are (col x, row-from-top).

## 1. The universal tile stacks

**Corridor trunk tile** (starboard primary hallway, runs the whole east edge):
```
/obj/structure/cable
/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4
/obj/machinery/atmospherics/pipe/smart/manifold4w/scrubbers/hidden/layer2
/obj/structure/disposalpipe/segment{dir=4}
/obj/effect/turf_decal/tile/yellow{dir=4}     <- dept color, dept side
/obj/effect/turf_decal/tile/neutral            <- neutral accent, opposite side
/turf/open/floor/iron
```
Every station tile that carries infrastructure uses exactly this trio (cable + supply
layer4 + scrubbers layer2), plus `/obj/machinery/duct` where plumbing runs and
`/obj/structure/disposalpipe/*` on the mail spine. Maint corridors drop scrubbers and
often duct: usually just cable + supply layer4 on `/turf/open/floor/plating`.

**Interior door tile** — the full stack, always in this spirit:
```
/obj/machinery/door/firedoor
/obj/machinery/door/airlock/engineering/glass{name="Engineering Storage"}
/obj/structure/cable
/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4
/obj/machinery/atmospherics/pipe/smart/manifold4w/scrubbers/hidden/layer2
/obj/effect/turf_decal/bot{dir=1}              <- or delivery, or tile/*/fourcorners
/obj/effect/mapping_helpers/airlock/access/all/engineering/engine_equipment
/turf/open/floor/iron
```
Variants: `access/any/...` (multiple allowed depts), `airlock/unres{dir}` on maint doors,
`airlock/cyclelink_helper{dir}` on paired doors, `/obj/effect/landmark/navigate_destination`
on wayfinding doors. Maint doors sit on plating; dark rooms use
`turf_decal/tile/neutral/fourcorners` under the door instead of bot.

**Window wall**: `/obj/effect/spawner/structure/window/reinforced` on
`/turf/open/floor/plating` (+cable if trunk passes). SM-grade: `.../window/reinforced/plasma`.
Lockdown-capable windows add `/obj/machinery/door/poddoor/preopen{id="Engineering"}` on the
same tile as the window spawner (jsR) or on airlock tiles with
`/obj/effect/turf_decal/caution/stand_clear` (hIC, iSR).

## 2. Decal language (where each mark goes)

- `stripes/line{dir}` — hazard edging. dir faces AWAY from the machinery row into the
  walkway; ring the perimeter of work zones, machine rows, and airlock aprons.
  `stripes/corner{dir}` at turns; diagonal dirs (5,6,9,10) = two-edge corners. In SM room
  they trace the entire inner walkway around the chamber.
- `delivery` (full-tile corner box) — under anything bolted/serviced: toolclosets, secure
  closets, vendors, SSUs, disposal bins, delivery doors, radiation closet, pump machines.
- `bot` / `bot{dir=1}` (small center square) — under racks, canisters, fueltanks, crates,
  portable pumps/scrubbers, vending in open floor.
- `caution/stand_clear` — under every blast/security poddoor.
- `tile/<color>{dir}` quarter-tiles — corridor trim (yellow = engineering side, paired with
  `tile/neutral` opposite). Full-room borders use `tile/<color>/half/contrasted{dir}` and
  `anticorner/contrasted`/`opposingcorners`/`fourcorners`. Colors are department ID: yellow
  (engineering), red (security checkpoint), blue (transit tube/minisat), green (garden),
  neutral fourcorners on iron/dark = formal room (CE office, tech storage, SMES room).
- `trimline/brown/filled/line + trimline/yellow/filled/warning` stacked same tile, same dir —
  cargo-delivery zone strip in break room (wAe/iSc/tSM). At the hallway disposaloutlet the
  variant is doubled `trimline/brown/warning` + `siding/yellow` (auU/lWE/toj).
- Maint flavor: `/obj/effect/decal/cleanable/dirt|cobweb`, `mapping_helpers/broken_floor`,
  `mapping_helpers/burnt_floor`, random trash/garbage spawners with spawn_scatter_radius.

## 3. Wall gear rhythm (per room checklist)

Every proper room carries, on wall-adjacent tiles as `/directional/<dir>` objects:
1 APC (`/obj/machinery/power/apc/auto_name/directional/X` — tile MUST also hold
`/obj/structure/cable`), 1 `airalarm/directional`, 1+ `firealarm/directional`,
1 `camera/directional{c_tag="Dept - Room"}`, 1 `/obj/item/radio/intercom/directional`,
`light_switch/directional` beside the door, `extinguisher_cabinet/directional` near exits.
Fill remaining wall slots with `newscaster`, `status_display/evac|ai`,
`requests_console/directional{department;name}` (+ its `mapping_helpers/requests_console/*`),
`sign/poster/official/random/directional`, `vending/wallmed/directional`.
Multiple wall items share one tile via pixel offsets: `light_switch{pixel_y=6}` +
`intercom{pixel_y=-10}` (dYx); stacked door buttons at pixel_y 6/-6 or 16/24 (eKE, hZJ).
High-drain rooms: `mapping_helpers/apc/cell_10k` on the SM room APC (dsJ).
Signage on walls is part of the turf stack: `/obj/structure/sign/warning/secure_area` etc.
listed on the `/turf/closed/wall/r_wall` tile itself (bGh, foi, yaG, gXI, bNb).

## 4. Lighting

- Big rooms/corridors: `light/directional/X` every ~4 tiles on opposing walls.
- Closets, storage, maint pockets: `light/small/directional/X` (one per pocket).
- Mood variants: `light/cold/directional` (transit tube), `light/small/dim/directional`
  (maint art corner), `light/floor` (carpet/theater).
- Emergency egress: light/small on airlock approach tiles.

## 5. Room recipes

**Engineering main (the "industrial" read).** Iron floor. What sells it: (a) perimeter
lined with equipment on delivery/bot decals — `suit_storage_unit/engine`,
`vending/engivend`, `vending/wardrobe/engi_wardrobe`, `vending/tool`,
`closet/toolcloset` (+meson glasses inside), `closet/secure_closet/engineering_personal|
electrical|welding`, `closet/firecloset`, `closet/radiation`,
`structure/reagent_dispensers/fueltank/large|watertank`, `portable_atmospherics/canister/
oxygen`, `structure/tank_dispenser`; (b) supply tables: stacks of sheets
(`stack/sheet/iron/fifty` x3 + glass x3 + crowbar + smart_metal_foam grenades + emproof
cells on one table — rxm), plasteel+rglass+yellow gloves (dao), cable coils + airlock
electronics + earmuffs (hWB), meson glasses x3 + pipe_dispenser x3 (fbq), cell_charger +
cell/high (jFb); (c) stripes/line ringing every machine row; (d) landmarks:
`landmark/start/station_engineer` on plain tiles, `holopad` +
`spawner/random/engineering/tracking_beacon` at room center.

**Power monitoring bay** (inside main): iron/dark + neutral/fourcorners; 2x
`power/smes/engineering` + `power/terminal` (terminal tile has stripes/line + cable);
`computer/station_alert/station_only`, `computer/atmos_alert/station_only`,
`modular_computer/preset/engineering`, `incident_display/delam/directional/north`;
glass-doored (`airlock/engineering/glass "Power Monitoring"` + bot decal).

**Secure storage** (poddoor vault): plating floor, `door/poddoor{id="Secure Storage"}`,
contents = 3x `machinery/field/generator`, 3x `power/emitter` (unwelded), `shieldgen` x2,
`portable_atmospherics/canister/plasma`, `closet/crate/engineering` stuffed with sheets/
electronics/gps (tOU), cobweb, `light/small`. Open button lives in CE office.

**CE office**: iron/dark rim (neutral/fourcorners) + plain iron center (neutral/half
decals). `airlock/command` + bot decal + light_switch on door tile (vjv); privacy: window
spawners + `poddoor/preopen{id="ceprivacy"}` (itl) + `button/door/directional/south{id=
"ceprivacy"}` on a rack tile. Kit: `suit_storage_unit/ce`, `secure_safe/directional/north`,
`keycard_auth/wall_mounted`, `closet/secure_closet/engineering_chief` + briefcase,
`pdapainter/engineering`, `modular_computer/preset/id`, `computer/apc_control`,
`computer/station_alert`, fax table, `filingcabinet/chestdrawer` + `mob/living/basic/
parrot/poly`, holopad, disposal bin + trunk, `chair/office/light{dir=1;pixel_y=3}` +
`landmark/start/chief_engineer`, telescreens (`telescreen/ce`, `telescreen/engine`,
`telescreen/entertainment`), 4 lockdown buttons stacked two per wall tile.

**Tech storage**: iron/dark + neutral/fourcorners everywhere. Body = parallel rows of
`/obj/structure/rack` + one `/obj/effect/spawner/random/techstorage/<dept>_all` each
(engineering_all, ai_all, command_all, security_all, service_all, medical_all, rnd_all,
tcomms_all, custom_shuttle); secure alcove behind `airlock/highsecurity "Secure Tech
Storage"` holds rnd_secure_all + aicard/reset-module/flash table (drm). Front tables:
apc+airlock electronics (aLU), screwdriver/wirecutters/multitool (xPo), cell_charger.
`vending/assist`, holopad, navigate_destination. Small lights only.

**Tcomms storage**: same dark scheme; tables each stacked with one subspace part family
in 3s/5s (ansible+crystal, filter x5, treatment x3, analyzer x3, transmitter+amplifier),
racks with telecomms circuitboards, holopad, delivery decal on door.

**Break room / foyer (public face)**: yellow half/contrasted band + stripes corners
framing the lobby; reception desk tile = `table/reinforced` + `door/window/left/
directional/east{name="Engineering Desk";req_access}` + firedoor + delivery decal +
`tile/yellow/fourcorners` + `desk_bell{pixel_x=-8}` (qro); flanked by fax table and
lockdown poddoors ("Engineering Security Doors" preopen + stand_clear). Amenities: coffee
+ cigarette vendors on bot decals, glass tables + donkpocket/snack/beverage random
spawners, stools, photocopier, `modular_computer/preset/cargochat/engineering` on the
brown/yellow trimline cargo strip, wallmed, kirbyplants at corners with stripes/corner.

**Engi security checkpoint** (3x5): red half/anticorner contrasted decals; `computer/
records/security`, recharger table + `reagent_dispensers/wall/peppertank/directional`,
geiger+screwdriver table, `closet/secure_closet/security/engine`, filingcabinet +
minisat telescreen, lockdown-button table, `airlock/security/glass` + red/fourcorners,
`landmark/start/depsec/engineering` x3, office chair + regular chairs.

**Transit tube room**: iron/dark, blue tile accents; `transit_tube/station/dispenser/
flipped{dir=1}` indoors, `transit_tube/horizontal` continuing through r_wall onto
`lattice/catwalk` tiles in space (each space tile: catwalk + tube + cable + supply pipe,
`window/reinforced/spawner` rows alongside — olO/pDV/opM); paired external airlocks with
`poddoor/preopen{id="transitlockdown"}` stacked on the airlock tile + triple access/any
helpers (bUB/jjC); emergency O2 table (quB), stripes/line either side of the space door.

## 6. Supermatter chamber — construction template

Concentric: **crystal cell -> plasma-glass ring -> pipe gallery (SM room) -> r_wall shell**.

- Core cell (area/station/engineering/supermatter, `/turf/open/floor/engine`):
  `power/supermatter_crystal/engine` center; `air_sensor/engine_chamber`;
  4x `components/unary/vent_pump/on{dir=1}` feeding in, 4x `vent_scrubber/on` pulling out,
  arranged N/S pairs beside the crystal row.
- Lightning defense inside the cell corners: `power/energy_accumulator/tesla_coil/anchored`
  and `power/energy_accumulator/grounding_rod/anchored`, each on a tile with cable +
  visible colored manifold + `window/reinforced/plasma/spawner/directional` (iSj, jAr,
  pTH, sIx) — the window spawner cages the coil.
- Shell: `/turf/closed/wall/r_wall` with warning signs baked into wall tiles
  (electric_shock, fire, no_smoking, secure_area). View slits =
  `spawner/structure/window/reinforced/plasma` gaps with
  `door/poddoor/shutters/radiation/preopen{id="engsm";name="Radiation Chamber Shutters"}`
  stacked on plating (jng/jwS/pKp/cJE). Control:
  `button/door/directional{id="engsm";req_access=list("engineering")}` in the gallery (bfi).
- Entry: E/W `door/airlock/engineering/glass/critical{heat_proof=1;name="Supermatter
  Chamber"}` + cyclelink_helper pair (koZ, srp) on floor/engine.
- Pipe gallery (supermatter/room): floor/engine walkway ringed with stripes/line; the
  cooling loop is drawn in **visible colored pipe**: cyan manifolds = cold loop, green =
  hot return, `manifold4w/scrubbers/visible` = waste line, orange = mix, yellow/visible in
  the dark-floor antechamber. `machinery/meter` sits directly on visible manifold tiles,
  including manifolds embedded in wall tiles for pass-through (kuH, qhX, cwB, xUW).
  Named binary pumps on stripes tiles document the loop: "Gas to Chamber", "Gas to Filter",
  "Cold Loop to Gas", "Gas to Cold Loop", "Mix to Gas", "Mix Bypass", "Engine Coolant
  Bypass", "Cooling Loop Bypass", "Atmos to Loop"; `components/trinary/filter/flipped/
  critical{filter_type=list(/datum/gas/nitrogen)}` on the filter bank.
- Space radiator: `pipe/heat_exchanging/junction` embedded in the plasma-window wall (eYd),
  then serpentine `pipe/heat_exchanging/simple{dir}` runs over `structure/lattice` /
  `lattice/catwalk` in area/space/nearstation, ending in `components/unary/passive_vent`
  (koB). The coil folds back and forth (see render, east edge).
- Emitter (laser) room: plating floor; 4x `power/emitter/welded` (dir toward crystal, cable
  under each) firing through the radiation-shutter slits; beam folded by
  `reflector/single/anchored{dir=9|10}`, `reflector/box/anchored{dir=8}`,
  `reflector/double/anchored{dir=5}`; own glass door "Laser Room" (voE).
- Gallery dressing: N2 + generic canisters on bot decals with `components/unary/
  portables_connector/visible{dir}`, 2x `thermomachine/freezer{dir=1}`, table with
  `tank/internals/emergency_oxygen/engi` x2 + breath masks (cyN), firecloset, loose
  wrench/crowbar, `incident_display/delam/directional` (also mounted in main + shared
  storage + CE telescreen), engine-network cameras `{network=list("ss13","engine")}`,
  airalarm with `mapping_helpers/airalarm/engine_access` + `link{chamber_id="engine"}` +
  `tlv_no_checks` (ihy).

## 7. Infrastructure routing rules

- Hidden by default: supply layer4 + scrubbers layer2 manifold4w on every serviced tile;
  smart pipes auto-join, so identical manifold stacks repeat tile after tile.
- Visible pipe is reserved for machine rooms (SM gallery, atmos edges, maint engine loop:
  orange `simple/orange/visible|hidden`) — color communicates function; transition to
  plain pipe via `/obj/machinery/atmospherics/pipe/color_adapter` (nCq).
- Layer crossings: `pipe/layer_manifold/supply|scrubbers/hidden` (quB, fKy).
- Walls pass pipe/cable: the pipe object simply sits on the wall turf's stack.
- Disposals: corridor spine of segments; branch at `disposalpipe/sorting/mail` +
  `mapping_helpers/mail_sorting/<dept>/<office>`; `junction/yjunction` at merges; ends are
  `trunk` + `disposal/bin` (or `bin/tagger`) or `disposaloutlet{name="Cargo Deliveries"}`
  firing through a window. Bot logistics: `navbeacon{codes_txt="delivery;dir=4"}` +
  `structure/plasticflaps/opaque` + bot decal (ojf); patrol navbeacons chain via
  `codes_txt="patrol;next_patrol=..."` in halls.
- Landmarks to sprinkle: `landmark/start/<job>`, `landmark/event_spawn` (1-2 per room),
  `landmark/blobstart` (maint), `landmark/navigate_destination` (doors/lobbies).

## 8. Maint fragment recipe

Plating + cable + supply layer4 only; walls plain `/turf/closed/wall`. Contents drawn
almost entirely from spawners: `spawner/random/structure/closet_maintenance|crate|grille|
chair_maintenance`, `spawner/random/maintenance` (+`/two`), `spawner/random/engineering/
tank|atmospherics_portable`, `spawner/random/trash/garbage{spawn_scatter_radius=1}`,
contraband posters; racks with hazard vests/fyellow gloves; broken/burnt floor helpers;
one `light/small` per pocket; firecloset + emcloset near externals; escape pod niche =
external airlock pair + cyclelink + `docking_port/stationary/escape_pod` in space +
`sign/warning/pods` on wall.

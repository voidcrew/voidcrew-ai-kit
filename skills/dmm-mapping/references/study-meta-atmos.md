# Study: MetaStation Atmospherics (main plant)

Source: MetaStation crop, 41 cols x 29 rows. Areas: `/area/station/engineering/atmos` (main plant),
`.../atmos/pumproom` (distro/waste staging), `.../atmos/storage/gas` (canister storage + front desk),
`.../atmospherics_engine` (HFR room), `/area/station/maintenance/disposal/incinerator` (turbine).
Atmos is the one department where VISIBLE pipe is the decoration: floors stay plain `iron`, and the
colored pipe runs ARE the room's graphic design. Every typepath below is verified from the dmm.

## 1. Big-picture layout grammar

- North-west: gas storage room (canisters, desk, blast doors). North-center: pumproom (distro loop).
- Center: a huge open `iron` floor "pipe field" where 6+ parallel horizontal mains run west-east,
  one main per tile row, so colors never fight for a tile (crossings use `bridge_pipe`).
- South edge: the gas chambers, one per gas, in a strip, separated from the plant by a windowed
  pump/filter gallery, a 1-tile window wall, and even a 1-tile open-space gap the pipes cross on lattice.
- Perimeter: dark-tile walkway ring with yellow trim; machines and wall gear live on the ring, the
  pipe field stays walkable and empty of furniture.

## 2. Pipe color language (literal paths)

All visible runs are `/obj/machinery/atmospherics/pipe/smart/simple/<color>/visible` (+`{dir=N}`),
manifolds `pipe/smart/manifold/<color>/visible`, 4-ways `pipe/smart/manifold4w/<color>/visible`,
crossings `pipe/bridge_pipe/<color>/visible`. Colors used and what they mean here:

| color | role in this map |
|---|---|
| `green` | "Pure" loop: filter outputs -> chamber injectors (runs inside the windowed gallery) |
| `yellow` | Chamber siphon returns / port-mix loop ("Mix to Ports", "Air to Ports" pumps sit on it) |
| `cyan` | Distro staging / airmix output ("Air to Distro", "Mix to Distro Staging") |
| `cyan` `/visible/layer5` | High-pressure fuel line to HFR ("Pure to Fuel Pipe") — its own layer so it overlays everything |
| `purple` | Waste feed to the filter train ("Mix to Filter", filters' input side) |
| `dark` | Unfiltered/aux mix line + incinerator/turbine plumbing, waste-release valve line |
| `orange` | Fuel/burn loop routed OUTSIDE on space catwalk (`/obj/structure/lattice/catwalk`) |
| `scrubbers` (red) | Waste mains; visible only inside atmos, `hidden/layer2` everywhere else |
| `supply` (blue) | Distro; visible only at the pumproom loop (`manifold4w/supply/visible/layer4`), else `hidden/layer4` |

Layer conventions (station-wide, keep these exact):
- Hidden distro: `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4`
- Hidden waste: `/obj/machinery/atmospherics/pipe/smart/manifold4w/scrubbers/hidden/layer2`
- Layer changes at a wall/turf: `/obj/machinery/atmospherics/pipe/layer_manifold/<color>/visible` (e.g. `layer_manifold/yellow/visible`, `layer_manifold/cyan/visible{dir=8}`)
- Vents: `components/unary/vent_pump/on/layer4`; scrubbers: `components/unary/vent_scrubber/on/layer2` — every machine room tile still gets the hidden layer2/layer4 manifolds underneath.

## 3. Gas chamber recipe (the signature pattern)

One chamber per gas, 2-3 tiles wide x 2 deep. Verified O2 example:

- Floor: `/turf/open/floor/engine/o2` (variants: `/n2`, `/co2`, `/plasma`, `/n2o`, `/air`, `/vacuum` for the mix tank)
- Shell: `/turf/closed/wall/r_wall`; viewing windows: `/obj/effect/spawner/structure/window/reinforced/plasma` on `/turf/open/floor/plating` (plain `window/reinforced` spawner for non-flammable gases)
- In-chamber, one each:
  - `/obj/machinery/air_sensor/oxygen_tank` (each gas has its own typepath: `nitrogen_tank`, `carbon_tank`, `plasma_tank`, `nitrous_tank`, `air_tank`, `mix_tank`)
  - `/obj/machinery/atmospherics/components/unary/outlet_injector/monitored/oxygen_input{dir=1}` (input; per-gas: `nitrogen_input`, `carbon_input`, `plasma_input`, `nitrous_input`, `air_input`, `mix_input`)
  - `/obj/machinery/atmospherics/components/unary/vent_pump/siphon/monitored/oxygen_output{dir=1}` (output; air tank uses `vent_pump/high_volume/siphon/monitored/air_output{dir=1}`)
  - one matching `/obj/machinery/portable_atmospherics/canister/oxygen` as flavor/emergency stock
  - `/obj/machinery/camera/directional/east{c_tag = "Atmospherics Tank - O2"}`
  - `/obj/machinery/light/small/directional/south`
- Feed pipes pierce the shell ON the wall/window tile, with a meter at the crossing:
  `/obj/machinery/meter` + `/obj/machinery/atmospherics/pipe/smart/simple/green/visible` on `/turf/closed/wall/r_wall`
  (named at important crossings: `meter{name = "Mixed Air Tank In"}`). Windows carry pipe too:
  green/yellow/cyan `simple/.../visible` + `/obj/effect/spawner/structure/window/reinforced` on plating.
- Remote control: `/obj/machinery/computer/atmos_control/oxygen_tank{dir=1}` back in the gallery row.

Minimal ship version (2x2): `floor/engine/air` + r_wall, one `air_sensor/air_tank`, one monitored
injector + one monitored siphon vent, meter-on-wall where the pipe exits, one window. Skip camera/canister.
The monitored triplet (sensor + injector + siphon) is what makes an atmos computer work — never drop it.

## 4. The pump/filter gallery row (color-coded manifold train)

A 1-tile-wide west-east glass gallery between pipe field and chambers. Per-gas vertical unit, 2-3
columns wide, every tile window-enclosed with `/obj/structure/window/spawner/directional/south`
(+`/east`,`/west` at unit ends). The three tile types, all on `/turf/open/floor/iron`:

1. Filter tile: `/obj/machinery/atmospherics/components/trinary/filter/atmos/o2{dir=4}`
   (per-gas: `/atmos/n2`, `/atmos/co2`, `/atmos/plasma`, `/atmos/n2o`; generic `/atmos/flipped{dir=4}`)
   + `/obj/effect/turf_decal/tile/blue/fourcorners` — the fourcorners tile color IS the gas label:
   O2=blue, N2=red, CO2=dark, plasma=purple, N2O=yellow, air=neutral, mix=brown.
2. Computer tile: `/obj/machinery/computer/atmos_control/oxygen_tank{dir=1}` + same fourcorners color
   + `/obj/machinery/atmospherics/pipe/smart/simple/green/visible{dir=4}` running under it + window south.
3. Pump tile: `/obj/machinery/atmospherics/pipe/bridge_pipe/green/visible{dir=4}` +
   `/obj/machinery/atmospherics/components/binary/pump{dir=1; name = "O2 to Pure"}` + fourcorners + windows.
   ALWAYS name pumps with flow semantics: "N2 to Pure", "CO2 to Pure", "Mix Outlet Pump", "Air to Mix",
   "Mix to Ports", "Waste to Filter", "Distro to Waste", "Pure to Fuel Pipe".

Maintenance access into the gallery: `/obj/machinery/door/window/left/directional/north{name = "Inner Pipe Access"; req_access = list("atmospherics")}` + `window/spawner/directional/east` + `/west` on the same tile.

Minimal ship version: collapse to ONE generic filter `components/trinary/filter/atmos/flipped{dir=4}`
+ one named pump per loop; keep the fourcorners color code and at least one "Inner Pipe Access"
windoor — the glass channel look survives at 3 tiles long.

## 5. Pipe field & bridge crossings

Horizontal mains are stacked one per row on plain `/turf/open/floor/iron`; vertical taps cross them
with `bridge_pipe`, two per tile when two runs cross: e.g. `/obj/machinery/atmospherics/pipe/bridge_pipe/cyan/visible` + `/obj/machinery/atmospherics/pipe/bridge_pipe/green/visible{dir=4}` on one tile.
Meters sit directly on manifold tiles in the open: `/obj/machinery/meter` + `manifold/yellow/visible{dir=1}`.
Sparse floor lights keep the field open: `/obj/machinery/light/floor` on pipe tiles (no walls nearby).
Airmix corner: `/obj/machinery/atmospherics/components/trinary/mixer/airmix{dir=4}` fed by pumps named
"O2 to Airmix" / "N2 to Airmix"; generic mixing uses `components/trinary/mixer{dir=4}`.

## 6. Pumproom (distro + waste staging)

Small side room, `iron` floor, checker accent (`/turf/open/floor/iron/checker`) at working wall.
Contents (all verified):
- Loop meters: `/obj/machinery/meter/monitored/distro_loop` on `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/visible` and `/obj/machinery/meter/monitored/waste_loop` on `manifold/scrubbers/visible{dir=8}`.
- Staging pumps: `components/binary/pump{dir=1; name="Distro Staging to Distro"}`, `{dir=8; name="Distro Staging to Filter"}`, `pump/on{dir=8; name="Air to Distro"}`, `pump/on{name="Waste to Filter"}`, `pump{dir=8; name="Distro to Waste"}`.
- Temperature: `/obj/machinery/atmospherics/components/unary/thermomachine/freezer` and `/heater/on` (dir + `initialize_directions = 8` when side-fed).
- Spawn point: `/obj/effect/landmark/start/atmospheric_technician`.
Minimal ship version: distro loop = 4 tiles of `supply/visible` + `meter/monitored/distro_loop` +
"to Distro" pump + one freezer; waste side = `scrubbers/visible` + `meter/monitored/waste_loop` + "Waste to Filter" pump.

## 7. Waste loop & space venting

- Red `scrubbers/visible` main rings the plant at walkway level; outside atmos it dives to `hidden/layer2`.
- Waste dump: `/obj/machinery/atmospherics/components/binary/valve/digital{dir=8; name = "Waste Release"}`
  on the dark line, exiting to `/obj/machinery/atmospherics/components/unary/passive_vent{dir=1}` on
  `/obj/structure/lattice` over `/turf/open/space/basic` (layer2 variant: `passive_vent/layer2`).
- External ports: `components/binary/pump/on{dir=4; name = "External Waste Ports to Filter"}`.
- Exterior fuel/aux runs ride `/obj/structure/lattice/catwalk` in `/area/space/nearstation`; an external
  buffer tank is `/obj/machinery/atmospherics/components/tank/air/layer4{dir=4}` on `plating/airless` with railings.

## 8. The central "pipe street" (heavy firedoor spine)

Where the layer5 fuel line + purple waste cross the main corridor, every corridor tile is:
`/turf/open/floor/iron/dark/textured` + `/obj/machinery/door/firedoor/heavy` + the pipes
(`simple/cyan/visible/layer5` + `simple/purple/visible`). A row of heavy firedoors over textured dark
floor reads instantly as "hazard corridor". Ship version: one `firedoor/heavy` + `iron/dark/textured`
tile wherever a fuel line crosses a walkway.

## 9. Decal language (hazard + trim)

- Perimeter ring: `/turf/open/floor/iron/dark` and `/turf/open/floor/iron/dark/corner{dir=1}` with
  `/obj/effect/turf_decal/tile/yellow{dir=8}` (or dir=4) — yellow-on-dark border strip around the plant.
- Machine bays get the double trimline pair, SAME dir on both:
  `/obj/effect/turf_decal/trimline/yellow/filled/line{dir=4}` + `/obj/effect/turf_decal/trimline/yellow/warning{dir=4}` (corner/end variants exist: `trimline/yellow/filled/end`).
- Canister parking: `/obj/effect/turf_decal/bot` (or `bot{dir=1}`, `bot/left`, `bot/right`) under every canister; staging squares marked by `/obj/effect/turf_decal/box/corners{dir=N}` at 4 corners, `/obj/effect/turf_decal/box` for single-tile.
- Doorway/edge hazard: `/obj/effect/turf_decal/stripes/line{dir=N}` and `stripes/corner{dir=N}`.
- Blast door approach: `/obj/effect/turf_decal/caution/stand_clear{dir=1}`; deliveries `/obj/effect/turf_decal/delivery` + `/obj/effect/turf_decal/loading_area`.
- Gas identity on floors: `tile/<color>/fourcorners` under machines (see §4), `tile/<color>/opposingcorners{dir=1}` for accent corners, `tile/neutral/half/contrasted{dir=N}` along the dark machine row.
- HFR chamber floor labels: `/obj/effect/turf_decal/box/white{color = "#52B4E9"}` (also `"#9FED58"`, `"#EFB341"`) + `/obj/effect/turf_decal/arrows/white{dir=4}` — recolored white decals as custom gas-port markers.
- Emergency shower nook: `/obj/machinery/shower/directional/south{name = "emergency shower"}` + `/obj/effect/turf_decal/trimline/blue/end` + `stripes/line{dir=10}`.

## 10. Wall gear rhythm & lighting

Standard cadence on the walkway ring, roughly one item per 2-3 wall tiles, never two on one tile face:
`/obj/machinery/airalarm/directional/*`, `/obj/machinery/firealarm/directional/*`,
`/obj/structure/extinguisher_cabinet/directional/*`, `/obj/item/radio/intercom/directional/*`,
`/obj/machinery/camera/directional/*{c_tag = "Atmospherics - <spot>"}`, `/obj/machinery/light_switch/directional/*`,
`/obj/machinery/power/apc/auto_name/directional/*` (+`/obj/structure/cable`), `/obj/machinery/button/door/directional/*{id=...; req_access = list("atmospherics")}`.
Lighting: main plant uses `/obj/machinery/light/no_nightlight/directional/*` (atmos never dims);
chambers/storage corners use `/obj/machinery/light/small/directional/*`; open pipe field uses
`/obj/machinery/light/floor`; exterior balcony `/obj/machinery/light/small/red/directional/west`.
Safety flavor: `/obj/machinery/suit_storage_unit/atmos`, `/obj/structure/closet/secure_closet/atmospherics`,
rack of `/obj/item/clothing/suit/hazardvest` + `/obj/item/clothing/mask/gas`, `/obj/structure/tank_dispenser`,
`/obj/structure/sign/warning/test_chamber`, `/obj/structure/sign/warning/no_smoking`, `/obj/structure/sign/warning/radiation`.

## 11. Gas storage room (front-of-house)

- Canister rows on `iron`: canister + `turf_decal/bot` + hidden supply/scrubbers pipe under, small light each end.
- Lockdown: every window/door line doubled with `/obj/machinery/door/poddoor/preopen{id = "atmos"; name = "Atmospherics Blast Door"}` over `/obj/effect/spawner/structure/window/reinforced`, triggered by `/obj/machinery/button/door/directional/north{id = "atmos"; name = "Atmospherics Lockdown"; req_access = list("atmospherics")}`.
- Public desk: `/obj/structure/table/reinforced` + `/obj/machinery/door/window/left/directional/south{name = "Atmospherics Desk"}` + firedoor + blast door + `/obj/structure/desk_bell{pixel_x = -8}` on one tile.
- MULE delivery: `/obj/structure/plasticflaps/opaque` + `/obj/machinery/navbeacon{codes_txt = "delivery;dir=2"; location = "Atmospherics"}` + blast door.
- Entry airlocks: `/obj/machinery/door/airlock/atmos{name = "Atmospherics"}` (or `/atmos/glass`) + `/obj/machinery/door/firedoor` + `/obj/effect/mapping_helpers/airlock/access/all/engineering/atmos`, over `/turf/open/floor/iron/checker` with `tile/yellow/opposingcorners{dir=1}` — checker floor marks thresholds.
- External cycling pair: `/obj/machinery/door/airlock/external` + `/obj/effect/mapping_helpers/airlock/cyclelink_helper_multi{cycle_id = "atmos_end_big_lad"}`, with `/obj/machinery/atmospherics/components/unary/airlock_pump/unbolt_only{dir=8}` and `/obj/structure/sign/warning/vacuum/external/directional/south` on the inside tile.

## 12. HFR room & turbine (briefly)

HFR room: `/turf/open/floor/iron/dark` ring around a `/turf/open/floor/engine` center square outlined by
`stripes/line` on all edges; shielding = `/obj/effect/spawner/structure/window/reinforced/plasma` +
`/obj/machinery/door/poddoor/shutters/radiation/preopen{id = "atmoshfr"}`, buttons
`button/door/directional/*{id = "atmoshfr"; name = "Radiation Shutters Control"}`; flat-pack machine on
tables (`/obj/item/hfr_box/core`, `/corner` x4, `/body/fuel_input` etc.); `/obj/structure/closet/radiation` at corners.
Turbine side: `/obj/machinery/computer/turbine_computer{mapping_id = "main_turbine"}`,
`/obj/machinery/button/ignition/incinerator/atmos` on the wall, `dark/visible` pipe + `components/trinary/filter/flipped/layer2{dir=8}` feeding it, dirt decals everywhere (`/obj/effect/decal/cleanable/dirt`) — maint zones are dirty, the plant proper is clean.

## 13. What makes it read "machine plant" (apply to ship rooms)

1. Plain bright `iron` floor; the COLORED PIPES are the artwork. No rugs, no furniture in the field.
2. One main per tile row, parallel, long straight runs; crossings only via `bridge_pipe`.
3. Dark+yellow-trim walkway ring around the field; machines face inward from the ring.
4. Everything monitored: meter on every wall crossing, named pumps, monitored sensor/injector/siphon triplets.
5. Glass everywhere — chambers, gallery, desk — you can always SEE the gas hardware.
6. Redundant hazard layering: trimline pair + stripes + bot + fourcorners can coexist on one tile.

### Minimal viable ship atmos room (~7x5 interior)
- 1 air chamber (§3 minimal, 2x2) + 1 waste/mix chamber (`floor/engine/vacuum`).
- 3-tile gallery: generic filter + "Waste to Filter" pump + `computer/atmos_control/air_tank{dir=1}`, windowed.
- 2 parallel mains (green pure, red waste visible) + cyan distro stub with `meter/monitored/distro_loop`.
- 1 freezer thermomachine, 2 canisters on `bot` decals, 1 `portables_connector/visible{dir=4}` + `box/corners`.
- Yellow-trim dark border on the door wall, `no_nightlight` lights, airalarm + firealarm + extinguisher, atmos airlock + firedoor over checker threshold.

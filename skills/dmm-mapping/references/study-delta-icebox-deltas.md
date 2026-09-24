# DeltaStation & IceBoxStation — layout deltas from MetaStation

Distilled 2026-07. ONLY differences from the Meta cookbooks: Delta's ring-plan, wide-hall
dressing and detached virology outpost; IceBox's outdoor-cold skin and multi-z stacking.

## DeltaStation deltas

What Delta does differently from Meta (shared patterns per study-index.md not repeated). Sources: whole-station render + crops delta_hall_central (fore hall/bridge/HoP/tcomms), delta_medbay, delta_virology.

### Whole-station composition: ring around a command island

- Delta is a near-square plate (~230 tiles) organized as a **rectilinear circuit of wide primary halls**
  around a central command core (bridge + council chamber + HoP office + tcomms) — traffic orbits the
  core instead of passing along one spine. Departments are outboard blocks on the ring's outer face; the
  wedge between block and hull is maintenance, so every department gets ring frontage + a maint back door.
- Long-range composition tricks in the render: **arrivals is a detached cross-shaped terminal** far west,
  joined by one thin gangway — a dramatic approach and a template for "outpost + pier" layouts. Cargo
  pierces the north edge as three parallel docking arms; satellites (virology, tcomms chamber, solars)
  hang off corners into space; recreation is a mid-plate plaza (courtyard greenery inside the ring).
- Meta touches a department to the hall at ~3 controlled points; Delta blocks present a whole storefront
  wall to the ring plus several doors — the wide ring absorbs the traffic.

### Wide-hall dressing (3-tile halls): keep lanes empty, carve bays, color the edges

- Cross-section of the fore central hall (crop): both edge rows carry **department-color quarter-tile
  lanes pointing down the hall** — `/obj/effect/turf_decal/tile/yellow{dir=1}` the length of one side,
  `/obj/effect/turf_decal/tile/blue` on the other, switching to `/obj/effect/turf_decal/tile/purple/fourcorners`
  + `stripes/line` where the science block starts. The center row is `tile/neutral/fourcorners` (or plain
  `tile/neutral` at edges) and carries the infrastructure: disposal trunk, `/obj/machinery/navbeacon{codes_txt="patrol;next_patrol=hall5"}`
  patrol chain, `landmark/start/hangover`. Meta bleeds color one tile at doors; Delta runs continuous
  colored guide-lanes so a 3-wide hall reads as two department frontages + a travel lane.
- **The travel lanes stay furniture-free.** All dressing goes into 1-tile alcoves cut into the hall wall:
  vending bay (`/obj/effect/spawner/random/vending/colavend` on `iron/dark` + `turf_decal/bot`),
  `/obj/machinery/photobooth` (+ `/obj/machinery/flasher/directional/east{id="hopflash"}`), disposal bin
  niche. Wall rhythm is status displays/intercoms/firealarms on the colored edge tiles;
  `/obj/machinery/light/floor` centerlines appear only in the dark-tile bridge lobby, not the iron halls.
- **Queue as architecture**: the HoP line is a 1-tile dark-floor lane (`/turf/open/floor/iron/dark/side`)
  between hall and desk, gated at both ends by
  `/obj/machinery/door/poddoor/shutters/preopen{id="hopline"; name="Queue Shutters"}` over
  `/obj/effect/turf_decal/loading_area` arrows, fed by `/obj/machinery/ticket_machine/directional/east`;
  `button/ticket_machine` + `button/photobooth` + queue/blast buttons mass at the HoP seat. Generalizes
  to any shop counter: build the queue INTO the public space and make it closable.
- Intersections: firedoor + paired `stripes/line` gaskets as on Meta, but Delta stacks **three
  `sign/directions/*` per corner tile** (pixel_y +8/0/-8, mixed dirs) at every ring junction — on a loop
  plan the signage does the wayfinding a spine does for free.
- Command island hardening (vs Meta): three abreast `door/airlock/command/glass` sharing
  `mapping_helpers/airlock/cyclelink_helper_multi{cycle_id="bridge-left"}` backed by
  `door/poddoor/preopen{id="bridgedoors"}`; command chair boxed by
  `door/window/brigdoor/right/directional/south{name="Command Chair"}` with blast buttons at the seat;
  separate carpet/wood council chamber skinned in `id="councilblast"` blast windows.

### Medbay: walk-in ER loop vs Meta's lobby-funnel-spine

- **Meta funnels: hall → lobby → foyer airlocks → internal spine. Delta has no lobby at all.** The
  treatment center is the front room: two `door/airlock/medical/glass{name="Medbay Treatment Center"}`
  with `mapping_helpers/airlock/unres` open straight off the hall, plus a third unres side door
  (`gvt`: `id_tag = "side_door_bolt"; name = "Medbay Side Entrance"` through the cryo room). Reception
  is a staffed desk, not a room: paramedic dispatch has `computer/records/medical`, `computer/crew`, and
  door buttons (`id="MedbayFoyer"; normaldoorcontrol=1` and `id="paramed_dispatch_desk"`) facing a
  sofa'd waiting nook. Lesson: high-urgency departments can be thoroughfares; control lives in shutters
  and desks rather than a buffer room.
- **Corridor is a loop, not a spine**: the `/area/station/medical/medbay` corridor rings a central
  storage island (medbay storage sits mid-plan, opened by windoor self-serve:
  `door/window/left/directional/north{name="Medkit Storage"}` + stacked medkits + a
  `mapping_helpers/airlock/red_alert_access` helper so the wall opens itself on red). Rooms hang off the
  loop's outer edge: treatment N, chemistry W, surgery+morgue S, cryo/psych/break E. Two circulation
  choices instead of Meta's one.
- **Color-splice inside a corridor**: the white loop runs blue trimline, but tiles fronting chemistry
  switch to `trimline/yellow/filled/line` — lane color announces the sub-department before the door does.
  Chemistry serves the loop through a one-tile desk
  (`door/window/right/directional/west{name="Chemistry Desk"; req_access=list("plumbing")}` + desk_bell).
- **Checkpoint as shared district office**: a full room (`/area/station/security/checkpoint/medical/medsci`)
  with `landmark/start/depsec/medical` and red fourcorners kit sits at the medbay/science seam, covering
  two departments — vs Meta's window-in-lobby checkpoint.
- Kit differences (all verified in crop):
  - **Turf-variant grammar replaces some decal grammar**: holopads/vents sit on `/turf/open/floor/iron/large`
    with `tile/neutral/full` (or `tile/green/full` in viro) instead of Meta's tinted `box/white`; morgue
    bays are `iron/dark/textured_half`/`smooth_half` turfs with `siding/thinplating/dark`; cryo machines
    on `iron/dark/textured_large`.
  - **Checkerboard = blue `tile/blue/opposingcorners`** (+ `siding/blue` edging) in storage and the CMO
    office — Meta used neutral/yellow checkers.
  - **Break room floor is `/turf/open/floor/iron/diagonal`** with `tile/red/diagonal_centre` +
    `tile/blue/diagonal_edge` — a two-department diagonal weave for a shared social room; new pattern.
  - Morgue upgrades: tray bays behind windows (`window/reinforced/spawner/directional/north` +
    `/obj/structure/bodycontainer/morgue/beeper_off` on textured_half with `trimline/neutral/warning`
    track), coroner office nook (`siding/dark_blue` + `tile/dark_blue/half/contrasted` desk behind corner
    windows), `mapping_helpers/dead_body_placer`, intake bed (`bed/medical/emergency` + iv_drip) — a
    dark_blue-coded workplace, not just cold storage.
  - Surgery wall line: `gZH` stacks `/obj/machinery/smartfridge/organ` + `door/poddoor/shutters/preopen{id="surgery_shutters"}`
    + firedoor on ONE tile — the appliance is a wall segment with its own shutter.
  - CMO quarters chain uses `mapping_helpers/airlock/cyclelink_helper_multi{cycle_id="CMO"}` +
    `id="cmoshutter"` window shutters — Delta cyclelinks interior sanctums, not just EVA locks.
  - Patient amenity tile: `closet/secure_closet/personal/patient` + mirror in the cryo/side-entrance
    room; cryo keeps Meta's visible-pipe rule (`manifold4w/cyan/visible`, `manifold4w/scrubbers/visible`).
- Departure lounge wraps medbay's south with `iron/dark/corner` trim and **interior glass planters**
  (`/turf/open/floor/grass` + `flora/bush/*/style_random` behind two directional reinforced windows) —
  1-tile gardens as hallway relief; the same move repeats inside virology with `siding/green` edging.

### Virology: the detached-outpost template

A semi-isolated pod bordered by space on two sides — directly reusable for detached outpost buildings:
- **Two controlled approaches**: a green-coded white corridor from medbay (own `disposalpipe/sorting/mail`
  + `mapping_helpers/mail_sorting/medbay/virology` junction, emcloset landing outside), and a maint back
  path whose hatches (`door/airlock/maintenance_hatch` + `mapping_helpers/airlock/unres{dir=8}`) are
  cyclelinked (`cycle_id = "viro-passthrough"`) — the maint route is also an interlock, not a bypass.
- **True cycled entry airlock** inside a station: exterior + interior `door/airlock/virology` pair with
  `autoclose = 0; frequency = 1449; id_tag = "virology_airlock_exterior"/"..._interior"`,
  `mapping_helpers/airlock/locked`, a wall `door_buttons/access_button` on each face and a
  `door_buttons/airlock_controller{idExterior=...; idInterior=...}` between them. The chamber between is
  a decon anteroom: `sink` + `mirror`, `shower/directional{name="emergency shower"}` on
  `/turf/open/floor/iron/textured`, and `closet/l3closet/virology` suit closets repeated at every exit.
- **Self-sufficiency kit** (checklist for any detached build): dorm/break room (two beds + `dresser` +
  `vending/wardrobe/viro_wardrobe` + microwave table, all outward windows on ONE
  `poddoor/shutters/preopen{id="viro_private_shutters"}` id with one button); own water
  (`reagent_dispensers/plumbed{name="virology water reservoir"}` on `iron/white/textured` + tinted
  `delivery/white{color="#52B4E9"}`); own air (`components/tank/air/layer4` + canister on
  `portables_connector`, framed by `box/white/corners{color="#52B4E9"}`, pressurized by
  `binary/pump/on{target_pressure=300}`); food, blood freezer crate, `computer/pandemic`,
  `smartfridge/chemistry/virology/preloaded` + wall virusfood dispenser.
- **Waste ejects to space**: two `disposal/bin` under `sign/warning/deathsposal` trunk to a
  `/obj/structure/disposaloutlet` on exterior airless plating (marked `turf_decal/box/corners`), plus a
  `passive_vent` — the satellite gets its own utility terminations instead of pipes home.
- Containment wing: per-patient cells behind `door/airlock/virology/glass{name="Virology Containment Cell"}`
  with `bed/medical/anchored` (anchored — patients can't barricade), iv drips, per-cell cameras on
  `network = list("ss13","medbay","virology")` (the satellite gets its own camera net), and a monkey pen
  with live `mob/living/carbon/human/species/monkey` spawns. Green trimline ring = Meta's blue system
  recolored; biohazard signs on every skin wall.

### Misc Delta-isms that generalize

- Tcomms server hall color-codes each rack by client department: `telecomms/server/presets/*` machines on
  `tile/purple|green|red|brown|blue/anticorner/contrasted` over `iron/*/telecomms` and
  `circuit/green/telecomms/mainframe` turfs, with visible `pipe/heat_exchanging/*` snaking to a freezer
  `thermomachine` cooling room — a machine hall reads as a legend of who it serves.
- `keycard_auth/wall_mounted` at desks; `plasticflaps/kitchen` as soft gaskets into the server chamber.

## IceBoxStation deltas

Studied vs Meta: whole-station renders z2/z3 + three crops (surface engineering z3, surface
medbay z3, and the below-deck z2 slab directly under medbay). Interior room grammar (infra
trio, wall-gear kit, decal language, dept trimlines) is identical to Meta — only planet-skin
and multi-z behavior documented here. All typepaths verified against the crops.

### 1. Overall plan: station-in-terrain vs free-floating

- z3 (surface) is a single compact contiguous blob — no space gaps, no radial arms. All
  departments share party walls; the "maint ring" is thin and internal. The footprint is
  organic (follows the cleared snowfield), not symmetric. Around the skin: an apron of
  cleared/authored snow, then trees/rock flora, then untouched biome.
- z2 (below-decks) is NOT a full second floor: it's scattered support blocks (morgue,
  chemistry, virology, disposals, lower maint) embedded in an ice-cave network, connected by
  cave tunnels and outdoor snow paths as much as by corridors. z1 is pure mining depths.
- The map edge and unbuilt z2 space is procedural: crops end in `/turf/closed/mineral/random/snow`
  (+`/high_chance`), `/turf/closed/wall/ice`, and `/turf/open/genturf/blue`
  (`/area/icemoon/underground/unexplored/rivers/deep/shoreline`). Rooms are carved into
  pre-"explored" areas (`/area/icemoon/underground/explored`); everything beyond seeds at runtime.
- Departments that get surface (z3) access: everything public. What goes downstairs is
  back-of-house: the dead, the hazardous, the smelly (morgue, chem production, virology,
  disposals). Surface engineering keeps the SM + SMES up top because its radiator needs sky.

### 2. Outdoor-cold treatment (the planet-outpost kit)

**Turf vocabulary, inside → out:** station floor → `/turf/open/floor/plating` (airlock
tile) → `/turf/open/floor/plating/snowed/smoothed/icemoon` (maintained outdoor walkway) →
`/turf/open/floor/plating/snowed/icemoon` (older/edge plating being reclaimed by snow) →
`/turf/open/misc/asteroid/snow/icemoon` (natural ground). Area outside is
`/area/icemoon/surface/outdoors/nospawn` (z3) or `/area/icemoon/underground/explored` (z2 caves).

**Snow-encroachment decals:** `/obj/effect/turf_decal/weather/snow/corner{dir}` sits ON the
snowed-plating tiles where path meets deep snow — one or two corners per boundary tile (tiles
bbS, dHG stack two opposing corners). This is IceBox's replacement for Meta's siding grammar
at the building skin: snow visually "spills" onto the pavement instead of a clean material seam.

**Exterior doors are space-grade, doubled, on plating:** every surface exit is a pair of
`/obj/machinery/door/airlock/external{name="Engineering External Access"}` +
`/obj/effect/mapping_helpers/airlock/cyclelink_helper{dir}` + dept access helper, each on bare
`/turf/open/floor/plating` — i.e. the full space-airlock chain even though outside is walkable.
Multi-door junctions use `cyclelink_helper_multi{cycle_id="chem-morgue-airlock"}` (z2 morgue).
Shared-exterior doors stack multiple `access/any/...` helpers (e.g. `access/any/medical/maintenance`
+ `access/any/engineering/external` on the same z2 external). Pairs are named Internal/External
("Internal Airlock"/"External Airlock" at the atmos pumproom, medbay crop). Every dept wing gets
its own external pair; engineering alone has three plus "Escape Pod Four" (escape pods survive
on a planet map).

**Cold-proofing conventions at every skin penetration:** `/obj/structure/sign/warning/cold_temp`
baked into the wall turf beside externals (tile ctt); `/obj/structure/closet/emcloset/anchored`
+ `/obj/machinery/light/small/directional/*` in the airlock antechamber; winter coats seeded in
dept closets (`/obj/item/clothing/suit/hooded/wintercoat/engineering` inside
`closet/secure_closet/engineering_personal`, tile dva). Indoors near cold leaks:
`/obj/machinery/space_heater` + cold_temp sign on plating rooms that border ice (z2 morgue hwB).

**Outdoor demarcation is fencing, not stripes:** `/obj/structure/fence{dir}`, `fence/corner`,
`fence/post`, `fence/door` (+`/opened`), `fence/cut/large` (authored breach) run along snow
paths and around hazard yards. Decal stripes stop at the wall line; outside, fences do the work.

**Outdoor lighting/wayfinding:** wall-mount `light/small/directional/*` on exterior walls
facing the path (riT: light/small on a snowed tile), plus `/obj/structure/marker_beacon/burgundy
{name="landing marker"}` free-standing in the dark caves (z2). Flavor: `flora/tree/pine/style_random`,
`flora/rock/icy/style_random`, and a cave campsite `/obj/structure/bonfire` +
`/obj/item/melee/roastingstick` (z2) — outdoor set-dressing replaces maint clutter.

**Industry goes outside:** the SM cooling radiator is not a space serpentine — it exits through
the wall and folds across the snow: `/obj/machinery/atmospherics/pipe/heat_exchanging/simple{dir}`
laid on `/turf/open/misc/asteroid/snow/icemoon` and `plating/snowed/smoothed/icemoon`, ending in
`components/unary/passive_vent` on snowed plating (gAs), the yard fenced with `fence`/`fence/post`
and warning signs on posts (`sign/warning/fire/directional/north` planted on a snow tile, aMI;
`sign/warning/secure_area{pixel_y=32}` on snow, bed). Ordinary visible gas lines also cross open
snow (`pipe/smart/simple/green/visible` on snowed plating, fyD) — utilities are surface-run, weatherproofing implied not modeled.

### 3. Multi-z design (medbay z3 over morgue/chem/viro z2, same footprint)

- **Public face up, service organs down, tile-for-tile:** treatment center/lobby/pharmacy/CMO/
  break room/med checkpoint on z3 sit directly over chemistry, morgue, virology, and
  `/area/station/maintenance/department/medical/*` on z2. Chemistry is under the pharmacy wing,
  morgue under the aft wing, both within the parent department's walls.
- **Ladders are the workhorse, named and secured:** `/obj/structure/ladder{name="chemistry lab
  access"}` top-side pairs with the same-keyed ladder below; the z3 tile adds a windoor gate
  (`door/window/left/directional/south{name="Morgue Access Hatch";req_access=list("medical")}`,
  or right/east variant; chemistry's uses `req_access=list("plumbing")`) + `turf_decal/stripes/end`
  + `light/small/dim/directional` — a one-tile secured hatch, not a stairwell room. A second pair
  ("upper dispenser access") on `stripes/box` links chemistry z2 to the treatment-center dispenser
  platform z3. Unnamed bare ladders on plating connect the maint layers (hkI, qyY, wTr).
- **Stairs where traffic is public:** `/obj/structure/stairs/east|south` on
  `/turf/open/floor/iron/stairs/medium{dir}` (z2 morgue, chemistry, virology) — 2-wide runs
  rising to z3, with plain `iron/stairs/*` turfs as the landing ramp (engineering lobby uses
  `iron/stairs/left|right{dir=4}` the same way).
- **Atrium holes:** z3 medbay has scattered `/turf/open/openspace` tiles (lobby, treatment
  center, aft) looking down into z2; each carries `/obj/effect/landmark/firealarm_sanity`
  (and can still hold wall signage, e.g. `sign/warning/no_smoking/circle/directional/north` on
  cTm). The z2 side uses `/turf/open/openspace/icemoon/keep_below` where cave layers must not
  merge. Openspace doubles as light/sight well — no railing kit in these crops.
- **Vertical utilities get a dedicated riser shaft** in dept maint
  (`/area/station/maintenance/department/medical/central`): `/obj/machinery/atmospherics/pipe/
  multiz/supply/visible/layer4{color="#0000ff";name="Supply multi deck pipe adapter"}` +
  `pipe/multiz/scrubbers/visible/layer2{color="#ff0000"}` on stripes-lined plating, beside
  `/obj/structure/cable/multilayer/multiz` (also dropped loose under the engineering lobby, cPg).
  Risers are visible + recolored — the vertical hop is documented like Meta documents the SM loop.
- **Gravity chutes:** `/obj/structure/disposalpipe/trunk/multiz/down` under a z3 disposal bin
  renamed `{name="corpse disposal";desc="...leads to the morgue."}` (qAr) — bodies drop a level;
  two more multiz trunks feed chem/maint. Cheap, flavorful inter-deck logistics with zero shaft cost.
- **Below-decks rooms open straight into the caves:** chemistry z2 has exterior window walls
  (`spawner/structure/window/hollow/reinforced/middle|end`) backed by `door/poddoor/shutters/
  preopen{id="chemistry_lower_shutters";name="Chemistry Exterior Shutters"}`; the morgue's
  externals ("Graveyard Access", coroner access) exit to an authored outdoor graveyard —
  `/area/icemoon/underground/explored/graveyard`, `/turf/open/misc/dirt{initial_gas_mix=
  "ICEMOON_ATMOS"}` + snowed plating + `wall/ice`, ringed by fence pieces. Below-deck virology
  hides a grow-room oasis: `/turf/open/floor/grass` + jungle flora + live
  `/mob/living/carbon/human/species/monkey` + `light/floor` lamps — a Meta-style "personality
  room" done with biome contrast instead of furniture.

### 4. Engineering deltas given the planet

- Same room kit as Meta (SM concentric template, SMES bay, CE office with `ceprivacy` shutter,
  tech/tcomms storage) but compressed: `engine_smes` is one merged bay holding SMES + PACMAN
  (`power/port_gen/pacman`) + `tank_dispenser` + the field-generator secure store behind
  `door/poddoor{id="engstorage";name="Engineering Secure Storage Lockdown"}` — Meta's three
  rooms in one.
- The SM chamber sits flush against the station edge; its radiation-shutter slits and radiator
  face outdoors (snow) rather than space. Lockdown is the same `poddoor/preopen{id="Engineering"}`
  pair, but on `delivery` decals instead of stand_clear (gBd, gCX).
- Engineering lobby is also the vertical hub: interior stair ramp (`iron/stairs/left|right`),
  multiz cable drop (cPg), holopad — circulation down, not out.
- No solars, no space maint loop: the escape-pod niche opens onto snow, and maint externals use
  the same planet airlock chain as everything else.

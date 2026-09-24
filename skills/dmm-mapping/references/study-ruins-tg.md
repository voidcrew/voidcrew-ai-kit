# tg ruins design study — space, lavaland, ice

Distilled 2026-07 from 13 human-made tg ruins (6 space, 6 lavaland, 1 ice). How ruins
avoid box silhouettes, treat template edges, tell stories with no NPCs, and gate loot.
Read with study-index.md (universal rules) and density-rubric.md (small-maps bands).

## Space ruins

Six human-made SpaceRuins studied: abandonedteleporter (tiny), clericden (small themed), abandonedzoo (medium), allamericandiner (medium, strong theming), bigderelict1 (large wreck), caravanambush (large multi-ship battle). Everything below is NEW relative to the station cookbooks — silhouette, vacuum edges, and no-NPC storytelling.

### Per-ruin: what each one teaches

**abandonedteleporter** — the minimum viable ruin (~9x8 walls). Silhouette: an irregular blob, not a rectangle — the wall line steps in/out by a tile on every side, one corner is eaten (a `/obj/structure/girder` stands where wall should be, floor continues past the wall line into space). Edge: `/turf/template_noop` everywhere outside, with a halo of single `/obj/structure/lattice` tiles trailing off the hull like debris. The entrance is a full kit: `/obj/machinery/door/airlock/external/ruin` + `/obj/effect/mapping_helpers/airlock/cyclelink_helper` flanked by `/obj/effect/spawner/structure/window/hollow/reinforced/end` making a tiny docking vestibule. Story in ~6 objects: `/obj/structure/frame/computer` (stripped console) next to intact `/obj/machinery/teleport/hub`, `/obj/effect/decal/cleanable/blood/gibs/robot_debris/old` + `blood/oil` (a robot died here), `/obj/item/shard` + `/obj/item/electronics/apc` (scavenged walls), dirt decals, and the payoff crate `"z"`: a plain `/obj/structure/closet/crate` holding `/obj/item/aicard` + `/obj/item/circuitboard/computer/teleporter` + tools — the loot IS the repair kit for the ruin's own gimmick. Also `/obj/effect/spawner/random/structure/crate_abandoned` for authored randomness and `/obj/item/gps/spaceruin` in a closet (every ruin hides one as the "you found it" beacon).

**clericden** — themed interior wrapped in an asteroid shell. Silhouette: the rectangular chapel is embedded in a ragged ring of `/turf/closed/mineral/random` and `/turf/open/misc/asteroid/airless`, so the outline players see is rock, not walls. Rust variance: walls alternate `/turf/closed/wall` and `/turf/closed/wall/rust` tile-by-tile. Breach grammar: one window slot replaced by `/obj/structure/grille/broken` + `/obj/structure/barricade/wooden/crude` + `/obj/effect/decal/cleanable/glass` — boarded-up after an attack. Storytelling is a directional trail: `/obj/effect/decal/cleanable/blood/tracks` and `blood/footprints` run in a line up the carpet aisle to the altar, `/obj/effect/decal/remains/human` + `/obj/effect/decal/cleanable/shreds` mark the dead congregation, `/obj/item/paper/fluff/ruins/clericsden/warning` sits ON a remains tile and `.../contact` in a side alcove (paper-on-corpse = lore delivery). Risk is co-located with story: `/obj/structure/trap/cult` sits invisibly on the SAME tiles as the remains and the loot (`/obj/item/disk/design_disk/cleric_mace` shares a tile with remains + shreds + trap), plus live `/mob/living/basic/construct/proteon` inside and outside. Loot ramp: `/obj/item/melee/cleric_mace` on a fancy table in the open, the design disk trapped. Amenity kit for airless ruins: `/obj/structure/rack` + `/obj/item/tank/internals/emergency_oxygen` + `/obj/item/clothing/mask/breath` just inside the door.

**abandonedzoo** — silhouette by disconnected modules: a central cross-shaped lab with FOUR detached corner pens, connected only by `/obj/machinery/power/shieldwallgen/unlocked/anchored` + `/obj/effect/spawner/structure/window/reinforced` cage walls. Each pen is a different biome/state (asteroid pen with `/mob/living/basic/mining/basilisk`, grass pen with bees, water-plant pen with carp, and one BREACHED pen overgrown with `/obj/structure/alien/weeds`, `/obj/structure/alien/resin/wall`, `/obj/item/clothing/mask/facehugger/dead`). The breached pen is the story: its cage line degrades outward through `/obj/structure/grille` + `/obj/item/shard` → `/obj/structure/grille/broken` → bare `/obj/structure/lattice` and a loose `/obj/item/shard` on template_noop — a directional explosion in still life. Dereliction: `/obj/machinery/power/apc/worn_out` + `/obj/effect/mapping_helpers/apc/unlocked`, `/obj/structure/frame/machine`, `/obj/machinery/light/broken/directional/north`, `/obj/machinery/light/floor/broken`, and a repair-in-progress vignette (`/obj/item/wirecutters` + `/obj/item/stack/tile/iron/base` + `/obj/item/stack/cable_coil/cut` on exposed plating). Infrastructure is real: a disposals pipe runs through the wall to an exterior `/obj/structure/disposaloutlet` dumping into space. Loot = the lab benches themselves (`/obj/item/gun/energy/floragun`, `/obj/item/reagent_containers/cup/bottle/random_virus`, surgery set), guarded only by geography (behind two `/obj/machinery/door/airlock/highsecurity` "Bio Containment" doors with science access helpers).

**allamericandiner** — a functioning time-capsule, "abandoned yesterday". Silhouette: the diner block sits INSIDE an asteroid (`/turf/closed/mineral/random/low_chance` wraps two sides) with an exterior patio scene — `/obj/structure/table/wood` on open asteroid with `/obj/effect/spawner/random/food_or_drink/booze`, a `/obj/structure/closet/crate/trashcart/filled`, the gag closet `"CHAIRS"` full of `/obj/item/chair/plastic`, and a freestanding `/obj/structure/billboard/american_diner` several tiles away on bare asteroid — the sign IS the silhouette-breaker and the advertisement. Approach path: `/obj/structure/lattice/catwalk` walkways with `/obj/structure/marker_beacon/teal` / `fuchsia` / `burgundy` marking the dock like runway lights. Entrance: double `/obj/machinery/door/airlock/external/glass/ruin` + `/obj/structure/fans/tiny` (atmos holder) + `/obj/effect/mapping_helpers/airlock/cyclelink_helper_multi` with a shared `cycle_id`. Interior is full MetaStation-grade density (booth kit = sofa corners + `/obj/structure/window/reinforced/tinted/spawner`, trimline ring, bot decals) with dereliction expressed almost entirely by ONE decal: `/obj/effect/decal/cleanable/dirt` on maybe a third of floor tiles, plus trash items (`/obj/item/trash/cheesie`, `/obj/item/trash/popcorn/salty`) pixel-nudged on tables. Lighting mood: `/obj/machinery/light/dim/directional/*` variants throughout — dim, not broken. Loot: EVA kit by the door (`/obj/machinery/suit_storage_unit/open` x4 on bot decals, `/obj/structure/tank_dispenser/oxygen`), boss office behind `/obj/machinery/door/airlock/command` + access helper (cigars, whiskey, `/obj/machinery/power/rtg/advanced` in the back room), and a `/obj/effect/spawner/structure/electrified_grille` guarding the power room. Fluff paper again: `/obj/item/paper/fluff/ruins/allamericandiner` inside a deepfryer tile.

**bigderelict1** — large asteroid outpost + docked shuttle, overrun by "creatures". Silhouette: three wall materials read as three structures (station `/turf/closed/wall`, shuttle `/turf/closed/wall/mineral/titanium`, asteroid `/turf/closed/mineral/random`), fused by an asteroid cave chewed through the middle. The infestation is a gradient you walk INTO: clean cargo bay → scattered `/obj/structure/alien/weeds/creature` → weed carpet + `/obj/structure/glowshroom/single` (bioluminescent lighting replaces tube lights) → `/obj/structure/alien/resin/wall/creature` nest with `/obj/structure/alien/gelpod`s and live `/mob/living/basic/creature/hatchling` + renamed `/mob/living/basic/creature` ("Awh, it's so sm-OH GOD, WHAT THE FUCK."). Battle forensics, the best in class: dried blood TRAILS are `/obj/effect/decal/cleanable/blood/old` with `icon_state = "trails_1"` renamed "dried blood trail" and dir-ed tile-by-tile so the drag marks flow down corridors; `/obj/item/ammo_casing/c45` renamed "spent bullet casing" scattered along the firing line; a dropped `/obj/item/gun/ballistic/automatic/pistol/m1911{spawnwithmagazine = 0}` (empty gun = they ran dry); `/obj/effect/mob_spawn/corpse/human/nanotrasensoldier{outfit_override}` with `/obj/item/paper/crumpled/ruins/bigderelict1/coward` under him; `/obj/effect/gibspawner/human` where someone didn't make it. Breach grammar: `/obj/structure/door_assembly/door_assembly_mai{density = 0; name = "pried-open airlock"; desc = "...Scratch marks..."}` — a non-functional door frame you walk through — and a floor turf reskinned as `"melted wall"` (`icon_state = "wall_thermite"`) where the creatures burned through. Loot: cargo storage room of crates on `/obj/effect/turf_decal/delivery` (mix of literal stacks and `/obj/effect/spawner/random/exotic/technology` / `exotic/tool`), two `/obj/structure/closet/crate/secure/loot`, best gear deepest in the nest. Power is dead by helper: `/obj/effect/mapping_helpers/apc/no_charge` on every APC.

**caravanambush** — a battle SCENE, not a building: three mapped wrecks (two freighters + a plastitanium fighter) drift far apart with `/obj/docking_port/stationary{roundstart_template = /datum/map_template/shuttle/ruin/...}` markers spawning four MORE intact ships (pirate_cutter, syndicate_dropship, syndicate_fighter_shiv, caravan_victim) at load — the composition is mostly empty space. Debris field carries the silhouette: loose items directly on `/turf/template_noop` between ships — `/obj/structure/girder/displaced`, `/obj/item/stack/sheet/mineral/plastitanium`, `/obj/item/stack/rods`, `/obj/item/shard`, `/obj/item/wallframe/camera`, `/obj/structure/broken_flooring/pile/directional/west` (and `singular`/`plating` variants) on bare lattice, plus `/mob/living/basic/carp` grazing the wreckage. Hull bites: wall lines simply stop; `/obj/effect/mapping_helpers/broken_floor` and `burnt_floor` chew the deck; `/obj/machinery/door/poddoor/preopen` = blast doors frozen open mid-fight; `/obj/structure/door_assembly/door_assembly_com{density = 0; name = "broken airlock"}` again. Combat population: `/mob/living/basic/trooper/pirate/ranged/space{environment_smash = 0}` standing IN the wrecks and on exterior catwalks, `/mob/living/basic/trooper/syndicate/ranged/smg/space` and `.../shotgun/space/stormtrooper` defending the richer freighter; `/obj/effect/mob_spawn/corpse/human/cargo_tech` slumped in a chair with `/obj/effect/decal/cleanable/blood`. Loot matches the fiction: cargo holds of `/obj/structure/closet/crate/secure/weapon` / `secure/gear` / `secure/plasma` on `bot_white` decals and `/obj/effect/turf_decal/box/white/corners` cargo-grid corners — each crate holds ONE good literal item (retro laser, grenade launcher, mech plasma cutter, money via `/obj/effect/spawner/random/entertainment/money_large`), guarded by the live troopers. Cold-but-pressurized rooms use `initial_gas_mix = "TEMP=2.7"` on normal floors; everything else is `/airless` floor variants.

### Cross-cutting recipes

**Silhouette checklist** (every ruin does ≥2): (1) step the wall line in/out; never a clean rectangle; (2) wrap or abut with `/turf/closed/mineral/random` asteroid so rock breaks the outline; (3) detach something — a billboard, corner pens, a second ship, an exterior table scene; (4) trail debris into space: lattice singles, catwalks, shards/rods/sheets sitting on `template_noop`; (5) for wrecks, delete wall runs and let floor/`broken_flooring` bleed past the hull.

**Vacuum edge kit**: outside = `/turf/template_noop` + `/area/template_noop` (or `/area/ruin/space` when an object must sit "in space"). Interior floors are `/airless` variants (`plating/airless`, `iron/dark/airless`, `carpet/airless` — carpet has one!) unless the ruin holds air (`/area/ruin/space/has_grav/...` + normal turfs + `fans/tiny` or cycled double airlocks at the skin). Entrances: `/obj/machinery/door/airlock/external/ruin` + `cyclelink_helper` (or `cyclelink_helper_multi` + `cycle_id` for double-door locks). Breaches, in escalating violence: `/obj/structure/grille/broken` → `/obj/structure/girder` / `girder/displaced` → non-dense `/obj/structure/door_assembly/*` renamed ("pried-open airlock") → `mapping_helpers/broken_floor`/`burnt_floor` → reskinned melted-wall turf.

**Storytelling formula** — a legible ruin scene is: (corpse or remains) + (directional decal trail leading to it) + (dropped tool/weapon, ideally spent: empty gun, casings, shards) + (one paper: `/obj/item/paper/fluff/ruins/...` or `/obj/item/paper/crumpled/ruins/...`, placed ON the corpse/machine) + (the thing that did it, dead or alive: dead facehugger, cult trap, hatchlings, troopers). Corpses via `/obj/effect/mob_spawn/corpse/human/*` (with `outfit_override` for wounds/theft), `/obj/effect/decal/remains/human` for old deaths, `/obj/effect/gibspawner/human` for violent ones. Trails: `blood/tracks`+`footprints` (fresh), `blood/old{icon_state="trails_1"}` dir-ed per tile (dried drag marks), `blood/oil`+`robot_debris/old` (robot casualty).

**Loot gating, observed hierarchy**: free amenities at the skin (O2 rack, EVA suits, GPS `/obj/item/gps/spaceruin` — always present, usually tucked in a closet/table); mid loot in the open but inside the danger zone; best item shares a tile with the trap/mob/nest (cleric disk on a cult trap, secure crates behind stormtroopers, `closet/crate/secure/loot` in the weeds). Spawners (`spawner/random/exotic/*`, `crate_abandoned`, `maintenance`, `money_large`) mix ~50/50 with authored literal items — signature loot is always literal.

**Dereliction density**: rubric holds. The diner proves dereliction can be ONE technique (dirt decal on ~1/3 of tiles + dim lights) over a fully-furnished room; bigderelict/caravan instead stack 1-3 `cleanable/dirt` per tile plus broken-floor helpers on ~1/4 of tiles. Sparse plating boxes (teleporter) still average ~1 story object per open tile. Depower via helpers, not missing machines: `apc/no_charge`, `apc/worn_out` + `apc/unlocked`; light with `light/small`, `light/dim`, `light/broken`, `light/floor/broken`, or diegetic sources (glowshroom, bonfire, `light_prism`, marker beacons outside).

## Lavaland & ice ruins

Seven human-made planetary ruins (6 LavaRuins + 1 IceRuin). These answer questions the
station studies can't: how a structure sits in open terrain, how to tell a story with no
live NPCs, and how loot is gated on a map with no doors between you and it.

### Per-ruin: what each teaches

**survivalpod** (11x10, tiny) — the minimum viable planetary ruin: one 5x5 pod on a 2-3
tile basalt apron, `template_noop` trimming the corners so the footprint lands as an
organic blob, not a stamp. The terrain IS in the template (`/turf/open/misc/asteroid/basalt/lava_land_surface`
under `/area/lavaland/surface/outdoors`), guaranteeing the doorstep composition. The whole
story is a blood trail: directional `/obj/effect/decal/cleanable/blood/footprints` runs from a
`/obj/effect/mob_spawn/corpse/goliath` outside, across the apron, through the airlock to a
`/obj/effect/mob_spawn/corpse/human/miner/explorer` (with `brute_damage = 150; oxy_damage = 50`
set inline), a dropped `/obj/item/pickaxe` on a blood pool, and one
`/obj/machinery/light/small/broken/directional/east`. Five objects, complete narrative.
Exterior signage is baked into the walls: `/obj/effect/turf_decal/mining/survival` decals
placed ON `/turf/closed/wall/mineral/titanium/survival/pod` tiles, one per face.

**hermit** (small, inhabited) — lived-in poverty grammar plus the cave-carve trick: the
garden's "walls" are natural rock — `/turf/closed/mineral/volcanic/lava_land_surface`
assigned to `/area/ruin/powered` — so the home reads as dug out of the mountain, with
`/turf/closed/wall/mineral/iron` plugging only the gaps. "Someone lives here" is a specific
object set: `/obj/machinery/hydroponics/soil` plots, `/obj/structure/water_source/puddle`
with a `/obj/item/reagent_containers/cup/bucket` beside it, a rack of seeds
(`/obj/item/seeds/reishi`, `/obj/item/seeds/plump` x2), `/obj/structure/glowshroom/single`
for light, `/obj/machinery/smartfridge/survival_pod/preloaded`, and the resident as
`/obj/effect/mob_spawn/ghost_role/human/hermit`. Floor is cheap re-theming:
`/turf/open/misc/asteroid{name = "dirt"}` — a rename, not a new turf. The origin story is
spatial: a crashed one-seat escape pod (titanium walls + `/obj/machinery/power/shuttle_engine/propulsion/burst`
+ one chair) sits detached at the template's far corner — the walk between wreck and
homestead tells you what happened.

**crashsite** (crash scene) — disaster as scattered composition. The ship exists as two
separated cockpit fragments (engine walls, `/obj/structure/girder`, window spawners) with a
debris fan between: `/obj/effect/decal/cleanable/rubble` and
`/obj/effect/decal/cleanable/glass/titanium` tiles carrying loose
`/obj/item/stack/sheet/mineral/titanium` — wreckage is decal + salvage stack, repeated.
Three deployed 5x5 survival-pod capsules form the survivors' camp, plus a
`/obj/structure/bonfire/prelit` and a fishing vignette at a
`/turf/open/water/hot_spring/lavaland_atmos`: `/obj/structure/chair/plastic` facing the
water, `/obj/item/book/manual/fish_catalog`, `/obj/item/storage/toolbox/fishing`,
`/obj/item/bait_can/worm/premium`. They settled in — then the corpses (engineer and cook
still IN shuttle chairs, `/obj/effect/mob_spawn/corpse/human/miner` by the pod) and two live
`/mob/living/basic/mining/goliath` (one `/ancient`) in the open yard finish the story. The
reward, a loose `/obj/item/gun/energy/recharge/kinetic_accelerator`, lies on open ground
directly beside a goliath — loot gated purely by mob adjacency. Perimeter is a crater bowl
of `/turf/closed/mineral/volcanic/lava_land_surface` included in the template.

**seed_vault** (loot vault) — the fortress pattern. `/turf/closed/wall/r_wall` shell, and
loot rooms floored in `/turf/open/floor/vault` behind `/obj/machinery/door/airlock/vault`
pairs with `/obj/effect/mapping_helpers/airlock/cyclelink_helper` — a real airlock-cycle
gate, plus `/obj/machinery/door/airlock/external/ruin` at the skin. Floor material encodes
value: freezer corridor spine, iron/dark work rooms, vault floor = prize rooms (floraguns
pixel-stacked on one table, `/obj/item/reagent_containers/cup/beaker/bluespace` x4,
`/obj/item/geneshears`, beekeeping crates). Age is an overlay, not a redesign: the room
recipe is station-grade (green trimline decals, supply manifolds, vent pumps, a disposals
run ending at an outdoor `/obj/structure/disposaloutlet`) with
`/obj/effect/decal/cleanable/dirt` and `/obj/effect/decal/cleanable/cobweb/cobweb2` sprinkled
on top. Sleepers are `/obj/effect/mob_spawn/ghost_role/human/seed_vault` x3 in the freezer
wing. It even embeds a glass garden: `/turf/open/misc/grass/lavaland` + flora bushes behind
`/obj/structure/window/spawner/directional/east` — greenery inside, basalt outside, one
`/obj/effect/decal/cleanable/glass` on the basalt where a pane broke. Also note
`/obj/effect/baseturf_helper/lava_land/surface` on the rock ring.

**elephant_graveyard** (open scene, no building) — proof a ruin needs no walls. The site
reads as distinct ground via turf swap: `/turf/open/misc/asteroid/basalt/wasteland` inside
vs `lava_land_surface` outside, with dug-pit variants (`icon_state = "wasteland_dug"`).
Perimeter is layered: an outer ring of `/turf/closed/mineral/strong/wasteland`
(mining-proof rock), `/obj/structure/fence/door` and
`/obj/structure/barricade/wooden` + `/obj/structure/mineral_door/wood` as gates,
`/obj/structure/barricade/sandbags` at a corner. Centerpiece silhouette is bone furniture:
`/obj/structure/statue/bone/rib` rows, `/obj/structure/statue/bone/skull/half`,
`/obj/structure/headpike/bone`. The dig camp shows the off-grid power grammar: visible
`/obj/structure/cable` runs on dirt linking `/obj/machinery/power/port_gen/pacman` to
`/obj/machinery/power/floodlight`s — the cable line doubles as a worn path leading you
through camp. Graves are a kit: `/obj/structure/closet/crate/grave/filled` (+
`/filled/lead_researcher`) stacked with `/obj/effect/mob_spawn/corpse/human/skeleton`.
Narrative is an evidence trail of fluff papers — `/obj/item/paper/fluff/ruins/elephant_graveyard`
(`/hypothesis`, crumpled/muddy `/mutiny`, `/final_message`) placed in reading order from
gate to shuttle — plus a massacre layer: `/obj/effect/decal/remains/human` with clothing
still on (`/obj/item/clothing/mask/bandana/green`, curator fedora+jacket), loose organs
(`/obj/item/organ/brain`, heart/eyes/ears, lungs/liver), `/obj/item/knife/combat/bone`,
zipties `/used`. Clutter register is poverty-camp: `/obj/item/cigbutt` everywhere,
`/obj/item/trash/can/food/beans`, mousetraps with `/obj/item/food/deadmouse`.

**biodome_beach** (large themed dome) — total conversion inside a rock shell. The template
carries its own `/turf/closed/mineral/random/volcanic` perimeter; inside, terrain is fully
replaced: `/turf/open/misc/beach/sand`, `/turf/open/water/beach`, and directional
`/turf/open/misc/beach/coast` (+`/corner`) pieces drawing the waterline, with
`/obj/structure/railing` on coast corners. Transitions use `/obj/effect/turf_decal/sand` on
iron floor wherever pavement meets beach — the sand "bleeds" one tile onto the floor, same
grammar as department color bleed. Life without corpses: named `/mob/living/basic/crab`
("Jon", "Jonny", "James", "Eddie"), a chicken "Chicken Joe", ghost roles for bartender,
lifeguard (in a 2x2 reinforced-window booth), and `/obj/effect/mob_spawn/ghost_role/human/beach`
loungers. A dome needs visible life support: a Supply Room with
`/obj/machinery/portable_atmospherics/canister/air`, `/obj/machinery/atmospherics/components/tank/air`,
and an `/obj/machinery/atmospherics/components/unary/outlet_injector/layer4` sitting on the
lavaland surface outside, plus `/obj/structure/sign/warning/gas_mask/directional/north` at
the maintenance door. Contraband is hidden in plain layout: a grimy hydroponics room
(`/turf/open/floor/iron/grimy`, ambrosia crates, LSD/zoom/morphine pill stacks on tables,
`/obj/structure/sign/poster/contraband/ambrosia_vulgaris/directional/north`) tucked behind
the back-of-house. Wear uses `/obj/effect/mapping_helpers/broken_floor` and `/burnt_floor`
and girders with `damage_deflection = 22`. Full infrastructure trio runs through the
sandstone walls (manifolds mapped on wall tiles) — a "resort" at station density.

**icemoon abandoned_village** (multi-building) — the village pattern. Five-plus small
wooden buildings (`/turf/closed/wall/mineral/wood`, 3x4-ish interiors, each one function:
kitchen, lounge/TV, bedroom, laundry shed, hunter's cabin, chapel) scattered in a cavern
whose shape is carved by `/turf/closed/mineral/snowmountain/cavern/icemoon`, with
`/turf/closed/mineral/random/snow` as the unexplored template border. The key move: worn
paths are a dedicated turf — `/turf/open/floor/plating/snowed/smoothed/icemoon` threads
between every door, so circulation is legible from orbit. Yards are fenced:
`/obj/structure/fence`, `/fence/door` (one `/opened`), and `/fence/cut/medium` — a cut
fence is itself story. A frozen pond (`/turf/open/misc/ice/icemoon`) holds a two-object
vignette: `/obj/structure/chair/wood` + beer bottle on the ice. Inhabited grammar:
`/obj/structure/fireplace{fuel_added = 1000; lit = 1}`, dogbed, dresser+mirror pairs,
cabinets with winter clothes, snack table with pixel-nudged cocoa mugs. The horror is
gated and escalated: blood footprints/tracks on snow lead to an armed
`/obj/item/restraints/legcuffs/beartrap{armed = 1}`, a skeleton
`/mob/living/basic/skeleton/settler{name = "Village Hunter"}`, dismembered
`/obj/item/bodypart/*` in a `/obj/structure/closet/crate/trashcart`, and finally a cult
chapel on `/turf/open/floor/engine/cult` behind a door with
`/obj/effect/mapping_helpers/airlock/locked` + `/obj/structure/barricade/wooden/crude`:
`/obj/structure/sacrificealtar` + `/obj/item/knife/bloodletter`, two renamed
`/mob/living/basic/construct/juggernaut/hostile` ("Left/Right Hand of the Elder", health
450) and a customized illusion mob "Village Elder". A `/obj/structure/statue/snow/snowlegion`
with a rewritten desc and a `/obj/structure/fluff/fokoff_sign` at the approach set tone
before the first door.

### Cross-cutting recipes (new vs the station studies)

1. **Templates own a terrain apron.** Every ruin includes 2+ tiles of native terrain/rock
   inside the template, with `template_noop` trimming the outline into a blob. Buildings
   never touch the template edge. Outdoor tiles keep the PLANET area
   (`/area/lavaland/surface/outdoors`, `/area/icemoon/underground/explored`) while
   interiors get `/area/ruin/powered` (or `/unpowered`) — that split is the powered-magic
   and mob-spawn boundary.
2. **Rock is a wall.** Assign `/turf/closed/mineral/*` to the ruin area (hermit, seed
   vault) to carve rooms from the mountain; use `/turf/closed/mineral/strong/wasteland`
   when the perimeter must not be mined through (graveyard). Large ruins carry their own
   rock ring so they compose against any biome.
3. **Corpse-story kit** (works with zero live NPCs): corpse spawner + directional
   `blood/footprints` tracing the event backwards + one dropped tool + one broken light +
   one fluff paper. Scale up with organ/bodypart scatter and `decal/remains/human` wearing
   clothing items.
4. **Loot gating ladder on open ground**: (a) mob adjacency — prize item literally beside a
   live mob (crashsite KA next to goliaths); (b) locked + barricaded door
   (`mapping_helpers/airlock/locked` + `barricade/wooden/crude`, village chapel); (c) full
   vault — r_wall shell, `airlock/vault` + `cyclelink_helper`, value announced by
   `/turf/open/floor/vault` (seed vault); (d) social camouflage — contraband room dressed as
   back-of-house (beach grow op).
5. **Inhabited vs derelict is an overlay decision.** Both start from a complete station-
   grade room recipe. Inhabited adds: lit fireplace/bonfire, food-on-table sets with pixel
   nudges, water source + bucket, seed racks, ghost-role spawner. Derelict adds: dirt +
   cobwebs + broken/small lights + `broken_floor`/`burnt_floor` helpers + blood age
   variants (`blood/old`, `gibs/old`) — the furniture underneath stays complete.
6. **Paths are authored**: snowed-plating path turf between village doors, visible cable
   runs to floodlights in the graveyard, sand decal bleed at the beach thresholds,
   footprint chains at the pod. Any two structures >4 tiles apart get a path signal.
7. **Renames are the cheapest theming tool**: dirt is a renamed asteroid turf, bosses are
   renamed stock mobs with buffed health, "Masterbrand Beer"-style renamed props and named
   crabs do flavor work for free. Warning signs mounted IN wall tiles
   (`/obj/structure/sign/warning/*` on `/turf/closed/wall`) are the outdoor signage rhythm.
8. **Density check**: outdoor yards run far below the station band per tile (open basalt is
   legitimately empty) but every tile within ~2 of a door/structure carries something, and
   interiors land inside the rubric with the dereliction overlay on top — matching the
   rubric's "ruins are not sparse" rule. The graveyard shows the floor for a no-building
   scene: ~1 object per 2-3 tiles in the active camp zone, near-zero decals outdoors except
   blood/dirt storytelling.

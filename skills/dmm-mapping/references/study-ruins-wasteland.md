# Wasteland ruins design study (voidcrew planet ruins)

Distilled 2026-07 from 8 human-ported wasteland ruins. Outdoor/planet edge treatment:
how buildings sit in terrain, perimeter kits, worn paths, retail/camp grammar.
Read with study-ruins-tg.md (shared ruin grammar) and density-rubric.md.

## Batch A: hermit, pod, camp farm, saloon

Four human-ported wasteland surface ruins, from a one-room hovel to a full saloon.
Everything below is NEW relative to the station studies — the outdoor/planet-edge
grammar the Meta cookbooks never cover: how a template meets generated terrain,
how perimeters are drawn, and how corpse tableaux carry story with 4-6 objects.

### What each ruin teaches

**Hermit** (`wasteland_surface_hermit.dmm`, ~10x9 footprint in a 12x15 template) —
the "dirt-floor hovel" register. The interior is NOT floored: most inside tiles are
`/turf/open/misc/wasteland/lit` and `/turf/open/misc/dust/lit` under `/area/ruin/powered`
— i.e. the same terrain turf as outside, just re-areaed. Flooring exists only in
patches: broken wood (`/turf/open/floor/wood` with `wood-broken`/`3/4/7` icon_states),
damaged plating (`platingdmg1/2`), and dirt variants (`/turf/open/floor/plating/dirt/old/lit`,
`dirt/old/dark/lit`, `dirt/jungle/dark/lit` under the soil plots). Reads as a shack built
on bare ground where someone salvaged a few floorboards. Walls mix `/turf/closed/wall`
and `/turf/closed/wall/rust` tile-by-tile — the rust ratio IS the dereliction dial.
One friendly `/obj/effect/mob_spawn/human/hermit` next to its bed/table; a
`/obj/machinery/door/airlock/wood/glass` opens directly onto terrain.

**Pod** (`wasteland_pod.dmm`, 8x8) — the "hostiles squatting in loot box" register.
A sealed survival pod (`/turf/closed/wall/mineral/titanium/survival/pod`,
`/turf/open/floor/pod/dark`) with NO area of its own — every key is
`/area/overmap_encounter/planetoid/wasteland`, so it's unpowered terrain-area all the
way through. Two hostile guards stand inside directly on the loot room's tiles:
`/mob/living/simple_animal/hostile/asteroid/hermit/ranged/hunter` and
`.../hermit/ranged/gunslinger`, each stacked on a `cleanable/dirt` decal. Loot is
1 tile from each guard: `/obj/item/gun/ballistic/automatic/aks74u` + magazine inside
`/obj/structure/closet/secure_closet/miner/unlocked`, `/obj/item/gun/energy/plasmacutter/adv`
on a reinforced table. The entrance gap is dressed with `/obj/effect/decal/fakelattice`
on dust turfs — a torn-open airlock ramp made of two decals.

**Camp farm** (`wasteland_surface_camp_farm.dmm`, 14x11) — the definitive fenced-yard
recipe. Left half is a wood cabin, right half a working field, and the whole east/south
edge is a fence line. Fences sit ON `/turf/template_noop` (with real area
`/area/overmap_encounter/planetoid/wasteland`) so terrain generates under the fence —
the perimeter drops into whatever the biome paints. Fence kit actually used:
`/obj/structure/fence`, `/obj/structure/fence/corner`, `/obj/structure/fence/post`,
`/obj/structure/fence/door/opened`, and crucially the damaged pieces
`/obj/structure/fence/cut/medium` and `/obj/structure/fence/cut/large` — 2-3 cut
segments per run make it a wasteland fence instead of a prison. Two
`/mob/living/simple_animal/hostile/asteroid/goliath/beast/wasteland`: one in the field,
one INSIDE the cabin standing on a broken wood tile — the front windows are gone
(shard piles on plating where `/obj/effect/spawner/structure/window` would be),
telling "something smashed in and killed the farmer" without a single word.

**Saloon** (`wasteland_surface_camp_saloon.dmm`, 13x17, the known-good density
benchmark at 1.39 obj/tile, 4.3 decals/10) — a populated NPC venue. Its patrons are
hostile mob types defused by faction: `/mob/living/simple_animal/hostile/asteroid/hermit/survivor`
and `.../hermit/ranged/hunter` each carry `faction = list("saloon")`, plus a rename
(`name = "Whitesands Bartender"`) — attack one and the bar turns on you. Nearly zero
terrain is included: everything outside the walls is `/turf/template_noop` except two
corpse tableaux (see below). Window line grammar: intact
`/obj/effect/spawner/structure/window` on plating alternates with boarded
`/obj/structure/barricade/wooden` on plating and blown-out gaps holding 3-4
`/obj/item/shard` (tiny/small/medium icon_states) + `cleanable/dirt`.

### Template-edge treatments (three distinct strategies)

1. **Terrain apron** (hermit, pod): include 2-4 tiles of real terrain turfs
   (`/turf/open/misc/wasteland/lit`, `/turf/open/misc/dust/lit` in
   `/area/overmap_encounter/planetoid/wasteland`) outside the door, tapering into
   `template_noop`. Hermit's apron doubles as a worn trail: dust turfs +
   `/obj/effect/decal/cleanable/dirt/dust` decals running from the airlock outward.
   Pod's apron carries props: `/obj/structure/closet/crate/grave`,
   `/obj/structure/ore_box`, `/obj/structure/closet/crate/miningcar`,
   `/obj/effect/decal/cleanable/oil/slippery`, old blood.
2. **Objects on noop** (farm fence, saloon duelists): put structures/items directly on
   `/turf/template_noop` with a real area — the object lands on generated terrain.
   This is how the fence perimeter and outdoor corpses blend seamlessly.
3. **Walls to the edge** (saloon): building hull IS the template boundary; no yard at
   all. Works for large structures; small ones need strategy 1 or they float.

### Dead-path grammar

No road turfs exist here. Trails are made from: alternating terrain turf types
(farm's field walkways checker `/turf/open/misc/dust/lit`, `/turf/open/floor/plating/dirt/dry/lit`,
`/turf/open/misc/wasteland/lit` — 3 turf types keep 60 tiles of open yard from banding)
plus `/obj/effect/decal/cleanable/dirt/dust` (hermit) or `/obj/effect/decal/cleanable/dirt`
(everything else) stamped along the walked line. Inside buildings the same dirt decal
appears on 40-60% of floor tiles — that IS the wasteland interior baseline.

### Scene-setting tableaux (verbatim recipes)

- **Duel outside the saloon**: two mirrored piles on noop turf ~14 tiles apart, each:
  `/obj/effect/decal/remains/human` + `/obj/effect/decal/cleanable/blood/old` +
  `/obj/item/clothing/head/cowboy` (pixel_x -17 / +13, knocked off) +
  `/obj/item/gun/ballistic/derringer` (pixel_y -13/-14, dropped at the hand) +
  `/obj/item/ammo_casing/a357` (pixel-nudged). One wears
  `/obj/item/clothing/mask/gas/clown_hat`, the other `.../gas/mime` — both fired, both
  died. Six atoms per corpse, entire story.
- **Dead gambler** (saloon interior): `remains/human` + `blood/old` + dirt +
  `/obj/item/clothing/head/collectable/tophat` at pixel_y 7 (rolled off the skull).
- **Farmer died in his chair** (farm): `/obj/structure/chair/plastic` + `remains/human`
  + `blood/old` + dirt on one tile.
- **Bar fight residue** (saloon): knocked-over `/obj/item/chair/stool/bar` (the ITEM,
  not the structure — 8 of them) scattered among upright `/obj/structure/chair/stool/bar`,
  plus loose `/obj/item/ammo_casing/shotgun/buckshot` pairs with pixel offsets and
  `/obj/item/stack/sheet/mineral/wood` (torn-up floorboards) on broken-wood tiles.
- **Grave outside the pod**: single `/obj/structure/closet/crate/grave` on terrain, one
  tile off the hull. Cheapest possible "someone buried someone" beat.

### Loot-vs-hazard placement

Consistent rule: the gun is 0-2 tiles from the thing that kills you. Pod: aks74u closet
directly beside the hunter, plasmacutter beside the gunslinger. Farm: `/obj/item/gun/ballistic/automatic/ebr`
+ mag inside `/obj/structure/closet/secure_closet/hydroponics` in the back bedroom — the
goliath stands in the room you cross to reach it. Saloon: `/obj/item/gun/ballistic/shotgun/riot`
+ `/obj/item/storage/box/lethalshot` + dragonsbreath casings in a `/obj/structure/closet/cabinet`
in the bartender's quarters; second cabinet holds aks74u + 2 mags + morphine bottle;
`/obj/item/storage/bag/money` and a `/obj/item/stack/spacecash/c500` on the office table —
all behind the faction-guarded main hall. Mid loot is thematic-tool tier on open racks
(hermit: `/obj/item/gun/ballistic/rifle/boltaction/polymer` + orange space suit set on
`/obj/structure/rack`). Generic filler uses `/obj/effect/spawner/random/maintenance`
inside `/obj/structure/closet/crate/bin` (saloon, twice) — the only random spawner in
all four maps; wasteland loot is otherwise hand-placed.

### Density vs the station rubric

These maps hit ruin-grade density without any infrastructure trio (no cable/pipes at
all — `/area/ruin/unpowered` or terrain area) and near-zero wall gear (posters only:
saloon mounts 7 `/obj/structure/sign/poster/...` variants incl. `official/no_erp`,
`official/twelve_gauge`, `contraband/random`; farm has one `/obj/structure/sign/departments/botany`).
They compensate with decal saturation (dirt on half the floor), broken-icon_state floors
(`wood-broken*`, `platingdmg*` — free "objects" that cost nothing), shard piles at every
dead window, and item-scatter with pixel nudges. Rule of thumb from the saloon benchmark:
wasteland ruin ≈ 1.3-1.4 visible obj/tile, ≥4 decals/10, every window either intact
spawner / boarded barricade / shard-pile gap, and one corpse tableau per ~60 tiles.

## Batch B: tradepost, convenience store, soviet bunker, adobe camp

Four inhabited/commercial wasteland ruins. What's NEW versus the station cookbooks: the
**building-in-terrain grammar** (interior area vs biome-area apron, template_noop edges),
a verified **perimeter/defense kit**, **retail shelving grammar** directly reusable for
voidcrew trader outposts, and the pattern that ruins get their decal density from
*cleanables* (dirt, blood, ash, glass) rather than turf_decals — the rubric's decal band
is met, but by mess, not trim.

### Per-ruin reads

**wasteland_tradepost** (15x15) — the most complete "settlement" template and the direct
precedent for trader outposts. Three zones: a multi-room shop building along one edge
(storeroom of racks, corridor, generator room, poker/casino back room), an open wasteland
strip between, and a crashed cargo shuttle plus an outdoor crate yard opposite. Teaches
zone composition: building + yard + wreck, connected by dressed open ground, not one
monolithic box. The open strip is *authored*, not empty — paired
`/obj/structure/statue/sandstone/assistant` flanking the path, `/obj/machinery/power/floodlight`
on exposed `/obj/structure/cable` runs, `/obj/structure/fluff/oldturret` at two corners as
dead sentries, and outdoor cleanables (`robot_debris`, `greenglow`, `oil`, `glass`) telling
scattered micro-stories. Loot is spawner-driven where it's "shop stock":
`/obj/effect/spawner/random/entertainment/gambling` (x3 on racks),
`/obj/effect/spawner/random/food_or_drink/donkpockets`,
`/obj/effect/spawner/random/clothing/mafia_outfit`, `/obj/effect/spawner/random/aimodule/harmless`
— but hand-placed where it's a *prize*: `/obj/item/gun/energy/laser/retro` on a reinforced
table inside the shuttle, `/obj/item/storage/bag/money/vault` on a
`/obj/structure/table/wood/poker`. Life detail: a live `/mob/living/simple_animal/pet/cat/kitten`
in the shop.

**wasteland_surface_conveniencestore** (13x11) — the retail-interior exemplar and the
pixel-nudge champion of the whole study (4.5 nudged atoms per 10 vs rubric band 0.3–1.6;
clutter 5.5/10, decals 5.5/10). One big `/area/ruin/powered` room reads as a shop through
pure object grammar, zero custom types. Teaches: a shop = aisles of racks each stocked
with 1–3 *themed* nudged items, a display counter, a till, and branded wall posters.

**wasteland_soviet** (12x12) — the defended-compound exemplar. A working micro-grid
(`/obj/machinery/power/smes/engineering` + `/obj/machinery/power/terminal` +
`/obj/machinery/power/apc/auto_name/directional/south` inside, cable run out through the
wall to `/obj/machinery/power/port_gen/pacman` in the yard) plus an oil-field side yard
(`/obj/structure/sink/oil_well`, `/obj/machinery/plumbing/liquid_pump`, rack with
`/obj/item/construction/plumbing`) gives the ruin an *economy*, not just rooms. Garrisoned
by `/mob/living/basic/trooper/russian` and `/mob/living/basic/trooper/russian/ranged`
(one seated in a `/obj/structure/chair/comfy/beige` — posed, not just dropped).

**wasteland_surface_camp_adobe** (14x14) — the living-faction camp. Interior rooms are
sparse-but-purposeful (gun table, loot table, subsistence farm of
`/obj/machinery/hydroponics/soil` + `/obj/structure/reagent_dispensers/watertank`), and
the *outside* carries the life: a `/obj/structure/bonfire/prelit` on
`/obj/effect/decal/cleanable/ash` with two plastic chairs holding seated survivors,
cigbutts and a trash can around them, and a `/obj/effect/mob_spawn/human/corpse/damaged`
on `blood/old` lying in the open approach — a visitor who didn't make it. Every defender
mob carries `faction = list("adobe")` as a mapped var so the camp fights as one side.
Also hides a `/obj/structure/falsewall` back exit.

### Building-in-terrain grammar (all four)

- **Two-area split**: interior tiles are `/area/ruin/unpowered`, `/area/ruin/powered`, or
  bare `/area/ruin`; every outdoor tile inside the template is the biome's own turf+area:
  `/turf/open/misc/wasteland/lit` (accent: `/turf/open/misc/dust/lit`) under
  `/area/overmap_encounter/planetoid/wasteland`. Edge is `/turf/template_noop` +
  `/area/template_noop`. (Porting wart to avoid: the store and adobe use leftover
  shiptest `/area/whitesands/surface/outdoors` on some outdoor/wall tiles.)
- **Authored apron**: keep a 1–4 tile ring of biome turf *inside* the template and dress
  it (cleanable ash/glass/oil, corpses, punji sticks, sandbags, trash) so the ruin blends
  into generated terrain with story already attached.
- **Floor→terrain transition happens at the wall line** — no siding decals outdoors.
  Outdoor work surfaces are pads of `/turf/open/floor/plating` (or `plating/rust`) keyed
  to the *wasteland area*, edged with `/obj/structure/marker_beacon` at corners; each
  crate on the pad sits on `/obj/effect/turf_decal/industrial/warning/fulltile`
  (tradepost yard: crates, `/obj/structure/closet/crate/miningcar`, `/obj/structure/ore_box`,
  `/obj/mecha/working/ripley/cargo`). `/obj/effect/decal/fakelattice` on wasteland turf
  reads as buried track/debris near the wreck.
- **Dereliction register by power tier**: powered store keeps working lights but breaks
  some (`/obj/machinery/light/broken` x3 of ~6); unpowered ruins map *zero* lights and
  lean on `/lit` turfs. Rust everything: `/turf/closed/wall/rust`, `/turf/open/floor/plating/rust`
  mixed with plain variants tile-by-tile, `cobweb`/`cobweb2` in corners of racks and
  filing cabinets.

### Perimeter & defense kit (verified typepaths)

- Chain fence run: `/obj/structure/fence` (dir-var for sides), `/obj/structure/fence/corner`,
  gate `/obj/structure/fence/door/opened` — soviet fences only its *approach* side, not
  all four; the building is the back wall.
- `/obj/structure/barricade/sandbags`: adobe uses them both outside (staggered pairs
  covering the camp approach, incl. on dust turf) and *inside doorways* as fallback lines.
- Boarded windows: window + `/obj/structure/barricade/wooden/crude` on the same tile —
  three window flavors seen: `/obj/structure/window/fulltile` (+ `cleanable/glass` beneath
  for "fought over"), `/obj/effect/spawner/structure/window`, and
  `/obj/structure/window/reinforced/fulltile` + `/obj/structure/grille` (storefront).
- Area denial: `/obj/structure/punji_sticks` clustered on approach corners and blind
  sides (10 tiles at soviet), one `/obj/effect/mine/stun` just inside the opened fence
  gate — the "open" gate is the trap.
- Chokepoints told by *door state*: tradepost's shop has unfinished
  `/obj/structure/door_assembly/door_assembly_hatch` and `door_assembly_highsecurity`
  instead of doors — looted mid-construction. Grungy inhabited doors are
  `/obj/machinery/door/airlock/grunge` (soviet) and `/obj/machinery/door/airlock/wood/glass`
  (adobe); the store's entrance is `/obj/machinery/door/airlock/public` +
  `/obj/structure/fans/tiny` (atmos holdback on a public door — the standard trick for
  walk-in ruins on thin-atmos planets).

### Retail grammar → steal for voidcrew trader outposts

- **Shelf = `/obj/structure/rack` + 1–3 themed items, every item pixel-nudged** (e.g. three
  `/obj/item/reagent_containers/food/drinks/waterbottle` at pixel_x -9/0/+9; plastic
  knife/spoon/fork set; two `/obj/item/lighter/greyscale`; plushies; `/obj/item/toy/sword`;
  canned beans nudged up a shelf: pixel_y 4–9 reads as "on the upper shelf"). Aisles are
  rack rows with walkway gaps, a few racks left *empty* (looted) with cobwebs.
- **Display counter**: `/obj/structure/table` + directional `/obj/structure/window` on the
  customer-facing side(s) (UZ stacks two windows for a corner case) with a food item
  displayed on top; staff gap closed by `/obj/machinery/door/window/southright`.
- **Till/office**: back room with table + stacked `/obj/item/stack/spacecash/c100`
  (pixel_y 10 offset = a *pile* of cash), and the shopkeeper:
  `/obj/effect/decal/remains/human` + `/obj/effect/decal/cleanable/blood/old` + a knocked
  over `/obj/item/chair` (item, not structure) + a dropped `/obj/item/kitchen/knife` —
  four objects, whole story.
- **Vending as furniture**: `/obj/machinery/vending/snack/random`, `/vending/cola/random`
  flank the counter; `/obj/machinery/vending/sovietsoda` and plain `/vending/snack` theme
  the other ruins.
- **Signage = posters, not station signs**: wall-mounted `/obj/structure/sign/poster/contraband/*`
  (donut_corp, energy_swords, starkist, clown, communist_state, rebels_unite) act as shop
  branding/faction flags; one ironic `/obj/structure/sign/poster/official/bless_this_spess`.
  These ruins have ~0 station wall gear (no APC/airalarm/intercom rhythm) — posters *are*
  the signage budget.
- **Vermin as ambience**: three `/mob/living/simple_animal/hostile/cockroach` in the aisles.

### Density vs rubric (whole-template numbers, terrain apron included in denominator)

Store: decals 5.5/10, clutter 5.5/10, nudges 4.5/10 — inside the human band on decals,
far above on clutter/nudges; it substitutes trash items + dirt for infrastructure objects.
Tradepost 4.6 decals/10; soviet 2.5, adobe 2.4 (low end, diluted by their big terrain
aprons — their interiors feel right). All four score 0 lights/10 except the store (0.6,
on-band) — unpowered ruins legitimately break the lighting rule via `/lit` terrain turfs.
Lesson: for an *inhabited outdoor* ruin, hit the decal band with cleanable dirt/ash/blood,
hit the clutter band with trash + themed table sets, and spend the signage budget on
posters and barricades instead of wall gear.

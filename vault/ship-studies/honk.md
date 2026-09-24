# Ship Study — Honk-class Boe Nah Nah (ship_honk.dmm)

Analyzed: `_maps/voidcrew/ships/ship_honk.dmm` (26×24, TGM), template `voidcrew/mapping/shuttles/honk.dm`, render `data/minimaps/ship_honk-1.png`. All coordinates BYOND (x right, y up, origin 1,1 bottom-left), extracted by programmatic grid expansion.

## 1. Identity & role

- **Class:** Honk-class Boe Nah Nah (`/datum/map_template/shuttle/voidcrew/honk`, `short_name = "Honk-Class"`).
- **Unlock cost:** `part_requirements = list(PART_CLASS_MISC = 1)` — 1 misc-class ship part (`PART_CLASS_MISC` defined at `code/modules/ship_purchase/ship_economy_database.dm:24`).
- **Crew (8 slots, all Service):** 1× **Mime** (`officer = TRUE`, `/datum/outfit/job/mime`) + 7× **Clown** (`/datum/outfit/job/clown`) — `voidcrew/mapping/shuttles/honk.dm:7-21`.
- **Docking port:** `/obj/docking_port/mobile/voidcrew/honk` at (24,24) dir=2; `area_type = /area/shuttle/voidcrew/honk`.
- **Areas (3, joke-named):** `POTASSIUM` (main, 260 tiles), `HONKER CONTROL!!!!` (bridge, 20), `FUNNY ZONE PRIME` (supermatter annex, 43). Template comment: *"this one isn't even worth organizing"*.
- **NPC ship:** No. Zero references under `voidcrew/modules/npc_ships/`.
- **Role read:** a pure joke/service hull. The layout is a string of clown gags (banana hydroponics, egg fridge, execution "prison", supermatter carousel, peel-trapped exits) rather than a functional workplace; jobs match — 8 identical pranksters with no medbay, no security, no real industry. The Mime is an officer on paper and a punchline in the map (see the mime remains at (15,11)).

## 2. Systems inventory

**Command / spawn**
- Mobile docking port `/obj/docking_port/mobile/voidcrew/honk` — (24,24), embedded in the bridge's north window arc (tile `dr` = reinforced-window spawner + port on plating).
- Helm console `/obj/machinery/computer/helm` — (24,23), wood floor, the only ship console.
- Cryopod `/obj/machinery/cryopod` — **exactly 1**, at (8,4) dir=1. Sole spawn point for 8 job slots (cryopods self-register via `connect_to_shuttle` → `linked_ship.spawn_points`, `voidcrew/modules/cryo/machine.dm:18-21`). Crew joins sequentially through one pod — a real bottleneck.
- Cryopod console `/obj/machinery/computer/cryopod` — (7,4), placed **on a wall turf** (`/turf/closed/wall/mineral/bananium`), i.e. wall-embedded. Works as a wall console but is non-standard.
- Vestigial `/obj/effect/landmark/start/mime` at (15,11) with a mime mask and `/obj/effect/decal/remains/human` — station-legacy; nothing under `voidcrew/` references `landmark/start` (spawn is cryopod-only). It's a gag: the mime's spawn point is a corpse.

**Propulsion / power**
- Engine: 1× `/obj/machinery/power/shuttle_engine/ship/electric` (ion thruster, `engine_power = 10`, 50 kJ/burn, draws from powernet — `voidcrew/modules/shuttle/engine/electric.dm`) at (12,1) dir=1, on cable, on the map's south edge outside the interior (exterior-service only).
- SMES `/obj/machinery/power/smes/engineering` at (12,2) — starts pre-charged (`charge = 50 * STANDARD_BATTERY_CHARGE`, 90 kW out), so the ship boots with power.
- Terminal `/obj/machinery/power/terminal` at (12,3); 66 `/obj/structure/cable` tiles snake a single network (spine along y=9-10, branch up x=3, down to SM annex).
- Generator: `/obj/machinery/power/port_gen/pacman` at (18,4) + `/obj/item/stack/sheet/mineral/plasma/five` — starts unanchored/off; crew must wrench + fuel it.
- **Fake engine:** `/obj/machinery/power/supermatter_crystal/shard` at (15,3) + `/obj/machinery/power/emitter` (dir=8, on cable) at (17,3). **Zero radiation collectors and zero cooling exist on the map** — the SM produces no power; running the emitter just heat-delaminates the shard. It's a prank reactor, not a power source.
- APCs: 3/3 areas covered — main `/auto_name/directional/north` (3,13), bridge `/directional/east` (25,21), SM `/directional/south` (11,3).

**Atmospherics**
- Real supply: `/obj/machinery/atmospherics/components/tank/air` at (23,19) feeding `/vent_pump/high_volume/on` (dir=8, connector faces the tank) at (24,19). That's the entire functional gas system.
- Vestigial: the only pipe objects on the map are 2× `/pipe/smart/manifold4w/yellow` — at (12,11) **under a wall turf** and (19,3) on exterior windowed plating — disconnected stubs. Scrubbers `/unary/vent_scrubber/on` at (12,10), (15,4), (15,3) and vent pumps at (13,3), (13,4) have **no pipe on their tiles** → move no gas. `/unary/passive_vent` at (12,12) floats on exterior plating, no pipe, unreachable on foot.
- Air alarms: 2× `/obj/machinery/airalarm/all_access` at (11,10) and (16,3). No fire alarms anywhere.
- Canisters: 2× nitrogen at (10,4), (10,5) in a plasma-windowed display closet. Tank dispensers: oxygen (24,7), plasma (20,4).
- Gravity: from `/area/shuttle` `default_gravity = STANDARD_GRAVITY` (`code/game/area/areas/shuttles.dm:9`); no gravity generator (correct for voidcrew).

**External openings / egress**
- **No cycling airlock.** The entire east hull edge x=26, y=9-19 is 11× `/obj/machinery/door/poddoor` (id `"honkext3"`), every tile stacked with `/obj/structure/fans/tiny` (atmos-holding) **and** a `/obj/item/grown/bananapeel/bluespace` at `alpha = 30` (near-invisible slip+teleport trap — bluespace peel carries `trait/teleport`, `code/modules/hydroponics/grown/banana.dm:131`). One button (26,9) opens the whole wall — the "clown car" door.
- Secret west exit: `/obj/structure/falsewall/bananium` + `/obj/structure/fans/tiny/invisible` at (2,10).
- Bridge internal doors: 2× `/obj/machinery/door/airlock/bananium/glass` at (24,20), (25,20), each also stacked with an alpha-30 bluespace peel.
- Fans total: 19 tiny + 1 invisible — every opening-to-space tile is fan-sealed. This is the ship's one genuinely good trick.

**EVA / emergency gear**
- 3× racks (7,11), (8,11), (9,11), each: `/obj/item/mod/control/pre_equipped/cosmohonk` (spaceproof — sealed pieces give `STOPSPRESSUREDAMAGE`, `code/modules/mod/mod_theme.dm:1080+`) + drill + ore bag + banana shoes + 6 bananium sheets. 3 suits for 8 crew.
- O2 tank dispenser (24,7); 2 mechanical toolboxes ((4,13), (16,7)). No emergency closets, no medical supplies of any kind.

**Defenses**
- None. No turrets, shields, or real weapons. Closest: `/obj/item/pneumatic_cannon/pie/selfcharge`, `/obj/item/gun/ballistic/revolver/russian/soul` (cursed Russian-roulette revolver that captures your soul on a head shot — `revolver.dm:347`), golden bikehorn, clown nullrod, clown mitre, pet collar — all on the "loot table" at (4,13).

**Missing / deficient essentials:** single cryopod for 8 slots (spawn queue); generator starts cold; SM is a decoy; no medical; no fire alarms; scrubber/vent network is decorative. Nothing outright absent (port, helm, cryo, engine, SMES, APCs all present).

## 3. Layout structure

The hull is a diagonal crescent sweeping from a narrow west tip (x1-2) up to the bridge block at the north-east (x23-26, y20-24) — the silhouette reads as a banana wedge in the render. It is essentially **one open hall** with two annexes; there are no corridors.

| Zone | Function | Bounds | Floor tiles |
|---|---|---|---|
| Main hall `POTASSIUM` | everything: workshop, cryo, kitchen, hydro, loot, prison | x1-25, y2-20 (diagonal) | 191 floor / 69 wall (260 total) |
| SM annex `FUNNY ZONE PRIME` | prank reactor + real power/engine | x11-17, y1-7 | 37 floor / 6 wall (43 total) |
| Bridge `HONKER CONTROL!!!!` | helm, docking port | x23-26, y20-24 | 14 floor / 6 wall (20 total) |

Sub-zones inside the hall (open-plan clusters, no partitions):
- **West workshop tip** (x1-9, y8-15): autolathe (2,14), iron/glass (2,13), ORM (5,12), ore silo (6,12), mech fab (4,8), cosmohonk miner racks (7-9,11), loot table (4,13), pet corner (skateboard (4,12), shamebrero penguin "Chlowne" + fugu gland (4,11), dogbed (3,9), pet carrier (2,12)).
- **South cryo/kitchen** (x6-11, y3-9): cryopod (8,4) + wall console (7,4), microwave (6,9), donk-pocket table (7,9), banana table (6,8), lube cans (7,8).
- **Prison/execution nook** (x13-16, y9-12): electric chair (14,11), mime remains (15,11), 2 poddoors id `"prisonext3"` at (14,12),(15,12) that open **directly to space**, shutters id `"prisonint2"` (16,11), buttons "Prison Flush"/"Prison Shutters" at (13,9). An airlockless execution chamber that vents the prisoner.
- **SM viewing gallery:** 7 south-facing reinforced-plasma windows along y=8 (x11-17) separate the hall from `FUNNY ZONE PRIME` — watch the shard in safety. Flanking display closets: N2 canisters behind east-facing windows (x10, y4-7), pacman behind west-facing windows (x18, y4-7).
- **East hydro/vending wing** (x17-23, y4-17): autodrobe `/all_access` (17,12), hydronutrients (18,12), seed extractor (19,13), biogenerator (20,14), 2 banana trays (21,5),(22,5), water tank (23,6), pipe dispenser (17,7), crates (22,16-17), "monkey booth" — windoor + 2 human-to-monkey injectors at (21,15).
- **Far-east living strip** (x23-25, y6-19): air tank (23,19), high-volume vent (24,19), egg fridge (24,8), O2 dispenser (24,7).
- **Bridge:** 2×3 wood-floor cockpit (x24-25, y21-23) — helm (24,23), comfy chair (24,22), royal-blue tables (25,22),(25,23), area editor on the far table; ringed by a reinforced-window arc (y24 row + (23,23),(26,23)) and bananium walls; entered via the 2 glass bananium airlocks at y20.

**Flow:** entry is the east poddoor wall (or secret west falsewall); everything is reachable by walking across the open hall. The SM annex is entered from its west side (delivery chutes at (11,7),(12,8) lead in); the bridge is the only door-controlled space. Lint reachability flags verified: (12,1) is the exterior engine tile and (12,12) the exterior vent platform — both intentionally outside the interior (false positives for gameplay); (25,23) is a genuine furniture-locked table (helm console + windows + table on all four sides — reachable only by table-climbing from (25,21)).

## 4. Visual language

- **Palette:** relentlessly yellow. 185 `/turf/open/floor/mineral/bananium` + 81 `/turf/closed/wall/mineral/bananium` — the entire hull is banana mineral. Accent zones: blue-ish `/turf/open/floor/light` (29 tiles) in the SM annex, wood (6) in the bridge, reinforced glass (6) under the SM conveyor pad, plating (14) at ports/edges.
- **Walls/windows:** bananium walls; reinforced-window spawners (10, incl. the bridge arc); directional reinforced-plasma window rows forming the SM gallery (south ×7 at y8 + (12,2)) and the two display closets (east ×4 at x10, west ×4 at x18); one bananium falsewall.
- **Decals:** essentially none — 0.04/10 tiles; the single decal is `/obj/effect/decal/remains/human` at (15,11) (a storytelling gag, not decoration).
- **Lighting:** 15 fixtures over 242 floor tiles (0.62/10) — dim, sparse, mostly along the hall spine and one per annex.
- **Clutter:** very high, 8.55/10 tiles, and it *is* the identity: 123 loose `/obj/item/food/egg` on one fridge tile (24,8), 18 bananium sheets on the racks, 6 raw sausages + roasting stick in a closet (11,3), donk-honk pockets, pies-in-a-cannon, lube spray, bananas. Gag loot density replaces conventional decoration.
- **Wall-gear / pixel-nudge:** 0.21/10 — two all-access air alarms and three door buttons, nudged onto walls (pixel_y ±25/26/34).
- **Identity:** solid-banana hull + joke props + zero decals = a ship that looks like a prank, not a workplace. The render's crescent-banana silhouette completes it.

## 5. Modularization assessment

**Verdict: does not merit full modular conversion.** At 242 floor tiles it is small, and its value is the *coherence of fixed gags* — Prison Flush, the SM carousel, the peel-trapped clown-car wall, the dead mime — which depend on exact adjacency to the hull edge and to each other. Chopping it into slots would destroy the jokes without buying meaningful variety (all 8 crew are the same job; there is no departmental demand to reconfigure).

**Must stay permanent if ever touched:** bridge block incl. docking port (x23-26, y20-24); the south power/engine spine (SMES (12,2), terminal (12,3), ion engine (12,1)); the sole cryopod nook (x6-9, y3-5) — losing it deletes the ship's only spawn; the east poddoor fan-wall (x26, y9-19) as the signature egress.

**Worth harvesting as module content for other ships** (each is self-contained and reusable):
- **Prison-flush execution nook** (x13-16, y9-12, 4×4): e-chair + space-facing poddoors + shutters + labeled buttons. A perfect novelty brig module. Rename ids to module-scoped strings.
- **SM shard carousel** (x13-15, y3-4 core, 3×2): six always-on auto-conveyors looping around/under a shard with an emitter — a "cursed engine" or trash-disposal gag module.
- **Banana hydro bay** (x18-22, y4-14, ~5×11): seed extractor, biogenerator, hydronutrients, 2 pre-seeded banana trays (yield 9/potency 75) — a ready service/botany module.
- **Clown loot table** (4,13) + **egg fridge** (24,8) as item-set snippets.
- **Poddoor + tiny-fan wall segment** (from x26 edge): the reusable technique for cheap huge openings.

If the program insists on slots anyway, the only clean cuts are the west workshop tip (x1-9, y8-15, 9×8 → mining/crafting variants) and the east hydro wing (x17-22, y4-15, 6×12 → service variants); everything else is load-bearing hull or gag-critical.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **Fan-sealed openings** — every tile that can open to space carries `/obj/structure/fans/tiny` (19 + 1 invisible at the falsewall (2,10)). Lets a ship have an 11-tile deployable wall or secret exits with zero atmos plumbing. Adopt as the standard cheap-opening idiom.
- **Window-gallery supervision** — south-facing plasma window row (y=8, x11-17) lets crew watch the dangerous annex without access; display closets (x10, x18) do the same for equipment. Cheap, readable zoning without doors.
- **`/all_access` service gear** (air alarms, autodrobe) matched to a single-department crew — no ID friction for 8 identical clowns.
- **Boot-safe power** — pre-charged engineering SMES (12,2) means the ship is powered at round start even though the generator starts cold; APC per area (3/3), all `auto_name` directional.
- **Co-located EVA/mining kits** — 3 identical racks (suit + drill + ore bag + sheets) directly beside ORM (5,12) and silo (6,12).

**Avoid:**
- **Spawn throughput mismatch** — 1 cryopod for 8 job slots; players trickle in through a single pod. Size spawn points to crew, or accept the queue deliberately.
- **Machinery on wall turfs** — cryo console at (7,4) sits on `/turf/closed/wall/mineral/bananium`; works, but breaks expectations and lint heuristics.
- **Cold-start only real generator** — the pacman (18,4) starts unanchored and off; combined with the decoy SM (emitter + shard, no collectors/cooling → guaranteed delamination if used as instructed by its looks), an uninformed crew can strand itself. If a ship has a joke engine, also give it an obvious working one.
- **Vestigial pipe/disposal networks** — scrubbers, vents, and a passive vent with no pipes on their tiles; 2 orphaned yellow manifolds (one under a wall (12,11), one exterior (19,3)); 4 disposal trunks + 2 delivery chutes with zero connecting pipe. Dead systems confuse both players and linters — strip them or finish them.
- **Legacy id strings** — `"prisonext3"`, `"prisonint2"` betray that this hull was sliced out of a larger prison-station map; `"honkext3"` is the only ship-named one. Hardcoded button/door ids will collide once multiple modules share a z-level — namespace ids per ship/module.
- **Vestigial station landmarks** — `/obj/effect/landmark/start/mime` (15,11) is dead code in voidcrew (cryopod spawns only); remove on conversion, keep the remains decal as the joke.
- **Booby-trapped primary egress** — alpha-30 slip+teleport bluespace peels on all 11 exit poddoors and both bridge airlocks means every exit is a friendly-fire trap. Great bit; terrible default. Gags on critical paths should be telegraphed or optional.
- **Single-tile item bloat** — 123 individual egg objects on (24,8); needless init/physics cost for a sight gag. A handful would land the same joke.
- **Buried maintainables** — the only engine (12,1) is embedded at the map edge behind the SMES, serviceable only from space; lint-verified furniture-locked table at (25,23). Keep engines and unique loot reachable from the interior.

## Vibe read (render pass)

Render: `ship_honk-1.png` + heuristic lit overlay (`ship_honk-1-lit.png`, no wall occlusion).

**Room-by-room mood**
- **Main hall `POTASSIUM` — manic carnival.** The honeycomb bananium floor runs edge-to-edge with zero decal relief, so the whole crescent reads as one continuous circus tent; the grey industrial machines of the west workshop tip (autolathe (2,14), mech fab (4,8), ORM/silo (5-6,12)) sit on it like carnival concessions, not a shop floor. Clutter *is* the decoration: the three gold cosmohonk racks (7-9,11) are the brightest furniture on the map and read as prizes on a midway shelf.
- **SM annex `FUNNY ZONE PRIME` — disco-menace.** The blue light-up dance floor (`/turf/open/floor/light`) framing the conveyor carousel and shard is the render's one big color break: a reactor dressed as a stage. The red conveyor arrows circling the grey pad (13-15,3-4) sell "ride", not "engine" — visually completing the prank the study documents mechanically.
- **Prison nook (13-16,9-12) — sudden blackout.** Dark plating + hazard stripes + the white mime remains (15,11) is the only grim palette on the ship, and it lands because it interrupts the yellow field mid-hall. Gallows humor by pure contrast.
- **Bridge `HONKER CONTROL!!!!` — the one sincere room.** Wood floor, royal-blue tables, comfy chair inside a window arc: a tiny dignified captain's parlor, which on this hull is itself the punchline.
- **East hull edge — theatrical threat.** The hazard-striped poddoor wall (x26, y9-19) draws as a continuous warning band — the largest piece of "signage" on a ship that otherwise has none.

**Light** — the lit overlay shows the hall almost fully inside fixture radius, with only mild falloff mid-crescent and at the far-west tip; the self-lit dance floor makes the SM annex the brightest zone. The study's "dim, sparse" (0.62 fixtures/10) overstates the felt darkness: fixtures are few but their radii tile the space, and no dark-corner intent reads on the heuristic. (Soft contradiction; overlay lacks occlusion, so treat as directional.)

**Camera moments**
1. At the SM gallery windows (~(14,9)) looking south: blue disco floor, circling conveyors, the shard center-stage behind plasma glass — the ship's postcard.
2. The clown-car reveal: button (26,9) drops the entire 11-tile east wall (x26, y9-19) to open space — fans shimmering, near-invisible peels waiting.

**Contradictions with the study** — only the lighting note above; palette, clutter density, and "looks like a prank, not a workplace" all verify on the render.

**Rules for native-feeling modules**
1. Floor stays bananium honeycomb; any grey station tile larger than a single machine footprint reads as foreign hull. Accent floors only as one saturated set-piece (the disco-annex precedent).
2. No decals, no directional signage — zone with window galleries, prop clusters, and palette blackouts (the prison trick), never floor stripes.
3. Gags must be playable, not painted: anything that looks like a hazard or a prize must actually slip, flush, honk, or teleport; any new opening to space uses the poddoor + tiny-fan idiom.

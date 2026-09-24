# Ship Study — Siege-class Warship (ship_pirate_medieval.dmm)

Analyzed: `_maps/voidcrew/ships/ship_pirate_medieval.dmm` (15×9, 135 tiles: 79 floor, 24 wall, 32 `/turf/template_noop`), template `voidcrew/mapping/shuttles/pirate_medieval.dm`, minimap `data/minimaps/ship_pirate_medieval-1.png`. All coordinates BYOND (x right, y up, origin 1,1 bottom-left), extracted programmatically from the TGM.

## Identity & role

- **Class/name**: "Siege-class Warship" (`/datum/map_template/shuttle/voidcrew/pirate_medieval`, suffix `pirate_medieval`). Header comment: "TG Pirate Ship (Medieval)… Medieval warmongers from OUTER SPACE! Heavy threat." It is a port of tg's medieval-pirate event shuttle, refit as both a purchasable player ship and an NPC pirate.
- **Unlock cost**: `part_requirements = list(PART_CLASS_COMBAT = 2)` — 2 combat-class parts (`PART_CLASS_COMBAT` defined at `code/modules/ship_purchase/ship_economy_database.dm:21`).
- **Crew complement (7 slots)**: Warlord ×1 (officer, `/datum/outfit/job/captain/medieval`), Knight ×2 (security, `/datum/outfit/job/security/medieval`), Warmonger ×4 (assistant, `/datum/outfit/job/assistant/medieval`) — `voidcrew/mapping/shuttles/pirate_medieval.dm:11-31`.
- **Doubles as an NPC ship — confirmed.** `/obj/structure/overmap/ship/npc/pirate/medieval` at `voidcrew/modules/npc_ships/code/faction_pirates/faction_pirate_ships.dm:341-378` loads this same template: "siege warship… They don't know how it works either." Slow and tanky (`speed_limit = 0.35`, `thrust_power = 0.2`), slow targeting (`lock_time = 6 SECONDS`, `laser_cooldown_time = 6 SECONDS`), 3–6 basic-mob crew (captain + melee/ranged troopers), **boarding pods enabled (3–5 pods, 20 s cooldown)**, negotiable (demands 600–12000 credits, faction `"medieval"`, `territory_range = 2`).
- **Triple role**: on top of player jobs + NPC crew, the hull carries 5 tg ghost-role sleepers (see Systems) so observers can spawn as medieval pirates (`code/modules/antagonists/pirate/pirate_roles.dm:195-223`).
- **Layout serves the role**: a single open mead-hall with a throne, gore-feast clutter and an armory row, ringed by castle battlements (barricade + plasma-window embrasures), corner turrets and wall-mounted ship weapons. Two sally-port gangways flank the hall for boarding/sortie play; the whole ship is a boarding action set piece.

## Systems inventory

**Docking / spawn**
- `/obj/docking_port/mobile/voidcrew/pirate_medieval` — **×2: (2,2) and (8,1)**. Template sets `port_direction = 2` (SOUTH), `preferred_direction = 4` (EAST); the (8,1) instance overrides `preferred_direction = 1` (NORTH). Duplicate mobile ports on one template are an error: SSshuttle keeps the first found, `qdel`s the rest and logs a mapping warning (`code/controllers/subsystem/shuttle.dm:959-967`). The (8,1) port sits on the south iron door, consistent with `port_direction = SOUTH`.
- Cryopods (spawn points): **1×** `/obj/machinery/cryopod` at (10,7). Cryopods self-register into `shuttle.spawn_points` (`voidcrew/modules/cryo/machine.dm:18-21`); joiners are placed at `pick(spawn_points)` (`voidcrew/edits/mobs/new_player.dm:142`). **7 job slots vs 1 pod** — a real bottleneck for a full player crew; harmless for the NPC ship.
- Cryo console: `/obj/machinery/computer/cryopod` ("cryogenic oversight console") at **(10,8), mapped on a wall turf** and fully sealed: N = wall + laser turret (10,9), S = dense cryopod (10,7), E/W = fulltile plastitanium windows + wooden barricades (9,8),(11,8). It is `density = FALSE` with no interaction flags (`voidcrew/modules/cryo/console.dm:19-27`), and it is the ship's `cryo_console` that handles job slot swaps (console.dm:41-44) — **player-unusable as mapped** (no adjacent passable tile).
- Ghost-role spawners: 4× `/obj/effect/mob_spawn/ghost_role/human/pirate/medieval` at (2,4),(2,5),(14,4),(14,5) inside the side gangways; 1× `/warlord` at (8,3) beside the throne.

**Command**
- Helm: `/obj/machinery/computer/helm` (7,7) — reachable from (7,6).
- Weapons console: `/obj/machinery/computer/camera_advanced/ship_combat` ("weapons system", `voidcrew/modules/ship_combat/console/console_parent.dm:3-5`) at (8,7), with `/obj/item/assault_pod/medieval` (boarding-shuttle landing designator, `shuttle_id = "pirate"`, `code/modules/shuttle/mobile_port/variants/assault_pod.dm:66-74`) loose on the same tile.
- 1× intercom (6,7), 1× `/obj/machinery/shuttle_scrambler` (tg base "Data Siphon" — steals credits/locks cargo, `code/modules/antagonists/pirate/pirate_shuttle_equipment.dm:3-5`) at (9,7).

**Ship-combat hardware** (all `/obj/machinery/ship_combat/*`, voidcrew module)
- Cloaking device (9,2); interdictor (5,4); shield generator (11,7).
- 2× laser turret (6,9),(10,9) dir=SOUTH, **embedded in wood-wall turfs** on the north face.
- 2× missile launcher (4,8) dir=WEST and (12,8) default dir=SOUTH, also on wall turfs.
- 4× `/obj/machinery/porta_turret/syndicate/pirate` point-defense: (4,9) dir=9 (NW), (12,9) dir=5 (NE) on wall turfs; (4,1) dir=10 (SW), (12,1) dir=6 (SE) on open plating in `/area/template_noop` (exterior ledges).

**Propulsion & power**
- 2× `/obj/machinery/power/shuttle_engine/ship/electric` ion thrusters (5,1),(11,1) dir=SOUTH; they burn powernet energy and report SMES charge as fuel (`voidcrew/modules/shuttle/engine/electric.dm:30-51`).
- 2× propulsion engines L/R (1,2),(15,2) and 2× engine heaters (1,3),(15,3) on airless plating outside the hull, heaters behind fulltile plastitanium windows (heater `engine_power = 0` — set dressing, `code/game/shuttle_engines.dm:175-181`).
- Power chain: 2× `/obj/machinery/power/smes/full` (5,2),(11,2) behind fulltile reinforced windows; 9 cable segments forming a spine along y=2 from (5,1) to (11,2); 2× terminals (5,3),(11,3) dir=SOUTH facing their SMES — terminal link valid (SMES scans cardinals and matches `term.dir == REVERSE_DIR(direction)`, `code/modules/power/smes.dm:59-70`). **But** the terminal tiles carry no cable (input side dead) and there is **no generator of any kind** — the ship is a finite battery. Fine for a one-life NPC/event hull; a hard limit for a player ship.
- No APC anywhere — legitimately so: every one of the 101 ship tiles is map-edited to `requires_power = 0`.

**Atmospherics** — present but largely decorative (verified against connection code)
- 12× hidden supply manifolds: a straight spine y=5, x=3..13 (running under the fake stairs and gold doors) + one riser at (5,6).
- 3× `/obj/machinery/atmospherics/components/unary/vent_pump/on`: (8,4) dir=NORTH → connects to the spine at (8,5) ✓; **(2,5) dir=WEST and (14,5) dir=EAST point away from the pipes** (nearest pipes (3,5)/(13,5)) → disconnected (unary devices connect only on their `dir` side, `unary_devices.dm:14`).
- 1× `/obj/machinery/atmospherics/components/tank/air` (5,7) **dir=NORTH — its only port faces the window tile (5,8), not the riser at (5,6)** → the sole gas source is disconnected (mapped tanks connect on the `dir` side, `code/modules/atmospherics/machinery/components/tank.dm:103-105`).
- 0 scrubbers. 1× air alarm (5,4) with `/obj/effect/mapping_helpers/airalarm/all_access`.
- Net: the distro loop is sealed and one vent is live, but with the tank disconnected the network has no gas; vestibule vents are dead. Ship air is roundstart area air; breaches never refill.

**External airlocks / EVA**
- West gangway: column x=2, y=2..7 — outer iron door + tiny fan at (1,5), plus fan'd iron-door hatches to space at (2,2) and (2,7). East gangway mirrors it: (15,5), (14,2), (14,7). 6× `/obj/structure/fans/tiny`, 7× iron mineral doors total (incl. south dock door).
- **The main docking door (8,1) has no fan.**
- EVA/emergency gear: **none** — no suits, no oxygen tanks/internals, no extinguisher, no medbay. Medical = 2 poultices + 1 fire medkit on the armory table (10,2).

**Flagged missing/at-risk essentials**: single cryopod for 7 slots; cryo console sealed in a wall; air tank + 2 vents disconnected; no scrubbers; no power generation; no EVA gear; duplicate mobile docking port (runtime warning, one qdel'd).

## Layout structure

Single area: all 101 ship tiles are `/area/shuttle/voidcrew/pirate_medieval{requires_power = 0}`. **The four sub-areas defined in the .dm (bridge, armory, great_hall, engineering) are defined but never used in the map.** Zoning below is functional inference from the grid. Turfs: 55 stone (interior), 20 plating (gangways, SMES row, engine beds, turret ledges), 4 airless plating (exterior engine pods), 24 wood-mineral walls — 7 of which carry embedded turrets/launchers/cryo console.

| Zone (functional) | Bounds | Tiles | Contents |
|---|---|---|---|
| Command band ("bridge") | y=7, x=5..11 | 7 | air tank (5,7), intercom table, helm (7,7), weapons console + assault pod (8,7), scrambler (9,7), cryopod (10,7), shield gen (11,7); north wall ring y=8 = window/barricade embrasures + wall-niched cryo console |
| Great hall | y=4..6, x=5..11 | 21 | open feast floor; pipe spine down y=5; lanterns (6,4),(10,4); skull table (5,6); fermenting barrel (11,4); vent (8,4); interdictor (5,4); vomit (9,4), glass (8,6) |
| Throne row | y=3, x=5..11 | 7 | warlord spawner (8,3) + winged throne (9,3); gore feast (10,3): old blood, gib/body/limb decals, zombie meat, fork; rum+gibs table (11,3); armory cabinet (5,3) |
| Armory / SMES row | y=2, x=5..11 | 7 | spear table (6,2), bola table (7,2), medical table (10,2), cloak (9,2), 2 SMES shrines (5,2),(11,2), cable spine |
| West gangway | x=2, y=2..7 + door (1,5) | 7 | 2 ghost spawners, vodka, trash, dead vent; 3 space exits |
| East gangway | x=14, y=2..7 + door (15,5) | 7 | 2 ghost spawners, graffiti, dead vent; 3 space exits |
| Ceremonial entries | (3,5),(4,5) & (12,5),(13,5) | 4 | fake wood stairs + gold mineral doors, N/S windows on outer stair tiles |
| South dock door | (8,1) | 1 | iron door + (duplicate) mobile docking port; no fan |
| Exterior pods | (1,2),(1,3),(15,2),(15,3),(5,1),(11,1),(4,1),(12,1) | 8 | engines/heaters on airless plating, SW/SE turret ledges (`/area/template_noop`) |

**Topology**: one rectangular open room (x=5..11 core, x=4/12 wall ring with gold doors mid-flank) — there are no interior corridors at all. Circulation is trivially the hall itself; the two gangways are parallel 1-wide side passages that connect to the hall only through the stair+gold-door threshold at y=5. Entry points: 7 total breach points (3 per gangway + south dock door) — deliberately assaultable. Adjacency choices: bridge abuts cryo and shield (command triage within 2 tiles); armory sits between hall and engines so defenders gear up en route to either airlock; the throne sits center-south facing the hall entrance axis.

## Visual language & vibe

**(a) Inventory.** Floor palette: grey flagstone `/turf/open/floor/stone` everywhere inside (55 tiles) — castle floor; bare plating for gangways, engineering row and exterior (20+4). Walls: 24 `/turf/closed/wall/mineral/wood` — a timber keep. Doors: gold mineral doors (ceremonial inner), iron mineral doors (outer/utilitarian); fake wood stairs as threshold ramps. Decals: heavy filth — 18 dust, 9 dirt, old vomit, old blood + 3 gib decals, broken glass; 2 turf arrows in the gangways pointing inward through the gold doors ((2,5) dir=EAST, (14,5) dir=WEST). Trash spawners (6 garbage, 2 botanical, cigbutt, mess, graffiti) cluster in the gangways where the sleepers lie. Lighting: **zero light fixtures** (stats: 0.00/10 tiles) — illumination is two hand-lit lanterns (6,4),(10,4), machine glow (SMES, consoles, red weapons-console light), and starlight through 12 fulltile plastitanium windows + directional window pairs. Clutter 5.44/10 tiles at 2.52 obj/tile (dense-moderate), 1.39 pixel-nudged/10 — rum bottles, skulls and spears are hand-placed with pixel offsets.

**(b) The read.** This is a flying mead-hall that happens to have engines welded to it — the joke and the mood is "siege castle crewed by people who don't know how it works." The stone/timber/gold material story against the very anachronistic plasma windows and turrets sells it; the darkness sells it harder — two warm lantern pools in a big unlit hall, with the SMES units enshrined behind reinforced glass like relics in a reliquary. The clutter is explicit storytelling: somebody was *eaten* in this hall — old blood, gib body/limb, a slab of mutant-zombie meat and a fork at (10,3), a human burger and two rums on the table at (11,3), three skeleton heads arranged on the table at (5,6) as trophies, a thermite "fermenting" barrel and beakers at (11,4) (they're brewing something). The throne (winged wood chair, (9,3)) sits one tile from the warlord's body-bag sleeper (8,3) — the Warlord wakes up and takes his seat over the feast remains. Symmetry: the hull is near-mirror west/east (gangways, engines, heaters, SMES shrines, embrasures), deliberately broken by the throne/feast arm off-center south and the asymmetric gangway clutter — martial order outside, barbarian mess inside. Camera moments: (1) stepping up the fake stairs through the gold door into a lantern-lit hall, throne dead ahead, skulls on the left table; (2) the feast-of-gibs table under the cryopod and shield generator — the ship's tonal thesis in one frame; (3) from outside, a wood-walled longship-castle bristling with corner turrets and plasma embrasures. **Rules for a native-feeling module**: (1) stone floors, wood-mineral walls, mineral doors only — no metal tiles, no standard airlocks, no corporate trim; (2) no electric light fixtures — lanterns/candles and deliberate dark corners; (3) clutter must be trophies, feast remains and dirt — anything clean, clinical or NT-styled will read as off-hull instantly.

## Modularization assessment

**This hull should not be converted.** At 15×9 with 79 floor tiles and a single open room it is below any sensible slot granularity; it has no `/obj/modular_map_root/ship_upgrade` markers; the interior has no corridor spine to hang modules off; and its identity depends on the tight throne/hall/armory/gangway composition, not on swappable departments. It's also a dual-purpose NPC/ghost-role set piece whose NPC tuning (boarding pods, negotiation) assumes this exact layout. Sections worth harvesting as module content for other hulls:

- **Sally-port gangway (1×6 + outer door)** — x=2 y=2..7 or x=14 mirror: fan'd iron-door hatches on three faces, directional windows on the inner face, trash/filth dressing. A ready-made boarding/airlock module for combat hulls.
- **Ceremonial threshold (4×1)** — (3..4,5)/(12..13,5): fake-stairs pair + gold door + N/S windows + hidden manifold crossing. Packages as a "keep gate" entry module.
- **Command band (7×2)** — y=7..8, x=5..11: helm + weapons console + cryopod + shield gen + scrambler behind a window/barricade battlement wall; a complete compact bridge for a small warship (fix the cryo console placement when extracting — see below).
- **SMES shrine detail (1×2)** — SMES behind a fulltile reinforced window on plating (5,2..3): zero-access but handsome "power relic" dressing.

Permanent-hull note for any future extraction: bridge band, engine row, both gangways and the throne are load-bearing for the ship's identity; nothing here is genuinely redundant.

## Patterns worth copying / anti-patterns

**Copy**
- **Battlement armor band**: fulltile plastitanium window + crude wooden barricade stacks (10 tiles: y=8 x=5,7,8,9,11; y=3 x=4,12; y=1 x=6,10) — cheap spaced armor that reads as castle crenellation and matches the lint-false-positive-prone "window arc" idiom intentionally.
- **Single hidden trunk atmos spine**: one straight manifold4w run under the central axis (y=5, x=3..13) crossing doors/stairs — simplest possible distro topology for a small hull (but see vent/tank defects before copying literally).
- **Zero-power lighting**: lit lanterns instead of fixtures pair correctly with the `requires_power = 0` area — nothing on this ship needs an APC, which is exactly right for an NPC/event hull.
- **Threshold choreography**: fake stairs + gold door + arrow decals funnel entrants onto the hall's centerline facing the throne — strong 4-tile composition for module entries.
- **Ghost spawners placed in defensible vestibules** ((2,4),(2,5),(14,4),(14,5)): sleeper pirates wake inside the airlock gangways, already between boarders and the hall.

**Avoid (all verified)**
- **Duplicate mobile docking port** ((2,2) and (8,1)) — SSshuttle qdels one at load and logs a warning (`shuttle.dm:963-965`); which survives is iteration-order dependent, and the two instances disagree on `preferred_direction` (4 from template vs 1 override at (8,1)). One port per template, placed on the actual dock door.
- **Disconnected atmos source**: air tank (5,7) dir=NORTH faces away from its riser (5,6); tank.dm:103-105 connects mapped tanks on the `dir` side only. Vents (2,5) dir=WEST and (14,5) dir=EAST likewise face away from the spine (unary connect = `dir`, unary_devices.dm:14). Result: 2 of 3 vents dead, and the live one (8,4) has no connected gas. Check device `dir` against pipe adjacency, not icon preference.
- **Console sealed in a wall**: cryo console (10,8) on a wall turf, all four neighbors dense — it's the ship's job-slot-swap console and is human-unusable. The lint's "machine at (8,8) has no clear adjacent tile" is the same class of catch; (8,8) itself is a window/barricade stack (no machine), the real sealed console is at (10,8). Wall-niche machinery must be non-interactive dressing or reachable.
- **Spawn points ≪ crew size**: 1 cryopod for 7 job slots; `pick(spawn_points)` means sequential re-use of one pod. Match pod count to at least officer+half the crew on player-purchasable hulls.
- **Battery-only power**: 2 full SMES, no generator, SMES input terminals on cable-less tiles (5,3),(11,3) — output side works, recharge impossible. Acceptable for one-life NPC ships; a trap if this hull is flown by players long-round.
- **Machinery on wall turfs**: 7 wall tiles carry turrets, missile launchers or the cryo console — fine visually as hull mounts, but hostile to tile-based module cutters and to every lint/reachability heuristic; prefer wall-adjacent floor mounts in modular content.
- **Defined-but-unused sub-areas**: the .dm defines bridge/armory/great_hall/engineering areas the map never uses, while every tile relies on a map-edit `requires_power = 0`. A swapped-in module using stock areas (without that edit and with no APC) would spawn dark and unpowered — module authors must replicate the var edit or the ship's power contract.
- **Missing fan on the main dock door** (8,1): every other space exit has a tiny fan; the primary docking door doesn't.
- **Jobs without facilities**: 2 Knights (security) get no brig/lockers, 4 Warmongers no dorms, medical is one table — acceptable raid-boat minimalism, but don't let job slots outrun even token facilities on player hulls.

**Lint triage** (heuristics verified by eye): "unreachable pockets" at (1,2),(1,5),(5,1),(11,1),(14,5),(15,2) etc. are exterior engine pods and entry doors — expected. "Furniture-locked (5,7)" is the air tank — dense machinery, fine. "fake_stairs has no wall" ×4 — false positive: fake stairs are floor-plane decorative overlays (`code/game/objects/structures/fake_stairs.dm:9-10`), not wall mounts. The one genuinely actionable lint-adjacent defect is the sealed cryo console (real location (10,8)).


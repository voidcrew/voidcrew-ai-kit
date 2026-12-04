---
name: Overmap
description: The shared star-system map ships fly across - static safety zones, hazards, lazily generated planets and ruins, sensors and charting, autopilot, derelict cleanup and the round-ending jump.
type: feature
status: wip
category: combat-ships
related: [modules/ship_combat, modules/npc_ships, modules/missions, modules/trade, modules/player_outposts, modules/shuttle, modules/research, modules/comms, core/mapping, core/defines-and-helpers]
last-touched: 2026-09-25
---

# Overmap

> A 51x51 tile star-system map where each crew's ship is a token. You fly between tiles to find planets, ruins, asteroid fields, nebulae, outposts and other ships, while three fixed rings around the sun decide where PvP is legal.

## Overview

The overmap is the strategic layer that ties the rest of Voidcrew together. Crews do not live on one station. Their shuttle is a token on a shared tile map, and they fly it toward planets to mine and loot, space ruins to scavenge, trader outposts to shop, or other ships to talk to, fight or rob. Hull integrity is tracked here too. Storms and asteroid fields damage the real shuttle when the token crosses them.

The map has three concentric zone bands around the central star. Code calls them `ZONE_GREEN`, `ZONE_YELLOW` and `ZONE_RED`. Players see them as **Neutral**, **Contested** and **Lawless**.

| Band | Where | Ship weapons | Interdiction, boarding, forced docking |
|------|-------|--------------|----------------------------------------|
| Green / Neutral | inner ring around the star (under 33% of map radius), about 9% of chart tiles | off | off |
| Yellow / Contested | middle ring (33% to 66%), about 27% | off | allowed |
| Red / Lawless | outer ring (66% and beyond, including the map corners), about 64% | allowed | allowed |

Player ships spawn in green, so danger rises as crews fly outward. The order was the reverse (green outside, red around the star) until PR #445 on 2026-09-25. Older plans, audits and memories may still describe the old layout.

Zones are dealt once at roundstart and never move. Crossing a band boundary costs a 10 second transition (`ZONE_TRANSITION_TIME`). The ship stops and waits, so nobody can dart into safe space mid-fight. For the same reason no teleport of any kind crosses a band boundary (`zones/zone_teleport.dm`; list of guarded paths in the kit's player-abuse-review `move-and-teleport.md`). Zones also scale content: outer bands get harsher planet weather, denser fauna, more ore, rarer nebula gases and red-band radiation storms on planets.

The round ends with a bluespace jump. A passed transfer vote (or an admin verb) calls `SSovermap.request_jump()`. The jump starts 10 minutes later and completes 2 minutes after that, which ends the round.

## How it works

### Subsystems and startup

- **`SSovermap`** (`code/controllers/subsystem/overmap.dm`). `Initialize()` runs, in order: `create_map()` (map turfs, coordinate-labelled edge turfs, and `relocate_lobby()` so lobby players cannot scout the live map), `setup_sun()`, `setup_planets()`, `setup_space_ruins()` (48 to 72 ruin signals), `setup_trader_outposts()` (one per band, interiors pre-loaded), `setup_dangers()` (hazards are planned last, around the destinations; see Chart generation below), the Vestige, contested-cache and lich-lair schedulers from other modules, then `spawn_initial_ship()`.
  - Only one hull spawns at init. Once turnout is known, `SSticker` calls `scale_roundstart_fleet(ready_count)`: one free hull per 6 ready players, at most 4. Each is a random modular hull with a random theme and random modules (`spawn_free_hull()`), placed in the green band.
  - Its `dependencies` list makes it init after mapping, atoms, air, lighting and shuttle. It also runs during the lobby.
  - `fire()` runs every second. It prunes deleted ships, unsticks ships whose dock or undock callbacks were lost (`check_manoeuvre_stalled()`), runs the derelict sweep and the worldgen watchdog.
- **`SSovermap_zones`** (`zones/zone_controller.dm`). Assigns every overmap turf to a `/datum/overmap_zone` by straight-line distance from the centre. `calculate_zone_for_turf()` calls `SSovermap.get_zone_band_for_turf()`, which applies `ZONE_INNER_RING_RATIO` / `ZONE_MIDDLE_RING_RATIO`, so placement before zone init and the assigned zones always agree. It also tints the turfs, and answers `weapons_allowed_at()`, `interdiction_allowed_at()`, `get_zone()` and `get_zone_type_anywhere()`. The last one resolves turfs inside a planet or ruin interior back to that site's overmap tile. `zone_weather.dm` scales planet storms through the `COMSIG_WEATHER_TELEGRAPH` signal. Its `fire()` does nothing.
- **Worldgen queue** (`code/controllers/subsystem/worldgen_queue.dm`). A FIFO lock (`worldgen_claim()` / `worldgen_release()`) on `SSovermap` around heavy generation: planet builds and teardowns, space ruin and asteroid field loads and teardowns. Flat encounters (empty-space docking, outposts, the colosseum) are deliberately not queued so boarding never waits on someone's planet. A watchdog in `fire()` force-releases a job that died.
- **`SSshuttle` extensions** (`code/controllers/subsystem/shuttle.dm`). `create_ship()` loads a ship template through a serialized template-load lock. The same file holds the legacy admin client verbs (Respawn Initial Ships, Spawn Specific Ship, Initiate Jump, Cancel Jump, Team Panel, and the NPC ship verbs).

### Overmap objects

- **Base type** `/obj/structure/overmap` (`_overmap.dm`). Tracks co-located objects in `close_overmap_objects`. Key hooks:
  - `ship_act()` is what happens when a ship interacts with it (usually docking).
  - `get_dock_description()` names the object on the helm's Dock button. Null means "not dockable".
  - `start_level_load()` / `is_loading()` / `is_loaded()` / `get_interior_footprint()` cover lazily built interiors.
  - `survey_value` feeds the survey console.
  - A combat-target API (`is_combat_targetable()`, `get_combat_*()`) lets ship weapons target non-ships, used by raidable player outposts.
  - Hangar-berth host vars used by trader and player outposts.
  - `parallax_theme` sets what crews see out the windows.
  - `broadcast_fleet_waypoint()` charts a site on every helm (see Sensors below).
- **Types in this module:**
  - `/star`: the central sun. Info datums live in `behaviour/stars.dm`.
  - `/planet`: a planet contact, backed by a `/datum/overmap/planet` in `behaviour/planets.dm`.
  - `/planet/empty` and `/planet/empty/crashed_ship`: the dock-in-empty-space placeholder and the crash site.
  - `/dynamic`: generic encounter, also the parent of player outposts.
  - `/space_ruin`: a derelict signal.
  - `/event` subtypes: `meteor` (asteroid storm, landable), `emp` (ion storm), `electric` (electrical storm) and `nebula`.
  - `/ship`: player ships. `/ship/npc` comes from [[modules/npc_ships]]. Trader outposts are defined in [[modules/trade]].
- New overmap object types must also be mapped in the survey code, in `get_related_celestial_list()` / `get_related_celestial()` in `voidcrew/modules/shuttle/survey/_survey_datum.dm`.

### Site interiors: lazy loading and the slot lattice

- Planets, space ruins and asteroid fields start as contacts with no interior. Docking at an unbuilt site calls the ship's `request_site_load()`, which calls `start_level_load()` on the site. The build runs in the background behind the worldgen queue. The helm stays free, and `COMSIG_VOIDCREW_SITE_LOAD_FINISHED` resumes the approach if the ship is still stopped on that tile.
- Interiors are tenants of a map-zone slot. `SSovermap.claim_free_slot(tenant_class, owner)` hands back a `/datum/map_footprint` (`voidcrew/datums/map_footprint.dm`, slot register in `voidcrew/datums/map_zones.dm`).
  - Terrain planets and flat encounters pack up to four per z-level, in 123x123 cells.
  - `MAP_TENANT_CLASS_SOLO` tenants (roundstart planets, oversized ruins) own a whole level.
  - Player outposts use their own class.
- Each site has two 56x40 reserve berths (`first_dock_taken` / `second_dock_taken`).
- **Cleanup.** An emptied interior counts down and unloads. Planets wait 5 minutes if visited and 15 minutes if never visited, with up to 10 minutes of extra grace for disconnected players (`PLANET_*` defines in `voidcrew/_DEFINES/planet_defines.dm`). Ruins use the same 5/15 split (`RUIN_*` defines).
  - An unloaded planet moves to a free tile in its original zone band as an undiscovered contact.
  - An emptied space ruin is replaced by a fresh signal elsewhere. Rare rumour ruins are not replaced, and ruins that a live contract points at stay where they are.
  - Roundstart planets (`preserve_level`) never unload.
- **Dynamic planets.** `dynamic_planets_per_type` (6) unbuilt markers are placed for each of lava, ice, jungle, beach and wasteland, minus any type SSmapping preloaded. Band choice and position are covered under Chart generation below. They are named "Lava Planet II" and so on.
- **Capacity.** BYOND never frees a z-level, so there is a configured ceiling. When a load is refused for lack of map volume, `site_load_refused_for_capacity()` tells the crew and retries.

### Chart generation (`generation.dm`)

- **The planner.** `/datum/overmap_layout` is an atom-free plan of the chart: every tile inside the looping boundary, its band, its cardinal neighbours, and the star as a permanent obstacle. `SSovermap.get_overmap_layout()` builds one from whatever is already placed. Planets, ruins and hazards all use it, and so do the unit tests.
- **Destination spacing.** `pick_destination()` weights each free tile by its squared distance to the nearest destination, clamped to 1-16. Beyond 4 tiles every candidate weighs the same, so spacing is soft and nothing snaps into exact gaps. Tiles within 1 of the star are never used.
- **Planets** (`setup_planets()`). Pass 1 puts one of each dynamic type in green. Later passes go to `least_dense_band()`, the band with the fewest planets per tile, counting preloaded planets. On the 51-tile map that gives 5 green, 8 yellow and 17 red (production round 107). `spawn_dynamic_planet()` returns null when a band is full so the caller can try another band without mismatching the planet's difficulty.
- **Ruins** (`setup_space_ruins()`). Templates are chosen first, then `plan_destinations()` samples up to 12 complete layouts. It keeps the first where no tile is more than 10 tiles from a destination and 95% of tiles are within 6. Otherwise it keeps the best and logs that the target was missed.
- **Hazards** (`setup_dangers()` → `generate_hazards()`). Each band has a tile budget: 15% of green, 30% of yellow and red. Seeds go to the least dense band. The guaranteed event list is dealt first, then weighted picks, with double weight for types the band does not have yet. `grow_cluster()` grows an irregular patch up to radius 3, decaying spread by 0.6 per step, capped by the type's `max_cluster_size`. Hazards never go on destinations or next to the star.
- **Repairs.** Every hazard tile gets a clear cardinal neighbour to approach from. `connect_clear_space()` then makes clear space connected with cardinal moves, inside each band and across the whole chart. It does this by opening the thinnest patch between regions (multi-source BFS), not by carving roads to the star. Repairs only remove hazards, so the loop converges. `ensure_event_supply()` retypes surplus tiles to restore any guaranteed type a repair removed and the `MIN_OVERMAP_ASTEROID_FIELDS` minimum (18 tiles). If clear space cannot be connected, `setup_dangers()` CRASHes. Atoms are created only after the plan passes. dd.log gets per-band density and the count of tiles removed (round 107: about 606 hazard tiles, 150 mining tiles, 81 removed).
- The old orbit-based seeding is gone: no travel-lane spokes, ring loops, per-orbit 35% cap or 90 degree arc limit.

### Hazards
- **Effects.** Entering a hazard tile calls `check_hazards()` → `apply_hazard_effect()` in `ship_damage.dm`. Everything except meteors has a 3 second cooldown.
  - Asteroid storms throw a meteor at the hull on every tile.
  - Ion storms stop the ship dead and set off EMPs aboard.
  - Electrical storms strike lightning (grounding rods catch bolts), overload lights and trickle charge into SMES units.
  - Nebulae seep their gas into the hull. Tritium nebulae irradiate the crew unless a nebula shielder is running.
- **Nebulae.** Each rolls a gas from its band's table, and deeper bands carry rarer gases. Ships can hide in one (`hide_in_nebula()`), which removes them from other ships' charts and targeting. Running a ram scoop blocks and breaks that concealment. Scooping itself lives in [[modules/shuttle]] (`engine/gas_harvest.dm`).
- **Asteroid fields.** A meteor event carves a rock field with a map generator when a ship docks. Ore and any expedition cache are rolled each time a field loads, and mob packs guard it. When a spent field unloads it moves to a free tile in its band (`relocate_field()`) and ship charts forget it; with nowhere to go it stays and regrows.

### Ship token and flight (`ship.dm`)

- **What the token holds.** `/obj/structure/overmap/ship` holds the docking port (`shuttle`), source template, `ship_account`, `ship_team`, manifest, job slots, `upgrade_selections`, `theme`, join password and crew-only airlocks, and captaincy state (acting captain, elections; see [[modules/captain_management]]). It also holds the shield state that [[modules/ship_combat]] uses.
- **Fly-by-wire.** Every manual control goes through `command_course()`. It kills drift in the wrong direction, burns the missing axes, and lets the ship coast at the throttle's cruise speed (`check_cruise()`). `tick_move()` steps one tile by the signs of the velocity and wraps at the map edges (`overmap_wrap_x()` / `overmap_wrap_y()`).
- **Helm controls.** The helm (`voidcrew/modules/shuttle/helm/_helm.dm`) offers a compass rose, WASD/arrow keyboard flight (`set_course`) and a Dock button. If the ship is slower than half max speed (`DOCK_ASSIST_SPEED_FRACTION`), Dock finishes the stop itself.
- **Zone transitions.** A crossing is caught on the step that actually leaves a zone (`zone_crossing()` → `start_zone_transition()`), so coasting ships and autopilot ships pay it too. The ship stops, waits 10 seconds, then `complete_zone_transition()` moves it and resumes the course it was flying. The Stop button cancels. `COMSIG_VOIDCREW_SHIP_ZONE_TRANSITION_START` is sent at the start; NPC pirates listen for it. `Moved()` logs every crossing, with who was aboard, for moderation (`zones/zone_logging.dm`, format described in `ZONES.md`).
- **Docking.**
  - `dock()` has a 10 second warmup (`DOCK_WARMUP_TIME`). `undock()` is the reverse.
  - `dock_in_empty_space()` makes or reuses a `/planet/empty` placeholder on the tile.
  - Ship-to-ship docking is a request/accept handshake through `ship_act()` on the other ship.
  - `dock_ships_directly()` berths the two hulls exit-to-exit (airlocks touching) on the tile's `/planet/empty`. If that fails it falls back to `dock_ships_to_reserve_ports()`: two separate berths with no airlock contact. On `master`, `position_docks_for_direct_docking()` drops the first berth at the site's centre and then re-orients it with `adjust_dock_to_shuttle()`, which slides it up to ~45 turfs toward an edge. Only small hulls then fit across from it, so most pairings get separate berths; a playtest saw a Scarab do this against the silverscale and geode pirates. Branch `feature/pirate-raider-ai` (2026-11-07) sizes both berths to their hulls and centres the pair in the 123-turf site instead. Two maximum hulls span 113 turfs, so any legal pair fits. The test is `voidcrew_direct_docking_centred`.
- **Integrity.** Hull mass is tracked by signals (`setup_mass_tracking()`: turf changes, removals, expansion) instead of polling. The state latches between NOMINAL, CRITICAL and DISABLED with hysteresis:
  - The damage allowance is 50% of baseline mass, with a floor of 60 mass.
  - The critical klaxon starts at 80% of the allowance lost and clears at 70%.
  - DISABLED calls `on_ship_destroyed()` → `crash_land()`. Unless the ship is already docked, it lands on the planet below it, or on a new crashed-ship site.
  - A 3 minute undock lockout runs from the moment of failure.
  - Defines are in `voidcrew/_DEFINES/overmap.dm`.
- **Derelict lifecycle.** `sweep_derelicts()` runs once a minute while the round is live.
  - A hull with no active crew for 20 minutes is abandoned and becomes claimable at the helm.
  - 20 minutes after that it despawns.
  - A hull berthed at a dynamic site with nothing alive there for 5 minutes is force-undocked, so the site can unload.
  - `has_active_crew()` counts a landing party at the docked site as crew.
  - Ships docked at a player outpost are exempt from all three clocks. Live NPC ships are exempt from the crewless clock.

### Autopilot (`ship_autopilot.dm`)

- `engage_autopilot()` plans an 8-way A* course over the wrapping grid. Every storm and asteroid field is a wall. So are radioactive (tritium) nebulae; other nebulae are passable. Zone crossings are charged their real 10 second wait. The only crew preferences are which bands the course may enter (`allowNeutral` / `allowContested` / `allowLawless` on the helm).
- Navigation uses a private, complete hazard map (`SSovermap.autopilot_hazards`). It never charts anything, and only the course itself goes to the client.
- A course is kept until something blocks it, the ship leaves it, or the preferences change. There is no timed replan. Steering runs once per tile crossing through `autopilot_aim_drift()`, the same primitive manual flight uses.
- **Disengage.** Manual helm input, docking, concealment, interdiction, a weapons lock, hull hits, boarding pods and entering a hazard all disengage it. The ship is left coasting, not braked. On arrival it stops. A travel-and-dock course then hands off to the normal docking path (`overmap_object_act()`).
- Covered by `code/modules/unit_tests/voidcrew_autopilot_course.dm`.

### Sensors, chart and waypoints

- **Two rings** (`ship_sensors.dm`).
  - The view ring (`SHIP_VIEW_RANGE` = 4) is free and live. Everything seen in it is recorded in `discovered_contacts` for the rest of the round, so flying a sector charts it.
  - The sensor ring (`get_sensor_range()`) is 4 at base and 6 / 8 / 10 with the `radar_array` / `radar_array_advanced` / `radar_array_elite` nodes from [[modules/research]].
  - The techweb comes from the ship's onboard R&D server (`get_research_web()`, via `GLOB.ship_research_servers`). If there is none, an authorized outpost research relay is used.
- **Active scan.** `active_scan(category)` has three options.
  - "Planets" and "Ruins" chart scannable statics within sensor range as waypoints.
  - "Ships" identifies vessels in the view ring.
  - The 1 minute cooldown (`SENSOR_SCAN_COOLDOWN`) is only spent if a scan finds something.
  - Tier 2 radar names ruins (`can_identify_ruins()`). Tier 3 tracks and names every vessel out to the sensor ring (`can_scan_ships()`).
- **What scans cannot find.** Hazards are never scannable. Star charts (`star_chart.dm`; green, yellow and red slates sold through `voidcrew/modules/trade/shop_catalog_charts.dm`) record a whole band, storms included. Vessels are never recorded. An unidentified one reads "unknown contact". `knows_vessel()` is the single identity check: a scan, a hail, a weapons lock, or tier 3 radar.
- **Helm data.**
  - `get_contact_snapshot()` (1 second cache) builds the live list: the view ring, trader outposts (always listed), player outpost adverts, vessels, distress beacons at any range, and waypoints.
  - The larger remembered table (`get_charted_contacts()`) rides static UI data and is pushed on discovery, batched over 5 seconds.
  - Crews can dismiss and restore entries.
- **Waypoints** (`ship_waypoints.dm`). A `/datum/ship_waypoint` is keyed by `source_key`, so a re-push updates in place. The optional `tracked_target` weakref follows a moving target, such as a pirate bounty. Sites that announce themselves (the lich lair, the colosseum, contested caches) register in `GLOB.overmap_fleet_beacons`, so ships built later still get the waypoint.
- **Transmissions** (`ship_transmissions.dm`). Helm hails reach ships in the sender's view ring, keep a log of 8, and reveal the sender.
- **Distress beacon** (`ship_distress.dm`). It repeats on Wideband every 3 minutes and draws the hull on every chart at any range. The message is never verified; that is by design, so it can be used as a lure.

### Smaller pieces

- **Ship alerts** (`ship_notify()` in `ship.dm`). The short chat alerts (docking, autopilot, zone transitions, combat and the rest) only reach crew who are with the ship: aboard it, aboard a ship it is docked with, or off-hull at the same site on the same z (`crewmate_near_ship()`, the same scoping as the crew monitor). Pass `anywhere = TRUE` for news that is not about the ship; player outposts do this so their owner hears raids and docking requests from anywhere.
- **Context parallax** (`_overmap.dm`). Crews over or inside an asteroid field, nebula or planet see a matching parallax backdrop.
- **Ghost orbit menu** (`ship_orbit_poi.dm`). Player ships appear in it, and following one drops the ghost aboard.
- **Screentip** (`zones/zone_screentip.dm`). When screentips are idle, they show the player's current zone.
- **Admin tools.**
  - The Overmap Management panel (`voidcrew/modules/admin/overmap_management.dm`, `OvermapManagement.tsx`) inspects and manages contacts, interiors and docking ports. Player outposts are excluded; they have their own tool.
  - The "Zone Status" verb is in `zones/zone_admin.dm`.

## Key files

All paths below are under `voidcrew/modules/overmap/code/` unless they start with `voidcrew/`, `code/` or `tgui/`.

- `controllers/subsystem/overmap.dm`: `SSovermap`, init pipeline, planet/ruin/outpost placement, zone band math (`get_zone_band_for_turf()`), roundstart fleet, derelict sweep, bluespace jump, slot claiming
- `modules/overmap/generation.dm`: `/datum/overmap_layout` chart planner (destination spacing, hazard budgets, connectivity repair), `least_dense_band()`
- `controllers/subsystem/worldgen_queue.dm`: FIFO worldgen lock and watchdog
- `controllers/subsystem/shuttle.dm`: `create_ship()`, legacy admin verbs
- `modules/overmap/_overmap.dm`: base `/obj/structure/overmap`, combat-target API, context parallax
- `modules/overmap/ship.dm`: player ship token; flight (`command_course`, `check_cruise`, `tick_move`), zone transitions, docking, integrity, crew/captaincy, shields, derelict claim
- `modules/overmap/ship_autopilot.dm`: A* planner and steering
- `modules/overmap/ship_damage.dm`: hazard effects, integrity alarms, crash landing
- `modules/overmap/ship_sensors.dm`: view/sensor rings, active scan, contact snapshot, charted contacts
- `modules/overmap/ship_waypoints.dm`: waypoints, fleet beacons, compass bearing helper
- `modules/overmap/ship_distress.dm`, `ship_transmissions.dm`, `ship_orbit_poi.dm`: distress beacon, hails, ghost orbit menu
- `modules/overmap/planet.dm`, `dynamic_object_defines.dm`, `behaviour/planets.dm`: planet contacts, build/unload lifecycle, planet datums, empty-space and crash-site encounters
- `modules/overmap/space_ruin.dm`: ruin signals, load/unload, replacement
- `modules/overmap/events.dm`: hazard types, landable asteroid fields, nebula gas tables, event pick lists
- `modules/overmap/stars.dm`, `behaviour/stars.dm`: stars
- `modules/overmap/star_chart.dm`: star chart item
- `modules/overmap/zones/`: `SSovermap_zones`, zone datum, weather scaling, zone logging, screentip, admin verb; `ZONES.md` design notes
- `game/turfs/open/overmap.dm`, `game/turfs/closed/overmap.dm`, `game/area/areas/overmap.dm`: overmap turfs, edge turfs, area
- `voidcrew/_DEFINES/overmap.dm`, `voidcrew/_DEFINES/overmap_zones.dm`: map size, integrity bands, derelict clocks, zone constants and planet scaling
- `voidcrew/datums/map_footprint.dm`, `voidcrew/datums/map_zones.dm`, `voidcrew/_DEFINES/planet_defines.dm`: slot lattice shared by all site interiors
- `voidcrew/modules/shuttle/helm/_helm.dm`, `tgui/packages/voidcrew_tgui/interfaces/HelmComputer.tsx`: helm console and chart UI
- `voidcrew/modules/admin/overmap_management.dm`, `tgui/packages/voidcrew_tgui/interfaces/OvermapManagement.tsx`: admin panel
- Unit tests: `code/modules/unit_tests/voidcrew_autopilot_course.dm`, `voidcrew_overmap_management.dm`, `voidcrew_planet_cleanup.dm`, `voidcrew_zone_logging.dm`; `voidcrew/modules/unit_tests/overmap_spawn_density.dm` (band allocation, barrier repair, 32 batch layouts with 48-72 ruins, real-boot density)

## Related systems

- [[modules/ship_combat]]: weapons ask `SSovermap_zones.weapons_allowed_at()` / `interdiction_allowed_at()`. Targeting needs both ships outside green. Shield state lives on the ship token.
- [[modules/npc_ships]]: pirate ships are `/ship/npc` tokens on this map. They listen for zone-transition starts to drop hails. Bounty tracking pushes moving waypoints.
- [[modules/missions]]: contracts push waypoints on accept, claim space ruins (`mission_claims` / `mission_locked`) and draw from `GLOB.space_ruin_signals`.
- [[modules/trade]]: trader outposts are placed one per band by `setup_trader_outposts()`. Star charts and rumour tips are sold there.
- [[modules/player_outposts]]: outposts are `/dynamic` tokens using the combat-target API and hangar-berth vars. Ships docked there skip the derelict clocks.
- [[modules/shuttle]]: the helm console, survey console and ram scoop live there. `create_ship()` spawns tokens.
- [[modules/research]]: the radar array nodes set sensor range and identification tiers.
- [[modules/comms]]: distress beacons repeat on Wideband.
- [[modules/contested_cache]], [[modules/lich]], [[modules/colosseum]]: sites that broadcast fleet-wide waypoints and are scheduled from `SSovermap` init.
- [[core/mapping]]: `SSmapping` preloads roundstart planets and ruin template lists that `setup_planets()` / `setup_space_ruins()` consume.
- [[core/defines-and-helpers]]: `_DEFINES/overmap.dm`, `overmap_zones.dm`, `ship_defines.dm`, `ship_signals.dm`, `planet_defines.dm`.
- [[Planets-audit]], [[Gas-economy]], [[plans/radar-sensors]], [[plans/helm-ui]]: design context for planets, nebula gas, sensors and the helm.

## Status & known issues

- Status: `wip`. Heavy churn through September 2026 (autopilot rewrite, slot lattice, planet unload countdowns, admin panel, derelict rules, reversed zone rings and generation rewrite).
- [ ] The star is inside green since the rings were reversed. A star survey (1,000 points and 1,000 credits, once per ship) and the Elite survey tier's "1 star" requirement used to mean entering red; now they are a safe trip. Star-survey contracts got easier the same way. TODO: needs human input on whether to rebalance.
- [ ] The autopilot was rewritten from scratch. The August 2026 plan included per-hazard flight-policy toggles (cross asteroid fields, ion storms or EMP clouds; avoid hostiles; hazardous landing). The planner that shipped has zone toggles only and treats every hazard as a wall. TODO: needs human input on whether the August playtest complaints (looping routes, flip-flopping, flying into storms) are resolved, and whether the per-hazard toggles are still wanted.
- [ ] `COMSIG_SHIP_ZONE_CHANGED` is defined, and the combat console registers for it, but nothing sends it. The console enforces the zone rules from its move handlers instead, so those zone-change handlers are dead code. `COMSIG_GLOB_ZONE_SHIFT` / `_WARNING` are leftovers from the old rotating-zone design.
- [ ] `ZONES.md` lists zone colours (`#88ff88` and so on) that differ from the defines (`#00ff00`, `#ffff00`, `#ff0000`).
- [ ] `modules/overmap/readme.md` still says new types go in `celestial_lists_map` in `survey_computer.dm`. That map no longer exists; the mapping is now in `_survey_datum.dm`.
- [ ] Old TODO markers are still in the code: `// voidcrew TODO: add the rest of overmap shit later` (`_overmap.dm`), `// voidcrew TODO: reimplement wormholes once ships are working again` (`events.dm`), the "SSovermap originally fired to apply the planet effects" note in the `SSovermap` header, and two `// TODO - MULTI-Z VLEVELS` markers (`calculate_turf_above/below`).
- [ ] Dead code:
  - `handle_wraparound()` is superseded by the `tick_move()` wrap.
  - The ship's `Bump()` override has a commented-out body and never calls its parent.
  - A commented `tick_autopilot` timer is left in `complete_dock()`.
  - `surveyed_tiles` (`mark_surveyed()` / `is_tile_surveyed()`) is written on every contact rebuild but only read by a unit test.
- [ ] TODO: needs human input on whether the older report that player shuttles get destroyed during ruin lazy-load still reproduces. Later fixes cover landing debris and docked ships during site teardown, but there is no record of this exact case being closed.
- Last meaningful change: 2026-09-25 (PR #445: zone rings reversed so crews start in green at the centre; chart generation rewritten around `/datum/overmap_layout` with area-based planet allocation, soft ruin spacing and guaranteed hazard-free routes).

## Ideas / future work

Already implemented and removed from this list: parallax per overmap object type (context parallax), landable meteors (asteroid fields), extractable nebula gases (ram scoop), zones affecting planets (zone-scaled weather, fauna, ore, spawner budgets and anomaly chances), nebula concealment hiding ships from charts and targeting, and system-wide announced special sites (contested caches, lich lair, colosseum).

- Multi-z overmap support is flagged in TODOs; it would allow vertically stacked systems.
- Replace the remaining `SSovermap` polling with signals, as the source comment suggests.
- **Animate / improve overmap icons.** The token art is a cheap visual win.
- **Landing animations.** Docking is currently a warmup and a jump. An animation pass would sell the orbital insertion.
- **Multi-biome planets with several landing zones.** Instead of one biome per planet, offer three or four zones (caves, mountains, standard, oceans). A "rings" zone could generate a single-use asteroid belt. Ties into the survey custom-landing and [[modules/drop_pod]] flow.
- **Split caves and overworld onto separate z-levels**, so dynamic lighting drives the surface and static lighting drives caves.
- **Wormholes on the overmap.** Random or surveyed teleport pairs that move ships across the map.
- **Death-star-style planet destruction.** Late-round weapon escalation that removes a planet from the overmap.
- **Dynamic events spawn on ships and planets** (cross-cuts with [[modules/dynamic_events]] and [[Ideas]]).
- **Ship hover-above-planet z-trick.** Let a ship hover above a planet so jetpacked players can fly between them, with the planet rendered "below".

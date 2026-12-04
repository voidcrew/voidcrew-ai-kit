---
name: core/datums
description: Top-level voidcrew datums. The planet generation stack (definitions, biomes, generator, rivers, anomalies), map zones and packed footprints, weather sites, ruin templates, and a few small overrides.
type: core
status: wip
category: core
related: [core/mapping, core/controllers, core/defines-and-helpers, modules/overmap, world/maps, world/turfs, world/areas]
last-touched: 2026-09-21
---

# core / datums

> Datums that don't belong to a single feature module. Mostly the planet generation stack and the map-slot bookkeeping that lets several planets or encounters share one z-level, plus ruin template registrations and a handful of small upstream overrides.

## Overview

`voidcrew/datums/` has three big jobs. It defines how a planet is generated (definition, biomes, terrain generator, rivers, anomalies). It defines how z-levels are carved into slots so up to four planets or flat encounters can share one level (`/datum/map_zone`, `/datum/space_level`, `/datum/map_footprint`). And it registers every ruin `.dmm` as a `/datum/map_template/ruin/...`. The rest is small: weather overrides and per-tenant weather sites, a transfer vote, a pod style and a looping sound.

Planets are single-z. There is no cave z-level any more. "Caves" are mountain interiors carved on the same level. A planet is 123x123 by default and sits in one cell of a 2x2 slot lattice on a 255x255 level.

If you are changing how planets look, what spawns on them, or how encounter levels are shared, this is the folder.

## How it works

### Planet definitions (`mapgen/planets/`, `mapgen/planet_settings.dm`)

A `/datum/planet` is the authoritative definition of one planet type. Since September 2026 it carries everything the generator, the overmap registration and the planet areas need:

- `terrain_generator` — a `/datum/map_generator/planet_generator` subtype.
- `environment` — a `/datum/planet_environment`: surface area type, base turf, optional atmosphere string, weather type and trait, daylight colour and alpha, gravity. `level_traits()` turns it into z-level traits.
- `ruin_settings` — a `/datum/planet_ruins`: ruin theme (`ZTRAIT_*_RUINS`), budget multiplier, mineral budget, optional explicit template list. `generate()` calls `seedRuins()` using `SSmapping.themed_ruins[theme]`.
- `river_settings` — a `/datum/planet_rivers` (`mapgen/planet_rivers.dm`): enabled flag, river turf, node count, spread and detour chances, optional biome filter. Only lava (lava rivers) and snow (plasma rivers) enable them. The river walk itself is `spawn_planet_rivers()` in `voidcrew/mapping/rivers.dm` (see [[core/mapping]]).
- `cave_biomes` and `overworld_biomes` — heat x humidity tables mapping each cell to a `/datum/biome` type.
- `planet_size` (default 123) and `definition_version`.

Every settings datum has a `validation_error()` proc. `/datum/overmap/planet/New()` resolves its generator, size, areas, base turf, weather and ruin theme from the definition, and records any validation error so the planet is refused rather than built broken. Planet areas resolve their generator, daylight and gravity from the definition in `New()`, before the map loader changes any turfs. `prepare_planet_atmosphere()` applies a definition atmosphere before a new turf creates its air.

Concrete definitions: `beach.dm`, `jungle.dm`, `lava.dm`, `snow.dm`, `wasteland.dm`. `debug.dm` and `lava_backup.dm` are fully commented out.

Commit history says an external editor (the Voidworks "Planet Workshop") reads and writes these definition types. TODO: needs human input on where that editor lives; it is not in this repo.

### Terrain generation (`mapgen/PlanetGenerator.dm`)

`/datum/map_generator/planet_generator` is driven by `build_planet()` in [[modules/overmap]] through `RunTerrainGeneration()` and `RunTerrainPopulation()` on the planet's areas.

- `generate_terrain()` samples three noise fields (heat, humidity, height) on a coarse lattice (`PLANET_NOISE_STRIDE` = 4) and interpolates per tile. That cut rust-g calls from ~49,000 to ~3,500 per planet.
- Height above `mountain_height` becomes cave: a cave biome on the same z, moved into an `/area/overmap_encounter/planetoid/cave` instance and shaped by `rustg_cnoise_generate` cellular automata. Everything else is overworld.
- `planet_climate_band()` maps a noise value to a band using per-generator shares (`heat_shares`, `cave_heat_shares`, `humidity_shares`). Defaults reproduce the old fixed cut points. A zero share removes a band.
- `place_biome_turf()` takes a fast raw-swap path for ambient-lit surface ground once lighting is live, and carries lighting corners, starlight and atmos adjacency across by hand. Cave tiles and self-lit turfs use `ChangeTurf`. The long header comment explains the four invariants; read it before touching this proc.
- Every loop yields through `SSovermap.worldgen_yield()`. Planet builds share the worldgen queue's tick budget. `spawn_dynamic_encounter()` clears `throttled` on the instances it drives, so a survey never slows a ruin or empty-space load.
- Per-climate subtypes (`BeachGenerator.dm`, `LavaGenerator.dm`, `SnowGenerator.dm`) only tune `mountain_height`, `perlin_zoom` and the CA settings. The wasteland definition reuses the lava generator.

`populate_terrain()` places flora, features and fauna on generated open ground:

- Zone danger scaling is decided once per planet from its zone band. Yellow and red raise mob chance (x1.3 / x1.6) and upgrade some rolls to the biome's `dangerous_mob_spawn_list` (20% / 40%). The structure-spawner budget is 3 / 5 / 8 and each planet has a 5 / 15 / 25% chance of one anomaly (`ZONE_PLANET_ANOMALY_CHANCE_*`) for green / yellow / red. Green planets get no megafauna.
- Ordinary fauna is not spawned. The turf and rolled type go to `SSplanet_mobs.register_spawn_turf()` (see [[core/controllers]]).
- Structure spawners and megafauna are banked as candidates, then placed after the pass: spawners by budget and `ZONE_PLANET_SPAWNER_SPACING` (24), at most one megafauna per planet. Neither may land on `NO_RUINS` ground, which covers the landing strip.
- Ladders are never placed, since there is no level below.

### Biomes (`mapgen/biomes/`)

`/datum/biome` is upstream's type. `_biome.dm` adds `dangerous_mob_spawn_list`, `/datum/biome/cave` with `closed_turf_types`, and a global `pickweight()` helper. Concrete biomes live in `beach_biomes.dm`, `jungle_biomes.dm`, `lava_biomes.dm`, `snow_biomes.dm`, `wasteland_biomes.dm`. All five climates define a `dangerous_mob_spawn_list` on some biomes. `debug_biomes.dm` defines debug turfs and biomes. `lava_biomes_backup.dm` is fully commented out.

### Planet anomalies (`mapgen/planet_anomalies.dm`)

`GLOB.voidcrew_planet_anomalies` is the weighted table the generator seeds from: all nine types as `/planetary` subtypes. Flux, grav, hallucination and pyro weigh 25; bioscrambler, ectoplasm and dimensional 12; bluespace and vortex 5. They are `immortal` (never time out or detonate) but otherwise keep stock behaviour: they wander, vortex eats, dimensional rewrites turfs. `/datum/component/anomaly_site_leash` keeps each one inside its site (planet area minus the landing strip, or a derelict's template area), off ships, the cordon, space and other z-levels. The planetary pyro releases no gas: it fires short visual flame jets that ignite mobs in them or next to it, so it never touches planet atmos. Hallucination decoys are off. The same subtypes are used by Boffin's anomaly charts (see [[modules/trade]]). These are the only naturally spawning anomalies; the ship-scoped anomaly events in [[modules/dynamic_events]] are admin-only.

### Map zones, space levels and footprints (`map_zones.dm`, `map_footprint.dm`)

- `/datum/map_zone` is a single-z block of world that SSovermap hands to encounters. It now deals slots. `claim_slot(tenant_class, owner)` returns a `/datum/map_footprint`; `release_slot()` hands it back. The old `taken` flag is kept as a derived mirror; do not write to it.
- Tenant classes (`MAP_TENANT_CLASS_*` in `_DEFINES/planet_defines.dm`): `flat` and `planet` pack four to a level on a 2x2 lattice of 123x123 cells (`MAP_SLOT_*`). `solo` (oversized ruins, roundstart planets, encounters with their own generator) and `outpost` take a whole level.
- A zone whose cordon band has a hole (a hull was standing in the gutter at paint time) stops dealing slots until the level is torn down.
- `clear_reservation()` and `clear_to_uninitialized_space()` reset only the departing tenant's rectangle, or the whole level when it was the last tenant. `has_living_players_in()` and `get_ssd_grace_remaining_in()` feed abandoned-planet cleanup.
- `/datum/space_level` (upstream type, extended here) tracks `footprints`, a primary rectangle kept in sync by `sync_level_bounds()`, and the cordon state. `place_cordon()` paints the inter-slot band once per level. `fill_in()`, `get_block()` and the teardown helpers are footprint-aware.
- `/datum/map_footprint` is one tenant's rectangle. Code that used to ask "is this turf on my z?" should call `contains_turf()`. A footprint can carry its tenant's `baseturf`, which `footprint_baseturf_for_turf()` returns so planets of different biomes can share a level. It can also carry a round-unique `planetary_faction` so native mobs of one planet ally with each other and not with the neighbour's.
- Free helpers: `map_footprint_at_turf()`, `map_footprint_containing_turf()`, `turfs_share_map_site()` (use this instead of a bare z check for "same place"), `footprint_holds_any_client()`, `inherit_planetary_faction()`.

### Weather (`weather.dm`, `weather_site.dm`)

- `weather.dm` scopes the ash, snow, rain and sand storms to `/area/overmap_encounter/planetoid` so storms stay off the cordon and empty space. It shortens snow and rain storms to a two-minute ceiling. It adds `/datum/weather/rad_storm/planetary`, a surface-only "radiation front" for red-band planets, with a local copy of `/datum/weather/end()` so its end message is not broadcast to every player.
- `/datum/weather_site` is one independently scheduled patch of weather: its own weight table, storm, cooldown and zone band, over a whole z or a rectangle. Every planet registers its own site, so packed planets keep separate climates. `SSweather` in `code/controllers/subsystem/weather.dm` was edited in place to hold the site registry instead of per-z maps. An area-scoped site with no owned areas yet is held out of the scheduler, so a storm cannot fall back to the whole level.

### Ruin templates (`ruins/`)

- `space.dm`, `lavaland.dm`, `icemoon.dm` re-point upstream ruin datums at copies under `_maps/voidcrew/RandomRuins/<Theme>Ruins/`. The copies add zone loot caches and zone mob markers. Charlie Station (`space/oldstation`) is unpickable because it cannot fit a reservation.
- `beach.dm`, `jungle.dm`, `wasteland.dm`, `reebe.dm` define voidcrew ruins. Planet ruins must set `ruin_type` or they are never seeded. Reebe templates are filed into `SSmapping.yellow_ruins_templates`.
- `rare_space.dm` — ten `/datum/map_template/ruin/space/rare` templates. Unpickable; the only way to one is buying its chart from a trader (see [[modules/trade]]).
- `antag_space.dm` — fourteen Vestige patron ruins (`/datum/map_template/ruin/space/vestige/...`). Never naturally seeded; `schedule_vestige_ruins()` in `modules/antag_ruins/antag_ruin.dm` surfaces them over the round, capped at five. See [[Antag-ascension]].
- `wasteland.dm` also gives each loaded Pandora arena its own portal id and links its exit doors to its own guardian.
- `SSmapping.preloadRuinTemplates()` (see [[core/mapping]]) files all of these into `themed_ruins` and the per-climate lists.

### Small datums

- `pod_style.dm` — `/datum/pod_style/drop_pod`, the "Orbital Drop Pod" style used by [[modules/drop_pod]].
- `looping_sounds/sonar.dm` — `/datum/looping_sound/sonar`, used by the survey computer in `modules/shuttle/survey/survey_computer.dm`.
- `votes/transfer_vote.dm` — `/datum/vote/transfer_vote`. Admins toggle it via `allow_vote_transfer`. A "transfer" result calls `SSovermap.request_jump()`.
- `mapgen/Cavegens/` — cave generator subtypes. `AsteroidCaves.dm` holds the asteroid planet generator and the meteor-storm `asteroid_field` generator (with `minor` and `majour` variants) used by [[modules/overmap]] events. `LavalandGenerator.dm` adds `frozen_planet` variants used by two ice ruins. `IcemoonCaves.dm`, `ReebeGenerator.dm` and `RockplanetCaves.dm` are older overrides and turf definitions with few or no users.

## Key files

- `voidcrew/datums/mapgen/planets/` — `/datum/planet` definitions, one per climate
- `voidcrew/datums/mapgen/planet_settings.dm` — `/datum/planet_environment`, `/datum/planet_ruins`, validation, and definition resolution for overmap planets and planet areas
- `voidcrew/datums/mapgen/PlanetGenerator.dm` — terrain generation, population, spawner / megafauna / anomaly budgets
- `voidcrew/datums/mapgen/planet_rivers.dm` — `/datum/planet_rivers`
- `voidcrew/datums/mapgen/planet_anomalies.dm` — planetary anomaly table and subtypes
- `voidcrew/datums/mapgen/biomes/` — biome definitions per climate
- `voidcrew/datums/mapgen/Cavegens/` — asteroid and cave generators
- `voidcrew/datums/map_zones.dm` — `/datum/map_zone` slot register, `/datum/space_level` extensions, cordon, teardown
- `voidcrew/datums/map_footprint.dm` — `/datum/map_footprint` and footprint helpers
- `voidcrew/datums/weather.dm`, `voidcrew/datums/weather_site.dm` — storm overrides and per-tenant weather sites
- `voidcrew/datums/ruins/` — ruin template registrations
- `voidcrew/datums/pod_style.dm`, `looping_sounds/sonar.dm`, `votes/transfer_vote.dm` — small single-purpose datums
- `code/modules/unit_tests/voidcrew_planet_definitions.dm`, `voidcrew_map_packing.dm`, `voidcrew_weather_sites.dm`, `voidcrew_planetary_factions.dm` — tests for this stack

## Related systems

- [[modules/overmap]] — `build_planet()` claims a footprint, runs the generator, seeds ruins and rivers, and registers weather sites; `SSovermap.claim_free_slot()` deals map-zone slots.
- [[core/controllers]] — `SSplanet_mobs` receives registered spawn turfs and scopes fauna by footprint; `SSidlenpcpool` partitions clients by footprint.
- [[core/mapping]] — `SSmapping` loads any preloaded planets, owns the biome singletons and ruin template lists, and provides `spawn_planet_rivers()`.
- [[core/defines-and-helpers]] — `MAP_SLOT_*`, `MAP_TENANT_CLASS_*`, `PLANET_MIN_SIZE`, `ZONE_PLANET_*` budgets and `BIOME_*` keys.
- [[world/turfs]] — biomes place the `/turf/open/misc/...` planet turfs defined there.
- [[world/areas]] — `/area/overmap_encounter/planetoid` and its cave subtype carry the planet definition at runtime.
- [[world/maps]] — ruin `.dmm` files live under `_maps/voidcrew/RandomRuins/`.
- [[modules/drop_pod]] — uses `/datum/pod_style/drop_pod`.
- [[modules/shuttle]] — the survey computer uses `/datum/looping_sound/sonar`.

## Status & known issues

- Status: wip
- [ ] `lava_biomes_backup.dm`, `mapgen/planets/lava_backup.dm` and `mapgen/planets/debug.dm` are still included in the build but fully commented out. Safe to delete unless kept as reference. TODO: needs human input on keeping them.
- [ ] `_biome.dm` still defines `generate_overworld()`, `generate_caves()` and `generate_features()` on `/datum/biome`. Nothing calls them; the generator does this work itself.
- [ ] Several `Cavegens/` overrides set expanded lists (`open_turf_types`, `mob_spawn_list`) directly. Upstream `CaveGenerator.New()` rebuilds those from `weighted_*` lists, so the voidcrew values are silently discarded. See the bug list in the refresh report.
- [ ] `weather_site.dm`'s header still says every site covers a whole z-level. Planets now register rectangle-scoped sites.
- [ ] Planet definitions do not validate that every heat x humidity cell is filled. A missing cell fails at generation time.
- Last meaningful change: 2026-09-21

## Ideas / future work

- Document the heat x humidity cell tables somewhere visible. Newcomers adding biomes need to fill the whole grid. (Code note: band widths are now tunable per generator through `*_shares`.)
- Move `looping_sounds/sonar.dm` next to its user. (Code note: the user is the survey computer in `modules/shuttle/survey/`, not `modules/research/`.)
- **Natural disasters** as planet-side events (earthquakes, tsunamis, eruptions), driven through the same weather framework that routes via planet `area_type`. (Code note: the radiation front is the first planet-only storm of this kind.)

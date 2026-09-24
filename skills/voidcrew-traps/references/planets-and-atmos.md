# Planet and atmosphere traps

Planet terrain is generated at runtime by biome mapgen; the stub `.dmm` files under
`_maps/map_files/voidcrew/` are not how you change a planet. Planet types and environments
live in `voidcrew/datums/mapgen/` (`planet_settings.dm`, `PlanetGenerator.dm`, `biomes/`,
`planets/`) and `voidcrew/modules/overmap/code/modules/overmap/behaviour/planets.dm`. See
overmap-and-worldgen.md for how planets share z-levels.

### A destroyed planet turf falls back to the footprint's ground, or to space

Most dirt, grass, sand and plating turfs have a `baseturfs` chain that ends at
`/turf/baseturf_bottom`. The live `ChangeTurf()` resolves that through
`footprint_baseturf_for_turf()`, then the level's `ZTRAIT_BASETURF`, then `/turf/open/space`.
Every new planet type needs a ground `baseturf`, or digging and explosions open holes to
vacuum. Use plain unlit ground: planet light comes from the area, and a `/lit` baseturf
would give every scraped tile its own light source. On ice use
`/turf/open/misc/asteroid/snow/icemoon/breathable`; plain `.../snow/icemoon` has an
openspace baseturf and drops diggers through a single-level planet. The live `ChangeTurf()`
body is in `voidcrew/edits/turf.dm`; the copy in `code/game/turfs/change_turf.dm` is dead but
kept in step.

Where: `voidcrew/edits/turf.dm` (`/turf/ChangeTurf`), `voidcrew/datums/map_footprint.dm`
(`footprint_baseturf_for_turf`), `voidcrew/datums/mapgen/planet_settings.dm`
(`/datum/planet_environment`).

### Terrain generators must rebuild each tile's baseturfs

`ChangeTurf()` keeps the previous occupant's baseturfs, and on a freshly filled level that
occupant was space. A generator that only calls `ChangeTurf()` leaves space in every stack,
so later damage opens voids. `PlanetGenerator` calls
`assemble_baseturfs(initial(new_turf.baseturfs) || new_turf.type)` after each placement; do
the same in any new generator.

Where: `voidcrew/datums/mapgen/PlanetGenerator.dm`.

### Planet ruin datums need `ruin_type` and a non-zero `cost`

Planet ruin pools are keyed by `ruin_type` in `SSmapping.themed_ruins`. It defaults to null
and is not derived from the type path, so a biome's base ruin datum without it never seeds
any ruins, silently. `cost` defaults to 0, and `seedRuins()` only drains its budget by
`cost` and never prunes a zero-cost ruin, so one pickable cost-0 ruin with duplicates allowed
is placed until the map is full. Set `ruin_type`, `allow_duplicates = FALSE` and a default
`cost` on the base biome datum, as jungle and wasteland do.

Where: `voidcrew/datums/ruins/*.dm`, `code/modules/mapping/ruins.dm` (`seedRuins`),
`voidcrew/mapping/_mapping.dm`, `voidcrew/datums/mapgen/planet_settings.dm`
(`/datum/planet_ruins`).

### Planet surfaces are lit by their area, not their turfs

Planet surface areas set `ambient_lighting = TRUE`, `static_lighting = FALSE` and a base
lighting colour, and their turfs get no lighting object at all
(`skips_lighting_object()`). Consequences: a handheld light draws nothing on open planet
ground; `get_lumcount()` returns 1 there, so darkness checks read fully lit; and any turf
with its own `light_range` (fallout sand, lava) still gets a lighting object and glows.
Caves and ruins stay statically lit. Do not put `/lit` turfs on planet ground unless you want
that tile to glow.

Where: `voidcrew/edits/lighting.dm`, `voidcrew/datums/mapgen/planet_settings.dm`,
`code/modules/lighting/lighting_turf.dm` (`get_lumcount`).

### Untouched planetary turfs share one gas mixture

With `PLANETARY_ATMOS_SHARED_MIX` defined, every pristine `planetary_atmos` turf points
`air` at one immutable mixture per gas string and gets a private copy on its first write.
`return_air()` materializes a private mix, because most callers write to it; hot-path
readers use `return_air_readonly()`. Before writing to `turf.air` directly, call
`materialize_planet_air()`, or the write is lost.

Where: `voidcrew/edits/planetary_shared_air.dm`, `voidcrew/_DEFINES/planet_defines.dm`.

### Two different planetary mixes side by side never settle

Each planetary turf reverts toward its own `initial_gas_mix` every cycle, so a boundary
between two planetary mixes shares forever and keeps both sides in `SSair.active_turfs`. The
usual cause is icemoon-family turfs (`ICEMOON_DEFAULT_ATMOS`) placed on a frozen planet; use
the `/breathable` variants there. Check the whole turf lifecycle, not just what maps place:
`baseturfs` chains and a mineral wall's `turf_type` (what mining leaves behind) can create
the wrong turf later. `SSair.planetary` lists every live planetary mix, and the global proc
`audit_active_turfs()` bins active turfs by z-level and type.

Where: `voidcrew/_HELPERS/debug_atmos.dm`,
`code/modules/atmospherics/environmental/LINDA_turf_tile.dm`,
`voidcrew/turfs/closed/minerals.dm`.

### A turf fresh from `ChangeTurf()` has no atmos neighbours yet

`CALCULATE_ADJACENT_TURFS` only queues the adjacency build. Anything that reads
`atmos_adjacent_turfs` straight after a `ChangeTurf()` sees an empty list, which is why
`Assimilate_Air()` used to do nothing and every broken wall conjured a full tile of air.
`/turf/open/AfterChange` now builds adjacency immediately and empties the invented mix for
non-planetary turfs opened from a closed turf. If you empty a turf's mix yourself, leave the
temperature alone: an empty turf mix reports `HEAT_CAPACITY_VACUUM` (7000 J/K), which
dominates the average and freezes the room.

Where: `code/game/turfs/change_turf.dm` (`/turf/open/AfterChange`, `Assimilate_Air`),
`code/modules/unit_tests/voidcrew_wall_break_atmos.dm`.

### The world border on a packed level is `/turf/cordon` in `/area/space`

`place_cordon_turf()` paints the band between slots with a raw `/turf/cordon` swap and never
changes the area, so the band sits in plain `/area/space`, not `/area/misc/cordon`. Every
guard keyed on the area (`NOTELEPORT`, the cordon area's `Entered()`, `HIDDEN_AREA`, shuttle
area whitelists) misses it, and `map_region_for_turf()` returns null for it. Test
`istype(turf, /turf/cordon)`.

Where: `voidcrew/datums/map_zones.dm` (`place_cordon_turf`),
`code/datums/helper_datums/teleport.dm`, `code/modules/unit_tests/voidcrew_cordon_teleport.dm`.

### Planet encounter areas have no power

`/area/overmap_encounter` and its planetoid subtypes are `always_unpowered`; no APC exists
there. A machine with any `use_power` other than `NO_POWER_USE` carried down to a planet is
permanently unpowered, and the usual `if(!is_operational) return` makes it silently ignore
clicks. Anything meant to be deployed off-ship should use `NO_POWER_USE` and drain its own
cell in `process()`, as the survey scanner does. (Ruin interiors mapped with their own
powered areas are a separate case.)

Where: `voidcrew/modules/overmap/code/modules/overmap/dynamic_object_defines.dm`,
`voidcrew/modules/research/survey_scanner.dm`.

### `rad_threshold` does nothing in the open

In the radiation falloff, `perceived_intensity *= (current_insulation - threshold) *
INVERSE(1 - threshold)`. With nothing between source and target, `current_insulation` stays
1 and the factor is exactly 1 whatever the threshold. Tune outdoor emitters with `rad_range`
and `rad_prob`. Keep `light_range == rad_range` on `/obj/structure/radioactive` so the edge of
the glow is the edge of the danger. Washing removes irradiation outright, which is the
intended way home.

Where: `code/controllers/subsystem/radiation.dm`, `voidcrew/objects/structures/radioactive.dm`,
`code/datums/components/irradiated.dm` (`on_clean`).

### Planet danger comes from structure spawners, not `mob_spawn_chance`

Ordinary fauna are deferred: generation only registers candidate turfs with
`SSplanet_mobs`, which spawns mobs when players arrive, capped per planet
(`per_planet_mob_cap`, scaled by band) and globally. `mob_spawn_chance` changes the spread
of candidates, not the count. Structure spawners (tendrils, nests, portals) are terrain:
`SSplanet_mobs` filters them out, they respawn through `/datum/component/spawner`, and only
`ZONE_PLANET_SPAWNER_BUDGET_*` limits them. They can arrive through `mob_spawn_list` or
`feature_spawn_list`, and both must feed `spawner_candidates`. Placement collects all
candidates and then picks, because `get_block()` returns turfs in row order and taking the
first N clusters them in one corner. Spawners only spawn while a client is in their
footprint.

Where: `voidcrew/datums/mapgen/PlanetGenerator.dm`,
`voidcrew/controllers/subsystem/planet_mobs.dm`, `code/datums/components/spawner.dm`,
`voidcrew/_DEFINES/overmap_zones.dm`.

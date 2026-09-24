# Performance and memory

### The server has a fixed memory ceiling of about 3.5 GB

Dream Daemon exists only as a 32-bit program, so the whole round lives in a 4 GB address
space, about 3.5 GB usable after fragmentation. There is no 64-bit build to move to. A fresh
boot with no players has been measured at about 2 GB, so content and systems share roughly
1.5 GB of headroom for a full round. Anything that grows with time or players must level off.

Where: `voidcrew/edits/config.dm` (header of the z-level ceiling), `tools/instance_census/README.md`.

### Memory follows the number of z-levels ever created

BYOND never frees a z-level: each keeps its 255x255 turf plane for the rest of the round,
measured at about 49 MB bare and 76 MB with a site on it. In measured rounds, total memory
tracked turf count almost exactly, so `world.maxz` is the biggest single driver. Pack new
content into existing map slots, mint through the capacity gate (see overmap-and-worldgen.md),
and treat any feature that needs its own z-level as expensive.

Where: `voidcrew/edits/config.dm` (`max_z_levels`), `voidcrew/mapping/_mapping.dm`
(`z_headroom`, `report_z_mint`).

### Lighting datums are the largest per-turf cost

A statically lit turf carries a lighting object and pulls four lighting corners into
existence; lit space adds a starlight source. That is why planet surfaces use area ambient
lighting with no lighting objects on their ground, and why ground given back by a site returns
to uninitialized basic space instead of initialized space. Before adding lit turfs across a
large area, check whether an area-level light would do.

Where: `voidcrew/edits/lighting.dm`, `voidcrew/datums/map_zones.dm`
(`clear_to_uninitialized_space`).

### A raw turf swap leaks the old turf's lights

`new /turf/type(old_turf)` replaces the turf without running `Destroy()`. BYOND frees by
reference count, so the old turf's light source and its lighting corners keep each other alive
forever, and a lit space turf stays in `GLOB.starlight`. Generation and teardown code that swaps
turfs raw must call `release_light_for_raw_swap()` (or `scrub_lighting_for_teardown()` for a
full wipe) first. Cave generation doing this without the call was once most of a 140 MB/hour
leak. Carrying the lighting corners over is a separate requirement, covered in
rendering-and-icons.md.

Where: `voidcrew/edits/turf.dm` (`release_light_for_raw_swap`, `scrub_lighting_for_teardown`),
`code/datums/mapgen/CaveGenerator.dm`, `code/datums/mapgen/biomes/_biome.dm`.

### Upstream code that walks global lists does not scale here

tg was written for one station. Procs that walk every space turf, every living mob or every
area in the world run against dozens of z-levels here: tg weather copied the global mob list
per storm per second, and `set_starlight()` relit every space turf in the world on each colour
step. Scope such work to the occupied levels or sites (`set_starlight(..., restrict_z)`,
per-site weather in `voidcrew/datums/weather_site.dm`). Station traits stay off
(`FORBID_STATION_TRAITS` in `config/game_options.txt`) partly because some of them sweep all
space turfs on a timer.

Where: `code/game/turfs/open/space/space.dm` (`set_starlight`), `voidcrew/datums/weather_site.dm`,
`config/game_options.txt`.

### Anything that spawns while nobody is watching piles up

Nothing reaps corpses in general, and unattended mobs die to vacuum, hazards and each other.
A spawner that keeps working with nobody present turns into a permanent stream of bodies and
memory. Gate spawning on player presence in the site, not just on the z-level; the spawner
component does this.

Where: `code/datums/components/spawner.dm`, `voidcrew/controllers/subsystem/planet_mobs.dm`.

### Hard deletes cost hundreds of milliseconds each

A hard delete stalls the server for as long as it takes to find every reference, which late in
a long round has been measured above 600 ms per call. Clear references so objects collect
normally, and pace unavoidable big deletions: the derelict sweep despawns at most one hull per
pass.

Where: `voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm` (`sweep_derelicts`).

### Every round records what is growing

`SSinstance_census` writes a census of atom types, movables per z-level and totals to
`instance_census.ndjson` in the round log folder every 30 minutes. For datum counts (gas
mixtures, lighting corners), VV `SSinstance_census` and set `include_datums_next_fire = TRUE`;
the next pass blocks for a few seconds. `SStime_track` adds `world_maxz`, `world_contents`,
mob and GC columns to the perf CSV. Compare instance counts, not bytes, since BYOND's memory
figures move in large steps. `tools/instance_census/census_diff.py` compares snapshots, and
`run_churn_soak.sh` repeats site builds and teardowns headless to prove a change does not leak.

Where: `voidcrew/controllers/subsystem/instance_census.dm`, `tools/instance_census/`.

### Reading the BYOND profiler

The `real` and `total` columns include time a proc spent sleeping or suspended, so rank by
`self` and `calls`. Profiler dumps are cumulative since the profiler started; subtract
consecutive dumps to see a period. Master controller `cost` and `tick_usage` are rolling
averages, never multiply them by `times_fired`. In long soak runs the largest CPU users were
pathfinding (JPS access checks), hard deletes and large turf reservations.

Where: BYOND Server menu, Profile.

### Worldgen probes include queue wait

`worldgen_begin()` starts a probe before `worldgen_claim()` in some load paths, so a slow
"ruin" or "asteroid" timing may be mostly time spent waiting in the worldgen queue, not
generation. Split waits from work before optimizing a generator.

Where: `voidcrew/modules/overmap/code/controllers/subsystem/worldgen_queue.dm`,
`voidcrew/modules/overmap/code/modules/overmap/space_ruin.dm`,
`voidcrew/modules/overmap/code/modules/overmap/events.dm`.

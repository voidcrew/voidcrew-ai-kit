---
name: OpenDream multicore planet gen
description: Voidcrew OpenDream fork with native multithreaded planet generation - design, implementation, benchmarks
type: infrastructure
status: implemented
last-touched: 2026-08-19
---

## IMPLEMENTED 2026-08-19 - results

Everything below the design section is built and benchmarked. Source fork: a separate
OpenDream fork checkout (upstream @ 87cb6e5e + fork commits); build both
DMCompiler and OpenDreamServer with a self-contained
.NET 10 SDK (`DOTNET_ROOT` set to it). Outputs:
`bin/DMCompiler/`, `bin/Content.Server/`. **Compiler and server are coupled through
DMStandard - always rebuild/ship the pair together.** The `opendream` DM branch now
requires the fork engine: stock OD would hit "unimplemented proc" at the first
planet build (the fork server tolerates stock JSONs, the reverse doesn't hold).

### What was added
- Engine: `OpenDreamRuntime/Procs/Native/DreamProcNativeVoidcrew.cs`
  - `od_engine_available()` - probe.
  - `od_fill_turfs(Type, X1, Y1, X2, Y2, Z)` - bulk rect turf set, no DM
    constructors. Used for the ~48k cordon turfs per planet.
  - `od_generate_planet_terrain(...)` - async native proc: 3 perlin fields, cave
    cellular automata and weighted turf picks computed on worker threads
    (Task.Run + Parallel.For, deterministic per-cell SplitMix64 RNG) while the DM
    proc sleeps on CreateDelayTicks(1); types/appearances/generating_biome applied
    natively on the main thread in 4096-turf chunks. Returns
    turfs/cave_turfs/closed_count/compute_ms/apply_ms.
  - `DreamObjectTree.TrySetGlobalNativeProc` - registration that warns instead of
    crashing on JSONs whose DMStandard predates the fork procs.
  - Declarations in `DMCompiler/DMStandard/_Standard.dm`.
- DM (`tg-voidcrew-od` branch `opendream`): `PlanetGenerator.dm` generate_terrain
  rewritten around the native call + batched finalize (SSatoms.InitializeAtoms in
  1024 slices -> cave change_area -> lighting_object + directional opacity +
  atmos adjacency, worldgen_yield-throttled); `map_zones.dm` place_cordon uses
  od_fill_turfs + ring init. `voidcrew/od_debug.dm` = TEMPORARY MC-health probe
  (ODPROBE lines every 15s), remove when bring-up is done.

### Benchmarks (12-min headless boots, 30-planet stress prebuild, zero runtimes)
- Terrain roll: **~20-60ms off-thread compute + ~3-12ms main-thread apply** per
  16,384-turf planet - was the entire interpreted ChangeTurf pass.
- Whole terrain phase: 8.9s vs 11.6s baseline (mean of first 10 planets).
- Instrumented finalize split: atoms ~0.7s flat, cave ~0s, **lighting 5.2s on the
  first planet climbing to ~35s by planet 15** - the lighting datum churn (16k
  lighting_objects + light sources per planet) under the 25% worldgen tick budget
  is now 85-97% of the phase and all of the climb (SSlighting backlog starves the
  budget; the baseline had the identical climb hidden under interpreter cost).
  Planet gen's next 10x is a lighting redesign (area ambient light), which is
  tracked separately - not more engine work.
- Population verified end-to-end off native-tagged turfs (spawner candidate
  counts, anomalies, biome checks all in baseline ranges).

### Lighting bake (od_bake_lighting) - implemented 2026-08-19

The full static-lighting solution for a freshly generated planet is now computed on
worker threads and materialized as the exact datum state SSlighting expects - the
runtime system cannot tell baked state from state it ground out itself, so
flashlights/explosions/opacity changes keep working on top of it.

- Engine: `OpenDreamRuntime/Procs/Native/DreamProcNativeVoidcrewLighting.cs`.
  Faithful ports of: falloff_at_coord (incl. the unsquared-height quirk),
  view()-based corner collection (thread-safe port of ViewAlgorithm - the engine
  copy's scratch list is a shared static and NOT worker-safe), corner cache math
  with OD's round(A,B) = Math.Round(a/b)*b, and lighting_object.update()'s
  transparent/dark/matrix underlay trichotomy (incl. the int-truncated bitwise
  fully-lit test). Assumes LIGHTING_SOFT_THRESHOLD == 0 and single-z planets.
- Materialized per bake: corner datums (created without DM New; the turf linking it
  does is replicated), sources' effect_str maps + applied state, lighting_object
  datums with /mutable_appearance underlays, turf luminosity/directional_opacity,
  and underlays interned per distinct lighting state (~400-1700 per planet instead
  of 16k appearance mutations). Sources drained from SSlighting queues in O(n).
- DM side: generate_terrain's finalize calls `od_bake_lighting(generated,
  SSlighting, GLOB.default_lighting_underlays_by_z[z])`; the stock DM loop remains
  behind `--define=OD_NO_LIGHT_BAKE=1` as the A/B harness.
- Typical numbers: ~16k sources, ~17k corners baked in 20-110ms compute (off-thread)
  + 30-120ms main-thread apply, flat across the whole run. wait_for_lighting_settle
  returns immediately - nothing is left queued.

**End-to-end (clean run, everything native):** first planet start-to-finish terrain+
lighting = **2.8s** (all-stock DM: 16.2s), with the real per-planet engine+DM work
now ~1s (atoms init) + ~0.2s (native compute+apply). Later planets still take
longer in wall time (up to ~80s by planet 16) but the bake internals stay at
~150ms - the entire climb is `worldgen_yield` sleeping for a sub-25%-budget tick
that rarely comes once ambient load builds (SSair adjacency grind etc., 50-90% cpu
with zero players by mid-prebuild). The stock path climbed identically (7->47s).
That ambient growth is the next real target and is engine-agnostic - profile SSair
and friends, or raise/condition WORLDGEN_TICK_BUDGET for empty servers.

**The one real bug found and fixed:** setting `lighting_corners_initialised = TRUE`
on turfs whose corners were not all created poisons GENERATE_MISSING_CORNERS for any
later light (ruin lamps, lava rivers) - null corners feed APPLY_CORNER
(`lighting_source.dm:532` runtimes) and the light silently fails to spread. The flag
is only set when all four corners exist; dark turfs keep FALSE and lazily generate,
exactly like stock.

**Validation:** same-world relight test (`--define=OD_LIGHT_DUMPS=1
--define=OD_RELIGHT_TEST=1` + `voidcrew/od_debug.dm` harness): bake a planet, dump
per-turf luminosity/directional_opacity/underlay-mode/12 corner caches, tear all
lighting datums down, rebuild through the stock SSlighting grind, dump again, diff
(local `compare_lighting.py`, tolerance one 1/64 rounding step, 4-tile buffer
around ruin-footprint mismatches). Result: **14,234 / 14,301 comparable turfs match
exactly**; all 67 residuals are corners missing in the bake where the relight holds
explicit zeros - visually identical (null corner == dummy zeros to every consumer)
and self-healing via lazy generation. Zero lighting runtime errors.

Runtime-error triage note: grep stdout logs for `"Runtime in"`, not
`"runtime error"` (that string only appears in the file logs). The known
pre-existing boot batch (~51x shuttle/LINDA/change_turf null-air family) is
identical across stock and native builds; `icon_smoothing.dm:251` string-index
runtimes are pre-existing and ruin-content-dependent (17 in an all-stock run);
stock uniquely double-assigns lighting objects (~52x
"already had a lighting object" - a stock bug our path doesn't share).

### Headless servers: the sleep_offline trap
Every unattended OD boot of this codebase froze at "Initializations complete":
tg's MC sets `world.sleep_offline = TRUE` post-init, OD maps that to RobustToolbox
`game.auto_pause_empty`, and with 0 players the entire world pauses (no MC, no
timers, nothing). Playtests never saw it because a connected client keeps the
world awake. Fixes applied: `[game] auto_pause_empty = false` appended to the
server's `server_config.toml`, plus `RESUME_AFTER_INITIALIZATIONS` uncommented in
`config/config.txt`. Any future CI/benchmark/soak run needs this.

---

# Multicore planet generation on a voidcrew OpenDream fork

Companion to [[OpenDream-Port]]. Question investigated: can a private OD fork give
voidcrew multicore support for its heaviest procs — specifically the ChangeTurf-heavy
planet generation? **Answer: yes, but not by threading the DM VM.** The winning shape
is (1) a bulk native proc that applies turf changes in C#, and (2) an async native proc
that computes entire planets on worker threads while the game keeps ticking. The DM VM
stays single-threaded; the voidcrew DM code adapts to feed the new procs.

Engine tree examined: `opendream-sc/OpenDream` @ `87cb6e5e`. All file:line cites
verified against source 2026-08-19. RobustToolbox submodule is NOT checked out
(`git submodule update --init --recursive` before building).

## Why "multithread DM" is a dead end (verified)

- The whole engine runs from one tick callback: `EntryPoint.cs:89-95` →
  `DreamManager.Update()` (`DreamManager.cs:104-129`): proc scheduler → tile flush →
  ByondApi thread-sync drain → savefile IO, all inline on the main thread.
- `ProcScheduler.cs:4-19` documents that tick correctness *depends* on
  `TaskCompletionSource` completing awaiters synchronously on one thread ("We make
  heavy use of this"). Scheduler state is plain `HashSet`/`Queue` (`:25-27`).
- Non-thread-safe statics everywhere: `DMProcState.Pool` (`DMProc.cs:201`),
  `InitDreamObjectState.Pool` (`InitDreamObject.cs:8`), `DreamList.ListPool`
  (`DreamList.cs:15`), `MutableAppearance._mutableAppearancePool`
  (`MutableAppearance.cs:26`), and — worst — **non-atomic `DreamObject.RefCount`**
  (`DreamObject.cs:30,143,150`): a race there corrupts object lifetimes.
- SpaceManiac's Discord point (values magically changing between accesses in user
  code) is real on top of all that.

## Why the bulk-native-proc path is unusually well-shaped (verified)

1. **Turfs are not entities.** A turf is a plain C# object in a `Cell[,]` per z-level
   (`DreamMapManager.cs:476-498`, `DreamObjectTurf.cs:7-22`). No EntityUid, no
   components, no `IEntityManager` on the turf path at all.
2. **ChangeTurf never allocates.** `new /turf/x(T)` is special-cased in the opcode
   handler (`DMOpcodeHandlers.cs:265-283`: "Turfs are special") → `SetTurf`
   (`DreamMapManager.cs:160-178`) mutates the existing object in place:
   `SetTurfType` swaps `ObjectDefinition` + clears vars (`DreamObjectTurf.cs:31-45`),
   appearance from cache, `InitSpawn`.
3. **Client tile pushes are already batched.** `SetTurfAppearance` only appends to
   `Level.QueuedTileUpdates` (`DreamMapManager.cs:210`); one `SetTiles` per z per tick
   in `UpdateTiles()` (`:72-85`). Bulk changes are already network-cheap — the turf ID
   sent to clients IS the appearance ID via `Tile.TypeId`.
4. **The appearance system is already thread-safe** — `ServerAppearanceSystem` takes a
   `Lock` on every entry because the PVS thread calls it
   (`ServerAppearanceSystem.cs:27-29`); `AddAppearance` (`:127-138`) is callable
   off-thread today. Single global lock → pre-intern serially, workers read only.
5. **Constructor suppression exists.** `InitSpawn` skips DM-thread spinup entirely
   when `NoConstructors` (`DreamObject.cs:309-315`); map load already suppresses all
   `New()` (`InitDreamObject.cs:101-104`) and replays it later — precedent for
   "place turfs now, init later".
6. **Native procs are a clean 3-file extension point.** `[DreamProc]` attribute +
   handler + one registration line (`NativeProc.cs:12-41`, `DreamProcNative.cs:6`);
   the `Bundle` ref-struct hands the handler `MapManager`/`ObjectTree` directly
   (`NativeProc.cs:51-63`); dispatch is a raw function pointer (`:86`).
7. **RT ships an unused job system.** `IParallelManager` / `IParallelRangeRobustJob` /
   `IParallelBulkRobustJob` confirmed present in the shipped `Robust.Shared.dll`;
   zero references in OpenDream code. IoC-resolvable, no RT fork needed.
8. Turf placement order is documented unobservable (`DreamMapManager.cs:384`), and
   `CVars.GridSplitting` is force-disabled (`EntryPoint.cs:45`).

Thread-unsafe things a parallel apply must respect (all small): the two appearance
caches (`DreamMapManager.cs:43,188`), `Level.QueuedTileUpdates` (shard per worker,
merge on main), `Cell.Area` setter mutates `area.Turfs` (`:504-509` — keep area
assignment serial), `MutableAppearance` pool (make `[ThreadStatic]`).

## The voidcrew cost profile (what actually needs killing)

From the OpenDream port exploration (key cites):

- Planet = 128×128 = **16,384 ChangeTurf** (`PlanetGenerator.dm:126-137`) — but the
  same build makes **~48,641 cordon turfs via raw `new`** (`map_zones.dm:112-141`),
  3× the turf churn, invisible to a ChangeTurf profile.
- The live ChangeTurf is **`voidcrew/edits/turf.dm:5`** (full override; the tg copy in
  `code/game/turfs/change_turf.dm` is dead). Per call: qdel + re-new, signal-list
  copies, lighting_object allocation, 9-turf starlight scans, smoothing queue pushes,
  atmos adjacency bookkeeping. Atmos *assimilation* is already flag-skipped.
- **3 rustg noise FFI calls per turf** with string wrap/unwrap ≈ 49k FFI + ~98k string
  conversions per planet (`PlanetGenerator.dm:48-53`).
- **Lighting is a hard serialization point**: every biome turf is `/lit`
  (`light_range = 2`) → ~16k light sources + 16k lighting_object datums, and the build
  *blocks* on SSlighting settling (`planet.dm:143`, `overmap.dm:160`).
- Population pass = "the expensive half" per in-repo comment
  (`PlanetGenerator.dm:312-314`), dominated by `range()` scans.
- Serialized by design: `worldgen_queue.dm` FIFO lock, tick budget 25, ~20 s/planet
  (`overmap.dm:128`). Current repo config is a 30-planet lobby-prebuild stress test
  (`overmap.dm:71,571-573`); mainline is 2/type.

## Design

### Phase 0 — DM-only control experiments (no engine fork)
- `CHANGETURF_DEFER_CHANGE` + one batched `AfterChange` sweep in `place_biome_turf`
  (the teardown path at `map_zones.dm:172-180` already does this).
- Drop the redundant second `assemble_baseturfs()` (`PlanetGenerator.dm:136`).
- Area-level ambient light for planet daylight instead of per-turf `/lit` light
  sources; keep real lights only for lava/special turfs. Attacks the SSlighting wall
  directly, works on BYOND too.
- Existing wall-clock logs (`PlanetGenerator.dm:93,321-324`, `overmap.dm:154`) are the
  benchmark harness.

### Phase 1 — engine fork: bulk apply proc
`__od_bulk_set_turfs(z, coords/runs, types)` native proc:
1. Serial prelude (main thread): resolve types → `ObjectDefinition`, pre-intern all
   appearances (fills both caches), handle area assignment.
2. Apply loop in C#: `SetTurfType`-equivalent + appearance + `QueuedTileUpdates`,
   skipping DM `<init>`/`New()` (keep planet turf var initializers constant — we
   control the fork's DM).
3. One batched DM finalize pass afterwards (smoothing queue, atmos adjacency,
   lighting), replacing 16k interpreted ChangeTurfs.

Honest expectation: the C# apply loop is fast enough *single-threaded* that
parallelizing it is optional garnish (`IParallelRangeRobustJob` + per-worker tile
buffers if wanted). Escaping the interpreter is the 10×; cores are not the bottleneck
there. Same proc trivially replaces the 48k-turf cordon fill.

### Phase 2 — the real multicore win: off-thread planet compute
`/proc/od_generate_planet(...)` as an **async** native proc:
1. Snapshot inputs on main thread (seeds, biome tables as flat lists).
2. `Task.Run`: noise fields, biome selection, cave CA, feature/spacing decisions —
   embarrassingly parallel, pure C#, zero DM state touched.
3. Marshal completion back via the existing pattern — `ByondApi.ThreadSyncQueue`
   (`ByondApi.cs:21,178-189`) drained in `DreamManager.Update` (`:119-120`) — worker
   signals a queue, main thread completes the TCS, continuation resumes the DM proc
   synchronously on the main thread (preserves the ProcScheduler invariant).
4. Main thread applies via Phase 1; DM spawns the few hundred decided objects.

The DM proc sleeps while workers grind → planet gen stops competing with the game
tick entirely. worldgen_queue keeps serializing the *apply*; the *compute* of several
planets can overlap. This is SpaceManiac's "background threads that don't interact
with DM", done engine-side with a clean handoff instead of call_ext contortions.

## Build notes
- Fork = build OD from source: submodule init, .NET SDK matching `global.json`;
  building compiler+server from one checkout keeps the opcode-JSON pair matched by
  construction (the pairing constraint from [[OpenDream-Port]]).
- DMStandard declaration needed for a global native proc name
  (`DreamObjectTree.SetGlobalNativeProc` requires the id to exist), or attach to
  `/turf` via `SetNativeProc` which appends freely.
- `Bundle` is a `ref struct` — hoist fields into locals before dispatching to workers.

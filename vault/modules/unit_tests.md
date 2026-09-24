---
name: Unit tests
description: Voidcrew's DM unit tests. Where they live (voidcrew/modules/unit_tests/ and code/modules/unit_tests/voidcrew_*.dm), how they hook into tg's /datum/unit_test runner, and how to run them locally
type: feature
status: wip
category: tech-systems
related: [edits/overview, edits/misc, core/mapping, core/datums, modules/ship_upgrades, modules/throwing]
last-touched: 2026-09-21
---

# Unit tests

> Voidcrew's regression tests, written as ordinary tg `/datum/unit_test` subtypes and run by tg's own test runner.

## Overview

Voidcrew does not have its own test framework. Every fork test is a `/datum/unit_test` subtype with a `Run()` proc, compiled into a special build and run by tg's runner after roundstart. There are two homes for these tests:

- `voidcrew/modules/unit_tests/` — the modular home, started on 2026-09-21. New fork tests should go here.
- `code/modules/unit_tests/voidcrew_*.dm` — the older and much larger set (105 files), written before the modular home existed.

GitHub CI only compiles the test build (`-DCIBUILDING -DCITESTING -DALL_MAPS`). It does **not** run the tests. Running them is a local job.

## How it works

### Plugging into tg's framework

- Compiling with `-DCIBUILDING` defines `UNIT_TESTS` (`code/_compile_options.dm`). Everything in `code/modules/unit_tests/_unit_tests.dm` sits inside `#if defined(UNIT_TESTS)`, so normal builds contain no tests.
- `_unit_tests.dm` is the include index. It lists every test file alphabetically between `// BEGIN_INCLUDE` and `// END_INCLUDE`. Files in `voidcrew/modules/unit_tests/` are pulled in from there with a relative path and a marker, for example:
  `#include "../../../voidcrew/modules/unit_tests/throw_rethrow.dm" // VOIDCREW EDIT ADDITION`
  That is why these files do not appear in `tgstation.dme`. They are not orphaned.
- At boot the world starts the round immediately. About 10 seconds after roundstart `RunUnitTests()` (`code/modules/unit_tests/unit_test.dm`) runs every non-abstract `/datum/unit_test` subtype in `priority` order, writes `data/unit_tests.json`, and ends the round. `data/logs/ci/clean_run.lk` is written only if no test failed **and** there were zero runtimes.
- Each test gets a small room loaded from `_maps/templates/unit_tests.dmm`. Use `run_loc_floor_bottom_left` / `run_loc_floor_top_right`, and create things with `allocate()` so they are cleaned up.
- Assertions: `TEST_ASSERT`, `TEST_ASSERT_EQUAL`, `TEST_ASSERT_NOTEQUAL`, `TEST_ASSERT_NULL`, `TEST_ASSERT_NOTNULL`, `TEST_FAIL`, `TEST_NOTICE`. `priority = TEST_LONGER` pushes slow tests later. `abstract_type` marks shared parents so they do not run.
- In a `UNIT_TESTS` build `SSovermap.spawn_initial_ship()` loads every `/datum/map_template/shuttle/voidcrew` subtype instead of rolling one hull.

### Conventions and traps

- Test files compile at the `_unit_tests.dm` include position, which is **before** `voidcrew/_DEFINES/` in `tgstation.dme`. Fork `#define`s are not available in any test file, in either home. Use a literal with a comment naming the define (the `voidcrew_loot.dm` convention). Procs and types are fine.
- Most fork tests are conformance tests. They walk registries with `subtypesof()` / `initial()` or text-scan shipped `.dm` and `.dmm` files rather than simulate a round. Shared helpers are global procs in `code/modules/unit_tests/voidcrew_helpers.dm` (`vc_test_collect_dm_files()`, `vc_test_collect_dmm_files()` and others). They are global procs on purpose: a helper `/datum/unit_test` would show up as an empty pass.
- Tests that change turfs must put them back in `Destroy()` (see `voidcrew_planet_shared_air` and `shuttle_cling_rethrow`).
- Upstream test files that Voidcrew had to adjust carry `VOIDCREW EDIT` comments: `closets.dm`, `designs.dm`, `simple_animal_freeze.dm`, `spell_shapeshift.dm`. Fork-specific assertions that used to be added to upstream tests (`armor_verification.dm`, `closets.dm`) were moved into the modular home on 2026-09-21.

### Tests in `voidcrew/modules/unit_tests/`

| File | What it pins down |
|---|---|
| `armor_partial_modifiers.dm` | Adding or multiplying one armor rating keeps every other rating and does not mutate the original |
| `drift_vectors.dm` | Space drift stabilisation, crosswind removal, released pulls and tethers keep the right speed and heading |
| `shuttle_cling_rethrow.dm` | Hyperspace drift launches an item once and does not start a new throw every tile |
| `throw_rethrow.dm` | Re-throwing an airborne item ends the old throw; stale throw datums cannot clear or move the live one |
| `voidcrew_combat_camera_breaches.dm` | The ship combat camera sees through breached airlocks and windows but not intact hull |
| `voidcrew_planet_shared_air.dm` | Shared planetary air: reads never allocate, writes materialize, LINDA, fire, breathing and ChangeTurf keep gas |
| `voidcrew_puzzle_containment.dm` | Crates close around sliding puzzle pieces without swallowing them |

### Tests in `code/modules/unit_tests/voidcrew_*.dm`

About 445 `Run()` procs across 105 files. Rough groups:

- **Ships**: hull templates and themes (`voidcrew_ship_hulls`, `voidcrew_ship_modules`, `voidcrew_ship_assembly`), access and silicons (`voidcrew_ship_access`, `voidcrew_helm_access`, `voidcrew_ship_silicons`, `voidcrew_silicon_ship_systems`, `voidcrew_camera_scope`), integrity, comms, turrets, autopilot, launch checks, plumbing and floor dir across moves.
- **Outposts, trade and cargo**: `voidcrew_player_outpost`, `voidcrew_outpost_*`, `voidcrew_shop_catalog`, `voidcrew_bank_deposits`, `voidcrew_cargo_*`.
- **Research and survey**: `voidcrew_research_*`, `voidcrew_survey_*`, `voidcrew_nanite_research`, `voidcrew_rnd_kit`, construction and robotics.
- **Planets, ruins and map zones**: `voidcrew_planet_*`, `voidcrew_map_packing`, `voidcrew_ruin_*`, `voidcrew_weather_sites`, `voidcrew_wall_break_atmos`, `voidcrew_loot` (also checks outpost areas repel megafauna).
- **Vestiges**: 16 `voidcrew_vestige_*` files, the largest block.
- **Other content**: missions, colosseum, lich, cyberware (including `voidcrew_cyberware_surgical_reach`), drugs, bitrunning, autotranslate, crew HUD.

### Running locally

Read `docs/UNIT_TESTING_LOCAL.md` in the repo first. It lists the traps. In short:

1. From the repo root in Git Bash: `tools/run_unit_tests_local.sh [port] [boot_timeout_min] [suite_timeout_min]`. Defaults: port 1342, 25 minute boot timeout, 75 minute suite timeout.
2. The script compiles with `tools/build/build.bat dm -DCIBUILDING` (retrying up to five times), launches `dd.exe` detached with `-close -trusted -invisible -params "log-directory=ci"`, waits for `data/logs/ci/game.log`, then waits for `clean_run.lk` or a fresh `data/unit_tests.json`.
3. On a non-clean run it prints pass and fail counts and the first failure line of each failed test (needs Python). Exit codes: 0 clean, 1 finished with failures or runtimes, 2 timeout.

Key traps from the doc:

- Dream Daemon on Windows prints nothing to stdout, so a run is a black box until the JSON appears.
- Juke can skip the compile as "up to date" and boot a stale non-test build. Delete `tgstation.dmb` if you see the skip line.
- Do not close the DD window or connect a client to the test world.
- Round logging needs the local database for round ids.
- Several tg tests that assume a station map fail on this fork. Treat them as baseline noise.
- To run a subset, append `TEST_FOCUS(/datum/unit_test/foo)` lines after the final `#endif` of `_unit_tests.dm`. Focused tests run alone. Never commit them.

## Key files

- `voidcrew/modules/unit_tests/` — the modular home for fork tests (7 files)
- `code/modules/unit_tests/voidcrew_*.dm` — the older fork tests (105 files)
- `code/modules/unit_tests/voidcrew_helpers.dm` — shared global helper procs
- `code/modules/unit_tests/_unit_tests.dm` — include index and assertion macros
- `code/modules/unit_tests/unit_test.dm` — `/datum/unit_test`, `allocate()`, `RunUnitTests()`
- `_maps/templates/unit_tests.dmm` — the per-test room
- `tools/run_unit_tests_local.sh` — local one-shot runner
- `docs/UNIT_TESTING_LOCAL.md` — local testing guide and traps
- `.github/workflows/ci_suite.yml` — CI (compile and Python ship checks only)

## Related systems

- [[edits/overview]] — many tests guard `voidcrew/edits/` overrides; the edit docs list their tests.
- [[edits/misc]] — shared planet air, ship access and silicon crew each have tests here.
- [[modules/ship_upgrades]] — hull, theme and module conformance tests read its registries and map files.
- [[core/mapping]] — map zones, ship templates and ruin reservations are the targets of the map packing and ruin tests.
- [[core/datums]] — planet definitions and biomes checked by the planet tests.
- [[modules/throwing]] — the thrown-object leak fix that `throw_rethrow` and `shuttle_cling_rethrow` guard.

## Status & known issues

- Status: wip. The modular home is two days old and holds 7 of 112 fork test files.
- [ ] CI never runs the DM tests. A broken test only shows up when someone runs the suite locally.
- [ ] `docs/UNIT_TESTING_LOCAL.md` is partly stale. Its quick reference says the `missing_icons` hang was fixed on 2026-07-31, but trap #12 and the baseline section still describe it as current. Its suite timeout (25 minutes, also in the script's header comment) differs from the script's actual default (75). The baseline failure list dates from 2026-07-21.
- [ ] The doc disagrees with itself on the test map (trap #6 says the voidcrew overmap, trap #11 says MetaStation). The helper file says MetaStation. TODO: needs human input on which is current.
- [ ] Moving the 105 older files into the modular home is not started. TODO: needs human input on whether that is planned.
- Last meaningful change: 2026-09-21 (modular test home created; tests from six recent fixes moved or added there)

## Ideas / future work

- Add a CI job that runs the suite (at least a focused subset of fork tests) on pull requests.
- Regenerate and commit a known-good `unit_tests.json` baseline so failures can be diffed.
- Move `code/modules/unit_tests/voidcrew_*.dm` into `voidcrew/modules/unit_tests/` a batch at a time.

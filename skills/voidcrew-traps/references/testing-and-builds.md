# Compile, test and Dream Daemon traps

Deeper detail behind the "Checking your work" section of the rules file. Paths are repo-relative. Commands assume Git Bash on Windows with BYOND at `C:\Program Files (x86)\BYOND\bin\`. Read `docs/UNIT_TESTING_LOCAL.md` too, but treat its baseline list and its log-location note as out of date (see below).

## Compiling

### Juke's up-to-date check ignores `-D` defines
`tools/build/build.bat dm` compares file timestamps only (`tools/build/juke/index.js`). Switching between a normal build and `-DCIBUILDING` without editing a source file prints `Skipping 'dm' (up to date)` and keeps the old `.dmb`. That goes both ways: the test runner can boot a normal game build that has no tests compiled in, and after a test run a plain `build.bat dm` leaves the test build in place for players. Delete or rename `tgstation.dmb` whenever you switch. Current master lists `voidcrew/**` in the `dm` target's inputs; on a branch that predates that change, voidcrew-only edits also skip. Passing `--dm-version` always rebuilds. A build that finished in a couple of seconds compiled nothing.
Where: `tools/build/build.ts` (`DmTarget`, `DmTestTarget`).

### Call `dm.exe` with `-DCBT`, like the build does
`MAP_SWITCH(compile_time, map_time)` picks the compile-time icon only when `CBT` is defined. Juke always passes `-DCBT`. A raw `dm.exe tgstation.dme` without it references the `icons/map_icons/**` editor icons instead, which the real game never uses; that is harmless on a clean machine but produces a wall of errors whenever the `.rsc` is locked or those files are being rewritten. Run `dm.exe -DCBT <file>.dme` when you bypass Juke.
Where: `code/__DEFINES/map_switch.dm`, `tools/build/lib/byond.ts`.

### A running world locks `tgstation.rsc`, and the errors look like broken icons
While any Dream Daemon or Dream Seeker has the resource file open, a compile fails with hundreds of `'icons/...dmi': invalid expression` or "cannot find file" errors, often only on icons changed since the last good build. The real line, `BUG: tgstation.rsc is locked up!`, is buried in the full output, so search for "locked" before truncating it. The icons are fine. To get a real compile without stopping anyone's server, copy the `.dme` to a session-unique name ending in `_check.dme` (gitignored) and run `dm.exe -DCBT <yourname>_check.dme`; it writes its own `.dmb`/`.rsc`. Delete the copy and its outputs afterwards, and note the real `tgstation.dmb` is still stale. Never share a fixed copy name between agents; two compiles writing the same `.rsc` lock each other and one agent's cleanup deletes the other's file mid-run. The lock holder is often a leftover test world: a `dd.exe` whose command line has `-params log-directory=ci` and whose `data/logs/ci` files are old. Identify processes by command line before killing anything.
Where: `.gitignore` (`*_check.dme`), `tgstation.dme`.

### Worlds rewrite `icons/map_icons/*.dmi` at startup
`SSgreyscale_previews` regenerates the greyscale map-editor icons and writes them over `icons/map_icons/*.dmi` during init. It always does this in unit-test builds, and in normal builds when the `generate_assets_in_init` config flag is on. Three consequences: a compile that runs while a world is initializing can fail on those files (the runner retries for this reason); after a test run `git status` may show modified tracked files under `icons/map_icons/`; and in a test build, output that differs from the committed file raises a `stack_trace`, which fails the running test. If you changed a greyscale item, commit the regenerated map icons. Otherwise do not commit them by accident.
Where: `code/controllers/subsystem/greyscale_previews.dm`.

### Voidcrew override files can sit in the repo without being compiled
The reverse of a missing include is quieter: an override file under `voidcrew/` that is not in `tgstation.dme` simply does not exist in the game, and nothing errors. Orphaned files also rot, so wiring one up can expose a stale type or a latent bug; compile after adding it. Unit test files are included from `code/modules/unit_tests/_unit_tests.dm`, not from the `.dme`, so check both. A quick sweep from Git Bash:
```
git ls-files 'voidcrew/*.dm' | tr '/' '\\' | sort > /tmp/vc.txt
grep -o '#include "[^"]*"' tgstation.dme | sed 's/#include "//; s/"$//' | sort > /tmp/inc.txt
comm -23 /tmp/vc.txt /tmp/inc.txt   # then confirm each hit is not in _unit_tests.dm
```
Run it after upstream merges and large rebases.
Where: `tgstation.dme`, `code/modules/unit_tests/_unit_tests.dm`.

### dreamchecker must be pointed at `tgstation.dme`
Juke's `dm-test` target copies the environment to `tgstation.test.dme` and leaves it behind. That copy goes stale as includes are added, and a checker reading it reports hundreds of bogus "failed to resolve" errors for Voidcrew types. `SpacemanDMM.toml` sets `environment = "tgstation.dme"`; if you run a checker by hand, pass `tgstation.dme` explicitly and treat `dm.exe` on the real `.dme` as the authority.
Where: `SpacemanDMM.toml`, `tools/build/build.ts` (`DmTestTarget`).

### CI compiles but runs no unit tests
The GitHub workflow for pull requests to `master` builds with `-DCIBUILDING -DCITESTING -DALL_MAPS` and runs the ship asset and research server validators. It never boots a world. Unit test results come only from local runs, so run the relevant tests yourself before calling a change tested.
Where: `.github/workflows/ci_suite.yml`, `tools/ci/check_ship_assets.py`, `tools/ci/check_ship_research_servers.py`.

## Running the unit test suite

### The runner kills whatever holds its port
`tools/run_unit_tests_local.sh [port] [boot_min] [suite_min]` defaults to port 1342, a normal server port. On a boot or suite timeout its `kill_world` force-kills every process listening on that port, not just the one it started. If a real server already holds the port, the test world cannot bind, the boot times out, and the script kills the server. Always pass a port, and check it first: `netstat -ano | grep LISTENING | grep ":<port> "`. Several unrelated `dd.exe` worlds may be running on a dev machine; `Get-CimInstance Win32_Process -Filter "Name='dd.exe'" | Select ProcessId,CommandLine` shows which `.dmb` each one runs.
Where: `tools/run_unit_tests_local.sh`.

### A stray `TEST_FOCUS` makes the suite run one test and look finished
With any test marked `TEST_FOCUS(...)`, only focused tests run. A leftover focus line turns every suite run into a one-test run that still reports a result. The tell is a run that finishes far faster than usual. Before trusting a result, grep: `grep -rn "TEST_FOCUS" code/modules/unit_tests/ voidcrew/` should show only the define in `_unit_tests.dm` and the comments in `focus_only_tests.dm`. To run a subset, append your focus lines after the final `#endif` of `_unit_tests.dm` (the define is left un-undefined for this), delete `tgstation.dmb`, run, and then remove exactly the lines you added.
Where: `code/modules/unit_tests/_unit_tests.dm`, `code/modules/unit_tests/focus_only_tests.dm`.

### Where results appear, and when
With `-params log-directory=ci` (the runner passes it), logs go to `data/logs/ci/`, not the dated round folder; the docs' trap #5 says otherwise and is out of date. `data/logs/ci/runtime.log` shows `::group::/datum/unit_test/x` as each test starts and `PASS` or `::error::FAIL` lines as each finishes, so you can follow a run live; `grep "::group::" data/logs/ci/runtime.log | tail -1` names the current test. `data/unit_tests.json` is written once, after the last test, with every test's status (0 passed, 1 failed, 2 skipped). `data/logs/ci/clean_run.lk` appears only if no test failed and the round logged zero runtimes. Dream Daemon on Windows prints nothing to stdout; `world.log` is not redirected to a file.
Where: `code/game/world.dm` (`SetupLogs`, `HandleTestRun`), `code/modules/unit_tests/unit_test.dm`, `tools/run_unit_tests_local.sh`.

### Any runtime fails whichever test is running
Under `UNIT_TESTS` the error handler sends every runtime to `GLOB.current_test.Fail()`, including runtimes from unrelated background systems (atmos, lighting, map loads freed by the previous test). A new failure after one run may be contamination, not your change. Read the failure message for the file and line before blaming the test, and rerun before reporting a regression. The runtime flood breaker is off in test builds, so nothing is hidden.
Where: `code/modules/error_handler/error_handler.dm`.

### Take your own baseline instead of trusting a list
The set of tests that already fail on `master` drifts with content work, and the list in `docs/UNIT_TESTING_LOCAL.md` is stale. To judge a change, run the same tests at the base commit in a throwaway worktree (`git worktree add --detach <path> <base-commit>`; `rust_g.dll` and `dreamluau.dll` are tracked, so it boots) with the same port choice and timeouts, then compare failing test names. For a focused change, a focused run on both sides is much faster than two full suites. Names that fail on both sides are baseline. Names that fail only on your side are yours until a rerun says otherwise.
Where: `tools/run_unit_tests_local.sh`.

### `create_and_destroy` dominates the run time
Test builds define `REFERENCE_TRACKING`, so `create_and_destroy` searches references on every hard delete and can run for half an hour; the runner's own estimate for a full suite is about 45 minutes on an idle machine. Pass a larger third argument if you need its verdict. To check that your change added no leak without waiting, grep the live log: `grep -oE "references to a /[a-z_/]+, looking" data/logs/ci/runtime.log | sort -u`, or look for `was unable to be GC'd` lines.
Where: `tools/run_unit_tests_local.sh`, `code/_compile_options.dm`.

### Unit test files cannot see Voidcrew defines
Unit test files compile at `code\modules\unit_tests\_unit_tests.dm`'s position in the `.dme`, before `voidcrew\_DEFINES\`. A `#define` must appear before its use, so fork defines are undefined names inside tests. Use the literal value with a comment naming the define.
Where: `tgstation.dme`, `code/modules/unit_tests/_unit_tests.dm`.

### Nullspace is not a vacuum fixture
A mob in nullspace breaks code paths that expect a turf: a failed breath emotes, `audible_message()` calls `get_hearers_in_view()`, which returns null with no turf, and the test dies on `null -= src`. For vacuum, turn one of the test floor turfs into space: `run_loc_floor_bottom_left.ChangeTurf(/turf/open/space)`, and keep the other one breathable.
Where: `code/modules/unit_tests/unit_test.dm`, `code/modules/unit_tests/chain_pull_through_space.dm`, `code/__HELPERS/spatial_info.dm`.

## Test worlds and Dream Daemon

### Launch worlds with `dd.exe`, detached
With a Dream Daemon control panel window open, a scripted `dreamdaemon.exe <dmb>` launch can park at about 21 MB with zero CPU forever; `dd.exe` is immune. Juke's `dm-test` target launches `dreamdaemon.exe`, which is one more reason to use the runner script. Launch detached: `cmd //c start "" //min //low "C:\Program Files (x86)\BYOND\bin\dd.exe" <dmb> -port <N> -close -trusted -invisible -params "log-directory=<dir>"`. In Git Bash, do not single-quote the whole `cmd //c start` line; it defeats the `//` conversion. To tell a parked world from a slow boot, sample `TotalProcessorTime` twice 15 seconds apart: a booting world keeps accumulating CPU, a parked one stays at zero. Boot time varies a lot under load, so do not kill a young world just because it is small.
Where: `tools/run_unit_tests_local.sh`, `docs/UNIT_TESTING_LOCAL.md` (traps 3, 9, 13a).

### Know which BYOND processes are whose
`dd.exe` shows up in `Get-Process` as `dd`, which a `-match 'dream|byond'` filter misses. `dreamseeker` processes are game clients, often a human's live session; never kill them. `dreamdaemon` is usually someone's own server. Kill only by PID, after matching the command line to your `.dmb`, never by process name.
Where: n/a (process hygiene).

### Custom harness worlds suspend after init unless you stop them
After initialization the master controller sets `world.sleep_offline = TRUE`, so a world with no clients stops ticking: sleeps and timers freeze at 0% CPU and your harness hangs at its first `sleep`. Test builds avoid this in `HandleTestRun()`. A custom harness (your own `-D` define, a smoke-test hook) must set `Master.sleep_offline_after_initializations = FALSE` itself, as autowiki does. A playerless round will also start and end on its own; set `SSticker.delay_end = TRUE` to hold it. Without `log-directory`, logs land in `data/logs/YYYY/MM/DD/round-N/` under the UTC date.
Where: `code/controllers/master.dm`, `code/game/world.dm`, `code/modules/autowiki/autowiki.dm`, `code/controllers/subsystem/ticker.dm`.

### Parallel private test worlds: copy `icons/map_icons`, and never `rm -rf` the run folder
Several focused runs can go in parallel without touching the main tree's build:
1. Copy `tgstation.dme` to a unique name, append your `TEST_FOCUS(...)` lines (and any gitignored override include) at the end, and compile it with `dm.exe -DCBT -DCIBUILDING`.
2. Stage a run directory: junction the read-only source folders (`_maps code html interface lua sound strings tgui voidcrew` and each `icons/*` subfolder except `icons/map_icons`), and copy `icons/map_icons`, `config`, `rust_g.dll`, `dreamluau.dll` and your `.dmb`/`.rsc`. The world rewrites `icons/map_icons` at init, and through a junction it would overwrite tracked files.
3. Start `dd.exe <dmb> -port <N> -trusted -close -invisible` from that directory. Results land in `<run>/data/unit_tests.json`.
Map templates read their `.dmm` from disk at load time, so one `.dmb` serves many runs and map edits need no recompile. Expect about 1.4 GB of memory per world. Never `rm -rf` a run directory: deleting through a junction deletes the real source. Remove only the files you copied, then the junctions themselves.
Where: `code/modules/mapping/map_template.dm`, `code/controllers/subsystem/greyscale_previews.dm`.

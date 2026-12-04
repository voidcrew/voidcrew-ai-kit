---
name: voidcrew-traps
description: Known traps in the Voidcrew (tg-voidcrew, BYOND/SS13) codebase - DM language gotchas, tg framework behaviour, tgui, rendering, ships and docking, overmap, planets, atmos, power, maps, economy, testing and agent workflow - plus a review checklist for AI-written DM. Use before writing, reviewing or debugging Voidcrew DM, tgui or map code, and whenever something compiles but does not behave.
---

# Voidcrew traps

Things that compile cleanly and still go wrong in this codebase, collected from real bugs.
Each entry says what goes wrong, why, what to do instead, and where the code is.

How to use it:

- Before writing code in an area, read that area's reference file below.
- Before calling a change done, run `references/reviewing-generated-dm.md` against the diff.
- When something compiles but misbehaves, scan the titles below for the symptom first.
- Every entry was checked against `master` at f35d1ad8551 (2026-09-22). The code moves;
  if an entry disagrees with the code, trust the code and fix the entry in the kit.

The always-loaded basics (compiling, dme includes, unit tests, the tgui `&&` rule, previews,
writing style) are in the checkout's `AGENTS.md`. These files hold the detail.

## Before you write or review code

### [`references/reviewing-generated-dm.md`](references/reviewing-generated-dm.md)

Checklist of bug classes that compile cleanly and still break the game. Run it on every diff.

- Overrides, signatures and includes
- Types, lists and values
- Units and timers
- Activation paths (does the code ever run?)
- Signals and lifecycle
- Machines
- Icons and visuals
- Radios
- tgui
- Ported legacy code (Shiptest, older tg)
- Unit tests

## Engine and framework

### [`references/dm-language.md`](references/dm-language.md)

DM semantics: override chaining, default args, `..()`, named args, istype, lists, comments, try/catch, timers.

- Defining the same proc twice chains the definitions instead of erroring
- Some `voidcrew/edits/` files are full copies, and the upstream original is dead code
- An override that drops the parent's default argument values gets null instead
- An explicit `null` argument takes the default too
- A bare `..()` forwards this proc's own arguments, by position
- Named arguments fail on overrides that declare no parameters
- `istype()` on a type path is always FALSE
- A hard-deleted datum becomes null inside every list that held it
- Setting an associative value does not remove the key
- A bare identifier as a key in `list()` is a string, not the variable
- Declaring a subtype of a path that no longer exists creates a silent stub
- Block comments nest
- A runtime ends only its own proc, unless something above it has a `try`
- A timer cancelled from inside its own callback is not deleted without `TIMER_DELETE_ME`

### [`references/tg-apis.md`](references/tg-apis.md)

tg framework behaviour: attack chain, signals, mobs, machines and stock parts, closets, qdel/Destroy, radios, appearance.

- `attack_self()` never fires while the item is worn
- `afterattack()` never runs when the target is an item
- `COMSIG_LIVING_UNARMED_ATTACK` fires on every empty-hand click
- `relay_attackers` counts any combat-mode empty-hand click as a damaging attack
- `custom_materials` is keyed by material datum instances, not type paths
- `process(seconds_per_tick)` is in seconds; `X SECONDS` constants are deciseconds
- Do not branch on `forceMove()`'s return value for an item a mob might be holding
- Legacy `armor = list(...)` compiles and breaks every hit
- Registering the same signal twice without `override = TRUE` logs a stack trace and replaces the handler
- Unregister from the object you registered on, not from a fresh lookup
- Turfs keep their signal registrations when they are replaced
- Living mobs never send `COMSIG_ATOM_START_PULL`
- Player-controlled basic mobs have no AI when placed on a map
- Basic mobs on tg defaults die in about 40 seconds without air
- Legacy hostile simple animals with no projectile never shoot
- Basic mob `speed` is a movement slowdown, not a legacy delay value
- Reviving from inside a death signal re-kills the mob
- Cure sweeps over `GLOB.player_list` miss dead players
- An organ is only surgically installable in zones some surgery lists
- `component_parts` holds stock parts in two forms depending on how they got in
- `circuit = null` on a mapped machine leaves it with no parts
- Sleepers and similar pods cannot be used from inside by default
- `process_atmos()` receives no time argument on this tg base
- Closets and crates are empty until first opened
- Clean up before `return ..()` in `Destroy()`
- A `Destroy()` that notifies neighbours can re-acquire the dying object
- `qdel()` on a type that returns `QDEL_HINT_LETMELIVE` does nothing
- Every list a datum joins needs a matching removal
- Diagnosing hard deletes: the ref count tells you how many holders are left
- A radio's frequency is clamped to 1441–1489 unless `freerange = TRUE`
- Copying an `/appearance` copies transform, dir, layer and pixel offsets too
- Alpha stealth is not invisibility
- Glasses `invis_view` can only reduce sight
- Blood colour is cached and cleaning does not reset it
- Anchored and indestructible objects can still be shoved and turned

### [`references/tgui.md`](references/tgui.md)

The DM/tgui boundary: the stray 0, data key drift, payload size, windows that never open, map popups.

- The stray "0" checker, and why nothing else catches it
- `ui_data()` keys are untyped strings, and a spelling drift reads as "off" forever
- `ui_data()` is resent to every viewer every 0.9 seconds
- A runtime in `ui_static_data()` or `ui_data()` means the window never opens
- Research machines can start with no techweb, and upstream UIs assume one
- `ui.close()` runs `ui_close()` immediately, so a tracked `ui_user` is already null afterwards
- A pod's occupant cannot use its UI by default
- Reusing one map id across opens gives a black panel on reopen
- Other known causes of a black or mis-framed map popup

### [`references/rendering-and-icons.md`](references/rendering-and-icons.md)

Missing icon states, worn and inhand layers, client images, orbits, lighting corners, planes.

- A missing icon state makes the atom invisible, and nothing reports it
- Ammo casings append `-live` to their icon state while loaded
- A fork subtype that swaps `icon` still inherits the parent's state names
- Radio overlay states resolve against the radio's own icon file
- Copying `icon` and `icon_state` from a greyscale item breaks it
- `apply_dynamic_human_appearance()` overwrites `icon` at runtime
- `flick()` cannot hold a state
- Worn arm hardware cannot cover the hand with one overlay
- Arm implant inhands draw the tool only
- A client image attached to the target is hidden by walls just like the target
- Ending an orbit does not stop the spin on objects
- A raw `new turf_type(old_turf)` swap must carry the lighting corners
- "Wait until lighting is done" must count `current_sources` and must not wait for zero
- Headless tests cannot see client-side rendering bugs
- Pillow's `getbbox()` compares only alpha on RGBA images

## Voidcrew systems

### [`references/ships-and-docking.md`](references/ships-and-docking.md)

Ship z-levels, docking ports, transit docks and budget, moves and rotation, module load order, previews.

- `is_station_level()` means "some ship is here", not "my ship"
- The mapped docking port goes on an external airlock, pointing inboard, on real deck
- A real turf on `/area/template_noop` in a hull map is left behind on the first undock
- `preferred_direction` must equal the aspect-ratio guess, or the ship turns on every dock
- Ship-to-ship docking is the move that rotates
- Hull geometry is unknowable while a move is in flight
- Code that runs every UI tick must not act permanently on one bad reading
- An encounter has two berths, and ship-to-ship docking takes both
- Transit docks need `qdel(port, force = TRUE)`
- SSshuttle deletes any transit dock with no owner, every tick
- Short-lived shuttles should hold a bare reservation, not a transit dock
- The transit budget is global, and `shuttle.mode` does not tell you the ship moved
- A breached hull tile adopts the landing site's ground
- Shuttle turfs run `Initialize()` again on every dock
- Modules load after the hull template has finished loading
- Ship machines that link at `Initialize()` race the ship's own setup
- Hull items lose equal-layer ties to module furniture
- A ship is joinable only if a cryopod is bound to it
- Ship previews fail the tests after any map edit until regenerated

### [`references/overmap-and-worldgen.md`](references/overmap-and-worldgen.md)

Shared z-level slots, the z-level budget, the worldgen queue, reservations, derelict cleanup, event scoping.

- A z-level is not a site: up to four encounters share one
- Overmap zones never move
- Every new z-level is permanent, so mint through the capacity gate
- Claim a slot in the same step you find it
- The worldgen queue is a lock: release on every exit and re-check after the claim
- `CHECK_TICK` does not make a heavy loop cheap
- Teardown sweeps must not yield, so keep them small
- Freshly minted encounter space is uninitialized
- Recycled levels keep their old traits
- A turf reservation larger than 222 tiles per side is refused
- Keep the reservation allocator's invariants
- Multi-z reservations number their stack from the top
- Space ruins must fit a slot, or they cost a whole z-level
- Subsystem init order comes from `dependencies`, not `init_order`
- Derelict cleanup runs from one sweep with three clocks
- Despawning a hull has a strict order
- Dynamic events target one ship through its areas, never a z-level
- Poisson-disc noise is missing from the shipped rust-g

### [`references/planets-and-atmos.md`](references/planets-and-atmos.md)

Planet baseturfs, ruin registration, area lighting, shared planet air, cordons, power, radiation, spawners.

- A destroyed planet turf falls back to the footprint's ground, or to space
- Terrain generators must rebuild each tile's baseturfs
- Planet ruin datums need `ruin_type` and a non-zero `cost`
- Planet surfaces are lit by their area, not their turfs
- Untouched planetary turfs share one gas mixture
- Two different planetary mixes side by side never settle
- A turf fresh from `ChangeTurf()` has no atmos neighbours yet
- The world border on a packed level is `/turf/cordon` in `/area/space`
- Planet encounter areas have no power
- `rad_threshold` does nothing in the open
- Planet danger comes from structure spawners, not `mob_spawn_chance`

### [`references/power-and-pipes.md`](references/power-and-pipes.md)

Pipe layer and colour gating, port directions, cryo loops, powernets on shuttles, power audits.

- Pipes link only on matching layer and matching colour
- Smart pipes connect on all four sides; their `dir` is only an editor hint
- Port directions for binary, trinary and unary devices
- A layer manifold joins every layer it faces
- A vent on the wrong layer is silently dead
- A sealed cryo loop fills with CO2
- A cable with a powernet is trusted as-is
- Shuttle moves rebuild power only after every cable has moved
- Wiring rules a static trace gets wrong
- Audit power with `power_audit.py`, before and after any change
- The ion engine gauge shows battery charge, but thrust needs live power on the wire

### [`references/game-systems.md`](references/game-systems.md)

Comms, sensors, flight rules, outposts, missions, contracts, loot, money, ship ownership, NPC tuning, research, access.

- Radio is keyed by network, never by z-level
- Sensors: the view ring is fixed, research only extends the scan ring
- Rules about where a ship may go belong in `tick_move()`
- A new dockable overmap type needs `get_dock_description()`
- Player outposts must be `/obj/structure/overmap/dynamic/player_outpost`
- Protected outpost machinery: block the tool signals, not damage
- Missions are a shell plus sequential objectives
- Forget a quest atom before consuming it
- `get_spawn_turf()` picks anywhere on the site
- Contract rewards are built to a value, and must beat the buyback counter
- A SKU only shows if its category is in the shop's list
- Zone loot: one pool per theme, and draw counts compound the odds
- The abandoned crate is a separate, flat loot channel
- Rumor-chart ruins need three pieces
- Money: two currencies, vouchers, and buybacks
- Check the result of every withdrawal
- Ship ownership goes through `get_effective_unlocked_ships()`
- Tune NPC pirate difficulty where they spawn, not on the mob type
- Price research nodes with the tier defines

### [`references/design-principles.md`](references/design-principles.md)

Standing design rules: telegraphed hazards, boss design, zones, reward and risk, tuning, sensors.

- A hazard must be visible before it hurts
- Give every hazard an exit
- Boss abilities are telegraphed questions about where to stand
- Zones limit PvP, not power
- Reward follows risk, and must beat the obvious alternative
- Vouchers are the currency that cannot be farmed
- Pay for work a player did, not for an item that exists
- Tune at the spawn site, not on the shared type
- Sensors buy reach and identity, not sight
- Never act permanently on one bad reading

### [`references/performance-and-memory.md`](references/performance-and-memory.md)

The 32-bit memory ceiling, z-level cost, lighting memory, global-list scaling, profiling.

- The server has a fixed memory ceiling of about 3.5 GB
- Memory follows the number of z-levels ever created
- Lighting datums are the largest per-turf cost
- A raw turf swap leaks the old turf's lights
- Upstream code that walks global lists does not scale here
- Anything that spawns while nobody is watching piles up
- Hard deletes cost hundreds of milliseconds each
- Every round records what is growing
- Reading the BYOND profiler
- Worldgen probes include queue wait

## Tooling and workflow

### [`references/mapping-dmm.md`](references/mapping-dmm.md)

dmm-tools setup and gaps, icon drift, scripted map edits, outpost kits, area instancing. Adds to the dmm-mapping skill.

- Always pass `-e tgstation.dme` to dmm-tools
- Icon overrides in maps are not compile-checked
- Many valid typepaths never appear at the start of a line
- Scripting map edits with `tools/mapmerge2/dmm.py`
- Small ascii2dmm and lint traps
- What dmm-tools cannot draw
- Areas without `UNIQUE_AREA` get a new instance per load
- Trader outpost interiors have a fixed kit
- Space ruin maps should fit 119x74

### [`references/testing-and-builds.md`](references/testing-and-builds.md)

Compile and build traps, orphaned overrides, the unit test runner, baselines, test worlds, Dream Daemon.

- Juke's up-to-date check ignores `-D` defines
- Call `dm.exe` with `-DCBT`, like the build does
- A running world locks `tgstation.rsc`, and the errors look like broken icons
- Worlds rewrite `icons/map_icons/*.dmi` at startup
- Voidcrew override files can sit in the repo without being compiled
- dreamchecker must be pointed at `tgstation.dme`
- CI compiles but runs no unit tests
- The runner kills whatever holds its port
- A stray `TEST_FOCUS` makes the suite run one test and look finished
- Where results appear, and when
- Any runtime fails whichever test is running
- Take your own baseline instead of trusting a list
- `create_and_destroy` dominates the run time
- Unit test files cannot see Voidcrew defines
- Nullspace is not a vacuum fixture
- Launch worlds with `dd.exe`, detached
- Know which BYOND processes are whose
- Custom harness worlds suspend after init unless you stop them
- Parallel private test worlds: copy `icons/map_icons`, and never `rm -rf` the run folder

### [`references/agent-workflow.md`](references/agent-workflow.md)

Running agents safely here: worktrees, shared shells, git traps, delegation, Codex and Kimi as workers.

- Another session in the same worktree can commit or switch branches under you
- Check what a tool-created worktree is based on
- Some harnesses share one working directory between shell tools
- Assume every file is already dirty
- `git stash push --include-untracked` can fail halfway and gut the tree
- Never edit a shell script while it is running
- Git Bash cannot see native Windows process IDs
- Give every scratch build and test world a unique name, port and PID
- Keep the orchestrator for integration, and give workers tight briefs
- Treat a worker's "verified against the codebase" as roughly nine-tenths true
- For a stubborn bug, run parallel investigators with a shared fact table
- A worker killed by a usage limit can be resumed
- Run Codex and Kimi non-interactively, with a tight brief and captured output
- Resume a CLI session instead of starting it cold

---
name: world/gamemodes
description: Voidcrew's round-end hook. The round ends when the bluespace jump completes, which a transfer vote or an admin starts
type: world
status: stable
category: world
related: [modules/overmap, core/datums, core/defines-and-helpers, edits/subsystem]
last-touched: 2026-09-07
---

# world / gamemodes

> Voidcrew has no game mode datums. Every round runs the same overmap flow. The only code here is one ticker override that ends the round once the bluespace jump completes.

## Overview

Upstream /tg/ no longer uses per-round `/datum/game_mode` subtypes either. Round shape comes from dynamic, and Voidcrew switches dynamic's antagonist selection off ([[edits/subsystem]]). What is left is the round end. A Voidcrew round ends when the whole sector performs a bluespace jump.

## How it works

`game_mode.dm` overrides one proc:

- `/datum/controller/subsystem/ticker/check_finished()` returns TRUE when `SSovermap.jump_mode == BS_JUMP_COMPLETED`, otherwise defers to `..()`.

The jump state machine lives in `SSovermap` (`voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm`). States are `BS_JUMP_IDLE`, `BS_JUMP_CALLED`, `BS_JUMP_INITIATED`, `BS_JUMP_COMPLETED` (`voidcrew/_DEFINES/shuttles.dm`).

1. Something calls `SSovermap.request_jump()`. That is either a winning "Initiate Crew Transfer" in the transfer vote (`voidcrew/datums/votes/transfer_vote.dm`) or the admin verb Initiate Jump.
2. After `jump_request_time` (6000 deciseconds, 10 minutes) `initiate_jump()` runs. It plays the hyperspace warm-up on every voidcrew ship and calls `on_emergency_launch()` on each.
3. After `jump_completion_time` (1200 deciseconds, 2 minutes) `jump_mode` becomes `BS_JUMP_COMPLETED`, and the next ticker check ends the round.

`cancel_jump()` (admin verb Cancel Jump) aborts only while the jump is still CALLED. Some systems refuse to act once a jump is under way, for example outpost deeds and the admin outpost creation tool.

## Key files

- `voidcrew/gamemodes/game_mode.dm` — `check_finished()` override
- `voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm` — `jump_mode`, `request_jump()`, `cancel_jump()`, `initiate_jump()`
- `voidcrew/modules/overmap/code/controllers/subsystem/shuttle.dm` — Initiate Jump and Cancel Jump admin verbs
- `voidcrew/datums/votes/transfer_vote.dm` — the transfer vote that requests the jump
- `voidcrew/_DEFINES/shuttles.dm` — `BS_JUMP_*` states

## Related systems

- [[modules/overmap]] — owns the jump state machine and timings.
- [[core/datums]] — the transfer vote datum. `allow_vote_transfer` defaults on ([[edits/misc]]).
- [[core/defines-and-helpers]] — `BS_JUMP_*` defines.
- [[edits/subsystem]] — dynamic, ticker and job overrides that shape the rest of the round.

## Status & known issues

- Status: stable
- No known issues. Until 2026-09-07 the override called `..()` without returning it, so upstream end conditions were ignored. It now returns `..()`.
- Last meaningful change: 2026-09-07

## Ideas / future work

- A round-rules datum could hold tunable flags (jump enabled, jump timings, mission caps) instead of scattering them across subsystems.
- **Restrict ship spawns by mode** — different hull pools for PvE-leaning or combat-heavy rounds.
- **Crashed-ship start** — crews begin on a wreck and rebuild with the construction console.

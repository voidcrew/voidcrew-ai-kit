---
name: Throwing
description: Diagnostics for the thrown-object leak fix. Holds the live thrownthing counter; the fix itself is VOIDCREW EDITs in upstream throwing code.
type: feature
status: stable
category: tech-systems
related: [edits/overview, modules/overmap]
last-touched: 2026-09-21
---

# Throwing

> A counter of live `/datum/thrownthing` datums, plus the upstream edits that stopped re-throws from orphaning them.

## Overview

A live round once accumulated about 69,000 leaked `/datum/thrownthing` datums. Calling `throw_at()` on an atom that was already airborne replaced its `throwing` and processing entry without ending the old throw, and the old datum stayed alive through its `COMSIG_QDELETING` registration. Most came from hyperspace drift: `shuttle_cling`'s `launch_very_hard()` re-threw every drifting item on every tile it moved.

The fix is in upstream files, marked `VOIDCREW EDIT START - PR #405`. This module only holds the diagnostic global so it lives in voidcrew code.

## How it works

- `GLOB.thrownthing_alive` (`diagnostics.dm`) counts thrownthing datums created and not yet destroyed. `SSthrowing`'s stat entry shows `P:` (queue length) and `A:` (alive). The perf log in `code/controllers/subsystem/time_track.dm` records both. If `A` grows far past `P`, throws are leaking again.
- Upstream edits:
  - `code/game/atoms_movable.dm` `throw_at()` — deletes any throw still in flight before creating its replacement.
  - `code/controllers/subsystem/throwing.dm` — `Destroy()`, `finalize()` and `tick()` only release the queue entry and `throwing` if they still belong to this datum; `fire()` drops only its own entry.
  - `code/datums/components/shuttle_cling.dm` — does not launch an object that is already being thrown.
  - `code/game/objects/items/weaponry.dm` — the baseball bat skips superseded throw datums.

## Key files

- `voidcrew/modules/throwing/diagnostics.dm` — `GLOB.thrownthing_alive`
- `code/controllers/subsystem/throwing.dm`, `code/game/atoms_movable.dm`, `code/datums/components/shuttle_cling.dm`, `code/game/objects/items/weaponry.dm` — the edits
- `voidcrew/modules/unit_tests/throw_rethrow.dm`, `shuttle_cling_rethrow.dm` — regression tests (included from `code/modules/unit_tests/_unit_tests.dm`)

## Related systems

- [[edits/overview]] — this is an upstream fix carried as marked edits rather than an override file
- [[modules/overmap]] — ship transit and hyperspace drift are what triggered the leak

## Status & known issues

- Status: stable. Merged 2026-09-21 (PR #405).
- Trap: when merging upstream throwing changes, keep the ownership checks inside the marked blocks or the leak returns.
- Last meaningful change: 2026-09-21

## Ideas / future work

- Offer the fix upstream to /tg/ so the edits can be dropped.

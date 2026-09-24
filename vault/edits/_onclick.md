---
name: edits/_onclick
description: Click and HUD overrides. Scaled action buttons for the survey console, and a bare-hand click hook for atoms used from a few tiles away
type: edits
status: stable
category: edits
related: [modules/shuttle, modules/trade, edits/overview]
last-touched: 2026-09-07
---

# edits / _onclick

> Two small hooks into the upstream click and HUD code: action buttons that can be drawn at a larger scale, and a way for an atom to answer an empty-handed click from beyond arm's reach.

## Overview

The survey console zooms the player's view out. Without help, the HUD action buttons would stay tiny and bunched in the corner. `hud.dm` lets an action group spread its buttons out by a scale factor.

Outpost traders stand behind a counter. Upstream only runs `attack_hand()` when the clicker is adjacent, so a customer across the counter had no way to open the trade menu with an empty hand. `ranged_hand.dm` adds that hook.

## How it works

**`hud/hud.dm`** (action button scaling)

- Adds `scale_x` and `scale_y` (default null) to `/datum/action_group`.
- `/datum/action_group/ButtonNumberToScreenCoords()` is a full rewrite with no `..()`. When a scale is set it multiplies the column and row offsets.
- `/datum/action_group/palette/refresh_actions()` is a full replacement. The upstream body in `code/_onclick/hud/hud.dm` is commented out with a note pointing here. When scaled it uses `ui_action_palette_offset_with_scale()` and `ui_palette_scroll_offset_with_scale()` from `voidcrew/_DEFINES/hud.dm`, then calls `..()` (the base `/datum/action_group` version).
- The only consumer is the survey console. `/obj/machinery/computer/camera_advanced/shuttle_docker/survey/proc/set_action_scaling()` in `voidcrew/modules/shuttle/survey/survey_computer.dm` sets the scale on `listed_actions` and `palette_actions`, scales floating buttons and the palette toggle, and refreshes.

**`ranged_hand.dm`** (bare-hand clicks at range)

- Adds `/atom/proc/ranged_attack_hand(mob/living/user, list/modifiers)`, which returns FALSE by default.
- Overrides `/mob/living/RangedAttack()`. After `..()`, if the click was not handled and the clicker is not in combat mode, it calls `target.ranged_attack_hand()`.
- `RangedAttack` fires for a click anywhere on screen, so each override must check distance itself.
- The only implementer is `/mob/living/basic/outpost_trader` in `voidcrew/modules/trade/trader_npc.dm`. It accepts clicks within `TRADER_COUNTER_RANGE` (2 tiles) with a clear line of sight and opens the trader radial.

## Key files

- `voidcrew/edits/_onclick/hud/hud.dm` — action group scale vars, coordinate and palette overrides
- `voidcrew/edits/_onclick/ranged_hand.dm` — `ranged_attack_hand()` hook and the `RangedAttack` override
- `voidcrew/_DEFINES/hud.dm` — the two scaled screen-loc macros
- `code/_onclick/hud/hud.dm` — upstream palette `refresh_actions()` commented out in place

## Related systems

- [[modules/shuttle]] — the survey console is the one caller of the scaling vars.
- [[modules/trade]] — outpost traders are the one implementer of `ranged_attack_hand()`.

## Status & known issues

- Status: stable
- [ ] **Merge risk: high** for `hud.dm`. Both procs are full rewrites of upstream HUD math, and the upstream palette proc is commented out in place.
- [ ] Possible bug in the palette rewrite (`hud.dm` lines 59–63). Upstream set both `scroll_up` and `scroll_down` screen locs. The rewrite sets only `scroll_down` when scaled and only `scroll_up` when unscaled, so one scroll button may never be placed. Not verified in game.
- Last meaningful change: 2026-09-07 (`ranged_hand.dm` added)

## Ideas / future work

- Upstream `scale_x` / `scale_y` as a generic action-group feature so the rewrite can go.
- Other counter-style NPCs (bartenders, vendors behind glass) could use `ranged_attack_hand()`.

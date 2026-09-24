---
name: Intents
description: Optional classic SS13 four-quadrant intent system (help/disarm/grab/harm) that replaces /tg/'s combat-mode toggle for players who opt in
type: feature
status: stable
category: crew-rp
related: [modules/preferences, edits/misc]
last-touched: 2026-01-17
---

# Intents

> An opt-in, component-based version of the old SS13 help/disarm/grab/harm intent selector, for players who prefer it to /tg/'s combat-mode toggle.

## Overview

/tg/ uses a single combat-mode flag (on/off). Voidcrew lets players opt into the classic four-intent model in their game preferences ("Use Intent System", off by default). When enabled on a human mob, the combat-toggle HUD button is replaced with a four-quadrant selector, and the `1`/`2`/`3`/`4` keys pick help/disarm/grab/harm. Behind the scenes the intent component intercepts unarmed left-clicks: in disarm or grab intent it calls `disarm()` / `grab()` directly. Help and harm pass through, with combat mode kept in sync (help = combat off, anything else = combat on) so the rest of /tg/ keeps working.

## How it works

Three layers:

**Component** (`intent_component.dm`) — `/datum/component/intents` attaches to a `/mob/living`. It stores `current_intent` and registers on the parent for `COMSIG_LIVING_UNARMED_ATTACK`, `COMSIG_LIVING_GRAB`, and the three /tg/ combat keybind signals (`COMSIG_KB_LIVING_TOGGLE_COMBAT_DOWN`, `_ENABLE_COMBAT_DOWN`, `_DISABLE_COMBAT_DOWN`). `set_intent()` calls `set_combat_mode()` so code that reads `combat_mode` still works. `on_unarmed_attack()` only acts on adjacent living targets and ignores right-clicks (so right-click disarm still works normally); for disarm/grab it runs the action async and returns `COMPONENT_CANCEL_ATTACK_CHAIN`. The keybind interceptors return `COMSIG_KB_ACTIVATED` to swallow the stock behavior: `F` cycles intents, `1` forces help, `4` forces harm.

**HUD** (`hud_intent.dm` + `hud_integration.dm`) — `/atom/movable/screen/intent_selector` sits at `ui_combat_toggle` using `icons/obj/toys/intents.dmi`. `Click()` reads `icon_x`/`icon_y` to pick the quadrant (help top-left, disarm top-right, harm bottom-left, grab bottom-right). `update_icon_state()` sets `icon_state` to the intent name. `/datum/hud/proc/swap_to_intent_hud()` hides the combat toggle (`action_intent`) and inserts the selector; `swap_to_combat_hud()` reverses it.

**Wiring** — `preferences.dm` defines `/datum/preference/toggle/use_intents` (player-scoped, savefile key `use_intent_system`, default off). `apply_to_client()` calls `enable_intent_system()` / `disable_intent_system()` on the client's human mob immediately. `integration.dm` hooks `/mob/living/carbon/human/Login()` to read the preference on connect; the enable/disable procs add or remove the component and swap the HUD. `keybindings.dm` adds four `/datum/keybinding/living/intent/*` bindings on `1`/`2`/`3`/`4`; their `can_use()` requires the component, so they are inert for players who have not opted in. The preference UI entry is `tgui/packages/voidcrew_tgui/preferences/features/intents.tsx`.

`_defines.dm` declares the `INTENT_*` strings, `INTENT_CYCLE_ORDER`, and the four intent keybind signal names.

## Key files

- `voidcrew/modules/intents/_defines.dm` — intent strings, cycle order, keybind signal names
- `voidcrew/modules/intents/intent_component.dm` — `/datum/component/intents`: attack and keybind interception
- `voidcrew/modules/intents/hud_intent.dm` — quadrant selector screen object
- `voidcrew/modules/intents/hud_integration.dm` — `swap_to_intent_hud()` / `swap_to_combat_hud()`
- `voidcrew/modules/intents/preferences.dm` — `/datum/preference/toggle/use_intents`
- `voidcrew/modules/intents/keybindings.dm` — `1`/`2`/`3`/`4` intent keybinds, gated on the component
- `voidcrew/modules/intents/integration.dm` — human `Login()` hook, `enable_intent_system()` / `disable_intent_system()`
- `tgui/packages/voidcrew_tgui/preferences/features/intents.tsx` — the preferences-menu checkbox

## Related systems

- [[modules/preferences]] — the opt-in is a game preference, `/datum/preference/toggle/use_intents`.
- [[edits/misc]] — `voidcrew/edits/keybindings.dm` holds the fork's broader keybind overrides; the intent binds coexist with it.

## Status & known issues

- Status: `stable` — unchanged since it landed on 2026-01-17.
- [ ] Sync is one-way. Code that calls `set_combat_mode()` directly (not through `set_intent()`) leaves `current_intent` and the HUD icon stale.
- [ ] Only human mobs get it: the Login hook and `apply_to_client()` both require `/mob/living/carbon/human`. Other living mobs a player controls keep the combat toggle.
- [ ] `on_grab_attempt()` is registered on `COMSIG_LIVING_GRAB` but does nothing; it could be removed or used for grab-intent behavior.
- [ ] The selector draws "help" until `enable_intent_system()` wires its `intent_component` right after creation. Cosmetic only.
- Last meaningful change: 2026-01-17

## Ideas / future work

- A throw intent, or a right-click-disarm toggle, for parity with very old SS13.
- Feedback when `F` cycles intents (it is silent apart from the icon change).
- Support for non-human mobs (monkeys, simple mobs a player controls).

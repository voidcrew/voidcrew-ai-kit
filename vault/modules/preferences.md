---
name: Preferences
description: Lobby preference middleware for ship role categories (High/Medium/Low/Never per category), used to deal roundstart crews onto ships.
type: feature
status: stable
category: crew-rp
related: [edits/misc, edits/subsystem, modules/voice_barks]
last-touched: 2025-11-30
---

# Preferences

> The lobby-side middleware that lets players set High/Medium/Low/Never for each ship role category, which the roundstart dealer uses to seat them on a ship.

## Overview

Voidcrew replaces /tg/'s per-job priority list with preferences per **category** (Command, Security, Engineering, Medical, Science, Cargo, Service, Assistant, Silicon). Ships have different job lists, so a category preference carries across every hull. This module is only the TGUI bridge. The stored data, save/load and the matching logic live in `voidcrew/edits/`.

## How it works

- **Middleware.** `/datum/preference_middleware/ship_categories` is picked up automatically, like every `/datum/preference_middleware` subtype. It exposes one action, `set_ship_category_preference` (params `category`, `level`). `level` must be null, `JP_LOW`, `JP_MEDIUM` or `JP_HIGH`; null means "Never".
- `get_constant_data()` sends `GLOB.job_categories` once as `ship_categories`. `get_ui_data()` sends the live `ship_category_preferences` map.
- **Storage (`voidcrew/edits/preferences.dm`).** `/datum/preferences` gets a `ship_category_preferences` list (category → `JP_*`). `set_ship_category_preference()` validates the category against `GLOB.job_categories` and removes the entry when the level is null. `save_character()`/`load_character()` round-trip the list per character slot, and loading drops unknown categories and invalid levels.
- **Categories (`voidcrew/_DEFINES/job_categories.dm`).** `JOB_CAT_*` defines plus `GLOB.job_categories` in display order. Each job's `job_category` decides which bucket it falls in.
- **Roundstart matching (`voidcrew/edits/subsystem/ticker.dm`).** `create_characters()` sizes the fleet to turnout, shuffles ready players and deals them round-robin into one crew per hull. Per hull, `crew_roundstart_ship()`:
  1. picks a captain by Command preference (High, then Medium, then Low); if nobody wants Command, a random ready player is drafted and told so;
  2. runs High, Medium, then Low passes, each giving the player a random open job in a matching category (`find_job_by_category_preference()`);
  3. gives everyone left a random open job.
  Players their hull cannot seat are offered every other hull, then an extra slot on the least-crewed hull's most junior job.
- **Silicon opt-in (`voidcrew/edits/ship_silicon.dm`).** Silicon roles are never drafted. `ship_roundstart_opted_in()` only allows an AI or cyborg job if the player set any level on the Silicon category.
- **UI.** `tgui/packages/tgui/interfaces/PreferencesMenu/CharacterPreferences/ShipCategoriesPage.tsx`.

## Key files

- `voidcrew/modules/preferences/ship_categories_middleware.dm` — the TGUI middleware (the whole module)
- `voidcrew/edits/preferences.dm` — `ship_category_preferences`, setter/getter, save/load hooks
- `voidcrew/_DEFINES/job_categories.dm` — `JOB_CAT_*` and `GLOB.job_categories`
- `voidcrew/edits/subsystem/ticker.dm` — roundstart fleet sizing, crew dealing, captain pick, preference passes
- `voidcrew/edits/ship_silicon.dm` — Silicon category opt-in gate
- `tgui/packages/tgui/interfaces/PreferencesMenu/CharacterPreferences/ShipCategoriesPage.tsx` — the preferences page

## Related systems

- [[edits/misc]] — owns `voidcrew/edits/preferences.dm`, where the data and save/load live.
- [[edits/subsystem]] — the ticker override reads these preferences to deal roundstart crews and pick captains.
- [[modules/voice_barks]] — same pattern: `/datum/preference_middleware/bark` exposes character settings to the lobby UI. It and this module are the only Voidcrew preference middlewares on master.

## Status & known issues

- Status: stable
- No FIXME/TODO markers.
- [ ] "Never" has no constant; it is encoded as a missing entry (null). UI and ticker code must both follow that convention.
- [ ] Preferences only affect roundstart. Latejoin uses the ship selection menu and ignores them.
- Last meaningful change: module file 2025-11-30. The matching code it feeds changed on 2026-09-07 (fleet sized to turnout, crews dealt per hull) and 2026-09-18 (Silicon category opt-in for AI/cyborg crew).

## Ideas / future work

- Per-ship category preferences (e.g. "Engineering on a pirate ship: Low") rather than global.
- Show a preview of which ship roles would match the current preferences.
- Validate fallback when many players want the same category on one hull (the current passes pick randomly within a level).
- **RPG-style character traits and skills** — job-specific traits, e.g. surgery or pilot skill. Could be its own module; see [[Ideas]].

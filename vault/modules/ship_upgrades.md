---
name: Ship Upgrades
description: Modular hulls. The Shipyard UI sells hulls, themes and room modules for ship parts, and the loader stitches the chosen room maps into the hull at spawn.
type: feature
status: wip
category: combat-ships
related: [modules/overmap, modules/shuttle, core/mapping, world/maps, Ship-parts]
last-touched: 2026-09-21
---

# Ship Upgrades

> A modular ship is a hull map with named slots. Players pick a hull, a theme and one room module per slot in the Shipyard, pay in ship parts once, and the loader drops the matching room maps into the hull when the ship spawns.

## Overview

This module lets one hull map produce many different ships. A **theme** picks the hull map variant and its base crew. An **upgrade slot** is a named position on the hull. A **module** is a small room map that loads into one slot and can add crew jobs of its own (for example, a greenhouse cafe adds a Botanist).

Players buy hulls, themes and modules with ship parts in the Shipyard. Unlocks are permanent and stored per player account, per hull. The roundstart fleet uses the same system but rolls themes and modules at random, ignoring unlocks and cost.

Current modular hulls (definitions in `ships/`): Delta, Goon, Kilo, Nanobead, Phalanx, Pill, Scarab, Squab and the hidden `test_modular` dev fixture. Pill and `test_modular` have no themes; the rest have 2 to 5.

## How it works

- **Registry** (`_ship_upgrades.dm`). `/datum/ship_upgrade_module` and `/datum/ship_theme` register themselves in `GLOB.ship_upgrade_modules` and `GLOB.ship_themes`, keyed by hull template type and then by `id`. `ensure_ship_upgrades_initialized()` instantiates every concrete subtype on first use. Lookups (`get_modules_for_ship()`, `get_themes_for_ship()`) walk up the template's parent types.
- **Module fields**: `id`, `slot`, `map_file` (relative to `_maps/voidcrew/ship_modules/`), `part_cost`, `is_default`, `for_ship`, `for_theme` (string or list of theme IDs), `job_slots_add`, and `job_slots_add_by_theme` for per-theme crew. On a themed hull a module must list the theme in `for_theme` to appear. On a themeless hull only modules with no `for_theme` appear.
- **Theme fields**: `id`, `template_suffix` (loads `ship_<suffix>.dmm`), `job_slots`, optional `upgrade_slot_ids` override, `part_cost`, `is_default`.
- **Shipyard UI** (`ship_upgrade_selector.dm`, tgui `ShipUpgradeSelector`). Opened from the join menu's "purchase ship" action (`voidcrew/edits/mobs/ship_join_menu.dm`). The player picks a hull, buys and selects a theme, buys and selects modules, then confirms. Purchases call `GLOB.ship_economy_db` (`spend_parts`, `unlock_theme`, `unlock_upgrade`, `unlock_ship`). Default themes and modules are always free. The `FREE_SHIPS` config flag unlocks everything. Closing the UI any way other than launching reports a cancel back to the join menu.
- **Spawn**: the callback calls `SSshuttle.create_ship(template, selections, theme)` (`voidcrew/modules/overmap/code/controllers/subsystem/shuttle.dm`). The overmap ship stores `upgrade_selections` and `theme`.
- **Loader** (`modular_map_root_ship.dm`). `/obj/modular_map_root/ship_upgrade` markers sit in the hull map with `key` = slot ID. On load each marker takes the selected module, or the slot's default, then tries `<map_file>_<theme>.dmm` before the base file. The module's `/obj/modular_map_connector` is aligned to the marker. A missing map file silently leaves the slot empty. The marker's `footprint` var is written by the map editor and ignored by the loader.
- **Roundstart fleet**: `SSovermap.spawn_free_hull()` calls `roll_random_ship_theme()` and `roll_random_upgrade_selections()`. Every allowed theme and module combination must therefore be playable.
- **Previews** (`ship_preview_assets.dm`). The Shipyard shows committed PNGs from `previews/`. Metadata is one `*.preview.json` per hull (`previews/hulls/`) and per module (`previews/modules/<ship>/`), merged at runtime into `GLOB.ship_preview_manifest`. Regenerate with `tools/ship_previews/generate_ship_previews.py` after any modular map edit. CI (`tools/ci/check_ship_assets.py`) rejects orphaned ship maps and previews.
- **Admin verbs** (`admin_verbs.dm`): Give Ship Parts, Give Ship Credits and Check Ship Economy. These edit the persistent account economy, not ship selections. Use these, not the stub verbs in `code/modules/ship_purchase/admin/economy_verbs.dm` (see known issues).

## Key files

- `voidcrew/modules/ship_upgrades/_ship_upgrades.dm` — module and theme datums, registry and selection helpers
- `voidcrew/modules/ship_upgrades/ship_upgrade_selector.dm` — Shipyard backend (hull, theme and module purchase and selection)
- `voidcrew/modules/ship_upgrades/modular_map_root_ship.dm` — the slot marker that loads module maps
- `voidcrew/modules/ship_upgrades/ship_preview_assets.dm` — preview metadata loader and asset datum
- `voidcrew/modules/ship_upgrades/ships/*.dm` — per-hull themes, modules and slot geometry notes
- `voidcrew/modules/ship_upgrades/previews/` — generated PNGs and `*.preview.json` metadata
- `voidcrew/modules/ship_upgrades/admin_verbs.dm` — account economy admin verbs
- `voidcrew/modules/ship_upgrades/TECHNICAL_GUIDE.md` and `MAPPER_GUIDE.md` — in-repo authoring guides; read these before adding a hull or room
- `voidcrew/modules/ship_upgrades/ship_upgrades.toml` — only `directory` is read; the `[rooms.*]` entries are unused
- `voidcrew/mapping/shuttles/` — hull templates (`has_upgrade_slots`, `upgrade_slot_ids`, `available_themes`, `part_requirements`)
- `code/modules/ship_purchase/ship_economy_database.dm` — persistent parts, credits and unlocks per ckey
- `code/modules/ship_purchase/ship_catalog_ui.dm` — `is_player_purchasable_ship()`, `get_roundstart_hull_templates()`
- `tgui/packages/voidcrew_tgui/interfaces/ShipUpgradeSelector.tsx` — Shipyard UI

## Related systems

- [[modules/overmap]] — `create_ship()` spawns the hull; the overmap ship carries `theme` and `upgrade_selections`; `spawn_free_hull()` builds the roundstart fleet from the same registry
- [[modules/shuttle]] — ship parts are earned and extracted there, then spent here
- [[Ship-parts]] — the parts economy that prices hulls, themes and modules
- [[core/mapping]] — hull templates under `voidcrew/mapping/shuttles/` and the modular map loader this builds on
- [[world/maps]] — hull maps in `_maps/voidcrew/ships/`, room maps in `_maps/voidcrew/ship_modules/`

## Status & known issues

- Status: wip. Hulls and rooms change almost daily (09-2026 commits are mostly map fixes and preview tooling).
- [ ] `TECHNICAL_GUIDE.md` still says the generator writes `previews/manifest.json`. It now writes per-hull and per-module `*.preview.json` files and deletes `manifest.json`.
- [ ] `code/modules/ship_purchase/admin/economy_verbs.dm` still has five stub verbs (Grant Ship Credits, Grant Ship Parts, Unlock Ship Blueprint, View Player Economy, Reset Ship Progress). The grant, unlock and reset stubs log and announce the action to admins but change nothing ("ShipEconomyDB not yet implemented"). The working verbs are in `admin_verbs.dm`.
- [ ] Missing module files leave an empty slot with no visible error. Check the themed and base filenames when a room does not appear.
- [ ] The preview generator does not scan room registrations under `voidcrew/modules/ship_upgrades/workshop/` (noted in the technical guide).
- [ ] `ship_upgrades.toml` still carries dead `[rooms.*]` entries for Scarab and `test_modular`.
- [ ] Scarab theme IDs do not match their display names (`medical` is Hospital, `syndicate` is Reinforced, `mining` is Security). Copy IDs from `ships/scarab.dm`.
- Last meaningful change: 2026-09-21

## Ideas / future work

- Cross-theme module sharing without listing every theme in `for_theme`.
- Let the preview generator discover workshop room registrations.
- Remove the unused `[rooms.*]` entries from the TOML.

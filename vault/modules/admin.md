---
name: Admin
description: Voidcrew admin tooling — the Overmap Management panel and a set of feature-testing debug verbs
type: feature
status: wip
category: tech-systems
related: [modules/overmap, modules/missions, modules/loot, modules/trade, modules/player_outposts]
last-touched: 2026-09-16
---

# Admin

> Admin tools for the overmap and for playtesting Voidcrew systems: a TGUI panel to inspect, load, unload, delete and spawn overmap contacts, plus debug verbs that skip the natural schedules and RNG of the big features.

## Overview

The overmap has many kinds of contact (ships, planets, space ruins, hazards, trader outposts), each with its own interior lifecycle. Before this module, fixing a stuck site meant view-variables and hand-deleting things. The Overmap Management panel puts every contact in one list, shows why its interior is or is not loaded and when automatic cleanup will run, and offers load/unload/delete behind the same blockers the game itself respects.

The feature-testing verbs let admins exercise the vestige, loot, dynamic event, mission, trade and overmap systems on demand, for playtests and bug reproduction.

This folder does not hold every Voidcrew admin tool. Other verbs live with their systems (see Related systems).

## How it works

Overmap Management (`overmap_management.dm`, verb "Overmap Management", `R_ADMIN`, Shuttle category):

- `/datum/overmap_management` is one panel per admin. It holds only weakrefs to the admin and the selected contact, so an open panel never delays a contact's deletion. Selecting a contact registers `COMSIG_QDELETING` so the panel falls back when it is deleted.
- Player outposts are excluded (`can_manage_contact()`); they belong to the separate Outpost Manipulator verb.
- Per-contact helpers are added to `/obj/structure/overmap` and subtypes: `admin_name()`, `admin_kind()`, `admin_mapzone()`, `admin_ports()`, `admin_status()`, `admin_cleanup_details()` (reads the contact's real despawn/unload timers from `_active_timers`), and the three blockers `admin_load_blocker()`, `admin_unload_blocker()`, `admin_delete_blocker()`.
- Blockers refuse while a load or worldgen queue slot is active, while a mission owns a ruin (`mission_locked`, `mission_claims`), for the lich lair, for ships with active crew or docking in progress, for trader outposts with occupied hangars or players inside, and for planets set to `preserve_level`.
- Actions (`ui_act`): select, inspect a docked ship, view variables, jump to the interior or overmap tile, jump to or VV a docking port, load, unload, delete. Every action is bound to the displayed selection by ref. Unload and delete ask for confirmation and re-check the blocker afterwards.
- `admin_run_operation()` runs on the contact itself (async), so closing the panel cannot interrupt a teardown. Load goes through the normal `start_level_load()`; ship delete uses `despawn_derelict()`; unload calls the contact's own `unload_level()`.
- Outpost bans view (`overmap_management_bans.dm`, header button "Outpost bans"): one list of every restriction at every trader outpost and player outpost, with Lift, plus an "Add a ban" form. Trader kinds: trade embargo on a ship (`embargoed_ships`), violence mark on a person (`aggressor_minds`, turrets hostile), pending warning strikes (`aggressor_strikes`), refused service (`trespass_bars`, no turrets). Player outposts: docking ban (`banned_ships`). Admin bans take a length in minutes (1-720); docking bans last until lifted. Lists are only built while `viewing_bans` is set. Player outposts still cannot be *selected* in the panel; the bans view reaches them through `GLOB.player_outposts`.
- Spawn catalog (`build_spawn_catalog()`): planets and encounters, space ruins (excluding the lich lair and contested cache, which have their own verbs), hazards, trader outposts, player ship templates and NPC pirate ships. Spawns at a random unused square or at the selected contact.

Feature-testing verbs (`feature_testing.dm`, all `R_ADMIN|R_DEBUG`, Debug category, prefixed by system):

- Vestige: Spawn Ruin, Assign Trial, Complete Trial, Grant Boon, Inspect Player, Reset Player.
- Loot: Spawn Zone Cache, Preview Zone Tables, Preview Abandoned Crate, Spawn All Uniques.
- Events: Force Dynamic Event.
- Missions: Give Mission, Resolve Mission.
- Trade: Give Vouchers, Reveal Rare Ruin, Spawn Blueprint.
- Overmap: Spawn Nebula, Spawn Contested Cache.
- Shared pickers: `voidcrew_admin_pick_player()`, `voidcrew_admin_pick_carbon()` (includes the VV-marked body), `voidcrew_admin_pick_ship()`, `voidcrew_admin_pick_zone_band()`.

## Key files

- `voidcrew/modules/admin/overmap_management.dm` — the panel datum, spawn catalog and the `admin_*` helpers on overmap objects
- `voidcrew/modules/admin/feature_testing.dm` — feature-testing debug verbs and shared pickers
- `tgui/packages/voidcrew_tgui/interfaces/OvermapManagement.tsx` — the panel UI
- `code/modules/unit_tests/voidcrew_overmap_management.dm`, `voidcrew_ruin_cleanup.dm` — blockers, player-outpost exclusion and cleanup timer tests

## Related systems

- [[modules/overmap]] — every panel action calls the overmap object's own load, unload and despawn procs, and the blockers mirror its lifecycle rules.
- [[modules/player_outposts]] — player outposts are managed by the separate "Outpost Manipulator" verb in `voidcrew/modules/player_outposts/outpost_admin.dm`.
- [[modules/missions]] — mission-locked ruins cannot be unloaded or deleted; the Missions verbs hand out and resolve contracts.
- [[modules/loot]] — the Loot verbs spawn and preview zone caches and uniques.
- [[modules/trade]] — vouchers, rumor-chart ruins and blueprints come from the trade module.
- [[modules/colosseum]] — its match-control and spawn verbs live in that module, not here.
- Other per-module admin verbs: ship crews (`voidcrew/modules/crew_management/admin_crew_panel.dm`), ship economy (`voidcrew/modules/ship_upgrades/admin_verbs.dm`), NPC ships (`voidcrew/modules/npc_ships/code/admin_verbs.dm`), zones (`voidcrew/modules/overmap/code/modules/overmap/zones/zone_admin.dm`).

## Status & known issues

- Status: wip (Overmap Management landed 2026-09-09 and was changed three more times that week)
- [ ] `spawn_contact()` wraps `SSshuttle.create_ship()` (a map template load) in `try/catch`. Elsewhere the codebase warns that a broad catch around map loading unwinds past the map reader's cleanup (`outpost_freight.dm`). Worth checking.
- Last meaningful change: 2026-09-16 (ruin cleanup timers start when interiors load; player outposts removed from the panel; 09-15 trader outposts made manageable)

## Ideas / future work

- TODO: needs human input on planned additions.

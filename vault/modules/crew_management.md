---
name: Crew Management (admin)
description: Admin "Manage Ship Crews" panel — list every ship, then promote, demote, kick or force-add crew on any of them.
type: feature
status: stable
category: crew-rp
related: [modules/captain_management, modules/teams, modules/overmap]
last-touched: 2026-09-07
---

# Crew Management (admin)

> The admin counterpart to the captain's Ship Management panel: one window that lists every ship and lets staff fix any crew roster.

## Overview

Captains manage their own crew through [[modules/captain_management]]. When that breaks down (an absent captain, a griefer holding the bridge, a player stuck on the wrong ship), admins need the same levers on any ship. This module adds one admin verb, `Manage Ship Crews`, that opens a TGUI panel over every simulated ship's roster.

## How it works

- **Entry point.** `ADMIN_VERB(manage_ship_crews, R_ADMIN, ...)` in the Game category creates a `/datum/admin_crew_panel` and opens the `AdminCrewManagement` UI. The datum deletes itself when the window closes. UI state and every action require `R_ADMIN`.
- **Data (`ui_data`).** Lists every ship in `SSovermap.simulated_ships` with its crew count. For the selected ship it sends name, memo, `joining_allowed`, the roster from `ship_team.members` (name, job title, captain flag from `is_ship_captain_mind()`, online flag), and every living human player with a client who is not already on that roster.
- **Actions (`ui_act`).**
  - `select_ship` — picks the ship to show.
  - `promote` → `promote_to_captain()` — demotes everyone else holding command, gives the target the ship's captain job (`get_captain_job()`), and sets them as `claimed_captain` (exclusive, like a command transfer or election). Clears `acting_captain`, refreshes command buttons, notifies the ship.
  - `demote` → `demote_from_captain()` — clears `claimed_captain`/`acting_captain` if they match, and if the member holds the captain job, moves them to the hull's first non-officer job. Hulls with only one job leave them roleless. Returns FALSE if they held no command.
  - `kick` → `kick_crew_member()` — removes the mind from `ship_team` and the name from the manifest. `/datum/team/voidcrew/remove_member()` handles clearing command vars and the Ship Management button.
  - `add_crew` → `add_crew_member()` — force-enlists an already spawned player with `enlist_crewmember()`.
- Every action messages the affected player, posts a `ship_notify` to the crew where relevant, and writes `message_admins`/`log_admin`.
- **Tests.** `code/modules/unit_tests/voidcrew_ship_access.dm` drives the panel on the Pill hull (whose command and crew slots share a job type) to check that demotion and promotion move command correctly and that roster data flags acting captains.

## Key files

- `voidcrew/modules/crew_management/admin_crew_panel.dm` — admin verb, panel datum, roster operations (the whole module)
- `tgui/packages/voidcrew_tgui/interfaces/AdminCrewManagement.tsx` — the panel UI
- `voidcrew/modules/overmap/code/modules/overmap/ship.dm` — `claimed_captain`, `acting_captain`, `is_ship_captain_mind()`, `get_captain_job()`, `enlist_crewmember()`
- `voidcrew/modules/teams/_team.dm` — `remove_member()` cleanup the kick relies on
- `code/modules/unit_tests/voidcrew_ship_access.dm` — panel coverage

## Related systems

- [[modules/captain_management]] — the player-facing Ship Management panel, command transfer and elections; this panel reuses the same command vars and `refresh_command_buttons()`.
- [[modules/teams]] — ship rosters are `/datum/team/voidcrew` membership; kick and add go through it.
- [[modules/overmap]] — the ship object owns the roster, manifest and captain state the panel edits.

## Status & known issues

- Status: stable (no FIXME/TODO markers)
- [ ] Kicking a member does not free their job slot or reset their `assigned_role`.
- [ ] `add_crew` resolves any ref with `locate()` without checking it is a mind; admin-only, but a bad ref would runtime.
- [ ] Demoting the captain of a single-job hull leaves them with no role (noted in code as an accepted edge case).
- Last meaningful change: 2026-09-07 (module added).

## Ideas / future work

- Edit memo and `joining_allowed` from the panel (both are shown but read-only).
- Show pending applications and invites alongside the roster.

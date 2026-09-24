---
name: Captain Management
description: Ship Management panel for whoever holds command, plus command transfer, crew elections and lobby crew applications
type: feature
status: stable
category: crew-rp
related: [modules/overmap, modules/teams, modules/cryo, edits/mobs, edits/misc]
last-touched: 2026-09-07
---

# Captain Management

> The "Ship Management" action button and TGUI panel that let a ship's commander run the crew roster, access rules and ship name, plus the rules for how command changes hands.

## Overview

Whoever holds command of a ship gets a "Ship Management ([ship name])" action button. The panel lets them invite nearby players, kick crew, rename the ship, write a join memo, toggle cryopod joining, set a join password, lock the airlocks to the crew, hand command to someone else, and review lobby applications. It gives crews self-service authority without admins.

The module also answers "who is the captain?" when things go wrong. A captain can transfer command to a crewmate. If no captain is able to run the ship (dead, cryoed or disconnected past a grace period), any crewmember can call an election from the cryo console. Players outside a password-locked ship can send an application from the lobby join menu.

## How it works

Who holds command (`is_ship_captain_mind` in `voidcrew/modules/overmap/code/modules/overmap/ship.dm`):

- `claimed_captain` wins and is exclusive. It is set by claiming a derelict, claiming an NPC ship at its helm, commissioning a hull, a command transfer, or an election. Once set, the officer job no longer confers command on that hull.
- Otherwise the crewmember whose `assigned_role` is the ship's officer job (`get_captain_job()`, first job with `officer = TRUE`) is captain.
- Otherwise `acting_captain`: the first joiner on a captainless ship gets acting command until a real captain arrives (`make_acting_captain` / `clear_acting_captain`).
- `/datum/team/voidcrew/remove_member` (`voidcrew/modules/teams/_team.dm`) clears `claimed_captain` / `acting_captain` for a leaver and calls `refresh_command_buttons()`.

The button (`captain_management.dm`):

- Always granted through `grant_captain_management(mob, ship)`, which reuses an existing button for that ship instead of stacking duplicates. `remove_captain_management` retires it. `refresh_command_buttons()` gives the button to exactly the current commander and strips it from everyone else.
- Grant sites: latejoin as the officer job (`voidcrew/edits/mobs/new_player.dm`, skipped if someone already holds a claim), acting command and derelict claims (`ship.dm`), NPC ship claim (`voidcrew/modules/shuttle/helm/_helm.dm`), and hull commissioning (`voidcrew/modules/shuttle/construction/hull_survey.dm`).
- `Activate()` deletes the button if the ship is gone or the holder is off the roster. The `/datum/captain_management_ui` panel is built once and reused.

Panel actions (`ui_act`, every action re-checks `is_ship_captain`):

- `invite_player`: targets are living humans in `view(captain)` not on the crew. 5 s invite cooldown. The target gets a 60 s accept prompt. Accepting removes them from any other ship team, adds them to this one and clears their ckey past the join password.
- `kick_crew`: removes the mind from the team and the manifest.
- `rename_ship`: calls `set_ship_name`. 5 minute cooldown (`SHIP_RENAME_COOLDOWN`), `MAX_NAME_LEN` plain characters. It renames the shuttle, team and ship bank account. The first rename is quiet. Later renames are announced galaxy-wide by "Galactic Registry".
- `set_memo` (500 characters) and `toggle_joining` (`joining_allowed`, gates cryopod joining).
- `set_password`, `reset_join_access`, `toggle_crew_lock`: join password and crew-only airlocks. Both are refused on roundstart fleet hulls (`can_have_join_password()` is false for `SSovermap.initial_ships`). Changing the password clears remembered access (`password_cleared_ckeys`). The airlock lock is enforced in `voidcrew/edits/ship_access.dm` via `GLOB.crew_locked_ships`.
- `transfer_command`: `offer_command` gives the candidate a 30 s prompt (`SHIP_COMMAND_OFFER_TIME`), one pending offer per ship, and re-checks everything on accept before `take_command`.
- `approve_application` / `deny_application`: see below.

Elections (`command_transfer.dm`):

- Called from the cryogenic oversight console (`voidcrew/modules/cryo/console.dm`), not from the panel. Allowed only when `has_available_captain()` is false. A captain who disconnected less than 5 minutes ago (`SHIP_CAPTAIN_ABSENCE_GRACE`, tracked by a `/mob/Logout` hook) still counts as available.
- Every other online, living crewmember gets a 45 s vote (`SHIP_ELECTION_VOTE_TIME`). Simple majority of answers wins. A lone crewmember wins unopposed. A failed or void election starts a 3 minute cooldown (`SHIP_ELECTION_FAILURE_COOLDOWN`).

Applications (`ship_applications.dm`):

- Only for password-locked ships. The lobby join menu (`voidcrew/edits/mobs/ship_join_menu.dm`) prompts for a one-line pitch (200 characters) and calls `file_crew_application`. One open application per ckey per ship.
- Online captains get a chat ping with APPROVE / DENY links (`/datum/ship_application/Topic`) and the application also shows in the panel. Applications expire after 10 minutes.
- Approval only clears the ckey past the password. The applicant still picks a job in the join menu. Joining any ship clears that ckey's other open applications (`clear_crew_applications_for_ckey`).

The memo is shown to latejoiners 3 s after spawn via `show_ship_memo_to_player`.

## Key files

- `voidcrew/modules/captain_management/captain_management.dm` — action button, grant/remove helpers, panel UI, invite and kick
- `voidcrew/modules/captain_management/command_transfer.dm` — command resolution helpers, transfer offers, elections
- `voidcrew/modules/captain_management/ship_applications.dm` — `/datum/ship_application` and the ship-side application procs
- `voidcrew/modules/overmap/code/modules/overmap/ship.dm` — `is_ship_captain`, acting/claimed captain, join password, crew-only airlocks, `set_ship_name`
- `voidcrew/_DEFINES/overmap.dm` — `SHIP_APPLICATION_*`, `SHIP_COMMAND_OFFER_TIME`, `SHIP_CAPTAIN_ABSENCE_GRACE`, `SHIP_ELECTION_*`, `SHIP_JOIN_PASSWORD_MAX_LEN`
- `voidcrew/edits/mobs/new_player.dm` — grants the button on officer latejoin, acting command, memo timer
- `tgui/packages/voidcrew_tgui/interfaces/CaptainManagement.tsx` — the panel
- `code/modules/unit_tests/voidcrew_ship_access.dm` — covers password, cleared ckeys and crew lock

## Related systems

- [[modules/overmap]] — every var the panel edits lives on `/obj/structure/overmap/ship`, and the captain rules are ship procs.
- [[modules/teams]] — invite, kick, cryo and roster removal all go through `/datum/team/voidcrew`, which also releases command on leave.
- [[modules/cryo]] — the cryo console hosts the election button, and `joining_allowed` gates cryopod joins.
- [[modules/npc_ships]] — claiming an NPC hull at its helm sets `claimed_captain` and grants the button.
- [[edits/mobs]] — `new_player.dm` grants the button on latejoin and `ship_join_menu.dm` files lobby applications.
- [[edits/misc]] — `ship_access.dm` enforces the crew-only airlock lock.
- Admin "Manage Ship Crews" verb (`voidcrew/modules/crew_management/admin_crew_panel.dm`) — the admin counterpart: promote, demote, kick and force-add crew on any ship. Promotion sets `claimed_captain`, same as a transfer.

## Status & known issues

- Status: stable
- [ ] Invite candidates are limited to `view(captain)`. Captains cannot invite someone they cannot see. Lobby applications cover the reverse direction.
- Last meaningful change: 2026-09-07 (command transfer, elections, lobby applications, join password and crew-only airlocks landed in #123)

## Ideas / future work

- Persistent ship name/memo across rounds for owned ships.
- Audit log of kicks/invites visible to crew.
- Captain selection when multiple players ready up for the same ship (ready order, lobby vote or preference tiebreaker).

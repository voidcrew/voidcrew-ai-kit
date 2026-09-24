---
name: Teams
description: Per-ship crew team datum. Tracks membership, gives members the friendly crew HUD, releases command on removal, and lets one player belong to several ships.
type: feature
status: stable
category: crew-rp
related:
  - modules/antagonist
  - modules/overmap
  - modules/captain_management
  - modules/cryo
  - modules/shuttle
last-touched: 2026-09-07
---

# Teams

> One ship, one `/datum/team/voidcrew`. Joining the team attaches a silent crew datum that shows your shipmates as friendlies. The team roster is how the rest of the code answers "is this person crew of that ship?".

## Overview

Voidcrew rounds have many ships, so a "team" here means a ship's crew, not an antagonist group. Every overmap ship owns a `ship_team`. Members see a green friendly marker over each other, and the roster is what embargoes, turret targeting, helm access, outposts and colosseum entries check.

A mind can belong to several ship teams at once, so membership is a list on the mind (`mind.ship_teams`), not a single back-pointer.

## How it works

`voidcrew/modules/teams/_team.dm` defines:

- `/datum/mind/var/list/ship_teams` — lazy list of every `/datum/team/voidcrew` the mind belongs to.
- `/datum/team/voidcrew` — `show_roundend_report = TRUE`, with `ship` pointing back at the `/obj/structure/overmap/ship`.
- `add_member()` — idempotent (`LAZYFIND`). Adds the team to `ship_teams`, then creates a `/datum/antagonist/crew` with `crew_team = src` and attaches it.
- `remove_member()` — removes the Ship Management button for this ship, clears `acting_captain` and `claimed_captain` if they were this member, calls `ship.refresh_command_buttons()`, removes the team from `ship_teams`, and removes the one crew datum whose `crew_team` is this team. It does not use `remove_antag_datum()`, because that resolves by type and would remove the wrong ship's datum on a multi-crew mind.
- `Destroy()` — tells every member "Your faction has been disbanded!".

Lifecycle:

1. Teams are created in `setup_from_template()` and `claim_abandoned_ship()` (`voidcrew/modules/overmap/code/modules/overmap/ship.dm`) and in `claim_npc_ship()` (`voidcrew/modules/shuttle/helm/_helm.dm`).
2. Players join through job spawn, captain management and ship claims. They leave through `remove_member()`; the cryopod's `detach_from_crews()` (`voidcrew/modules/cryo/despawn.dm`) calls it for every team on the mind.
3. `/datum/antagonist/crew` (`voidcrew/modules/antagonist/crewmember/crew.dm`) is a fake antag datum (`ANTAG_FAKE | ANTAG_SKIP_GLOBAL_LIST`). It only draws the team HUD and adds an examine line explaining the green marker to fellow crew.

The old `is_active_team()` liveness check was removed. `/obj/structure/overmap/ship/proc/has_active_crew()` in overmap `ship.dm` now answers "is anyone alive and connected aboard".

## Key files

- `voidcrew/modules/teams/_team.dm` — the mind var, team datum, add/remove plumbing
- `voidcrew/modules/antagonist/crewmember/crew.dm` — the crew HUD datum attached per team
- `code/modules/unit_tests/voidcrew_crew_hud.dm`, `voidcrew_crew_antag_gc.dm` — HUD and garbage-collection tests

## Related systems

- [[modules/antagonist]] — `add_member()` attaches `/datum/antagonist/crew`, which carries `crew_team` back to its team
- [[modules/overmap]] — each ship owns `ship_team`; `has_active_crew()` reads the roster
- [[modules/captain_management]] — moves players between ships and relies on `remove_member()` to strip command buttons
- [[modules/cryo]] — cryo despawn detaches the mind from every crew
- [[modules/shuttle]] — helm crew checks and NPC ship claims use the team
- [[modules/trade]] — `mind.ship_teams` maps an aggressor to the ships that get embargoed

## Status & known issues

- Status: stable
- No FIXME or TODO in the file. Trap: a hard-deleted mind is nulled in place in `members`, so loops over the roster must null-check (as `has_active_crew()` does).
- Last meaningful change: 2026-09-07

## Ideas / future work

- Team name and chat colour customization; the ship name is implicit through `ship`.
- A signal when a ship becomes uncrewed, so other systems can react without polling `has_active_crew()`.

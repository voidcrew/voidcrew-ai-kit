---
name: Cryo
description: Per-ship cryogenic oversight console and cryopods — join gate, job slot editor, election button, spawn points, and voluntary return to cryosleep
type: feature
status: stable
category: bio-medical
related: [modules/captain_management, modules/teams, modules/player_outposts, core/mapping]
last-touched: 2026-09-07
---

# Cryo

> Each ship's cryogenic oversight console and cryopods: the pods are where crew spawn and how they leave the round, and the console sets whether anyone can join and how many seats each job has.

## Overview

Every Voidcrew ship has a cryogenic oversight console and one or more cryopods. The pods are the ship's spawn points: a latejoiner is placed inside one and wakes up with a short stun. A crew member can also climb back into a pod to leave the round. Their seat reopens and everything they carry is deleted with them.

The console lets the crew toggle whether new players may join, edit the ship memo, adjust per-job slot counts, and call a command election when the ship has no captain able to run it. Player outposts reuse the same pods for their residents.

This replaces /tg/'s station-wide cryostorage. It is per-ship and tied to the Voidcrew docking port. The old custom-slot swap and equipment purchase features were removed with the store and custom slots (lobby purchasing was dropped in favour of the stock tg loadout).

## How it works

Console (`/obj/machinery/computer/cryopod`, TGUI `CryoStorageConsole`):

- Links to its ship in `connect_to_shuttle` (`linked_port`, back-reference `port.cryo_console`). A console built in-round re-derives its port from where it stands (`get_linked_ship()`).
- It has a circuit board and can be built, wrenched loose and moved. The last console aboard cannot be screwdrivered apart. EMPs cannot break it (`atom_break` is a no-op).
- `ui_act`: `toggleAwakening` flips `ship.joining_allowed`; `setMemo` sets `ship.memo`; `adjustJobSlot` changes a non-officer job's slot count, 2 minute cooldown (`job_slot_adjustment_cooldown` on the ship), clamped to 0..6; `callElection` calls `ship.call_election(usr)` (see [[modules/captain_management]]).
- The UI shows a per-job max of `min(initial_slots * 2, 6)`, but the server only enforces 0..6.

Cryopods (`/obj/machinery/cryopod`):

- Register in `linked_ship.spawn_points` on `connect_to_shuttle`. `relink_to_ship()` runs on `Moved()` and when spawned mid-round, so a pod dragged off-ship stops spawning joiners for its old ship. A pod inside a player outpost registers in `resident_pods` instead.
- `JoinPlayerHere` closes the pod on the joiner (5 s stun). Resist or move climbs out. Pods work without power.
- Only the ship's crew can wrench a pod (anyone can if the ship is abandoned or the pod is unlinked).

Return to cryosleep (`despawn.dm`):

- Click the pod or drag yourself onto it. The occupant must be a conscious, connected carbon on the crew, and must go in by themselves. Carrying another player blocks it.
- `GLOB.cryo_undeletable_items` (`/obj/item/ship_key`, `/obj/item/mission_recovery`) blocks the pod from closing, because deleting those breaks bounties or contracts.
- After confirming, a 15 s cycle runs. Climbing out cancels it. A player who disconnects mid-cycle is released, not deleted.
- On completion: the seat returns to `job_slots` (capped at `min(initial*2, 6)`), the mind leaves every ship team and outpost roster it was on (clearing `claimed_captain`), the manifest entry is removed, the player goes back to the lobby, and every carried item is deleted.
- A 10 minute rejoin cooldown is set for that ckey on that ship (`GLOB.cryo_rejoin_cooldowns`, checked by `cryo_rejoin_wait()` in the join menu). Other ships stay open. This stops pod cycling for fresh loadouts.

## Key files

- `voidcrew/modules/cryo/console.dm` — cryogenic oversight console and its circuit board
- `voidcrew/modules/cryo/machine.dm` — cryopod spawn point, linking, wrench rules
- `voidcrew/modules/cryo/despawn.dm` — return-to-cryosleep flow, undeletable items, rejoin cooldown
- `voidcrew/modules/cryo/icons/cryogenic.dmi` — sprites
- `voidcrew/mapping/docking_port/_docking_port.dm` — `spawn_points` and `cryo_console` on the Voidcrew mobile docking port
- `voidcrew/edits/mobs/ship_join_menu.dm` — join menu checks `joining_allowed`, spawn points and the rejoin cooldown
- `voidcrew/edits/mobs/new_player.dm` — picks a spawn point from `spawn_points` on latejoin
- `tgui/packages/voidcrew_tgui/interfaces/CryoStorageConsole.jsx` — console UI

## Related systems

- [[modules/captain_management]] — the console hosts the election button; the captain panel edits the same `joining_allowed` and `memo`.
- [[modules/teams]] — cryo despawn removes the mind from every `/datum/team/voidcrew`, which also retires Ship Management buttons.
- [[modules/player_outposts]] — outposts reuse cryopods as resident spawn points and share the rejoin cooldown.
- [[core/mapping]] — pods and console attach to the ship through the Voidcrew docking port.

## Status & known issues

- Status: stable
- [ ] The console's `ui_act` has no permission check. Anyone who can open it, including non-crew boarders, can toggle joining, rewrite the memo and change job slots. TODO: needs human input on whether that is intended.
- [ ] `adjustJobSlot` enforces 0..6 on the server, not the `min(initial*2, 6)` max the UI shows.
- [ ] `setMemo` stores the memo with no length cap (the captain panel caps at 500).
- Last meaningful change: 2026-09-07 (return to cryosleep, console board and relocation, election button, outpost pods; custom-slot swap removed)

## Ideas / future work

- Per-job memo or flavour text in addition to the ship-wide memo.

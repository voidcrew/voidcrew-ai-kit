---
name: edits/mobs
description: Replaces /tg/'s latejoin flow with a ship join menu and ship spawn pipeline, and adds the ghost respawn button, the Neutral Zone respawn waiver, a plasmaman spare tank and legacy ruin mob icons
type: edits
status: wip
category: edits
related: [modules/overmap, modules/shuttle, modules/ship_upgrades, modules/captain_management, modules/cryo, modules/player_outposts, modules/comms, modules/onboarding, edits/subsystem, edits/misc]
last-touched: 2026-09-18
---

# edits / mobs

> Everything between "player in the lobby" and "player standing on a ship", plus a few mob-level fixes for how death and respawn work in this fork.

## Overview

Voidcrew has no station. A latejoiner picks a ship from a list, buys a new hull, requisitions a free one when the fleet is full, or joins a purchased outpost. This folder replaces /tg/'s latejoin UI with that flow and owns the spawn proc every ship join goes through, including roundstart (see [[edits/subsystem]]).

It also covers life after death: a Respawn button on every ghost, a free respawn after dying in the Neutral Zone (green space), and a spare plasma tank for plasmamen.

## How it works

**`new_player.dm`** — lobby and spawn pipeline

- Lobby screen: a wiki button (greyed out when no `wikiurl` is configured) and a static starfield backdrop drawn with the overmap turf sprite. The lobby no longer shows the live overmap.
- `/datum/latejoin_menu/ui_interact()` is replaced. It calls `select_ship()`, which opens `/datum/ship_join_menu`.
- `select_job_on_ship(ship)`: shows the ship memo, asks for the join password if the ship has one and the player is not cleared, lists open job slots, then calls `AttemptSpawnOnShip()`.
- Buying a hull: the menu opens `/datum/ship_upgrade_selector` with `on_upgrades_confirmed()` as callback. `spawn_ship_with_upgrades()` calls `SSshuttle.create_ship(template, upgrade_selections, selected_theme)`. It explains a refusal at the z-level ceiling instead of telling the buyer to call admins. The buyer is password-cleared on their own hull.
- `requisition_free_hull()`: when no joinable ship has an open slot the player can use, spawns a free random modular hull via `SSovermap.spawn_free_hull(track_as_initial = FALSE)` and seats the player as its officer.
- `AttemptSpawnOnShip(job, joined_ship)`: the one spawn proc. It checks the lag switch, slot count and join password; takes the slot; runs `SSjob.assign_role()`; picks a spawn point (or a free AI core for AI roles); creates the character and equips the job. Then it:
  - finishes silicon spawns (`finish_ship_silicon_spawn()` in [[edits/misc]]);
  - adds humans to the ship manifest and global manifest, and binds their headset to the ship;
  - clears the player's other crew applications;
  - grants Ship Management to an officer unless someone already holds command, or makes a non-officer acting captain on a ship with no captain;
  - shows the ship memo after 3 seconds and the first-spawn orientation briefing (`voidcrew/modules/onboarding/orientation.dm`).
  Every failure path gives the slot back.
- `IsJobUnavailable(rank, joined_ship, latejoin)`: checks the ship's slots instead of SSjob's roster. Note the extra `joined_ship` argument.

**`ship_join_menu.dm`** — the `ShipJoinMenu` TGUI

- `get_joinable_ships()`: ships with a shuttle, spawn points and `joining_allowed`, excluding unclaimed NPC ships. Full ships are listed with Join disabled.
- `can_requisition_hull(user)`: TRUE only when no joinable ship has an open slot the player is password-cleared for.
- UI data per ship: class, crew count, open jobs, memo, lock state, crew-only airlocks, ping cooldown, pending application. Also lists every loaded, founded player outpost with its resident mode and whether this player may join.
- Actions: `select_ship` (re-validates, and enforces the cryo rejoin cooldown via `cryo_rejoin_wait()`), `purchase_ship`, `requisition_hull`, `ping_ship` (asks a full crew to open a slot; 2 minute cooldown per player and per ship), `apply_to_ship` (one-line application to a locked ship), `join_outpost`, `open_wiki`.

**`ghost_respawn.dm`** — Respawn button

- Every observer gets `/datum/action/cooldown/respawn` when its HUD is created. It greys out while `abandon_mob()` would refuse, and counts down the respawn delay.
- `get_respawn_notice()` gives one accurate sentence about whether and when you can rejoin, based on the live respawn config.

**`green_zone_respawn.dm`** — free respawn after a Neutral Zone death

- `/mob/living/death()` records the overmap zone of the death on the persistent client (ships use their overmap tile's zone).
- `/mob/check_respawn_delay()` waives the delay when that death was in `ZONE_GREEN` and is still the latest death.

**`plasmaman.dm`** — spare tank

- After job equip, plasmamen get a full spare belt plasma tank in the backpack, belt or a pocket.

**`ruin_icons.dm`** — legacy ruin mob sprites

- Points a few basic mobs used by old ruins at `voidcrew/icons/mob/legacy_ruin_mobs.dmi`, and nulls `icon_gib` / `icon_dead` states that do not exist.

## Key files

- `voidcrew/edits/mobs/new_player.dm` — lobby buttons, latejoin override, purchase and requisition, `AttemptSpawnOnShip()`, `IsJobUnavailable()`
- `voidcrew/edits/mobs/ship_join_menu.dm` — `/datum/ship_join_menu`, `get_joinable_ships()`, `can_requisition_hull()`
- `voidcrew/edits/mobs/ghost_respawn.dm` — ghost Respawn action and notice text
- `voidcrew/edits/mobs/green_zone_respawn.dm` — Neutral Zone respawn waiver
- `voidcrew/edits/mobs/plasmaman.dm` — spare plasma tank
- `voidcrew/edits/mobs/ruin_icons.dm` — legacy ruin mob icon fixes

## Related systems

- [[edits/subsystem]] — roundstart (`ticker.dm`) seats players through the same `AttemptSpawnOnShip()`.
- [[modules/overmap]] — `SSovermap.simulated_ships`, `spawn_free_hull()`, zones used by the green-zone waiver.
- [[modules/shuttle]] — `SSshuttle.create_ship()` builds purchased hulls.
- [[modules/ship_upgrades]] — the hull, theme and module selector opened by "purchase ship".
- [[modules/captain_management]] — Ship Management grant, acting captain, join passwords and crew applications.
- [[modules/cryo]] — the cryo rejoin cooldown checked on `select_ship`.
- [[modules/player_outposts]] — outposts listed in the join menu and `join_outpost()`.
- [[modules/comms]] — headsets are bound to the ship at spawn.
- [[modules/onboarding]] — `try_show_orientation_briefing()` runs at the end of every spawn.

## Status & known issues

- Status: wip. The join flow changed several times in September 2026.
- [ ] **Merge risk: high.** `/datum/latejoin_menu/ui_interact()` is replaced outright, and `IsJobUnavailable()` has a different signature from upstream.
- [ ] In `select_job_on_ship()` the server-full check (`relevant_cap`) only prints "Server is full." and then spawns anyway. TODO: needs human input on whether a `return` is missing.
- The May doc described a cryo custom-slot loadout swap (`apply_custom_slot_loadout()`). It was removed along with the custom slots feature; spawns use the stock tg loadout ([[modules/cryo]]).
- Last meaningful change: 2026-09-18 (silicon crew spawn path)

## Ideas / future work

- Move the ship spawn pipeline and join menu into a module. It is mostly new code, not an edit.

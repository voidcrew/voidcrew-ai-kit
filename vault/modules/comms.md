---
name: comms
description: Telecomms-free radio — ship-scoped crew channels, site- and outpost-local chatter, a galaxy-wide Wideband channel, and per-ship communications consoles
type: feature
status: stable
category: tech-systems
related: [modules/overmap, modules/npc_ships, modules/player_outposts, modules/ship_combat]
last-touched: 2026-09-07
---

# Comms

> Radio without telecomms: every ship's crew channel follows its crew anywhere in the galaxy, off-ship chatter stays local to the site you are on, and every headset carries a shared galaxy-wide Wideband channel.

## Overview

Upstream /tg/ radio needs telecomms machinery on the speaker's z-level, which no Voidcrew ship has. Z-level is also the wrong scoping key here: ships hop between recycled z-levels, and several encounter sites can share one level. This module replaces z-level routing with network keys.

Talking on `;` reaches only your ship's crew, wherever they are, including away teams and boarding parties. Talking on `:w` (Wideband) reaches every headset in the galaxy: hails, trade talk, distress calls. No mapped equipment is required, and ship and Wideband comms cannot be broken at the infrastructure level. Counterplay is per headset: EMPs, radio jammers, and stealing headsets.

The communications console is also made per-ship: each hull has its own announcement cooldown, status display message, alert level and emergency maintenance access, and its announcements only reach people on that ship's network.

## How it works

Radio signal path (`comms.dm`):

- `/obj/item/radio/talk_into_impl` (upstream, one-line VOIDCREW EDIT) creates `/datum/signal/subspace/vocal/voidcrew` instead of the base vocal signal.
- Its `send_to_receivers()` skips telecomms. It stamps `data["voidcrew_net"]` with the speaker's network key, sets `levels = list(0)` plus the source z (so the upstream mundane-radio fallback stands down), sets compression to 0, and broadcasts at once.
- Its `broadcast()` is a copy of upstream with the network filter replacing z checks. The upstream "syndicate radios hear every well-known channel" case is removed; the syndicate keeps its own galaxy-wide channel.

Network keys:

- `"ship_[REF(mobile port)]"` for radios bound to or standing on a ship.
- `"outpost_[REF(outpost)]"` for radios bound to or standing in a player outpost.
- `"site_[REF(region)]"` for other ground that belongs to a map region (`map_region_for_turf()` in `voidcrew/mapping/docking_port/_docking_port.dm`). This keeps two encounter sites packed onto one z-level from hearing each other.
- `"zone_[z]"` only for ground with no region (roundstart levels, transit).

Binding and receiving:

- Radios hold a sticky weakref, `comms_ship_ref` or `comms_outpost_ref`. Headsets are bound at job spawn (`voidcrew/edits/mobs/new_player.dm`), other radios lazily on first send/receive while aboard, or explicitly with a multitool (re-tunes to the ship or outpost you are in). Leaving never unbinds; the weakref clears if the ship is destroyed.
- A scoped message is heard if the radio's bound ship/outpost or its physical location matches. Boarders keep their own crew channel and also overhear the host ship's traffic. A stolen headset keeps its home ship channel until multitooled.
- Unscoped frequencies (`GLOB.voidcrew_unscoped_frequencies`): Wideband (1339), Syndicate, Entertainment, CentCom. Everything else, including common 145.9, is network-scoped.
- Every headset gets Wideband injected in `recalculateChannels()`. Normal handhelds cannot tune to 1339; freerange radios can.
- The chat tag for the common channel is the bound ship's `display_name` (not the port name with its variant letter and counter), falling back to the outpost name or "Local".

Communications console (`communications_console.dm`):

- `voidcrew_communications_ship()` finds the ship a console sits on by area. Each `/obj/docking_port/mobile` carries its own `announcement_controller`, `last_comms_status_display`, `comms_security_level` and `comms_emergency_access`.
- `voidcrew_announcement_players()` returns only players on the same network as the console, so announcements and alert-level changes stay aboard. Off-ship consoles use the local site network, never the whole player list.
- `set_communications_emergency_access()` (called from the keycard authentication device) opens maintenance and external airlocks on that hull only.
- Upstream `code/game/machinery/computer/communications.dm` and `code/modules/security_levels/keycard_authentication.dm` call these helpers.

## Key files

- `voidcrew/modules/comms/comms.dm` — signal subtype, network keys, binding, multitool retune
- `voidcrew/modules/comms/communications_console.dm` — per-ship communications console state and announcement scoping
- `code/__DEFINES/radio.dm` — VOIDCREW EDIT: `FREQ_WIDEBAND` 1339 and the Wideband channel/key/token/colour defines
- `code/game/communications.dm` — VOIDCREW EDIT: Wideband in the default and reserved channel lists
- `code/modules/mob/living/living_say.dm` — VOIDCREW EDIT: `:w` say key
- `code/game/objects/items/devices/radio/headset.dm` — VOIDCREW EDIT: Wideband injected in `recalculateChannels()`
- `code/game/objects/items/devices/radio/radio.dm` — VOIDCREW EDIT: signal type swap in `talk_into_impl`
- `code/game/machinery/computer/communications.dm` — calls the per-ship console helpers
- `code/modules/unit_tests/voidcrew_ship_communications.dm` — per-ship console and announcement scoping tests

## Related systems

- [[modules/overmap]] — ships hop between recycled z-levels and sites share levels, which is why comms scope by ship and site, not z.
- [[modules/npc_ships]] — pirate hulls are shuttles too, so their radios sit on their own network; Wideband is the natural hailing channel.
- [[modules/player_outposts]] — outposts have their own network key, and radios can be bound to an outpost.
- [[modules/ship_combat]] — comms are deliberately not damageable in combat. Revisit here if a comms-array subsystem is ever wanted.
- [[modules/colosseum]] — venue announcements go out over Wideband.

## Status & known issues

- Status: stable
- [ ] A radio that has never sent or received while aboard (picked up and carried straight off-ship) is unbound and uses the local site network until multitooled or brought back aboard.
- [ ] Borg/AI radios inherit the system but are untested. pAI headsets are non-subspace.
- [ ] PDA messaging (message server machinery) is still dead. It is a separate signal path.
- [ ] `voidcrew_announcement_players()` resolves every player's network by walking every mobile docking port, so a console announcement costs players × ships lookups.
- Last meaningful change: 2026-09-07 (site-keyed networks, outpost binding and per-ship communications console landed in #123)

## Ideas / future work

- Ship-to-ship proximity hail channel (same overmap tile only) for pirate negotiations without going galaxy-wide.
- Per-ship unique frequencies so a freerange scanner can eavesdrop if it learns a ship's frequency.
- Wideband spam moderation: cooldown or helm-console gating if server pop makes it noisy.

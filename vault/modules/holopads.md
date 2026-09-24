---
name: holopads
description: Ship-to-ship holo-calls. Dial another ship or outpost by name and appear there as a hologram. The same pads also ring for pirate hails.
type: feature
status: alpha
category: combat-ships
related: [modules/comms, modules/npc_ships, modules/player_outposts, modules/trade, edits/machinery]
last-touched: 2026-09-07
---

# Ship-to-ship holopads

> Crews can call another ship's (or outpost's) holopads by name and appear there as a hologram for face-to-face negotiation: trades, truces, threats.

## Overview

Upstream /tg/ holopads already do pad-to-pad calls (dial, ring, accept/decline, project the caller's hologram, two-way speech relay). Their dial list is "every pad in the world grouped by area", which is meaningless across a galaxy of ships. This module makes the dial list site-aware and hardens the call datum against ships moving mid-call. The upstream call machinery (`/datum/holocall`, ringing via holopad `process()`, remote eye and hologram on answer) is reused unchanged.

The same stock holopad is also the ship's comms array for pirate hails. That lives in [[modules/npc_ships]] but depends on this module's site resolution.

## How it works

- **Site resolution is lazy, never cached** (same idea as the per-ship camera networks in `voidcrew/edits/machinery/camera.dm`). A pad resolves its ship with `voidcrew_ship_port()` (`SSshuttle.get_containing_shuttle()`) at dial and call time, so mid-round-built pads and ship moves cannot go stale. Non-ship pads resolve outposts through `voidcrew_holopad_site_contains()` overrides on the overmap object: trader outposts check their template footprint, player outposts check `is_turf_buildable()`. Anything else (ruins, wrecks) is an unregistered site. A pad on a ship docked inside an outpost still belongs to the ship.
- **Dial list** (`voidcrew_holocall_targets()`): pads on your own site listed by area (upstream intra-ship behavior), every other ship as one "*shipname* (ship)" entry that rings **all** of that ship's pads (first to answer wins, the stock multi-callee flow), outposts likewise as "(outpost)", and unregistered pads only as "(nearby)" when they share your physical z-level **and** the same map region. The region check (`map_region_for_turf()` / `map_region_excludes_turf()`) stops two unrelated ruins packed onto one z-level from seeing each other. Duplicate ship or outpost names get numeric suffixes so they never merge.
- **Range gate:** `voidcrew_holocall_gate()` is a single proc, currently galaxy-wide (consistent with Wideband in [[modules/comms]]). It is enforced when building the dial list and re-checked every process tick during cross-site calls, so tightening it later (same zone, sensor range) would automatically drop out-of-range live calls.
- **Cross-site call datum** `/datum/holocall/voidcrew`: records each endpoint's turf at dial time. `Check()` (already ticked by the calling pad's `process()`) severs the link gracefully if either cross-site endpoint's turf changes (ship jump, dock or undock: "bluespace transit breaks the carrier lock") or the gate closes. Turf refs are coordinate handles in BYOND, so retiling under a pad is not a false positive. Keycard-auth forced auto-connection ("head calls") is stripped on cross-site calls, so the receiving crew always chooses to answer. Ringing pads announce `Signal origin: [site name]`. `ConnectionFailure()` prunes dropped pads from the datum's own lists so a destroyed pad is not hard-referenced.
- **Pirate hails** (`voidcrew/modules/npc_ships/code/negotiation/pirate_comms_holopad.dm`): adds `incoming_hail`/`active_negotiation` to every holopad. A hail rings the ship's pads and appears in the stock Holopad TGUI's incoming-call list next to player calls; answering spawns the pirate captain hologram and starts a `/datum/pirate_negotiation`. There is no holopad subtype; the ship is resolved live with `voidcrew_ship_port()`.

## Key files

- `voidcrew/modules/holopads/ship_holocall.dm` — site resolution, range gate, dial-list builder, `/datum/holocall/voidcrew`
- `code/game/machinery/hologram.dm` — VOIDCREW EDIT blocks: the dial-list swap and holocall subtype in `ui_act("holocall")`, plus pirate-hail hooks in `examine`, `ui_data`, `ui_act` and the ringing icon logic
- `voidcrew/modules/npc_ships/code/negotiation/pirate_comms_holopad.dm` — pirate hails riding the stock holopad
- `voidcrew/mapping/docking_port/_docking_port.dm` — `map_region_for_turf()` / `map_region_excludes_turf()` used for the "(nearby)" check
- `code/datums/holocall.dm` — upstream call datum (unmodified; read this first to understand the flow)

## Related systems

- [[modules/comms]] — the "galaxy-wide is fine" precedent; both are deliberately infrastructure-free (no comms array to break).
- [[modules/npc_ships]] — pirate negotiation now rings these same pads and uses the stock incoming-call list.
- [[edits/machinery]] — per-ship camera networks use the same ship-binding idiom, but cache a network key at bind; holopads re-resolve live.
- [[modules/dynamic_events]] — the Communications Blackout event EMPs every holopad aboard the target ship along with its radios.
- [[modules/trade]] / [[modules/player_outposts]] — outposts are dialable sites once someone builds a holopad in one (none are mapped).

## Status & known issues

- Status: `alpha` — shipped in the 2026-09-07 merge. TODO: needs human input on how much the cross-site call flow has been exercised in live rounds.
- [ ] No trader outpost or player outpost shell map places a holopad, so outposts are only dialable if someone builds one.
- [ ] The Holopad TGUI still says "Holocall" generically; the caller's site only appears in the pad's spoken "Signal origin" line.
- Last meaningful change: 2026-09-07

## Ideas / future work

- Same-system or sensor-range gating via `voidcrew_holocall_gate()` once ranged comms become a design goal.
- Show the calling ship's name in the receiving pad's call list (it currently shows the caller mob's name).
- Hologram tint per origin ship or IFF colour for an instant "who is this" read.
- Map a holopad into trader outpost lobbies.

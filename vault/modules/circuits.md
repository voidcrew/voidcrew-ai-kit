---
name: Circuits
description: Makes /tg/ wiremod circuits and NTNet work on ships — each ship (and player outpost) is its own NTNet node, and USB cable links survive shuttle moves.
type: feature
status: stable
category: tech-systems
related: [modules/shuttle, modules/player_outposts, modules/overmap, modules/nanites]
last-touched: 2026-09-07
---

# Circuits

> Fixes that make /tg/ integrated circuits and NTNet usable on a fork where everything is a moving shuttle: ships carry their own NTNet, circuit broadcasts stay on one hull, and USB links no longer snap when the ship flies.

## Overview

Upstream NTNet only works if an `/obj/machinery/ntnet_relay` exists somewhere in the world. On /tg/ that relay is on the station map. Voidcrew never loads a station map and no Voidcrew map places a relay, so before September 2026 NTNet was dead everywhere: PDAs and tablets had no signal, NTNet-only programs would not launch, and the NTNet circuit components never sent or received. NFC's ten-tile rule was the only working link between circuit boards.

This module makes every ship, and every player outpost claim, its own NTNet node. Broadcasts only reach receivers on the same site, so one crew cannot read or jam another crew's circuit traffic. It also fixes USB cable links, which used to break on every dock, undock or overmap jump.

## How it works

**NTNet scope (`ntnet_ship_scope.dm`)**

- `ntnet_reachable_from(atom)` — TRUE if the atom is on a player outpost claim (`get_outpost_from_atom()`), on a station-level z, or a real relay exists. Every ship z is registered as a station level by `/obj/docking_port/mobile/voidcrew/link_to_z_level()`, so "station level" means "aboard a ship" here.
- `get_circuit_turf(circuit)` — locates a circuit through its shell. Circuits in unremovable shells (bots, drones) sit in nullspace, so `get_turf()` on the circuit alone returns null.
- `on_same_ship_network(a, b)` — TRUE if both atoms resolve to the same service site via `get_service_site()` (the ship, else the player outpost; defined in `voidcrew/modules/player_outposts/outpost_services.dm`).
- `/obj/item/modular_computer/get_ntnet_status()` — only fills the branch upstream never reached: if upstream says no signal but the device is reachable, laptops get ethernet signal and everything else good signal. Silicon lockdown and flat-cell overrides still apply.

**Upstream wiremod edits that call these helpers** (edited in place, marked `Voidcrew:`)

- `ntnet_send.dm`, `ntnet_send_literal.dm` — can only send when `ntnet_reachable_from()` passes.
- `ntnet_receive.dm` — drops the packet unless the receiver is reachable and the sender is on the same site. `code/modules/wiremod/core/component.dm` adds the sender to the broadcast payload so this check is possible.
- `nfc_receive.dm` — NFC now reaches the whole ship; the ten-tile limit still applies everywhere else. `nfc_send_literal.dm` was fixed to include the sending circuit (it never delivered before) and no longer needs a relay.

**USB links across shuttle moves (`usb_cable_shuttle_move.dm`)**

- A shuttle move relocates atoms one turf at a time, so mid-move the two ends of a USB link are far apart on different z-levels. Upstream's "skip the range check during a move" latch leaks (aborts leave it stuck on; endpoints inside containers never latch).
- `/datum/component/usb_port` and `/obj/item/usb_cable` override `on_moved()` so an out-of-range sample never detaches on the spot. They queue a zero-delay timer (`TIMER_DELETE_ME`) that re-checks after the move has landed; only a link still out of range snaps.
- After any shuttle move the port also rebuilds the cable beam, which upstream's beam deletes the moment its ends are on different z-levels.

## Key files

- `voidcrew/modules/circuits/ntnet_ship_scope.dm` — NTNet reach helpers, modular computer signal fix
- `voidcrew/modules/circuits/usb_cable_shuttle_move.dm` — settle-then-decide USB range checks, beam rebuild
- `code/modules/wiremod/components/ntnet/ntnet_send.dm`, `ntnet_send_literal.dm`, `ntnet_receive.dm` — upstream components gated on the helpers
- `code/modules/wiremod/components/utility/nfc_receive.dm`, `nfc_send_literal.dm` — ship-wide NFC and the literal-sender fix
- `code/modules/wiremod/core/component.dm` — sender added to NTNet payloads; also carries unused `VOIDCREW EDIT` hooks (see below)
- `voidcrew/modules/player_outposts/outpost_services.dm` — `get_service_site()`, `get_outpost_from_atom()`

## Related systems

- [[modules/shuttle]] — ships are shuttles; `link_to_z_level()` marking each ship z as a station level is what makes "aboard a ship" cheap to test.
- [[modules/player_outposts]] — outpost claims count as NTNet nodes, and the service-site helpers this module relies on live there.
- [[modules/overmap]] — docks, undocks and overmap jumps are the shuttle moves the USB fix exists for.
- [[modules/nanites]] — nanite machinery has its own circuit boards (`voidcrew/modules/nanites/code/circuits.dm`); unrelated to wiremod despite the name.

## Status & known issues

- Status: stable (landed 2026-09-07, not yet heavily playtested)
- [ ] The `on_same_ship_network()` doc comment describes a same-z cheap reject before the ship lookup, but the code no longer does it. Every NTNet receive runs two full site lookups, and `get_outpost_from_atom()` loops over every player outpost. Watch this if circuit broadcasts get heavy.
- [ ] The module's header comments still say "ships" only; outposts were added to the node check later.
- [ ] Upstream wiremod core carries `VOIDCREW EDIT` hooks for chemistry circuits (`/datum/port/output/singular`, `after_work_call()`, `check_power_modifictions()`, `is_component_blacklisted()`). No component on master uses them. TODO: needs human input on whether the chemistry circuit port is still planned.
- Last meaningful change: 2026-09-07 (module added: ship-scoped NTNet, NFC fixes, USB links across shuttle moves).

## Ideas / future work

- A deliberate ship-to-ship data link (e.g. a paired relay or a docked-ships bridge), instead of the current hard isolation.
- Land the chemistry circuit components the core hooks were written for.

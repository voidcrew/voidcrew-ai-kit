---
name: Cargo
description: Per-ship cargo console, ephemeral cargo shuttle, ship bank accounts and siphon lock, and shuttle-loan events
type: feature
status: wip
category: economy
related: [modules/overmap, modules/ship_combat, modules/shuttle, modules/paperwork, modules/player_outposts, modules/npc_ships]
last-touched: 2026-09-21
---

# Cargo

> Each ship has its own bank account and a cargo shuttle that flies in on request, drops the order, and exports whatever is left aboard when it leaves.

## Overview

Voidcrew replaces /tg/'s station-wide cargo with a per-ship system. A crew orders from the ship's cargo console, pays from the ship's bank account, and calls a temporary cargo shuttle. The shuttle docks alongside the ship on the encounter's second reserve dock. Crates are paid for and spawned when it docks. Anything left in its bay when it is sent away is exported and credited back.

The same console and shuttle datum also serve player outposts, through an outpost subtype that delivers by freight elevator instead of docking. Random shuttle-loan events offer a ship one-shot deals (free supplies, contraband, a bomb, hostile boarders).

## How it works

Bank accounts and the bank machine:

- `/datum/bank_account/ship` registers itself as a department account in `SSeconomy` on creation and removes itself on `Destroy()`. Created with the ship (`ship_account` on `/obj/structure/overmap/ship`).
- Siphon lock (`bank_account.dm`): `mark_siphoned()` freezes all outgoing spending for `SIPHON_ACCOUNT_LOCK_GRACE` (10 s, refreshed every tick while a pirate siphon runs). `has_money()` refuses while locked, so every spend path is frozen. `forced_withdraw()` bypasses the lock for the siphon itself and for paying off the pirate.
- `/obj/machinery/computer/bank_machine` links to the ship's account in `connect_to_shuttle`, or on `COMSIG_VOIDCREW_SHIP_LOADED` at roundstart. Crew can swipe an ID on it to link that card to the ship account (`link_id_account`, crew roster members only). The vault "siphon" withdrawal is refused while the account is siphon-locked.
- At a player outpost the same machine serves the outpost treasury instead (`resolve_outpost_bank()`, deposit/withdraw to the user's ID account, gated on `site.can_spend`).

Cargo console (`/obj/machinery/computer/voidcrew_cargo`, TGUI `VoidcrewCargo`):

- Finds the ship's bank machine automatically (`LateInitialize` for built consoles, `connect_to_shuttle` for mapped ones). A multitool buffer still overrides it. The console can be wrenched loose and moved.
- Holds the cart (`checkout_list` of `/datum/supply_order`). Accepts coupons and trade chips. Emagging (or a board built from an emagged console) unlocks contraband packs.
- The cart is frozen once the shuttle is dispatched. "Send" checks the ship is docked at empty space and idle, the berth is free, the account is not siphon-locked, and the balance covers the cart.

Cargo shuttle (`/datum/voidcrew_cargo_shuttle`, one per ship via `ship.get_cargo_shuttle()`):

- States `CARGO_SHUTTLE_AWAY / ARRIVING / DOCKED / DEPARTING` (`voidcrew/_DEFINES/shuttles.dm`). Warmup 30 s in, 5 s out.
- `call_shuttle` claims `ARRIVING` before any yield, refuses if the hull overhangs its docking port, spawns the `cargo/box` template into a bare turf reservation (`spawn_shuttle`, queued through `SSshuttle.run_template_load`), clears the template's cargo-access door locks, and claims a reserve dock (`get_cargo_berth` on `/obj/structure/overmap/planet/empty`).
- `complete_arrival` docks next to the ship, sets `DOCKED`, then calls the console's `buy()` and prints a requisition form. Accepted loan items spawn here too.
- `send_shuttle` / `complete_departure` refuse while any living mob is aboard (including mobs inside containers, and people who board during the warmup). On departure it releases the berth, calls `sell()`, and destroys the shuttle in place.
- `check_stalled()` is a watchdog polled by the console and the helm. A non-terminal state past its deadline, or with no deadline, is torn down back to `AWAY`. The helm refuses to undock while the shuttle is not `AWAY`.

Buying and selling (`purchasing.dm`):

- `buy()` settles each order with `/datum/supply_order/settle_ship_order` (in `code/modules/cargo/order.dm`), which charges the ship account and commits material-market stock atomically. Unpaid orders stay in the cart with a ship notification. Goody packs arrive in a plain box. Locked crates are unlocked on arrival.
- `sell()` runs `export_item_and_contents` over the cargo bay turfs, credits the account, and posts a per-export breakdown with `ship_notify`.
- `exports.dm` sets prices for voidcrew items at roughly a quarter of purchase cost: missile frames, tracking circuits, warheads, armed missiles, ship combat boards, research notes, survey disks, nanite disks, survivor suit and hood.

Other pieces:

- Shuttle loans (`_shuttle_loan.dm`): `/datum/round_event_control/shuttle_loan_voidcrew` (bureaucratic, max 5, earliest 7 min) picks one of 12 `/datum/voidcrew_shuttle_loan` types and offers it to a random ship with a working cargo console and an idle shuttle. Declines pass the offer to the next ship. `accept_loan` adds bonus credits and queues `spawn_items` for the next arrival.
- Express console (`express_console.dm`): tg's express supply console is made ship-safe. Pod explosions are zeroed and a console in a ship area delivers to that area.
- The Galactic Materials Market is patched in `voidcrew/edits/machinery/materials_market.dm` to file orders into the ship cargo console's cart.
- `ntpay.dm` overrides the NT Pay tablet program (`NtosPayVoidcrew`) to add or remove ID cards from an account. See known issues.
- `shipping_container.dm` adds crate loading and a TGUI (`ShippingContainer`) to `/obj/structure/shipping_container`.

## Key files

- `voidcrew/modules/cargo/bank_account.dm` — siphon lock on `/datum/bank_account`, ship account subtype
- `voidcrew/modules/cargo/bank_machine.dm` — bank machine, ID linking, outpost treasury mode, circuit board and design
- `voidcrew/modules/cargo/exports.dm` — export prices for voidcrew items
- `voidcrew/modules/cargo/ntpay.dm` — NT Pay tablet program override
- `voidcrew/modules/cargo/shipping/cargo_console.dm` — cargo console and its UI
- `voidcrew/modules/cargo/shipping/cargo_shuttle.dm` — shuttle state machine, spawning, docking, watchdog
- `voidcrew/modules/cargo/shipping/purchasing.dm` — `buy()` / `sell()`
- `voidcrew/modules/cargo/shipping/ship_cargo.dm` — `cargo_shuttle` var and getter on ships
- `voidcrew/modules/cargo/shipping/_shuttle_loan.dm` — loan event and the 12 loan datums
- `voidcrew/modules/cargo/shipping/express_console.dm` — ship-safe express console
- `voidcrew/modules/cargo/shipping/shipping_container.dm` — crate stash
- `voidcrew/_DEFINES/shuttles.dm` — `CARGO_SHUTTLE_*` states and timings
- `voidcrew/modules/player_outposts/outpost_freight.dm` — `/datum/voidcrew_cargo_shuttle/outpost`
- `code/modules/unit_tests/voidcrew_cargo_*.dm`, `voidcrew_bank_deposits.dm`, `voidcrew_launch_cargo.dm` — cart, docking, load queue and bank tests

## Related systems

- [[modules/overmap]] — owns `/obj/structure/overmap/ship` (bank account, `docked`, state) and the empty-space encounter whose reserve docks the shuttle berths on.
- [[modules/shuttle]] — the helm reads the cargo shuttle state to block undocking, and the ship docking port geometry decides where the shuttle berths.
- [[modules/ship_combat]] — `exports.dm` prices its missiles and boards.
- [[modules/npc_ships]] — pirate siphons (`pirate_siphon.dm`) call `mark_siphoned()` / `forced_withdraw()` on ship accounts, and pirate negotiation pays out through `forced_withdraw()`.
- [[modules/player_outposts]] — outposts reuse the cargo console and bank machine, with an outpost shuttle subtype that delivers by freight elevator.
- [[modules/paperwork]] — the `papers_please` loan ships paperwork for stamping; the console prints requisition forms.

## Status & known issues

- Status: wip
- [ ] `LOAN DEBUG:` `log_shuttle` lines remain in `cargo_shuttle.dm` and the pizza loan in `_shuttle_loan.dm` (7 lines).
- [ ] `toggleprivate` in the console's `ui_act` is a no-op. The shared catalog UI still shows a private-purchase toggle.
- [ ] The express console spends the global `ACCOUNT_CAR` budget, not the ship account, so it cannot buy anything unless someone funds that budget (noted in `express_console.dm`).
- [ ] `ntpay.dm` adds and removes the program datum (`src`) from `bank_cards` instead of the ID card. See bug list.
- Last meaningful change: 2026-09-21 (cargo passenger safety, deliveries outside rotated ships, ID linking at bank terminals)

## Ideas / future work

- Strip the `LOAN DEBUG` lines or gate them behind a debug define.
- Point the express console at the ship's own account.
- Surface coupon and trade-chip flow in player-facing docs.

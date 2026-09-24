---
name: Vending
description: Forces every vending machine off-station so vending is free, and adds SolGov and Syndicate marine vendors that redeem gun vouchers.
type: feature
status: stable
category: economy
related:
  - modules/cargo
  - modules/trade
  - edits/machinery
last-touched: 2025-08-09
---

# Vending

> Every vendor is flagged off-station after it initializes, which skips the payment step, and two marine vendor subtypes trade gun vouchers for weapons through a radial menu.

## Overview

A small module. Voidcrew has no station department budgets for vendors to bill, so the override makes vending free. It also adds a Syndicate and a SolGov "marine vendor" that stock security gear and accept gun vouchers. Vendor contents themselves are upstream.

## How it works

- `_vending.dm` overrides `/obj/machinery/vending/Initialize()` to set `onstation = FALSE` after the parent runs. In upstream `vend()`, the ID, age and `proceed_payment()` checks sit inside `if(onstation)`, so every vend on every machine is free.
- Trap: upstream decides `all_products_free` (and whether to add the payment component) separately, at mapload, from `is_station_level()`. Hull z-levels gain `ZTRAIT_STATION` when a ship links to them (`voidcrew/mapping/docking_port/_docking_port.dm`), so some vendors can still show prices in the UI while charging nothing.
- `security.dm`:
  - `/obj/machinery/vending/security/marine` (Syndicate, `req_access = ACCESS_SYNDICATE`) and `/marine/solgov` (`ACCESS_SECURITY`) stock cuffs, flashes, ammo, grenades and an energy sword.
  - Each carries a `voucher_items` map. Syndicate: M-90gl, sniper rifle, C-20r, Bulldog. SolGov: tactical energy gun, inferno and cryo thermal pistols.
  - `attackby()` sends any `/obj/item/gun_voucher` to `RedeemVoucher()`, which shows a radial, spawns the pick at the vendor, logs `gun_voucher_redeemed` to the blackbox and deletes the voucher.
  - `/obj/item/gun_voucher` has `solgov` and `syndicate` reskins.
- Marine vendors are mapped on the Thunderbird, Blackbeard, Hyena and Nanobead hulls and the Phalanx full-armory modules.

## Key files

- `voidcrew/modules/vending/_vending.dm` — the `onstation = FALSE` override
- `voidcrew/modules/vending/security.dm` — marine vendors, gun vouchers, redemption
- `code/modules/vending/_vending.dm` — upstream `vend()` and `all_products_free` logic the override interacts with

## Related systems

- [[modules/cargo]] — ships pay for cargo from their own account; vendors never touch it
- [[modules/trade]] — trader outposts are the paid market; vendors are the free one
- [[edits/machinery]] — other machinery overrides of the same kind

## Status & known issues

- Status: stable
- [ ] No map or code spawns `/obj/item/gun_voucher`. On master the redemption path only works with admin-spawned vouchers. TODO: needs human input on whether vouchers should be mapped next to the marine vendors or the feature removed.
- [ ] `_vending.dm` has a commented-out `circuit.onstation = FALSE // TODO: Fix circuit.onstation`. Upstream now syncs `all_products_free` to the circuit instead, so the comment is stale.
- [ ] The SolGov `voucher_items` and ammo lists keep commented-out Solar and Edison rifle entries. TODO: needs human input on whether they are coming back.
- Last meaningful change: 2025-08-09

## Ideas / future work

- Decide whether vendors should be free, or charge the ship account.
- Put gun vouchers somewhere players can get them, or retire the marine vendor redemption flow.

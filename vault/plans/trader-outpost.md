---
name: Plan — Trader outpost
description: Production checklist for trader outposts — what needs to happen before calling them stable
type: plan
related: [modules/trade, modules/missions, modules/overmap, Loot-economy]
---

# Plan: Trader outpost → stable

> Reference doc: [[modules/trade]]

Landed 2026-06-10. Three outposts on the overmap (one per zone band), permanent and indestructible, with a hologram trader, shared per-round stock, voucher/credit payments, and an embargo + turret aggression deterrent. Had one playtest; two bugs were fixed (hologram visibility, turret targeting). Several known gaps remain.

---

## Production definition

- Each outpost type has a visually distinct interior
- Outposts are more than just a shop
- Trader text feels polished (not first-draft flavor)
- Embargo fires on all expected attack vectors, not just melee + projectile
- The shop's catalog is robust and pricing is scaled appropriately
- Docking has been improved, potential multi z elevator style docking

---

## Checklist

### P0 — Must fix before calling functional

- [ ] **Thrown items / grenades don't trigger embargo**: the current `attacked_by` / `bullet_act` hooks cover melee and ranged fire, but a grenade placed on foot or a thrown item won't. Add hooks or an area-level attack listener to catch these — otherwise griefing the shop with a grenade bypasses the deterrent entirely
- [ ] Outposts are jaunt proof

### P1 — Should ship before calling stable

- [x] **Per-shop interior maps**: landed 2026-07-06 and rebuilt with the expanded dmm-mapping workflow. Halcyon, Quartermain, and Undertow each have distinct zoning, lighting, wall gear, and amenities. Undertow was expanded to a 38x24 reclaimed customs exchange for the 2026-07-14 hangar pass, then polished with dark Syndicate walls, elevator/EVA wayfinding, a customs-freight story layer, denser Dregs dressing, and six redistributed security turrets. Its only design-lint finding is the intentional 36-tile sealed display cage; that cage is now inert and contains no live loot spawners. Current Undertow density is 0.98 objects/floor tile with 98% approximate lighting coverage. Plans live in the external `tg-tools` repo (`ascii2dmm/`); needs a playtest pass on layout and flow.
- [x] **Trader personality line review**: full rewrite + expansion landed 2026-07-14 (trade overhaul phase 5) — all three voices expanded across every category incl. new TRADER_LINE_RESTOCK; lines now live in `shop_catalog_*.dm`; loiterer roster gained the cantina bartender. Still worth an ear-check in a playtest
- [ ] **Balance pass on stock and prices**: first-draft throughout — now ~130 SKUs, ledger payouts, contract voucher counts and imprint fees. Tune after the overhaul's first playtest against [[modules/trade]] § Balance ledger
- [ ] **Star charts as a SKU**: sensors / discovery have landed. Wire `/obj/item/disk/star_chart/{yellow,red}` into the appropriate shop stock lists (yellow chart at outfitter, red chart at black market) — the design call is already in [[modules/overmap]] and [[modules/trade]] ideas sections; implementation is straightforward
	- [ ] Maybe star charts can unlock specific ruins as well, that only spawn once the chart is activated. Armory esque, high level ruins
- [ ] **Interior PvP detection → embargo**: players fighting each other inside a sanctuary outpost are currently ignored. The design says the same embargo lever should fire; need an area-level attack hook on `/area/voidcrew/trader_outpost` that calls `register_aggression()` on the attacker
- [x] **Sound pass** (2026-07-14): purchase/sale = cash register, denials = buzz; trader speech fires voice barks (pirate-hologram pattern, per-shop packs + pitch). Full TTS beyond barks not planned

### P2 — Nice to have, not blocking stable

- [x] **Enclosed hangar berths + elevator**: landed 2026-07-14 as six independent reserved-space hangars and a teleport elevator connecting each berth to the outpost concourse. This avoids exposed ship parking without requiring stacked z-level support; see [[modules/trade]] for the landmark geometry contract and teardown behavior.
- [x] **Shop-specific mission board**: landed 2026-07-06 as the supply request board (`outpost_missions.dm` + `OutpostMissionBoard.tsx`) — 2 posted "bring me X" requests per outpost, reward is one free item rolled off the shop's SKU list, turn-in via the ship's own mission board + pad. Placed in all three interiors
- [ ] **Rotating discounts**: one SKU per shop type at a 20% discount, rerolled each time a ship docks — light engagement hook

---

## Open questions

- ~~Do we want a "sell to trader" path eventually (players can offload loot for credits), or is the trader strictly a buyer's shop?~~ — Answered 2026-07-06: yes. `/datum/shop_buyback` + Sell tab on every shop terminal; per-shop buy lists with per-round demand. Voucher payouts are restricted to un-farmable loot (see [[modules/trade]] § Sell side) so vouchers stay the currency that can't be farmed.

---
name: Trade
description: Trade vouchers and the three trader outposts. Permanent sanctuary markets with trader NPCs, shared stock, a sell-back ledger, contract boards, charts, crew standing, hangar berths and a strike-based aggression deterrent.
type: feature
status: alpha
category: economy-supply
related: [Loot-economy, modules/missions, modules/overmap, modules/teams, modules/weapons_bench, modules/player_outposts, plans/trader-outpost]
last-touched: 2026-09-18
---

# Trade

> Earn vouchers doing dangerous work, fly to a permanent outpost, and spend them on gear the cargo console will never sell you. Start a fight there and the turrets warn you, then shoot you, and your whole crew stops being served.

## Overview

The trade module is the "certainty channel" of [[Loot-economy]]. One trader outpost sits in each zone band. Each sells fixed-price, limited-stock goods for **trade vouchers** and/or credits, buys selected loot back, and posts contracts. Vouchers come from dangerous content and are never sold for credits.

Outposts are sanctuaries by construction, not by rule. Their turfs and fixtures are indestructible, the traders are godmode NPCs, and violence is answered by turrets and a trade embargo on every ship the offender crews for.

| Outpost | Zone | Main trader | Stalls | Notable extras |
|---|---|---|---|---|
| Waystation Halcyon | green | Barnaby (general store) | Roux (Chowder Pot diner), Fern (Potting Shed), Pike (Bait & Tackle) | fishing pond, hydroponics, neural imprinter, mechanic loiterers |
| Quartermain Depot | yellow | Sarge (outfitter) | Boffin (Skunkworks), Wick (Fitting Bay, MOD suits) | MOD fitting bench, rental stash lockers, neural imprinter, dockhand loiterers |
| Undertow Exchange | red | Vex (black market) | Dram (Dregs bar), Sawbones (Patch-Up Clinic), Splice (Chop Shop ripperdoc) | off-duty pirate loiterer |

Every interior has a free med alcove (stocked first-aid closet and an indestructible sleeper usable from inside), a hangar elevator lobby and defense turrets.

## How it works

- **Vouchers** (`voucher.dm`) — `/obj/item/stack/trade_voucher`, a physical stack, honored at any outpost. `count_trade_vouchers()` and `consume_trade_vouchers()` read the buyer's whole inventory. Missions pay them through `voucher_count`.
- **Placement and loading** (`outpost.dm`) — `SSovermap.setup_trader_outposts()` places one outpost per zone band and pre-loads each interior at init. `/obj/structure/overmap/trader_outpost` never moves, unloads or respawns. `load_level()` loads the zone's `/datum/map_template/trader_outpost/*` into a turf reservation, then `link_interior_machinery()` wires traders, turrets, airlocks and elevator panels to the outpost and applies `/datum/element/outpost_property` to every placed machine and structure. `GLOB.trader_outposts` lists them for the helm readout, holocalls, missions and zone code.
- **Traders** (`trader_npc.dm`) — `/mob/living/basic/outpost_trader`: godmode, indestructible, immovable. Click for a radial: Trade, Talk and (main trader only) Contracts. `shop_type` null means the main shop; a typepath means a vendor stall, created lazily by `outpost.get_shop()`. Trade and Contracts open `TraderShop` and `OutpostMissionBoard` through two `/datum/outpost_trader_ui` facet datums, so both windows can be open. Lines come from the shop's `trader_lines` (`TRADER_LINE_*`), spoken with a voice bark pack. Setup has two paths: dock-time loads run `setup_from_shop()` during linking; roundstart pre-loads defer to the mob's own `Initialize`.
- **Shops and SKUs** (`shop.dm`, `shop_catalog_*.dm`) — `/datum/outpost_shop` holds shared per-round stock. Shelves: core (`sku_types`, always), rotating (`rotating_pool`, limited), rare (`rare_pool`, one unit), favor (back room), plus a chart shelf dealt from `chart_pool`. One credit SKU per round is on special (15 to 30% off). Prices are `price_vouchers` and/or `price_credits`; `/datum/shop_sku/barter` takes an item in hand instead. Credits are charged to the buyer's ID account. Every 22 minutes (`OUTPOST_RESTOCK_INTERVAL`) `convoy_restock()` tops up core stock, replaces one sold-out rotating slot, rerolls the special, relaxes buyback demand and notifies berthed ships.
- **Sell-back ledger** (`shop_buyback.dm`) — `/datum/shop_buyback` entries with per-round shared demand. Goods are taken from anywhere in inventory, singly or in bulk. Credits go to the ID account; voucher payouts land in hand.
- **Contracts** (`outpost_missions.dm`, `outpost_quests.dm`) — each main trader keeps 4 posted offers (`OUTPOST_SHOP_OFFER_COUNT`): supply requests (`/datum/mission/outpost_supply`), salvage orders, kill contracts and courier runs (a sealed freight pod that only opens at another outpost). Halcyon adds angler and cook requests; the Undertow adds drug runs. Pay is a bundle of the shop's own goods sized to a credit target by difficulty (`roll_contract_reward()`); any shortfall is paid in vouchers; hard contracts lead with an `exclusive_rewards` item no shelf sells. Accepting uses the normal mission pipeline via `mind.ship_teams`. Turn-in at any trader or the ship's own mission pad.
- **Charts and rumors** (`shop_catalog_charts.dm`, `rumor_charts.dm`) — every outpost deals from the same zone-mixed `chart_pool`, so any counter can sell intel on any band. Star charts chart a whole band (green 1200 cr, yellow 2400 cr, red 2 vouchers). "Word on the lanes" (1500 cr) marks one uncharted ruin anywhere. Ten ruin charts each name a rare ruin (`/datum/map_template/ruin/space/rare/*`, `voidcrew/datums/ruins/rare_space.dm`) that never seeds naturally. Buying one uploads a sealed `/datum/rumor_chart` to the ship; the helm's reveal button spawns the ruin in the chart's band, gold-marked, and adds a waypoint. Each purchase reveals a fresh encounter; named tips restock on convoys.
- **Trader favor** (`trader_favor.dm`, `favor_uniques/`) — per-ship standing on `ship.trader_favor`, keyed by the outpost's main shop type, so stalls share the host trader's standing. Completing that trader's board contracts grants +1 / +2 / +4 by difficulty. Tiers at 2 / 4 / 6 give 5 / 10 / 15% off credit prices (the better of favor or the special, never both; voucher prices are never discounted). Trusted unlocks the back-room shelf: 3 per crew per round of each unique. Uniques: Barnaby — Pike's ledger (remote buyback), field contract pad, freight beacon; Sarge — skunkworks cell, fitter's gauntlets, prototype maneuvering harness; Vex — insurance implant, the Quiet Word pistol. Favor dies with the hull.
- **Security** (`outpost_security.dm`) — `register_aggression()` on the outpost. Hitting outpost property or another visitor gives a warning strike; the third strike (`OUTPOST_AGGRESSION_STRIKES`) marks the mind for 15 minutes and embargoes every ship it crews for 15 minutes. Hits within 0.5 s fold into one strike; old strikes reset after 15 minutes. `GLOB.outpost_pvp_enforcement` registers signals on every living mob and catches attacks between two minded mobs (melee, unarmed, projectile, thrown, hulk, mech) when the victim stands on a protected turf; the victim gets a 2-minute self-defense exemption against that attacker. `/obj/machinery/porta_turret/outpost` shoots marked aggressors and embargoed crews in any body, xenomorphs on sight, and NPC creatures whose AI hunts on its own. `is_trader_outpost_protected()` is checked by upstream hazard code (VOIDCREW edits in explosions, singularity, tesla ball and bag of holding code): explosions centred on an outpost are suppressed, outside blasts cannot damage outpost contents, and singularities or energy balls that reach a protected turf are deleted (`neutralize_trader_outpost_hazard()`) or cannot form there. Loiterers are godmode squatters: attacking them is not aggression.
- **Hangar berths and elevator** (`outpost_hangar.dm`, `outpost_elevator.dm`) — docking allocates a `/datum/outpost_berth`: its own turf reservation with `outpost_hangar.dmm`, a landing rect sized to the reserve-dock limits, and an elevator alcove. Max 6 berths per outpost. A berth whose ship never lands frees itself after 45 s. The hangar elevator panel teleports everyone in a 3x3 alcove between the concourse (floor 0) and berth floors after 3 s; the UI stars the viewer's own ship. Player outposts reuse this berth and elevator code.
- **Amenities** (`outpost_amenities.dm`, `modsuit_bench.dm`, `blueprint_imprinter.dm`) — med alcove kit, rental stash lockers at Quartermain (150 cr, yours for the round, tool- and emag-proof), flavor loiterers, the MOD fitting bench (install modules, buy upgrades and servicing, paint), and the neural schematic imprinter (see [[modules/weapons_bench]]).
- **Planetary goods** (`planetary_goods.dm`) — raw telecrystal from scanner-invisible veins on dangerous planets (Vex pays vouchers), plus glacial cores, wild spice pods and pearl clams (credits only). None can be refined.
- **Job packs** (`shop_catalog_job_packs.dm`) — department crates of boards and tools: botany (Fern), robotics and xenobiology (Boffin), genetics (Sawbones).
- **Admin** — trader outposts appear in the Overmap Management panel (`voidcrew/modules/admin/overmap_management.dm`).

## Key files

- `voidcrew/modules/trade/outpost.dm` — overmap object, templates, loading, linking, restock, aggression and embargo state
- `voidcrew/modules/trade/shop.dm` — shop and SKU machinery, contract reward bundling
- `voidcrew/modules/trade/shop_catalog_{general,outfitter,black_market}.dm` — main shop catalogs
- `voidcrew/modules/trade/shop_catalog_*_vendors.dm`, `shop_catalog_diner.dm`, `shop_catalog_suit_vendor.dm` — stall catalogs
- `voidcrew/modules/trade/shop_catalog_charts.dm`, `rumor_charts.dm` — chart SKUs and sealed rumor reveal
- `voidcrew/modules/trade/shop_catalog_job_packs.dm` — department crates
- `voidcrew/modules/trade/shop_buyback.dm` — sell-back ledger
- `voidcrew/modules/trade/trader_npc.dm` — trader mob, radial, tgui facets
- `voidcrew/modules/trade/outpost_missions.dm`, `outpost_quests.dm` — contract board and contract types
- `voidcrew/modules/trade/trader_favor.dm`, `favor_uniques/` — standing and back-room items
- `voidcrew/modules/trade/outpost_security.dm` — PvP watcher, turrets, airlocks, `outpost_property` element, hazard protection
- `voidcrew/modules/trade/outpost_hangar.dm`, `outpost_elevator.dm` — berths and elevator
- `voidcrew/modules/trade/outpost_amenities.dm`, `modsuit_bench.dm`, `blueprint_imprinter.dm` — amenities
- `voidcrew/modules/trade/planetary_goods.dm`, `voucher.dm` — trade goods and vouchers
- `voidcrew/_DEFINES/trade.dm` — embargo, strike, berth, elevator, shelf, favor and restock defines
- `voidcrew/_maps/map_files/outposts/trader_outpost_{general,outfitter,black_market}.dmm`, `outpost_hangar.dmm` — interiors and hangar
- `voidcrew/datums/ruins/rare_space.dm`, `_maps/voidcrew/RandomRuins/SpaceRuins/rare_*.dmm` — chart-only rare ruins
- `tgui/packages/tgui/interfaces/TraderShop.tsx`, `OutpostMissionBoard.tsx`, `OutpostElevator.tsx`, `BlueprintImprinter.jsx`, `ModsuitBench.jsx` — UIs

## Related systems

- [[Loot-economy]] — the design this implements
- [[modules/missions]] — mission pipeline, voucher faucets, `ship_notify` used for embargo and convoy notices
- [[modules/overmap]] — placement, docking, helm trader and rumor readouts, `ship.pending_rumors`
- [[modules/teams]] — `mind.ship_teams` maps an offender or buyer to ships
- [[modules/weapons_bench]] — schematics sold here; the imprinter lives in this folder
- [[modules/player_outposts]] — reuses berths, elevator and the shop framework; outpost deeds are sold at Halcyon and Quartermain
- [[modules/cyberware]] — Splice's ripperdoc stall at the Undertow
- [[modules/colosseum]] — its armory reuses `/datum/outpost_shop`
- [[modules/voice_barks]] — trader speech
- [[plans/trader-outpost]] — original plan

## Status & known issues

- Status: alpha. Large and still moving (aggression rules, turret targeting, hazard protection and admin controls all changed in 09-2026).
- Design rules to keep:
  - Voucher-paying buybacks may only buy loot no ship can manufacture (natural bluespace uses `match_subtypes = FALSE` because the artificial subtype is printable).
  - Voucher prices are never discounted by favor.
  - Diner plates get `TRAIT_FOOD_CHEF_MADE` from `TRAIT_SOURCE_OUTPOST_KITCHEN`; buybacks and cook contracts reject that source so food cannot be bought and sold back to the same counter.
- Porting traps for outpost turrets: a turret with no installation must set `uses_stored = FALSE` or `process()` kills itself; never put `FACTION_NEUTRAL` in the turret faction, because players' default faction is "neutral".
- [ ] Outpost interiors are generated from ascii2dmm plan files kept outside this repository. TODO: needs human input on where other developers should find or edit those plans.
- [ ] Trader lines, stock ranges, buyback payouts, rental fee and contract pay bands are first-pass numbers.
- [ ] Loiterers stuck behind closed doors cannot path out; wander behaviour has not been watched for a full round.
- [ ] Contract offers are shared first-come between docked ships; there is no per-ship rotation.
- Last meaningful change: 2026-09-18

## Ideas / future work

- **Fabrication rental** — a lathe or exosuit fab kiosk non-owning crews pay per print. Needs a cost model first.
- **Fast-travel beacon / hyperspace anchor** — set an outpost as a cheap warp-back point. Cross-cutting with [[modules/overmap]]; see [[Ideas]].
- Trader location on voucher examine.
- Rotating discounts beyond the single daily special.

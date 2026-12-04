---
name: Trade
description: Trade vouchers and the three trader outposts. Permanent sanctuary markets with trader NPCs, shared stock, a sell-back ledger, contract boards, charts, crew reputation, hangar berths and a wanted-star security squad (see outpost_police).
type: feature
status: alpha
category: economy-supply
related: [Loot-economy, modules/missions, modules/overmap, modules/teams, modules/weapons_bench, modules/player_outposts, modules/outpost_police, plans/trader-outpost]
last-touched: 2026-11-11
---

# Trade

> Earn vouchers doing dangerous work, fly to a permanent outpost, and spend them on gear the cargo console will never sell you. Start a fight there and the security squad arrests you, then shoots you, and at four stars your crew stops being served at that outpost.

> [!warning] Balance PR #488 (feature/balance, unmerged as of 2026-10-18) changes this module
> - **Weapons checkpoints** (`outpost_checkpoint.dm`, `outpost_checkpoint_guard.dm`, `outpost_trespass.dm`): every
>   entrance goes through a guarded scan chamber (interlocked doors, recursive scan of people, bags, implants and floor
>   items; smuggler's satchels still hide), a one-way exit and free rental lockers. Guards (Hollis, Ruck, Brick) sell a
>   1,000 cr, 20-minute permit kept per mind. Forcing the inner door (20 s, alarm), firing a gun, or holding one 2 s
>   inside without a permit is a crime for the security squad (see [[modules/outpost_police]]; it replaced the turret flag and the 30 min refusal). Guns
>   bought or paid out inside come sealed. G5's single-tile scanners are gone.
> - **Imprinter and schematics removed** (`blueprint_imprinter.dm`, `weapons_bench/blueprint.dm` deleted).
> - **Prices**: a 165-edit pass (`data/balance-plan/prices/apply.json` in the balance worktree); raw cores 8k/10k/12k,
>   charts 4k/5k/6k; named ruin charts still build a fresh vault per purchase.
> - **Accounts**: purchases and sales use the selected crew ship's account (sales fall back to the ID account).
> - **Back rooms and stock gates** use the crew's one reputation number (`trader_favor.dm`). Trader favor and its
>   discounts are gone. Locked goods say what they need: "Needs 11 reputation."

## Overview

The trade module is the "certainty channel" of [[Loot-economy]]. One trader outpost sits in each zone band. Each sells fixed-price, limited-stock goods for **trade vouchers** and/or credits, buys selected loot back, and posts contracts. Vouchers come from dangerous content and are never sold for credits.

Outposts are sanctuaries by construction, not by rule. Their turfs and fixtures are indestructible, the traders are godmode NPCs, and violence is answered by a security squad of real human NPCs (see [[modules/outpost_police]]): arrests at one and two stars, lethal force from three, and at four a trade embargo on every ship the offender crews for, at that outpost only.

| Outpost | Zone | Main trader | Stalls | Notable extras |
|---|---|---|---|---|
| Waystation Halcyon | green | Barnaby (general store) | Roux (Chowder Pot diner), Fern (Potting Shed), Pike (Bait & Tackle) | fishing pond, hydroponics, neural imprinter, mechanic loiterers |
| Quartermain Depot | yellow | Sarge (outfitter) | Boffin (Skunkworks), Wick (The Rig Bay, MOD suits and exosuits), Ratchet (Back Bay street ripperdoc, own Chrome Cradle) | MOD fitting bench, rental stash lockers, neural imprinter, dockhand loiterers |
| Undertow Exchange | red | Vex (black market) | Dram (Dregs bar), Sawbones (Patch-Up Clinic), Splice (Chop Shop ripperdoc) | off-duty pirate loiterer |

Every interior has a free med alcove (stocked first-aid closet and an indestructible sleeper usable from inside), a hangar elevator lobby, a security station (cells, property lockers, desk), a morgue and a janitor closet. Traders and checkpoint guards are killable human NPCs; a shop is open only while its keeper stands at the counter.

## How it works

- **Vouchers** (`voucher.dm`) — `/obj/item/stack/trade_voucher`, a physical stack, honored at any outpost. `count_trade_vouchers()` and `consume_trade_vouchers()` read the buyer's whole inventory. Missions pay them through `voucher_count`.
- **Placement and loading** (`outpost.dm`) — `SSovermap.setup_trader_outposts()` places one outpost per zone band and pre-loads each interior at init. `/obj/structure/overmap/trader_outpost` never moves, unloads or respawns. `load_level()` loads the zone's `/datum/map_template/trader_outpost/*` into a turf reservation, then `link_interior_machinery()` wires traders, airlocks and elevator panels to the outpost and applies `/datum/element/outpost_property` to every placed machine and structure. `GLOB.trader_outposts` lists them for the helm readout, holocalls, missions and zone code.
- **Traders** (`trader_npc.dm`) — `/mob/living/basic/outpost_trader`: godmode, indestructible, immovable. Click for a radial: Trade, Talk and (main trader only) Contracts. `shop_type` null means the main shop; a typepath means a vendor stall, created lazily by `outpost.get_shop()`. Trade and Contracts open `TraderShop` and `OutpostMissionBoard` through two `/datum/outpost_trader_ui` facet datums, so both windows can be open. Lines come from the shop's `trader_lines` (`TRADER_LINE_*`), spoken with a voice bark pack. Setup has two paths: dock-time loads run `setup_from_shop()` during linking; roundstart pre-loads defer to the mob's own `Initialize`.
- **Shops and SKUs** (`shop.dm`, `shop_catalog_*.dm`) — `/datum/outpost_shop` holds shared per-round stock. Shelves: core (`sku_types`, always), rotating (`rotating_pool`, limited), rare (`rare_pool`, one unit), favor (back room), plus a chart shelf dealt from `chart_pool`. One credit SKU per round is on special (15 to 30% off). Prices are `price_vouchers` and/or `price_credits`; `/datum/shop_sku/barter` takes an item in hand instead. Credits are charged to the buyer's ID account. Every 22 minutes (`OUTPOST_RESTOCK_INTERVAL`) `convoy_restock()` tops up core stock, replaces one sold-out rotating slot, rerolls the special, relaxes buyback demand and notifies berthed ships. A core line with `convoys_per_unit` above 1 waits that many convoys per delivery while short (the Clinic's arm weapons use 3, about 66 minutes). Wick's MOD bench reads the same reputation gates through `zone_permission` on its upgrades (`modsuit_bench.dm`: reinforced 4, composite 11).
- **The Rig Bay (Wick's exosuits)** (`rig_bay/`, branch `feature/rig-bay-shop`, not playtested) — `/obj/structure/rig_bay_stand` hangs one real mech on chains (`RIG_BAY_HANG_LIFT` 4 px) and owns one `/datum/shop_sku/rig_bay_mech/*` line on the suit fitter's shop, named "[mech], bay [n]", stock 1 while hanging. The outpost link loop calls `stand.link_outpost()`, which registers it with `shop.attach_stand()` and deals the first mech. Pools are `/datum/shop_rotation/rig_bay/work` and `/combat` (`slots = 0`, listed in `rotations` so the gear catalog sees them); `pick_one()` prefers a type no other stand of that pool shows. `/datum/component/rig_bay_clamp` blocks entry (`COMSIG_MECHA_TRY_ENTER`, sent from a chained `mob_try_enter` override in `rig_bay_mecha.dm`), tools, every item interaction, moves, teleports, EMP and damage, and clears AI/MMI/beacon control; hits still count as aggression via `register_outpost_property_hit()`. Buying runs the base `try_purchase()`; the SKU's `dispense()` calls `stand.release_mech()` (refunds credits, vouchers and the crew cap if that fails). Release swaps the clamp for `/datum/component/rig_bay_hold`: only the buyer's crew can enter or load an MMI/AI card, the empty unarmed mech is indestructible only on secured concourse turfs, a weapon arriving in its contents (`COMSIG_ATOM_ENTERED`, any fitting route) drops that for good, and the hold ends off trader outpost ground or after `RIG_BAY_HOLD_TIME` (20 min). `suit_fitter/convoy_restock()` calls `restock_stands()`: an empty stand counts convoys to its pool's `convoys_per_refill` (work 1, combat 2), deals with the beam-in, and retries every 10 s while its tile is blocked. A sold mech left on its stand blocks the refill. Caps: Gygax 2, Durand 1 per crew. Ship saves exclude stands and never keep vehicles. Arms, ammo and fittings are ordinary `rig_bay_gear` SKUs (yellow arms on the 4-slot `rig_bay_arms` rotation). Whole mechs are rated in the gear catalog's `exosuits` category. Animations (`animate_release`, `animate_beam_in`, `apply_hang_pose`) are instant defaults until the visuals package overrides them. Wick's routine (`rig_bay_wick.dm`): on master he is the basic-mob trader with his own AI controller; on the outpost-police branch (and the lockup branch) he is the human trader `/mob/living/carbon/human/npc/ambient_npc/outpost/trader/suit_fitter`, whose `pick_activity()` walks him back to the counter, takes a `/datum/ambient_activity/rig_bay_job` when one is due and nobody wants him, and otherwise minds the counter. A player in the bay within 3 tiles of him or his counter, or with his shop window open, ends the job and sends him back; his shop is shut while he is on the floor, as for any keeper off their counter. Not playtested.
- **Sell-back ledger** (`shop_buyback.dm`) — `/datum/shop_buyback` entries with per-round shared demand. Goods are taken from anywhere in inventory, singly or in bulk. Credits go to the ID account; voucher payouts land in hand.
- **Contracts** (`outpost_missions.dm`, `outpost_quests.dm`) — each main trader keeps 4 posted offers (`OUTPOST_SHOP_OFFER_COUNT`): supply requests (`/datum/mission/outpost_supply`), salvage orders, kill contracts and courier runs (a sealed freight pod that only opens at another outpost). Halcyon adds angler and cook requests; the Undertow adds drug runs. Pay is a bundle of the shop's own goods sized to a credit target by difficulty (`roll_contract_reward()`); any shortfall is paid in vouchers; hard contracts lead with an `exclusive_rewards` item no shelf sells. Accepting uses the normal mission pipeline via `mind.ship_teams`. Turn-in at any trader or the ship's own mission pad.
- **Charts and rumors** (`shop_catalog_charts.dm`, `rumor_charts.dm`) — every outpost deals from the same zone-mixed `chart_pool`, so any counter can sell intel on any band. Star charts chart a whole band (green 1200 cr, yellow 2400 cr, red 2 vouchers). "Word on the lanes" (1500 cr) marks one uncharted ruin anywhere. Ten ruin charts each name a rare ruin (`/datum/map_template/ruin/space/rare/*`, `voidcrew/datums/ruins/rare_space.dm`) that never seeds naturally. Buying one uploads a sealed `/datum/rumor_chart` to the ship; the helm's reveal button spawns the ruin in the chart's band, gold-marked, and adds a waypoint. Each purchase reveals a fresh encounter; named tips restock on convoys.
- **Anomaly cores and charts (Boffin)** (`shop_catalog_outfitter_vendors.dm`, `anomaly_charts.dm`) — Boffin is the only store source of anomaly cores; the nine tg raw-core cargo crates are hidden (`voidcrew/modules/cargo/anomaly_packs.dm`). Two weighted rotation shelves (`/datum/shop_rotation` in `shop.dm`, 2 slots, stock 1, sold-out slots swap at convoy restock, weights 6 / 3 / 1): raw cores at 25k / 30k / 35k and anomaly charts at 12.5k / 15k / 17.5k, banded flux/grav/hallucination/pyro, bioscrambler/ectoplasm/dimensional, bluespace/vortex. Normal favor and specials apply; contracts never pay them out. A chart puts a sealed rumor on the buying hull; reveal points at a planet or a fresh unloaded derelict, and the anomaly only spawns when that hull docks there (never on reveal, never for another ship). If the site is deleted first, the chart goes back to sealed.
- **Crew reputation** (`trader_favor.dm`, `favor_uniques/`, on `feature/balance`) — one number, `reputation`, on `/datum/voidcrew_crew_record`, shared by the crew's hulls and kept across hull losses. Steps at 4 / 11 / 22 (`REPUTATION_STEP_*`) give the `ZONE_PERMISSION_*` values that catalogs, research and contracts read through `get_zone_permission()`. Every job on either board pays through a single-claim receipt: easy, medium, hard pay 1 / 2 / 3, and jobs flagged `safe_work` always pay 1 (see [[modules/missions]]). Criminal bounties, lairs and pirate ship bounties pay too; player-posted bounties do not. `reputation_worth()` is the one ceiling check: green work stops at 4, yellow at 11, red has no ceiling. A targetless job counts in its posting zone (`quote_zone`, or the posting outpost's zone), green if unknown. Reputation never changes a price. Headers show `Reputation: 7 (next at 11)`, job cards `Reputation +N`, and locked goods "Needs 11 reputation." Back-room limits stay at 3 per crew per round of each unique (`favor_unique_purchases`, `SHELF_FAVOR`; the names are historical). Uniques: Barnaby — Pike's ledger (remote buyback), field contract pad, freight beacon; Sarge — skunkworks cell, fitter's gauntlets, prototype maneuvering harness; Vex — insurance implant, the Quiet Word pistol. Before `feature/balance` this was per-ship trader favor with 5 / 10 / 15% discounts and a three-zone reputation with per-family caps; all of that is removed. Supply requests refuse goods bought from a trader (`is_trader_good()`), so reputation can't be bought.
- **Security** (`outpost_security.dm`, `outpost_checkpoint.dm`) — the lethal turrets (`/obj/machinery/porta_turret/outpost`) and the three-strike mark system are gone. `register_aggression()` on the outpost and `GLOB.outpost_pvp_enforcement` (the signal watcher that catches attacks between two minded mobs when the victim stands on a protected turf, with the 2-minute self-defence exemption) now feed one crime intake, `outpost.police.report_crime()`, covered in [[modules/outpost_police]]: wanted stars, witnesses, arrests, jail, lethal response and the embargo. `is_user_barred()` still returns the verdict for shops and checkpoints and now asks the police datum; a 4-star embargo covers that outpost only and has no payment route. `is_trader_outpost_protected()` is checked by upstream hazard code (VOIDCREW edits in explosions, singularity, tesla ball and bag of holding code): since decision 38 a blast at an outpost runs as normal for people, loose items, placed things and docked ships' machines, while the outpost's own turfs (template footprint and hangar reservations) skip their `ex_act` (the `EX_ACT` wrapper) and `/datum/element/outpost_property` cancels `COMSIG_ATOM_PRE_EX_ACT` and sets `PREVENT_CONTENTS_EXPLOSION_1`; people the blast catches there are reported as attacked by the bomber (projectile firer, else the explosive's `fingerprintslast`) through `on_outpost_bombing()`; singularities or energy balls that reach a protected turf are deleted (`neutralize_trader_outpost_hazard()`) or cannot form there. Loiterers are godmode squatters: attacking them is not aggression. The checkpoint gate can be emagged for three minutes (see [[modules/outpost_police]]).
- **Hangar berths and elevator** (`outpost_hangar.dm`, `outpost_elevator.dm`) — docking allocates a `/datum/outpost_berth`: its own turf reservation with `outpost_hangar.dmm`, a landing rect sized to the reserve-dock limits, and an elevator alcove. Max 6 berths per outpost. A berth whose ship never lands frees itself after 45 s. (Standard berths are generated from `/datum/outpost_berth_layout` plus the fixed exit strip `outpost_berth_strip.dmm`; `outpost_hangar.dmm` is no longer loaded.)
- **Berth shipyards** (`outpost_shipyard.dm`, branch `feature/trader-ship-bays`, stacked on the ship-saves PR #491) — the exit strip carries a `/obj/machinery/computer/ship_checkpoint`, so every trader berth has the player-outpost shipyard console with both tabs (Saved ships, New ship). No docking fee. A save is made from the berth the ship is in. A load or order claims a fresh berth slot at once (`reserve_rebuild_bay()`, `rebuild_owner`, `ground_on_build`), loads the hidden copy into a temporary turf reservation (`checkpoint_construction.source_reservation`), then builds the berth sized to the loaded hull (`prepare_rebuild_bay()`) and drones deliver from the elevator alcove. The 6-berth cap is shared with docking ships; a full outpost refuses ("Every berth is taken."). Embargoed ships and marked aggressors are refused (`shipyard_refusal()`). Only the builder can ride the elevator to a berth under construction. Player outposts and the Colosseum load the same strip but delete its console (`keeps_shipyard_console()`). Teleports into a hidden copy are refused (`in_shipyard_copy()`, from `outpost_zone_teleport_refused()`). The hangar elevator panel teleports everyone in a 3x3 alcove between the concourse (floor 0) and berth floors after 3 s; the UI stars the viewer's own ship. Player outposts reuse this berth and elevator code.
- **Amenities** (`outpost_amenities.dm`, `modsuit_bench.dm`, `blueprint_imprinter.dm`) — med alcove kit, rental stash lockers at Quartermain (150 cr, yours for the round, tool- and emag-proof), flavor loiterers (now with an ambient work routine, see Status), the MOD fitting bench (install modules, buy upgrades and servicing, paint), and the neural schematic imprinter (see [[modules/weapons_bench]]).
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
- `voidcrew/modules/trade/trader_favor.dm`, `favor_uniques/` — crew record, reputation and back-room items
- `voidcrew/modules/trade/outpost_security.dm` — PvP watcher, airlocks, `outpost_property` element, hazard protection (turrets and strikes removed; see [[modules/outpost_police]])
- `voidcrew/modules/trade/outpost_hangar.dm`, `outpost_elevator.dm` — berths and elevator
- `voidcrew/modules/trade/outpost_amenities.dm`, `modsuit_bench.dm`, `blueprint_imprinter.dm` — amenities
- `voidcrew/modules/trade/rig_bay/` — Rig Bay stands, mech and gear SKUs, clamp and hold components, mech entry hook; defines in `voidcrew/_DEFINES/rig_bay.dm`
- `voidcrew/modules/trade/planetary_goods.dm`, `voucher.dm` — trade goods and vouchers
- `voidcrew/_DEFINES/trade.dm` — embargo, strike, berth, elevator, shelf, reputation and restock defines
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
- [[modules/cyberware]] — Splice's ripperdoc stall at the Undertow and Ratchet's street-chrome stall at Quartermain; their trade-in is the one ledger that buys back shop goods (`buys_shop_stock`)
- [[modules/colosseum]] — its armory reuses `/datum/outpost_shop`
- [[modules/outpost_police]] — the security squad, wanted stars, arrest and jail, massacre recovery, stick-up and gate emag; traders and gate guards are human NPCs there
- [[modules/voice_barks]] — trader speech
- [[plans/trader-outpost]] — original plan

## Status & known issues

- Status: alpha. Large and still moving (aggression rules, hazard protection and admin controls all changed in 09-2026; on the outpost-police branch the turrets and strikes were replaced, 11-2026).
- Design rules to keep:
  - Voucher-paying buybacks may only buy loot no ship can manufacture (natural bluespace uses `match_subtypes = FALSE` because the artificial subtype is printable).
  - Reputation never changes a price. Only specials do, plus the planet peddler's own thanks for ambush help (`/datum/outpost_shop/vendor/peddler/get_discount_pct`).
  - A planet peddler's pack holds one weapon from its planet's zone, kept on the site's data so a returning caravan can't reroll it (`/mob/living/basic/ambient_npc/planet/peddler/proc/load_weapon()`). Credits only, no reputation.
  - Diner plates get `TRAIT_FOOD_CHEF_MADE` from `TRAIT_SOURCE_OUTPOST_KITCHEN`; buybacks and cook contracts reject that source so food cannot be bought and sold back to the same counter.
- Porting trap from the removed outpost turrets (still true for any new turret): a turret with no installation must set `uses_stored = FALSE` or `process()` kills itself; never put `FACTION_NEUTRAL` in a turret faction, because players' default faction is "neutral".
- [ ] Outpost interiors are generated from ascii2dmm plan files kept outside this repository. TODO: needs human input on where other developers should find or edit those plans.
- [ ] Trader lines, stock ranges, buyback payouts, rental fee and contract pay bands are first-pass numbers.
- [x] (2026-09-28) Loiterers now have an ambient work routine (`/datum/component/outpost_ambient_worker`, defined in `voidcrew/modules/player_outposts/outpost_ambient_work.dm` and shared with player-outpost ship bay droids, see [[modules/player_outposts]]): they wrench, weld, haul, wipe and pour within a room found by BFS from their spawn tile, only while a living player is nearby. Wander/path-out behaviour specifically has still not been watched for a full round.
- [ ] Contract offers are shared first-come between docked ships; there is no per-ship rotation.
- [ ] Berth shipyards (2026-11-10) are compiled and covered by `voidcrew_trader_shipyard_berths`, but nobody has saved, loaded or ordered a ship at a trader outpost in a live round. A player could hold berths by queuing builds while the shared loader is busy. TODO: needs human input after a playtest.
- Last meaningful change: 2026-11-10, berth shipyard consoles at all three trader outposts. Earlier: 2026-09-28, loiterers given the shared ambient-work component.

## Ideas / future work

- **Fabrication rental** — a lathe or exosuit fab kiosk non-owning crews pay per print. Needs a cost model first.
- **Fast-travel beacon / hyperspace anchor** — set an outpost as a cheap warp-back point. Cross-cutting with [[modules/overmap]]; see [[Ideas]].
- Trader location on voucher examine.
- Rotating discounts beyond the single daily special.

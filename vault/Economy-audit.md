---
name: Economy audit
description: The round economy measured end to end (2026-07-28) — every credit and voucher faucet against every sink, priced against the cargo console's own CARGO_CRATE_VALUE anchor. Headline — cargo, the designated baseline, is functional on 1 of 49 ships; the trader ledger pays more for a gun than cargo charges for one; and a ship atmospherics rig out-earns the entire mission voucher faucet by 5x.
type: audit
related: [modules/cargo, modules/trade, modules/missions, Loot-economy, Shopkeep-audit, Missions-audit, Gas-economy, Progression]
last-touched: 2026-07-28
---

> [!note] Snapshot
> Snapshot. Out of date: player ships now start with 1000 cr of commissioning funds (`starting_credits` in `voidcrew/modules/overmap/code/modules/overmap/ship.dm`), the cargo console is mapped on many more hulls and modules, and the store module is gone. Notes below that call work uncommitted or unbuilt are out of date: it shipped to master in #123 (2026-09-07). Current behaviour: [[modules/cargo]], [[modules/trade]].

# Economy audit

> Measuring the actual round economy against [[Loot-economy]]'s intent. Every faucet and sink was enumerated from live code on branch `antag-dispersal`, then priced against the cargo console's own anchor (`CARGO_CRATE_VALUE = 200`). Read alongside [[Shopkeep-audit]] (is each SKU worth buying?) — this doc asks the other half: can players afford it, and where does the money come from?

All numbers verified against live code, 2026-07-28.

---

## 0. Method

1. **Enumerated every faucet.** `grep "adjust_money("` across `voidcrew/` returns 9 credit sources and 3 sinks. That is the complete set — there is nothing else.
2. **Parsed the full catalogue.** 412 `/datum/shop_sku` and 60 `/datum/shop_buyback` definitions across the 9 shops, scripted into a price table.
3. **Cross-referenced cargo against traders.** All 348 `/datum/supply_pack` definitions were matched against every buyback `item_path` (respecting `match_subtypes`) to find buy-low-sell-high loops.
4. **Modelled throughput.** Mission board weights × value bands × zone multipliers × the 3-concurrent / 30-min / free-reroll structure.

### The frame

Ships start at **0 credits**. `voidcrew/edits/subsystem/economy.dm` sets `roundstart_paychecks = 0` and `budget_pool = 0`; `/datum/bank_account/ship/New()` grants nothing. Crew IDs are all rebound to `ship_account` (`ship.dm:794`), so credits are one shared crew budget — buyback payouts to a crewman's ID land in the ship's pot, same as mission pay.

There is **no recurring drain of any kind**. No fuel cost, no repair cost, no docking fee, no upkeep. Every sink in the codebase is a one-time purchase. The economy is a monotonically rising line with a hard zero at minute 0.

---

## 1. Cargo is the right price anchor and the wrong baseline

[[Loot-economy]] calls cargo "the baseline — ordinary guns via the existing cargo console; low tier, **always available**." It is not.

| | count |
|---|--:|
| ship maps in `_maps/voidcrew/ships/` | 49 |
| with a cargo console | 6 |
| with a bank machine | 3 |
| **with both** | **1** (`ship_meta.dmm`) |

The console hard-requires a linked bank machine: `ui_data` bails with `NO BANK ACCOUNT CONNECTED`, and `buy()` dereferences `bank_account_holder.synced_bank_account` directly. The link is a multitool buffer copy from a physical `/obj/machinery/computer/bank_machine` on the ship.

Recovery paths are asymmetric and both bad:

- **Bank machine** has a `/datum/design/board/bankmachine` — researchable, needs a protolathe (9 of 48 ships).
- **Cargo console** has **no `/datum/design` at all**. It is not researchable, not printable, not purchasable. On the 43 ships with no mapped console, cargo can never be opened.

So five of the six cargo-console ships boot with a dead terminal, and the rest of the fleet has no cargo channel whatsoever. Meanwhile `exports.dm` — the sell side — works on any ship, because it runs off the cargo *shuttle*, which every ship can call.

**Cargo remains the correct unit of account.** `CARGO_CRATE_VALUE = 200`, `CARGO_MINIMUM_COST = 1.4×` (unit-tested against infinite profit), and voidcrew's own stated export rule in `exports.dm:4` — *"Export values are approximately 1/4 of purchase cost to prevent arbitrage."* That 4:1 buy/sell spread is the only explicit economic law in the codebase. Section 3 is about what happens where it was never applied.

---

## 2. The complete ledger

### Faucets

| # | Source | File | Rate |
|---|---|---|---|
| 1 | Mission credit reward | `_missions.dm:777` | 400–3 500 base × 1 / 1.7 / 2.6 by zone |
| 2 | Cargo export (`sell()`) | `purchasing.dm:107` | ~25 % of purchase; market mats decay as you sell |
| 3 | Outpost buyback | `shop_buyback.dm:195` | 15–500 cr, demand-capped, restocks every 22 min |
| 4 | Shuttle-loan bonus | `cargo_shuttle.dm:88` | event-gated, one-shot |
| 5 | NPC bounty payout | `bounty.dm:351` | occasional |
| 6 | Player bounty | `player_bounty.dm:298,358` | ship-to-ship transfer, net zero |

### Sinks

| Source | File | Kind |
|---|---|---|
| Cargo purchase | `purchasing.dm:36` | one-time |
| Outpost SKU / rumor chart | `shop.dm:456`, `rumor_charts.dm:160` | one-time |
| Neural imprinter, MOD bench | `blueprint_imprinter.dm:278`, `modsuit_bench.dm:478` | one-time |
| Locker rental (150 cr), outpost advert | `outpost_amenities.dm:104`, `outpost_management.dm:240` | one-time |
| Pirate siphon / extortion | `pirate_siphon.dm:325`, `pirate_negotiation.dm:385` | antag event, not systemic |

### Throughput vs. cost

Mission board: 5 offers, 3 concurrent, 30-min timer, **60-second free reroll**, **no abandon penalty** (`_missions.dm:362` — "No penalty, mission is just removed").

| Play pattern | Income |
|---|--:|
| Take what's offered, yellow zone | ~14 800 cr/hr |
| Pick your offers, yellow zone | ~18 500 cr/hr |
| Reroll until a red prospect_stake, red zone | **~60 800 cr/hr** |

| What credits buy | Cost | Time to afford (optimised) |
|---|--:|--:|
| Black-market pistol + suppressor + mag + C4 | 1 450 cr | 1 min |
| Advanced MODsuit + 3 modules | 3 000 cr | 3 min |
| One crewman fully combat-kitted | 3 150 cr | 3 min |
| 4 armed heavy missiles | 3 200 cr | 3 min |
| **Whole 5-man crew combat-kitted** | **15 750 cr** | **16 min** |

The entire credit-priced catalogue across all nine shops, at `stock_max`, is 477 680 cr — but no crew needs more than ~20 k. Credits stop being a constraint roughly 20 minutes into a round.

---

## 3. Findings

### F1 — The gas window prints vouchers (severity: critical)

`shop_buyback.dm:13` states the balance rule outright: *"entries that pay VOUCHERS must only ever buy loot that can't be manufactured aboard a ship."* Vex's gas window breaks it.

| SKU | Pays | Demand | Per 22-min restock |
|---|--:|--:|--:|
| `exotic_gas/pluoxium` | 1 v | 3–5 | up to 5 v |
| `exotic_gas/nitrium` | 1 v | 3–5 | up to 5 v |
| `exotic_gas/hypernoblium` | 2 v | 2–3 | up to 6 v |

Threshold is `required_moles = 200` in one tank. **Pluoxium and nitrium are both ordinary atmospherics recipes:**

- Pluoxium — CO₂ + O₂ + trace tritium (`reactions.dm:579`). Inputs are free on any ship.
- Nitrium — tritium + nitrogen + BZ above `NITRIUM_FORMATION_MIN_TEMP` (`reactions.dm:629`). Needs a real setup, but is standard ship industry.

Hypernoblium is legitimately hard and can stay. The other two give a competent atmos tech **up to ~19 v per 22 min ≈ 52 v/hr** without leaving dock — against an intended mission faucet of ~8 v/hr. A full red-zone kit is 12–20 v per the [[modules/trade]] ledger, and the entire voucher catalogue across all shops is 575 v.

Compounding it: `gas_harvest` missions pay **2 000–2 800 cr + 1 v** for pluoxium/nitrium asks (×2.6 in red = up to 7 280 cr + 2 v), and never check that the gas was scooped rather than synthesised.

### F2 — The trader buys guns for more than cargo sells them (severity: critical)

Vex's fencing entries are typed at the top of the gun tree with `match_subtypes` defaulting on:

- `hot_iron` → `/obj/item/gun`, 300 cr, demand 3–6
- `hot_iron_energy` → `/obj/item/gun/energy`, 450 cr, demand 2–3

Sarge carries the same shape at 200 / 350. `matches()` validates only `ABSTRACT` and `HOLOGRAM_1` — there is no check on whether the gun works, is loaded, or is a toy. Cross-referencing all 348 supply packs:

| Cargo pack | Cost | Contents | Sells for (per restock) | Profit |
|---|--:|---|--:|--:|
| **Foam Force Crate** | 400 cr | 8× `/obj/item/gun/ballistic/shotgun/toy` | 1 500–3 000 cr | **+1 100 to +2 600** |
| **Laser Tag Crate** | 400 cr | 6× `/obj/item/gun/energy/laser/{red,blue}tag` | 1 600–2 750 cr | **+1 200 to +2 350** |
| Disabler Crate | 600 cr | 3× `/obj/item/gun/energy/disabler` | 900–1 350 cr | +300 to +750 |
| Lasers Crate | 800 cr | 3× `/obj/item/gun/energy/laser` | 900–1 350 cr | +100 to +550 |

A 400 cr crate of children's toys is a 6× money multiplier, repeatable every 22 minutes at every outpost. This is exactly the failure `CARGO_MINIMUM_COST` exists to prevent — the unit test guards cargo against itself, but nothing guards cargo against the trader ledger.

The root cause is that `exports.dm`'s 4:1 rule was never applied when the buyback ledger was written. Buybacks were priced by feel against loot value, without checking cargo's price for the same type path.

Ore buybacks are fine by comparison and show what right looks like: gold ore pays 300 cr against a ~100 cr cargo export, uranium 300 against 80 — a 3× premium on something cargo cannot sell you at all.

### F3 — The mission board has no opportunity cost (severity: high)

`MISSION_REFRESH_COOLDOWN` is 60 seconds and `force_refresh_ship_missions()` is free and unlimited — it deletes all 5 offers and rolls 5 new ones. Abandoning an accepted mission is also free.

Consequences:

- There is no reason to ever accept a green `exploration` (400–700 cr) when a minute of rerolling can surface a red `prospect_stake` (5 720–7 800 cr + 4–5 v). The spread between best and worst offer is **11×**.
- Zone multipliers (×2.6 red) are applied from `target.get_zone_type()` regardless of whether the mission involves danger. A red-zone `survey` — fly there, scan two nebulas — pays 2.6× for no combat. Zones gate PvP, not PvE difficulty ([[Progression]]), so the multiplier is paying for travel time and the *possibility* of being jumped, not for risk taken.
- 3 concurrent × free reroll × no failure penalty means the board is a slot machine with no downside.

### F4 — Income is uncapped, sinks are one-time (severity: high)

No recurring cost exists anywhere. Once a crew clears ~20 k credits — roughly 20 minutes of deliberate play — credits stop meaning anything for the remaining round. Everything downstream (rumor charts at 200–800 cr, locker rental at 150 cr, ship ordnance at 400–800 cr) is priced for an early-round economy that has already ended.

### F5 — The cold start is inverted (severity: medium)

Minute 0 is maximum scarcity: 0 credits, no vouchers, and — on 48 of 49 ships — no cargo console. The crew must complete a full mission cycle before any purchasing channel opens. By minute 30 they can buy essentially anything. The difficulty curve of the economy runs backwards relative to the crew's capability curve.

### F6 — "Credits" means two different things (severity: low, but a live footgun)

`GLOB.ship_economy_db` / `player_ship_credits` is a **persistent per-ckey meta-currency** for the old store loadout (removed in #123) and [[modules/ship_upgrades]] selector. It is unrelated to the in-round `ship_account` balance and shares the name. `admin_verbs.dm:62` (`add_credits`) touches the meta-currency, not the round budget — worth renaming before someone grants the wrong one.

---

## 3a. What shipped (2026-07-28, uncommitted, not playtested)

Author decisions on the plan below, applied the same day. Compile note: 175 errors, all `.dmi` resource-lock artifacts from a running local server holding the `.rsc` — **zero errors in any edited file**. No playtest yet.

| Change | Files |
|---|---|
| Gas window → **credits only**. Pluoxium/nitrium 1 v → 300 cr; hypernoblium 2 v → 1 200 cr. Vouchers are for missions and danger. | `shop_catalog_black_market.dm` |
| **Gun buybacks deleted outright** — Vex's `hot_iron` + `hot_iron_energy` and Sarge's `salvage_ballistics` + `salvage_energy`. Not re-priced; removed. Sarge's two went with them because they ran the identical toy-crate exploit. `salvage_armor` stays (pays 150 against cargo's 200/vest). | `shop_catalog_black_market.dm`, `shop_catalog_outfitter.dm` |
| `MISSION_REFRESH_COOLDOWN` 60 s → **5 min** | `_DEFINES/missions.dm` |
| **265 prices raised** on the Option-C curve | 8 catalog files + `colosseum_shop.dm` |

Repricing curve, by SKU `category`:

| Tier | × | Categories |
|---|--:|---|
| T0 flavour | 1.0 | Seed Rack, Grower's Supply, Galley & Comforts, Bait & Tackle, Aquarist Corner, The Apiary, Rods & Reels, Oddities, House Cellar, Top Shelf, Sundries, Back Room |
| T1 utility | 1.5 | Medical, Field Medicine, Pharmacy, Survival & EVA, Tools & Repair, Prospecting, Hull Stock, Fuel & Gas, Gadgetry, Environment Gear, Ship Sundries, Spare Parts, Utility, Cores & Power |
| T2 combat | 3.0 | Firearms & Ammo, Security Gear, Armor, Weapons, Combat Medical, Explosives, Infiltration, all MOD *modules*, Mobility, Visors & Sensors, Pit Kit, Armaments, Panoply |
| T3 top | 6.0 | MOD Chassis, MODsuits, Ship Systems, Ship Ordnance, Ship Retrofit, Power & Optics, Blueprints, Intel & Charts |

Result: median 350 → **800**, max 2 000 → **9 000**, median-to-max spread 5.7× → **11.2×**. Rounded to clean 50s above 200, 10s below.

Benchmarks at ~18 500 cr/hr (deliberate yellow-zone missions, post-cooldown):

| | before | after |
|---|--:|--:|
| one crewman combat-kitted | 3 150 cr (10 min) | 9 450 cr (31 min) |
| whole 5-man crew kitted | 15 750 cr (51 min) | 47 250 cr (153 min) |
| advanced MODsuit + 3 modules | 3 000 cr (10 min) | 13 500 cr (44 min) |
| 4 armed heavy missiles | 3 200 cr (10 min) | 19 200 cr (62 min) |
| a week of rations + meds | 560 cr (2 min) | 720 cr (2 min) |

**Not done, deliberately:** upkeep / recurring sinks (phase 4) — author is undecided and wants it left alone for now. Phases 3 and 5 also untouched.

### Watch items from the repricing

- ~~**MODsuit part-build is more expensive than buying assembled.**~~ **Fixed the same day — see § MODsuit build-vs-buy parity below.**
- **Rumor charts took the T3 multiplier**, so raid tips are now 1 200–4 800 cr (CSV Meridian 800 → 4 800). Defensible — a chart unlocks a whole vaulted ruin — but it is the single biggest relative jump in the catalogue and the first thing to revisit if charts stop selling.
- **Star charts** green/yellow went 200/400 → 1 200/2 400. If map intel feels overpriced, move Intel & Charts to T2.
- The **gas window is now a credit faucet**: at max demand, 300×5 + 300×5 + 1 200×3 = 6 600 cr per 22-min restock (~18 000 cr/hr) for a dedicated atmospherics operation. Comparable to mission income rather than dwarfing it, which is the intent — but it is the number to watch first in a playtest.

### MODsuit build-vs-buy parity (2026-07-28)

The two routes were never equivalent, and the repricing made the gap visible. Investigated and fixed.

**They do not produce the same item.** `pre_equipped` (`mod_types.dm:38`) auto-installs a standard core with a **super cell** plus a list of modules on init — civilian ships with storage/welding/flashlight, engineering with seven modules and pre-pinned magboots. The shell chain's last step (`mod_construction.dm:266`) does `new /obj/item/mod/control(drop_location(), external_plating.theme, null, core)` — a bare unit with the plating's theme, the core you inserted, and **no modules**. Wick's own SKU text notes the standard core ships empty.

**Building had no unique capability either.** Wick sells assembled suits in every theme he sells plating for, and cores come out with a wrench (`mod_control.dm:156`), so even the plasma-core build is reachable by buying assembled and swapping. The build path was strictly dominated.

**Fix — exact price parity per theme.** Shared frame + power is fixed at 5 400 cr (shell 1 600, helmet 750, chestplate 900, gauntlets 650, boots 600, standard core 700, cell 200); the theme premium lives entirely in the plating, which now carries its finished suit's voucher price too.

| Theme | Build | Buy |
|---|--:|--:|
| civilian | 7 200 cr | 7 200 cr |
| engineering | 7 200 cr + 1 v | 7 200 cr + 1 v |
| medical | 7 200 cr + 1 v | 7 200 cr + 1 v |
| security | 7 200 cr + 2 v | 7 200 cr + 2 v |
| atmospheric | 8 400 cr + 1 v | 8 400 cr + 1 v |

**Maintenance rule (comment is in the file):** if a suit's price moves, move its plating by the same amount or parity breaks. Frame parts and core/cell are shared and must not be tuned per-theme.

**Residual, deliberately left:** prices match, contents still do not. The assembled suit includes a super cell and its modules — roughly 2 550 cr of modules at Wick's prices for the civilian, far more for engineering. So buying is still the better deal for anyone who wants a standard loadout; building is now the equal-cost route to a *bare* suit you intend to kit out yourself at the fitting bench. Closing that gap too would mean dropping the frame set by roughly another 2 500 cr, which would make building strictly cheaper — a different decision than the one taken here.

---

## 4. Plan

Ordered by ratio of damage-fixed to work. Phases 1–2 are the ones that matter; 3–5 are design work that should wait for a playtest.

### Phase 1 — Close the two printers (small, mechanical, do first)

**1a. Retype the fencing buybacks.** The bug is the breadth of `/obj/item/gun`. Two options, not exclusive:

- Add `var/min_unit_value` to `/datum/shop_buyback` and reject anything whose cheapest cargo route undercuts the payout. Principled, but needs a price oracle.
- Simpler and sufficient: narrow the `item_path`s and add an `exclude_types` list mirroring `/datum/export`'s. Exclude `/obj/item/gun/ballistic/shotgun/toy`, `/obj/item/gun/energy/laser/redtag`, `/obj/item/gun/energy/laser/bluetag`, `/obj/item/gun/ballistic/automatic/toy` and the foam pistol.

Then re-price against the cargo anchor. Cargo's cheapest real gun is ~200 cr/unit (Disabler Crate). Applying the codebase's own 4:1 rule, `hot_iron` should pay **~75–100 cr**, not 300. Set the ceiling by rule: **no buyback may pay more than 25 % of the cheapest cargo acquisition cost for the same type**, and where cargo cannot supply the item at all (ore, fauna, ruin finds), the 3× premium already used for gold/uranium is the right band.

**1b. Cut synthesisable gases from the voucher window.** Drop `exotic_gas/pluoxium` and `exotic_gas/nitrium` to credits (~300–400 cr, matching their crafting effort) and leave hypernoblium as the only voucher gas. If nebula-scooped gas should stay a voucher route, the honest fix is a provenance flag stamped on the tank by the ram scoop, which `matches()` checks — more work, but it preserves the [[Gas-economy]] intent instead of deleting it.

**1c. Apply the same check to `gas_harvest` missions.** Either gate the pluoxium/nitrium asks behind the same provenance flag, or drop their voucher rewards.

**1d. Add a unit test.** `CARGO_MINIMUM_COST` already has one. Add a companion that walks every `/datum/shop_buyback` against every `/datum/supply_pack` and fails on any positive-margin loop. This class of bug will otherwise return the next time someone adds a SKU.

### Phase 2 — Give the mission board an opportunity cost

The goal is to make choosing a contract a decision. Cheapest effective changes, in order:

- **Raise `MISSION_REFRESH_COOLDOWN` from 60 s to ~5 min**, and reroll only *one* offer per refresh rather than wiping all five. Turns the board from a slot machine into a hand of cards.
- **Put a cost on abandonment** — the abandoned mission's slot stays empty until the next SSmissions fire, or a short board lockout. It needs to cost something.
- **Decouple the zone multiplier from pay for non-combat mission types.** `apply_zone_scaling()` applies ×2.6 uniformly. Survey and exploration should scale on distance, not zone band; combat types keep the full multiplier. One `var/scales_with_zone` on the mission base covers it.

### Phase 3 — Make cargo actually the baseline

The design says cargo is the always-available low tier. Make that true, then the price anchor in §1 has real force:

- Add a `/datum/design` for the cargo console board (it has none), or
- Map a bank machine onto every ship that already has a console — 5 one-tile map edits, fixes the immediate breakage — and decide deliberately whether the other 43 ships are *meant* to be cargo-less.

If cargo-less is intentional for small hulls, say so in [[Loot-economy]] and stop calling cargo the baseline; the outposts are then the real baseline and should be priced as such.

### Phase 4 — Introduce one recurring sink

The economy needs somewhere for late-round money to go. Not a tax — something that converts credits into capability continuously. Candidates, cheapest first:

- **Ammunition and consumables priced to be reordered**, rather than one-time kit purchases.
- **Hull repair as a paid service at outposts** — the drydock already exists conceptually in [[modules/ship_combat]]; charging for it makes combat cost money.
- **The deferred fabrication rental** from [[modules/trade]]'s idea list — per-print charges at outpost lathes.

Whichever is picked, it should scale with how much the crew is *doing*, so an active round drains as fast as it fills.

### Phase 5 — Fix the cold start

Once phases 1–2 land, income drops and minute 0 gets harsher. Give ships a small roundstart balance (~2 000–3 000 cr, one crate run or one crewman kitted) so the first decision is *what* to buy rather than *whether* the economy exists yet. This is deliberately last: it is only safe once the faucets are capped.

---

## 5. Open questions for the author

- Is cargo meant to be near-universal (phase 3) or a per-hull privilege? The answer changes whether outposts or cargo set the price floor.
- Should nebula-scooped gas remain a voucher route at all? The provenance-flag fix is real work; deleting the route is one line.
- Is ~60 k cr/hr actually wrong, or are the *sinks* too cheap? This audit assumes income is too high, but raising SKU prices 3–5× across the board is an equally valid answer and touches only data.

## Related

- [[Shopkeep-audit]] — the same catalogue judged on desirability rather than affordability
- [[Loot-economy]] — the design intent this measures against; § Vouchers and § Trader outposts
- [[Missions-audit]] — mission structure; this doc only measures its pay
- [[Gas-economy]] — the nebula/ram-scoop system F1 undermines
- [[modules/cargo]] · [[modules/trade]] · [[modules/missions]] — the three implementations

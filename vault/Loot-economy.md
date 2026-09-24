---
name: Loot & trade economy
description: Decisions — how high-tier gear enters the round: ruin drops, trader outposts (vouchers), cargo, and the blueprint→R&D→weapons-bench pipeline. All channels, all out.
type: design
---

# Loot & trade economy

> The "go all out" design: high-tier items are findable in ruins, buyable at traders, and craftable from blueprints — all three channels at once. Per-round resets make redundant paths robustness, not leakage. Implements the gear bucket of [[Antag-boons|Antag-extraction]] on the zone framework from [[Progression]].

## Principles

- **Power costs danger, not time.** Nothing top-tier is reachable through safe grind alone. Vouchers are never purchasable with credits; blueprints drop from guarded content or carry a trader premium; prints are locked behind R&D part nodes whose tree depth matches weapon rarity.
- **Budget per item, not per channel.** Tune "how many LMGs exist in a typical round, total," then split across drop rate, trader stock, and print cost. Don't tune channels in isolation.
- **The trader charges a certainty premium.** Guaranteed access is the expensive route; ruin finds are free-but-lucky; blueprints are mid-cost industry.
- **Guarded, not just located deeper.** High-tier ruin loot sits behind the megafauna / hazard / vault, never floor-scattered — this (plus print costs) is what stops a red-zone rush from fielding an LMG at minute 30. If a fresh crew survives red-zone content with starter gear, the zone is undertuned, not the loot table.
- **Zones gate PvP, not power** — an early jackpot can only be used on players who flew into rob/kill space.

## The four acquisition channels

1. **Ruin drops** — the gamble. Guns and gear found directly, with rarity tiers, behind guardian content. Zone-tiered via the planned loot-table scaling hooks.
2. **Cargo** — the baseline. Ordinary guns via the existing cargo console; low tier, always available.
3. **Traders** — the certainty. Vouchers + credits for high-tier finished goods, limited per-round stock. See § Trader outposts.
4. **Blueprints** — the industry. Found in ruins or bought at traders; feed the crafting pipeline below. Replication for the whole crew is the feature. **Scope (for now): only weapons NOT purchasable via cargo** — blueprints are exclusively the high-end channel.

Channels cross-feed: ruins drop vouchers (via missions), blueprints, and guns; traders sell guns, blueprints, and star charts; blueprint crafting runs through the crew's R&D and lathe infrastructure.

## Blueprint → gun pipeline

1. **Find or buy the blueprint** (ruin drop, or trader SKU for vouchers + cash). Physical item.
2. **Research the part node** in R&D — each blueprint has a matching techweb node that unlocks its specific part. Nodes live in the **existing R&D tree**, placed at depths matching the weapon's rarity (rare blueprint = deep node). A **second node, unlocked after the part node, unlocks the ammo** ([[modules/research]]).
3. **Print the part** on a standard protolathe. **The part node is THE locking mechanism behind prints** — material costs are ordinary lathe fare, not load-bearing. (Ore *types* are universal across zones; deeper zones may scale up ore *amounts*, but materials never gate prints.)
4. **Print ammo at the lathe** once its node is unlocked — deliberately cheap and uncomplicated.
5. **Craft the gun at the weapons bench** — a new machine. Insert the blueprint (stored inside, removable/**stealable**), add the part + other materials, bench assembles the gun.

Why the gates are shaped this way:

- The blueprint find is the jackpot moment; everything after is the crew's own deterministic production — no second scavenger hunt (rejected: ruin-found parts as a per-print requirement — double-RNG, deflates the find).
- The techweb node is the early-game clock: a minute-25 blueprint can't convert until the crew's research catches up to the node's depth. Pacing follows the existing R&D tree; rarity-based node placement is the tuning knob.

## Trader outposts

- **Static structures on the overmap, one-ish per zone, never move.** Different shop types per zone; the deep-zone black market sells syndicate gear (the "store half" decided in [[Antag-boons|Antag-extraction]]).
- **Invincible by construction:** indestructible turfs/machinery (CentCom-style mapping); the "trader" is a machine/hologram with personality, not a killable mob. Deterrent for aggression is economic — turrets plus a per-ship trade **embargo** — not HP.
- **Interior is sanctuary** even in red zones: neutral ground, fights happen on the commute and at the docks. Simplest enforcement is the same embargo lever.
- **Shopping:** fixed simple prices (vouchers + credits, or item-barter as its own SKU — no freeform mixed-payment UI), limited per-round stock, ~10 terminal interfaces against shared stock so multiple crews shop at once.
- **Shop-specific mission board** (stretch): trader missions reward an item for free; **rotating discounts** give crews a reason to re-visit.
- **Roaming NPC trader ships** (stretch/deferred): rare timed encounters carrying special or discounted stock — movement as urgency. Not the primary store; see [[modules/npc_ships]].
- **Multi-z docking — LANDED 2026-07-14 as dynamic hangar berths** (virtual-level variant: one turf reservation per docked ship, not literal z-stacking). Each berth is a pressurized hangar "floor" linked to the outpost concourse by a teleport elevator; berth is unloaded when the ship departs. See [[modules/trade]] § Docking is v2.

## Vouchers

- Earned from **certain mission rewards** — chiefly ruin missions ([[modules/missions]]): item recovery ("retrieve the black box"), proof-of-kill drops. Flag-planting deferred (needs new infra; everything else reuses the mission-pad pipeline).
- **Physical items** on purpose: stealable, ransomable, demandable as pirate tribute — they participate in the zone-PvP economy.
- **Never purchasable with credits** — they're the currency that can't be farmed safely.
- **Vendor-agnostic** (decided 2026-06-10): any trader outpost honors any voucher — no per-trader binding or denominations. Trader location display (mission listings, examine) is the outpost work's job, pulling from the real trader list once outposts exist.

## Navigation support (QoL track)

- **Helm waypoint readout** — `waypoints` list rendered as "Trader Vex — (34, 12), 18 units NE"; missions/vouchers push entries. Delta math already exists in `exploration.dm`; helm already reports live relative coords. No detection code needed.
- **Sensors & discovery** (later) — net-new radius scan for **static objects only** (`sensor_range` doesn't exist; `close_overmap_objects` is same-tile only). Discovered statics chart permanently; star charts sold at traders; home zone pre-charted, deep zones dark. R&D-upgradeable range. Detecting *moving* ships is explicitly deferred (fights nebula concealment; separate PvP decision).

## Build order

> Actionable, checkbox-level version lives in [[Next-steps]] — that page is the working source of truth for sequencing; this section is the design-level summary.

1. **Ruin missions → vouchers** — new recovery mission type on the existing pad pipeline; vouchers as rewards with printed trader coords.
2. **Trader outposts** — static, invincible, sanctuary; fixed prices, limited stock; per-dock z-allocation + elevator docking. Stretch: shop missions, rotating discounts.
3. **Zone-aware loot container** — one generic container type that rolls contents by spawn zone. Per-zone loot tables include **blueprints, weapons, gear, etc.**; serves syndicate boxes and the TG-ruin-loot rebalance alike. Possible **"rare" chest variants** for the top of a zone's table.
4. **Helm waypoint readout.**
5. **Sensors & discovery + R&D range tiers.**
6. **Blueprint pipeline** — design-disk blueprints, part/ammo techweb nodes in the existing tree, weapons bench. Non-cargo weapons only. *(Landed 2026-06-13 — [[modules/weapons_bench]]; firing pins added as a per-build requirement.)*
7. **Deferred:** roaming trader ships, flag-plant missions, moving-ship sensors.

## Open questions

- ~~Node placement per rarity tier: which existing techweb branches/depths map to which blueprint tiers.~~ Resolved 2026-06-13: prereq off the security ladder — yellow guns off `riot_supression` (tier 3), red guns off `exotic_ammo` (tier 4); ammo nodes tier 2. Nodes are always-on, not blueprint-revealed. See [[modules/weapons_bench]].
- **Ability provisioning** (the [[Antag-boons|Antag-extraction]] bucket-2 powers): undecided. Options — consumable items (injectors, one-use spellbooks) in the same zone loot tables; "rare" chest variants carrying them; or only the dissection/flora/artifact routes. Needs its own brainstorm.
- ~~Voucher denominations: one universal voucher vs. per-trader/per-tier currencies.~~ Resolved: one universal vendor-agnostic voucher.
- Embargo scope and duration for outpost aggression.
- How many outposts per zone, and whether shop types rotate between rounds.

## Related systems

- [[Antag-boons|Antag-extraction]] — supplies the gear being dispensed; this note is the dispensing mechanism
- [[Progression]] — zone framework, ore-yield scaling keystone, "power costs danger"
- [[modules/missions]] — voucher source; mission pad pipeline reused for recovery turn-ins
- [[modules/npc_ships]] — roaming trader ships; pirate interactions with voucher cargo
- [[modules/research]] — part/ammo techweb nodes (the locking mechanism behind prints); sensor range upgrades
- [[modules/cargo]] — the baseline gun channel
- [[modules/shuttle]] / [[modules/overmap]] — outpost docking, helm waypoints, sensors

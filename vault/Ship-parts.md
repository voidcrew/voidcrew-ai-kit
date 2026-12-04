---
name: Ship parts — acquisition design
description: Proposal — what "ship part" means in Voidcrew (meta unlock currency vs in-round ship systems vs hull), how each is obtained today, and coherent acquisition paths incl. the PvP-event reward definition.
type: design
---

# Ship parts — acquisition design

> Answers the todo item *"Better integration for ship parts — how do people get them?"* The core finding: **"ship part" is four different things in the code**, and only one of them (the persistent unlock currency) is actually starved for sources — it has exactly one live acquisition path. This doc separates the four, proposes acquisition per the [[Loot-economy]] channels, and concretely defines the "ship part reward" the planned system-wide PvP event should pay out.

## Current state — what "a ship part" is today (code survey, 2026-07-18)

### A. Meta ship parts — the persistent unlock currency

`/obj/item/ship_parts` (`voidcrew/modules/shuttle/ship_parts/ship_item.dm`) — physical items in four classes: **combat / science / trade / misc** (defines + class list in `code/modules/ship_purchase/ship_economy_database.dm`). They are **cross-round, per-ckey currency** backed by SQL tables (`player_ship_parts`, `player_ship_unlocks`, etc.) via the `GLOB.ship_economy_db` singleton.

**Spent on** (all permanent, account-wide):
- **Ship class unlocks** — `part_requirements` on `/datum/map_template/shuttle/voidcrew` (`voidcrew/mapping/shuttles/_shuttle.dm`); e.g. Box hospital ship = 1 science, pirate IRS = 2 combat, Silverscale = 1 combat + 1 trade. Purchase flow in `code/modules/ship_purchase/ship_catalog_ui.dm`.
- **Ship themes and upgrade modules** — `part_cost` on `/datum/ship_theme` and `/datum/ship_upgrade_module` (`voidcrew/modules/ship_upgrades/_ship_upgrades.dm`, selector in `ship_upgrade_selector.dm`); e.g. the Scarab's TEG engine room = 2 trade, weapons bay = 1 combat.

**Banked via a friction loop** (`extraction.dm`, `extraction_briefcase.dm`): parts must be inside an **extraction case** (5-slot, PIN-lockable, hackable/emaggable, one per player) on a *living, connected* player when the ship bluespace-jumps or the round ends. One extraction per ckey per round; loose parts are lost. Parts can also be re-withdrawn as physical items (`user_client.dm` `withdraw_ship_part()`), so they already circulate as stealable objects.

**Sources today — this is the gap:**
1. **Pirate bounty payouts** — the only live source. `voidcrew/modules/npc_ships/code/bounty/bounty.dm` `spawn_bounty_loot()`: 1 part (light) / 3 parts (heavy), weighted by the pirate's faction (changed 2026-11-24, branch `feature/ship-parts-exchange`). `/obj/structure/overmap/ship/npc/proc/bounty_part_weights()` returns a static pick_weight list (default `GLOB.bounty_default_part_weights`, 70 combat / 30 misc); overrides in `faction_pirate_ships.dm`: irs and silverscale 70 trade / 30 misc, medieval and skeleton 70 combat / 30 misc, interdyne and lustrous 70 science / 30 misc, grey 60 misc / 20 trade / 20 combat. `/datum/pirate_bounty/New` copies the ship's list to `part_weights`, since the ship may be gone at turn-in. This is the main science-part source fix. `get_loot_description()` still names only the count.

**Exchange** (2026-11-24, same branch): the shipyard console's Exchange tab trades banked parts between classes, one trade per click, for anyone at the console. Terms come from `ship_part_exchange_terms(from, to)` in `ship_economy_database.dm`: each class has a value in `GLOB.ship_part_exchange_values` (combat 2, science 6, trade 2, misc 3), and the class received costs its value times `SHIP_PART_EXCHANGE_SPREAD` (1.25). If that is at least the paid class's value, pay = ceil(need / value_from) for 1; otherwise pay 1 for floor(value_from / need). Pay:get: combat or trade -> each other or misc 2:1, -> science 4:1; misc -> combat or trade 1:1, -> science 3:1; science -> combat or trade 1:2, -> misc 1:1. Every pair loses value, so there's no profit loop (the unit test asserts it). `ship_part_exchange_table()` sends all 12 pairs to the console. `ship_economy_db.exchange_parts()` holds a per-ckey `exchange_locks` entry across `deduct_part_class(pay)` then `add_part(get)`, refunds `pay` through `refund_parts()` if the add fails, and logs the real amounts with `log_game()` and one `log_extraction(ckey, class, "exchange")` per part gained. Banked only; carried parts never enter it.

Where the values come from (2026-11-24): FREE_SHIPS is on live, so ship saves are the only real sink. Over 17 live saves players paid combat 40, science 95, trade 26, misc 49 parts. Supply since August (extraction plus the participation part, leaving out two admin-granted accounts) was about combat 35%, misc 23%, science 22%, trade 20%. Even after faction bounty parts, science is about 3x as scarce as combat or trade against what saves charge, and misc about 1.5x. Revisit the values if FREE_SHIPS is turned off.
2. **Rescued strays** (added 2026-11-10, `voidcrew/modules/ambient_npcs/recruit.dm`, `gives_gifts`): a crashed-pod or lifeboat survivor taken aboard hands the crew member who brought them in one random-class part, then walks up to a crew member with another every 75-120 minutes, three more at most (`AMBIENT_STRAY_GIFT_*` in `voidcrew/_DEFINES/ambient_npcs.dm`). Convicts give nothing. With two strays a ship a round, that is at most 8 parts a ship a round.
3. **Admin grant** (`voidcrew/modules/ship_upgrades/admin_verbs.dm`).
4. A full family of context spawners exists — `/obj/effect/spawner/random/ship_parts/{combat,science,trade,misc,wreck,station,...}` in `voidcrew/modules/shuttle/ship_parts/spawners.dm` — and is **placed in zero .dmm files** (verified by grep). Science and trade parts are effectively unobtainable outside admin grants.

(Parallel currency: **ship credits** — flat 100/round in `user_client.dm` with a TODO for performance bonuses — feed the custom-slot/loadout store, not ship unlocks. Out of scope here, but the same "one flat source" critique applies.)

### B. 

## Proposal

### 1. Vocabulary: "ship parts" = the meta currency, "ship systems" = the machinery

The overloaded term is itself an integration problem — the mission/loot/UI text should consistently call the four-class items **ship parts** and the boards/machines **ship systems**. Everything below keys off that split.

### 2. Meta ship parts: give every class a danger-gated home

Keep the extraction-briefcase loop untouched — it is exactly the "haul value home" beat of the [[Progression]] core loop, and parts-as-physical-items already participate in zone PvP (stealable, ransomable, like vouchers). What's missing is only *entry points*. Proposal, per class:

| Class   | Primary source                                                                    | Where it lives       |
| ------- | --------------------------------------------------------------------------------- | -------------------- |
| combat  | pirate bounties (exists), **PvP event (below)**, raid-ruin guarded caches         | red/yellow content   |
| science | lab/research ruins — guarded caches and boss-adjacent spots                       | yellow+ ruins        |
| trade   | high-tier contract-board rewards (courier/salvage archetypes), outpost rare shelf | trader ecosystem     |
| misc    | wreck/derelict ruins, zone-loot rare chest bonus roll                             | everywhere, low rate |

Concretely: **place the existing spawners** (`spawners.dm` — they need zero new code) into ruin dmms during the ruin overhaul pass, following the [[Loot-economy]] rule — *guarded, never floor-scattered*. The wreck/station biased spawners map 1:1 onto the ruin themes already being rebuilt. Add a small "1 part, class by zone" bonus to the `rare = TRUE` zone-loot chests (`voidcrew/modules/loot/zone_loot.dm`) so the gamble channel participates.

Budget note per Loot-economy's "budget per item, not per channel": tune *total parts entering a typical round* (bounties + ruins + contracts + event) against unlock prices (currently 1–2 parts per unlock — cheap; a ~4–8 parts/round server-wide total keeps unlocks a multi-round goal without being a grind wall).

**Deliberate exception, stated out loud:** meta parts are cross-round progression in a game whose loot economy is per-round. That's intended — they buy *variety* (ship classes, themes, layouts), not in-round power, so they don't break "power costs danger" or per-round resets. Vouchers and parts must never convert into each other; vouchers are the crew's round-scoped currency, parts the player's account-scoped one.

### 3. The PvP-event "ship part reward" — concrete definition

For the planned system-wide PvP event, **a ship-part reward is: N physical `/obj/item/ship_parts` items, class-weighted, spawned as loose loot at the event site** (in a locked prize crate for presentation) — *not* a direct `add_part()` DB grant.

- **Why physical:** it preserves the whole existing chain for free — winners must case the parts (5/case, one case per player, so a big prize naturally splits across the crew), carry them out of a red zone, and survive to round end. The prize itself remains contestable — a third crew can rob the winners on the way home. A DB grant would skip the entire extraction game and give the event a bland "achievement unlocked" ending.
- **Shape:** a prize pod/crate type, e.g. `/obj/structure/closet/crate/secure/ship_part_prize`, whose `PopulateContents()` rolls `count` parts from a `class_weights` list — mirroring `spawn_bounty_loot()` in `bounty.dm`, which is the pattern to copy. Include one extraction case in the crate so a caseless crew isn't stuck (cases are otherwise free via the `request_extraction_case` verb, but the pod shouldn't depend on players knowing that).
- **Tuning:** event tier → count (suggest 4–6 for a system-wide event vs the heavy bounty's 3); weights mostly combat (winning fights unlocks fighting ships — pirate hulls are combat-priced) with a minority splash of the other classes.
- **API for the event feature to consume:** one helper proc, e.g. `spawn_ship_part_prize(turf/T, count, list/class_weights)` in `voidcrew/modules/shuttle/ship_parts/spawners.dm`, returning the crate — so the event code (likely a `/datum/round_event_control/voidcrew` under `voidcrew/modules/dynamic_events/`, or the Phase-5 competitive-event system from [[Progression]]) never touches the DB layer.
- Fallback for no-physical-delivery cases (e.g. a leaderboard-style event with no site): `GLOB.ship_economy_db.add_part(ckey, class, n, "pvp_event")` exists and works — but treat it as the exception, and log it via the same `log_extraction` path.

### 4. Ship systems: fill the channel matrix deliberately

Apply the four [[Loot-economy]] channels to boards the same way they were applied to guns:

1. **R&D baseline (exists, fix the holes):** ~~attach `"shuttle_heater"` to the basic-shuttle T1 node~~ ✅ done 2026-07-18 as part of the [[Gas-economy]] pass (which also added `shuttle_scoop`/`shuttle_sublimator` to the same node); the oil-thruster half (add a design to the experimental T2 node or delete the oil engine) is still open.
2. **Traders — the certainty channel:** outfitter (yellow) sells thruster + heater + shield-generator boards for credits, laser/interdictor boards on the rotating rare shelf; black market (red) sells cloak + data-siphon boards (the rob-tools, priced in vouchers). General (green) sells nothing ship-offensive — at most a spare ion thruster board. Slots into the existing SKU catalogs (`shop_catalog_*.dm`), no new mechanics.
3. **Ruins — the gamble:** salvage-flavored board drops ("scorched cloaking device board") in guarded caches; the natural vehicle is the same zone-loot container work as §2.
4. **Cargo stays the floor:** current combat packs are fine; don't add high-tier boards to cargo (it's the safe channel).

**Non-goal:** do not route ship-system boards through the gun-blueprint/imprinter pipeline ([[modules/weapons_bench]]). Circuit boards already *are* blueprints — physical, stealable, machine-buildable; wrapping them again adds a second currency for no depth. Blueprints stay exclusively the personal-weapons channel.

## Open questions

- **Should traders sell meta ship parts?** Lean: a single misc/trade part on the black-market rare shelf for a steep voucher price (certainty channel for the unlock game), never combat parts — those stay violence-gated. Needs a call. - yes, and they can sell any part. but they're rare
- **Round-end ship-credit bonuses** — the TODO in `user_client.dm` (survival/objective/captain bonuses) is a separate but adjacent design; flat-100 makes credits pure attendance pay. - ignoring this for now
- **Per-round parts budget** — the 4–8/round suggestion above needs playtest data once ruin spawners land.
- Does the one-extraction-per-ckey rule need a carve-out for the PvP event (winner extracts bounty parts earlier in the round → event prize lost)? Probably fine as-is (case holds until round end), but check the interaction. - we should have a special "event" case where it ignores the limit
- Do part *classes* still pull their weight, or should unlock costs collapse to a single part type? Current spread (combat gates pirate hulls, science gates the hospital ship) is thematic and cheap to keep; revisit only if sources per class prove impossible to balance. - keep classes

## Implementation sketch

1. **Fix-sized (do first):** heater design → T1 node; oil design or deletion (`voidcrew/modules/research/techweb_nodes.dm`, `voidcrew/modules/shuttle/design.dm`).
2. **Prize helper + crate** in `voidcrew/modules/shuttle/ship_parts/spawners.dm` (pattern: `bounty.dm spawn_bounty_loot()`); consumed later by the PvP event feature.
3. **Spawner placement pass** riding the ruin-overhaul pipeline — combat→raid ruins, science→lab ruins, wreck→derelicts; plus the rare-chest bonus roll in `zone_loot.dm`.
4. **Trader SKUs** for ship-system boards in `voidcrew/modules/trade/shop_catalog_{outfitter,black_market}.dm`; contract-board exclusives extended with 1-part rewards in the catalogs' `exclusive_rewards`.

No step requires new subsystems; 2–4 are content-shaped and independently landable.

## Related systems

- [[Loot-economy]] — the channel framework this doc applies to ship parts/systems; vouchers-vs-parts separation defined there
- [[Progression]] — "haul value home" loop that extraction briefcases implement; Phase 5 competitive events are the PvP-event consumer
- [[Gas-economy]] — the consumable side of ship operation (fuel for the systems this doc distributes)
- [[modules/ship_upgrades]] — the theme/module sink for meta parts (part_cost)
- [[modules/npc_ships]] — pirate bounties, today's only live part source
- [[modules/trade]] — outpost shops/contract board that gain the certainty-channel SKUs
- [[modules/loot]] — zone-loot containers that gain the gamble-channel spawners
- [[modules/ship_combat]] — the board catalog being distributed

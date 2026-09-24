---
name: Missions audit
description: Full audit of the mission system (2026-07-21) — every mission type, generation/lifecycle, pain points, three refactor proposals with a recommendation, and eight new mission designs built on existing systems.
type: audit
related: [modules/missions, modules/overmap, modules/trade, modules/npc_ships, modules/loot, modules/dynamic_events, plans/ruin-bounty-missions, Progression, Loot-economy]
last-touched: 2026-07-21
---

# Missions audit

> Where the mission system stands today, what's worth refactoring before more content lands on it, and eight new mission types that need no new subsystems. Read alongside [[modules/missions]] (the feature doc) and [[plans/ruin-bounty-missions]] (the production checklist for the recovery family).

> [!done] Execution status (2026-07-21, same day)
> **Proposal A (composable objectives) was executed** — against this audit's own B+C recommendation, by explicit direction — plus new designs **1 (Gas Harvest), 2 (Angler's Request), 3 (Suppression Sweep), 4 (Field Expedition), 6 (Rescue) and 8 (Prospect Stake)**. Designs 5 (Dead Drop) and 7 (Shadow the Freighter) were deliberately skipped. **The §5C hygiene pass was executed later the same day** — NPC-ship skip (§4.11), 20-minute board-offer expiry (§4.12), ruin-claim dedupe via a `mission_claims` counter with prefer-unclaimed picks (§4.10, closing the plan-doc P0 code-side), and the tribute debug spam + stale crew-share header (§4.17) — plus a bonus fix: both ruin and planet `resolve()` had a dead exclude-previous-target check (`unhook()` nulled the var first), so retargets could re-pick the same site. B1's zone-scaling table and B3's beacon/waypoint promotion landed implicitly as part of A; survey's gun rewards (§4.5) were left untouched. Architecture now: mission shell + `/datum/mission_target` family + sequential `/datum/mission_objective` list — see the rewritten [[modules/missions]] for the layout. Compiled clean 2026-07-21; **no live playtest yet**, and the §5A warning about rebuilding the recovery family pre-playtest still applies in full.

All claims below verified against live code on branch `antag-dispersal`, 2026-07-21. Key paths are under `voidcrew/modules/missions/` unless noted.

---

## 1. System map

Two posting surfaces ride one shared pipeline:

- **Ship mission board** (`mission_board.dm`, `/obj/machinery/computer/mission_board`) — per-ship TGUI. Shows `ship.available_missions` (topped up by `SSmissions`), `ship.active_missions`, pirate bounties ([[modules/npc_ships]] `SSbounty`), player bounties (`player_bounty.dm`), and live player-outpost adverts. Auto-links to a `mission_pad` within range 3.
- **Outpost trader Contracts radial** (`voidcrew/modules/trade/trader_npc.dm` → `OutpostMissionBoard` TGUI) — each trader outpost keeps 4 shop-authored offers posted (`outpost_missions.dm ensure_shop_offers()`: 40% supply, 25% kill, 20% salvage, 15% courier). Accepting injects the mission into the same `ship.accept_mission()` flow; item contracts can be turned in at any trader (`can_turn_in_at()`), couriers only at their destination trader.

Shared plumbing on `/datum/mission` (`_missions.dm`, 510 lines):

- **Lifecycle**: `New(shop)` → `generate_mission_details()` (sets `generation_failed` on a bad roll; caller discards) → `start_mission(ship)` (timeout timer, `COMSIG_MISSION_STARTED`, waypoint push) → `turn_in(reward_anchor, item, force)` (validate → consume item → `distribute_rewards()` → qdel) or `fail(reason)` / `give_up()` (both qdel).
- **Rewards**: credits to `servant.ship_account`, item bundle (`mission_reward` + `mission_rewards`, with `rare_reward_types` UI accent) spawned at the turn-in anchor, `voucher_count` trade vouchers ([[modules/trade]] `voucher.dm`).
- **Waypoints**: `get_waypoint_info()` → `push_waypoint()` charts the target on the helm readout (`modules/overmap/.../ship_waypoints.dm`), keyed by `REF(src)` so retargets move the marker in place; removed in `Destroy()`.
- **GPS beacons** (`gps_link.dm`): tap a handheld GPS on the board console and every active mission gets a chance to `link_gps_unit()` — per-unit uploads, not global broadcast. Only the recovery family implements it.
- **Ship-side API** (`modules/overmap/.../ship.dm` ~line 2733): `accept_mission` / `complete_mission` / `abandon_mission`, `max_missions` = `DEFAULT_MAX_ACTIVE_MISSIONS` (3), never actually adjustable despite the board header comment.
- **Mission pad** (`mission_pad.dm`): the physical turn-in/reward surface; also the tribute drop for pirate negotiation (`tribute_negotiation` slot, [[modules/npc_ships]]).

`design.dm` contains **no design notes** — despite the name it is just the two techweb circuit designs (board + pad). No dead code there; the misleading filename is the only issue.

## 2. Mission catalog

### Board missions (rolled by SSmissions, weight > 0)

| Type                  | Weight/limit | Generation                                                                                                                                                                | Objective                                                                                                                            | Where it sends you                                                       | Reward                                                                                  | Failure states                                                                                       |
| --------------------- | ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------ | --------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| `delivery`            | 10 / —       | Static 12-row table (ore/sheets; amount, pay band, difficulty per row)                                                                                                    | Put N of item type on the pad; stack-aware consume                                                                                   | Nowhere specific (mine/buy/scrounge)                                     | 300–3500 cr                                                                             | Timeout (30 min) only                                                                                |
| `survey`              | 10 / —       | Static 9-row table of celestial-type keys ("planets", "nebulas", "emp_storms"…)                                                                                           | Scan N objects with the survey console (`COMSIG_VOIDCREW_SURVEY_COMPLETED` from `modules/shuttle/survey/survey_computer.dm`)         | Wherever those objects are — no waypoint, no validation they exist       | 300–2000 cr **+ a gun** (50% at medium, always at hard, from static pistol/laser lists) | Timeout only                                                                                         |
| `exploration`         | 10 / —       | Picks a zone by weight (50/35/15 G/Y/R), then rolls polar coordinates in that zone's ring using **its own copy of the ring math** (0.33/0.66 fractions, `sun_radius = 3`) | Fly the ship within 1 tile of (x,y); checked on `COMSIG_VOIDCREW_SHIP_MOVED`; then return and press turn-in                          | Random empty coordinates                                                 | 400–2200 cr by zone                                                                     | Timeout only                                                                                         |
| `recovery`            | 10 / 3       | Picks a live `/obj/structure/overmap/space_ruin` from `GLOB.space_ruin_signals`; zone sets difficulty/pay; `generation_failed` if no ruin                                 | Quest item (`/obj/item/mission_recovery`, mission-bound weakref) spawns inside the ruin when its interior loads; carry it to the pad | A specific ruin (waypoint + GPS beacon `RCVRY-XXX`)                      | 700–2600 cr + 1 voucher (2 in red)                                                      | Timeout; objective destroyed / ruin despawned with objective stranded → up to 2 retargets, then fail |
| `recovery/kill`       | 8 / 2        | As recovery; target rolled from per-difficulty faction-pirate pools (red = the faction bosses); 1–2 untracked entourage guards at medium/hard                             | Kill the named target; they drop a bound ID tag; carry the tag home                                                                  | A specific ruin (waypoint + `HUNT-XXX` beacon that retargets corpse→tag) | As recovery                                                                             | As recovery (retarget voids a held tag)                                                              |
| `recovery/survey`     | 8 / 2        | As recovery + rolls a `zone_mobs` wave theme (pirate/syndicate/robot/undead/bug)                                                                                          | Calibrate 3 pylons in sequence (8 s channel each); **every calibration spawns a defender wave**; last pylon prints the bound core    | A specific ruin, GPS re-points pylon → pylon                             | As recovery                                                                             | As recovery (retarget resets pylon count)                                                            |
| `recovery/extraction` | 8 / 2        | As recovery + wave theme                                                                                                                                                  | Objective spawns bolted down; first touch trips a two-wave alarm (second after 15 s), 12 s channel frees it; then carry home         | A specific ruin                                                          | As recovery                                                                             | As recovery                                                                                          |

### Outpost contracts (weight = 0, posted by trader outposts)

| Type                                 | Objective                                                                                                                                                                           | Reward                                                                                                                                                | Notes                                                                                                 |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| `outpost_supply`                     | Deliver N of a shop-defined item to your pad or any trader                                                                                                                          | **Goods, no credits** — one item rolled off the shop's own SKU shelves; hard asks 60% upgrade to `exclusive_rewards` (back-room items no shelf sells) | Near-line-for-line copy of `delivery`'s turn-in/consume/failure-reason trio                           |
| `recovery/outpost` ("Salvage Order") | Recovery reskin in the trader's voice                                                                                                                                               | Goods via `shop.roll_contract_reward()` (shelf depth follows difficulty)                                                                              | Zeroes credits/vouchers after parent generation                                                       |
| `recovery/kill/outpost`              | Kill contract reskin                                                                                                                                                                | Goods                                                                                                                                                 | Same pattern                                                                                          |
| `outpost_courier`                    | Accept in person; a `WEIGHT_CLASS_HUGE` sealed pod spawns at the trader's feet; haul it to a **different** outpost; seals only release at the destination trader (`can_turn_in_at`) | Goods, scaled by destination zone                                                                                                                     | Pod destruction = instant fail; explicitly designed as piracy bait ("whoever delivers it, gets paid") |

### Parallel bounty systems (not `/datum/mission`)

- **Pirate bounties** (`modules/npc_ships/code/bounty/`): global, competitive, one per NPC pirate ship; turn in the captain's ship key on the pad; 5 000 cr (yellow) / 15 000 cr (red, + heavy loot crate); optional 25%-of-reward tracking waypoint. First ship to the key wins.
- **Player bounties** (`player_bounty.dm`): free-text player-to-player escrow — offer items on your pad, the creator approves, pad-to-pad teleport + payment. 100–50 000 cr.

Both have their own lifecycles, UI branches (≈280 of `mission_board.dm`'s 509 lines are bounty `ui_act` plumbing), and no shared code with `/datum/mission`.

## 3. Generation and lifecycle

- `SSmissions` (`code/controllers/subsystem/missions.dm`, background, `wait = 30 SECONDS`): on init, collects `subtypesof(/datum/mission)` with `weight > 0` (7 types today). Every fire, for **every** ship in `SSovermap.simulated_ships`, tops `available_missions` up to `DEFAULT_AVAILABLE_MISSIONS` (5) via weighted roll; `mission_limit` is enforced against the **global active** list only.
- Manual refresh: board button, 60 s cooldown per ship (`MISSION_REFRESH_COOLDOWN`), qdels all available and rerolls 5.
- Timers only run while **active** (30 min default; courier 35, supply 40). Available missions have no expiry and no aging.
- Difficulty (`MISSION_DIFFICULTY_*`) is display-only on the base; each subtype hand-rolls its own zone/difficulty/pay mapping.
- Admin surface (`modules/admin/feature_testing.dm`): `give_ship_mission` (post or force-start any type) and `force_resolve_mission` (complete-at-your-feet / fail). Both healthy, no stubs.

## 4. Pain points

**Repetitiveness / variety**

1. Three unrelated things are called "survey" on the same board: the console-scan `survey` mission, the pylon `recovery/survey` contract, and `exploration`'s "Survey the sector at (x,y)" flavor. Players cannot tell which verb is being asked for from the title. (Already flagged in [[modules/missions]] known issues.)
2. Five of seven board types funnel to the same place — a space ruin. Nothing points at planets, asteroid/gas fields, NPC ships, or other players, even though all four have complete APIs (see §6).
3. `delivery` and `survey` are pure checklist play — no waypoint, no risk hook, no scaling with where you are. They read as filler next to the recovery family.

**Reward imbalance vs. effort**

4. `exploration` red pays 1 400–2 200 cr for flying to empty coordinates — comparable to a red-zone `recovery` (1 800–2 600 + 2 vouchers) that demands a boss-adjacent ruin fight. Flying is the whole job; the pay band ignores that.
5. `survey` hands out **guns** from static lists for passive console scanning — the only mission reward that bypasses the [[Loot-economy]] (weapons are supposed to enter via ruin drops, traders, or the weapons bench). Medium 50% pistol/retro-laser, hard always a laser/shotgun/WT-550.
6. No failure penalty anywhere: abandoning is free, timeout costs nothing, and accepting all 3 slots to let 2 rot is costless. The timer is the only pressure and it only threatens the diligent.
7. Voucher flow is recovery-only and flat (1, or 2 in red) — [[plans/ruin-bounty-missions]] P1 balance items (voucher ceiling, listing polish) remain open.

**Fights with the overmap loop**

8. `exploration` duplicates the zone ring geometry (hardcoded 0.33/0.66 bands, `sun_radius = 3`) instead of asking `SSovermap_zones` — the canonical band formula lives in `zone_controller.dm resolve_zone_for_overmap_turf()`. Any zone-layout change silently breaks mission zone labels.
9. `survey` generation never validates that the asked-for celestial type exists ("scan 2 EMP storms" can be unfulfillable — event objects spawn dynamically); it's the only targeted type without a `generation_failed` path.
10. Two recovery missions can pick the **same ruin** (no cross-mission dedupe in `pick_target_ruin()`) — the P0 simultaneous-claim question in [[plans/ruin-bounty-missions]] is still unaddressed in code.

**Generation waste**

11. `SSovermap.simulated_ships` includes NPC ships (`/obj/structure/overmap/ship/npc` inherits the registration in base `Initialize`), so SSmissions maintains 5 available missions for **every pirate ship** — never seen, never accepted, each recovery roll registering `COMSIG_QDELETING` listeners on ruins and holding refs. Pure churn.
12. Available missions never expire, so a board unseen for an hour still holds the same 5 offers; the only rotation is the manual refresh button.

**Boilerplate a refactor could collapse**

13. The `can_turn_in` / `get_failure_reason` / `consume_turned_in_item` stack-aware triplet is copy-pasted three times (`delivery`, `outpost_supply`, and a bound-item variant in `recovery`/`courier`).
14. The zone → difficulty/pay/name switch block appears four times (`exploration`, `recovery`, `outpost_courier`, and inverted in `bounty.dm calculate_reward`), each with hand-typed pay bands.
15. Two competing text idioms: `%TOKEN%` + `apply_text_substitutions()` (delivery/survey/exploration/supply) vs. `update_text()` full rebuild (whole recovery family + couriers). New types must pick a side; the base supports both halfway.
16. The "static table of rolls + `pick()`" generation pattern (`delivery_targets`, `survey_targets`) is per-type data trapped in code.
17. Debug residue: `mission_pad.process_tribute_item()` still `message_admins()`s three DEBUG lines on every tribute item; the board header still advertises a crew-share feature that doesn't exist.

## 5. Refactor proposals

### A. Composable objective datums (the big one)

Split `/datum/mission` into a shell (pay, timer, author, board plumbing) plus a list of `/datum/mission_objective` children (`goto_coords`, `deliver_item`, `scan_celestial`, `kill_named`, `channel_at_structure`, `carry_bound_item_home`…), each owning its own signals, progress string, waypoint, and GPS hook. Missions become data: a kill contract is `[goto_ruin, kill_named, carry_home]`; a new "chain" mission is just a new list.

- **Pros**: kills pain points 13–16 at the root; multi-stage missions (the obvious next content axis) become trivial; objectives are unit-testable in isolation.
- **Cons**: rewrites every existing subtype at once; the recovery family's retarget/strand/bounds logic is genuinely stateful and cross-cuts objectives (the ruin dying affects *all* stages), so the clean decomposition is less clean than it looks; UI (`get_ui_data`, TGUI) needs a per-objective progress rework; big regression surface on the system most likely to be mid-playtest.
- **Cost**: L. **Risk**: high while the recovery family is still pre-playtest.

### B. Targeted consolidation on the existing inheritance (recommended)

Keep the subtype tree; extract the three things actually duplicated today:

1. **Zone scaling service** — one `apply_zone_scaling(zone_type)` on the mission base driven by a single static table (`zone → difficulty, zone_name, pay band multiplier, voucher count`), used by exploration/recovery/courier/bounty. Exploration additionally swaps its private ring math for `SSovermap_zones` band queries (pain 8, 14). While in there: route `survey`'s gun rewards through the same table as voucher/credit bumps instead (pain 5).
2. **Item-ask helper** — a tiny `/datum/item_ask` (type, name, amount, stack-aware `matches(item)` / `consume(item)` / `describe_failure(item)`) shared by delivery, outpost_supply, and any future "bring me X" (pain 13). The bound-item variant (weakref `mission_ref` check) already exists as `/obj/item/mission_recovery` — just point courier's near-copy at it.
3. **Beacon/waypoint mixin promoted to base** — move `gps_tag`, `linked_gps_units`, `push_gps_signal()`/`clear_gps_signals()` and the `objective_atom` registration from `recovery` up to `/datum/mission` (no-op unless a subtype sets an objective atom). Exploration then gets a GPS beacon for free; new mission types stop reimplementing tracking.

- **Pros**: each step is independently shippable and mechanical; net negative LOC; unblocks every new design in §6 without touching the recovery family's battle-tested state machine.
- **Cons**: doesn't enable multi-stage missions; the `%TOKEN%` vs `update_text()` split survives (standardize on `update_text()` for new types and leave old ones alone).
- **Cost**: M (three small PRs).

### C. Generation/lifecycle hygiene (do alongside B)

- Skip NPC ships in `refresh_ship_missions()` (one `istype` or a `wants_missions` flag) — pain 11.
- Give available missions a posted-at time and expire/reroll them after ~20 min so boards rotate without the button — pain 12.
- Track claimed ruins (`GLOB` assoc or a var on the ruin) so `pick_target_ruin()` prefers unclaimed targets — pain 10, and closes the plan-doc P0.
- Delete the `process_tribute_item` debug spam and the stale crew-share comment — pain 17.

- **Pros**: small, immediate, invisible to players except better boards. **Cons**: none meaningful. **Cost**: S.

**Recommendation: B + C now; A only when a concrete multi-stage mission design demands it.** The subsystem is 146 lines and healthy; the duplication lives in the subtypes and is well-bounded. A full objective-datum rework before the recovery family has survived a live playtest would be rebuilding the airplane mid-takeoff.

## 6. New mission designs

All eight reuse existing systems only — no new subsystems, no new UI surfaces (they render through the existing board/contract TGUIs). Costs assume proposal B's helpers exist; without them add ~half a size. Ordered roughly by cost.

### 1. Gas Harvest Contract — hauling / industry — **S**
- **Pitch**: "Fill a tank with 800 moles of hot nitrogen from a nebula and bring it to the pad. Payment on chemistry, not promises."
- **Flow**: delivery-style board mission; `can_turn_in()` accepts any `/obj/item/tank` and checks `air_contents` gas path + moles (the exact tank-gas-content pattern the fuel-trade buyback code already uses — see [[Gas-economy]]); consume the tank.
- **Leans on**: gas nebulas + ram scoop + sublimator (shipped 2026-07-18), delivery turn-in plumbing, survey console for finding nebulas.
- **Reward**: credits scaled by gas rarity + 1 voucher for exotics; finally gives the scoop loop a contract sink.
- **Note**: generation should verify a matching nebula exists (recovery's `generation_failed` pattern) or fall back to common gases.

### 2. Angler's Request — social / chill — **S**
- **Pitch**: "Pike at the general outpost wants three unusual fish. Yes, really. Bring a rod."
- **Flow**: an `outpost_supply` table extension posted by the general outpost (its fishing stall + indoor pond already exist): deliver N fish of a family (`istype` against TG fish paths). Optionally weight-gated ("a trophy over 2 kg").
- **Leans on**: TG fishing (already in), `outpost_supply` verbatim, planet/outpost water turfs.
- **Reward**: shop goods per `roll_contract_reward()`; rare asks roll the exclusive shelf.
- **Cheapest possible variety win**: one static table, zero new mechanics, gives non-combat crew a reason to dock.

### 3. Pirate Suppression Sweep — combat — **S/M**
- **Pitch**: "The lane's crawling. Thin out eight pirates anywhere in the Contested Zone — we pay per confirmed transponder."
- **Flow**: counter mission (survey-mission shape, kill-mission verb): listen for `COMSIG_LIVING_DEATH` on faction-pirate mobs killed by the servant crew (register via a `COMSIG_MISSION_STARTED`-installed hook on the ship's crew, or simplest: count deaths of `/mob/living/basic/trooper/pirate/faction` whose turf zone matches, attributed by last-attacker ckey on the ship). Progress notifications like survey's.
- **Leans on**: faction pirate mobs (spawned everywhere by `zone_mobs`, ruins, boarding events), zone resolution `get_zone_type_anywhere()`, survey mission's signal-counter skeleton.
- **Reward**: mid credits + 1 voucher; no item turn-in (auto-completable like survey/exploration).
- **Design guard**: only count kills in yellow/red so green farming can't happen.

### 4. Field Expedition — exploration / planetside — **M**
- **Pitch**: "Our probe went down on a planet in the Neutral Zone. Find the wreck, pull its core, mind the local wildlife."
- **Flow**: `recovery` subtype that targets `/obj/structure/overmap/planet` instead of a space ruin: pick from planets, spawn the bound objective on a random open surface turf when `COMSIG_VOIDCREW_PLANET_LOADED` fires, GPS beacon as usual, optional `zone_mobs` wave on pickup (extraction-style). Turn in at the pad.
- **Leans on**: the entire recovery pipeline (retarget on planet recycle included — planets already delete/respawn), planet `load_level()`/mapzone, `zone_mobs`.
- **Reward**: recovery-band credits + vouchers; hard rolls can pay planet-sourced goods ([[modules/trade]] `planetary_goods.dm`).
- **Why**: pain point 2 — this is the single biggest "missions ignore half the overmap" fix, and it's mostly a re-target of existing code (the objective-bounds "stranded" logic needs the planet's mapzone instead of a ruin reservation).

### 5. Dead Drop — smuggling / stealth-hauling — **M**
- **Pitch**: "The black market pays double for cargo nobody watches arrive. Take the pod to an abandoned ruin, leave it on the marked pallet, walk away."
- **Flow**: inverse courier from the black-market outpost: bound freight pod (existing `/obj/item/freight_pod`) must be **placed at a target turf inside a specific ruin** (recovery-style ruin targeting + a drop-zone structure spawned on ruin load; `connect_loc` detects the pod like the mission pad does). On drop: pod consumed, payment crate spawns after a beat — or a `zone_mobs` ambush 25% of the time, because it's the black market.
- **Leans on**: `outpost_courier` (pod binding, destroy-fail), recovery ruin targeting + GPS, mission pad's `COMSIG_ATOM_ENTERED` pattern, `zone_mobs`.
- **Reward**: exclusive-shelf goods or vouchers — deliberately the richest hauling payout, because the pod is PvP-visible the whole way (extends the courier's piracy-bait design; vault idea "drug dealing/contraband" from [[modules/missions]] folds in here).

### 6. Rescue & Repatriation — social / combat-lite — **M**
- **Pitch**: "A survivor's beacon is still pinging inside that wreck. Bring them back breathing — the fee doubles if they can still walk."
- **Flow**: recovery variant: objective is a live friendly NPC (`/mob/living/basic` with follow-AI, like existing trader/outpost NPCs) spawned in the ruin. Lead (AI follow) or fireman-carry them out; `can_complete()` checks the survivor mob alive on/adjacent to the pad (exploration-style proximity check instead of item turn-in). Survivor death → retarget as "another beacon" (existing retarget budget).
- **Leans on**: recovery targeting/GPS/retarget, basic mob AI follow behaviors (npc_ships crew mobs), pad turf checks.
- **Reward**: credits + vouchers; "unharmed" bonus via simple health threshold at turn-in.
- **Playstyle**: gives medics/non-gunners the hero moment; the escort-out under `zone_mobs` pressure is the survey-pylon trick pointed at a living thing.

### 7. Shadow the Freighter — exploration / tension — **M/L**
- **Pitch**: "An 'independent' freighter is running our lane. Stay within sensor range for ten minutes and log where it goes. Don't spook it, don't let it die."
- **Flow**: pick a live NPC ship from `SSnpc_ships`'s tracked set; mission tracks overmap distance on a timer (exploration's `COMSIG_VOIDCREW_SHIP_MOVED` distance check, inverted: stay ≤ N tiles for cumulative M minutes; the bounty tracking waypoint already proves live NPC-position waypoints work). Target destroyed → fail; target despawned → retarget (recovery budget pattern).
- **Leans on**: [[modules/npc_ships]] patrol AI + `COMSIG_SHIP_DESTROYED`, bounty tracking-waypoint plumbing, exploration's movement-signal skeleton.
- **Reward**: exploration-band credits, +50% over plain exploration for babysitting risk.
- **Cost note**: L only if you want reactive AI ("spooked" states); the pure follow-and-survive version is M.

### 8. Prospect Stake — PvP / endgame combat — **L**
- **Pitch**: "Plant our claim beacon at these red-zone coordinates and keep it alive for eight minutes. The filing goes out on Wideband, so expect… interest."
- **Flow**: exploration-style coordinates in yellow/red; a claim-beacon structure is dispensed at accept (courier's spawn-at-accept pattern); deploy it at the target (extraction-style channel), which **broadcasts the location galaxy-wide on Wideband** (the contested-cache announce pattern) and starts a defend timer with `zone_mobs` waves; beacon survives → it prints the bound claim deed, carry home. Beacon destroyed → fail.
- **Leans on**: [[modules/loot]] `zone_mobs`, contested-cache Wideband broadcast + state-on-overmap-object discipline (`modules/contested_cache/`), exploration coordinates, extraction alarm/channel code, recovery bound-item turn-in.
- **Reward**: top of the mission curve — 3–4 vouchers or a ship-part crate (`spawn_ship_part_prize()`), because it's an announced PvP flashpoint. This is the vault's "red-zone capture objective" idea ([[modules/missions]] ideas list) and a mission-shaped sibling of the contested cache; zone rules already make defending legal (red = full PvP).

### Coverage matrix

| Design | Combat | Hauling | Exploration | Social/Trade | PvP | Cost |
|---|---|---|---|---|---|---|
| Gas Harvest | | ● | ○ | | | S |
| Angler's Request | | ○ | | ● | | S |
| Suppression Sweep | ● | | | | | S/M |
| Field Expedition | ○ | ○ | ● | | | M |
| Dead Drop | ○ | ● | | ● | ○ | M |
| Rescue | ○ | | ○ | ● | | M |
| Shadow the Freighter | ○ | | ● | | | M/L |
| Prospect Stake | ● | ○ | | | ● | L |

## 7. Suggested order of work

1. **C hygiene pass** (NPC-ship skip, board expiry, ruin dedupe, debug spam) — an afternoon, closes the plan-doc P0.
2. **B1 zone-scaling service** + survey gun-reward removal — unblocks balance tuning in one place.
3. **Ship the two S designs** (Gas Harvest, Angler's Request) — immediate variety for near-zero code.
4. **B2/B3 helpers**, then **Field Expedition** (the highest-value M) and the rest as content cadence allows.
5. Revisit **proposal A** only if multi-stage mission designs accumulate.

## Related docs

- [[modules/missions]] — the feature doc this audit extends (architecture summary there is accurate as of this audit)
- [[plans/ruin-bounty-missions]] — production checklist; its P0 simultaneous-claim item is confirmed still open (§4.10)
- [[Progression]] — missions are the Phase-4 "real quests" layer; designs above deliberately span its combat/hunt/discovery/collection verbs
- [[Loot-economy]] — why survey's gun rewards are off-model (§4.5) and what mission rewards should be instead
- [[modules/trade]], [[modules/npc_ships]], [[modules/loot]], [[modules/dynamic_events]], [[modules/overmap]] — the adjacent APIs the new designs borrow

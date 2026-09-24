---
name: Loot audit
description: Full audit of every player-obtainable loot channel (2026-07-21) — zone caches, uniques, mob spawners, ruins, trade, missions, blueprints, boons, colosseum, ship parts, planet content; dead/duplicated entries; three refactor proposals. EXECUTED same day — B + C landed, see § 0.
type: audit
related: [modules/loot, modules/trade, modules/missions, modules/weapons_bench, modules/npc_ships, modules/colosseum, modules/mining, Loot-economy, Rare-loot-uniques, Progression, Antag-boons, Ship-parts, Missions-audit]
last-touched: 2026-07-21
---

> [!note] Snapshot
> Snapshot from 2026-07-21. Notes below that call work uncommitted or unbuilt are out of date: it shipped to master in #123 (2026-09-07). Current behaviour: [[modules/loot]].

# Loot audit

> Every way a player gets an item in this fork, what gates it, where the tables live, and what's broken or duplicated — assembled so a loot-pool refactor can be decided on facts. Read alongside [[Loot-economy]] (the design intent this audit checks against), [[Rare-loot-uniques]] (the uniques catalog), and [[Missions-audit]] (the reward-pipeline half).

All claims verified against live code on branch `antag-dispersal`, 2026-07-21. Zone tiers: `ZONE_GREEN` (safe ring) → `ZONE_YELLOW` → `ZONE_RED` (deep/dangerous), `voidcrew/_DEFINES/overmap_zones.dm`.

---

## 0. Execution log (2026-07-21, same day — Options B + C landed, uncommitted)

Owner decisions that shaped the work:

1. **Megafauna are BANNED from the zone system and from loot payouts** — never in zone mob tables, `/boss` markers, portal drops, or as generic cache guards. "Harder versions of normal mobs" (elites, ancients, captains) are the guard ceiling; the wildlife boss's red tier is now a lavaland **elite** (broodmother/herald/legionnaire/pandora — standalone, no tumor, no chest drop). **Refinement (owner correction, same day):** ruins purpose-built AS megafauna arenas keep their megafauna — the first pass swapped all 14 hand-placed megafauna maps (ash drake, wendigo, hierophant ×2, demonic frost miner, blood-drunk ×6, legion, clockwork defender, The Thing) to markers; the owner ruled those arenas are intended content and ALL 14 were restored. They're enumerated in the unit test's `megafauna_arena_maps` whitelist — megafauna anywhere else in a ruin dmm still fails the build, and adding a new arena means deliberately extending the whitelist.
2. **"Unique" = unique per cache**, not per round: `PopulateContents()` now draws without replacement. No global claimed-registry.
3. **Every cache gets danger**: the five rare raid ruins (which had ZERO zone markers) got themed grunts on every cache + a boss on the rare; the 8 other rare-cache-no-boss maps got bosses; the only guardless cache left is wasteland_pandora's (hand-placed elite, test-whitelisted).
4. **Icemoon portals → zone system** (§ 5 open question 2, answered yes): the ~850-line jackpot switch is gone; a collapsing portal now drops one zone-resolved themed cache (~9% rare) + a matching guard wave. Bloodletter knife → occult red, plant flamethrower → industrial yellow; necropolis-tier drops all still live in the tendril chest (tendrils/elite tumors/ruin fishing spawn it — § 1.10's "portal-only" claim was wrong). Bonus fix: the tendril chest's `if(29)` on a d19 roll (empty-chest CRASH on a 19, memento mori unrollable) is now `if(19)`.
5. **The portal's wizard/demon/clown shelf rides the rare tables** (owner request, follow-up): occult rare green/yellow/red get sacred flame book w2 / mjollnir w2 + random spellbook w1 / chaos staff w2 + fireball book w1 + **His Grace w1** (the crown-jewel jackpot — behind the reliquary casket's cult boss in the red); research rare yellow/red get polymorph wand w2 + charge book w2 / singularity hammer w2; wardrobe rare green/yellow/red get clown megaphone w2 / combat banana shoes w2 / honk staff w2 + honkrender w1 (a trap-toy — it spawns hostile clowns). Weights 1-2 against staples at 4-8 keep them spice; the theme uniques' odds barely move. Still deliberately out: guardian creators + upgradescroll (companion subsystem, too big a swing), the cursed wizard heart (already a tendril-chest roll), the remaining knight/skeleton flavor junk.

What landed, by audit item:

- **B1** — shared `/datum/zone_resolver` (`loot/zone_resolution.dm`); both consumers rewired.
- **B2** — `code/modules/unit_tests/voidcrew_loot.dm`: table hygiene + **megafauna ban** (tables and all shipped ruin dmms), reachability (authored ⇒ mapped/SKU/runtime), cache⇒guard, rare⇒boss, rumor-chart ruins stocked+guarded. The wardrobe bug, the armory bug and the megafauna placements would all have been caught by this test.
- **B3** — dead content: 3 wardrobe caches upgraded to `/rare` couturier's trunks (spacehotel, film_studio, vaporwave — each with a boss guard); `rare_armory` got 2 caches + 1 `/rare` + robot guards/boss (vault, gallery, south annex); wildlife boss placed via the 12 megafauna swap sites; ship-part spawners placed ×7 (sulaco/bigderelict1/crashedship wrecks, cyborg_mothership + oldstation labs/station, tradepost, shuttle_wreckage); stale comments fixed (plunder header, c20r/outfitter).
- **B4** — draw-without-replacement (decision 2).
- **C** — nine `/datum/loot_theme` singletons in `voidcrew/modules/loot/themes/`; each file owns tables + crate subtypes + colocated guard-marker subtypes + `theme_skus` (the § 3.4 hand-synchronized curve is now a same-file data cross-reference). Crate/marker typepaths unchanged — zero map churn. `zone_loot.dm`/`zone_mobs.dm` are base classes only. The admin table-preview verb reads the theme datum.

Not done (deliberate): Option A (loot-pool registry) — still over-engineering; § 3.4's cross-channel duplication is now *visible* in `theme_skus` but still hand-tuned; legacy hand-placed ruin loot layer untouched (§ 5 question 3 still open); balance pass on all tables still pending playtest.

---

## 1. Channel inventory

### 1.1 Zone loot caches — `voidcrew/modules/loot/zone_loot.dm`

The workhorse. One crate type (`/obj/structure/closet/crate/zone_loot`), nine themed configs, each carrying **six inline weighted tables** (`loot_green/yellow/red` + `rare_loot_green/yellow/red`). Mechanics:

- Zone is resolved from the **spawn turf** at init (`SSovermap_zones.get_zone_type_anywhere`), retried 6× on a 10s timer for late-registering levels; lazy `PopulateContents()` on first open is the last chance, then falls back to **green**. Hauling an unopened cache never retiers it.
- 2–3 independent `pick_weight` rolls per cache (duplicates possible — see § 3.3).
- `/rare` subtypes read the `rare_loot_*` tables (fall back to normal tables when empty). Rare tables = 2–3 surviving stock entries at weight 6–8 + that theme's uniques at ~4.

Placement (mapper-placed in the voidcrew ruin copies; counts from `_maps/` grep):

| Theme | Normal | Rare | Rare cache also sold / event-spawned |
|---|---|---|---|
| expedition | 55 | 3 | meteor-field events spawn normal + rare at runtime (`overmap/events.dm`) |
| plunder | 29 | 3 | — |
| industrial | 29 | 3 | — |
| occult | 28 | 9 | — |
| wardrobe | 18 | **0** | **nowhere — orphaned** (§ 3.1) |
| research | 18 | 9 | — |
| armory | 13 | 3 | — |
| medical | 10 | 2 | — |
| syndicate | 9 | 6 | BM "mystery cargo" 2v / "reinforced" 4v; general store "unclaimed freight" 500 cr rotating |

Totals: 247 cache placements across 237 ruin maps — essentially **every ruin in the game got exactly one cache** in the 2026-07-18 copy+redirect pass (`voidcrew/datums/ruins/space.dm` re-points all upstream space-ruin templates at edited copies in `_maps/voidcrew/RandomRuins/`; planet ruin folders were edited in place).

Content shape per theme: contraband (syndicate), science/bluespace (research), cash+pirate gear (plunder), grave-goods/valuables (occult), materials+stock parts (industrial), medkits/chems/organs (medical), sec/military gear (armory), mining kit (expedition), clothes (wardrobe). Every config carries a `TODO: review/balance-pass ... never playtested` comment. The syndicate tables are explicitly tuned against the black-market voucher ladder ("the gamble channel and the certainty channel stay on one curve") — by hand, in two files.

### 1.2 Uniques — `voidcrew/modules/loot/uniques/*.dm` (9 files, ~56 items)

One-of-a-kind mechanical items (not stat bumps), 2 green + 2 yellow + 2–3 red per theme, all `TRAIT_NO_REPLICATE` (`voidcrew/_DEFINES/loot.dm`) so the Helios pattern stamp refuses to copy them. Full catalog in [[Rare-loot-uniques]]; per-file highlights:

- **armory**: handloader's vise, sergeant's whistle, phalanx buckler, marksman's cant, garrison standard, "Knock-Knock" (wall-breaching gauntlets)
- **expedition**: old hand's compass, claim stake, second-season duster, divining pickaxe, deepwell sampler, longwalk rig
- **industrial**: Helios lunch pail, honest gauge, Slagmaw welder, line gauntlet, forge-heart cell, **Helios pattern stamp** (item duplicator — the reason `TRAIT_NO_REPLICATE` exists)
- **medical**: night sister's watch, triage pen, Meridian drip, hospice bedsheet, Meridian heart (self-defib organ), Winterkiss (stasis), Lazarus line (revival + permanent fragility)
- **occult**: widow's candle, pallbearer's gloves, censer of the Quiet Parish, confessor's stole, the Vow (paired rings), shepherd's crook (beast taming)
- **plunder**: cheat's deck, bottomless ration, marlinspike, fence's eye (prices items against live buybacks), "Parley" (disarming cutlass), dead man's compass (points at highest trade-value item), "No Quarter" (wall-breaching musket)
- **research**: calibration prism, annex notebook (stock-part tier-up), entangled pair, displacer fork, chronal splint (one-shot rewind), Eventide courier coat
- **syndicate**: Ferryman listening coin, courier's palm, static cuff, "Housecall" (mute revolver), Second Shadow (dodge cloak), "Understudy" knife
- **wardrobe**: understudy's cravat, winter's loafers, stage presence, third hand kit, heirloom coat (armor grows over an hour worn), the Occasion — **all currently unreachable** (§ 3.1)

Sole distribution channel: the `rare_loot_*` tables in `zone_loot.dm`. Nothing sells them, no mission awards them. Notably the plunder uniques define the **trade-value scoring helpers** (`find_item_buyback`, `item_trade_value_score`) that scan live outpost buybacks — economy plumbing living in a loot-content file.

### 1.3 Zone mob spawners (the guard side) — `voidcrew/modules/loot/zone_mobs.dm`

Same zone-resolution pattern as caches (duplicated code, not shared). 8 themes + `/boss` single-slot setpieces; count ranges per zone (`0–1` green → `2–3` red). Placements: wildlife 125, robot 68, undead 58, cult 50, syndicate 39, bug 33, pirate 21; bosses: robot 8, cult 8, syndicate 7, bug 6, pirate 3, undead 2, **wildlife 0** (§ 3.2), asteroid = runtime-only (meteor fields). Mobs are stock tg types, so **mob drops** are whatever tg gives (trooper corpses drop their guns/melee; skeleton miners drop pickaxes; legion drops cores that Vex buys for vouchers). Loot relevance: the red-tier boss tables are the "guarded, not just located deeper" enforcement from [[Loot-economy]] — where placed.

### 1.4 Ruins

- **Standard ruins** (~237 maps in `_maps/voidcrew/RandomRuins/{Space,Lava,Ice,Jungle,Wasteland,Beach,Reebe,Anywhere}Ruins/`): one themed cache + 1–5 mob markers each, **plus** whatever hand-placed tg loot the original map shipped (lockers, `/obj/effect/spawner/random/maintenance`, guns on tables). The legacy hand-placed layer was not audited or thinned during the cache pass — both layers coexist.
- **Rare raid ruins** (`voidcrew/datums/ruins/rare_space.dm`, 6 templates, `unpickable = TRUE`): only reachable by buying the matching **rumor chart** SKU (§ 1.5). Cache payload: biolab 4 (incl. research/rare), pirate_cove 3 (incl. plunder/rare), hospice 3 (incl. medical/rare), foundry 3 (incl. industrial/rare), reliquary 2 (incl. occult/rare), **armory 0** (§ 3.2).
- **Vestige ruins** (`voidcrew/datums/ruins/antag_space.dm`, 14 maps, event-scheduled): no caches at all — payout is **boons** (§ 1.8).
- **Contested cache** (`voidcrew/modules/contested_cache/`): scheduled, galaxy-announced PvP site in yellow/red space; prize is a crate of class-weighted **ship parts** (§ 1.9) that must be carried home and extracted.

### 1.5 Trade — `voidcrew/modules/trade/`

Three zone-keyed invincible outposts (`SSovermap` spawns black market in red, outfitter in yellow, general in green — `overmap.dm:526`) plus five stall vendors, each a full `/datum/outpost_shop` with its own catalog file:

| Shop | Zone | Core shelf flavor | Voucher-only highlights | Catalog file |
|---|---|---|---|---|
| Undertow Exchange (Vex) | red | syndicate hardware | emag 5v, ebow 6v, e-sword 4v (rare shelf), red blueprints 5v, mystery caches 2v/4v | `shop_catalog_black_market.dm` |
| — The Dregs (Dram) | red | top-shelf booze, credit-priced | — | `shop_catalog_black_market_vendors.dm` |
| — Patch-Up Clinic (Sawbones) | red | pharmacy, organs, combat meds | syndie surgery kit 2v, compact defib 2v, meth pen 1v | same |
| Outfitter (Quartermain) | yellow | armor, guns, sec gear, ship ordnance | ion rifle 2v, thermal 2v, heavy missile 2v, yellow blueprints 3v | `shop_catalog_outfitter.dm` |
| — Boffin's stall (skunk works) | yellow | stock parts, cells, science glasses | deluxe parts 2v, hyper cell 1v | `shop_catalog_outfitter_vendors.dm` |
| General store (Halcyon) | green | survival/EVA, tools, meds, prospecting, galley | gaia seed 1v (potting) | `shop_catalog_general.dm` |
| — Fern (potting) / Pike (bait) | green | seeds/hydro, fishing | tech rod 1v | `shop_catalog_general_vendors.dm` |

Shop machinery (`shop.dm`): three shelves — **core** (always stocked), **rotating** (3 picks/round from a pool, stock 1–2), **rare** (1–2 single-unit showcase picks) — plus one random credit special (15–30% off) and a convoy restock cycle. ~150 SKUs total, one datum each (`item_path`, `price_credits`, `price_vouchers`, category, stock bounds). Payment types: credits, vouchers, **barter** SKUs (10 plasma → medkit; 10 plasteel → riot shield), **rumor** SKUs (coordinate tips, 150–300 cr), **ruin chart** SKUs (§ below).

- **Rumor charts** (`rumor_charts.dm`): one SKU per rare ruin, single stock, globally deduped (`GLOB.claimed_rumor_charts`); reveal spawns the ruin in the chart's zone band. Prices: Bastion-6 / Scuppers / Pilgrim's Vow 3v each (BM); Eventide 2v+500 cr, Helios-Betna 3v (outfitter); CSV Meridian **800 cr, no vouchers** (general store — the only credit-only road to a rare ruin).
- **Buybacks** (`shop_buyback.dm` + catalogs): the reverse economy. Voucher payers: raw telecrystal 1v, legion core 1v, natural BS crystals 1v, syndicate documents 2v, hypernoblium 2v, pluoxium/nitrium 1v (all red-outpost; demand-capped 1–6/round). Credit payers: any gun (fencing 200–350), armor, ores, fish, hides, organs, monster glands, defibs, moonshine. This is what makes loot *liquid* — and what the fence's eye / dead man's compass uniques price against.
- **Exclusive rewards** (`exclusive_rewards` per shop, hard contracts only, never sold): BM — chameleon kit, e-dagger pen, syndicate explorer suit; outfitter — assault belt, telescopic riot shield, combat tacklers, **missile launcher board**; general — bag-of-holding ore bag, master rod, jackhammer.
- **Blueprint imprinter** (`blueprint_imprinter.dm`): burns a schematic into a ckey for the round, destroying the scroll — 750/1500/3000 cr by tier.

### 1.6 Missions — `voidcrew/modules/missions/` + `trade/outpost_missions.dm|outpost_quests.dm`

Reward plumbing detailed in [[Missions-audit]]; the loot-relevant facts:

- Open-market board (SSmissions): delivery / exploration / ship-survey pay credits (~800–1200 base). The **recovery family** (recovery, kill, survey-pylon, extraction) pays credits + **1 trade voucher** — the primary designed voucher faucet.
- Outpost contracts (board-posted, `weight = 0`): pay **in goods, zero credits/vouchers** — rewards rolled off the posting shop's own shelves by difficulty (easy = core, medium = rotating, hard = 1 exclusive/rare + 2 staples; `shop.dm roll_contract_reward()`). Procurement/supply requests pay one free item off the shop's shelf.
- Player bounties (`player_bounty.dm`): pure credit transfer between ships (1000–? clamped).
- NPC pirate bounties (`npc_ships/code/bounty/bounty.dm` + `bounty_loot.dm`): killing bounty-flagged NPC ships spawns a hardcoded-`PopulateContents` weapon crate (light: lasers/disablers/armor/batons/supplies; heavy: e-guns/combat shotguns/laser carbines/SWAT/riot/incendiary) **plus loose ship parts** (combat 70 / misc 30 weighted).

### 1.7 Blueprint → craft pipeline — `voidcrew/modules/weapons_bench/`

Six gun schematics (`/obj/item/blueprint/gun/*`): c20r, wt550, laser carbine (yellow tier); l6_saw, sniper, bulldog (red tier). Recipe unlocks by carrying the scroll or imprinting it; the techweb part node is the real clock; firing pin + machined part consumed per build. Sources per blueprint (cache table weights + shop prices align deliberately):

| Blueprint | Cache sources | Shop |
|---|---|---|
| c20r | syndicate yellow (4) | — |
| wt550 | syndicate yellow (3) | outfitter 3v |
| laser carbine | syndicate/research/plunder yellow (3 each) | outfitter 2v+500 cr |
| l6_saw | syndicate red (3) + rare red (5) | BM 5v |
| sniper | syndicate red (3) + rare red (5) | BM 5v |
| bulldog | syndicate red (3) + rare red (5), plunder red (3) | BM 5v |

(c20r has no shop SKU — cache-only; outfitter sells wt550/carbine, BM sells the red three. The `smg_blueprint` SKU name says c20r and lives at the **outfitter** at 3v — so c20r *is* purchasable; the asymmetry is that BM's comment block in `zone_loot.dm` says "c20r in yellow" while the outfitter SKU carries it.)

### 1.8 Antag boons — `voidcrew/modules/antag_ruins/` (ability loot)

14 patron themes × 4–8 boons ≈ **84 boons** — ported antag abilities granted as trial rewards, mind-bound, upgrade chains via `upgrades_from`. Mostly spells; a few physical items (ninja master blade + clan stars, abductor baton ×2). Gated by finding an event-scheduled vestige ruin and completing its patron's trial. No overlap with item-loot tables; see [[Antag-boons]].

### 1.9 Ship parts (meta-progression currency) — `voidcrew/modules/shuttle/ship_parts/`

Class-typed items (combat/science/trade/misc) that unlock ships when extracted in a briefcase (bluespace jump or round end). Actual sources: **colosseum prize pool** (2–7 parts/match by roster, combat-weighted 55%, + 500–3000 cr + 0–3 vouchers, × mode multiplier — `colosseum_controller.dm`), **NPC bounties** (§ 1.6), **contested cache** event. Five ready-made spawners (`spawners.dm`) exist for "wrecks, labs, trade posts" — **placed on zero maps** (§ 3.2).

### 1.10 Planet & mining content

- **Telecrystal veins** (`trade/planetary_goods.dm`): scanner-invisible rock on lava/wasteland; raw telecrystal is a pure trade good (1v per stack at Vex, nothing refines it). The cleanest "power costs danger" implementation in the fork.
- **Ore/mining**: stock tg vents + voidcrew mineral tables; ores sell via buybacks (gold 300, diamond 500, BS crystal 250, uranium 300 cr).
- **Icemoon cave portals** (`voidcrew/objects/structures/icemoon/cave_entrance.dm`): a ~19-branch hardcoded switch of themed spawn events, several dropping real loot (bloodletter knife, flamethrower, slime extracts, legion miniboss + 50% **necropolis tendril chest**).
- **Tendril chests** (`mining/lavaland/edits/necropolis_chests.dm`): voidcrew-edited 19-entry uniform-roll table of lavaland god-tier gear (godeye, rod of asclepius, katana shard implant, flight potion, KA modkit discs, …). Reachable only via the icemoon portal roll above — nothing else spawns the chest.
- **Fauna harvests**: goliath plates, sinew, hides, fish, monster cores — all liquid via buybacks; megafauna drops are stock tg.
- **Gas economy**: nebula scooping/sublimation produce exotic gases sold to the BM wanted ledger (hypernoblium 2v etc.) — see [[Gas-economy]].

### 1.11 Other

- **Cargo** (stock tg console): the designed low-tier baseline gun channel; no voidcrew supply packs added (`modules/cargo/` is banking/exports only).
- **Store** (`modules/store/`): credit-purchased premium *loadout* unlocks (cosmetic hats etc.) — adjacent to loot but persistent-preference, not in-round drops.
- **Colosseum spoils vault sweep**: everything on the arena floor (corpses, dropped gear, crate contents) is swept into the vault each match — player gear recirculates as loot for winners (or anyone, on a draw).

---

## 2. Gating & rarity summary

| Gate | Channels |
|---|---|
| Zone tier (green/yellow/red) | cache tables, mob counts/tables, outpost type, rumor-chart spawn band, meteor-field extras |
| Rare-variant flag | `/rare` caches (mapper- or SKU-chosen), shop rare shelves |
| Vouchers (unfarmable currency) | top shop shelves, blueprints, rumor charts, mystery caches |
| Credits | mundane shelves, stall vendors, imprinter fees, chart exception (Meridian 800 cr) |
| Mission completion | vouchers (recovery family), shop-goods bundles, exclusives (hard contracts, 60%) |
| PvP/event participation | colosseum pool + swept gear, contested cache, player bounties |
| Kill content | NPC bounty crates + ship parts, mob corpse gear, legion cores, megafauna |
| Trial completion | boons (ability loot) |
| R&D depth + materials | blueprint part/ammo nodes, lathe printing |

Broadly the [[Loot-economy]] doctrine (danger-gated power, voucher-only top shelf, budget-per-item across channels) **is implemented** — the syndicate cache/BM price alignment comments show the intent being followed. What's missing is any *mechanism* keeping the channels aligned: every alignment is a hand-maintained comment.

---

## 3. Findings

### 3.1 Dead content — the wardrobe rare line

`/obj/structure/closet/crate/zone_loot/wardrobe/rare` ("couturier's trunk") is defined, its rare tables are populated, and **it appears in no map, no SKU, and no runtime spawner**. Consequence: all six wardrobe uniques (understudy's cravat, winter's loafers, stage presence, third hand kit, heirloom coat, the Occasion) are fully authored, compiled, sprited — and unobtainable. The 18 normal wardrobe caches never read the rare tables.

### 3.2 Other dead or inconsistent entries

- **`rare_armory.dmm` has no cache and no uniques.** The Bastion-6 chart costs 3v like Scuppers/Pilgrim's Vow, but the ruin contains only hand-placed static loot (2 e-guns, 2 lasers, bulletproof vests, 2 tg secure weapon crates, 3 maintenance spawners). Every other rare ruin carries 2–4 zone caches including its themed `/rare`. The armory `/rare` caches were instead scattered into deepstorage / reebe_arena / fortress_of_solitide. Either the map predates the cache pass or was missed — the most expensive chart currently buys the weakest, least zone-scaled payoff.
- **`zone_mobs/wildlife/boss` is never placed** (mapped or runtime) despite wildlife being the most-used theme (125 markers). Its red-tier setpiece (lesser ash drake) never spawns; wildlife-guarded ruins have no boss anywhere.
- **Ship-part spawners** (5 subtypes in `shuttle/ship_parts/spawners.dm`) placed on zero maps — the "found in wrecks/labs" flavor text on the items is currently false; parts only come from bounties, colosseum, contested cache.
- **Stale header in `uniques/plunder.dm`** (lines 13–15): "Not wired into any loot table yet" — all seven plunder uniques *are* wired into the plunder rare tables. Trap for future contributors deciding where to wire things.
- `zone_loot.dm`'s syndicate comment says "c20r in yellow" as if cache-exclusive, but the outfitter sells the c20r blueprint SKU at 3v.

### 3.3 "Unique" isn't unique

`PopulateContents()` rolls `pick_weight` 2–3 times **without removal**, so a single rare cache can roll the same one-of-a-kind item twice. Worse, rare caches repeat per round: 9 research/rare and 9 occult/rare placements each rolling 2–3 items means several copies of e.g. the annex notebook or shepherd's crook per round are the *expected* outcome. `TRAIT_NO_REPLICATE` only stops the pattern stamp. If "genuine one-off" (per the file headers) is the intent, nothing enforces it.

### 3.4 Duplication across sources (hand-synchronized in N files)

Deliberate multi-channel access ("all channels, all out") — but every instance is tuned independently:

- tactical medkit: syndicate cache (all 3 tiers) + medical red + medical rare red + BM SKU (1v+500 cr)
- laser carbine blueprint: 3 cache themes' yellow tables + outfitter SKU
- compact defib: medical red + rare hospice tables + outfitter rare shelf (2000 cr) + clinic rare shelf (2v)
- riot armor: armory red/rare tables + outfitter rotating (1500 cr)
- mateba: BM rotating (4v) + plunder red/rare
- e-sword saber: BM rare shelf (4v) + syndicate red (w4) / rare red (w8)
- emag: BM 5v + syndicate red table w2 — the free-but-lucky vs certainty-premium curve, maintained by comment only
- stock parts/cells: industrial + research caches + Boffin stall
- the zone_loot **syndicate** cache itself is sold at two shops (BM red-resolved, general green-resolved — correct because resolution pins to the outpost's tile, but nothing documents that coupling)

A weight change in `zone_loot.dm` or a price change in a catalog silently breaks the curve; there is no cross-reference, test, or shared constant.

### 3.5 Power vs. acquisition mismatches

- **Guarding is aspirational.** The doctrine says top loot sits "behind the megafauna / hazard / vault", but enforcement = whether a mapper happened to drop a `/boss` marker (34 total, vs 247 caches), and the wildlife boss doesn't exist in play. Most red-zone caches are guarded by 2–3 grunts at most.
- Industrial red hands out RCD, bluespace matter bins, 50-diamond stacks from a 29-placement cache line whose only gate is "the ruin rolled in red space".
- Expedition red includes the drake-hide cloak (w2) — megafauna-trophy-tier from an ordinary cache; 55 expedition placements make this the most rollable table in the game.
- Icemoon portal → tendril chest is a **green-planet-accessible** slot machine paying lavaland god-loot (rod of asclepius, godeye) on a flat d19 — the least zone-consistent channel in the fork.
- The Meridian rumor chart (800 cr, no vouchers) is the only credit-only road to a rare ruin; medical rare red pays Lazarus line / Meridian heart — arguably the strongest uniques for the cheapest gate.
- Colosseum: up to 3 vouchers + 3000 cr + 7 ship parts per match at ×mode multiplier — a strong faucet whose only gate is winning PvP; consistent with doctrine but worth watching against the 1-voucher recovery mission.

### 3.6 Data-driven vs. hardcoded, per source

| Source             | Shape                                                                | Tunability                                                                               |
| ------------------ | -------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| zone caches / mobs | inline weighted lists on subtypes (54 cache tables + ~50 mob tables) | good pattern, no sharing/composition; zone-resolve code duplicated between the two files |
| shop catalogs      | 1 datum per SKU, ~150 SKUs across 7 files                            | verbose but uniform; shelf pools are plain lists                                         |
| uniques            | full item implementations, tables live elsewhere                     | fine                                                                                     |
| mission rewards    | vars on mission datums + `roll_contract_reward()` shelf logic        | data-ish; voucher counts are constants                                                   |
| NPC bounty crates  | hardcoded `PopulateContents()` per crate ×11                         | copy-paste                                                                               |
| colosseum prizes   | hardcoded tier switch + static weight list                           | isolated                                                                                 |
| icemoon portals    | ~700-line literal switch                                             | pure code                                                                                |
| tendril chest      | 19-branch literal switch (edit of tg's)                              | pure code                                                                                |
| legacy ruin loot   | hand-placed in 237 dmm files + tg maintenance spawners               | unauditable without map tooling                                                          |
|                    |                                                                      |                                                                                          |

---

## 4. Refactor proposals

### Option A — Global loot-pool registry

Introduce `/datum/loot_pool` (id-keyed, weighted entries, optional per-zone tiers, `include`/`extend` composition). Every consumer — caches, mob markers, shop rotating/rare pools, exclusive lists, bounty crates, colosseum part weights, meteor extras, even the portal switch's item rolls — references pools by id. All pools live under `voidcrew/modules/loot/pools/`.

- **Pros:** single tuning surface; enables round-budget accounting ("how many LMG-equivalents exist per round" becomes a query); a unit test can walk the registry proving every entry instantiates and every pool is reachable; kills the hand-synchronized curve problem by letting a shop SKU and a cache table share one entry list.
- **Cons:** biggest migration (touches ~15 files + every consumer); indirection cost when reading "what's in this cache"; one-off theatrical content (portal events, colosseum sweep) tables badly and would be forced into an abstraction it doesn't fit; shop SKUs need prices, not weights, so shops only partially benefit.

### Option B — Hygiene + validation (no structural change)

1. Extract the duplicated zone-resolution retry logic from `zone_loot.dm`/`zone_mobs.dm` into one shared helper or component.
2. Add a unit test that: instantiates every entry of every loot/mob table and every SKU `item_path`; asserts every defined cache/spawner subtype appears in ≥1 `.dmm` or SKU or runtime spawner (manifest checked into the repo); asserts every unique is reachable from some placed rare cache; asserts every rumor-chart ruin contains its themed `/rare` cache.
3. Fix the § 3 dead content (wardrobe/rare placements, rare_armory cache pass, wildlife boss placements or deletion, ship-part spawner placements or deletion, stale comments).
4. Optional: draw-without-replacement for rare-table rolls so a cache can't dupe a unique.

- **Pros:** cheap, low-risk, permanently catches the exact bug class this audit found (content authored but never placed); no churn for mappers or balance.
- **Cons:** duplication and hand-tuned curve remain; doesn't make future content cheaper to add.

### Option C — Theme datums (consolidate by theme, not by mechanism)

Introduce `/datum/loot_theme` — nine singletons (armory, plunder, …) each owning: the six cache tables, the unique roster, the guard-mob tables, and (optionally, as data references) the shop SKUs/blueprints that mirror the theme's price ladder. `crate/zone_loot/plunder` shrinks to `theme = /datum/loot_theme/plunder`; `zone_mobs` subtypes likewise; the uniques files keep the item code but their tables move into the theme datum beside the prices they're tuned against.

- **Pros:** matches how content is actually authored today (one file per theme is already the working unit); the cache-weight ↔ shop-price curve becomes a same-screen edit instead of a cross-file comment; adding a theme becomes one datum + one item file + map placements; migration is mechanical list-moving with zero behavior change; mob and loot sides of a theme finally live together (the guard tables *are* part of the loot design).
- **Cons:** non-themed channels (NPC bounty crates, portals, colosseum, tendril chest) stay as-is; moderate lift (~9 new datums, 2 consumer rewires); doesn't by itself detect dead content.

### Recommendation

**Land Option B immediately, then migrate to Option C as the target shape.** They compose: B's reachability test is what makes the C migration safe to do theme-by-theme, and every dead-content bug found here (§ 3.1–3.2) is B's test failing retroactively. Option A is over-engineering for the current channel count — revisit it only if mission/colosseum/event reward tables start multiplying, at which point C's theme datums are a clean substrate to hang pool ids on.

Concrete consolidation map for C: `zone_loot.dm` keeps the crate class + resolution (post-B, shared with mobs); its 54 tables move to `loot/themes/<theme>.dm` alongside the theme's tables from `zone_mobs.dm`; `uniques/<theme>.dm` stays item-code-only; catalogs keep SKU datums but gain a `// theme: plunder` cross-reference or a `theme_skus` list on the theme datum for the curve-audit test to walk.

---

## 5. Open questions for the author

- Is "unique" meant to be per-round-unique (needs a claimed-registry or draw-without-replacement across caches) or just non-replicable (current behavior is fine, rename the concept)?
- Is the icemoon portal → tendril chest channel intentional as a green-accessible jackpot, or should the chest ride the zone system (e.g. only fire the tendril branch in yellow/red)?
- Should the legacy hand-placed ruin loot layer be thinned now that every ruin carries a cache, or kept as ambient flavor (current state: both, untuned)?
- Wardrobe rares: place the couturier's trunk (a wardrobe-flavored ruin? outfitter rare shelf?) or fold the wardrobe uniques into other themes' tables?

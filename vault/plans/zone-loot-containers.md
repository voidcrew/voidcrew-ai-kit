---
name: Plan — Zone loot containers
description: Production checklist for the zone-aware loot crate system — what needs to happen before calling it stable
type: plan
related: [modules/loot, modules/trade, modules/weapons_bench, Loot-economy, Antag-extraction]
---

# Plan: Zone loot containers → stable

> Reference doc: [[modules/loot]]

Landed 2026-06-11. A generic `zone_loot` closet/crate whose contents roll from a weighted per-zone loot table at first open. Zone is pinned to the *spawn turf* at `LateInitialize()` — moving the crate doesn't change its tier. The first config is the **syndicate cache**, hand-placed in 2 beach ruins. Blueprints were added to the tables on 2026-06-13. Not yet playtested; table weights and contents are first-draft.

---

## Production definition

- Loot tables are balanced against the trader price ladder (gamble vs. certainty channels are on the same curve)
- Caches are placed in a meaningful cross-section of ruin sets (not just beach)
- Rare variant is actually used somewhere
- Zone resolution works correctly across all ruin types and planet interiors
- Players are surprised and delighted by what they find, not confused or underwhelmed

---

## Checklist

### P0 — Must fix before calling functional

- [ ] **Zone resolution verification across ruin types**: currently tested/placed only in beach ruins. Verify that `get_zone_type_anywhere()` correctly resolves zone for caches placed in wasteland, jungle, lava, ice, and space ruins — specifically that `get_overmap_object_for_turf()` finds the right overmap object via `GLOB.space_ruin_signals` for each ruin type. A misresolution (cache reads green when it's in a red ruin) silently hands out wrong-tier loot

- [ ] **Planet interior zone resolution**: the retry-on-timer logic (6 attempts, 10s apart) handles planet mapzone registration lag. Verify this actually fires and resolves correctly for caches placed on planet ruins — particularly that `GLOB.overmap_planets` is populated by the time the retries complete

### P1 — Should ship before calling stable

- [ ] **Loot table balance pass**: the `loot_green/yellow/red` and `rare_loot_*` tables in `zone_loot.dm` are first-draft. Balance them against the black-market price ladder in `shop.dm` — an item's table weight should inversely track its voucher price. Reference: a green cache should feel like useful consumables/minor gear; yellow should occasionally have something worth the trip; red should have things worth fighting over
- [ ] **Expand placement to more ruin sets**: currently only placed in 2 beach ruins. Minimum viable coverage before stable:
  - [ ] Wasteland ruins (biggest pool, ~40 ruins — pick 5-10 good candidates)
  - [ ] Jungle ruins
  - [ ] Space ruins (already in red zone by definition, so always red-table rolls)
  - [ ] Lava/ice ruins
  - Placement rule: guarded spots only (behind the ruin's main threat, not by the entrance)
- [ ] **Rare variant placement**: `/zone_loot/syndicate/rare` exists but isn't mapped anywhere. Place at least 1-2 in genuinely hard-to-reach spots (behind a boss mob, locked room) in red-zone ruins; this is the top-of-ladder "jackpot" moment the design calls for
- [ ] **Loot roll count tuning**: `loot_rolls_min/max` on the syndicate config — verify the range feels right (too few rolls and a cache feels disappointing; too many and it trivializes the rarity)
- [ ] **First playtest**: take a ship into ruins with caches placed and open them. Does the variance feel exciting? Do green caches feel appropriately modest vs. red?

### P2 — Nice to have, not blocking stable

- [ ] **More cache configs**: beyond syndicate, the system supports other configs. Natural follow-ons: corporate/salvage cache (non-syndicate military gear), medical cache (trauma kits, drugs), ship-parts cache (hull plating, circuit boards). Each is a ~10 line subtype
- [ ] **Ability provisioning items** as rare-table entries: injectors, one-use spell items — pending the [[Antag-boons|Antag-extraction]] bucket-2 design session; the cache is the obvious delivery vehicle
- [ ] **Visual distinction between cache tiers**: currently all syndicate caches look the same regardless of zone. A tinted or reskinned rare crate variant would let players know at a glance they've found something special
- [ ] **Remaining ruin sets**: after the P1 sampling, roll caches into *all* ruin sets as part of the Progression Phase-2 TG-loot rebalance (replace mapped TG loot with zone caches)

---

## Open questions

- Should the **number of loot rolls** also scale with zone (green gets 1-2, red gets 3-5), or just the *quality* of the table? Scaling both would make red caches feel dramatically different, but might make green feel pointless
- Should there ever be a **player-craftable or deployable** loot cache (e.g., a salvage beacon that calls in a drop pod with zone-appropriate loot), or is placement always by mapping?
- Does the rare z-level-recycle exploit window (cache spawns, planet unloads, z-level reassigned before cache opens) need a code fix, or is it acceptable as a documented near-impossibility?

---
name: Voidcrew progression spine
description: Decisions — the core loop, the four power axes, what zones actually govern, the two-branch endgame, and the build order.
type: design
---

# Progression

> The design backbone the planet-content work hangs off. Decide the loop first; every other piece of content (loot, mobs, quests, flora, events) is then just "what's its job in the loop."

## Core loop

> **Survey → land → survive / hunt / extract on the surface → haul value home (loot, ore, specimens, data) → convert it to power → push into deadlier zones → endgame.**

The fantasy is **the climb**. PvP is one payoff of the climb, not the goal.

## Four power axes

Everything hauled home converts into one of:

1. **Personal gear** — guns, armor, tools, acquired abilities (the combat-forward core).
2. **Ship** — [[modules/ship_upgrades]], [[modules/ship_combat]].
3. **Research / tech** — [[modules/research]].
4. **Economy** — credits in the ship account ([[modules/cargo]], [[modules/missions]]).

## Zones govern PvP, not power

- **Green** = no PvP · **Yellow** = rob-only · **Red** = full PvP. (Already enforced in-map.)
- **Gear and abilities are usable in any zone** — against mobs and the environment everywhere. Zones restrict only what you may do **to other players**.
- **Loot/abilities tier by where they *drop*** (source difficulty), not where they're used. Deeper zone = harder content = better drops.
- **Keystone work (Phase 1):** build content-scaling hooks (biome severity, mob spawns, loot tables, ore yields) off `turf.current_zone.zone_type`. Build once → every later addition is auto-tiered. See [[modules/overmap]].
- Reversibility is already zone-encoded (green safe → yellow rob → red kill), so the long-round / ship-investment problem is solved with no separate destruction system.

## Two-branch endgame

The climb forks at the top; both reuse the same content.

- **PvE capstone — megafauna** (see below). The classic /tg/ loop ("gear up specifically to kill one"), kept at the apex.
- **PvP capstone — red-zone dominance.** Not a role (see [[Antag-boons|Antag-extraction]]). A fully-geared crew contesting the deepest red zones against other crews and over scarce objectives (system-wide competitive events — [[Ideas]]).

## Megafauna — the PvE summit (not a power source)

- **Apex, end-tier, limited-pool raid bosses.** The *destination* of the gear climb, not a step on it.
- **Their drops are top-of-curve rewards.** The routine power that gets a player there comes from ordinary fauna (goliaths, basilisks, `lavaland_mob` pool), flora, reagents, ruin loot, artifacts.
- **Never use them as casual gates** (no "ruin guarded by a megafauna," no routine "dissect a megafauna" quest).
- **Limited pool × planet recycling is a real tension.** Megafauna must not re-roll every recycle. Track them **globally** (a handful of named threats across the overmap), not per-planet.

## Build order

| Phase | Work | Spriting? |
|---|---|---|
| **0 — warm-up** | Starter ship fixes (missing basic functionality) | none |
| **1 — keystone** | Zone-scaling framework + mob audit (what mobs drop / how they integrate) | none |
| **2 — content into the frame** | Loot rebalance (combat-tier the TG ruin tables), mob drops & purpose, flora/fauna purpose | mostly none |
| **3 — spriting-gated** | New guns / combat items | yes |
| **4 — the "why"** | Real quests (combat / hunt / discovery / science / collection / medical-dissection) | some |
| **5 — endgame** | System-wide competitive events | some |

## Open questions

- Zone → content scaling formula (linear multiplier? discrete loot-table swaps? both?).
- Megafauna global cap and respawn cadence relative to planet recycling.
- Which power axis is the *primary* spine vs. supporting (gear game? ship game? balanced?).
- Competitive system events: co-op-vs-environment, crew-vs-crew, or both.

## Related systems

- [[Antag-boons|Antag-extraction]] — TG antag gear/abilities/monsters become loot/powers/fauna feeding these axes, not a role
- [[modules/overmap]] — zones, planets, recycling
- [[modules/missions]] — the contract layer that becomes Phase 4 quests
- [[modules/mining]] — the /tg/ ancestor loop (gear up → hunt megafauna) Voidcrew generalizes
- [[Ideas]] / [[Roadmap]] — endgame seeds and in-flight work

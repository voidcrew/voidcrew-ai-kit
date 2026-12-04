---
name: Loot
description: Zone-aware loot caches and zone-scaled guard markers. Nine loot themes each own a four-tier pool; the spawn zone sets how many draws a cache gets and how the odds lean. Plus the flat abandoned-crate channel. Enforced by a unit test.
type: feature
status: alpha
category: economy-supply
related: [Loot-economy, Loot-audit, Rare-loot-uniques, Progression, modules/overmap, modules/trade, modules/missions, modules/weapons_bench, modules/cyberware]
last-touched: 2026-11-09
---

# Loot

> Crack open the same cache in the safe ring and you usually get the common stuff; crack it open deep in the red and you get more items and the top of the table far more often. Loot scales by where it drops, not by what you carry.

## Overview

The loot module is the "gamble channel" of [[Loot-economy]] (ruin drops). It has two container families and one guard family:

- **Zone caches** (`/obj/structure/closet/crate/zone_loot`) — hand-mapped themed caches that roll their contents from a `/datum/loot_theme` when first opened. The overmap zone they spawned in decides the number of draws and the tier odds.
- **Zone mob markers** (`/obj/effect/zone_mobs`) — the danger-side twin. Mapper-placed markers that roll a guard pack's size and strength from the same zone.
- **The abandoned crate** — tg's deca-code crate, retabled as a flat, zone-independent freight channel.

Shop prices are the "certainty channel", and the cache tables are tuned against them: each theme lists the shop SKUs its weights track (`theme_skus`), so the gamble and the certainty channel stay on one price curve.

**Design history, in brief:**

- 2026-06-11 — first zone cache (syndicate), mapped-only placement (no automatic spawning).
- 2026-07-15/16 — raid-cache themes (research, plunder, occult, industrial, medical) for the rumor-chart rare ruins; gear-identity themes (armory, expedition, wardrobe); `zone_mobs` guard markers; mass placement across voidcrew ruins.
- 2026-07-21 — loot-audit refactor ([[Loot-audit]]): `/datum/loot_theme` singletons, one file per theme holding tables, crate subtype, guard markers and SKU cross-references; shared `/datum/zone_resolver`; draws without replacement; the megafauna ban.
- ~2026-08-03 — **tier model replaced the per-zone tables.** Each theme is now one pool cut into four quality tiers (common, uncommon, prime, unique). Zone no longer picks a table; it only scales draw count and tier odds, so every band can reach every tier. The old `loot_green/yellow/red` tables and the separate `/rare` cache variants are gone. Authored one-of-a-kind items ([[Rare-loot-uniques]]) became the fourth tier.
- 2026-08-25 — the abandoned crate joins as the flat second channel (see below).

## How it works

**Zone caches.** A cache subtype is a one-line config pointing `theme` at a `/datum/loot_theme`. On `LateInitialize()` the cache records `spawn_turf` and starts a `/datum/zone_resolver` against it. Value is pinned to the spawn point: hauling an unopened cache somewhere richer never changes it. `PopulateContents()` (lazy, first open or break) makes one last synchronous resolve and otherwise falls back to green.

On populate the cache copies the theme's four tables and calls `roll_loot_draws()`: `rand(draws_min, draws_max) + bonus_draws` draws, each picking a tier by the zone's odds and then an item from that tier without replacement. An exhausted tier walks **down** to the next tier, never up. Every looted ballistic gun also spawns one spare reload from `GLOB.loot_gun_spare_ammo`.

The whole balance surface is in `voidcrew/_DEFINES/loot.dm`:

| Zone | Draws | Common / Uncommon / Prime / Unique odds |
|---|---|---|
| Green | 2–3 | 64 / 28 / 7 / 1 |
| Yellow | 3–4 | 34 / 44 / 20 / 2 |
| Red | 4–5 | 14 / 38 / 45 / 3 |

Unique odds compound over draws: a 3-weight unique tier in red reaches a unique in a noticeable share of caches. There is deliberately no global "already dropped" registry, so a long round can repeat a unique. Uniques carry `TRAIT_NO_REPLICATE` so duplicators must refuse to copy them. `bonus_draws` scales amount only; `/zone_loot/syndicate/reinforced` (the black market's premium cache SKU) uses `bonus_draws = 2`.

**Themes** (`themes/<theme>.dm`, nine): armory, expedition, industrial, medical, occult, plunder, research, syndicate, wardrobe. Each file owns the theme datum (`loot_common`, `loot_uncommon`, `loot_prime`, `loot_uniques`, `guard_themes`, `theme_skus`), its crate subtype, and its guard-marker subtypes. Gun blueprints ([[modules/weapons_bench]]) and cyberware ([[modules/cyberware]]) ride these tables at tiers matching their shop prices. `GLOB.loot_themes` holds the singletons.

**Uniques** (`uniques/<theme>.dm`, nine files) — the authored one-of-a-kind items for each theme's unique tier, each with a bespoke mechanic. Design catalog: [[Rare-loot-uniques]].

**Zone mob markers** (`zone_mobs.dm`). Not under `/obj/effect/spawner` (that base deletes itself in `Initialize` and would kill the retry window). Each marker resolves its zone through the same resolver, rolls a count from `count_green/yellow/red` and a mob from `mobs_green/yellow/red`, scatters the pack over nearby open turfs, and deletes itself. Unresolvable zones fall back to green. Themes: pirate, syndicate, cult, undead, bug, wildlife, robot, each with a `/boss` single-slot setpiece (lieutenant in green up to an elite in red), plus `asteroid` (vacuum-proof mining fauna, used by meteor-storm fields). Runtime spawns can pass a count override, `new /obj/effect/zone_mobs/pirate(T, list(1, 2))`; this is how [[modules/missions]] wave events and drug-smuggling ambushes spawn guards.

**Zone resolution.** `/datum/zone_resolver` (`zone_resolution.dm`) calls `SSovermap_zones.get_zone_type_anywhere(turf)` up to 6 times, 10 seconds apart, then reports null. `get_zone_type_anywhere()` (in the overmap module's `zone_controller.dm`) resolves overmap turfs directly and interior turfs by finding the owning overmap object (space-ruin reservations, trader outposts, and planet mapzones via `GLOB.overmap_planets`). It returns null for turfs not tied to the overmap (ship interiors, CentCom).

**The abandoned crate** (`abandoned_crate.dm`). tg's `/obj/structure/closet/crate/secure/loot` used to pay mostly gag items. Its `spawn_loot()` is overridden to roll `ABANDONED_CRATE_DRAWS_MIN/MAX` (5–7) draws at `ABANDONED_CRATE_ODDS` (common 45 / uncommon 35 / prime 20) through the same `roll_loot_draws()`, from three flat GLOB tables. It is deliberately not a zone cache and not a loot theme: one profile everywhere, no unique tier, ceiling below the themed caches. **The lock is what it charges instead of a zone**: loot only spawns from the correct-code branch of `attack_hand()`, and `boom()` dumps an empty crate, so blowing, cutting or emagging it pays nothing. Content identity is commercial freight (plasteel, medkits, surplus and civilian guns, clothing, any-class ship parts via `/obj/effect/spawner/random/ship_parts`, a loaded bluespace RPED at long odds), which keeps it off the armory theme's sec-issue ladder.

**Gene injectors** (`gene_injectors.dm`, 2026-11). One permanent single-use injector per positive gene power, 50 in all, `/obj/item/dnainjector/loot/<power>`, spread across the nine themes by flavour (T1 powers common, T2 uncommon, T3 prime, game-warping ones such as Hulk, X-Ray, Telekinesis, Laser Eyes and the DNA-vault powers on the unique shelf, weights 1-3). Unlike stock tg injectors they check the target first (alive, has genes, species, health, head, conflicts, already has it) and stay unused if the gene would not take. All carry `TRAIT_NO_REPLICATE`. Bought syndicate caches strip `/obj/item/dnainjector` like guns and chrome. Supporting fixes: the seven DNA-vault mutations in `code/modules/station_goals/vault_mutation.dm` got an `if(!.) return` guard (a failed acquisition used to keep the buff), Laser Eyes costs major instability (`voidcrew/edits/datums/mutations/sight.dm`), and Shock Touch and the Mending Touch smite count as outpost PvP aggression (`modules/trade/outpost_security.dm`). Not loot: Clever (does nothing for a playable species), and the Ork, Wizardly and Superhuman hulks. Ratings sit in `tools/gear_catalog/ratings/medical.json` under "gene injectors". Placement and odds came from a design review kept outside the repo; nothing is playtested.

**Loot guns** (`loot_guns.dm`). Unpinned `/unrestricted` variants of a few guns (Cybersun carbine, accelerator laser cannon, temperature gun) so ruin prizes can actually fire, and a clown-pin-free override of the armory contraband spawner. The pin economy elsewhere is unchanged.

**Placement.** By mapping only. Roughly 250 voidcrew ruin maps carry caches and guard markers. The rumor-chart rare ruins (`_maps/voidcrew/RandomRuins/SpaceRuins/rare_*.dmm`) each carry themed caches, guards and a boss marker or hand-placed setpiece.

## Key files

- `voidcrew/_DEFINES/loot.dm` — tier keys, per-zone draws and odds, `ABANDONED_CRATE_*`, `TRAIT_NO_REPLICATE`
- `voidcrew/modules/loot/zone_loot.dm` — cache base type, spawn pinning, `GLOB.loot_gun_spare_ammo`, shared `roll_loot_draws()` / `draw_loot_from_tier()`
- `voidcrew/modules/loot/themes/_theme.dm` — `/datum/loot_theme` base and `GLOB.loot_themes`
- `voidcrew/modules/loot/themes/<theme>.dm` (×9) — per-theme tables, crate subtype, guard markers, SKU cross-references
- `voidcrew/modules/loot/uniques/<theme>.dm` (×9) — authored unique items
- `voidcrew/modules/loot/icons/` — sprites for the uniques (world, worn, inhand, 64px inhand)
- `voidcrew/modules/loot/zone_mobs.dm` — base zone-scaled mob marker
- `voidcrew/modules/loot/zone_resolution.dm` — `/datum/zone_resolver`
- `voidcrew/modules/loot/abandoned_crate.dm` — freight tables and the deca-code crate's `spawn_loot()` override
- `voidcrew/modules/loot/gene_injectors.dm` — loot gene injectors (checked, never wasted, no-replicate); tests in `voidcrew/modules/unit_tests/voidcrew_gene_injector_loot.dm`
- `voidcrew/modules/loot/loot_guns.dm` — unpinned loot gun variants, contraband spawner override
- `voidcrew/modules/admin/feature_testing.dm` — admin verbs "Loot: Spawn Zone Cache", "Loot: Preview Zone Tables", "Loot: Preview Abandoned Crate", "Loot: Spawn All Uniques"
- `code/modules/unit_tests/voidcrew_loot.dm` — table hygiene (no empty tiers, no duplicates across tiers, valid SKUs), reachability (authored content must be mapped, sold or spawned), every cache needs a guard, megafauna ban for tables and shipped maps (14-map arena whitelist), rumor-chart ruins stocked and guarded, outpost areas repel megafauna
- `voidcrew/modules/overmap/code/modules/overmap/zones/zone_controller.dm` — `get_zone_type_anywhere()`, interior-to-overmap resolution

## Related systems

- [[Loot-economy]] — this is acquisition channel 1 (ruin drops).
- [[Progression]] — zone-scaling keystone: zones scale amounts and odds, not kinds.
- [[Rare-loot-uniques]] — the design catalog behind the unique tier.
- [[modules/overmap]] — zone rings and the reservation/mapzone plumbing the resolver walks; meteor-storm fields spawn expedition caches and asteroid markers at runtime.
- [[modules/trade]] — shop SKUs are the balance reference (`theme_skus`); the black market sells mystery and reinforced caches; rumor charts sell the rare ruins.
- [[modules/weapons_bench]] — blueprints in these tables are the "find" half of the blueprint-to-gun pipeline.
- [[modules/cyberware]] — chrome enters cache tables at tiers matching the ripperdoc's prices.
- [[modules/missions]] — mission waves and ambushes spawn `zone_mobs` markers with count overrides.
- [[modules/lich]] — the lair's guards and caches are occult-theme markers; its hoard is calibrated below the occult ceiling.

## Status & known issues

- Status: `alpha` — shipped on master in the 2026-09-07 merge; table weights are still first-draft.
- [ ] **All theme tables need a balance pass.** Weights and contents are first drafts, never playtested (the theme files carry their own TODOs). Balance reference: each theme's `theme_skus`.
- [ ] **Abandoned crate tables are first-draft and unplaytested.** Tuned against outpost shelf prices (plasteel ×20 = 900 cr, jetpack = 2100 cr, RCD = 2400 cr). Preview with "Loot: Preview Abandoned Crate".
- [ ] Judgment call to revisit: the wt550 blueprint sits in the abandoned crate's prime tier. [[Loot-economy]]'s principle is "guarded, not just located deeper"; the argument for it is that the deca-code lock is the vault. One line to remove if it plays wrong.
- [ ] Residual exploit window: if a cache's zone cannot resolve before its planet unloads and the z-level is recycled to a different planet, a later resolve could read the wrong zone. It needs an unopened cache hauled off and the planet despawned within about a minute of cache init.
- [ ] Stale code comments: the `zone_mobs.dm` header still says "every ruin with a /rare cache must carry a /boss marker", and each `uniques/*.dm` header says the items are "not wired into the loot tables yet". Both predate the tier model; the rare variant is gone and the uniques are wired in as the fourth tier.
- Hard rule: **no megafauna in the zone system or as generic cache guards** (including the fork's `/mob/living/basic/boss` tier). The 14 purpose-built arena ruins keep theirs and are whitelisted in the unit test; megafauna in any other ruin map fails the build.
- Last meaningful change: 2026-09-07

## Ideas / future work

- More themes: a corporate/salvage cache (non-syndicate gear).
- Map caches into the remaining ruin sets (Progression Phase 2).
- Ability-provisioning items: gene injectors are in (see above); one-use spellbooks as prime or unique entries — see [[Antag-boons]].
- A shop route for gene injectors, priced against the loot odds; would need the medical category to gain a price band first.

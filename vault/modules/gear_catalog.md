---
name: Gear catalog
description: A catalog of what every item does and how players get it, tracked tier ratings for all gear, and a pull request check on reputation gates and prices
type: feature
status: wip
category: infrastructure
related: [modules/trade, modules/loot, modules/research, modules/metrics, Economy-audit]
last-touched: 2026-11-04
---

# Gear catalog

> Every piece of gear has a tier in a tracked file, chosen by comparing it with its peers, and a pull request check stops gear being sold, printed or crafted below the reputation its tier needs.

## Overview

Built November 2026 after the balance pass. Before this, tiers lived in loot tables and people's heads, and nothing recorded how an item could be obtained. The pilot rated guns and eyewear and the owner kept it. The procedure is in the [`gear-rating` skill](../../skills/gear-rating/SKILL.md); this page is the map.

Three layers:

1. **Facts (generated, gitignored):** a dump in a running world plus a static read of shops, cargo, research, crafting, loot and maps, written to `data/gear_catalog/`.
2. **Ratings (tracked):** `tools/gear_catalog/ratings/<category>.json`. Tier, group, rank, one line of reason, confidence, and a hash of the facts when rated.
3. **Check (CI):** `tools/ci/check_gear_ratings.py`, static, about 15 seconds.

## Key files

- `tools/gear_catalog/categories.py`: what's gear and what isn't; the note rule's plumbing lists.
- `tools/gear_catalog/world.py`: runs the dump. `voidcrew/modules/unit_tests/gear_catalog_dump.dm`, behind `GEAR_CATALOG_DUMP`, does the recording.
- `tools/gear_catalog/build.py`, `sections.py`, `combat.py`: turn the dump and source into item files. `sheets.py` makes the compact tables readers use.
- `tools/gear_catalog/static_sources.py`, `offers.py`, `sources.py`, `dm_reader.py`, `recipes.py`: the static read. `load_static()` is what the check imports.
- `tools/gear_catalog/scoring.py`: the gun score. Green is under 40, red is 110 and up, against a man in a vest at 5 tiles.
- `tools/gear_catalog/ratings.py`: validation, `stale`, `merge`, `sync`.
- `tools/gear_catalog/policy.json`, `exceptions.json`: reputation per tier, price bands, deliberate exceptions.

## Status and known issues

Nothing here is playtested. Ratings come from stats, code and comparison, and special-effect items are judgment calls.

- **The PR check can't see stat changes,** because it has no running world. A stat change is caught by `stale` on the next full run.
- **Runtime changes aren't modeled:** fantasy prefixes, MOD fitting benches, modkits.
- **Owner rule for balance fixes:** no nerfs. A strong item gets a reputation gate, a move or a new route, never a stat cut or a higher price. A bug fix that would weaken an item is held and named to the owner.
- **Reputation is the only thing checked on a route.** Research points and rare materials are real gates too, and the check doesn't weigh them.
- **Exceptions hide further changes.** An exception covers a route and rule, so an item already excepted for its price isn't rechecked if the price moves again. The open exceptions left are areas the owner ruled out for now: warheads, the valve and emag crates, and the black market uplink.
- **Hand scores:** guns whose power is a special effect carry a stated hand adjustment in `score_inputs`.

## Related

- [[modules/trade]]: shops and reputation steps the check reads.
- [[modules/research]]: nodes and `zone_permission`.
- [[modules/loot]]: routes deliberately not checked.
- [[modules/metrics]]: where real-round evidence would come from.

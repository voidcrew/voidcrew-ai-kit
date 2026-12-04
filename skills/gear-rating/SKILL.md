---
name: gear-rating
description: Rate Voidcrew (tg-voidcrew, BYOND/SS13) gear into green, yellow, red, above or none with every peer in view, using the catalog in tools/gear_catalog. Use when gear is added or its stats change, when the gear rating check fails on a pull request, when someone asks what tier an item should be or whether it's priced or gated right, or when extending ratings to a new category.
---

# Gear rating

The game keeps a tier for every piece of gear in `tools/gear_catalog/ratings/<category>.json`. A pull request check, `tools/ci/check_gear_ratings.py`, fails when gear is sold, printed or crafted below the reputation its tier needs, when a shop price falls outside its band, or when gear with a route has no rating.

Ratings need no owner approval and count as soon as they're merged. The owner doesn't review them line by line. **Never ask the owner to check a rating.** They hear about three things only: design questions only they can answer, the biggest mismatches, and strong items rated with low confidence or that land in a different tier when rated twice. If the owner rules on an item, set `"locked": true` on it by hand; nothing overwrites a locked tier.

## The method, and why it works

**Never rate an item alone.** Rated alone, mesons look superb because they see through walls. Beside thermals, with a price of about 2 credits of material, they're plainly green. So every rating happens with the whole family in view, and:

- **Facts come from a script**, because inheritance and `Initialize()` make reading source unreliable.
- **Notes cover what numbers can't show.** A cheap reader reads the code for items with special behaviour and writes plain facts, no opinions.
- **A strong reader rates by comparison.** Power sets the tier. Availability doesn't set the tier, but it decides how much an item matters.

## Procedure

When a check fails or an item looks too strong, **fix it with reputation, a move or a route. Don't cut its stats or raise its price:** that's the owner's rule. If the only fix would weaken the item, say so and leave it.

Run everything from the checkout's root. Facts go to `data/gear_catalog/`, gitignored.

1. **Refresh the facts.**
   - `python -m tools.gear_catalog dump`: only when item stats changed. Runs one private world, about 7 minutes, Windows only. Read the agent rules on test worlds first.
   - `python -m tools.gear_catalog build`: about a minute. Enough when only prices, maps, research, loot or crafting changed.
2. **See what needs work:** `python -m tools.gear_catalog stale` lists items that are **new**, **changed** since they were rated, or **removed**. Nothing listed means you're done.
3. **Write notes.** `python -m tools.gear_catalog notes` writes `notes/batch-<N>.json`, only for owner types with no note yet. Give each batch to one reader (Sonnet at high effort) with `references/notes-brief.md`, writing `notes/out-<N>.jsonl`. Each reader only reads code.
4. **Make the sheets:** `python -m tools.gear_catalog sheet <category>`, or `all`. One row per obtainable item, similar items together.
5. **Rate.** One reader (Opus at high effort) per family of comparable categories, with `references/rating-brief.md`. Even if one item changed, the reader sees the whole sheet and the existing ratings, and only rates what's new or changed. Output goes to `data/gear_catalog/rating-out/`.
6. **Merge and sync.** `python -m tools.gear_catalog merge <file>` validates a file, stamps hashes, takes notes and refuses to change a locked tier. `python -m tools.gear_catalog sync` gives every unrated path its mechanical reason.
7. **Check:** `python -m tools.ci.check_gear_ratings`. Each error says what to do: fix the gate or price, change the rating, or add an exception.
8. **Report** the short list above, and nothing else, to the owner.

A single new item in a clear family doesn't need a whole run: add its row to the ratings file by hand beside its peers (an empty `hash` is allowed) and let the next full run stamp it. That's also what a contributor with no catalog does.

## Rules the check enforces

`tools/gear_catalog/policy.json` holds them.

- **Reputation:** green is public, yellow needs the yellow step (4), red needs advanced (11). `above` must have no checked route. `none` isn't gated.
- **Checked routes:** shops, cargo, order consoles, other sellers, printing, crafting, items made by use. Printing goes by the research node with its prerequisites.
- **Never checked:** loot, map placement, starting gear, peddlers, disk-only designs and designs behind hidden research. **Crew reputation gates what crews buy, research and get offered; exploration and looting may bypass it on purpose.**
- **Crafting:** the gate is the highest, across ingredients, of that ingredient's lowest reputation. If an ingredient has no checked route, it has to be found, so the recipe is exempt, unless `ordinary_ingredients` in the policy says any crew can get it.
- **Prices:** credits + vouchers x `VOUCHER_CREDIT_VALUE`, against the band for that category and tier.

`tools/gear_catalog/exceptions.json` holds deliberate exceptions, each naming the specific route and a reason. A stale exception fails the check, so the list stays honest. Open balance questions live here too, with a reason starting `Open:`, until someone decides them. An exception covers a route and rule, not a value: an item excepted for its price isn't rechecked if the price moves again.

## Extending to a new category

Add its prefix to `CATEGORIES` and `GEAR_CATEGORIES` in `tools/gear_catalog/categories.py`. If a reader needs stats the sheet doesn't show, add a section in `sections.py` and `sheets.py`, and to the dump if the data isn't there. Then follow the procedure.

## Traps

- **Give each reader a private scratch folder.** Readers sharing one have overwritten each other's helper scripts.
- **Tracked files must stay free of AI mentions and private details,** in reasons and methods as well as code. No tracked Markdown: usage lives in `--help`.
- **Stats change at runtime.** Fantasy prefixes, MOD fitting benches, modkits and upgrades move numbers the dump can't see. Say so in the reason when it matters.
- **Don't trust a surprising finding.** Check it in the code before telling the owner. Nothing here is playtested, so say that too.

Vault page: `vault/modules/gear_catalog.md`.

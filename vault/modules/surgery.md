---
name: Surgery
description: Research-gated tier ladder for experimental dissection (Dissection, Advanced, Superior, Elite), with reopenable corpses so higher tiers collect the difference.
type: feature
status: stable
category: bio-medical
related: [edits/surgery, modules/research, core/defines-and-helpers]
last-touched: 2026-09-14
---

# Surgery

> Experimental dissection turned into a four-step research ladder. Each tier is faster and pays more research points per corpse, and a corpse opened at a low tier can be reopened later by a better tier for the difference.

## Overview

Upstream /tg/ has one experimental dissection surgery that turns a corpse into research notes. Voidcrew makes the base surgery free (no research needed) and adds Advanced, Superior and Elite tiers unlocked through the techweb. The operating computer only offers the best tier it knows.

The payout curve is deliberately shallow. The basic tier is worth doing on its own, and the top tier is a steady improvement, not a jackpot. Bodies are not wasted when the crew researches a better tier: `dissection_points_paid` on the mob records what has already been extracted, and a higher tier pays only the remainder.

## How it works

- `/datum/surgery/advanced/experimental_dissection` ("Dissection") sets `requires_tech = FALSE` and `replaced_by` the Advanced tier. The tiers chain through `replaced_by`: Advanced → Superior → Elite. Elite sets `replaced_by = null`.
- Step base values (baseline human corpse) and step times:

| Tier | Points | Step time |
|---|---|---|
| Dissection | 100 | 12 s (upstream) |
| Advanced | 200 | 8 s |
| Superior | 400 | 4 s |
| Elite | 600 | 1 s |

- `check_value()` in the upstream step scales the base value by target: monkey ÷5, abductor ×4, golem or zombie ×3, jellyperson or podperson ×2, alien royal ×10, alien adult ×5, megafauna ×10, lavaland elite ×3, any other mob with a melee attack ÷3, passive critters ÷6.
- `/mob/living/var/dissection_points_paid` tracks what has been paid out. `dissection_value_remaining()` prices a body for a tier using a cached `pricing_step`, so the check on every scalpel click does not allocate.
- VOIDCREW EDITs in `code/modules/surgery/experimental_dissection.dm`:
  - `can_start()` lets a dissected body be reopened while a tier still has value left in it.
  - `success()` pays only the difference and records it.
  - `failure()` pays 1% of the remaining value, marks the rest as spent, and still adds `TRAIT_DISSECTED` so a botch cannot be retried for free.
- Research notes (`/obj/item/research_notes`) are turned in at an R&D console (`voidcrew/modules/research/edits/_rd_consoles.dm`).
- Unlocks: Advanced in `surgery_adv`, Superior in `surgery_exp`, Elite in `alien_surgery` (`voidcrew/modules/research/techweb_nodes.dm`, designs in `voidcrew/modules/research/designs/medical_designs.dm`).

## Key files

- `voidcrew/modules/surgery/experimental_dissection.dm` — tier datums, step values, `dissection_points_paid`, `dissection_value_remaining()`
- `code/modules/surgery/experimental_dissection.dm` — upstream step with the VOIDCREW EDITs (reopen, partial payout, botch rule) and `check_value()`
- `voidcrew/modules/research/designs/medical_designs.dm` — tier designs
- `voidcrew/modules/research/techweb_nodes.dm` — which nodes unlock each tier
- `code/modules/unit_tests/voidcrew_dissection_tiers.dm` — checks that exactly one tier is offered at each research step

## Related systems

- [[edits/surgery]] — sibling surgery overrides (natural beheading); different feature
- [[modules/research]] — nodes unlock the tiers, and dissection notes are a research point source
- [[core/defines-and-helpers]] — species and mob checks (`ismonkey`, `isgolem`, `ismegafauna`, ...) used by `check_value()`

## Status & known issues

- Status: stable
- Fixed 2026-09-14: Elite inherited `replaced_by` from the base tier, so researching Elite hid every dissection. The unit test now guards this.
- [ ] `check_value()` lives in upstream code with voidcrew fauna rules folded in. Merge conflicts on upstream updates are likely.
- Last meaningful change: 2026-09-14

## Ideas / future work

- Tier-specific flavor text so players can tell which tier they are running.
- **Cloning grows you in a vat over time** — replace instant clone-pod respawn with a vat-grow timer, so medical has to plan around it.

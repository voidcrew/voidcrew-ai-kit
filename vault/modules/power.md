---
name: Power
description: Overrides on /tg/'s PACMAN portable generator — longer burn per sheet, part-driven output/capacity/efficiency scaling, and a retuned uranium board profile.
type: feature
status: stable
category: tech-systems
related: [modules/shuttle, modules/trade, modules/ship_upgrades, modules/player_outposts, core/machinery]
last-touched: 2026-09-07
---

# Power

> A small set of overrides on /tg/'s PACMAN portable generator: a longer burn per sheet, stock-part scaling where every part slot matters, and a toned-down uranium mode.

## Overview

The module is one file, `port_gen.dm`. It adds no new generator types. It patches `/obj/machinery/power/port_gen/pacman` so a portable generator is a sensible backup power source on a small ship: fuel lasts longer, and each of its three stock parts (capacitor, matter bin, micro-laser) improves one thing.

PACMANs show up as a general-store purchase, in the Goon hull's PACMAN engineering module, and in the starter power bay of player outpost shells.

## How it works

- **Base burn.** `time_per_sheet = 260` (stock /tg/ is 180).
- **Stored baselines.** `Initialize` caches `base_power_gen`, `base_max_sheets` and `base_time_per_sheet` from the type's initial values. `RefreshParts()` always scales from these, so repeated part swaps give the same result and the uranium profile survives an RPED pass.
- **Part scaling (`RefreshParts`).** Uses the Voidcrew helper `total_part_rating()` (`voidcrew/_HELPERS/stock_parts.dm`). A missing part counts as rating 1, not 0.
  - Capacitors: `power_gen = base_power_gen × rating`. A tier-1 build matches stock /tg/ output (10 kJ); tier 4 is 4×.
  - Matter bins: `max_sheets = base_max_sheets × rating²` (50 / 200 / 450 / 800 on the plasma profile).
  - Micro-lasers: each tier past 1 stretches a sheet 25% further (100 / 125 / 150 / 175% of `base_time_per_sheet`). Before September 2026 the laser rating went into a var nothing read, so the slot did nothing.
- **Uranium profile (`on_construction`).** The upstream `/obj/item/circuitboard/machine/pacman` has a `high_production_profile` flag, toggled with a screwdriver on the board ("high-power uranium mode"). Upstream's `on_construction` switches fuel to uranium at 30 kJ. Voidcrew runs that, then overrides the baseline to 15 kJ, 20 sheets and 85 s per sheet, refreshes the cached fuel name, and re-runs `RefreshParts()`.
- **Board recipe.** `voidcrew/objects/items/circuitboards/machines/machine_circuitboards.dm` changes the PACMAN board to need one matter bin, one micro-laser, one capacitor and 2 cable.
- **Examine.** The generator reports its current burn-chamber efficiency, so the laser upgrade is visible without reading code.

## Key files

- `voidcrew/modules/power/port_gen.dm` — the whole module (PACMAN overrides)
- `voidcrew/_HELPERS/stock_parts.dm` — `total_part_rating()`, sums tiers across datum and object stock parts
- `voidcrew/objects/items/circuitboards/machines/machine_circuitboards.dm` — Voidcrew PACMAN board recipe
- `code/modules/power/port_gen.dm` — upstream generator (reference)
- `code/game/objects/items/circuitboards/machines/machine_circuitboards.dm` — upstream board, declares `high_production_profile` (reference)

## Related systems

- [[modules/shuttle]] — ship engines and machines draw from the ship powernet; a PACMAN is the usual backup when the main supply is down.
- [[modules/trade]] — the general store sells a PACMAN (`/datum/shop_sku/general/portable_generator`) next to solid plasma.
- [[modules/ship_upgrades]] — the Goon hull's `goon_engineering_pacman` module maps one in.
- [[modules/player_outposts]] — outpost shells ship an unanchored PACMAN plus plasma in their starter power bay.
- [[core/machinery]] — the PACMAN is base /tg/ machinery; this module only patches it.

## Status & known issues

- Status: stable
- No FIXME/TODO markers.
- [ ] Uranium mode is 15 kJ per capacitor tier against 30 kJ upstream. TODO: needs human input on whether halving it was intended or is left over from the old doubling formula.
- Last meaningful change: 2026-09-07 (micro-lasers now buy fuel efficiency, baselines stored for idempotent refreshes, examine line added).

## Ideas / future work

- Voidcrew-native portable generators tuned for ship power profiles (RTG, fuel cell) instead of leaning on the PACMAN family.
- Show capacitor and matter-bin scaling in examine too (only efficiency is shown now).
- **Electrical storms charge SMESes by severity** — overmap weather becomes a power source instead of only a hazard.
- **Ion storms drain power** — the dual of the idea above (check current behaviour first).
- **Solar panels output more near the sun**, plus a heat shield, to make sun-proximity strategies viable; pairs with the survey-scanner-near-sun idea in [[modules/research]].

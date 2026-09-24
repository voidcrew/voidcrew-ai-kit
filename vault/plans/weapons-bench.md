---
name: Plan — Weapons bench
description: Production checklist for the blueprint → part → gun pipeline — what needs to happen before calling it stable
type: plan
related: [modules/weapons_bench, modules/loot, modules/trade, modules/research, Loot-economy]
---

# Plan: Weapons bench → stable

> Reference doc: [[modules/weapons_bench]]

> **⚠ Superseded 2026-07-14 (blueprints v2):** the bench-assembler flow this plan checklists no longer exists — blueprints are now crafting-menu recipes gated by carrying the schematic or a ckey neural imprint, with the bench surviving only as the recipes' machinery requirement. Six guns. See [[modules/weapons_bench]] for the current architecture and its open items; the P0 "first playtest" below is still the operative task, just against the new flow.

Landed 2026-06-13. Three guns (C-20r, L6 SAW, anti-materiel sniper). Blueprints come from ruin loot tables or trader SKUs. Each gun has an always-on part node + ammo node in the techweb. The bench is a dumb assembler: load blueprint + matching part + firing pin, click to assemble. Blueprints are retained (stealable by right-click eject). Has **not been playtested**.

---

## Production definition

- Sprites are final for the bench, blueprints, and gun parts (no placeholders)
- The assembly flow is self-explaining enough for a new player to attempt without help
- Balance has been through at least one playtest — node depths, blueprint costs, and loot weights are tuned
- Assembly has audio and tactile feedback
- The system doesn't crash on any common misuse (wrong part type, no pin, bench destroyed mid-assembly)

---

## Checklist

### P0 — Must fix before calling functional

- [ ] **First playtest**: this has never been tested with real players. Do a dedicated playtest session focused on the full pipeline: find or buy a blueprint → research the part node → print the part → source a firing pin → assemble at the bench → fire the gun. Catch any flow-breaks before doing polish work
- [ ] **Verify firing pin install**: the assembly proc does `QDEL_NULL(built.pin)` then `loaded_pin.gun_insert(built)`. Confirm this correctly removes the gun's default pin and installs the crew-supplied one — if `gun_insert` has side effects or requirements (the gun must be unloaded, specific pin type), they need to be handled
- [ ] **Wrong-part UX**: if a player loads a blueprint for the L6 SAW and then tries to insert a C-20r part, what happens? Verify the bench rejects mismatched parts with a clear message (not a silent no-op)
- [ ] **Bench destroyed mid-assembly**: if the bench is deconstructed or destroyed during the `do_after` assembly, the `building = TRUE` guard should prevent completion. Verify `Destroy()` / `on_deconstruction()` cleans up the `do_after` correctly and doesn't leave the player stuck

### P1 — Should ship before calling stable

- [ ] **Sprite audit**: the bench has `weapons_bench.dmi` with "bench" and "bench_on" states — verify these look intentional and not like a reused sprite. Blueprints and gun parts (from `blueprint.dm`) need non-placeholder icons; check what they currently use
- [ ] **TGUI panel**: the current interaction is `attackby` + examine text + balloon alerts. A minimal panel (loaded slots shown visually, required part name, assemble button, eject button) would make the state legible at a glance, especially for crews where a second player loads the part while the first has already loaded the blueprint
- [ ] **Assembly sound**: a mechanical assembly sound (3 seconds of tooling noises matching the `assembly_time`) is the minimum; a distinct "success" sound when the gun materializes
- [ ] **Balance pass after first playtest**: after the first session, tune:
  - Voucher prices for blueprints at trader (currently 5/5/3 — does the SAW feel worth 5 vouchers?)
  - Loot weights in the syndicate caches (is the blueprint too common? too rare?)
  - Research node depths (can crews realistically reach T4 `exotic_ammo` in a normal round?)
- [ ] **Stealable blueprint discoverability**: right-click eject is non-obvious. Add examine text that explicitly mentions "Right-click to eject loaded components" — this is already there per the code, but verify it's prominent enough. Alternatively, add a small "eject" button in the panel once TGUI lands
- [ ] **Firing pin source**: where do crews actually get firing pins? Verify there's a clear acquisition path (printed at the lathe from a design, or found in loot) and that the supply isn't a hidden bottleneck that stops the pipeline

### P2 — Nice to have, not blocking stable

- [ ] **More guns**: expand from 3 to 5-6. The per-gun file is pure data (~6 declarations). Priority targets: a shotgun, an energy weapon (no ammo node — recharge path instead), and an explosive launcher. Blocked on sprites for new parts/blueprints
- [ ] **Bench materials via ore silo**: a silo-fed material cost (e.g. 5 metal + 2 plasteel) as flavor friction per assembly. Currently part + pin is the only cost; materials would give the mining loop a small weapons-bench sink
- [ ] **Hidden-node alt (shelved)**: the always-on node model is decided; the alternative (blueprint scan reveals the node) is shelved. Don't revisit unless playtesting shows the always-on nodes devalue the blueprint find

---

## Open questions

- Should blueprints be one-per-ship or globally obtainable (i.e., can two ships both buy the same blueprint from the trader in the same round)? Currently they can — is competition for blueprints a design goal?
- What's the intended max-guns-per-round output of one blueprint? If a crew gets a SAW blueprint early they could print dozens of SAWs if they keep sourcing parts and pins — is there a natural cap, or is that intentional?
- Should there be a bench upgrade path (faster assembly, can hold two blueprints simultaneously, accepts energy cells for energy guns), or does the bench stay a fixed dumb assembler forever?

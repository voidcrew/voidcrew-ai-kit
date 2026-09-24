---
name: Planets audit & improvement plan
description: Full audit of the five planet types (generation, fauna, ruins, rewards) + phased improvement plan. Headline — planets are currently DISABLED and recycled planets come back barren.
type: audit
date: 2026-07-22
---

> [!note] Snapshot
> Snapshot from July 2026. Out of date: planets are no longer disabled. On master they come from dynamic overmap markers and are generated on first visit, as single-z regions packed up to four per level. Current behaviour: [[core/datums]], [[core/mapping]], [[modules/overmap]].

# Planets — audit & improvement plan

> Scope: all four directions at once — terrain & atmosphere, ecology & fauna, POIs & ruins, rewards & reasons to land. Audited against live code on `antag-dispersal`, 2026-07-22. Design spine: [[Progression]] (planets are the stage for the whole core loop).

## TL;DR

1. **Planets do not exist right now.** Commit `723d98688fb` ("LET THE GAMES BEGIN", 2026-07-18) zeroed every `*_planet_count` in `voidcrew/mapping/_mapping.dm`, and the midgame dynamic-planet spawner in `SSovermap.setup_planets()` is commented out. No other code path creates planet markers. Every planet-facing system is dead content until this is restored.
2. **Recycled planets come back broken.** The dynamic path (`spawn_dynamic_encounter`) never runs `populate_terrain` — no fauna, no flora, no features. Also: one unweighted ruin instead of a budgeted seed, no rivers, no zone danger scaling, and the marker relocates to a random square ignoring zone bands.
3. Content quality is wildly uneven per planet: **lava's biome table is a single biome copied into all 30 cells**, **beach has 2 ruins** (wasteland has ~50) and duplicates the base-datum biome table verbatim.
4. The reward layer (zone caches, zone mobs, TC veins, fauna harvests, planet-targeting missions) is well-built but almost entirely **ruin-mounted** — open terrain gives ore, geysers, and little else.

---

## How planets work today (verified)

Two lifecycle paths share one content pipeline:

**Roundstart path** (`SSmapping.loadWorld()` → `_mapping.dm`): each planet type loads `_maps/map_files/voidcrew/<type>.dmm` as a z-pair (surface + underground cave z). Zone band dealt up front via `next_planet_zone_band()` (shuffled GREEN/YELLOW/RED set — one of each per three planets). Terrain: `run_map_terrain_generation()` → area `RunTerrainGeneration()` → `/datum/map_generator/planet_generator.generate_terrain()` (heat×humidity noise → biome table lookup, CA caves above `mountain_height`). Population: tg's `run_map_terrain_population()` → `populate_terrain()` — flora/features/mobs per biome, **zone scaling applied here** (`ZONE_PLANET_MOB_CHANCE_MULT_*`, `dangerous_mob_spawn_list` upgrades, via `get_planet_zone_band_for_z()`). Ruins: `setup_ruins()` → `seedRuins()` with `lavaland_budget` config + `mineral_budget = 15`. Rivers: `setup_rivers()` (lava + ice only). `SSovermap.setup_planets()` then places markers in their dealt band.

**Dynamic path** (`/obj/structure/overmap/planet.load_level()` → `SSovermap.spawn_dynamic_encounter()`, in `planet.dm` / `overmap.dm`): fires on first dock after a recycle. Creates/reuses a mapzone z-level, sets the weather trait, loads **one** ruin (`ruin_list[pick(ruin_list)]`), calls `generate_terrain()` — and stops. `unload_level()` recycles when everyone leaves and `forceMove`s the marker to `get_unused_overmap_square()`.

Key inputs: `/datum/planet/*` biome tables (`voidcrew/datums/mapgen/planets/`), `/datum/biome/*` spawn lists (`.../biomes/`), `/datum/overmap/planet/*` identity+weather (`modules/overmap/.../behaviour/planets.dm`), area defs + generators (`dynamic_object_defines.dm`).

---

## Critical findings

### F1 — All planets disabled (P0)
`lava/ice/jungle/beach/wasteland_planet_count = 0` (`_mapping.dm:23-27`) since `723d98688fb`, presumably a perf toggle during colosseum work that never got reverted. `SSmapping.planets` stays empty → `setup_planets()` places nothing → `GLOB.overmap_planets` is empty. Dead downstream: helm "Planets" scan category, survey console, drop pods, planet-targeting missions (`mission_target.dm:195`), planetary goods (raw telecrystal / fauna harvests the black market ledger buys), every planet ruin pool, all five biome sets, the entire zone-scaled planet mob system.

### F2 — Dynamic/recycled planets are barren (P0)
`spawn_dynamic_encounter()` calls `generate_terrain()` but never `populate_terrain()` (`overmap.dm:686-690`) — the planet-generator's `generate_overworld` only sets turfs + `generating_biome`; all flora/feature/mob spawning lives in `populate_terrain`, which only SSmapping's init pass invokes. So even when planets are re-enabled, **every planet after its first recycle is lifeless terrain**. (The asteroid-field event gets this right — `events.dm:172` calls `populate_terrain` explicitly.) Also missing on the dynamic path:
- **Ruins**: one flat `pick()` — ignores `cost`, `placement_weight`, `allow_duplicates`, no multi-ruin budget, always placed along the top edge.
- **Rivers**: `setup_rivers()` is roundstart-only; recycled lava/ice lose lava/plasma rivers.
- **Zone scaling**: `populate_terrain`'s zone lookup (`get_planet_zone_band_for_z`) only knows roundstart z's — even if population is wired in, scaling resolves null → green-tier everywhere. `SSovermap.get_zone_band_for_turf()` (`overmap.dm:507`) is the correct primitive for the marker's live tile.
- **Underground z**: roundstart planets are surface+cave pairs; dynamic rebuilds are a single z (cave *patches* appear where the height noise exceeds `mountain_height`, but the dedicated underground level and its ladder links are gone).

### F3 — Recycle relocation ignores zones (P1)
`unload_level()` moves the marker to any unused square. A planet that first spawned red can re-park in green (and vice versa). Fix belongs with F2's zone-at-load-time scaling: relocate within a band, or re-resolve content severity from wherever it lands.

### F4 — Megafauna vs recycling is still unresolved (P1, design)
Lava's biome table contains `SPAWN_MEGAFAUNA` (bubblegum/colossus, one per generation pass) — the only megafauna source, correctly exempt from zone upgrades. [[Progression]] requires a **global** limited pool that must not re-roll per recycle; today the cap is per-z-generation, so once F2 is fixed, every lava recycle could mint a fresh colossus. Needs the global tracker before dynamic population ships.

---

## Per-planet inventory

| | Surface biomes | Cave biomes | Fauna character | Ruin pool | Rivers | Weather | Generator (roundstart / dynamic) |
|---|---|---|---|---|---|---|---|
| **Lava** | **1** (`lavaland` ×30 cells) | 1 | lavaland_mob spawner pool, tendril/legion/goliath nests, elite tumors, geysers, megafauna roll | ~40 (full tg pool, zone-retrofitted) | lava | ash storm | lava (0.5) / lava (0.5) |
| **Ice** | 10 (snow/forest/dense/thawed/lush, arctic/rocky, icey/lake, christmas) | 4 | wolves, polar bears, snow legions, ice demons/whelps, goldgrubs, demonic portals; flavor-commented tables | ~29 (full tg pool, zone-retrofitted) | plasma | snow storm | snow (0.40) / snow (0.40) |
| **Jungle** | 7 (jungle/dense/plains/water, mudlands, jungle_wasteland) | 4 (incl. lush + lush/bright) | monkeys, gorillas, tarantulas, carp water, bees/mushrooms/slimes in lush caves, rod of asclepius easter egg | 22 (voidcrew set) | — | rain storm | base (0.85) / base (0.85) |
| **Beach** | 6 — **verbatim copy of `_planet.dm` base defaults** | 4 (cove, magical) | passive petting-zoo tier + boat pirates/megacarp in deep ocean; umbrella/beach-ball fluff features | **2** | — | rain storm | base (0.85) / beach (0.95) |
| **Wasteland** | 6 (wasteland/plains/forest, nuclear, ruins) | 3 (+rubble, mossy_stone) | hermit gunmen, hivebots, legions, goliaths, blobbernaut, radioactive props, mines, ammo printers | ~50 (Shiptest imports — overlap with [[modules/loot]] ruin overhaul) | — | sand storm | base (0.85) / lava (0.5) |

Notes:
- **Lava** has zero biome variety; its flora lists are commented out wholesale. `lava_backup.dm` / `lava_biomes_backup.dm` hold a dead older draft (plasma pools, ash wastes) worth mining or deleting.
- **Beach**'s table isn't just thin — `_planet.dm`'s base `/datum/planet` *is* the beach table (copy-paste debris), so "default planet" and beach are the same thing. Cove/magical caves are the only distinctive layer, and the surface reads as fluff, not frontier.
- **Ice** is the quality bar: temperature/humidity actually reads on the map (forests → flats → frozen lakes), fauna escalates with terrain, comments state intent. The **christmas biome** (presents, santa hats) sits in the always-on TEMPERATE row — should be holiday-gated or cut.
- **Wasteland**'s roundstart/dynamic generator mismatch (base 0.85 vs lava 0.5) means recycled wastelands are half cave-pocket by area — different planet entirely. Beach has the inverse mismatch.
- Underground cave z-levels only generate content for the z-pair roundstart path (see F2).

## Reward-side wiring (what already exists)

- **Zone caches + zone mobs** (`modules/loot/zone_loot.dm`, `zone_mobs.dm`, 9 themes): mounted in the retrofitted lava/ice ruin copies and some voidcrew ruins. Ruin-mounted only.
- **Planetary goods** (`modules/trade/planetary_goods.dm`): raw telecrystal veins hide in wasteland + volcanic mineral tables (`voidcrew/turfs/closed/minerals.dm`); black-market ledger buys them + fauna harvests. This is the model to extend: **each planet type should export ≥1 unique good.**
- **Missions**: expedition/prospect/rescue types target planets via `GLOB.overmap_planets`.
- **Open terrain** otherwise pays out: ore walls, geysers, grave crates (wasteland caves), and not much else. Landing on a planet *between* ruins has no reward gradient.

---

## Plan

Phases ordered so each unblocks the next; 0–1 are correctness, 2–5 are the four improvement directions.

> **Status 2026-07-22 (same day, decisions taken + waves 1-2 executed, then partially reverted):** User chose **static roundstart planets** — counts restored to 1 each, markers get `preserve_level = TRUE` (verified nothing calls `unload_level()` on real planets, so Phase 1's dynamic-parity work is moot and skipped). Shipped and KEPT: 4 new beach ruins (pool 2→6, incl. one rare-cache smuggler cove; also fixed a latent dead-path crash in push_it.dmm), 8 micro-POIs (2 per non-beach planet, cost-1/2 dupe-allowed ruins), 3 planetary export goods (glacial cores / spice pods / pearl clams → outfitter+general ledgers). **REVERTED same day at user direction: all biome/flora work** — lava overhaul, beach identity pass, jungle ecology pass, christmas gating, `_planet.dm` comment — restored to their exact prior state (by hand; the files carried earlier uncommitted work so git checkout was unsafe). Only biome-file remnant: a minimal spice-pod feature hook in `/datum/biome/jungle` so the jungle export stays obtainable. **Phases 2-3 are hereby CLOSED, not pending** — the user rejects generated biome/terrain redesign; do not reopen without explicit direction (per-item, with a proposed diff). Remaining open: weather variety (parked until the uncommitted weather patches playtest), mission coverage check, roundstart boot-cost measurement.
>
> **Correction + Phase 5 completion (2026-07-22 evening):** the audit's claim that jungle/wasteland ruins lacked zone caches was WRONG — a three-way verification pass confirmed all ~70 maps were already retrofitted and committed in the earlier "massive ruin updates" pass (all loot-test invariants hold; the committed pools carry ~6 boss-guarded rares each, predating the later one-rare-per-batch convention). **Zone-scaled ore shipped:** `gets_drilled()` multiplies `mineralAmt` by `ZONE_PLANET_ORE_MULT_YELLOW/RED` (1.5×/2×) on roundstart-planet z's (per-z cached band lookup; telecrystal/glacial trade veins excluded). **Two pre-existing ore bugs surfaced:** (1) roundstart planets passed `ZTRAIT_MINING` as a bare list element so `is_mining_level()` was false — FIXED same day (`= TRUE` in all ten trait lists), which also un-breaks (2) lava/ice planet rock never rolling ore at all (`proximity_based` walls got `prob(0)` off the broken trait, despite vents being seeded). Follow-up from the ore work, still open: random-rock-spawned telecrystal/glacial veins get their tuned `mineralAmt = 2` overwritten by `scale_ore_to_vent()` at drill time (pre-existing; economy amounts drift with vent proximity now that mining levels work).
>
> **Pitch-black planets + roundstart rollover diagnosed and fixed (2026-07-30 evening):** After the swap to lobby-prebuilt dynamic planets, planets rendered completely black and generation ran on past round start. Instrumented probe rounds (765–770, scratch `smoke_probe.dme` + `planet_smoke_test.dm`) found **two distinct mechanisms**. (1) *Permanently dark:* the MC opens the lobby while later init stages are still running, so the prebuild could generate terrain during world init — light sources queued in that window get stranded by overlapping non-resumed `SSlighting.fire()` drains (each replaces `current_sources`, abandoning the other's batch: `needs_update` set, in no queue, immune to re-kicks). Correlation was exact: every planet generated before "Initializations complete" was dark, every one after was lit. (2) *Slow dawn:* under roundstart contention the ~16k-sources-per-planet backlog drains over many minutes — the live round's planets "dawned" ~20 minutes in. **Fixes:** prebuild now waits for `Master.init_stage_completed == INITSTAGE_MAX`; `SSlighting.fire()` salvages a stranded `current_sources` remainder instead of leaking it (engine fix, benefits everything); an `SSticker` pregame gate holds the countdown at zero (admin "start now" included, 10-min failsafe) until planets are built AND all three SSlighting queues have drained; mid-round rebuilds hold the dock through the same lighting settle (90s cap) so recycled planets always dock lit.
>
> **Space pockets on dynamic planets fixed (same evening):** blocky voids of literal space appeared in terrain wherever a tile got removed after generation (failed ruin placements' `clear_below` — the ~100/round `null.Copy` seeding runtimes — plus explosions/lava). Cause: the dynamic path's `ChangeTurf` inherits the previous occupant's baseturfs, i.e. the bare space the z was filled with, while boot generation's raw `new` assembled each turf type's own stack. Fixed in `place_biome_turf` by reassembling type-defined baseturfs after each ChangeTurf; verified with 1,500 sampled stacks (zero space) and 25 live `ScrapeAway()` calls (all exposed ground). Applies at generation — planets already built in a live round keep existing pockets until they recycle.

### Phase 0 — turn planets back on (unbreak)
- Decide the supply model (user call, see Decisions): restore roundstart counts (1 each = 10 z's, the pre-Jul-18 state), or resurrect the commented midgame spawner on the dynamic path, or both (roundstart trio + dynamic trickle).
- Smoke-test boot cost — the counts were zeroed for a reason worth measuring, not assuming.

### Phase 1 — dynamic-path parity (makes recycling real)
- Call `populate_terrain()` after `generate_terrain()` in `spawn_dynamic_encounter`, passing zone scaling resolved from the **marker's overmap tile** (`get_zone_band_for_turf()`), not the roundstart table.
- Budgeted, weighted ruin seeding on dynamic loads (respect cost/weight/duplicates; 1–3 ruins at scattered anchors instead of one top-edge pick).
- Rivers for dynamic lava/ice; fix the wasteland/beach generator mismatches (pick one generator per planet type and use it on both paths).
- Zone-honest recycling: relocate within a band or re-scale on arrival (F3); megafauna global tracker before lava recycling goes live (F4).

### Phase 2 — terrain & atmosphere
- **Lava biome pass** (worst-first): 4–6 real biomes — basalt flats, ash wastes, magma fields, obsidian ridges, fungal pockets — mining `lava_biomes_backup.dm`; restore a hell-flora list.
- **Beach identity pass**: fork it off the base datum (and give `_planet.dm` neutral defaults); add island/reef/tidepool/palm-interior biomes; shift fluff features toward shipwreck-frontier.
- Landmark-scale features per planet (crashed hulks, crystal formations, geyser fields, sinkholes to the cave z) as rare high-visibility `feature_spawn_list` entries.
- Weather variety: a second weather type per planet keyed by zone band (e.g. red-band jungle gets acid rain, red-band wasteland gets radiation storms) so deep-zone landings *feel* different.
- Hygiene: holiday-gate the christmas biome; delete or fold the `*_backup.dm` files.

### Phase 3 — ecology & fauna
- Bring every planet up to ice's bar: fauna escalates with terrain, tables commented with intent. Jungle and beach are the thin ones (beach's dangerous tier is 3 entries; jungle plains are monkey-only).
- Dens/nests as features (the `spawner/ice_moon`-style structures exist for ice/lava; wasteland portals exist; jungle/beach need equivalents).
- Elite-tier setpieces per planet (elite tumors currently lava + nuclear only) — elites are the ceiling per the megafauna rule.
- Harvest-purpose fauna per planet feeding the wanted ledger (extend the fauna-harvest pattern beyond its current set).

### Phase 4 — POIs & ruins
- **Beach ruin pool 2 → 10+** (biggest gap in the game); curate jungle's 22 for quality; wasteland's 50 Shiptest imports overlap the [[modules/loot]] ruin-overhaul initiative — fold that work in rather than duplicating.
- Zone caches + zone mobs into the voidcrew jungle/beach/wasteland pools (lava/ice retrofit is done; the audit test only enforces ruins that carry caches).
- **Micro-POI tier**: 3–7 tile setpieces (camp, wreck, shrine, dig site) scattered as rare biome features with a small zone cache — content between ruins without new .dmm overhead per placement (one template, many anchors).

### Phase 5 — rewards & reasons to land
- One unique exportable good per planet type (TC veins cover lava/wasteland; ice/jungle/beach need theirs), bought by the appropriate outpost ledger.
- Zone-scaled ore: deeper-band planets up mineral amounts (amounts only — [[Progression]] forbids type-gating).
- Mission coverage: every planet type targetable by at least prospect + expedition + one kill archetype; recycle-safe retargeting already exists in `mission_target.dm`.
- Open-terrain loot gradient: rare surface caches/graves in every biome's feature list, weighted by zone band.

## Decisions needed

1. **Planet supply model** (Phase 0): roundstart trio / dynamic spawner / both? (Memory cost was the stated reason for zeroing.)
2. **Recycle zone policy** (F3): planets relocate within their band, or re-scale content to wherever they land?
3. **Megafauna tracker shape** (F4): global named-threat pool size and respawn cadence — open question inherited from [[Progression]].
4. Phase 2–5 ordering/scope — parallel-friendly; where to start after 0–1?

## Related

- [[Progression]] — the loop these phases serve; zone-scaling keystone lives here
- [[modules/overmap]] — markers, zones, encounter lifecycle
- [[modules/loot]] — zone caches/mobs, loot themes, ruin overhaul overlap
- [[modules/trade]] — planetary goods, wanted ledger (Phase 5 buyer)
- [[modules/missions]] — planet-targeting mission types
- [[Loot-audit]], [[Missions-audit]] — sibling audits this follows

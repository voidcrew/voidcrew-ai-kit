---
name: Voidcrew roadmap
description: Aggregated in-flight work, known bugs, and open questions across the project
type: roadmap
last-touched: 2026-09-22
---

# Roadmap

This page rolls up the `Status & known issues` sections from every feature doc plus surfaced TODOs. Use it to find what's in flight, what's broken, and where intent is unclear.

Last reconciled against master: 2026-09-22 (f35d1ad8551).

> Re-aggregate this page when you do a docs sweep. It is a lossy projection of the per-doc state, not the source of truth.

A note on dates. Most work between February and early September 2026 reached master as one squashed PR, #123 ("Vestiges, Zone Economy, and the Roguelite Overmap", 2026-09-07). "Landed in #123" means it arrived in that squash. Later work landed as separate PRs (#277 onward).

## Active frontier — September 2026

What master has actually been changing since #123. Dates are the latest commit touching that area.

- [[modules/ship_upgrades]] — two new hulls: Squab-class frigate (#293) and Nanobead corvette (#384, merged as WIP), both 2026-09-20. Old Squab files removed (#430). Preview metadata split per ship (#431), CI rejects orphaned ship maps and previews (#432), room shapes recorded for the map editor (#294), independent room crew (#385). Free ships are now on by default in the shipped config (2026-09-16). *(2026-09-21)*
- [[modules/overmap]] — autopilot rewrite landed in #123 (wrap-aware A*, hazards as walls, per-zone allow toggles in `ship_autopilot.dm`); radioactive nebulae now avoided (#410). Overmap admin management (#277), unload countdown for every loaded planet interior (#285), ruin cleanup timers start on load (#392), no unused roundstart space levels (#406), docked ships kept alive while crew visit facilities (#280, #402), silicon ship crew and mapped AI core checks (#425). *(2026-09-21)*
- [[modules/trade]] — trader outposts: hazard and singularity protection (#380), turrets shoot xenos and hostile wildlife (#396), aggressor marks expire (#403), managed from Overmap Management (#382), kudzu blocked (#426). *(2026-09-16)*
- [[modules/player_outposts]] — RCD silo access outside ships and across z-levels (#283). *(2026-09-16)*
- [[core/datums]] / [[core/mapping]] — planet generation settings moved into planet definitions (#286); duct salvage cleaned up with encounters (#435); Pandora portals kept local (#412). *(2026-09-21)*
- [[core/controllers]] — player bodies carried by planet fauna survive fauna cleanup (#421); ship and outpost mobs protected from planet cleanup (#282). *(2026-09-19)*
- [[modules/cargo]] — crew can link IDs to ship bank accounts (#279); departures blocked with hidden or late passengers (#408); deliveries respect the receiving hull's rotation (#420). *(2026-09-21)*
- [[modules/research]] — R&D kit ships flat-packed machines (#399); refinement core cap removed (#291); shuttle and survey board categories fixed (#411). *(2026-09-19)*
- [[modules/shuttle]] — helm consoles protected from non-crew (#383); construction console returns upgrade disks when dismantled (#413); hull powernets survive ship moves (#295). *(2026-09-21)*
- [[modules/npc_ships]] — pirates stop re-scanning the same ship (#387) and stop retreating between shots (#288). *(2026-09-17)*
- [[edits/mobs]] — no respawn delay for deaths in the Neutral Zone (#401). *(2026-09-18)*
- [[modules/ship_combat]] — tiles behind laser breaches revealed on combat cameras (#417). *(2026-09-19)*
- [[modules/colosseum]] — explosions no longer spawn fish in the arena (#381). *(2026-09-16)*

## Not on master yet

Work with a plan or doc in this vault but no code on master as of 2026-09-22.

- [[Tg-upgrade-2026]] — upstream tgstation merge campaign. Its doc records phases 0–4 done on a side branch, but none of those commits are on master. Master still pins BYOND 516.1659 and rust_g 4.0.0 in `dependencies.sh`.
- [[plans/choir]] — galaxy threat #2. The plan says "built, awaiting playtest" on a side branch. No Choir code exists on master.
- [[plans/outpost-services-market]] — owner-added decks, ship bay, hull registry, access and fees. Draft plan dated 2026-09-16; being built on a feature branch. Master only has the basic service-ownership helpers in `voidcrew/modules/player_outposts/outpost_services.dm`.

## In progress — `wip` status

Features the deep-dive flagged as not fully baked, re-checked against master.

| Feature | What's unfinished |
|---|---|
| [[modules/drug_smuggling]] | Landed in #123 and live: Vex's black-market board posts `/datum/mission/drug_run` at weight 20 (`shop_catalog_black_market.dm`). TODO: needs human input on whether the live playtest has happened. |
| [[modules/overmap]] | Four in-code TODOs remain: multi-z vlevels (`controllers/subsystem/overmap.dm`), wormholes (`events.dm`), signal-based planet effects (`overmap.dm` header), and the incomplete base type (`_overmap.dm`). The old autopilot TODO in `ship.dm` is now a dead commented-out line; autopilot itself was rewritten. |
| [[modules/ship_combat]] | Shield generator still uses a placeholder icon (`shield_generator.dm:9-10`). |
| [[modules/cargo]] | `LOAN DEBUG` lines still write to the shuttle log (`cargo_shuttle.dm:321,333,622,624`, `_shuttle_loan.dm:307,309,327`). The "Buy Privately" button still sends `toggleprivate`, which does nothing (`cargo_console.dm:460`). |
| [[modules/food_and_drinks]] | Cap pop and the sandstar drop work again (#123). The bottle crate's storage limits, icon states and crowbar pry are still commented out (`drinks/bottles.dm:50-85`), yet its examine text still tells players to pry it open. |
| [[edits/mobs]] | Server-full check in latejoin warns "Server is full." and then spawns the player anyway (`voidcrew/edits/mobs/new_player.dm:113-117`); no `return`. |
| [[edits/subsystem]] | `SSticker.create_characters()` is a full rewrite (`voidcrew/edits/subsystem/ticker.dm`), and SSweather is now patched inline in `code/controllers/subsystem/weather.dm` with VOIDCREW EDIT blocks. Both are merge-conflict risks on the next tg pull. |

## Known bugs — still open

Concrete, fixable. Re-verified on master.

- **[[modules/mob]]** — the gorilla still uses the string literal `"jungle"` faction (`voidcrew/modules/mob/living/simple_animal/hostile/gorilla.dm:25`); there is no `FACTION_JUNGLE` in `_DEFINES/mobfactions.dm`.
- **[[edits/subsystem]]** — `voidcrew/edits/config.dm:4-5` sets `forbid_station_traits` default FALSE, while `voidcrew/edits/subsystem/station.dm:5-6` stubs `SetupTraits()` to return. The stub is authoritative; the config default is misleading.
- **[[edits/objects]]** — `tendril_collapse` always terraforms to `/turf/open/chasm/lavaland` (`voidcrew/edits/objects/structures/lavaland/necropolis_tendril.dm:136`), whatever the planet.
- **[[edits/mobs]]** — server-full check does not stop the join (see the table above).
- **[[modules/shuttle]]** — `void.dm:3` still says void engines are "Adminspawn only". The board is actually a Quartermain depot hard-contract reward (`shop_catalog_outfitter.dm` `exclusive_rewards`). Stale comment only.

### User-reported (not yet root-caused)

- **[[modules/shuttle]]** — at least one engine type misbehaves; needs a sweep across plasma, expulsion, oil, ion and void.
- **[[modules/shuttle]]** — firelocks trip when ships dock. No fix found on master.
- **[[modules/shuttle]]** — ships collide when one undocks then redocks while the other is still nearby. Master now refuses overlapping `initiate_docking` calls on the same port, but no arrival collision check was found.
- **[[modules/overmap]]** — player shuttles seem to get destroyed during ruin conversion or lazy-load. Several protection fixes landed (#280, #282, #402), but none names this case. Unverified.
- **[[modules/shuttle]]** — transit starfield stops when the ship stops. Master now does this on purpose: `update_flight_parallax()` shows a still starfield for a ship with no thrust. TODO: needs human input on whether the original request (keep scrolling regardless of throttle) still stands.

## Resolved since the May 2026 sweep

Kept here for one sweep so readers can see what changed. Drop on the next re-aggregation.

- [[modules/teams]] — `is_active_team` removed in #123; `has_active_crew()` on the overmap ship replaced it.
- [[modules/mining]] — necropolis chest roll fixed in #123: case 19 now drops the memento mori.
- [[modules/mob]] — polar bear random spawn fixed in #123: the 15% roll now spawns a warbear before deleting itself. `mob_helpers.dm` and `cat_butcher.dm` were deleted in #123.
- [[modules/npc_ships]] — the spawner docstring now says 4 pirates, matching `pirate_count_target = 4`.
- [[modules/research]] — the nanite FIXME is gone, and `have_surveys_for_node` returns TRUE when every survey is met. The protolathe is no longer unobtainable: the autolathe prints the R&D kit, which carries a flat-packed protolathe (#399).
- [[modules/shuttle]] — the `liquid.dm` INFINITY fuel return is fixed (returns 0 with no fuel reagents). The dead `ui_act` comment block in the helm is gone. Hulls no longer turn 90 degrees on every dock: `hull_aspect_guess()` plus the `voidcrew_hull_dock_rotation` unit test landed in #123. Emergency evac stays disabled on purpose (`emergency.dm`).
- [[modules/missions]] — survey and exploration contracts are wired. The survey console sends `COMSIG_VOIDCREW_SURVEY_COMPLETED` on the ship (`survey_computer.dm:669`), which the `scan_celestial` objective listens for. Exploration uses the `goto_coords` objective.
- [[modules/ship_upgrades]] — upgrade unlocks persist per player (ckey) and per hull type through `GLOB.ship_economy_db`. The `free_ships` config flag unlocks everything, and the shipped config turns it on.
- [[modules/overmap]] — autopilot routing overhaul landed in #123, with the radioactive-nebula fix in #410.
- [[modules/drug_smuggling]] — full feature landed in #123 and is live on Vex's board.

Removed from this page because the code is gone from master (deleted in #123): the `modules/store` items (debug `to_chat`, unguarded INSERT/UPDATE), the `modules/custom_slots` purchase question and the `modules/cryo` `clear_all_swaps` question.

## Open questions — needs human input

Items the code still cannot answer.

- **[[modules/clothing]]** — Why drop yellow-glove insulation (`voidcrew/modules/clothing/gloves/insulated.dm`)? And where is the SolGov gear set dispensed? Only ruins, corpses and the SolGov marine vendor reference it.
- **[[modules/nanites]]** — Was the legacy nanite balance retuned for the smaller-crew ship loop, or is this a straight port?
- **[[modules/reagents]]** — Large commented-out blocks remain for `soulus` (`expose_mob`, `on_mob_life`, overdose) and `thializid` (`on_transfer`) in `medicine_reagents.dm`. Re-enable or delete?
- **[[modules/antagonist]]** — Is the cult bastard sword still earned via heretic sacrifice? Logic is only referenced by the file header comment.
- **[[modules/mob_spawn]]** — Only `corpses/wasteland_corpses.dm` exists. Are other biome corpse sets planned here, or will they stay next to their mobs?
- **[[modules/paperwork]]** — Is more paperwork customization wanted (per-ship templates, letterhead stamping), or is `faxes.dm` the final shape?
- **[[modules/vehicles]]** — Are other planetside vehicles planned here (only `atv.dm` today), or under [[modules/mining]]?
- **[[modules/vending]]** — `_vending.dm:5` still carries the `circuit.onstation` TODO. The SolGov marine vendor still has commented-out magazine entries. Pending sprite or balance work?
- **[[core/datums]]** — `lava_biomes_backup.dm` and `mapgen/planets/lava_backup.dm` are included in the build but are entirely commented out. Delete them, or keep as reference?
- **[[core/defines-and-helpers]]** — `_HELPERS/ships.dm` is still empty and still included. Remove it or fill it?
- **[[world/maps]]** — Maps live in two places: `_maps/voidcrew/{RandomRuins,ship_modules,ships,shuttles}/` at the repo root and `voidcrew/_maps/map_files/{events,outposts,planets}/`. Is the split intentional?
- **[[world/areas]]** — `voidcrew/area/ship_areas.dm` holds the asteroid area and other non-ship areas; the real ship base area is in `voidcrew/mapping/areas.dm`. Rename?

Answered by the code since the last sweep:

- [[modules/preferences]] — ship matching lives in `SSticker.create_characters()` and its helpers in `voidcrew/edits/subsystem/ticker.dm`.
- [[modules/power]] — `high_production_profile` is the upstream PACMAN board var (`code/game/objects/items/circuitboards/machines/machine_circuitboards.dm`), toggled with a multitool and read in `code/modules/power/port_gen.dm`.
- [[modules/research]] — `edits/_production.dm` is no longer a stub; it explains unlinked lathes on examine and on UI open.
- [[edits/_onclick]] — the survey computer sets `scale_x` / `scale_y` on its action group (`survey_computer.dm`).
- [[world/turfs]] — `floor/plating/planet.dm` only comments out its first grass block; the rest of the file defines live planet turfs.

## Long-stale modules

No commits on master in over a year. Could mean "stable and done" or "forgotten". Worth a sanity check. Note that #123 touched many files lightly, so a September 2026 date does not always mean real work.

- [[modules/paperwork]] *(2023-04-27)*
- [[modules/mob_spawn]] *(2023-08-18)*
- [[modules/vehicles]] *(2023-08-18)*
- [[modules/reagents]] *(2025-08-09)*
- [[modules/vending]] *(2025-08-09)*

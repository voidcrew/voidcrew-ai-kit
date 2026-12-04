---
name: Missions
description: Procedurally generated contracts a ship accepts at the mission board, built from composable objective datums and paid at the mission pad or outpost traders in credits, goods, vouchers and research points.
type: feature
status: wip
category: combat-ships
related: [modules/overmap, modules/cargo, modules/npc_ships, modules/trade, modules/loot, modules/drug_smuggling, modules/research, core/defines-and-helpers, Missions-audit]
last-touched: 2026-09-08
---

# Missions

> A contract board: pick a job, start the timer, work through its objective chain (deliver, scan, fly, kill, escort, defend, hunt, capture) and get paid into the ship account.

## Overview

Missions give crews short-loop economic goals between bigger overmap activities. The captain (or anyone with access) browses the mission board TGUI, accepts a contract, and the crew works to satisfy it before the timer expires. Turn-in happens at the ship's mission pad (or an outpost trader for outpost contracts). Credits land in the ship's bank account; physical rewards, vouchers and research-notes dossiers spawn at the turn-in point.

**2026-07-21: the composable-objective refactor ([[Missions-audit]] proposal A).** `/datum/mission` is a shell (pay, timer, target, board plumbing) over an ordered list of `/datum/mission_objective` datums. A mission type is mostly generation rolls, flavor text and an objective list. Later additions (research contracts, planet hunts, outpost cooking, the drug run) all build on this.

## Architecture

Three cooperating datum families under `voidcrew/modules/missions/`:

- **`/datum/mission` (shell, `_missions.dm`)** — pay and voucher bands, duration and timeout, difficulty, board bookkeeping, and state that spans objectives: the overmap **target**, the tracked **quest atom** (quest item, marked mob, pod or beacon: destruction watch, "stranded" interior check, GPS beacon), the **retarget-or-fail policy** (`quest_lost_policy`, `MAX_MISSION_RETARGETS` = 2, `binding_serial` voiding stale bound items), and the helm waypoint. Turn-in delegates to the current objective. `apply_zone_scaling()` is the single zone table: green ×1, yellow ×1.7, red ×2.6 credits plus 1 bonus voucher; research points scale on a flatter `research_mult` (1 / 1.4 / 1.8). Rewards can be a single `mission_reward`, a `mission_rewards` bundle, stack amounts via `reward_amounts`, vouchers, and `research_reward`. Text is built by per-type `update_text()`. `exclusive_site = TRUE` makes a contract refuse (and lock) a site another contract is using; `rescue` sets it.
- **`/datum/mission_target` (`mission_target.dm`)** — where the mission points: `space_ruin` (from `GLOB.space_ruin_signals`, prefers ruins with no `mission_claims`), `planet` (over `GLOB.overmap_planets`, with a `wanted_planet` type filter; planets relocate rather than die, so it tracks moves and re-pushes waypoints), `coords` (a random turf from the zone controller's turf sets), `outpost` (courier destinations). Offers can carry a `preferred_zone` the target honours where it can.
- **`/datum/mission_objective` (`objectives/`)** — one step each, sequential; exactly one is current. Library: `deliver` (plus `/bound` era-checked quest items, `/gas_tank`, `/fish`, `/cooked`), `goto_coords`, `scan_celestial`, `field/plant_quest`, `field/kill_named`, `field/pylon_chain`, `field/contain_anomaly`, `field/escort`, `kill_count` (global death hook with crew attribution), `claim_defense`. `field/*` objectives arm when the target's interior loads. Mission files add their own objectives (lure, capture, camp wipe, trophy/evidence/live-cargo deliveries). Loose-item asks with amount above 1 are **counted hand-overs**: each pad turn-in consumes one and advances a counter.

**Board generation** (`SSmissions`, `code/controllers/subsystem/missions.dm`, every 30 seconds): fills each player ship's board to `DEFAULT_AVAILABLE_MISSIONS` (5) from weighted types, respecting `mission_limit`. NPC ships are skipped. Unaccepted offers expire after `MISSION_BOARD_EXPIRY` (20 minutes). One slot is always a valid **green-zone exploration** offer (`ensure_safe_exploration_offer()`). Ships without ship-combat research get each offer biased toward green space with `MISSION_UNARMED_GREEN_BIAS_PROB` (70%).

**Reputation** (on `feature/balance`, details in [[modules/trade]]): `prepare_work_receipt()` gives every job one receipt, fixed to its zone (`get_work_band()`) before it can be accepted, and `claim_work_receipt()` pays the accepting crew once, before anything can yield. Failed, expired and abandoned jobs pay nothing. Pay is 1 / 2 / 3 by difficulty, except that a type with `safe_work = TRUE` always pays 1 without changing its money or its difficulty. Safe: `outpost_supply` (with `angler` and `cook`), `outpost_courier`, `delivery`, `gas_harvest`, `research/telemetry`, `survey`, `exploration`. Not safe: `field_expedition`, `prospect_stake`, `recovery` and `recovery/outpost` (salvage), `recovery/kill`, `recovery/survey`, `recovery/extraction`, `rescue`, `suppression`, `big_game_hunt`, `live_capture`, `poacher_bust`, `research/containment`, `research/core_sample`, `drug_run`. `/datum/unit_test/voidcrew_zone_missions/safe_work` makes a new type pick a side. `reserve_top_band_offers()` keeps 3 of the 5 console offers on targeted work in the highest band the crew may work in.

**Arrival** (`objectives/travel.dm`): `goto_coords` watches `COMSIG_MOVABLE_MOVED` on the ship token (since 2026-09-08), so arrival fires field objectives and GPS beacons even when a ship coasts or autopilots in without a fresh burn.

## Mission catalog

**Board missions** (weight above 0, rolled by `SSmissions`):

- `delivery` (commodity ask), `survey` (console scans; still pays guns at medium/hard), `exploration` (fly to coords).
- `recovery`, `recovery/kill`, `recovery/survey` (pylons), `recovery/extraction` (alarm unbolt).
- `gas_harvest` (tank of nebula gas, polls `GLOB.nebula_events` so it never asks for unscoopable gas; exotics pay a voucher).
- `suppression` (confirmed pirate kills in yellow/red; attribution = last-attacker ckey or living crew within 9 tiles). Counts basic faction pirates and any human NPC with `FACTION_PIRATE`, each body once (`counted_kills`).
- `field_expedition` (recovery on a planet; pickup can trip a wildlife ambush).
- `rescue` (escort a follow-AI survivor out of a ruin to the pad alive; unharmed pays double).
- `prospect_stake` (deploy a claim beacon aboard at yellow/red coords, survive an 8-minute Wideband-announced defend clock, deliver the printed deed; red can pay a ship-part prize crate).
- **Research contracts** (`missions/research.dm`, shared `/datum/mission/research` base) pay research points as an `/obj/item/research_notes` dossier at the turn-in point: `research/telemetry` (survey-scan quota), `research/containment` (a stabilized anomaly in a space ruin; neutralize it with analyzer + signaler and deliver the core; curated to 5 anomaly types and gated on `SSresearch.is_core_available()`), `research/core_sample` (planet pylon chain). Pay uses the shared bands `MISSION_RESEARCH_PAY_LOW/MEDIUM/HIGH` = 150/300/500.
- **Planet hunts** (added after 2026-08-01; each only offered for planet types on the overmap this round, all `MISSION_QUEST_LOST_FAIL`, `mission_limit = 1`):
  - `big_game_hunt` — stake a dispensed lure, kill the named apex beast it draws out, deliver its trophy. Per-planet tables; elites are the ceiling, never megafauna.
  - `live_capture` — find a survey-marked specimen, wear it below 30% health without killing it, seal it in the capture crate (stasis, AI paused, no self-escape), deliver it alive.
  - `poacher_bust` — a poacher camp spawns when the planet loads; wipe the named hermit squad (human NPCs, queued a body a tick, dressed for the cold on ice) and deliver the evidence cache. Kill contracts (`recovery/kill`) likewise queue their human faction-pirate target and guards ([[modules/human_npcs]]).

**Outpost contracts** (weight 0, posted by traders, in the trade module): `outpost_supply`, plus `outpost_supply/angler` (fish asks, weight-gated) and `outpost_supply/cook` (player-cooked dishes at a minimum complexity; outpost-kitchen and factory food refused), both from the general outpost's `extra_offer_mix`; `recovery/outpost`, `recovery/kill/outpost`, `outpost_courier` (the pod is the quest atom; destruction = instant fail; seals only release at the destination trader).

**Drug run** (`/datum/mission/drug_run`, weight 0) is posted by the black-market board and lives in [[modules/drug_smuggling]].

Pirate bounties (`SSbounty` in `modules/npc_ships`) and player bounties (`player_bounty.dm`) are separate systems.

## Key files

- `voidcrew/modules/missions/_missions.dm` — `/datum/mission` shell
- `voidcrew/modules/missions/mission_target.dm` — target datums (ruin, planet, coords, outpost)
- `voidcrew/modules/missions/objectives/` — `_objective.dm` base; `deliver.dm`, `travel.dm`, `combat.dm` (field mixin and kill objectives), `site_ops.dm` (plant, pylons, anomaly, escort, claim)
- `voidcrew/modules/missions/missions/` — one file per mission type: `delivery`, `survey`, `exploration`, `recovery` (+ `recovery_variants`), `gas_harvest`, `suppression`, `field_expedition`, `rescue`, `prospect_stake`, `research`, `big_game_hunt`, `live_capture`, `poacher_bust`
- `voidcrew/modules/missions/code/controllers/subsystem/missions.dm` — `SSmissions`
- `voidcrew/modules/missions/mission_board.dm` / `mission_pad.dm` / `gps_link.dm` / `player_bounty.dm` — board UI, pad, GPS beacons, player bounties
- `voidcrew/modules/missions/design.dm` — board and pad circuit designs
- `voidcrew/_DEFINES/missions.dm` — board size, expiry, research pay bands, retarget budget, green-bias chance
- `voidcrew/modules/trade/outpost_missions.dm`, `outpost_quests.dm` — outpost-posted contracts
- `tgui/packages/tgui/interfaces/MissionBoard.tsx` — board UI
- `voidcrew/modules/admin/feature_testing.dm` — "Missions: Give Mission" and "Missions: Resolve Mission" admin verbs
- `code/modules/unit_tests/voidcrew_missions.dm`, `voidcrew_mission_gps.dm` — type limits, wiring, pad behavior, ruin target picker, exclusive sites, GPS updates while coasting

## Related systems

- [[Missions-audit]] — the 2026-07-21 audit the objective refactor executed.
- [[modules/overmap]] — targets, waypoints, zone scaling via `SSovermap_zones`; rewards pay `ship_account`.
- [[modules/loot]] — `zone_mobs` wave markers answer pylons, extractions, expedition pickups and claim defenses.
- [[modules/trade]] — outpost contract boards, voucher rewards, the general outpost's angler and cook stalls.
- [[modules/npc_ships]] — faction pirates are suppression targets; `SSbounty` is the separate pirate bounty system.
- [[modules/research]] — research contracts pay into the techweb through research-notes dossiers.
- [[modules/drug_smuggling]] — the drug run is a mission subtype posted by the black market.

## Status & known issues

- Status: `wip` — actively extended; the newer types have not been through a recorded playtest. TODO: needs human input on playtest status.
- [ ] Research contracts: watch whether crews can find an analyzer + signaler (containment is impossible without both) and whether an immortal pyroclastic anomaly makes its ruin unenterable rather than merely dangerous.
- [ ] Research pay was re-based on 2026-08-16 onto the shared 150/300/500 bands after the research cost normalization (the old bands paid about 10× the intended scale). Ceiling is now 900 points. Still invented numbers, but anchored to the research tree.
- [ ] The board TGUI reads only base-level `get_ui_data()` keys. An `objectives` checklist array ships in the payload but `MissionBoard.tsx` does not render it yet.
- [ ] Survey still rewards guns at medium/hard ([[Missions-audit]] pain 5, left open).
- Dead Drop (audit design 5) and Shadow the Freighter (design 7) were intentionally not built.
- Last meaningful change: 2026-09-08 (arrival detection while coasting)

## Ideas / future work

- Multi-stage chain missions are cheap now: any new list of objectives is a mission.
- Per-objective checklist in the board TGUI (the data is already there).
- Faction-flavored mission authors or boards.
- A universal turn-in pad; contraband sales (audit §6 designs 5 and 7).
- A fleet-visible "kill Ilthuun" contract reusing `kill_named` ([[modules/lich]]).

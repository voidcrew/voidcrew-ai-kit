---
name: outpost_jobs
description: Underworld outpost crime jobs in tg-voidcrew — browsed and turned in via the ship Mission Board's Underworld tab, Mission Pad (or destination drop box for smuggling), and earned ship-holopad Burn-Line broker channels. Covers 13 crime contracts across 3 trust tiers, graded silently for police noise on stealth-compatible jobs, built on outpost_police.
type: module
status: built
last-touched: 2026-11-24
related: [modules/outpost_police, modules/trade, modules/missions, modules/ambient_npcs, modules/human_npcs, modules/metrics, modules/admin, modules/ship_saves]
---

# outpost_jobs

> Outpost crime jobs browsed on the ship Mission Board's **Underworld** tab, dispatched directly over earned **Burn-Line** ship holopad channels, and turned in at the **Mission Pad** (or a destination dead-drop box for smuggling). Real missions with real human NPCs and structures on the outpost concourse, integrated directly with `outpost_police`.

## Overview

Built on `feature/outpost-police` (merged at `fdf62db21d9`). The old hidden bar fixer NPCs (`fixer_npc.dm`, `fixer_outfits.dm`, folded paper notes) were retired in favor of the **Underworld** tab on `/obj/machinery/computer/mission_board` (`job_board.dm` + `tgui/packages/voidcrew_tgui/interfaces/MissionBoard.tsx`), turn-in at `/obj/machinery/mission_pad`, and **The Burn-Line** (`job_holopad.dm`, hooking into `/obj/machinery/holopad` via `pirate_comms_holopad.dm`) where Tier 1 unlocks direct holopad contact with Nan Tolliver & Lot Brannigan and Tier 2 unlocks Mister Quill (+15% priority flash work and live outpost security intel).

**13 concrete contracts across 3 trust tiers (jobs paid: 0+, 2+, 5+):**

| Kind | Subtype | Green Pay | Tier | Turn-in | Clean Bonus |
|---|---|---:|---:|---|---|
| `shove` | `/datum/mission/fixer_job/shove` | 650 | 0 | Board | No (flat) |
| `sabotage` | `/datum/mission/fixer_job/sabotage` | 800 | 0 | Board | Yes |
| `smuggle` | `/datum/mission/fixer_job/smuggle` | 950 | 0 | Dest `/obj/structure/fixer_dead_drop` | Yes |
| `robbery` | `/datum/mission/fixer_job/robbery` | 1,100 | 0 | Mission Pad (`valuables`) | Yes |
| `breakin` | `/datum/mission/fixer_job/breakin` | 1,200 | 2 | Mission Pad (`ledger`) | Yes |
| `hit` | `/datum/mission/fixer_job/hit` | 1,500 | 2 | Mission Pad (`proof`) | Yes |
| `hit_officer` | `/datum/mission/fixer_job/hit/resident/officer` | 2,000 | 2 | Mission Pad (`officer_badge`) | Yes |
| `kidnap` | `/datum/mission/fixer_job/kidnap` | 2,000 | 2 | Mission Pad (alive) | Yes |
| `evidence` | `/datum/mission/fixer_job/breakin/evidence` | 1,600 | 5 | Mission Pad (`evidence`) | Yes |
| `hit_trader` | `/datum/mission/fixer_job/hit/resident/trader` | 2,500 | 5 | Mission Pad (`merchant_seal`) | Yes |
| `jailbreak` | `/datum/mission/fixer_job/jailbreak` | 2,400 | 5 | Mission Pad (alive) | Yes (floor 3; stealth bypass clears floor) |
| `wanted_survive` | `/datum/mission/fixer_job/most_wanted/survive` | 3,200 | 5 | Board | No (flat) |
| `wanted_kills` | `/datum/mission/fixer_job/most_wanted/kills` | 3,800 | 5 | Board | No (flat) |

Zone pay multipliers: `1.0 / 1.7 / 2.6` (Green / Yellow / Red). Stealth-compatible jobs (`uses_clean_bonus = TRUE`) silently add up to `60%` (`FIXER_BONUS_SHARE`) scaled by `100 / 60 / 25 / 0%` at noise `0 / 1 / 2 / 3+`. Underworld jobs grant 0 trade reputation.

## How it works

### Seams in other modules (`OUTPOST JOBS seam` / `VOIDCREW EDIT`)

- `code/__DEFINES/dcs/signals/signals_global.dm`, `code/modules/mob/living/living_defense.dm`, `code/modules/mob/living/carbon/human/human_defense.dm` — `COMSIG_GLOB_LIVING_DISARM_HIT (victim, shover, weapon)` and `COMSIG_GLOB_LIVING_DISARM_KNOCKDOWN (victim, shover, weapon)` emitted for `job_shove.dm`.
- `code/__DEFINES/dcs/signals/signals_reagent.dm`, `code/modules/reagents/reagent_containers/holder.dm` — `COMSIG_LIVING_REAGENT_TRANSFERRED` and `COMSIG_ATOM_REAGENT_SPIKED` emitted for poison/bar-glass hit attribution and police reagent crime tracking.
- `voidcrew/_DEFINES/outpost_police.dm` & `voidcrew/modules/outpost_police/recovery_robbery.dm` — `COMSIG_OUTPOST_HOLDUP_ADDED (effect, source_key)` and `COMSIG_OUTPOST_HOLDUP_REMOVED (effect, source_key, removing)` emitted on `owner` in `/datum/status_effect/grouped/heldup`.
- `voidcrew/modules/outpost_police/police_wanted.dm`, `police_witness.dm`, `police_grab.dm` — `COMSIG_OUTPOST_POLICE_CRIME` emitted from `count_crime()` and `apply_upgraded_crime()`; immediate `record_victim()` at `>= 3` stars; `pending_noise(minds, atoms, crimes, folded_victims, upgrade_base)`; loaded-outpost conscious officer check for uncontested desk reports; `!get_ship_from_atom()` guard so shipboard hauling does not trigger outpost police grab reports.
- `voidcrew/modules/outpost_police/police_core.dm` — `OUTPOST_CRIME_SABOTAGE` (12 heat, ceiling 2 stars, floor 1).
- `voidcrew/modules/outpost_police/police_cell.dm` & `police_cell_medic.dm` — ward list (`hold_ward()`, `drop_ward()`, `ward_count()`, `cell_for_ward()`, `cell_of_ward()`, `cell_holding_ward()`) hooked into stock-airlock `door_opened()` (emitting `COMSIG_OUTPOST_POLICE_CELL_FORCED (cell, opener, charged, stealth_ward_open)` — stolen Warden/Sergeant ID with no witnesses allows a stealth quiet unlock without automatic 3-star jailbreak); medic treats crit wards inside cells (enabling the Morgue-Bag Trojan Horse).
- `voidcrew/modules/outpost_police/evidence_locker.dm` & `police_property.dm` — 20s screwdriver+multitool bypass, floor-scoop theft attribution, untouchable keepsake preservation across confiscation/release, and `is_outpost_police_npc()` checks.
- `voidcrew/modules/trade/outpost_checkpoint.dm` & `outpost_checkpoint_guard.dm` — `CHECKPOINT_LINE_CARGO` via `outpost_checkpoint_job_cargo()` -> `fixer_is_contraband()`, breach crime + contraband throw check, 12s multitool cargo-only scanner spoof, and `outpost_exit_gate` allowing `stray_follow` NPCs out past the lobby gate.
- `voidcrew/modules/missions/_missions.dm`, `mission_board.dm`, `mission_pad.dm`, `ship.dm`, `bounty_turn_in.dm`, `recovery_morgue.dm` — `notify_completed()`, Underworld board tab routing (excluding `fixer_job` from lawful `active_missions`, trader ledgers, and GPS), unbolted pad unlink + refusal (`fixer_pad_refusal()`), ship abandonment cleanup, bounty/morgue protection for live-delivery NPCs and bound goods.
- `voidcrew/modules/pirates/pirate_comms_holopad.dm` — delegate hooks to `job_holopad.dm` (`fixer_holopad_has_calls()`, `fixer_holopad_call_data()`, `fixer_holopad_examine()`, `fixer_holopad_try_answer()`).
- `voidcrew/modules/player_outposts/outpost_checkpoint_snapshot.dm` — `/obj/structure/fixer_target`, `/obj/structure/safe/fixer`, and `/obj/structure/fixer_dead_drop` added to `GLOB.outpost_checkpoint_excluded`.

### Core mission shell (`_job_core.dm`, `fixer_network.dm`, `job_board.dm`, `job_holopad.dm`, `job_goods.dm`, `job_ledger.dm`, `job_placement.dm`)

- `/datum/mission/fixer_job` (`weight = 0`, `safe_work = FALSE`) provides `bind_target()`, `job_title()`, `job_brief()`, `job_progress()`, `pad_mob()`, `pad_mob_ready()`, `on_pad_mob_delivered()`, `goods_on_pad()`, `board_turn_in_refusal()`, `compute_payout()`, `turn_in()`, `pay_out_at()`, and `get_underworld_ui_data()`.
- `GLOB.fixer_network` maintains a 3-entry slate (`FIXER_SLATE_SIZE = 3`) per trader outpost with a reserved Tier-0 starter slot, docked-first sorting, `try/catch`-protected accept locks, per-crew trust counts, rest cooldowns (including `FIXER_REST_BETRAYED`), and post-job ambient gossip (`strings/fixer.json`).
- `job_holopad.dm`: `GLOB.fixer_holopad` drives both **The Burn-Line** (Nan Tolliver / Lot Brannigan at Tier 1, Mister Quill at Tier 2 for +15% flash contracts & live port intel) and reusable timed incoming encrypted calls (`fixer_holopad_offer_call()`, used by Kidnap's mid-flight counter-ransom).
- `job_goods.dm`: `/obj/item/mission_recovery/fixer_goods` (indestructible, non-confiscatable, bound to job, outsider pickup spoils), `/datum/element/fixer_job_person` (prevents closet/bag/teleport stuffing while allowing player carries, roller beds, wheelchairs, and sleepers), and `fixer_beam_out_npc()`.

### Key job mechanics & emergent heists

- **Shove Spree (`job_shove.dm`):** Listens on `SSdcs` for `COMSIG_GLOB_LIVING_DISARM_KNOCKDOWN` (plus fallback shove verification). Excludes crewmates, repeat targets, non-humans, and ship hulls (`fixer_on_ship_hull()`). Starts `FIXER_SHOVE_WINDOW` (60s) on first knockdown. Includes domino collisions, wet-floor shoves, high-roller +2 targets, drunk bar scuffles, crowd scatter, and Yellow/Red security response.
- **Gunpoint Robbery (`job_robbery.dm`):** Spawns `job_robbery_mark` with strict ladder combat-gun check (`fixer_robbery_gun()`), quiet back-corridor errand routine, live hostage exit, 20% dye-pack pouch variant, 15% Yellow/Red undercover sting variant, and physical sprint-for-help alarm after handover unless silenced/restrained.
- **Smuggling (`job_smuggle.dm`):** Dispenses bound locked case onto the ship's Mission Pad, places `/obj/structure/fixer_dead_drop` (with 3.5s unlatch do_after) past the destination checkpoint, adds living contraband quirks, and allows emagging the case open as a risky crack-open alternative.
- **Sabotage (`job_sabotage.dm`):** Freight crates, drinks machine, or courier drive rack watched by a non-telepathic keeper with break windows, returning suspicion, coffee/drink distraction, fire/bomb/mecha/bullet attribution, and a 25s **Delayed Rig** timer option.
- **Safe Job & Evidence Lift (`job_breakin.dm`):** Safe job features a persistent clerk, 3-tumbler Red safes, periodic safe re-checks, loose-lips drunk tumbler hints, a **Forged Audit Memo** walk-in con, and a **Decoy Ledger Swap**. Evidence Lift adds `(Case ####)` numbering with 2 decoy bags, floor-scoop detection, and periodic Warden evidence-audit routines.
- **Hits (`job_hit.dm`):** Visitor hit (with `TRAIT_NO_STRIP` live pickpocket protection, concealed pistol on Yellow/Red marks, unattended bar-glass poisoning, and whisper/hush deal archetypes) plus `/hit/resident/officer` and `/hit/resident/trader` reparented directly off `/datum/mission/fixer_job` (never in `job_atoms`), with poison attribution, service badge / merchant seal pad turn-in, radio `1473` named patrol check-ins, 20% Dirty Cop bribe-out, and trader off-counter errand windows.
- **Abduction (`job_kidnap.dm`):** Real human VIP with anti-self-delete protection, cumulative 90s revive grace, cuffed shouts (stopped by gag/sedation), quiet PDA errand habit, shipboard plead/escape, **"Weekend at Bernie's"** roller-bed/wheelchair labcoat disguise con, and **Mid-Flight Holopad Counter-Ransom** (+30% rival offer via `job_holopad.dm`, resting the betrayed broker).
- **Jailbreak (`job_jailbreak.dm`):** Supports loud breakouts and **stealth Warden/Sergeant ID unlocks** (clearing the 3-star noise floor), Hold/Follow toggle, rally-before-cuff, disguise/medkit handouts, **Morgue-Bag Trojan Horse** extraction, and a **Stowaway Passenger Fork** choice after reaching the ship.
- **Most Wanted Gauntlets (`job_most_wanted.dm`):** Target `FIXER_WANTED_STARS = 5` (140 heat). Features a **Panic Beacon** kickoff option, 25s **Siege Comms Jammer** counterplay, strict outpost-floor holdout tracking (excluding ship hulls and lockers), unique officer kill deduplication, Marshal +2 credit, and cosmetic trophy drop.

### Admin & Metrics (`job_admin.dm`)

- `Underworld Jobs` (`ADMIN_VERB(fixer_jobs)`, `R_ADMIN`, Shuttle category) opens `/datum/fixer_admin_panel`: give any of the 13 contracts to a ship, finish deed, override noise, force-pay at ship pad/ship, fail with reason, inspect ledger, jump to placed/scene atoms, clear crew rest, set trust count.
- Writes `fixer_job_paid` and `fixer_job_failed` (`METRIC_MISSION`) beside `mission_completed` / `mission_failed`.

## Traps

- **Include order:** `outpost_jobs` compiles AFTER `missions`/`ambient_npcs`/`bounties` and BEFORE `outpost_police`/`overmap`/`player_outposts`/`trade`. Hooks into `outpost_police` must use signals emitted from `outpost_police`.
- **Two chained `noise()` definitions:** `job_admin.dm` redefines `/datum/mission/fixer_job/noise()` after `_job_core.dm` so admin noise overrides take precedence.
- **Star heat thresholds:** `OUTPOST_POLICE_STAR_HEAT` is `list(10, 25, 50, 90, 140)` — 5 stars is **140 heat**, not 100.
- **Unit tests compile before defines:** Tests in `voidcrew/modules/unit_tests/voidcrew_outpost_jobs_*.dm` must use literal values with define-name comments.
- **Docked ship bounds:** `get_trader_outpost_for_turf()` includes ships docked in outpost berths; use `fixer_on_ship_hull()` wherever a job must happen on the outpost floor rather than inside a docked ship.
- **DM nested block comments:** DreamMaker treats `/*` inside `/** ... */` as a nested comment; never write glob patterns like `foo/*` inside block comments.

## Status

- Status: `built` (compiled with 0 errors/0 warnings, CI checks green, and unit-tested across all 13 contracts, Burn-Line holopad, and police/checkpoint seams; not yet playtested live).
- Next playtest focus: Mission Board Underworld tab + Burn-Line holopad UX, smuggle dead-drop & 12s cargo scanner spoof, shove spree domino/wet-floor flow, gunpoint robbery dye-pack/sting/hostage exit, safe forged memo & decoy swap, hit bar-glass poisoning & `1473` check-ins, kidnap roller-bed con & mid-flight counter-ransom, jailbreak stealth ID / Morgue-Bag Trojan Horse / Stowaway fork, and 5-star Most Wanted Panic Beacon & Siege Jammer.

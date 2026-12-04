---
name: Outpost lockup
description: Trader-outpost prison wing replacing the player-outpost prison - six-cell block and yard on each trader outpost map, hangar lift stop, two-door Processing sally port, NPC warden, two guards, NPC prisoners and bounty transfers, player arrest sentences with yard jobs, and live criminal bounty hand-ins.
type: module
status: wip
related: [modules/trade, modules/outpost_police, modules/bounties, modules/human_npcs, modules/player_outposts, modules/metrics]
last-touched: 2026-11-14
---

# Outpost lockup

> Each trader outpost has a mapped six-cell lockup reached from the hangar elevator: NPC prisoners and bounty catches live and riot in the yard behind concourse glass, arrested players serve real time there and work up to a third of it off, and bounty hunters walk live catches into Processing for payout at the front desk.

## Overview

`voidcrew/modules/trade_prison/` replaces the retired player-outpost prison wing (`voidcrew/modules/player_outposts/outpost_prison*.dm`, deleted on `feature/outpost-prison`) with one permanent public lockup on each of the three trader outposts (`trader_outpost_general.dmm`, `trader_outpost_outfitter.dmm`, `trader_outpost_black_market.dmm`). Removing the player-outpost wing retires passive prisoner stipends, cell block extensions, the Sustenance Vendor, built-turret prisoner hooks, and Dr. Kessler's experiments while keeping the prisoner simulation, guard routines, yard activities, riots and bounty transfers alive where crews actually pass through.

The wing sits in `/area/voidcrew/outpost_lockup` (`UNIQUE_AREA` off, one area instance per outpost) and is reached by the hangar elevator's **Lockup** stop (`OUTPOST_LIFT_LOCKUP = 90` in `voidcrew/_DEFINES/outpost_prison_lockup.dm`). Because the front room is outside the weapons checkpoint, armed bounty hunters can ride straight from a berth to the desk, while `get_trader_outpost_for_turf()` still treats the entire block as outpost ground under [[modules/outpost_police]]. Player-facing rules live in `wiki/content/prison-wing.md`.

## How it works

### Wing binding, layout and audience (`outpost_prison_core.dm`, `outpost_prison_host.dm`, `trade/outpost.dm`)

- When the outpost links its interior (`link_interior_machinery()`), `ensure_prison()` (`outpost_prison_host.dm`) locates the outpost's `/area/voidcrew/outpost_lockup` instance, creates `/datum/outpost_prison` (`outpost.prison`, registered in `GLOB.outpost_prisons`), and scans the area for cells, Processing doors, staff airlocks, serving hatches, lift alcove tiles, `desk_turf`, `claim_turf`, furniture (`GLOB.outpost_prison_furniture_types`), and status boards.
- Each mapped wing comes from a `26x16` kernel (`ascii2dmm/lockup/kernel.toml` and `splice_<outpost>.py`): a public front room (3x3 lift alcove, warden booth and desk, four police property lockers, visitor `opsglass` into the yard), a two-door Processing sally port, a six-cell block and yard (mess tables, hoop, bookcase, water cooler, washing machine, mop bucket, cleanbot), and a guard office with two galley serving hatches and a staff closet. A concourse walkway shares an `opsglass` wall with the yard so shoppers see and hear inside while nothing passes through.
- `has_audience()` (`find_audience()` in `outpost_prison_core.dm`) replaces the old owner-home check: it is TRUE whenever a conscious client mob stands on the outpost's own map (concourse, lobby or lockup, excluding docked ships and leased floors) or `audience_override` is set. With no audience, NPC AI sleeps and prisoners feed/change in the abstract while sentence, arrival and release clocks keep ticking; a player inmate inside always counts as audience.

### Doors, Processing and containment (`outpost_prison_doors.dm`, `outpost_prison_processing.dm`, `outpost_prison_containment.dm`)

- Every lockup door is a real tg airlock or windoor subtype (`/obj/machinery/door/airlock/security/glass/outpost_prison_cell`, `/obj/machinery/door/airlock/security/prison_staff` plus `/glass`, `/processing/inner` and `/processing/outer`, `/obj/machinery/door/window/outpost_prison_yard`, `/obj/machinery/door/window/brigdoor/outpost_prison_staff`). None are `INDESTRUCTIBLE`: tools and `/obj/item/card/emag/door_jack` work through normal tg airlock wires and prying, a plain emag is refused (`emag_act()` returns FALSE), and any hacked, forced or riot-jammed lockup door mends and re-secures itself after `OUTPOST_CHECKPOINT_EMAG_TIME` (3 minutes).
- Processing (`outpost_prison_processing.dm`) is a sally port whose inner and outer doors never open together (`processing_work_door()`). Its state machine (`OUTPOST_PROCESSING_IDLE`, `IN`, `OUT`, `CROSS`, `BOOK`, `RELEASE`, `CLAIM`) cycles arriving and released NPC prisoners, staff crossings, police bookings, inmate releases, and live bounty claims without beams or teleports.

### NPC prisoners, galley and guards (`outpost_prison_prisoner.dm`, `outpost_prison_conditions.dm`, `outpost_prison_routine.dm`, `outpost_prison_guards.dm`, `outpost_prison_riot.dm`)

- Prisoners (`/mob/living/carbon/human/npc/outpost_prisoner`) arrive through Processing in orange jumpsuits, claim a cell, eat, change uniforms, shoot hoops, read, play cards and dice, get mail on the serving hatches, hide stashes in mattresses or toilet cisterns, pass one sector lead per stay to friendly player inmates (`outpost_prison_leads.dm`), hold grudges, bang tables and riot.
- An off-screen galley (`galley_on`, `galley_tick()` in `outpost_prison_core.dm`) places up to one meal and one clean uniform per minute onto the serving hatches up to capacity, and a kept yard cleanbot (`bot_kept` in `outpost_prison_conditions.dm`) mops slowly enough that mess still builds up for inmate jobs.
- Each wing maintains two standing guards (`/mob/living/carbon/human/npc/outpost_prison_guard`, `roster_kept` in `outpost_prison_guards.dm`) with no wages or hiring. Lost guards are replaced after 10 minutes from the office staff closet. Guards carry real stun batons (never guns), break up unprovoked fights or armed inmates in the yard, stabilize critical player inmates from the office first-aid kit, and carry dead inmate bodies out through Processing to `corpse_drop_spot()` in the front room.

### Player inmates and yard work (`outpost_prison_inmates.dm`, `outpost_prison_work.dm`, `outpost_prison_police.dm`)

- At the security desk (`police_arrest.dm`), `police.fine_affordable()` checks the crew's ship accounts without charging: solvent 1–2 star arrests stay on the short station-cell path (30 / 60 s), while unpaid 1–2 star arrests (3 / 6 min, retrying `charge_fine()` every 30 s) and live 3–5 star arrests (10 / 15 / 20 min, Halcyon and Quartermain) ride the lift to the lockup and call `outpost.prison.book_player()`.
- `book_player()` strips gear into one of the four wing property lockers (`police.store_property(..., wing)`), dresses the suspect in prison orange, walks officer and suspect into Processing, removes cuffs, steps the officer out, shuts `outer`, opens `inner`, records `/datum/prison_sentence` in `prison.sentences[mind]`, updates `/obj/machinery/status_display/outpost_berth/lockup` boards, and notifies crew ships.
- `police.cell_holding(mind)` delegates to `outpost.prison.holds(mind)`, keeping `in_custody()` TRUE in the yard so warrants do not fade, officers hold fire, and wing lockers are not evicted.
- `inmate_tick()` advances `seconds_served` whether the inmate is conscious, in crit, asleep or offline. `note_work()` (`outpost_prison_work.dm`) credits up to `round(total_seconds / 3)` across five verified jobs: mopping wing-spawned mess (10 s), washing dirty prison uniforms (30 s), delivering a prisoner's letter (20 s), dressing/suturing a prisoner's real wound with wing supplies (30 s), and handing marked prisoner contraband to an on-duty guard (60 s).
- Stepping out of `in_inmate_bounds()` on the inmate's own move marks `escaped`, wipes sentence progress on re-arrest, and reports `OUTPOST_CRIME_JAILBREAK` (3+ stars). Being pulled, carried or contained out charges the mover and gives the inmate `OUTPOST_POLICE_CELL_RETURN` (20 s) to walk back inside.
- Loose NPC prisoners trigger police dispatch to `outpost.prison` (`lockup_sector_of()` in `outpost_prison_police.dm`); officers cross Processing safely (`officer_cross_processing()`) and shoot loose prisoners, while any prisoner still loose after 5 minutes slips away through Processing.

### The warden and live bounty hand-ins (`outpost_prison_warden_npc.dm`, `outpost_prison_claim.dm`, `outpost_prison_bounty.dm`)

- `/mob/living/carbon/human/npc/ambient_npc/outpost/trader/lockup_warden` (`/halcyon` Vance, `/quartermain` Keller, `/undertow` Morrow) spawns at `desk_turf` on the wing's first tick via `ensure_warden()` with a no-UI `/datum/outpost_shop/lockup_warden` post and `/datum/id_trim/outpost_police` ID. Clicking the warden (`open_trader_menu()`) while holding a catch in the front room calls `try_start_processing_claim(user)` (`"In you go."` on start, or refusal), and otherwise speaks an idle line; concourse bounty clue procs (`bounty_outpost_ask_posting()`, `bounty_outpost_where()`) skip the subtype.
- Killing the warden or a prison guard where witnessed reports `OUTPOST_CRIME_KILL_STAFF` (4-star floor), including an inmate killing a guard inside the cell block (`outpost_prison_guards.dm`). Outpost recovery (`recovery_staff.dm`) learns the warden's post, counts the lockup in `keeper_on_post()`, and spawns replacements inside the wing via `warden_arrival_spot()` so replacements never walk through the concourse checkpoint.
- Pulling or fireman-carrying (`claim_held_catch()`) a living, non-free `/mob/living/carbon/human/npc/bounty_criminal` with an open posting to `processing/outer` (or clicking the front-desk warden) calls `try_start_processing_claim()`. While `warden_at_desk()` holds and `inner` is shut, `outer` opens for only the hunter and that catch (`lets_prisoner()`). If a player lingers inside Processing or its outer doorway for 10 seconds (`OUTPOST_PROCESSING_CLAIM_PROMPT`), the warden says `"Step out."` once and waits; if the catch stands free before `outer` shuts, `abort_processing_claim()` keeps `outer` open without paying until the room clears (or resumes if re-subdued).
- Once `outer` shuts with the catch alone inside, `/datum/criminal_bounty/proc/lockup_claim()` reads `capture_state()` once, closes the posting before anything can sleep, pays credits to `resolve_lockup_claim_ship()` (offered crew hull first on private offers, else berthed crew hull at this outpost, else first crew hull, else `/obj/item/holochip` on `claim_turf`), drops vouchers, any `CAPTURED` poster and crew items (`bounty_return_crew_items()`) on `claim_turf`, reserves the `/datum/bounty_record` in `GLOB.bounty_prisoner_pool` (`preferred_prison = WEAKREF(prison)`), deletes the criminal inside shut Processing, and speaks the warden's state line.
- Ship mission pads (`bounty_turn_in.dm`) refuse live catches on non-kill-only postings with `"Alive. The lockup takes those."`; corpses, `/obj/item/bounty_proof` tags and kill-only trophies remain on the ship pad.

### Admin tools and metrics (`outpost_admin_prison.dm`, `outpost_prison_metrics.dm`)

- `Outpost Manipulator` (`outpost_admin.dm`, `tgui/packages/voidcrew_tgui/interfaces/OutpostManipulator.tsx`) lists `GLOB.outpost_prisons` at top level (`select_lockup`, `lockup_jump`, `lockup_vv`) and exposes `prison_book_player` (`admin_booked = TRUE` so `inmate_tick()` needs no police warrant), `prison_release_inmate`, `prison_riot`, `prison_fill`, and `prison_audience` alongside prisoner/guard controls.
- `outpost_prison_metrics.dm` records category `METRIC_LOCKUP` (`"lockup"`) rows in `round_metric`: `lockup_booked`, `lockup_served` (tallied), `lockup_worked_off` (tallied), `lockup_escape`, `lockup_break_in`, `lockup_riot`, `bounty_claimed_live`, and `bounty_claimed_dead`.

## Key files

- `voidcrew/modules/trade_prison/outpost_prison_core.dm`, `outpost_prison_host.dm` — `/area/voidcrew/outpost_lockup`, `/datum/outpost_prison`, `ensure_prison()`, map scanning, `has_audience()`, tick loop
- `voidcrew/modules/trade_prison/outpost_prison_doors.dm`, `outpost_prison_processing.dm`, `outpost_prison_containment.dm`, `outpost_prison_breach.dm` — cell/staff airlocks, hatch windoors, 3-minute self-mend, Processing state machine, cell-block BFS
- `voidcrew/modules/trade_prison/outpost_prison_warden_npc.dm`, `outpost_prison_claim.dm` — front-desk warden NPC, Processing live bounty hand-in, `lockup_claim()`
- `voidcrew/modules/trade_prison/outpost_prison_inmates.dm`, `outpost_prison_work.dm`, `outpost_prison_police.dm` — `/datum/prison_sentence`, police booking/release/escape/bail seams, five inmate jobs, police dispatch into the lockup
- `voidcrew/modules/trade_prison/outpost_prison_prisoner.dm`, `outpost_prison_conditions.dm`, `outpost_prison_routine.dm`, `outpost_prison_riot.dm`, `outpost_prison_trouble.dm`, `outpost_prison_breakout.dm`, `outpost_prison_guards.dm`, `outpost_prison_guard_routine.dm`, `outpost_prison_guard_combat_sense.dm` — NPC prisoners, galley hatches, cleanbot, riots, breakouts, standing two-guard roster
- `voidcrew/modules/trade_prison/outpost_prison_bounty.dm`, `outpost_prison_boss_moves.dm` — prisoner transfer pool targeting `GLOB.outpost_prisons`, tier toughness, meek hatch/door escapes, boss riot moves
- `voidcrew/modules/trade_prison/outpost_prison_extras.dm`, `outpost_prison_pastimes.dm`, `outpost_prison_life.dm`, `outpost_prison_social.dm`, `outpost_prison_mail.dm`, `outpost_prison_contraband.dm`, `outpost_prison_leads.dm` — yard cards/dice/parties, hatch mail, mattress/cistern stashes, inmate leads, prisoner relationships and memory
- `voidcrew/modules/trade_prison/outpost_admin_prison.dm`, `outpost_prison_metrics.dm` — Outpost Manipulator lockup panel and `lockup` round metrics
- `voidcrew/_DEFINES/outpost_prison_lockup.dm`, `outpost_prison_needs.dm`, `outpost_prison_conditions.dm`, `outpost_prison_guards.dm`, `outpost_prison_bounty.dm`, `outpost_prison_trouble.dm`, `metrics.dm` — lift stop, Processing states, work values, tuning constants, `METRIC_LOCKUP`
- `voidcrew/_maps/map_files/outposts/trader_outpost_{general,outfitter,black_market}.dmm` — mapped lockups on Halcyon, Quartermain and the Undertow
- `voidcrew/modules/unit_tests/voidcrew_outpost_prison_*.dm`, `voidcrew_trade_prison_*.dm` — unit tests for core wing mechanics, Processing, doors, guards, inmates, work, police seams, warden, live claims, pad split, admin tools and metrics

## Related systems

- [[modules/outpost_police]] — routes unpaid 1–2 star fines and 3+ live arrests into `book_player()`, treats held inmates as `in_custody()` via `cell_holding()`, stores inmate gear in wing property lockers, charges `KILL_STAFF` on the warden and prison guards, replaces a dead warden via `recovery_staff.dm`, and dispatches officers to `outpost.prison` (`lockup_sector_of()`) on break-ins or loose prisoners.
- [[modules/bounties]] — refuses live catches on ship mission pads (`bounty_turn_in.dm`), settles live catches at Processing via `lockup_claim()`, and feeds `GLOB.bounty_prisoner_pool` into trader lockups (`outpost_prison_bounty.dm`).
- [[modules/trade]] — hosts `outpost.prison` on `/obj/structure/overmap/trader_outpost`, adds the `Lockup` hangar elevator stop (`trade/outpost_elevator.dm`, `trade_floors/floor_lift.dm`, `trade_prison/outpost_prison_host.dm`), and shares `/mob/living/carbon/human/npc/ambient_npc/outpost/trader` for the front-desk warden.
- [[modules/human_npcs]] — provides the real human bodies, AI controllers, locked gear and combat sense used by prisoners, guards and the lockup warden.
- [[modules/player_outposts]] — formerly owned the purchasable prison wing and cell block extensions; `OutpostManipulator` (`outpost_admin.dm`) still hosts the admin UI for trader lockups.
- [[modules/metrics]] — stores the `lockup` category events (`outpost_prison_metrics.dm`) in `round_metric`.

## Status & known issues

- Status: `wip`. Built across waves 1–5 on `feature/outpost-prison` (2026-11-14); standard compile is clean (`0 errors, 0 warnings`), full unit-test pass and live playtest pending.
- [ ] Run the full `-DCIBUILDING` unit-test suite and a live playtest across all three trader outposts (arrest booking, yard work, riots, live bounty hand-ins, kingpin hand-in at the Undertow).
- [ ] Fixer crime jobs (`feature/outpost-jobs`, [[modules/outpost_jobs]]) still stage their scripted jailbreak against the security-station police cells, which remain mapped untouched.
- Last meaningful change: 2026-11-14

## Ideas / future work

- Hook a fixer jailbreak variant (`feature/outpost-jobs`) to target a named high-tier prisoner inside the outpost lockup yard.
- Tune galley restock pace, yard mess rate, and sentence work-off amounts once `lockup` round metrics accumulate from live rounds.

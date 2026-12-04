---
name: Tutorials
description: Passive tutorial checklist. Thirteen activity items whose steps tick themselves as players do things, saved per ckey in tg's tutorial_completions table under vc/ keys, shown in an OOC tgui panel that opens on every spawn.
type: feature
status: wip
category: crew-rp
related: [modules/onboarding, modules/overmap, modules/ship_combat, modules/research, modules/missions, modules/trade, modules/antag_ruins, modules/storage, modules/ship_saves, modules/player_outposts]
last-touched: 2026-11-10
---

# Tutorials

> A checklist of things to try (fly the ship, take a contract, set up R&D, survey a planet, explore a ruin, trade, keep the power on, get chrome, do surgery and a dissection, learn the zones, shelve crates and fill a smart locker, get repair drones working, save the ship, make a vestige pact) that ticks itself as players do them. No rewards, no HUD arrows; just a panel.

## Overview

Owner decisions (2026-11-10): a checklist of activity tutorials shown automatically to everyone on spawn, closable for the round, a preference to turn it off, a plain OOC tgui panel, no rewards, no combat tutorial, silent when an item finishes. How-to text is allowed inside this panel only (kit rule exception). It replaced the orientation briefing popup from [[modules/onboarding]]; the briefing's zone content became the ninth item, "Zones".

tg's own `/datum/tutorial` system (one HUD overlay at a time) is not used. Only its DB table is shared. `voidcrew/edits/subsystem/tutorials.dm` stays unchanged.

The build was split: Part A (core: defines, catalog, progress, panel, preference, Zones item, dock/undock/land/survey signals), Parts B and C (the hooks in `hooks_*.dm`) and Part D (unit tests in `voidcrew/modules/unit_tests/voidcrew_tutorials.dm`). All are on branch `feature/tutorial-checklist` as of 2026-11-10. Later owner additions: a required "Dissect a body" step in First surgery, a tenth item, "Vestige pact", a required "Do an execution" step last in Cyberware, and three items between Zones and Vestige pact: "Storage", "Repair drones" and "Save your ship". On 2026-11-10 the owner split research in two: "R&D setup" (`vc/research`, the real kit-to-linked-devices build) and a new "Surveys" item (`vc/surveys`) right after it, and added "Travel to an outpost and dock" (`vc/trade/travel`) as the first trade step. The branch is stacked on the hyperviolence PR (#512, chrome finishers) and the ship saves PR (#491), and merges both plus current master. Nothing has been playtested.

## How it works

- **Data model** (`tutorial_catalog.dm`) — `/datum/vc_tutorial` per item (`id`, `name`, `order`, `steps`) and `/datum/vc_tutorial_step` per step (`key`, `name`, `text`, `optional`). Step procs: `availability(mob/user)` returns a short note or null; `excused(mob/user)` drops the step from that viewer's count (captain-only Ship Management and ship saving, no generator aboard); `state_satisfied(mob/user)` credits on panel open (survey node researched, survey console aboard, warfare or repair swarm researched, and the R&D setup checks below).
- **Keys** (`voidcrew/_DEFINES/tutorials.dm`) — `TUTORIAL_ITEM_*` (`vc/ship`, `vc/contract`, `vc/research`, `vc/surveys`, `vc/ruin`, `vc/trade`, `vc/power`, `vc/chrome`, `vc/surgery`, `vc/zones`, `vc/storage`, `vc/repair_drones`, `vc/ship_save`, `vc/vestige`) and `TUTORIAL_STEP_*` (`vc/<item>/<step>`). Never rename a shipped key.
- **Progress** (`tutorial_progress.dm`) — `SSvc_tutorials` (SS_NO_FIRE) keeps `progress[ckey][key] = TRUE`. It loads `tutorial_key LIKE 'vc/%'` rows on `COMSIG_GLOB_CLIENT_CONNECT` and for clients connected at Initialize, merging with credits already made. Without a DB, progress is per round.
- **Credit API** — `tutorial_credit(mob/user, step_key)`: ckey is `user.ckey || ckey(user.mind?.key)`; an already-done step returns after one lookup; a new one is marked, INSERTed async (`ON DUPLICATE KEY UPDATE`), and the item key is written too when that finishes the item (the item key wins over later step additions). `tutorial_credit_crew(ship, step_key, aboard_only = FALSE)` loops `ship.ship_team.members` and credits each `mind.current`, optionally only those aboard (`get_ship_from_atom`).
- **Ship signals** — an `/obj/structure/overmap/ship/Initialize` override (non-NPC ships) registers `COMSIG_VOIDCREW_SHIP_DOCKED` (dock, plus `vc/ruin/land` on a non-empty planet, or `vc/trade/travel` on an `/obj/structure/overmap/trader_outpost`; player outposts don't count), `COMSIG_VOIDCREW_SHIP_UNDOCKED` and `COMSIG_VOIDCREW_SURVEY_COMPLETED` (any surveyed object, whole crew).
- **R&D setup** (`hooks_research.dm`, item `vc/research`) — `vc/research/kit` when a player picks up (`pickup`) or opens (`/datum/storage/box/rndkit/open_storage`) the R&D kit box `/obj/item/storage/box/rndboards/all` (the autolathe prints on a timer with no user); `vc/research/server`, `vc/research/console` and `vc/research/protolathe` from `on_construction(user)` on `/obj/machinery/rnd/server/ship`, `/obj/machinery/computer/rdconsole` and `/obj/machinery/rnd/production/protolathe` (flatpack deploy or frame build, never mapped machines); `vc/research/disk` from the ship server's `attacked_by` when it went from no `source_code_hdd` to the inserted disk; `vc/research/multitool` from the ship server's `multitool_act` when the buffer is the disk's techweb; `vc/research/link` from the console's or protolathe's `multitool_act` once `tutorial_ship_rnd_linked()` holds: the ship has an R&D console and a protolathe both on a web served by a ship server. Hulls with R&D mapped get `state_satisfied` credit: kit and server when a ship server is aboard, disk when the ship has a research web, console and protolathe when one is aboard, multitool and link when everything is already linked.
- **Surveys** (`hooks_research.dm` plus the survey signal, item `vc/surveys`) — `vc/surveys/node` (Orbital Survey Console researched, whole crew), `vc/surveys/build` (survey console opened), `vc/surveys/survey` (survey completed, whole crew), `vc/surveys/notes` (notes redeemed at an R&D console).
- **Zones** (`hooks_zones.dm`) — `complete_zone_transition()` override credits the crew aboard with `vc/zones/yellow` on reaching yellow or red and `vc/zones/red` (optional) on red. A `/datum/techweb/research_node` override credits the ship's crew with `vc/zones/warfare` when Shuttle Warfare Systems (`TECHWEB_NODE_SHIP_COMBAT`) is researched. `COMSIG_SHIP_ZONE_CHANGED` is defined but never sent, so it isn't used.
- **Medical** (`hooks_medical.dm`) — cyberimp and cyberware-eye `on_mob_insert` (not special) credit the body for `vc/chrome/install`; `surgery_step/initiate` credits `vc/surgery/start`; `surgery/complete` credits `vc/surgery/finish` before its qdel; `/datum/surgery_step/experimental_dissection/success` credits `vc/surgery/dissect` when the body's `dissection_points_paid` went up (every dissection tier inherits it; a spent body doesn't count).
- **Chrome execution** (`hooks_chrome_finisher.dm`) — a `/datum/hv_finisher/stop` override credits the user (if keyed) with `vc/chrome/execute` when the finisher was running and `completed` or the reason is `HV_FINISHER_DONE`. Only the cyberware finishers count, via `GLOB.tutorial_chrome_finisher_types`: `/datum/hv_finisher/chrome` (Gorilla Arms), `/datum/hv_finisher/mantis_scissor` (Mantis Blades) and `/datum/hv_finisher/garrote` (Widowline monowire). The last two are not chrome subtypes, which is why it hooks the base proc. Boss finishers and gun executions (`overlays_exec/executions.dm`, not an `hv_finisher`) don't count. User, `running` and `completed` are captured before `..()` because the end callback can qdel the finisher inside it.
- **Storage** (`hooks_storage.dm`, item `vc/storage`) — `vc/storage/shelf` from `/obj/item/rack_parts/cargo_shelf/attack_self` when the parts were used up (only on a successful assembly; mapped shelves never pass through it); `vc/storage/crate` from `/obj/structure/cargo_shelf/load_crate` returning TRUE; `vc/storage/locker` from `/obj/machinery/smartfridge/storage/on_construction(user)` (machine-frame completion only); `vc/storage/store` from the locker's `load()` (by hand) or `load_storage()` (a bag emptied into it, count > 0).
- **Repair drones** (`hooks_repair_drones.dm`, item `vc/repair_drones`) — `vc/repair_drones/research` from a third `/datum/techweb/research_node` override on `TECHWEB_NODE_SHIP_REPAIR_SWARM` (whole crew, plus a `state_satisfied` check of the ship's web); `vc/repair_drones/assemble` from `/datum/component/construction/ship_repair_drone/check_step` when the chassis was deleted (the last step spawns the drone); `vc/repair_drones/link` from `/obj/structure/ship_repair_drone/multitool_act` when `console` went from null to set; `vc/repair_drones/repair` from the ship construction console's `perform_record_repair()` returning TRUE (crew aboard `current_ship`).
- **Save your ship** (`hooks_ship_save.dm`, item `vc/ship_save`) — `vc/ship_save/dock` from `/datum/outpost_berth/ship_bay/on_ship_docked` once the hull is in the bay's dock (crew aboard); `vc/ship_save/save` from `/datum/ship_checkpoint_ui/save_ship` returning TRUE (captain only: non-captains are excused and see "Captain only."); `vc/ship_save/load` (optional) from `/datum/ship_saves/spend`, which runs when a save is used from the lobby or a shipyard console build, credited by ckey. Loading needs the original hull gone, so it is optional.
- **Vestige pact** (`hooks_vestige.dm`, item `vc/vestige`, last in order) — `vc/vestige/find` on entering `/area/ruin/space/has_grav/vestige` (chains with the `/area/ruin/Entered` hook, so it also ticks `vc/ruin/find`); `vc/vestige/pact` from `/datum/vestige_trial/begin`; `vc/vestige/trial` from `/datum/vestige_trial/complete` when `fulfilled` went from FALSE to TRUE (owner and body saved before the parent qdels the trial); `vc/vestige/claim` from `/datum/action/vestige_reward/claim` when `paid` went from FALSE to TRUE.
- **Panel** (`tutorial_panel.dm`, tgui `TutorialChecklist`) — one `GLOB.tutorial_checklist` datum, `GLOB.always_state` (ghosts can open it). Static data is the catalog; `ui_data` is the viewer's done keys, notes and excused keys. Autoupdate is off; credits push updates. Only action: `toggle_spawn_open`. `try_show_tutorial_checklist(mob)` is called from `voidcrew/edits/mobs/new_player.dm` and `player_outposts/outpost_residents.dm`; it opens 4 s later unless the preference is off, the ckey closed it this round (`GLOB.tutorial_checklist_hidden`, set in `ui_close`), or everything is done. OOC verb "Tutorials" reopens it.
- **Preference** (`preferences.dm`) — `/datum/preference/toggle/tutorial_checklist`, game preferences, default on. Progress is tracked either way.

## Key files

- `voidcrew/_DEFINES/tutorials.dm` — item and step keys
- `voidcrew/modules/tutorials/tutorial_catalog.dm` — items, steps, text, availability and state checks
- `voidcrew/modules/tutorials/tutorial_progress.dm` — SSvc_tutorials, DB, credit API, ship signal handlers
- `voidcrew/modules/tutorials/tutorial_panel.dm` — panel datum, spawn auto-open, OOC verb
- `voidcrew/modules/tutorials/hooks_zones.dm` — Zones item hooks
- `voidcrew/modules/tutorials/hooks_{ship,contract,trade,world,research,power,medical,vestige,chrome_finisher,storage,repair_drones,ship_save}.dm` — hooks
- `voidcrew/modules/unit_tests/voidcrew_tutorials.dm` — catalog and hook tests
- `tgui/packages/voidcrew_tgui/interfaces/TutorialChecklist.tsx`, `preferences/features/tutorials.tsx`

## Related systems

- [[modules/onboarding]] — its orientation briefing was retired into the Zones item
- [[modules/overmap]] — dock/undock signals and zone transitions credit steps
- [[modules/ship_combat]] — Shuttle Warfare Systems research is a Zones step
- [[modules/research]] — R&D setup and survey steps
- [[modules/missions]] — contract steps
- [[modules/trade]] — outpost trade and chrome purchase steps
- [[modules/antag_ruins]] — vestige pact, trial and boon steps
- [[modules/storage]] — cargo shelf and smart locker steps
- [[modules/ship_saves]] — save and load steps; the tutorial adds no machines or structures, so `clear_stock()` and the ship-save exclusion lists are unaffected

## Status & known issues

- Status: wip. Compiled; 19 focused unit tests pass (catalog plus every hook family, including R&D setup from built server through linked devices and the trader-outpost dock). The new items are tested for smart locker build and store, repair swarm research and save use; shelf and crate loading (do_after), drone assembly and linking, drone repairs, bay docking and saving have no tutorial test. Not playtested.
- [ ] Machine availability scans are cached 60 s per ship, so a newly built machine can take a minute to clear its note.
- Last meaningful change: 2026-11-10

## Ideas / future work

- Optional "Show me" client-image arrow over the nearest matching machine aboard (parent to the viewer's turf; through-walls trap).

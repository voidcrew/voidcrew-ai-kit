---
name: Onboarding
description: New-player guidance. A one-time lobby popup to pick combat mode or intents, and helm advisories before an unarmed ship crosses into a dangerous band. The old orientation briefing became the Zones item of the tutorial checklist.
type: feature
status: wip
category: crew-rp
related: [modules/tutorials, modules/intents, modules/overmap, modules/ship_combat, modules/shuttle]
last-touched: 2026-11-10
---

# Onboarding

> Two small nudges for new players: pick a melee control scheme the first time you connect, and get warned before flying an unarmed hull into space where you can be boarded or shot. Everything else new players are shown lives in the [[modules/tutorials|tutorial checklist]].

## Overview

The zone bands are the sharpest difficulty step in a round and new crews tend to find out the hard way. The lobby popup exists because a first-time player left within seconds after seeing combat mode; it lets them choose classic intents instead. The zone advisory fires at the moment a ship commits to crossing into a band its research cannot protect it in.

Until 2026-11-10 this module also had an orientation briefing popup (testing-phase notice with a Discord link, zone rules, ship-combat research path) opened 4 s after the first spawn of each round. The owner folded it into the tutorial checklist: its zone and warfare content is now the checklist's "Zones" item (`vc/zones`), and the testing-phase section and bug-report link were dropped. `orientation.dm`, `OrientationBriefing.tsx`, `try_show_orientation_briefing()`, `GLOB.orientation_briefing_seen` and the "Orientation Briefing" OOC verb are gone; the spawn paths call `try_show_tutorial_checklist()` instead.

## How it works

- **First-time notice** (`first_time_notice.dm`) — hooks `/mob/dead/new_player/Login()`. If the player's savefile lacks `voidcrew_seen_first_time_notice`, a `tgui_alert` opens 2 s later: "Combat Mode", "Classic Intents" or "Not Now". The choice writes `/datum/preference/toggle/use_intents` with `write_preference()` and sets the savefile flag. Closing or timing out leaves the flag unset, so the player is asked again next visit. `GLOB.first_time_notice_pending` stops duplicate popups across round restarts. Interviewees are skipped.
- **Zone advisory** (`zone_advisory.dm`) — `warn_zone_unprepared()` is called from `start_zone_transition()` in overmap `ship.dm`. If the target band is not green and the ship lacks Shuttle Warfare Systems research (`has_ship_combat_research()` in `voidcrew/modules/ship_combat/research.dm`), it sends a danger `ship_notify`. A 2-minute cooldown silences repeats for the same band only. `zone_advisory_state()` feeds a standing warning to the helm's alert rail (`data["zone_advisory"]` in `_helm.dm`), critical in the red band.

## Key files

- `voidcrew/modules/onboarding/first_time_notice.dm` — lobby popup and savefile flag
- `voidcrew/modules/onboarding/zone_advisory.dm` — transition warning and helm rail state

## Related systems

- [[modules/tutorials]] — the tutorial checklist; its Zones item replaced the orientation briefing
- [[modules/intents]] — the `use_intents` preference the first-time notice writes
- [[modules/overmap]] — zone bands, `start_zone_transition()` which triggers the advisory
- [[modules/ship_combat]] — `has_ship_combat_research()` decides whether a ship is "unarmed"
- [[modules/shuttle]] — the helm shows the standing advisory

## Status & known issues

- Status: wip.
- Last meaningful change: 2026-11-10 (orientation briefing retired into the tutorial checklist, branch `feature/tutorial-checklist`, not yet merged).

## Ideas / future work

- Nothing open here; new-player guidance goes into the tutorial checklist.

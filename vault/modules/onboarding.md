---
name: Onboarding
description: New-player guidance. A one-time lobby popup to pick combat mode or intents, a per-round orientation briefing on zones and research, and helm advisories before an unarmed ship crosses into a dangerous band.
type: feature
status: wip
category: crew-rp
related: [modules/intents, modules/overmap, modules/ship_combat, modules/shuttle]
last-touched: 2026-09-07
---

# Onboarding

> Three small nudges for new players: pick a melee control scheme the first time you connect, read one short briefing the first time you spawn each round, and get warned before flying an unarmed hull into space where you can be boarded or shot.

## Overview

The zone bands are the sharpest difficulty step in a round and new crews tend to find out the hard way. This module explains them at three moments. The lobby popup exists because a first-time player left within seconds after seeing combat mode; it lets them choose classic intents instead. The orientation briefing covers the testing phase, what each zone band allows, and that ship defenses are researched, not bought. The zone advisory fires at the moment a ship commits to crossing into a band its research cannot protect it in.

## How it works

- **First-time notice** (`first_time_notice.dm`) — hooks `/mob/dead/new_player/Login()`. If the player's savefile lacks `voidcrew_seen_first_time_notice`, a `tgui_alert` opens 2 s later: "Combat Mode", "Classic Intents" or "Not Now". The choice writes `/datum/preference/toggle/use_intents` with `write_preference()` and sets the savefile flag. Closing or timing out leaves the flag unset, so the player is asked again next visit. `GLOB.first_time_notice_pending` stops duplicate popups across round restarts. Interviewees are skipped.
- **Orientation briefing** (`orientation.dm`, tgui `OrientationBriefing`) — `try_show_orientation_briefing()` is called on spawn from `voidcrew/edits/mobs/new_player.dm` and from player outpost resident spawns. It opens 4 s later, once per ckey per round (`GLOB.orientation_briefing_seen`). One global `/datum/orientation_briefing` serves everyone. Static data holds the three zone rows (built in DM so rule text sits next to the defines) and the ship-combat research path read from live techweb nodes. `ui_data` reports the viewer's ship and whether it has warfare research. Buttons open the Discord and wiki links in the player's browser. The OOC verb "Orientation Briefing" reopens it.
- **Zone advisory** (`zone_advisory.dm`) — `warn_zone_unprepared()` is called from `start_zone_transition()` in overmap `ship.dm`. If the target band is not green and the ship lacks Shuttle Warfare Systems research (`has_ship_combat_research()` in `voidcrew/modules/ship_combat/research.dm`), it sends a danger `ship_notify`. A 2-minute cooldown silences repeats for the same band only. `zone_advisory_state()` feeds a standing warning to the helm's alert rail (`data["zone_advisory"]` in `_helm.dm`), critical in the red band.

## Key files

- `voidcrew/modules/onboarding/first_time_notice.dm` — lobby popup and savefile flag
- `voidcrew/modules/onboarding/orientation.dm` — briefing datum, spawn hook, OOC verb
- `voidcrew/modules/onboarding/zone_advisory.dm` — transition warning and helm rail state
- `tgui/packages/voidcrew_tgui/interfaces/OrientationBriefing.tsx` — briefing UI

## Related systems

- [[modules/intents]] — the `use_intents` preference the first-time notice writes
- [[modules/overmap]] — zone bands, `start_zone_transition()` which triggers the advisory
- [[modules/ship_combat]] — `has_ship_combat_research()` decides whether a ship is "unarmed"
- [[modules/shuttle]] — the helm shows the standing advisory
- [[modules/player_outposts]] — outpost residents also get the briefing on spawn

## Status & known issues

- Status: wip. Landed in the 2026-09-07 merge; wording is tied to the current zone rules.
- [ ] The zone rules in the briefing are hand-written strings in `ui_static_data()`. If zone permissions or pay multipliers change, this text must change too.
- [ ] The Discord and wiki URLs are hard-coded defines in `orientation.dm`; the wiki one must be kept in step with `WIKIURL` in `config/voidcrew/voidcrew_config.txt`.
- Last meaningful change: 2026-09-07

## Ideas / future work

- Generate the zone rows from the zone datums instead of hand-written strings.
- A short tutorial pointer to the helm and construction console for first-time captains.

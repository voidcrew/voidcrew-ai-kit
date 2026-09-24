---
name: Plan — Waypoint tracker
description: Production checklist for the ship waypoint / helm navigation readout — what needs to happen before calling it stable
type: plan
related: [modules/overmap, modules/missions, modules/trade, modules/npc_ships]
---

# Plan: Waypoint tracker → stable

> Reference doc: [[modules/overmap]] (§ Waypoints & ship_waypoints.dm)

Landed 2026-06-12. Ships carry a `waypoints` list of `/datum/ship_waypoint` datums; the helm shows a live "Navigation" readout with distance and 8-point bearing per entry, grouped by category (missions, bounties, scan contacts, outposts, live ships). Mission datums push/update/remove their own waypoints; trader outposts are injected every tick as permanent entries. The waypoint datum has a `tracked_target` weakref for moving targets (pirate bounty paid-tracking).

---

## Production definition

- No waypoint leaks across session (missions cleaned up, pirate refs don't linger)
- Helm readout is usable when 10+ waypoints are active (filtering works, not overflowing)
- Players can manage their own waypoints without needing admin help
- Lifecycle edge cases (mission fail, ship destroyed, ruin despawn) all clean up correctly

---

## Checklist

### P0 — Must fix before calling functional

- [ ] **Lifecycle leak audit**: run through every codepath that pushes a waypoint and verify the corresponding cleanup fires:
  - Mission waypoints: removed in `datum/mission Destroy()` — verify this fires on fail, give-up, and timeout (not just turn-in)
  - Recovery retarget: old waypoint replaced in-place (keyed by `REF(mission)`) — verify no ghost entries if retarget fires multiple times
  - Pirate bounty tracked_target: weakref — verify `resolve()` gracefully handles a destroyed ship and the waypoint eventually disappears rather than showing stale coordinates
- [ ] **Helm UI overflow**: test with a full round's worth of waypoints active simultaneously (5 missions + 3 outposts + 10 scan contacts + live ships). Confirm the readout scrolls or paginates; if it wraps in a way that makes lower entries unreachable, fix the TGUI layout

### P1 — Should ship before calling stable

- [ ] **Bulk clear by category**: currently only per-waypoint clear buttons. Add a "clear all scanned ruins" / "clear all planets" action so crews can reset their scan contacts without clicking through 15 entries one by one
- [ ] **Waypoint cap per ship**: no current limit on how many waypoints a ship accumulates. An uncapped list from repeated scanning is a memory concern and a UI concern; decide a reasonable ceiling (e.g. 50 non-permanent waypoints) and enforce it with a FIFO eviction or a warning
- [ ] **Player feedback on waypoint push**: when a mission pushes a waypoint on accept, or a scan adds new contacts, there's no toast/sound to alert the crew. Add a short balloon alert on the helm computer and/or a quiet notification sound
- [ ] **Bearing display validation**: visually verify that the 8-point compass bearing (NE, SW, etc.) reads correctly for waypoints at all four quadrants of the overmap, including when the ship is near an edge (wrapping if overmap wraps, or clamped if it doesn't)

### P2 — Nice to have, not blocking stable

- [ ] **Overmap turf marker**: a small icon rendered on the overmap tile corresponding to a charted waypoint (a dot or flag), so the crew can see their charted locations on the 2D map view and not just the text readout. Needs a render layer on the overmap tile
- [ ] **Proximity ping**: optional notification when the ship enters within N tiles of a charted waypoint (configurable, off by default). Useful for "navigate to this ruin" without having to watch the distance counter
- [ ] **Share waypoints between helm computers**: if a ship has two helm consoles, do they share the same waypoint list? Verify this is the case (both point to the same ship datum's `waypoints` list) or make it so

---

## Open questions

- Should scan contacts (ruins/planets found via active scan) be permanent-for-round even if the crew manually clears them? Right now they're individually clearable; is that correct or should discovered objects stay discovered?
- Should there be a "name this waypoint" feature for player-set custom pins, or is that out of scope for now?

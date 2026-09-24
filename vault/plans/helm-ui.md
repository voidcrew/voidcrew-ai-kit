---
name: Plan — Helm computer UI
description: Production checklist for HelmComputer.jsx and _helm.dm — the primary player interface for navigation, sensors, and overmap
type: plan
related: [plans/waypoint-tracker, plans/radar-sensors, modules/shuttle, modules/overmap]
---

# Plan: Helm computer UI → stable

> Related: [[plans/waypoint-tracker]], [[plans/radar-sensors]]
> Key files: `voidcrew/modules/shuttle/helm/_helm.dm`, `tgui/packages/voidcrew_tgui/interfaces/HelmComputer.jsx`

The helm UI is the player-facing surface for most of the branch's new systems: the unified navigation readout (waypoints + outposts + live ships), active scan buttons, scan cooldown countdown, and all existing flight controls. It received 147 lines of JSX changes and 84 lines of DM backend changes across the branch. It's the thing players will interact with most and the most likely to need iteration — but no other plan directly owns it.

---

## Production definition

- The navigation section is scannable at a glance, not overwhelming
- Category filtering actually helps when many entries are present
- Scan controls are clearly labeled and discoverable
- The UI works cleanly at edge cases (no waypoints, 20+ waypoints, scan on cooldown)
- New players can figure out the core flow without reading a guide

---

## Checklist

### P0 — Must fix before calling functional

- [ ] **Empty-state UX**: what does the navigation section look like when a ship has zero waypoints and no scan contacts yet? Verify there's a helpful prompt ("Scan for contacts with the buttons below" or similar) and not a blank section
- [ ] **Category filter state on UI reopen**: if a player switches the category filter to "Missions" then closes and reopens the helm UI, does the filter reset to "All" or persist? Decide which is correct behavior and verify it's consistent

### P1 — Should ship before calling stable

- [ ] **Navigation readout usability test**: open the helm with a full round's worth of entries active — 3 trader outposts (permanent), 3 mission waypoints, 5+ scan contacts, and 2-3 live ships. Does the list remain usable? Do the category chips work correctly? Is there a scroll cap or overflow?
- [ ] **Scan button labeling**: verify the active scan buttons ("Scan: Planets", "Scan: Ruins") are clearly labeled and a new player understands they need to be flying to use them (they're state-gated to `OVERMAP_SHIP_FLYING`)
- [ ] **Cooldown display**: the countdown for the 1-minute scan cooldown is in `ui_data` (`scanCooldownRemaining`). Verify it renders in the JSX as a readable timer, not a raw millisecond number
- [ ] **Sensor range display**: `sensorRange` is sent to the UI. Is it displayed anywhere (e.g., "Range: 6 tiles")? If not, add a small indicator so players understand what upgrading sensors actually does to their scan radius
- [ ] **Waypoint clear button placement**: the per-waypoint remove button should be easy to hit without accidentally triggering navigation actions. Test on a small display; consider hover-reveal or a right-side trash icon
- [ ] **Live ship contact visual distinction**: ephemeral ship contacts (tier-3 scanning) look identical to charted waypoints in the list. Consider an icon or color difference to distinguish "this will vanish when they leave range" from "this is permanently charted"

### P2 — Nice to have, not blocking stable

- [ ] **Bearing visualization**: the 8-point compass bearing is text-only (e.g., "NE"). A small directional arrow or mini compass rose next to the distance would be faster to parse when navigating
- [ ] **Waypoint distance color coding**: entries within 5 tiles show green distance, 5-15 yellow, 15+ red (or similar) — instant at-a-glance sense of how far away something is
- [ ] **Scan animation in the UI**: a brief "scanning..." spinner or pulse on the nav section while an active scan runs would sell the action; currently it's instant-feedback via the helm speaker says()
- [ ] **Zone indicator on entries**: show what zone a charted ruin/planet is in (G/Y/R badge) so crews can assess danger before flying toward it

---

## Open questions

- Should the navigation section collapse or be toggleable? On a small display it competes with the flight controls and overmap
- When tier-3 ship tracking shows live ships, should it show the ship's zone too, or just name/distance/bearing?

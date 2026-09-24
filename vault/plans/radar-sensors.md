---
name: Plan — Radar & sensors
description: Production checklist for the ship sensor / active scan / star chart system — what needs to happen before calling it stable
type: plan
related: [modules/overmap, modules/research, modules/trade]
---

# Plan: Radar & sensors → stable

> Reference doc: [[modules/overmap]] (§ Sensors & discovery, ship_sensors.dm + star_chart.dm)

Landed 2026-06-13. Active scan sweeps in-range static objects (`sensor_detectable` flag) and adds them as waypoints; a 1-minute cooldown only costs a ticket on productive scans. Three research tiers widen range (4→6→8→10), then identify ruins by true name, then add ephemeral live ship tracking. Star charts (trader SKUs) bulk-chart a full zone band. Everything feeds the unified helm nav readout.

---

## Production definition

- Active scan sound and visual feedback make the action feel tangible
- The three research tiers have a clearly noticeable effect when crossed
- Tier 3 ship tracking is playtested and doesn't feel oppressive for PvP
- Balance (range numbers, cooldown, node costs) has been tuned against at least one playtest
- Players can figure out how to use sensors without a tutorial

---

## Checklist

### P0 — Must fix before calling functional

- [ ] **Nebula concealment verification**: `can_scan_ships()` is supposed to skip nebula-hidden ships. Verify the nebula-hidden flag is actually checked (not just intended) and that a ship inside a nebula tile doesn't show on a tier-3 scan; if the flag is set via a signal or var, confirm it's properly applied when a ship enters a nebula
- [ ] **R&D server lookup correctness**: `get_research_web()` looks for an onboard `/obj/machinery/rnd/server/ship` and caches the result for 10 seconds. Verify this correctly finds the server on a ship that has one, returns null gracefully for ships without one, and invalidates the cache correctly if the server is destroyed mid-round

### P1 — Should ship before calling stable

- [x] ~~**Active scan sound effect**~~ — already wired: `ping.ogg` on successful scan, `terminal_error.ogg` on cooldown and empty sweep (both in `_helm.dm` `active_scan` handler)
- [ ] **Helm UI scan-state feedback**: while the 1-minute cooldown is running, the helm buttons should clearly show a countdown (the design says this is in place — verify it displays correctly and isn't just a disabled button with no explanation)
- [ ] **Tier 3 power playtest**: live ship tracking at tier 3 reveals all in-range ships including pirates every tick. This is intentionally powerful (it's the late-game sensor payoff), but it needs at least one PvP session to confirm it doesn't make all piracy trivially avoidable or permanently expose pirates who rely on ambush
- [ ] **"Unknown signal" UX**: at tier 1, ruins show as "unknown signal (X, Y)" until identified. Verify this text is clear in the helm readout and players understand that upgrading sensors or using a star chart will reveal the true name
- [ ] **Research node costs**: the three radar nodes (`radar_array` → `radar_array_advanced` → `radar_array_elite`) are on the research tree but their costs have not been tuned against the rest of the tech tree. Balance against how early crews typically reach each tier; sensors should feel like a meaningful mid-game investment
- [ ] **Star chart balance**: yellow chart at 400 cr (outfitter), red chart at 2 vouchers (black market). Tune these after sensors have been in play — a star chart should feel like a meaningful time-buy vs. scanning manually, not obviously better or obviously pointless

### P2 — Nice to have, not blocking stable

- [ ] **Scan animation/VFX**: a brief sweep effect on the overmap (a circle expanding from the ship's position) would sell the active scan action without requiring a dedicated console. Could be a simple animated overlay on the overmap TGUI
- [ ] **Dedicated radar console**: currently all sensor controls live on the helm. A separate `/obj/machinery/computer/radar` (bought/printed, placed anywhere on the ship) would let sensor crews operate independently of the pilot — better crew division of labor. Low priority since the helm integration works
- [ ] **Passive sensor mode (T4?)**: a future tier that gives continuous low-range detection of anything entering sensor range, rather than requiring a manual active scan. Would need careful balance vs. ambush gameplay
- [ ] **Sensor jamming**: a late-game countermeasure module that prevents a ship from appearing on other ships' tier-3 tracking. Pairs with nebula concealment as the stealth axis

---

## Open questions

- Should a star chart also push waypoints for scan contacts the ship *hasn't* visited yet, or only chart what it discovers in bulk? (Currently charts a full zone band — does that feel too powerful at 2 vouchers for red?)
- Should scan range be affected by the ship's current zone (e.g. nebula tiles reduce effective range), or is zone purely a movement/combat modifier?
- Is it worth adding a physical sensor array item/upgrade on the ship hull that boosts range, in addition to the techweb tree? Or does the techweb tree cover the progression cleanly?

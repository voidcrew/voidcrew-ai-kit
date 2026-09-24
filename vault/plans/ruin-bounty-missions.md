---
name: Plan — Ruin bounty missions
description: Production checklist for the recovery/kill mission types — what needs to happen before calling them stable
type: plan
related: [modules/missions, modules/trade, modules/overmap]
---

# Plan: Ruin bounty missions → stable

> Reference doc: [[modules/missions]] (§ recovery.dm section)

Landed 2026-06-10. Two mission subtypes live on `missions/recovery.dm`: **item recovery** (a quest item spawns inside the ruin on load) and **kill** (a named faction-pirate target drops an ID tag on death). Both award trade vouchers and push a helm waypoint on accept. The mechanic works end-to-end; it's not playtested.

---

## Production definition

- Runs a full round without a crash related to mission lifecycle (ruin despawn, retarget, simultaneous claims)
- Kill target and retrieval item are both discoverable and fair by zone
- Mission board listing gives players enough info to make a decision without guessing
- Voucher reward is balanced against other voucher sources
- Art, sounds, and feedback are not placeholders

---

## Checklist

### P0 — Must fix before calling functional

- [ ] **Simultaneous-claim stress test**: two ships accept a recovery mission targeting the same ruin type at the same time — do they each get a separate target ruin, or conflict? *Code-side dedupe shipped 2026-07-21 (audit C pass): ruins carry a `mission_claims` counter and `/datum/mission_target/space_ruin/resolve()` prefers unclaimed ruins, double-booking only when every candidate is taken. Box stays open for the live two-ship verification*
- [ ] **Ruin despawn during active kill mission**: kill target is alive inside a ruin that unloads before the player reaches it — does the retarget fire correctly? Does the mission fail cleanly if retarget attempts are exhausted?
- [ ] **Waypoint cleanup**: verify waypoints pushed in `start_mission()` are actually removed in `Destroy()` and not leaked on mission fail/give-up/retarget
- [ ] **Kill target item drop**: confirm the ID tag drop is registered via signal or hard-coded, not dependent on the pirate mob having a specific loadout that might change upstream

### P1 — Should ship before calling stable

- [ ] **Zone-scaled kill target difficulty**: a red-zone ruin's named pirate should be meaningfully harder (better gear, higher stats) than a green-zone one — currently unclear if this is tuned or if all subtypes share one template
- [ ] **Voucher reward balance**: tune `voucher_count` per mission subtype and zone against the actual cost of goods at the trader — retrieval should feel worth the trip to a dangerous ruin; kill should pay more for proportionally more risk
- [ ] **Mission board listing polish**: the listing should show the target zone (green/yellow/red) and ruin name (if sensors have identified it) so players can assess risk before accepting
- [ ] **GPS link item sprite**: verify the GPS link has a non-placeholder icon; if it's using a base-TG default, get a real sprite
- [ ] **Audio**: a distinct sound on mission-start (waypoint pushed), mission-complete (turn-in), and mission-fail (timer expired or target destroyed without retrieval)
- [ ] **Kill target loot beyond the ID tag**: the pirate is potentially a tough mid-round fight; should it drop zone-appropriate gear in addition to the mandatory tag? Decide and implement

### P2 — Nice to have, not blocking stable

- [ ] **More mission variety**: beyond item and kill, consider "survive in the ruin for N minutes" (area control), "survey the ruin interior" (integration with the survey system), or "destroy a specific structure"
- [ ] **Faction variety on kill targets**: currently faction-pirate; could use other hostile factions (mercenaries, syndicate remnants) with different weapons/styles keyed to the zone band
- [ ] **Mission author flavor**: faction-flavored mission descriptions (e.g. recovery missions "from" a corporate contact vs. a pirate fence) — currently generic text
- [ ] **Difficulty preview on the board**: some indicator beyond zone that signals "this will be a tough fight" (skull icon, threat level text)

---

## Open questions

- Should item-recovery missions compete for the same ruin instance, or should each accepting ship get a *different* ruin of the same type? (Design decision — first answer likely "different ruins" but needs verifying)
- Should kill targets scale in *count* (1 in green, 2-3 in red) as well as difficulty, or only in difficulty?
- What's the voucher ceiling per mission? Should a red-zone kill mission ever give 3-4 vouchers to make it feel like a meaningful windfall?

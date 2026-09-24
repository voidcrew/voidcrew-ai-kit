---
name: Plan — Integration playtest
description: The end-to-end loop test — running all antag-dispersal branch features together in one real round before calling the branch shippable
type: plan
related: [plans/ruin-bounty-missions, plans/trader-outpost, plans/zone-loot-containers, plans/weapons-bench, plans/radar-sensors, plans/waypoint-tracker, plans/helm-ui]
---

# Plan: Integration playtest

None of the branch features have been tested together in one round. The individual systems have each had partial testing (trader outpost had one playtest, others have had zero), but the full loot-economy loop has never run end-to-end:

**Ruin → loot cache or bounty mission → vouchers → trader outpost → blueprint → weapons bench → gun in play**

This plan is for a dedicated integration session, not just "play the game and see what happens."

---

## Preconditions before scheduling this

- [ ] Weapons bench P0 items resolved (firing pin verified, wrong-part UX handled)
- [ ] At least one non-beach ruin set has loot caches placed
- [ ] The rare loot variant is placed somewhere
- [ ] Helm UI P0 items resolved (empty state, filter persistence)

---

## What to test

### The full economy loop

1. **Loot channel**: find a syndicate cache in a ruin → open it → what drops? Is the zone-roll correct for that ruin's location? Does the table feel right for the risk taken to get there?
2. **Mission channel**: accept a recovery or kill mission → follow the waypoint → complete the objective → receive vouchers → does the voucher_count feel proportional to the effort?
3. **Trader**: fly to a trader outpost with vouchers → buy a blueprint → does the shop feel worth visiting? Is the stock meaningfully differentiated by zone?
4. **Blueprint pipeline**: take the blueprint to the weapons bench → source a firing pin → research the part node → print the part at the protolathe → assemble the gun → fire it. Does every step work? Is the time investment reasonable?

### Sensor loop

5. **Scan for ruins**: use active scan while flying → ruins appear as waypoints → fly to one → enter. Does the discovered-via-scan flow feel better than blind exploration?
6. **Research ladder**: reach radar tier 2 mid-round → verify ruins now identify correctly → reach tier 3 → verify live ship contacts appear and disappear correctly

### Stress / edge cases

7. **Two ships, same ruin type**: both accept a recovery mission for beach ruins at the same time. Do they get separate target ruins?
8. **Ruin despawn during active mission**: accept a kill mission, then don't go. Wait long enough for the ruin to cycle. Does the retarget fire? Does it fail cleanly if exhausted?
9. **Trader embargo**: attack the outpost with a melee weapon → verify turrets engage you → verify your ship is embargoed → verify crew of your ship are also refused service. Try with a thrown item (this is a known gap — may not trigger embargo yet)
10. **Weapons bench stress**: load blueprint, power off the bench or deconstruct it during assembly. Does it clean up gracefully?

---

## What to document after

- Which steps in the loop felt good and which felt like friction
- Were voucher earn rates vs. trader prices balanced?
- How long did the full loop take? (Blueprint find → gun in hand — should be a mid-round payoff, not an end-of-round one)
- Were any crashes or runtimes triggered?
- What was the most surprising / confusing moment for a new player?

Update the individual feature plans with playtest findings and check off the "first playtest" P0 items in [[plans/weapons-bench]] and [[plans/zone-loot-containers]].

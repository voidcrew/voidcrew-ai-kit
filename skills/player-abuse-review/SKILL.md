---
name: player-abuse-review
description: How players break Voidcrew (tg-voidcrew, BYOND/SS13) features, and a review procedure for it. Covers what players can destroy, take apart, rebuild, move, teleport, take over, feed, farm, pad, own, share and place, with code anchors and safe patterns. Use when designing or reviewing any gameplay feature, machine, NPC, room, economy loop, payout or placed structure, and before calling one done.
---

# Player abuse review

Every feature rests on assumptions: the NPC stays in its room, the fixtures it uses exist, the
score describes the room, only the owner presses the buttons, nobody leaves the timer running
overnight. Players have a large toolbox, and each tool makes some assumption false. This skill
lists what they can do in Voidcrew and tg, and gives a procedure for walking a feature through
it.

Code anchors were checked on `feature/outpost-passive-resources` (2026-09-24). Line numbers
drift. If an entry disagrees with the code, trust the code and fix the entry in the kit.

## How to use it

1. Write down what the feature assumes (see "Assumptions to list" below).
2. Walk every category below. For each tool, find out in the code what the feature does when a
   player uses it. Do not guess.
3. Record a decision for each finding (see "Review procedure" at the end).

Read the reference file for a category when the feature touches it. The one-line summaries here
are not enough to review against.

## Assumptions to list

- **Place:** where the feature's mobs and objects are allowed to be, and what "outside" means.
- **Parts:** which fixtures, doors, walls, power and air it needs, and whether it finds them once
  or every time.
- **Control:** who drives each mob (AI only? could a player take it over?), and who may press each
  button.
- **Counts:** which scores or capacities come from counting things in the world.
- **Time:** what runs on timers, what runs only while someone is watching, and what a toggle resets.
- **Money:** every payment in and out, and what a player can do between the check and the payment.
- **Life:** what happens on owner change, abandonment, the host's deletion, admin deletes and
  round end.

## Categories

### Destroy - [`references/destroy-and-modify.md`](references/destroy-and-modify.md)
Explosives, bombs, ship weapons in outpost raids, fire, plasma floods, vacuum, acid, EMP, the
singularity, tesla and bag of holding, gibbing. Player outposts get none of the blast suppression
trader outposts have, and yellow and red outposts can be shelled. Ask what happens when each wall,
door and fixture is gone, and who is blamed or charged when an enemy did it.

### Deconstruct or modify - [`references/destroy-and-modify.md`](references/destroy-and-modify.md)
Hand tools, the RCD, outpost construction drones (which delete airlocks outright), removing,
replacing or adding fixtures, walling things off, welding doors, re-laying a room, cutting power,
flipping light switches, venting air, breaking lights. Ask what the feature does when a part is
removed, replaced with a plain version, duplicated or walled around.

### Metric padding and performance griefing - [`references/metric-gaming.md`](references/metric-gaming.md)
Scores counted from objects can be padded (a hundred lights in a corner) or diluted, and any loop
over tile contents costs what players make it cost (500 decals, junk piles, forty doors on a
patrol path). Ask whether each number measures what the NPC or player actually experiences, and
what the worst case costs per tick.

### Move things and mobs - [`references/move-and-teleport.md`](references/move-and-teleport.md)
Pulling, dragging while stunned, aggressive-grab throws, fireman carries, lockers, crates, body
bags, drop pods, conveyors, space wind, mech clamps, the hangar elevator, and shuttles or ships
landing on things (which gibs mobs and deletes anchored objects). Ask where each mob and object
can end up, and what the feature does when it is there.

### Teleport and relocate - [`references/move-and-teleport.md`](references/move-and-teleport.md)
Bluespace crystals, hand teleporters and portals, quantum pads, launchpads, fultons, jaunters, the
Voidcrew transporter, drop pods, supply beacons, the elevator, cryopods, wormholes. `NOTELEPORT`
stops the unforced ones. The Voidcrew drop pod teleport is forced and ignores it. Ask what happens
if a mob or item is somewhere else a second later, including on another z-level or aboard a ship.

### Take over or transform - [`references/transform-and-feed.md`](references/transform-and-feed.md)
Sentience and transference potions, admin possession, polymorph (wabbajack deletes the mob),
revival (strange reagent, lazarus injector), husking, faction changes. Ask whether each mob could
end up player-controlled, deleted and replaced, or alive again after the feature counted it dead.

### Feed or poison - [`references/transform-and-feed.md`](references/transform-and-feed.md)
Food of any origin, poisoned food, drugs, reagent smoke and foam. Basic mobs have no reagent
holder, so chemicals do nothing to them unless the feature adds it. Ask what the feature accepts
as food or treatment, and from whom (players, monkeys on a manipulator, vendors).

### Economy and timers - [`references/economy-and-lifecycle.md`](references/economy-and-lifecycle.md)
Repeat purchases, refund loops, bonuses farmed by resetting a state, killing for payouts or to get
a fresh replacement, toggles that restart cooldowns, fines dodged by emptying the account,
disconnecting, and AI that sleeps when nobody is on the level. Ask what is profitable if done a
hundred times, and what still happens while nobody is there.

### Ownership and lifecycle - [`references/economy-and-lifecycle.md`](references/economy-and-lifecycle.md)
Transferring or abandoning an outpost, the owner's ship dying, deleting or respawning the host,
round end, admin deletes, hard deletes and dangling refs. Ask what the feature does with its state
and its mobs at each of those moments.

### Multiplayer - [`references/multiplayer-and-spatial.md`](references/multiplayer-and-spatial.md)
Two players racing one UI, stale windows, visitors versus owners (player outposts have no door
access at all), griefers, raiders, and NPCs used as a proxy for PvP in zones that forbid it. Ask
who may use each control, and who pays when a stranger misuses it.

### Spatial - [`references/multiplayer-and-spatial.md`](references/multiplayer-and-spatial.md)
Placing things over or next to other features, docking ports and reserve docks that move to fit
ships, turf reservations, z-level changes, rotation, and what is left on the ground when a
template loads. Ask what may land on, load over or be built on top of the feature.

## Safe patterns

These cover most findings. Each reference file has the specific ones.

- **Check at the moment of use.** State found once at placement (a tile list, a door ref, a
  capacity count) goes stale as soon as players rebuild. Re-derive it on refresh, with a cheap
  change check, or recognise replacements by position.
- **Decide "outside" by containment, not by a cached tile set.** A tile list that leaves out walls
  calls a mob standing in a breach "outside" even when the breach is between two cells.
- **Protect the parts you rely on** with `/datum/element/outpost_property`, and know its gaps: it
  stops tools, damage, fire, acid and EMP, but not emags, multitools, mech clamps, pulling,
  teleporting unanchored things, or a shuttle landing on it.
- **Tie NPCs to their home.** `ban_from_containment()`, a `COMSIG_MOVABLE_TELEPORTING` handler
  (it fires even for forced teleports), a wabbajack block, a non-organic `sentience_type`, and a
  leash check on the feature's own tick for "off my level" or "out of my area".
- **Measure what is experienced.** Sample light on the tiles the NPCs walk; count mess where they
  live; grant per NPC, not per object.
- **Cap per-tick work** by what players can build: shared passability maps, capped counts,
  `CHECK_TICK`, a limit on how many lights an effect drives.
- **Money:** charge before any yield, refund exactly what was paid, make fines a debt rather than
  "whatever the account holds", store "ready at" times instead of restarting countdowns on toggles,
  and pay for work players did (see the traps skill, `design-principles.md`, and the vault's
  Automation audit).
- **Telegraph lethal automation.** A landing pad, a crusher or a shuttle must show its danger
  before it acts, or refuse to act while someone stands in it.
- **Default player property to members only.** For every control, decide owner, members or anyone,
  and say who pays when a visitor misuses it.
- **Decide what happens while nobody is there.** AI sleeps without a client on the level; timers
  on subsystems do not. Choose whether bad outcomes (riots, fines, decay) may progress unwatched.
- **Clean up in every direction.** `Destroy()` clears every list and ref; admin deletes and
  outpost deletion must not be blocked by the feature's own mobs.

## Review procedure

1. **List the assumptions** under the headings above, in the feature's own terms ("prisoners stay
   in the cell block", "the lit score is the share of working lights").
2. **Walk each category.** For each tool listed in the reference, trace the code path the feature
   takes when a player uses it. Note the file and line. If the feature is still a design, review
   the design text the same way and mark the findings as design findings.
3. **Record a finding** for anything that breaks an assumption:
   - the player action;
   - what happens today, verified in code (file:line), or "not built yet";
   - the decision: **intended consequence** (it happens and the game responds in-world),
     **block it** (the action is refused, with a message), or **accept** (harmless, or not worth
     the code);
   - the proposed consequence, consistent with decisions the owner already made;
   - the severity: **exploit** (a player gains money or advantage), **grief** (a player hurts
     another player or their property), **bug** (the feature misbehaves or contradicts its design)
     or **flavour** (odd but harmless);
   - a fix sketch with file anchors.
4. **Prefer a consequence to a block.** A visible, in-world consequence that follows the design
   (an escape, a fine, a riot) usually beats a hidden refusal. Block when the consequence would be
   unfair to someone who did nothing, unreadable, or would break the feature. Accept when the
   outcome is harmless.
5. **Ask, do not decide, when it changes the design.** Anything that sets a new rule for players
   (who pays for a death, whether visitors may enter) goes on the owner's question list.
6. **Prioritise.** Must fix: exploits, grief against other players, and anything that contradicts
   a settled decision. Nice to have: flavour, performance margins, rare admin cases. Each block you
   add needs a test.
7. **Keep the review in private notes**, not in the game repo (see the repository hygiene rules).

### Worked example

The outpost prison review (2026-09-24) found, among others: a breach between two cells counted as
an escape because the cell-block tile list left out walls; drop pods could carry an awake prisoner
through a forced teleport onto a ship; fines were capped at the treasury balance, so withdrawing
the money dodged them; the lit score was a fixture ratio padded by building lights in the office;
the cargo pad gibbed anyone standing on it when the ferry landed; and any visitor could bolt cells,
cut the wing's power and start a riot that fined the owner.

# Balance

## When

At spec time, before the numbers go into code, and again whenever a step's model changes or a
playtest disagrees with the numbers.

The prison ran its balance agents after the trouble step was built. They found that riots chained
in every simulated run, that bolting every prisoner into a cell out-earned caring for them, that
fines could be dodged by emptying the treasury, and that a hunger retune made without a model had
doubled the food bill. Fixing it took a refactor and nine build packages. The simulations
themselves took minutes to run.

## One agent per subsystem

Run them in parallel, read-only. Each knows the others exist ("sibling documents") and marks a
hand-off where its proposal touches another's numbers. They do not need to agree; consolidation
resolves it.

| Subsystem | Owns | Questions |
|---|---|---|
| Economy | price, income, costs, fines, bonuses, where money goes | What does a crew earn elsewhere per hour? What should each effort level earn? What is the payback time? Is any exploit profitable? |
| Chores (micromanagement) | needs, supplies, restocking, clicks | How many actions an hour for a keeper, a crew that visits every 15 minutes, one away for 40? Does batching work? How does neglect look over time? |
| Scoring metrics | any score counted from the world | Does it measure what players and NPCs experience? Can it be padded or diluted? What does it cost to compute? |
| Trouble and pacing | mood, escalation, fights, riots, escapes | How often, by care level? Is every danger announced before it hurts? Can one player handle it? Do events chain? |
| High-risk events | bosses, creatures, experiments | Win rates for one, two and four players with the gear crews actually carry; cheese; bonus farming; griefing |

Split differently when the feature differs; the point is one owner per lever.

## The shape of a review

1. **Summary.** A "today vs proposed" table, and what the proposal does per play style.
2. **Experience goals, in numbers.** Who plays it (a keeper on site, a crew between missions, an
   absent crew) and what each should get: credits per hour, clicks per hour, minutes from neglect
   to the first warning and to real trouble. For example: "one round of 2-3 minutes every 15-30
   minutes covers everything", "a full restock lasts a 30-minute trip".
3. **What the code does today, verified.** A table of rules with file:line.
4. **The simulation.** What it models, its simplifications, the scenarios, results tables quoted
   from the saved output.
5. **Problems found.**
6. **Recommendations** as define tables: name, value, was, why.
7. **What to watch in a playtest**, with the lever for each outcome ("if engaged crews make over
   6,000 cr/h, cut base pay to 10").
8. **Owner questions**, each with a default.

## Anchor money to the rest of the game

Before setting a price or a payout, find what crews earn elsewhere, from code: missions,
contracts, pirate holds, bounties, and what the shops sell. Set targets per effort level as a
share of that. The prison's economy review worked from a yellow-zone crew of four making about
15,000 credits-equivalent an hour, and set:

| Effort | Target |
|---|---|
| Full engagement (a keeper, or a visit every 15 minutes) | about 1.2-1.5x one crew member's share |
| Away, home every 40 minutes | a real return, less than engaged |
| Absent, intake left open | about nothing |
| Neglect while present | negative, capped at one incident: "a lesson, not ruin" |
| Exploits (lock everyone in, stock and leave) | zero or less |
| Payback of the purchase | about two hours engaged |

Older audits go stale. The kit vault's `Economy-audit.md` is a snapshot, and the prison's economy
agent found several of its figures out of date. Re-derive figures from code and cite them. See
also `voidcrew-traps` `design-principles.md` ("Reward follows risk", "Pay for work a player did")
and the vault's `Automation-audit.md` for what players can automate.

## Simulations

- **Python 3, standard library only**, one script per subsystem beside its review. Save the output
  to a text file next to it, and quote numbers only from saved output.
- **Step at the game's own tick** (the prison refreshes every 5 seconds), Monte Carlo with 100-300
  runs per scenario, a fixed seed, a few hours of simulated play.
- **Play styles as policies**, one dict each, covering effort levels and exploit tries:
  - honest: an attentive keeper; rounds every 15 and every 40 minutes; a typical crew with one
    lapse an hour;
  - absent: open it and leave; stock up and leave; present but ignoring every alarm;
  - exploits: lock everything down; toggle a switch to dodge a timer; kill and replace; farm a
    bonus; empty the account before a fine.
- **Parameter sets as dicts** (`CURRENT`, `RECOMMENDED`, `FINAL`), `--set key=value` to try a
  number, and `--sweep` for the sensitivity of the few numbers that matter.
- **Model the engine facts that change outcomes.** NPC AI sleeps with no player on the level while
  subsystem timers keep running. tg merges some decals and not others. A laser gun holds a
  known number of shots.
- **Use the real map** when geometry matters. The conditions agent transcribed the room from the
  `.dmm`, checked the transcription against the file with a flag, and rebuilt tg's static
  lighting for it.
- **Balance fights against the crew that exists**: headcount from real rounds, gear counted from
  the ship maps, weapon numbers from code.
- **State the simplifications** at the top of the script and of the review.

## Metrics must be honest and hard to pad

The prison's first "lit" score was working fixtures divided by all fixtures in the wing. A
hundred lights in a sealed closet raised it. Pulling broken fixtures out of the walls raised it.
Two dark cells read the same as two dead office tubes the prisoners never see. tg breaks a few
bulbs at load, so a fresh wing often started at 90 through no fault of the player. The fix
sampled measured light on the tiles prisoners can stand on, each tile counting in full once it is
bright enough.

The mess score had the same problem: it counted objects anywhere in the area, so it measured tg's
decal-merge rules, and it charged staff for blood tracked through the office while treating a
prisoner.

Rules:

- Measure the experience, where the inhabitants are, not a list of fixtures.
- Weight by kind (a wrapper is not a pool of vomit), cap each tile, and allow a free tolerance
  before the penalty starts: ordinary life leaves traces.
- Fix the denominator when the feature is placed, so walling off part of a room does not move the
  score.
- Saturate: past "good enough", more does nothing.
- Use graded lines, not steps that one object can flip; add hysteresis to stage thresholds.
- Budget the scan (atoms per pass, resumable), because players decide how much junk there is.
- Grant rewards per inhabitant or per activity, never per object.

More in the `player-abuse-review` skill, `references/metric-gaming.md`.

## Consolidation

One read-only agent after every review has landed. Inputs: each review and its simulation, the
abuse review, the decisions log and the main session's defaults. Outputs: `consolidated.md`,
`consolidated_sim.py`, its saved output and a sweep.

- **The model on one page**: the pay formula, what each bad outcome costs, the clocks.
- **Conflicts resolved**, numbered. Each gives both positions, the resolution, the reason and the
  simulation evidence. The owner wins every conflict with a decision. The prison's experiments
  review wanted the boss to heal half on each absorb; the owner had decided it heals in full, so
  the consolidation kept full healing and retuned the fight around it (lower base health, no
  health growth per absorb, a longer absorb that damage interrupts), then checked the new win
  rates in the simulation.
- **One combined simulation** with every model and the final numbers, and a scenario for every play
  style and every exploit.
- **Exploit checks.** The simulation prints each exploit against honest play with OK or FAIL. The
  rule is **no exploit beats honest play**. Two corollaries: leaving the feature alone earns about
  nothing, and neglect costs a bounded amount.
- **Final numbers** as define tables, grouped by the defines file each will live in. Those files
  become package ownership in the build plan.
- **Owner questions**, each with the default the build follows.
- **A playtest watch list**: what to measure, the target, and the lever.
- **Work packages** (see `build-planning.md`).

The prison's final table, for reference: attentive keeper 5,380 cr/h, 15-minute rounds 5,270,
typical crew 4,452, home every 40 minutes 4,331, absent 303, stock and leave 344, lock everyone
in 498, neglect -281.

## Patterns that came out of it

- **Pay on a grade, not a straight line.** Nothing at or below the level an unattended feature
  settles at, full pay at what a reasonable crew holds. A straight line paid half for no effort.
- **One bounded factor for secondary scores.** Pay = base x grade(care) x (0.5 + 0.5 x
  conditions). Multiplying two scores charged neglect twice, and a steep grade on the product
  let a dirty floor cancel most of the pay.
- **Cap the stockpile that prepays attention.** A capped serving hatch ended "stock it and leave".
- **The easy bad answer never costs less than the honest one.** The death fine equals the escape
  fine, so killing a runner is never cheaper than letting it go, and dragging it back is always
  cheapest. A mercy rule (no single blow kills a standing prisoner) made every death a choice, so
  the fine could be flat.
- **A fine the account cannot pay becomes debt**, and the feature takes no new work while in debt.
  Cap the total cost of one incident, and suspend the feature after repeated losses.
- **Clocks that end in a penalty wait for the crew** while nobody is home, so a returning crew
  gets a fair fight. Say which clocks run anyway.
- **A quiet window after a big event** (tension cleared, a few minutes with no new events) stops
  events chaining.
- **Do not punish the correct response.** Stunning a rioter or someone who just hit you must not
  raise tension.
- **Store "ready at" times**, never countdowns that a toggle restarts.
- **Pay for dangerous events in two parts**: a fee when it starts, a bonus when players deal with
  it, and the bonus only if players did most of the damage, so turrets and traps cannot farm it.
- **Telegraph everything.** Each stage of trouble is visible and audible before anything hurts
  (`design-principles.md`, "A hazard must be visible before it hurts").

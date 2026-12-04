---
name: feature-design-pipeline
description: A staged method for taking a Voidcrew (tg-voidcrew, BYOND/SS13) gameplay feature from a rough idea to a balanced, abuse-reviewed design that parallel agents can build, with prompt templates for each stage - owner decisions log, grounded idea agents with different lenses, curation, per-subsystem balance simulations and a consolidation, and a seams-then-packages build plan. Use when designing or planning a new gameplay feature or system, brainstorming enhancements to one, balancing a system, or splitting a big build across parallel agents.
---

# Feature design pipeline

A method for turning a rough feature idea into a design that is balanced, reviewed for player
abuse, and split so that several agents can build it at once. It comes from the outpost prison
(2026-09). In about a day that went from "a prison wing that pays the outpost" to a numbered
decisions log, four build steps, five balance reviews with simulations, a player abuse review,
three idea documents with different lenses, and a nine-package parallel build merged by one
integration agent. This skill keeps what worked, and each stage says what went wrong and how to
avoid it. The prison examples were checked on the `feature/outpost-passive-resources` branch
(2026-09-25); they illustrate the method, and the code names in them may drift.

The full pipeline is heavy. Use the stages a feature needs:

| Situation | Stages |
|---|---|
| A small feature (one machine, one item, a tweak) | 1, 5 |
| A new system with money, NPCs or trouble in it | 1, 4, 5, then build |
| Enhancing a system that already works and has been playtested | 2, 3, 4, 5, 6, 7 |
| A build too big for one agent | 6, 7 |
| Numbers feel wrong after a playtest | 4 again, with what the playtest showed |

Nothing here replaces a human playtest. Every build step still ends with one, and every handoff
says what was compiled, what was tested and what was playtested, separately.

## Where the work lives

Design documents, simulations, briefs and logs are AI working documents. They never go in tracked
files (rules file, "Repository hygiene"). Keep them in a gitignored folder in the checkout (the
game ignores `data/`, so `data/<feature>/` works) and never force-add anything from it.

```
data/<feature>/
  design.md          decisions log, backlog, build order, step specs, verified code anchors
  STATUS.md          the running log of what landed and what was verified
  ideas/             one document per lens, then the curated plan
  balance/           one review + simulation + saved output per subsystem, then the consolidation
  abuse-review.md    player-abuse-review findings
  <step>-brief.md    build briefs for parallel agents
  *.test.dme, run scripts, logs
```

**Precedence.** Every document after the decisions log opens with the owner decisions it holds
to and says which document wins when they disagree: the owner's decisions first, then the
consolidated spec, then the subsystem reviews, then older specs. Builders follow the latest spec
literally and report where it is wrong instead of improvising.

## Stage 1: discovery with the owner

- Keep a numbered, dated **decisions log** at the top of `design.md`, one line per decision, with
  the owner's reason when they gave one. It is law: later documents cite decision numbers and no
  agent reopens one. Only the owner changes a decision, as a new entry that names the old one.
- **Ask only what changes the build**: outputs, who pays and who is paid, who may use it, what
  happens while nobody is there, what failure costs, what must never happen. Give each question a
  default, so "yes" is a full answer. Exact numbers, text and layout are defines and details you
  can decide; the owner changes them after a playtest.
- Hold a **"needs the owner"** list apart from the plan. Anything that would change a settled
  decision or a standing rule stays unbuilt until the owner rules on it.
- Find out what excites the owner and put it at the top of every later brief. For the prison it
  was liveliness: NPCs using real objects and talking to each other.
- Split the build into steps that each end with a playtest. Record playtest feedback as a dated
  revision of that step's spec.

Details and a `design.md` skeleton: [`references/discovery.md`](references/discovery.md).

## Stage 2: grounded creativity

When the core works and has been playtested, run three to five read-only idea agents in parallel,
each with a different **lens**. Lenses that worked: *inhabitant life* (what the NPCs do, remember
and feel), *the wider game loop* (how the feature ties into missions, pirates, money, other
crews and the round's arc) and *interaction and feel* (what using it is like from one moment to
the next). Each agent reads the design, the balance model and the real code, and verifies every
object, proc, signal and hook it plans to use, with file:line at a named commit.

Every idea gets: pitch, what players do, why it is fun, liveliness, balance, abuse risks,
feasibility with code anchors, size, performance and dependencies. Each document ends with a top
N by fun-to-effort, the owner questions it raises, and **grounding findings**: defects and facts
found on the way that hold whatever gets built.

Details: [`references/ideation-and-curation.md`](references/ideation-and-curation.md).

## Stage 3: curation

One agent merges the idea documents. It merges duplicates, gives every idea a disposition (build,
stretch, next, grand, needs the owner, fix on the main branch), refines the kept ideas into specs
with numbers, checks them against the balance model, and chooses a build set by value. Defects the
idea agents found go on a separate **fix on the main branch** list. The owner then picks from the
set; build only what they pick.

Details: [`references/ideation-and-curation.md`](references/ideation-and-curation.md).

## Stage 4: balance

One read-only agent per subsystem: economy, chores (micromanagement), scoring metrics, trouble
and pacing, and high-risk events. Each writes experience goals in numbers, reads what the code
does, and builds a small Python simulation that plays the feature across play styles, including
exploit styles. A consolidation agent then resolves the conflicts between the reviews with one
combined simulation, under one rule: **no exploit beats honest play**.

Metrics must measure what players and NPCs experience, and must be hard to pad. The prison's
"lit" score was the share of working light fixtures in the wing, so a hundred lights built in a
sealed closet made a dark yard read as bright. Measured light on the tiles prisoners walk cannot
be padded that way.

Run balance at spec time, next to the build, not after it. Details, simulation shape and the
patterns that came out: [`references/balance.md`](references/balance.md).

## Stage 5: player abuse review

Use the `player-abuse-review` skill. In this pipeline, run it on the spec as soon as one exists
(design findings), put its must-fix items into the build packages as checklist items, and run it
again on the built code before calling it done. Idea and balance agents use its finding format
for their own exploit tables, and its owner questions join the owner's list with defaults.

## Stage 6: build planning for parallel agents

- **P0 seams**, one agent, serial: split files so each package owns whole files, add every include
  and every new file, stub every cross-package proc and declare every shared var, freeze behaviour,
  commit.
- **Packages**, one agent each in its own git worktree from the P0 commit, with strict file
  ownership, a cross-package API table (procs and vars) and written data contracts for every UI.
- **API guard defines go in `voidcrew/_DEFINES/`**, never at the top of the provider's own file:
  includes are alphabetical, so an earlier file never sees the define.
- **A merge order and one integration lead**, who fixes what only shows up merged (duplicate
  declarations, name drift, cross-package test expectations) and runs the single test pass.

Details: [`references/build-planning.md`](references/build-planning.md).

## Stage 7: execution

- Compile-check while building and write the tests, but run test worlds **once**, at integration.
- Gate test worlds on free RAM with one shared slot script, and watch RAM with a monitor that has
  hysteresis ([`scripts/test-slot.sh`](scripts/test-slot.sh), [`scripts/ram-watch.sh`](scripts/ram-watch.sh)).
- Clean up test-world copies and merged worktrees; unlink junctions first, never delete through them.
- Give every agent its own port range.
- Relay one package's findings to another by message, and log every relay.
- Keep a STATUS log and the private data folder outside tracked files.
- Watch the owner's usage budget and keep the number of agents sensible.

Details: [`references/execution.md`](references/execution.md).

## Failure modes seen, and the fix

| What went wrong | What happened in the prison | Fix |
|---|---|---|
| Scope grew ahead of the build | A cargo dock, trouble, experiments and then extras were started before earlier steps were playtested, leaving several unplaytested layers at once. | One feature at a time, each step ends with a playtest; at most one unplaytested step behind the current one; new ideas go on a list; enhancements go on a separate branch; the owner picks the build set. |
| Balance after the build | Balance agents ran after the trouble step was built. They found riots chaining in every simulated run, locking prisoners in out-earning care, fines dodged by emptying the account, and a retune made without the sim that doubled the food bill. Fixing it took a refactor and nine packages. | Simulate at spec time; numbers in code come from the consolidated sim; every later retune goes through the sim first. |
| Flaky tests | Repeated reruns. One "pre-existing" failure was a real lighting bug; one flaky cascade was a real in-game bug (stray landmarks blocking placement). | Baseline on the pre-change commit in a throwaway worktree; treat a deterministic failure as a bug even if it predates you; make a flaky test report what it saw instead of rerunning it. |
| Merge-time name collisions | Two packages declared the same var (compile error only after merge); a UI package read a var by a name the provider spelled differently; tests written against stubs expected old numbers. | P0 declares every shared var and proc; the API table lists vars; no dynamic `vars[]` or `call()` lookups across packages; the integration lead owns cross-package test fixes. |
| Stale assumptions in briefs | A brief pointed at camera code that did not exist; a landing pad sized for a ferry of the wrong size; income figures from an old audit; a suggested null-check fix for a value that was a type path, not null. | Every brief names its commit and says the code wins; agents report where the brief was wrong; search procs by name, not line; verify suggested fixes with a test. |
| Too many test runs | Agents reran their focused test worlds after every change, one of them fifteen times; a slow night, RAM pressure and a nearly full disk. | Compile only while building; one test pass at integration; the RAM gate; cleanup after each merge wave. |
| Over-explained UIs and text | The bounty spec gave the board a tactics line, pay rows for each capture state, crew-size advice, a "bring cuffs" note and a help banner, and balloons like "downed: pays 60%". Abuse and balance fixes kept adding "tell the player" text. The owner had every new UI and about 40 messages cut by half. | Specs give UIs only what a person in the world would see; rules go in the wiki; players learn from after-the-fact feedback (kit rule "Writing for players: clean, short, in character"). |
| UI and art decided without the owner seeing it | A drone placement view was too small for the room; hand-drawn status icons were rejected on sight. | Mock up or prototype anything visual and show it before building on it; prefer existing sprites. |

## Reference files

- [`references/discovery.md`](references/discovery.md): the decisions log, what to ask, needs-the-owner, backlog, step specs, playtest revisions.
- [`references/ideation-and-curation.md`](references/ideation-and-curation.md): lenses, the idea format, grounding findings, curation dispositions, the build set.
- [`references/balance.md`](references/balance.md): subsystem split, review shape, simulations, honest metrics, consolidation, patterns.
- [`references/build-planning.md`](references/build-planning.md): P0 seams, packages, API table, data contracts, guard defines, merge and integration.
- [`references/execution.md`](references/execution.md): the build-and-test loop, baselines, RAM and disk, ports, relays, STATUS, usage budget.
- [`references/prompt-templates.md`](references/prompt-templates.md): a brief for every stage, from owner questions to the integration lead.
- [`scripts/test-slot.sh`](scripts/test-slot.sh) and [`scripts/ram-watch.sh`](scripts/ram-watch.sh): the shared RAM gate and the RAM monitor.

Related: the `player-abuse-review` skill; the `voidcrew-traps` skill (`references/agent-workflow.md`
for running several agents, `references/testing-and-builds.md` for private test worlds,
`references/design-principles.md` for standing design rules); the kit vault's `Economy-audit.md`
and `Automation-audit.md` (`$env:VOIDCREW_KIT\vault\`).

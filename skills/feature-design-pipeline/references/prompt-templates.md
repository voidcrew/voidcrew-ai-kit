# Prompt templates

Briefs for each stage. Replace everything in `<angle brackets>`. Cut what does not apply. Every
brief starts with the common header. Keep briefs self-contained: the agent has not seen your
conversation, so name every file it needs.

Read-only agents write one document into the gitignored data folder and report back briefly.
Builders work in their own worktree. Ask every agent for a short final report, because the
orchestrator's context is the scarce resource.

## The common header

```text
Feature: <feature>. Worktree <path>, branch <branch>, commit <sha>.
Read first, in this order of precedence: <data>/design.md (the decisions log: every numbered
decision is final; do not reopen one), <consolidated spec or plan>, <other documents>.
The code wins over every document, this brief included. Verify every type, proc, var, signal and
file you rely on at <sha> and cite file:line. Line numbers drift; find procs by name. List
anything this brief got wrong in your report.
Rules: the checkout's AGENTS.md. No AI working documents in tracked files: write only under
<data>/. No AI attribution or session links in commits. Do not push.
What the owner cares about most: <wow factor, e.g. "NPCs that live in the space: routines with
real objects, reactions to people, talking to each other">.
```

## 1. Owner questions (from the main session)

```text
Before I build <feature>, <n> questions. Each has a default; "yes to all" works.

1. <question>? Default: <default>. It matters because <one line>.
2. ...

I'll decide these myself and you can change them after a playtest: <numbers, text, layout>.
Held for you, not planned: <ideas that would change a decision or a standing rule>.
```

## 2. Grounding survey (read-only, before the spec)

```text
<common header>
Task: survey what <feature> can build on. Change nothing in the repo.
Find and verify, with file:line:
- existing systems, types and procs it should reuse (loaders, placement, payments, NPC bases,
  UI tabs, admin panels, tests with a similar shape);
- the precedents for each piece (how an existing purchase charges and refunds; how an existing
  NPC walks and talks);
- traps that apply (read voidcrew-traps for the areas involved, and player-abuse-review);
- what does not exist and would have to be written.
Write <data>/survey.md as a list of technical anchors, grouped by build step.
Report in under 150 words: the five anchors that matter most and anything surprising.
```

## 3. Lens agent (read-only)

```text
<common header>
You are one of <n> creativity agents working in parallel. Your lens: <lens>, meaning <what it
covers>. The others cover <other lenses>; some overlap is fine.
Task: ideas that make <feature> more fun and more alive. They can be as grand as you like, but
each must be grounded in the code as it is. Change nothing in the repo.
Start the document with:
- what exists now in your area, verified in code;
- a design thesis: three to five principles for your lens;
- the owner decisions and standing rules you keep. An idea that needs one changed says so and
  becomes an owner question; never assume the change.
For each idea: pitch; what players do; why it is fun; liveliness (what a watching player sees and
hears); balance (what it moves: money, mood, time, risk; check it against <balance model>);
abuse risks (walk the player-abuse-review categories that apply, with a decision for each);
feasibility (the types, procs, signals and map objects it uses, file:line at <sha>, and what does
not exist yet); size (S about a day of agent work under ~300 lines, M 300-900 plus tests, L a new
mob, AI or system, XL several systems or a new player role); performance (per tick, memory, the
worst case players can force); dependencies.
End with: a performance table for all ideas; owner questions; the top <6> by fun-to-effort, each
with an execution sketch (files, procs, tests, one playtest question); next in line.
Also list grounding findings: defects and facts you found that are true whatever gets built.
Write <data>/ideas/<lens>.md.
Report in under 150 words: your top <6>, the grounding findings, the owner questions.
```

## 4. Curator (read-only)

```text
<common header>
Task: merge <data>/ideas/*.md into one build plan. Your document replaces the idea documents for
building; where it disagrees with them, it wins; where it disagrees with the owner, the owner wins.
Change nothing in the repo.
1. Merge duplicates into one table: idea, sources, disposition (build, stretch, next, grand, needs
   the owner, fix on the main branch).
2. Needs the owner: a table of what each would change and the default until answered (not built).
3. Fix on the main branch: each defect the idea agents found, with a fix sketch, a test and which
   new work depends on it.
4. The build set, chosen by value against the owner's priorities and sized to <time available>,
   with a paragraph on why.
5. For each kept idea: behaviour, numbers and why, economy, liveliness, telegraph, abuse findings
   and decisions, performance, tests.
6. Balance: extend <data>/balance/consolidated_sim.py (import it, subclass the model) with the new
   pieces; show honest play still wins in every column and no extra lifts an exploit near it. Save
   the output.
7. The build plan: a serial seams step, parallel packages with file ownership, a cross-package API
   table listing procs and vars with their stubs, data contracts for every UI and admin payload,
   ports, and a merge order (see the feature-design-pipeline skill, build-planning.md).
8. Owner questions, each with the default the build follows; a next and grand list.
Write <data>/ideas/<plan>.md (sims in <data>/ideas/<plan>-sim/).
Report in under 200 words: the build set, the main-branch fixes, the owner questions.
```

## 5. Subsystem balance agent (read-only)

```text
<common header>
You are one of <n> balance agents working in parallel, one per subsystem. Yours: <subsystem>,
which owns <levers>. Siblings: <other subsystems and their files>. Where your proposal touches a
sibling's numbers, mark it as a hand-off; do not wait for agreement.
Task: balance <subsystem> for player experience. Change nothing in the repo.
1. Experience goals in numbers for each kind of player: <a keeper on site, a crew visiting every
   15 minutes, a crew away 40 minutes, an absent crew>. For money, anchor to what crews earn
   elsewhere, from code (missions, contracts, pirate holds, bounties, shop prices), and treat old
   audits as stale until checked.
2. What the code does today: a table of rules with file:line.
3. A simulation, <data>/balance/<subsystem>_sim.py: Python 3 standard library only, the game's own
   tick, Monte Carlo with 100-300 runs per scenario and a fixed seed. Play styles as policies:
   attentive, periodic rounds (15 and 40 minutes), typical with lapses, absent, stock up and
   leave, present but neglecting, and exploit tries (<lock everything down, toggle to dodge a
   timer, kill and replace, farm the bonus, empty the account before a fine>). Parameter sets
   CURRENT and RECOMMENDED; --set key=value; --sweep. Model the engine facts that change outcomes
   (NPC AI sleeps with no player on the level; timers do not). State simplifications at the top.
   Save the output beside it and quote numbers only from it.
4. For any score counted from the world: does it measure what the inhabitants experience, can it
   be padded (a hundred lights in a closet) or diluted, and what does it cost per pass?
5. Problems found.
6. Recommendations as define tables: name, value, was, why.
7. A playtest watch list with the lever for each outcome.
8. Owner questions, each with a default.
Write <data>/balance/<subsystem>.md.
Report in under 150 words: the headline problems, the recommended numbers, the conflicts you
expect with siblings.
```

## 6. Consolidation agent (read-only)

```text
<common header>
Task: consolidate <data>/balance/{<files>}.md, <data>/abuse-review.md, the decisions log and the
main session's defaults in <data>/STATUS.md into one spec to build from. Where you disagree with a
review, you win; where anything disagrees with the owner, the owner wins. Change nothing in the repo.
1. The model on one page: formulas, what each bad outcome costs, which clocks run when nobody is home.
2. Conflicts resolved, numbered: both positions, the resolution, why, and the simulation evidence.
3. One combined simulation, <data>/balance/consolidated_sim.py, merging every model with the final
   numbers and a scenario for every play style and every exploit. It prints an exploit check for
   each exploit against honest play, OK or FAIL. The rule: no exploit beats honest play; leaving
   the feature alone earns about nothing; neglect costs a bounded amount. Save the output and a
   --sweep of the numbers that matter.
4. Final numbers as define tables grouped by the defines file each will live in.
5. Owner questions, each with the default the build follows.
6. A playtest watch list: what to measure, the target, the lever.
7. Work packages: a serial P0 seams step (file splits, every include, every stub with today's
   behaviour, every shared var declared, a frozen tick skeleton, per-package test files), then
   parallel packages with strict file ownership, a cross-package API table (procs and vars), data
   contracts for every UI, ports per package and a merge order.
Write <data>/balance/consolidated.md.
Report in under 200 words: the pay formula, the table of play styles, the owner questions.
```

## 7. Player abuse review (read-only)

```text
<common header>
Task: review <feature> with the player-abuse-review skill. Snapshot: <sha> plus <what is built,
what is spec only>. Review built code against the code and specs as design findings. Change
nothing in the repo.
Hold to these owner decisions: <list>.
Write <data>/abuse-review.md: the assumptions, findings by category (player action; what happens
today with file:line or "not built"; decision: consequence, block or accept; severity; fix sketch),
a prioritised must-fix and nice-to-have list, and owner questions, each with a proposed default.
Report in under 150 words: the must-fix items and the owner questions.
```

## 8. P0 seams agent (builder, serial)

```text
<common header>
Task: the P0 seams step in <data>/<plan>.md section <n>, in <main worktree>. A pure refactor plus
stubs: after it the game behaves exactly as before and every existing test passes unchanged.
- Split files so each package owns whole files; move code verbatim.
- Turn <the shared tick> into the fixed skeleton in the plan.
- Split the defines into one file per owner under voidcrew/_DEFINES/, values unchanged, and add
  every new define at its final value.
- Create every new file in the plan with a header naming its owner, and add every include to
  tgstation.dme (alphabetical within its block) and code/modules/unit_tests/_unit_tests.dm.
- Add every stub in the API table with today's behaviour, and declare every shared var.
- Split the tests into per-package files; move shared helpers into one frozen file.
Verify: a real compile, 0 errors 0 warnings; the moved tests on this build and on <pre-P0 sha>
(a throwaway worktree), same results. Use ports <range>, the RAM gate at <TEST_SLOT_DIR>, and
wrapper .dme files under <data>/.
Commit locally with a plain message.
Report in under 150 words: the commit sha, the test comparison, anything in the plan you could not
do as written.
```

## 9. Package builder

```text
<common header>
You are package <Pn>, <name>, one of <n> packages built in parallel. Worktree <path>, branch
<branch>, created from the P0 commit <sha>. Run tools/build/build.bat once for the tgui bundles.
Owns (edit nothing else): <file list>. Never edit tgstation.dme or _unit_tests.dm; P0 added every
include and every file.
Checklist: <data>/<plan>.md section <n>, every item; "(should)" items if time allows.
API: you provide <procs>; you call <procs> through the API table only, never by vars[] or call().
Tests: in <your test file>. Pin other packages' inputs (<examples: hunger, mood, scores,
crew_home_override>) instead of relying on their rules, so they pass against the stubs here and
after the merge. Drive <the tick> directly with processing stopped; never require an AI walk.
Unit tests cannot see voidcrew defines: use literals with the define named in a comment.
Build loop: compile only (real compile, 0/0) and dreamchecker on your files<; tgui build and
leaked-render check for .tsx>. Write the tests but do not run test worlds; the integration lead
runs them once. <Exception, if any.>
Before calling it done, walk your part through the player-abuse-review skill and list findings
and decisions.
Ports <range>; RAM gate at <TEST_SLOT_DIR> if you run a world at all.
Commit locally with plain messages.
Report in under 200 words: the commit sha; what you verified and how; INTEGRATION TODO (tests of
other packages that will expect different numbers, names you assumed in other packages, anything
the lead must do after merging); owner questions.
```

## 10. Integration lead

```text
<common header>
Task: integrate packages <list> into <branch> in <main worktree>, in this order: <order>. Their
handoffs: <INTEGRATION TODO lists, pasted>.
- Merge one at a time; compile after each merge.
- Fix what only shows up merged: duplicate declarations, name drift between readers and
  providers, tests written against stubs or old numbers, every INTEGRATION TODO. Commit each fix
  separately with a plain message.
- Then the single test pass: every package's tests, the regression set <list>, create_and_destroy,
  and the UI smoke tests. Split it across a few worlds through the RAM gate at <TEST_SLOT_DIR>,
  ports <range>. Compare failures with <baseline results>; a failure that also happens on the
  baseline is pre-existing, but list it.
- A final real compile of tgstation.dmb (0/0) as the playtest build; tgui bundles newer than every
  .tsx.
- Append the result to <data>/STATUS.md: merges, fix commits, pass counts, pre-existing failures
  with evidence, what was not verified, "not playtested".
- Remove the merged worktrees; unlink junctions first.
Report in under 200 words: head sha, pass counts, fixes made, open problems.
```

## 11. Relay message (orchestrator to a running agent)

```text
From <sender package>, for your work on <package>: <the fact, with file:line or proc name>.
What it changes for you: <one line>. No reply needed unless it conflicts with your plan.
```

## 12. Handoff summary to the owner

```text
<Feature>: <one line on where it stands>.
Landed: <commits, one line each>.
Verified: compile <result>; tests <pass counts, known pre-existing failures>. Not playtested.
Playtest build: <path or how to get it>. Try: <three things worth checking first>.
Defaults I took (change any): <list>.
Questions only you can answer: <list, each with the default in use>.
Next: <what runs next, or what is waiting on you>.
```

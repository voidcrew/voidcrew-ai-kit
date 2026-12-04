# Execution practice

How the orchestrating session and its agents work while the packages are built. The basics of
running several agents (one worktree each, shared shells, git traps, resuming workers) are in
`voidcrew-traps` `references/agent-workflow.md`; private test worlds are in
`references/testing-and-builds.md`. This file adds what a large parallel build needs.

## Build fast, test once

- **While building, compile only.** A real compile with 0 errors and 0 warnings (not a skipped one:
  see the rules file), dreamchecker on the files you touched, and the tgui build and leaked-render
  check when a `.tsx` changed. Write the tests as you go, but do not run them.
- **Run the test worlds once, at integration.** On the prison's first night the agents reran their
  focused test worlds after every change, one of them fifteen times. The owner then ruled: don't
  run tests so constantly, make development faster, tests can come after. The extras packages
  were then briefed to build on compile checks alone, with one integration pass for everything.
- **Exceptions.** P0 runs the moved tests once against a baseline, because it must prove nothing
  changed. A package whose risk is runtime behaviour a compile cannot show may run its own tests
  once at the end.

## Baselines and flaky tests

- Before calling a failure pre-existing, run the same test list on the commit before the change,
  in a throwaway worktree (`git worktree add --detach <path> <sha>`). The same failure in both
  builds is pre-existing. Record it in STATUS with the evidence.
- A deterministic "pre-existing" failure is still a bug worth a line on the fix list. The prison's
  riot-lights test failed identically before and after a refactor; a later package found a real
  lighting bug behind it.
- A flake can be a real bug. Placement tests failed now and then with "ground not clear". A debug
  census found stray job-start landmarks from hulls deleted in transit landing on outpost levels,
  which also blocked real players' placements.
- Do not rerun a flake hoping it passes. Make the test report what it saw (the blocking tile and
  what stood on it), so the next failure diagnoses itself.

## Worktrees and wrappers

- One worktree per package, created from the P0 commit. A fresh worktree needs one full
  `tools/build/build.bat` for the tgui bundles.
- Keep test builds out of the repo root with wrapper `.dme` files in the gitignored data folder:
  ```
  // data/<feature>/_mytests.test.dme
  #define FILE_DIR ../..
  #include "..\..\tgstation.dme"
  TEST_FOCUS(/datum/unit_test/my_feature)
  ```
  Compile it with `dm.exe -DCBT -DCIBUILDING` and run it in a private test world
  (`testing-and-builds.md`). Give every wrapper a unique name.
- Copy the run scripts into each worktree's own data folder; the folder is gitignored, so a new
  worktree does not have them.

## Memory: a shared gate and a monitor

A private test world uses about 1.4 GB. Nine packages each starting worlds will run a machine out
of memory.

**The gate.** [`../scripts/test-slot.sh`](../scripts/test-slot.sh). Every agent acquires a slot
before it starts a world and releases it when the world exits. It refuses when all slots are
taken or free RAM is under a threshold, and the agent waits a minute and retries. Every agent on
the machine must use the same lock folder, so put the absolute path in every brief:

```
export TEST_SLOT_DIR=<one absolute folder, the same in every worktree>
gate="$VOIDCREW_KIT/skills/feature-design-pipeline/scripts/test-slot.sh"
slot=$(bash "$gate" acquire p3-trouble) || echo "no slot: wait and retry"
# ... start the world, wait for it to exit ...
bash "$gate" release "$slot"
```

**The monitor.** [`../scripts/ram-watch.sh`](../scripts/ram-watch.sh) logs free RAM and the number
of Dream Daemon processes to a CSV every 20 seconds and prints a line only when the state changes
between ok, low and critical. Run it in the background under the harness's monitor so each change
arrives as a notification. It has hysteresis: a worse state is reported at once, a better one only
when free RAM is a margin above the threshold it fell through, so a machine sitting at the line
does not flap. On "low", launch nothing new. On "critical", stop your own worlds by PID.

Ask the owner before closing any of their applications to free memory.

## Disk and the junction rule

Run folders and test builds pile up. One night left about 29 GB of them and the disk 98% full.
Clean up after each merge wave:

- A run folder holds junctions into the source tree. Remove the junctions first, as links only:
  `cmd //c rmdir "<junction>"` from Git Bash (no `/s`), or `[System.IO.Directory]::Delete("<junction>")`
  in PowerShell. Then delete the copied files and the folder.
- Never `rm -rf`, `Remove-Item -Recurse` or `rmdir /s` a run folder or a worktree that still has
  junctions in it: that deletes the real source through the link. One of the prison's worktrees
  held 42 junctions pointing back into itself.
- Run `git status` in the source tree afterwards to confirm nothing was lost.
- Delete stale test `.dmb` and `.rsc` files, and remove merged worktrees (`git worktree remove`, or
  delete the folder after unlinking its junctions and run `git worktree prune`).

## Ports and processes

Give each agent a port range in the plan (ten ports per package worked: P1 5910-5919, P2
5920-5929, and so on). The unit test runner kills whatever holds its port. Every agent records the
PID of each world it starts and stops only those.

## Relaying between agents

The orchestrator is the only link between packages. When one agent learns something another
needs, send it to that agent by message (the harness's message tool, with the agent's id) and
record the relay in STATUS. Relays from the prison:

- the patrol-AI agent to the trouble agent: prisoners have no melee damage of their own; staff
  airlocks must be breakable; end the prisoner's activity before swapping its AI controller;
- the economy package to the trouble and containment packages: which of their tests will expect
  different numbers after the merge;
- the UI package to both experiment builders: put the API guard defines in `_DEFINES`.

Keep every agent's id in STATUS, so a worker stopped by a usage limit can be resumed with its
context instead of started again.

## The STATUS log

One append-only file per feature tree, in the gitignored data folder. Never write to another
session's STATUS. Each entry:

- the time and what landed (commit sha, branch);
- what was verified and how: compile result, which tests, pass counts, baseline comparison;
- what was not verified, always including whether a human has playtested it;
- open items, loop items for later, pre-existing failures with evidence;
- owner questions and the default taken for each.

Also keep: worktree paths, branches, ports, agent ids, the merge order and the RAM gate's path.
Before a long unattended stretch, write the plan into STATUS so a resumed session can continue.
The morning handoff is the latest STATUS entry, a short chat summary with the owner questions,
and a fresh playtest build.

## The owner's usage budget

Every agent spends the owner's plan usage. Keep the count sensible:

- read-only design agents (lenses, balance subsystems): three to five at once;
- builders: one per disjoint package, fewer if the RAM gate keeps them waiting;
- one orchestrator that writes briefs, relays, reviews diffs and merges, instead of re-reading
  every file itself;
- resume an agent that has the context rather than starting a new one;
- stop anything that spends usage without new information: repeated test reruns, re-reading large
  files, simulations with far more runs than the answer needs.

If the harness shows usage, check it before launching a wave of agents, and tell the owner what a
wave will cost when it is large.

## Honesty in handoffs

Say what was compiled, what was tested and what was playtested, separately, in every handoff and
every STATUS entry. "Not playtested" stays in the entry until a human has played it.

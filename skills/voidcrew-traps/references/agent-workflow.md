# Running AI agents on this repo

Practices for Claude Code, Codex, Kimi or any other agent working in a Voidcrew checkout, especially several at once. The rules file covers the basics (one worktree per agent, no `git checkout --` undo, no bare stash); this file holds the detail and the recovery steps.

## Worktrees and shared state

### Another session in the same worktree can commit or switch branches under you
Git state belongs to the worktree, not the session. A second agent in the same directory can commit your staged edits under its own message and then check out another branch, and your next `git status` just says "clean". Before a long edit-then-commit sequence, check whether anything else is working in that directory. If `git status` is unexpectedly clean or on the wrong branch, look at `git reflog` before redoing anything; the commits are usually there under the other session. Give each agent its own worktree (`git worktree add <path> -b <branch> origin/master`).
Where: n/a (git behaviour).

### Check what a tool-created worktree is based on
Harness features that create an isolated worktree for a sub-agent base it on whatever the tool picks, usually the default branch as the local repository knows it. A stale local `master`, or a fork remote that is not `origin`, gives the agent months-old code, and its report and diff will not match the real tree. Start every worktree agent's brief with "fetch, then rebase onto the current mainline before reading any code", and check afterwards with `git merge-base <mainline> <agent-branch>`. If an agent finished on a stale base, send it back to rebase, re-verify and recompile instead of resolving its conflicts yourself; it knows its own intent.
Where: n/a (git behaviour).

### Some harnesses share one working directory between shell tools
In Claude Code, the Bash and PowerShell tools share a single persistent working directory, so a `cd` in one silently changes relative paths in the other. A later relative-path command then fails or, worse, half-works (a `Start-Process` launching from the wrong folder). Use absolute paths everywhere, never `cd` in a shared shell, and give `Start-Process` an explicit `-WorkingDirectory`.
Where: n/a (harness behaviour).

### Assume every file is already dirty
A checkout that people work in usually has uncommitted changes, and a truncated status summary at session start will not show them all. `git checkout -- <file>` or `git restore` to drop your one scratch line also drops everyone else's work in that file. Undo your own edit by removing exactly the text you added. If a revert is unavoidable, save `git diff <file>` somewhere first. A common loss is uncommitted `#include` lines: the tests or features in those files silently stop existing and the compile stays clean. To find them, compare the files on disk against the include list:
```
ls code/modules/unit_tests/*.dm | sed 's|.*/||' | sort > files.txt
grep -o '#include "[^"]*\.dm"' code/modules/unit_tests/_unit_tests.dm | sed 's|#include "||; s|"||; s|.*/||' | sort > inc.txt
comm -23 files.txt inc.txt    # on disk but not built
```
Where: `code/modules/unit_tests/_unit_tests.dm`, `tgstation.dme`.

### `git stash push --include-untracked` can fail halfway and gut the tree
It can create the stash, revert every tracked file, then exit non-zero because it could not remove some untracked paths. In a `&&` chain nothing after it runs, so it looks as if nothing happened. `git stash pop` then refuses because the untracked files still exist. Do not re-run pop. Restore the tracked half from the stash commit, then prove it matches:
```
git checkout stash@{0} -- .
git reset
git diff stash@{0} --stat     # must be empty
```
The stash stack is also shared by every worktree of the repo, so another session can pop your entry. For a baseline compile, use a throwaway worktree (`git worktree add --detach <path> HEAD`) instead of stashing. On Windows, `git worktree remove` can fail with "Invalid argument"; delete the folder and run `git worktree prune`, but only for a plain worktree, never a directory containing junctions.
Where: n/a (git behaviour).

### Never edit a shell script while it is running
Bash reads a script incrementally from the open file. Editing it on disk makes the running instance resume at a byte offset that now points into different text, and it executes garbage, typically on its exit or error path. Long-running drivers (soak harnesses, test runners) are the most exposed. Before editing anything under `tools/**/*.sh`, check that no instance is running; when briefing agents, tell them which scripts are live.
Where: `tools/run_unit_tests_local.sh`, `tools/instance_census/*.sh`.

### Git Bash cannot see native Windows process IDs
`kill -0 <pid>` in Git Bash only sees processes started from MSYS. A process launched natively (PowerShell `Start-Process`, detached executables) looks dead immediately, so a `while kill -0 $PID` monitor exits at once. Check with `tasklist //FI "PID eq <pid>" | grep -q <pid>` (double slash so MSYS leaves the flag alone). Python block-buffers stdout redirected to a file, so an empty log plus "exited" usually means "still running, nothing flushed". Judge completion by the artifacts' modification times.
Where: n/a (Windows shell behaviour).

### Removing junctions from Git Bash: a failed step can go unnoticed
`cmd //c "rmdir \"$path\""` fails with "The filename, directory name, or volume label syntax is incorrect" and removes nothing; `cmd //c rmdir "$path"` works and leaves the target intact. Don't rely on `set -e` to stop before the delete either: a script run through the agent Bash tool carries on after a failed command (`set -e; false; echo x` prints `x`). A guard has to exit by itself: `[ "$left" = 0 ] || exit 1`. A worktree's `tgui/node_modules` holds 8 junctions after a tgui build, each pointing into that same worktree's `tgui/packages`; test-world junctions point at real source trees, so a miss there can delete someone else's files.
Where: n/a (Windows shell behaviour).

### Give every scratch build and test world a unique name, port and PID
Agents following the same recipe collide: two compiles of the same copied `.dme` lock each other's `.rsc`, one agent's cleanup deletes the other's file, and killing Dream Daemon by process name stops another agent's world. Use a session-specific name for copied `.dme` files (ending in `_check.dme`, which is gitignored), a port you checked is free, and kill only the PID you started. See `testing-and-builds.md`.
Where: `.gitignore`.

### Rebasing a branch with merges drops changes made by hand in those merges
`git rebase --rebase-merges` re-runs each merge. If a merge's conflicted files have the same two inputs as before, reuse the original merge's version of the file (`git show <orig-merge>:<path>`). Changes made by hand inside an original merge in files that did not conflict are lost silently. A balance-branch merge had removed a duplicate `var` declaration, and the rebase put it back. Merges also kept `tgstation.dme` includes that a later merge had deliberately dropped. After any rebase, compare the result with `git merge-tree --write-tree <new base> <old tip>`. Every difference apart from conflict resolutions is a lost change. Keep the old tip on a backup branch until the comparison is clean.
Where: n/a (git behaviour).

## Delegating to sub-agents

### Keep the orchestrator for integration, and give workers tight briefs
On a large, multi-part build, the main session's context is the scarce resource. Let it write self-contained briefs (the relevant plan section, verified file paths so the worker does not re-explore, a scope and an explicit don't-touch list), review the diffs, run compiles, and make the edits that everyone would otherwise fight over: `tgstation.dme`, `_unit_tests.dm` includes, and small changes to shared modules. Split parallel work by code area. Run work that writes the same binary file in sequence, never in parallel: several agents writing one `.dmi` sheet will clobber each other. For follow-up passes, resume the same worker with its context instead of starting a fresh one.
Where: n/a.

### Keep copies of the game tree out of the folder the editor has open
Workers that need a private copy of the game (a pinned fixture, a world run directory, a scratch build) must put it outside the checkout a developer has open in their editor, not under its ignored `data/` folder. Editor language servers do not all follow `.gitignore`: with dozens of game copies under `data/`, the Biome language server (the checkout's `biome.json` includes `**`) scanned every one and grew past 6 GB, and the file watcher and Python indexer followed. Give workers a scratch root beside the checkout, have them delete their copies when they finish, and keep only reports, logs and small receipts under `data/`.
Where: `biome.json` (`files.includes`), a private `.vscode/settings.json` (`files.watcherExclude`, `search.exclude`, `python.analysis.exclude`).

### Treat a worker's "verified against the codebase" as roughly nine-tenths true
Workers reliably get symbol names right, because the compiler checks them. The misses cluster in the semantic layer the compiler cannot see: which signal fires on which path, argument shapes, activation paths, units. Review generated DM against `reviewing-generated-dm.md`, and grep signal argument lists and activation paths yourself.
Where: `reviewing-generated-dm.md`.

### For a stubborn bug, run parallel investigators with a shared fact table
When a bug has several interacting causes, fixing one at a time looks like "nothing worked" each round. Give each investigator one subsystem, and keep a shared table of verified facts and a list of disproven theories that every lane reads and updates. Lanes kill each other's wrong theories faster than serial debugging. Mark every entry with how it was verified, and re-open a "disproven" theory if its evidence was an inference rather than a measurement.
Where: n/a.

### A worker killed by a usage limit can be resumed
When a sub-agent stops on a usage or session limit, its transcript survives. Send it a message to continue its original brief rather than starting a new agent. A wait-and-resume monitor dies with the session that owns it, so an overnight resume needs that session left running.
Where: n/a (harness behaviour).

## Codex and Kimi CLIs as workers or reviewers

### Run Codex and Kimi non-interactively, with a tight brief and captured output
Both CLIs run against the current directory, or pass it explicitly. Give them the same kind of tight brief as any worker (scope, "correctness only" for reviews, output format) and capture the output to a file.
- Codex: `codex exec -C <worktree> -o <result-file> "<prompt>"`. `-s read-only` suits review passes; `codex exec review` runs a built-in code review of the repository.
- Kimi: `kimi -p "<prompt>"` runs one prompt and prints the reply; `--output-format stream-json` gives machine-readable output. Check `kimi --help` for which permission flags combine with `-p` in your version.
Run long jobs in the background and keep working.
Where: n/a (external tools; check `--help`, flags change between versions).

### Resume a CLI session instead of starting it cold
Every `codex exec` and `kimi -p` run records a session, so a later follow-up can keep that CLI's own context instead of starting cold.
- Codex: `codex exec resume <SESSION_ID> "<follow-up>"`, or `codex exec resume --last "<follow-up>"` for the most recent session in this directory (`--all` drops the directory filter).
- Kimi: `-S <id>` resumes a given session and `-c` continues the most recent one for the current directory; add `-p "<follow-up>"` to stay non-interactive.
Session ids live in each CLI's home folder (`~/.codex/`, `~/.kimi-code/`); use the "most recent" forms when you did not capture the id.
Where: n/a (external tools).

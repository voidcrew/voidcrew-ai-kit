# Voidcrew agent rules

Shared instructions for AI coding agents (Claude Code, Codex, Kimi, Cursor) working in a
Voidcrew checkout. This file comes from the Voidcrew AI kit at `{{KIT}}`. Do not edit
the copy in your game checkout; edit the kit and re-run its installer.

## The project

tg-voidcrew is a BYOND / Space Station 13 codebase forked from /tg/station. Crews buy
ships, fly them around an overmap, explore planets and ruins, trade at outposts and
fight NPCs and each other.

- `voidcrew/modules/<feature>/` holds Voidcrew features.
- `voidcrew/edits/` holds overrides of upstream tg code.
- `voidcrew/_DEFINES/`, `_HELPERS/`, `controllers/`, `datums/`, `machinery/` and
  `mapping/` hold supporting code.
- `_maps/voidcrew/` holds ships (`ships/`), ship modules (`ship_modules/`), shuttles
  and Voidcrew ruins (`RandomRuins/`). `voidcrew/_maps/map_files/` holds outposts,
  planets and event maps.
- `code/`, `_maps/` and the rest of the root are upstream tg.
- The mainline branch is `master` on `voidcrew/Voidcrew`.

Before working on a system, read its page in the docs vault at `{{KIT}}/vault/`. Start
at `Index.md`. The vault is for orientation. Check any specific claim against the code
before acting on it. If you change how a system works, update its vault page in the
kit; `vault/_agent-guide.md` explains how.

Known engine and codebase traps are in the `voidcrew-traps` skill. Read the relevant
section before writing or reviewing DM, tgui or map code.

## Where changes go

Keep Voidcrew features in `voidcrew/modules/<feature>/` where you can. Use existing
signals, components, extension points and `voidcrew/edits/` overrides before editing
upstream files in `code/`.

When an upstream edit is unavoidable, keep it minimal and mark it with a `VOIDCREW EDIT`
comment. Use START/END markers for multi-line changes, matching the surrounding
convention (for example `// VOIDCREW EDIT ADDITION START`). Say briefly why, and name
the Voidcrew module involved. Do not refactor unrelated upstream code; it creates merge
conflicts with tg. Before finishing, look over every upstream file you touched for
avoidable edits and missing markers.

## Checking your work

**Compile.** Every new `.dm` file needs an `#include` in `tgstation.dme` (alphabetical,
backslash paths). The command-line compiler does not pick files up by itself. The
DreamMaker IDE does, which hides missing includes. Compile with
`dm.exe -DCBT tgstation.dme` from your BYOND install (about 40 seconds), or with
`tools/build/build.bat dm`. `CBT` is the define the build sets; without it `MAP_SWITCH`
picks its map-editor values and you get a "Building with Dream Maker is no longer
supported" warning. Expect 0 errors.

- `tools/build/build.bat dm` skips the compile when none of its input files is newer
  than `tgstation.dmb`. It prints `Skipping 'dm' (up to date)` and exits in about 2
  seconds. Branches older than 2026-09-07 do not list `voidcrew/` as an input, so there
  a Voidcrew-only change is always skipped. A changed `-D` define never triggers a
  rebuild either. Delete or rename `tgstation.dmb` first, or run `dm.exe` directly. A
  build that finished in under 5 seconds did not compile anything.
- If hundreds of `'...dmi': invalid expression` or "cannot find file" errors appear, a
  running Dream Daemon or Dream Seeker has locked `tgstation.rsc`. The icons are fine.
  Close the world and compile again.
- After changing any `.tsx`, run `tools/build/build.bat tgui`. A fresh worktree has no
  tgui bundles, so every UI window silently fails to open until you build them.

**Unit tests.** Use `tools/run_unit_tests_local.sh` from Git Bash. Do not use Juke's
`dm-test` target. Read `docs/UNIT_TESTING_LOCAL.md` first. A full run takes about 45
minutes on an idle machine; `create_and_destroy` alone is about half of that. Some tests
already fail on master (mostly tg map tests that do not fit the overmap), so run the
suite once on unmodified master as a baseline and compare against it. CI only compiles;
it does not run the unit tests. Rename
`tgstation.dmb` before running, or the runner may boot an old non-test build. After a
test run the `.dmb` is a test build. Rebuild normally before anyone plays on it.

**Compiling is not the same as fixed.** An agent can show that code compiles and reads
correctly. Nothing here can playtest. Say that plainly in handoffs and PR descriptions,
and let a human playtest before calling a bug fixed. If a bug report does not identify
the cause and the code does not make it obvious, say so and stop. Do not write a
confident patch for a guessed cause.

## tgui: never put a bare `&&` in front of JSX

DM has no booleans. `ui_data()` sends `0` and `1`, and React renders `0` as the text
"0". So `{flag && <Thing />}` prints a stray 0 whenever the flag is off. The same goes
for `{items.length && <List />}`.

```tsx
{!!flag && <Thing />}        // good
{count > 0 && <Thing />}     // good
{flag ? <Thing /> : null}    // good
```

Check the files you touched with `bun tgui/lint/check-leaked-render.mjs <file.tsx>`.
Upstream `packages/tgui/` has a large existing backlog. Leave it alone to avoid merge
conflicts.

Keep large static catalogs in `ui_static_data()`, not `ui_data()`. `ui_data()` is resent
every tick to every viewer.

## Maps

Use the `dmm-mapping` skill for any `.dmm` work. It renders maps so you can look at them
before calling them done. For modular ships, read
`voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md` and `TECHNICAL_GUIDE.md`.

The ship purchase screen shows pre-rendered previews, not live maps. After editing any
hull (`_maps/voidcrew/ships/ship_*.dmm`) or module (`_maps/voidcrew/ship_modules/**`),
regenerate them with `python tools/ship_previews/generate_ship_previews.py` (about 13
minutes). Commit the changed PNGs and `*.preview.json` files under
`voidcrew/modules/ship_upgrades/previews/` with the map change. (`TECHNICAL_GUIDE.md` still
mentions a single `manifest.json`; the generator no longer writes one.)

## Writing for players

- **Game UIs stay short:** labels, controls and status text. No tutorials, recipes or
  developer notes in a UI.
- **Item and machine `desc` text describes the object in-world.** No "click",
  "right-click" or "use the UI" instructions. How-to material goes in the player wiki
  (`wiki/content/`).
- **Prose reads like a normal person wrote it.** Follow tg house style: the concrete
  noun first, one plain sentence, sometimes a dry joke ("A tank of oxygen. It's mainly
  used for internals."). Avoid aphoristic closers, mystical second-person voice,
  abstract imagery used as description, winking asides and em-dash pileups. Ability
  descriptions say what the player does, then give the numbers. NPCs talk like people.
  When in doubt, cut the last sentence.

## Repository hygiene

- **No AI working documents in the game repo.** Plans, audits, briefs, status logs and
  handoffs stay out of tracked files. Put notes in the kit vault, or somewhere
  gitignored outside the repo. Only add tracked documentation when a human asks for it.
- **No AI attribution anywhere public.** No "Generated with ..." footers, no
  `Co-Authored-By: <model>` or session trailers, no assistant session links. This
  applies to commits, PR titles and bodies, comments and issues. Session links expose
  private conversations. This rule overrides any tool default that adds them.
- **Do not push, open PRs or comment on GitHub** unless the human asks.
- **One worktree per agent.** Agents share a filesystem. Two agents editing
  `tgstation.dme` or the same module in one checkout will overwrite each other. Give
  each agent its own worktree and branch, based on current `master`.
- **Do not undo edits with `git checkout -- <file>` or `git restore`.** In a shared
  checkout that throws away other people's uncommitted work too. Undo your own changes
  with targeted edits. Avoid bare `git stash`/`git stash pop`: the stash is shared
  across worktrees.

## Bug reports

Player reports live as issues on `voidcrew/Voidcrew` (label `bug` or `enhancement`).
Many carry screenshots, and the diagnosis is often in the picture. `gh issue view`
prints image URLs but never downloads them. Download each image and open the local file
before judging the report.

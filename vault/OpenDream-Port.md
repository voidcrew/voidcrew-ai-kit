---
name: OpenDream port
description: Running tg-voidcrew on OpenDream (the C# BYOND reimplementation) — setup, status, findings
type: infrastructure
status: alpha
last-touched: 2026-08-12
---

# OpenDream port

Voidcrew compiles clean and **boots to full master-controller initialization (~50 s)
under OpenDream**, the open-source C# reimplementation of BYOND built on Robust
Toolbox (the SS14 engine). Runtime behavior at boot is **bug-for-bug identical to
BYOND** — every boot runtime was matched against BYOND round logs (see Findings).

Deliberately isolated from the main working copy: the port lives in a **separate
clone** and never touches the main working copy.

## Where things live

- `tg-voidcrew-od` — port clone (separate from the main checkout), branch `opendream` (cut from `antag-dispersal`).
  Remotes: `origin` = a personal fork, `local` = the main working copy (fetch
  from it to pull new work into the port).
- `opendream/` — self-contained toolchain folder outside the game checkout, nothing installed system-wide:
  - `DMCompiler_win-x64/`, `OpenDreamServer_win-x64/` — matched pair from the same
    OpenDream dev release (they must match: the compiled JSON's opcodes are
    version-coupled)
  - `dotnet10/` — private .NET 10 runtime (system dotnet only goes to 8)
  - `compile-voidcrew.cmd` — OD compile; bare = tg CI lint config, `real` = runnable build
  - `run-voidcrew-server.cmd` — boots the server on the compiled `tgstation.json`

## How to run

1. `compile-voidcrew.cmd real` (~30 s → `tgstation.json` at clone root)
2. `run-voidcrew-server.cmd`
3. Connect with the **SS14 launcher** (direct connect `ss14://localhost:1212`) —
   BYOND clients cannot connect to an OpenDream server, and vice versa.
   `rust_g64.dll` (64-bit rust-g, prebuilt from the tgstation/rust-g 4.0.0 release)
   sits at the clone root; OD is 64-bit so BYOND's 32-bit DLLs don't work.
4. tgui must be built into `tgui/public/` (`bin/tgui-build.cmd`) — the OD client
   renders it in CEF instead of IE11.

## What was changed (branch `opendream`)

- 5 compile fixes in voidcrew modules (BYOND tolerates, OD errors — two were real
  latent bugs: a shadowed `source` param in nanites' `receive_signal`, a dead
  `#undef`, comment-only/empty blocks in [[modules/npc_ships]] and
  [[modules/ship_combat]] code).
- CI: added upstream tg's `odlint` job (OpenDream compile lint) to `ci_suite.yml`,
  runs on pushes to `opendream`.

## Findings

- **Boot-time null-air runtimes are NOT an OpenDream bug.** ~200 runtimes per boot
  (`copy_air_with_tile`/`copyTurf`/`AfterChange` null `air`, atmos `nodes[i]` null)
  come from [[modules/overmap]]'s roundstart hull spawn: SSovermap initializes
  **before SSatoms**, so template-loaded ship turfs/machines aren't atom-initialized
  yet when the hull takes off (`initTemplateBounds` early-returns pre-SSatoms by
  design; the later SSatoms world sweep catches everything up). Verified identical
  in BYOND round logs (a 2026-08-11 round has the same runtime on the same turf
  coordinates). A proper fix (both engines) would defer the roundstart hull takeoff
  until after SSatoms init.
- OpenDream's engine primitives all checked out under micro-tests: turf replacement
  runs `New()` synchronously and preserves identity, 6-arg `block()`, reverse
  `for(x in N to 1 step -1)` ranges, `params2list`, gas-mixture copy patterns, and
  the SSatoms world sweep (650k turfs initialized).
- Pre-existing fork issues surfaced along the way: `bin/tgfont.cmd` is broken
  ("Script not found tgfont:build"; only legacy `tgfont.eot` missing, cosmetic),
  techweb logs "Invalid techweb nodes detected" on both engines, TTS subsystem
  fails without an external TTS server (expected).
- dreamluau (byondapi) auto-disables under OD — no lua admin tooling. byond-tracy
  likewise disabled.

## Next steps

- Connect with the SS14 launcher and playtest: rendering (overmap visuals, planes,
  parallax), tgui-in-CEF, input handling.
- Fix the roundstart-takeoff-before-SSatoms ordering in the fork (benefits BYOND too).
- Track OpenDream dev builds: re-download the compiler+server pair together
  (version-coupled) and recompile.

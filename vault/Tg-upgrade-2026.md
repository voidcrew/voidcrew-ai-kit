---
name: Tg-upgrade-2026
description: Campaign doc — merging upstream tgstation/master (2026-08) into voidcrew after ~12 months of drift
type: initiative
status: wip
last-touched: 2026-08-01
---

> [!note] Snapshot
> Campaign doc for the upstream merge. None of this work is on master yet: master still pins BYOND 516.1659 and rust_g 4.0.0 (`dependencies.sh`). There is no 64-bit Dream Daemon, so the "64-bit DD" options below are not available; plan around the 32-bit memory ceiling.

# tg upstream upgrade (2026-08)

## What / where

- Goal: bring voidcrew from its 2025-08-09 tg base to current tgstation/master.
- Branch `tg-upgrade` (in its own worktree), based on `antag-dispersal` @ `fc7056df30c`. The main repo checkout is untouched by this campaign.
- Upstream: remote `upstream`, merging commit `bd0b35712bc` (2026-08-01). Merge-base `47bffc15dbbb` (2025-08-09).
- Bookkeeping (changed-file and conflict inventories, per-bucket resolution notes, an upstream delta briefing) was kept in local untracked files on the upgrade worktree. It is not in the repo or this vault.

## Scale (measured 2026-08-01)

- Upstream: **6,415 commits / 7,905 files** changed since fork point. Fork carries 392 commits / 2,033 files (only 397 outside `voidcrew/` + voidcrew map dirs — discipline held).
- Both-modified overlap: **134 files → 78 git conflicts** (43 content, 34 fork-deleted `.github`/`.vscode` files upstream kept editing, 1 upstream-deleted file we'd modified).
- BYOND: 516.1659 → **516.1685** — minor build bump only, NO major-version migration (relief). Locally installed: 516.1667.
- rust_g **4.0.0 → 6.2.0** (committed `rust_g.dll` must be replaced + DM-side define/call updates); bun 1.2.16→1.3.5; SpacemanDMM suite-1.10→1.11; hypnagogic v4→v5; Node dropped from deps entirely.

## Strategy (locked 2026-08-01)

Single hybrid mega-merge — not incremental month-by-month merges, not a re-fork onto fresh upstream:

- `git merge upstream/master` once on `tg-upgrade`; rerere enabled.
- Outside `voidcrew/`: upstream wins, except the inventoried direct edits, which get re-applied **semantically** onto upstream's new structure (never blind ours/theirs picking).
- `voidcrew/` stays ours; its breakage surfaces at compile/runtime, not merge time.
- Rationale: preserves history and future upstream mergeability; the conflict list doubles as the definitive direct-edit registry. The compile campaign dominates total cost under any strategy, so strategy choice = git bookkeeping choice; this one keeps both worlds.

## Phase plan

- **0. Setup/assessment — DONE 2026-08-01.** Numbers above; `tgstation.dme` auto-merged cleanly (all 632 voidcrew includes intact).
- **1. Conflict resolution — DONE 2026-08-01, merge committed as `0f29faa7f60`.** All 78 conflicts resolved semantically (worked in buckets, shared files last; rerere recorded everything). Extras caught along the way: orphan `shuttlepanel.dm` removed with its VOID EDIT ported live into `adminshuttle.dm`; voidcrew_tgui loader test-file exclusion; 4 stray upstream workflows pruned; two fork edits correctly DROPPED as upstream-obsoleted (tether guard would have broken upstream's new behavior). Follow-up work discovered during resolution went into the local phase-2 worklist.
- **2. Compile campaign — DONE 2026-08-01, `bdd694619c4`: 0 errors** (827 → 583 → 54 → 0 across waves 0-2; 3 stock warnings = baseline). Biggest single item: upstream replaced planning-subtree AI with **behavior trees** — npc_ships fleet AI + lich + hoarfrost re-authored as 11 `.bt.json` trees (toolchain taught: `tools/build_bt.py` globs `voidcrew/` + resolves fork defines; `build.ts` globs widened), vestige bosses ported DM-side via `behavior_nodes`. Other majors: atmos `moles[]` port, surgery onto `/datum/surgery_operation`, `remote_materials` datum port (+RPD harddel fix), intents HUD onto `add_screen_object()`, parallax-rock port, polar-bear basic-mob port (killed the 85% blank-spawn bug), rental-locker `item_interaction` shadowing fix.
- **3. tgui toolchain — DONE 2026-08-01, `1132207ab2a`.** bun.lock regenerated with the voidcrew workspace; loader's test-file exclusion inlined as literal regexes (a shared const silently falls back to match-everything — that pulled `bun:test` into the bundle); all five entrypoints compile; leaked-render clean.
- **4. Map migration — DONE 2026-08-01, `05a1fbb1464` (+bulk in `bdd694619c4`).** 48 UpdatePaths scripts over 474 fork dmms (141 changed, format-preserving, byte-verified); 10 script-missed dead paths fixed; merge casualties resolved (AI upload→law-rack boards; borg upload/illusion/purge deleted — no successors; nullrods/carbine/nodiagonal to surviving family). 59 pre-existing dead paths documented as fork debt in the local map notes. Previews re-baked (`418b503d143`, 55 PNGs).
- **5. edits/ re-derivation audit — DONE 2026-08-01, `e6578e5fac5`.** 37 override files audited; 4 compile-clean regressions fixed — headline: `load_character` slot shadowing was silently loading slot 1 for everyone and persisting it. SSticker + ship-spawn pipeline verified byte-identical. 3 dead never-in-dme files + 5 review items noted in the local audit notes.
- **6. Boot & runtime — DONE 2026-08-01, `6d2c3f4010b`: 33,184 runtimes → 964; suite effectively green.** Root cause: upstream moved to dependency-graph init and SSovermap never declared `atoms` — roundstart hulls docked with uninitialized atoms. Fixed + hooks made init-safe; ALSO killed a pre-existing silent bug (ship interior air vanishing on copyTurf). Full battery (needs `-DRUNNING_LOCAL_TESTS`, now in the runner): **~384 PASS / 8 FAIL** — 5 known station-shape/TTS environmental, 2 new upstream missing_icons audits (fork icon gaps, cosmetic), 1 cargo_dep (no cargo dept on an overmap world). Better than the 369/380 pre-merge baseline; corgi-harddel + space-dragon fails gone. ⚠️ Single-world full battery dies at the 32-bit DD address cliff (~2.6 GB) near the end — next step is partitioned local runs or 64-bit DD for testing.
- **7. Toolchain — rust_g 6.2.0 dll committed (`1943861cdb6`); bt compiler + build.ts + defines-scan patched for fork trees.** Remaining: install BYOND 516.1685 (1667 works for dev), decide 64-bit DD question, update build docs.
- **8. Land.** Playtest pass (flags in the local phase-2 worklist), refresh-merge from `antag-dispersal` (NOTE: resolve char-setup conflicts toward the 08-01 deletion rule — no store/custom slots), then merge/replace per user's call.

## Briefing highlights (upstream delta briefing, 2026-08-01)

- **Atmos is the epicenter, not shuttles.** #96448: `gas_mixture.gases[path][MOLES]` → `.moles[path]`, `MOLES` define deleted — 10 hard compile breaks across the gas economy (gas_harvest, shuttle_heater, shop_buyback, deliver objectives, ship_damage). Shuttles/docking: byte-identical tree, only `canRecall()` → `past_restriction_point()` — the overmap fear was wrong.
- **Silent (compiles-clean) breakage:** ① `voidcrew/datums/weather.dm` declares `/datum/weather/ash_storm` + `rain_storm` — upstream reparented both to `/datum/weather/particle/*`, so the fork declarations become orphan stub types (snow/sand were NOT moved); ② `Hear()` lost its leading `message` arg (#93020) — `comms.dm:216` calls with old arity, every param shifts by one; ③ `process_atmos()` now RECEIVES `seconds_per_tick` — fork overrides assume it doesn't.
- **Wide-but-mechanical:** subsystem `flags` → `ss_flags` (#95439), 8 fork subsystems, upstream CI-tested; `attackby` → `item_interaction` campaign (~11 PRs) intersects 34 fork files.
- **Maps:** 48 new UpdatePaths scripts, 38 hit fork content (pod floors → plastitanium alone = 1,400 occurrences; one script converts `/obj/structure/spawner/lavaland` → a `/mob` — not mechanically safe).
- **Biggest uninspected risk:** `code/__DEFINES/traits/declarations.dm` +245 lines (trait renames fail silently); `client.parallax_layers` deleted (#95382). The briefing carries an 18-item NOT-INSPECTED list — treat as phase-2 checklist, not exhaustive truth.
- rust_g 4→6.2 nearly all-additive (dll swap + defines refresh; fork uses no changed calls). Upstream inconsistency: `tgui/package.json` pins bun 1.2.16 while dependencies.sh says 1.3.5 — don't "fix" blindly.
- **shuttlepanel.dm surprise:** the fork's file was a never-in-dme orphan (its VOID EDIT was dead on live too); removed it and PORTED the edit into upstream's `adminshuttle.dm` — this *activates* admin Delete-Shuttle-on-voidcrew-ship going through `destroy_ship(TRUE)` for the first time. Flag for playtest.

## DB schema renumber (decided 2026-08-01)

Both sides used 5.33: fork = ship-economy tables (Nov 2025), upstream = manifest ckey fix (Sept 2025), and upstream added 5.34 (pda_themes_progress). Resolution: **fork's ship-economy change becomes 5.35**; `DB_MINOR_VERSION 35`; changelog carries upstream 5.33 + 5.34 then fork 5.35. ⚠️ Any live fork database that recorded (5,33) must apply upstream's real 5.33 + 5.34 migrations and hand-update `schema_revision` to (5,35).

## Working rules

- Never `git add -A` on the upgrade worktree (it holds untracked bookkeeping and DMI work folders).
- Do not abort the in-progress merge; it is the phase-1 work product until committed.
- Parallel workers edit file contents only; all git staging and committing happens in one place.
- One compile at a time (the `.rsc` file locks).

## Related

- [[modules/overmap]] — biggest consumer of upstream shuttle/docking APIs; expected breakage epicenter for phase 2.
- [[edits/subsystem]] — the pre-merge warning that SSticker/SSweather full-proc rewrites were "high merge-conflict risk on next /tg/ pull" was exactly right; weather was the biggest real conflict cluster.
- [[core/mapping]] — SSmapping reservation rewrite (assoc `unused_turfs`) kept over upstream's version.

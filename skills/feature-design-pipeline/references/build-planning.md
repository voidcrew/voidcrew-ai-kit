# Build planning for parallel agents

## The shape

1. **P0 seams.** One agent, serial, in the feature's main worktree. A pure refactor plus stubs: the
   game behaves exactly as before. Commit.
2. **Packages P1 to Pn.** One agent each, each in its own git worktree branched from the P0 commit,
   each owning a fixed list of files. They run in parallel and never wait on each other, because P0
   made every cross-package proc exist.
3. **Merge and integration.** One lead merges the packages in a set order, fixes what only shows
   up merged, runs the single test pass and makes a playtest build.

The prison used this for its balance rework (P0 plus nine packages) and planned its extras the
same way (X0 plus five). All nine packages merged without a textual conflict. The problems that
remained were semantic, and the integration lead fixed them in a few small commits.

Split packages by code area, and keep one owner for each shared asset: one map owner (the map and
its preview), one UI owner (the `.tsx` files and the admin panel), one dialogue owner (the strings
file). Never let two agents write the same binary file, such as a `.dmi`.

## P0: seams

Checklist for the P0 agent:

- **Split files** so each package owns whole files. Move code verbatim.
- **Freeze the shared tick.** If the feature has one `tick()` or `process()` that every subsystem
  hooks into, turn it into a fixed skeleton that calls one proc per package in a set order. No
  package may reorder it.
- **Split the defines** into one file per owner under `voidcrew/_DEFINES/`, existing values
  unchanged, and add every new define at its final value from the balance consolidation.
- **Create every new file** a package will need, with a header comment naming its owner, and add
  every include: `tgstation.dme` (alphabetical within its block; the rules file wins over any brief
  that says otherwise) and `code/modules/unit_tests/_unit_tests.dm`. Packages never touch either
  file.
- **Stub every cross-package proc** with today's behaviour, and **declare every shared var**. Two
  packages that each declare the same var get a duplicate-definition error that only appears at
  merge: the prison's economy and trouble packages both declared `incident_open`.
- **Split the tests** into one file per package. Move shared test helpers into one file and freeze
  it; packages add helpers only in their own test file.
- **Verify**: a real compile with 0 errors and 0 warnings, and every moved test passing unchanged,
  compared against the same tests on the pre-P0 commit. This is the one test run P0 needs.
- **Commit** locally, then create the package worktrees from that commit.

## Packages

Each package brief (template 9 in `prompt-templates.md`) gives:

- **Owns**: the exact file list. The agent edits nothing else.
- **Checklist**: the package's section of the consolidated spec, item by item, with "(should)"
  marking the optional ones.
- **API**: what it provides and what it calls, from the table below.
- **Tests that pin their inputs.** A package's tests set other packages' outputs directly (hunger,
  mood, a condition score, an override var such as `crew_home_override`) instead of relying on those
  packages' rules, so they pass against the stubs in the worktree and after the merge. Drive the
  feature's tick directly with processing stopped. Never require an AI walk in a test; give every
  behaviour a proc a test can call with the mob already in place.
- **Ports, wrapper names and where to write** (`execution.md`).
- **Handoff**: commit sha, what was compiled and tested, and a list of INTEGRATION TODO items:
  cross-package test expectations that will change, names it assumed in another package, anything
  the lead must do after the merge.

## The cross-package API table

List every proc and every var that crosses a package boundary.

| Proc or var | Provider | Returns / does | P0 stub | Called by |
|---|---|---|---|---|
| `/datum/outpost_prison/proc/charge_fine(amount, reason, incident = FALSE)` | P1 economy | charges, debt for the shortfall, incident cap; returns the amount charged | today's code | P3 trouble, the experiments step |
| `/datum/outpost_prison/proc/crew_home()` | P3 trouble | TRUE while a wing member is on the level | TRUE | P7 admin, the experiments step |
| `var/crew_home_override` | P3 trouble (declared in P0) | null, or TRUE/FALSE to force `crew_home()` | null | set by tests and P7 admin |

Rules:

- Callers call through the table. No dynamic lookups across packages (`vars["name"]`, `hascall()`,
  `call()`): a misspelled name compiles and quietly returns null. The prison's admin panel read
  `floor_size` through `vars[]` while the provider had named it `mess_floor_size`. With P0 stubs a
  static call works in every worktree, and a wrong name fails the package's own compile.
- A var has one declaring package (P0 when it is shared), one or more writers and one or more
  readers, all listed.

## Data contracts

Write every UI's contract before the packages start: the `ui_data()` keys with types and which
may be null, the actions and their parameters, who may use each action, and the owner rules that
bind the UI (for the prison: "the console never shows per-prisoner needs"). Admin payloads and
admin actions get the same treatment. The DM package builds the data; the UI package renders
every key with a fallback, so it works against stubs and old data. A happy-dom smoke test of the
interface against a sample payload catches key drift without a game world.

Every player UI contract follows the owner's rule "Writing for players: clean, short, in
character" (kit `rules/AGENTS.md`): only what a person in the world would see on that screen, no
key whose job is to explain a rule (pay by outcome, tactics, hints, crew-size advice, help text,
pay previews). Cut such keys from the spec before the packages start. The same goes for every
message, examine line and NPC bark in the spec; a review finding is never fixed by adding text
that tells the player how something works.

## API guard defines go in `_DEFINES`

Sometimes a package must build against another package's API that P0 did not stub, for example
when a later step is split among agents. The consumer stubs the provider's procs inside
`#ifndef PROVIDER_API ... #endif`, and the provider defines `PROVIDER_API`. That define must live
in a `voidcrew/_DEFINES/` file, never at the top of the provider's own module file.

Why: the preprocessor reads files in include order, and module files are included alphabetically.
In the prison, `outpost_prison_changeling.dm` is included before `outpost_prison_experiments.dm`,
so a define at the top of the experiments file is invisible to the changeling file. Its stubs
then compile next to the real procs, and DM chains duplicate procs silently instead of reporting
them (`voidcrew-traps` `dm-language.md`), so which body runs depends on file names. `_DEFINES`
files are included before every module.

## Merge order and the integration lead

- File sets are disjoint, so textual merges are clean. The order decides which problems appear
  first. Merge the packages others depend on first. The prison's order was containment,
  conditions, needs, trouble, economy, cargo, dialogue, map, UI.
- The **integration lead** is one agent in the feature's main worktree. It merges, compiles after
  each merge, and fixes what only shows up merged:
  - duplicate declarations;
  - name drift between a reader and a provider;
  - tests written against stubs or old numbers (the economy tests expected the old mess curve; a
    purchase test expected the old price);
  - the INTEGRATION TODO lists from every handoff.
- Then it runs the single test pass: every package's tests, the feature's regression set, a
  `create_and_destroy` run for hard deletes, and the UI smoke tests. It makes a playtest build and
  records the results in STATUS.
- A package that lands late merges after the others, and only what it touches is rerun.
- Afterwards, remove the merged worktrees (see the junction rule in `execution.md`).

## Enhancements get their own branch

Build curated extras in a separate worktree and branch cut from the latest integrated commit of
the feature branch. Fixes the extras depend on land on the feature branch first ("fix on the main
branch" in `ideation-and-curation.md`), then the extras branch is cut from that commit, then its
own seams step and packages follow the same pattern.

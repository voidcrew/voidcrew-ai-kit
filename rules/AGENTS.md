# Voidcrew agent rules

Shared instructions for AI coding agents (Claude Code, Codex, Kimi, Cursor) working in a
Voidcrew checkout. This file comes from the Voidcrew AI kit at `{{KIT}}`. Do not edit
the copy in your game checkout; edit the kit and re-run its installer.

## The project

tg-voidcrew is a BYOND / Space Station 13 codebase forked from /tg/station. Crews buy
ships, fly them around an overmap, explore planets and ruins, trade at outposts and
fight NPCs and each other.

Rounds are planned to last 6 hours. Pace money, research and gear against that: say
where a crew should be at 1, 2, 4 and 6 hours. Don't blame long live rounds for a balance
problem, and don't suggest shorter rounds as the fix. Balance against the players who know
the game and powergame, not the median crew: they set the pace everyone else fights. The goal
is progression that makes sense, not more grind; don't raise costs or cut payouts just to slow
players down. Players who only play in the green zone must still be able to get every kind of
resource (every ore, for example); higher zones give more of it and better odds, not exclusive
access. Crew reputation gates what crews buy, research and get offered; exploration and looting
may bypass it on purpose, so a gated item found in the field is not a hole. The character setup
menu sells nothing: stock tg loadout, with no shop, credits or custom spawn slots. Measure with the
`round_metric` table (vault `modules/metrics.md`) where you can.

No gameplay shortcuts on people. Human NPCs and players go through the same tg systems for
damage, bleeding, crit, death, medical, revival, cuffing, stuns and stamina. Don't add fake states, forced
damage, health top-ups, status-effect stand-ins for real wounds, special heals ("cuffed means
stabilised") or "counts as downed at X% health" rules. If a tg system doesn't work for an NPC, fix
it so it does, or report it. A performance-only exception (like dormant NPCs pausing Life() with no
player nearby) must be documented where it's built.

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
  seconds. A changed `-D` define never triggers a rebuild either. Delete or rename `tgstation.dmb` first, or run `dm.exe` directly. A
  build that finished in under 5 seconds did not compile anything.
- Check first that no Dream Daemon from this checkout is running (its `tgstation.rsc` is locked; the
  build then fails with ~175 icon errors). If you renamed `tgstation.dmb` aside, put it back when the
  build fails: `mv tgstation.dmb tgstation.dmb.bak; build.bat dm; [ -f tgstation.dmb ] && rm -f
  tgstation.dmb.bak || mv tgstation.dmb.bak tgstation.dmb`. Deleting the backup unconditionally removes
  the build a running playtest server needs on its next reboot.
- If hundreds of `'...dmi': invalid expression` or "cannot find file" errors appear, a
  running Dream Daemon or Dream Seeker has locked `tgstation.rsc`. The icons are fine.
  Close the world and compile again.
- After changing any `.tsx`, run `tools/build/build.bat tgui`.
- **A new worktree or checkout needs one full build.** It has no tgui bundles, so every UI
  window silently fails to open, and a `dm.exe` or `build.bat dm` compile never makes them.
  Run a plain `tools/build/build.bat` (every target, tgui included) in each new worktree before
  handing it over for testing, and check that `tgui/public/*.bundle.js` exists. Quick `dm`
  compiles are fine after that.

**Unit tests.** Use `tools/run_unit_tests_local.sh` from Git Bash. Do not use Juke's
`dm-test` target. Read `docs/UNIT_TESTING_LOCAL.md` first. A full run takes hours and
won't fit the runner's default window: the `voidcrew_checkpoints/*` ship tests take 20
minutes or more each, and `every_ship/every_variant` runs longer than that. Run them in
their own world with a long third argument, and read `data/logs/ci/runtime.log`, because
`data/unit_tests.json` is only written if the suite finishes. Some tests
already fail on master (mostly tg map tests that do not fit the overmap), so run the
suite once on unmodified master as a baseline and compare against it. CI only compiles;
it does not run the unit tests. Rename
`tgstation.dmb` before running, or the runner may boot an old non-test build. After a
test run the `.dmb` is a test build. Rebuild normally before anyone plays on it.

**Escape player text.** Chat renders `to_chat` HTML through raw `innerHTML`, and `browse()` windows run script
with the viewer's topic access, so player text must be escaped before it reaches either. ui_act `params`,
`href_list` and raw `input()` arrive unescaped; `tgui_input_text` escapes unless `encode = FALSE`. Escape where
the text comes in (`reject_bad_text`, `sanitize`, `html_encode`, `stripped_input`), not at every place it shows.
`python -m tools.ci.check_xss --base master` reports the lines your branch adds that pass player text to chat,
`browse()`, announcements, admin messages or a stored name/desc/memo, and raw HTML sinks in tgui; CI fails a pull
request on them. A line that is safe for a reason the check can't see takes an `// xss-safe: <reason>` comment.

**Gear ratings.** Every piece of gear has a tier in `tools/gear_catalog/ratings/`. `python -m tools.ci.check_gear_ratings` fails a pull
request when gear with a buy, print or craft route has no rating, sits below the reputation its tier needs, or is priced outside its
band. When you add gear or change its stats, use the `gear-rating` skill. Don't ask the owner to review ratings.

**Player abuse review.** Before calling a gameplay feature, machine, NPC, room, payout or placed
structure done, walk it through the `player-abuse-review` skill and record what players can break.

**Look at visual changes.** Render any sprite, overlay, transform, pixel offset, outfit or map change and
look at the image before calling it done; compiling and tests say nothing about how it looks. For sprites,
composite the DMI states with PIL (a DMI keeps its state list in the PNG's "Description" text chunk). For maps,
use the `dmm-mapping` skill. Put the before and after in the handoff, and show every visible change in the PR description with images or GIFs. A full-size box overlay once shipped
covering a whole droid because nobody looked.

**Every UI text has a bound.** Each label, value, name, memo and list in a UI gets a fixed space, and the code
decides what happens when the text is longer than that space: cut it with a mark, wrap it to a set number of lines,
or page it. Nothing may run into a neighbour or past its box. Player-made text (ship names, memos, character
names), long catalog names and big numbers are the usual overflows. Before calling a UI done, render it at the
smallest and largest window it supports with the longest real strings and the biggest lists you can make, look at
every screen, and fix any text that touches or crosses another element or a frame line. The lobby terminal's bill
once shipped with its parts total running into the next column because only short test data was rendered.

Animations need more than a composite. A PIL paste of dumped poses misses tweens, filters, fades and layering,
and once shipped gore GIFs that looked nothing like the game. Record motion from a real client and compare it frame
by frame with the approved draft. Check occlusion in all four facings: anything that passes behind a body (a far arm
or blade behind the user's torso, a blade entering a victim, a held victim) must draw behind it. Never put an effect
on a top layer unless it really is in front of everything.

An effect aimed at a body part must land on the part that is actually hit, in every facing. A wire, blade or spray
aimed at a limb ends on the limb that comes off (left and right swap on screen when the victim turns), and never draws
across a limb it isn't touching. Take the end point from the part's on-screen position for the victim's current
direction, not a fixed left/right offset. Record every limb in every facing and check that the effect ends where the
limb drops.

Build animations in three gates, and don't skip ahead:
1. **Storyboard.** One still sheet per move: 4-6 key poses in all four facings on real game sprites, with the draw
   order labelled, plus a short timing table. The owner marks it up and approves it before any game code is written.
2. **Blocking.** Build only the approved key poses in game, with real layering and positions but no blood, sparks or
   smoke. Record one short clip in all four facings and check it against the storyboard: occlusion, attachment points
   (effects start at the hand holding the weapon, not the head or body centre), and nothing drifting after the move.
3. **Full build.** Add effects, blood and timing polish only after a clean blocking clip. A separate reviewer checks
   the recording before the owner sees it, and later reviews look only at what changed.

"Only what changed" covers a diff on one branch, not a merge. When a merge brings two animation systems together, or
shared reaction code changes (wind-ups, flinches, limb-loss reactions), re-record every move either side touches from
the merged build and compare it frame-synced with its last approved recording. A garrote approved on its own branch
shipped leaning backwards with the wire off the hand because the merge was only compiled.

Measure, don't eyeball. For every recorded move with a wire, blade or beam, check both ends in every frame in all
four facings against the tracked bodies: more than 1 px off a visible hand or target, or a body scale or tilt the
storyboard doesn't call for, is a failure.

Trim every recording to the action: from about 1 s before the first visible change to about 2 s after it settles.
Keep real speed inside that window. Cut the GIF, frame folder and review sheets to it, and look at or review only
the trimmed frames. Untrimmed landing GIFs once ran 14-96 MB of mostly dead time. A storyboard's timing table gives each body movement a direction and a
pixel amount ("garroter: 3 px toward the victim"), so a recording can be checked against it.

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

Don't add an `/area` just to have one. A room or pocket gets its own area only if it needs
its own APC.

The ship purchase screen shows pre-rendered previews, not live maps. After editing any
hull (`_maps/voidcrew/ships/ship_*.dmm`) or module (`_maps/voidcrew/ship_modules/**`),
regenerate them with `python tools/ship_previews/generate_ship_previews.py` (about 13
minutes). Commit the changed PNGs and `*.preview.json` files under
`voidcrew/modules/ship_upgrades/previews/` with the map change. (`TECHNICAL_GUIDE.md` still
mentions a single `manifest.json`; the generator no longer writes one.)

## Voidworks compatibility

Mappers edit ships, planets and ruins with the Voidworks editor, which reads and writes
game code directly. `tools/voidworks/compatibility.json` declares which version of that
contract the game provides, and Voidworks warns mappers when it does not match.

If your change breaks something Voidworks reads or writes, increase `voidworks_api` by one
in the same PR and say so in the PR description, so a matching Voidworks can be released.
That covers renaming, removing or changing the format of:

- variables and datums the Ship Workshop edits (hull templates, `/datum/ship_upgrade_module`,
  `/datum/ship_theme`, crew and job variables, `/obj/modular_map_root/ship_upgrade`)
- files under `voidcrew/mapping/ship_projects/`
- `tools/ship_previews/generate_ship_previews.py` and the preview metadata it writes
- planet and ruin definitions the Planet and Ruin Workshops edit

Adding something Voidworks does not use yet needs no bump. If unsure, bump it and say why.
`tools/voidworks/README.md` has the details.

In the Voidworks repository, the matching number is `API` in `internal/gamecompat/gamecompat.go`.
Raise it to the game's number in the release that supports the change, and never above it:
a higher editor number makes every current checkout look out of date.

## Ship saves

Ship saves (`voidcrew/modules/ship_saves/`, built on
`voidcrew/modules/player_outposts/outpost_checkpoint_*.dm`) save every machine and
structure on a hull except `GLOB.outpost_checkpoint_excluded`, then empty the loaded copy
in `clear_stock()`. Items, reagents, gas and materials are removed generically, and
`/datum/unit_test/voidcrew_checkpoints/every_ship` checks them. Supplies kept in variables
are not caught: counters (tank dispenser tanks, generator fuel sheets), internal ammo or
charge, things created outside `contents`, and stock made lazily on first use. Whenever you
add or change a machine or structure that can appear on a ship, check it for this, and
either zero it in `clear_stock()` or add it to the exclusion list. Anything that should
never be rebuilt (bombs, supermatter) goes on the exclusion list. Fixtures in
`GLOB.ship_save_stocked_fixtures` keep what they spawn with, so a fixture on that list
must never spawn weapons, armor or anything else that shouldn't be free on every load.

A save's price is by what's aboard. A new weapon, lab or cargo machine that can sit on a
ship belongs in `GLOB.ship_save_priced_machines`, or it saves for free and at default tier. A machine on
that list keeps its stock parts through a save, so anything else it holds still has to be scrubbed.

## Writing for players: clean, short, in character

Owner rule, and the owner is tired of over-explained text. It covers every player UI (tgui
windows, radial menus, printed paper) and everything else players read: item and machine
`desc`, examine text, balloon alerts, chat messages, announcements and NPC lines. Admin panels
are exempt. It applies from the first spec: don't design explanation text into a feature, and
cut it when you review one.

- **Show what a person in the world would see or say.** A name, a picture, a price, a place, a
  clock, a few buttons. A machine's label, a clerk's receipt, a guard's shout. Not the game's
  rules.
- **Never explain the mechanics.** No pay by outcome, multipliers, formulas, odds, percentages,
  thresholds, countdowns to a hidden rule, AI behaviour, tactics, counters or "how to" notes.
  Players work those out by playing. The rules go in the player wiki (`wiki/content/`).
- **No help text.** No tutorial boxes, info banners, legends, control hints or tooltips that
  teach. A disabled button's tooltip may say why it is disabled, in a few words. One exception:
  the tutorial checklist (a plain panel any player can close or turn off) may say how to do
  things, inside its own tutorials only. Keep it short, and keep the rest of the game clean.
- **In-character wording.** "Last seen on Kepler IV", "1,200 cr", "Wanted dead or alive", not
  "Tier 2", "archetype", "stamcrit", "capture state", "share" or "(held while hunted)". Desc and
  examine text describe the thing, never how to use it: no "click", "use the UI", "put it on
  the pad and press Turn In".
- **Feedback comes after the fact, in the world.** A receipt, a spoken line, a chat message when
  something happens. A balloon names what happened, never the rule behind it.
- **Few numbers, one screen.** Cut any field a player doesn't need for their next decision. Don't
  show the same state twice. When in doubt, leave it out.
- **Prose reads like a normal person wrote it.** Follow tg house style: the concrete noun first,
  one plain sentence, sometimes a dry joke ("A tank of oxygen. It's mainly used for
  internals."). Avoid aphoristic closers, mystical second-person voice, abstract imagery used as
  description, winking asides and em-dash pileups. Ability descriptions say what the player
  does, then the numbers they need to choose it. NPCs talk like people. When in doubt, cut the
  last sentence.

Cut on sight (all shipped once, and all cut):

| Over-explained | Clean |
|---|---|
| a "downed: pays 60%" balloon | nothing; the receipt says what was paid |
| "Bring a stun weapon and cuffs: full pay only if never downed." | "Wanted alive for armed robbery." |
| "Tap a GPS on your mission board for their last sighting." | "Now hunting Vasily Orlov. Seen on Kepler IV." |
| "put them down first" on a failed cuff | "they pull away!" |
| "Fire won't touch them, but a laser would." | "Their fire suit is scorched black." |
| pay per minute, "87% of full pay", a tension meter, "lasts about 12 min" | the yard's mood in one word |
| "Wheel: zoom · Middle-drag or arrows: pan", a colour legend | nothing (the wiki) |
| "Crew of 3+ recommended", "Stuns only work once they're worn out." | nothing |

## Orchestrating subagents: plan for context from the start

A subagent's context fills as it works, and a full one gets slow, forgetful and sloppy
well before the window ends. An orchestrator plans for this when it writes the first brief,
not after an agent starts failing.

- **Size briefs to fit.** One agent, one job it can finish well inside its context. Split
  anything big into several briefs by file set or phase. Give verified file paths and facts
  in the brief so the agent doesn't burn context re-exploring.
- **Measure, don't guess.** `python {{KIT}}/tools/agent_context.py` prints each subagent's
  context use from its transcript. Run it whenever a wave returns and while long agents run.
  At 40% (`wrap-up`) don't give that agent more work. At 60% (`HANDOFF`) retire it.
- **The old agent writes the handoff.** `SendMessage` it: "Write a handoff to
  `data/handoffs/<task>/NNN.md` (gitignored, never tracked) and stop." It knows what it
  learned. The file has: the original brief verbatim; done (files, paths, commit or diff
  state); verified facts; dead ends and why; open items with the next concrete step;
  traps hit; working state (worktree, branch, running processes).
- **Check before spawning.** Confirm the handoff matches reality (`git status`, named
  files exist, nothing still running from the worktree). Then spawn a fresh agent of the
  same type with: the original brief, "read the handoff first", and "don't redo the done
  list". The successor starts at the next concrete step.
- **If the old agent can't answer** (full, or died to a usage limit), build the handoff
  yourself from its transcript tool calls and `git diff`. This is lossier; avoid it by
  retiring agents at 60%, not later.
- **Prefer splitting to chaining.** If an agent hits the limit with the job half done and
  the rest is separable, hand the remainder out as smaller briefs rather than one successor
  that inherits the same pile.
- **The orchestrator watches its own context too.** Keep implementation in subagents,
  keep diffs and logs out of the main session, and write its own handoff the same way if
  it gets heavy.

## Repository hygiene

- **No AI working documents in the game repo.** Plans, audits, briefs, status logs and
  handoffs stay out of tracked files. Put notes in the kit vault, or somewhere
  gitignored outside the repo. Only add tracked documentation when a human asks for it.
- **No AI attribution anywhere public.** No "Generated with ..." footers, no
  `Co-Authored-By: <model>` or session trailers, no assistant session links. This
  applies to commits, PR titles and bodies, comments and issues. Session links expose
  private conversations. This rule overrides any tool default that adds them.
  Never mention AI image or sound generation either: no generators, prompts or reference
  images in commits, PRs, comments or file headers. Describe the art or sound itself ("new
  Mantis Blade sprites", "new piston punch sound"), not how it was made. A sound or sprite
  with no source note is not missing a credit: don't add one or ask about it in public. Art taken from another server or codebase is the
  opposite: always credit its source and licence, as that licence requires.
- **No personal account IDs in committed scripts.** Cloud account and distribution IDs go in a
  gitignored local file that the script loads, like `wiki/deploy.local.ps1`.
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

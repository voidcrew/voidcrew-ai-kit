---
name: Antag ruins (Vestiges)
description: Vestige ruins — antag-themed space ruins whose patrons trade ported antagonist abilities (boons) for bespoke trials, plus a solo boss-arena capstone tier
type: feature
status: alpha
category: crew-rp
related: [modules/overmap, modules/admin, modules/lich, Antag-boons, Antag-ascension, Antag-ability-catalog, Progression]
last-touched: 2026-09-16
---

# Antag ruins (Vestiges)

> Antagonist powers without antagonist roles: vestige ruins surface over the round, each holding the remnant of a dead antagonist who trades ported antag abilities (boons) for hard, bespoke trials, and a few of them offer one last solo boss fight for a round-warping capstone.

## Overview

Voidcrew never assigns antagonist roles (see `voidcrew/edits/subsystem/dynamic.dm`). This module turns antag abilities into earned player content instead. Vestige ruins are antag-themed space ruins (cult, heretic, wizard, changeling, xeno, spider, dragon, ninja and others, 14 themes). Each holds an unkillable patron NPC. Talking to it assigns you one trial; fulfilling it pays out a choice of boons from that patron's pool, many with upgrade chains.

Late in the round, three patrons also offer ascension: a one-way solo trip into a private arena against a lich-tier boss, paying out one of three capstone abilities. A soul can take only one capstone per round.

Design intent and the per-theme catalogue live in [[Antag-boons]], [[Antag-ascension]] and [[Antag-ability-catalog]]. Those pages carry older build-time status notes; the code is the source of truth for numbers.

## How it works

Ruins and arrival (`antag_ruin.dm`):

- `/datum/map_template/ruin/space/vestige` is `unpickable`, so vestige ruins never seed at roundstart. The per-theme templates are in `voidcrew/datums/ruins/antag_space.dm`; maps are `_maps/voidcrew/RandomRuins/SpaceRuins/vestige_*.dmm`. Each map uses its own `/area/ruin/space/has_grav/vestige/*` subtype.
- `SSovermap.schedule_vestige_ruins()` (called from the overmap subsystem's Initialize) surfaces the first ruin at `VESTIGE_FIRST_SPAWN_TIME` (20 min) and another every `VESTIGE_SPAWN_INTERVAL` (15 min), up to `VESTIGE_MAX_PER_ROUND` (5), each theme at most once. Each arrival gets a priority announcement.
- `/obj/structure/overmap/space_ruin/vestige` is a red "dread signal" named after its patron from the start. It never respawn-cycles or relocates: the interior unloads when empty, but the signal holds position so crews can come back.

Patrons (`patron.dm`):

- `/mob/living/basic/vestige_patron` is godmode and immovable, with a radial menu: Speak, Pact, and Ascend (host patrons only).
- Each patron has `trial_types` and `boon_types`. Boon pools must stay disjoint across patrons (explained in the var comment). A supplicant gets one trial rolled from the patron's remaining pool, and the assignment sticks until fulfilled.
- Patrons are stateless because ruin interiors are wiped on unload. They rediscover a supplicant's state by lookup, and restore lost boons to a respawned player (`restore_lost_legacy`).

Trials and the ledger (`trial.dm`):

- All pact state lives on the mind: `active_vestige_trial`, `completed_vestige_trials`, `vestige_boons`, `vestige_trial_assignments`, `vestige_pending_reward`. One active trial per mind; each trial can be fulfilled once.
- `/datum/vestige_record` (`GLOB.vestige_records`, keyed by ckey, round-scoped) mirrors every change. It restores boons after death and respawn and acts as an anti-refarm ledger (dying cannot reroll an assignment or reopen a trial). Late completions from an old body queue their rewards.
- Completion offers up to `VESTIGE_REWARD_CHOICES` (3) boons on a claim action button (`/datum/action/vestige_reward`), wherever the player is.

Boons (`boon.dm`):

- `/datum/vestige_boon` is a stateless granter. `/spell` grants a mind-bound action; other subtypes grant items or effects. Every boon must work on a plain human with no antag datum, so many are standalone reimplementations in the theme files.
- `upgrades_from` builds upgrade chains: an upgrade only enters the pool once its base is owned, and granting it replaces the base ability.

Themes (`theme_*.dm`): one file per theme holds its patron, trials, boons, abilities and encounter actors. Examples of trial mechanics include the cult offering rite (lit candles around a rune, refused inside vestige areas) and wave-defence, hunt and stalking encounters.

Ascension (`ascension.dm`, `ascension_oracle.dm`, `ascension_mutant.dm`, `ascension_mech.dm`):

| Host patron | Boss | Capstone |
|---|---|---|
| the Magister's Echo (wizard) | the Ancient Oracle | Voice of the Word |
| the Curator (abductor) | the Mutant | Greater Telekinesis |
| the Hollow Master (ninja) | the Warframe | Machine Communion |

- Gate (`vestige_ascension_refusal()`): 90 minutes of round time (`VESTIGE_ASCENSION_UNLOCK_TIME`), every trial of that patron fulfilled, no active pact or unclaimed reward, no capstone already taken, and no passengers (nothing and nobody carried in bags or inside the supplicant).
- `/datum/vestige_ascension_run` hangs off the mind and owns everything: a turf reservation for the arena template (`/datum/map_template/vestige_arena/*`, maps `vestige_arena_*.dmm`), the boss and the timers. Arena areas are NOTELEPORT. Every exit path goes through `finish()`.
- Dying inside deletes the body and frees the ghost with no re-entry. The run has a 30 minute limit; after the boss dies the victor has a 6 minute grace before the arena pulls them out.

Admin tools: the "Vestige:" debug verbs in `voidcrew/modules/admin/feature_testing.dm` spawn ruins, assign and complete trials, grant boons, and inspect or reset a player's ledger.

## Key files

- `voidcrew/modules/antag_ruins/antag_ruin.dm` — ruin template base, vestige areas, overmap signal, arrival schedule
- `voidcrew/modules/antag_ruins/patron.dm` — patron mob, radial, pact assignment, legacy restore
- `voidcrew/modules/antag_ruins/trial.dm` — trial base, mind ledger, `/datum/vestige_record`, reward payout
- `voidcrew/modules/antag_ruins/boon.dm` — boon base types and upgrade handling
- `voidcrew/modules/antag_ruins/theme_*.dm` — the 14 themes
- `voidcrew/modules/antag_ruins/ascension.dm` — capstone offers, gate, run lifecycle, arena templates
- `voidcrew/modules/antag_ruins/ascension_oracle.dm`, `ascension_mutant.dm`, `ascension_mech.dm` — the three bosses and capstones. Machine Communion's hacks live in `voidcrew/modules/quickhacks/` since 2026-11-08, shared with the cyberdecks ([[modules/cyberware]]); the boon carries its own kit, `/datum/quickhack_kit/communion`.
- `voidcrew/modules/antag_ruins/icons/` — vestige, oracle, mutant and warframe sprites
- `voidcrew/_DEFINES/antag_ruins.dm` — spawn schedule, reward choices, ascension timings, offering candle count
- `voidcrew/datums/ruins/antag_space.dm` — per-theme ruin templates and patron names
- `_maps/voidcrew/RandomRuins/SpaceRuins/vestige_*.dmm` — ruin and arena maps
- `code/modules/unit_tests/voidcrew_vestige*.dm` — lifecycle, routes, rites, hunts, ascension, per-theme and visuals tests

## Related systems

- [[modules/overmap]] — the arrival schedule lives on `SSovermap`; signals are space ruins with custom unload behaviour.
- [[modules/admin]] — Vestige debug verbs, and Overmap Management can spawn vestige ruins.
- [[modules/lich]] — the ascension bosses are tuned to the lich/hoarfrost tier.
- [[Progression]] — boons are the antag-power progression track, separate from gear.
- [[modules/antagonist]] — the dynamic override that removes antag roles is why this module exists.

## Status & known issues

- Status: alpha. TODO: needs human input on how much of the trial roster and the three ascension fights have been playtested live.
- [ ] `VESTIGE_MAX_PER_ROUND` (5) is below the 14 themes, so each round sees a random subset. Whether that is the intended ratio is a design call.
- Last meaningful change: 2026-09-16 (ruin cleanup timers start when interiors load; z-level mint logging in the ascension loader)

## Ideas / future work

- See [[Antag-boons]] and [[Antag-ascension]] for the design backlog.

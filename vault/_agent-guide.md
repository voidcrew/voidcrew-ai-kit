---
name: Agent guide for the Voidcrew docs vault
description: How agents should read, fill in, and maintain these docs
type: agent-guide
---

# Agent guide

You are reading or writing documentation for **Voidcrew**, a fork of /tg/station. Most custom code lives in the `voidcrew/` folder of the game checkout. The base /tg/ codebase is the rest of that repo.

## When you are filling in a stub

1. **Read the code first.** The stub names a folder or set of files under `Key files`. Read them. Also grep for cross-references: how is this feature called from elsewhere? What signals does it send/receive? What admin verbs touch it?
2. **Read the commit history.** `git log --oneline -- voidcrew/modules/<name>` (run in the game checkout) shows when and why things landed. The most recent commit date goes in the `last-touched` frontmatter field.
3. **Fill every section of the template.** Don't leave sections blank — if you genuinely cannot determine something from the code, write `TODO: needs human input on X` so the gap is visible.
4. **Cross-link aggressively** with `[[wikilinks]]`. Every doc should name at least 2–3 related systems with a *one-line description of the relationship*. Naked links without context are useless.
5. **Status field**: pick the best guess from `stable / wip / alpha / broken / deprecated`. If recent commits show active churn, lean `wip`. If you find FIXME/TODO/HACK in the code, surface them in `Status & known issues`.
6. **Don't fabricate.** If a feature's intent isn't clear from code + history, say so. The author will fill in the gap.

## When you are recommending changes from these docs

These docs may be stale. Before acting on a claim ("there's a function X", "the flag Y is on"), verify against the live code. Treat docs as orientation, not ground truth.

## DM (BYOND) language quick notes

- File extension `.dm`. Object-oriented but uses path syntax: `/obj/item/foo` declares a type.
- `proc/` defines a method, `verb/` defines a player-callable action.
- Signals (`SEND_SIGNAL`, `RegisterSignal`) are the modern decoupling pattern.
- Subsystems (`SS<name>`) are global controllers, ticked by the master controller.
- For language guidance see `voidcrew/GUIDES/` in the game checkout.

## Layout of this vault

- `Index.md` — hub, categorized links to every doc
- `Roadmap.md` — aggregated in-flight work across features
- `Ideas.md` — brainstorm backlog
- `Feature-History.md` — timeline mined from git log
- `_template.md` — copy this for new feature docs
- `modules/` — 1:1 with `voidcrew/modules/`
- `edits/` — overrides to base /tg/ code (mirrors `voidcrew/edits/`)
- `core/` — top-level non-module systems (defines, helpers, controllers, datums, machinery, mapping)
- `world/` — maps, gamemodes, areas, objects, turfs

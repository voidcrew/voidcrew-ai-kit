---
name: TEMPLATE — copy me, do not edit
description: Per-feature documentation template
type: template
---

# {{Feature Name}}

> Replace this blockquote with a one-sentence elevator pitch. What is this and why does it exist?

## Overview

1–2 short paragraphs in plain English. What player-facing experience does this create? What problem does it solve for the round / for crew / for the server's identity?

## How it works

Mechanics and flow. Treat the reader as a developer who has never opened these files before. Include:

- Entry points (procs, signals, subsystems that kick this off)
- Key data structures (datums, components, vars)
- Lifecycle (creation → use → cleanup)
- Anything non-obvious from reading the code top-down

## Key files

- `voidcrew/path/to/folder/` — what's in here
- `voidcrew/path/to/file.dm` — what this defines

## Related systems

Use Obsidian wikilinks. Explain *the relationship*, not just the name.

- [[other-feature]] — how they interact (e.g. "ship_combat triggers overmap state changes")

## Status & known issues

- Status: `stable` | `wip` | `alpha` | `broken` | `deprecated`
- [ ] Known issue or in-flight work
- Last meaningful change: YYYY-MM-DD (filled by historian agent)

## Ideas / future work

- Brainstorm space. Anything goes — half-formed ideas welcome.

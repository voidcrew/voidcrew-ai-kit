---
name: Storage
description: The smart locker, a smartfridge subtype that catalogues any loose item but refuses bags, boxes and belts. Research-printed, not mapped.
type: feature
status: stable
category: tech-systems
related: [modules/research, modules/cargo]
last-touched: 2026-09-07
---

# Storage

> A smart locker is a smartfridge that takes anything loose, so a crew can sort a pile of gear into a catalogued list instead of a floor of toolboxes.

## Overview

`/obj/machinery/smartfridge/storage` holds up to 50 items (scales with matter bins like any smartfridge) and lists them in the normal smartfridge UI. It refuses other storage (bags, boxes, belts, cases) so one machine tile cannot swallow a backpack's worth of stuff. Clicking with, or dragging, a container onto it unloads the loose items that fit and leaves the rest in the container.

## How it works

- `accept_check()` rejects abstract, drop-delete and hologram items, anything above `WEIGHT_CLASS_HUGE`, every `/obj/item/storage`, and any item with its own storage that still has contents (empty your pockets first).
- `attackby()` with a container, and the `COMSIG_STORAGE_DUMP_CONTENT` signal (drag-dump), both route to `load_storage()`, which moves each accepted item through the source storage's normal `attempt_remove()` checks. It refuses locked containers and reports "no space" or "no acceptable items".
- The board (`/obj/item/circuitboard/machine/smartfridge/storage`) sets `is_special_type = TRUE` so screwdriver cycling of fridge flavours cannot turn it into something else.
- The design `smartlocker` is added to tg's `food_proc` techweb node, alongside the smartfridge board. No map places one.

## Key files

- `voidcrew/modules/storage/smart_locker.dm` — machine, board, design, node hook
- `code/modules/unit_tests/voidcrew_smart_locker.dm` — acceptance and unloading tests

## Related systems

- [[modules/research]] — the only way to get one is printing the board after Food Processing research
- [[modules/cargo]] — useful for sorting cargo hauls; no direct code link

## Status & known issues

- Status: stable
- No FIXME or TODO. `visible_contents = FALSE` because there is no sprite for a mixed pile of junk.
- Last meaningful change: 2026-09-07

## Ideas / future work

- Map one into hull cargo bays or sell the board at a trader so crews without that research can get one.

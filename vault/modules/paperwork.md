---
name: Paperwork
description: One-line override that appends each fax machine's `fax_id` to its object name so faxes on different ships can be told apart.
type: feature
status: stable
category: economy
related: [modules/cargo, edits/machinery]
last-touched: 2023-04-27
---

# Paperwork

> One-line override: every fax machine appends its `fax_id` to its object name, so crews can tell one ship's fax from another's.

## Overview

The module is a single `Initialize` patch on `/obj/machinery/fax`. With many ships in play, every fax was just called "Fax Machine". Appending the machine's `fax_id` makes each one distinct when examined or hovered. Everything else about paperwork (photocopiers, folders, `/obj/item/paperwork`, the fax network) is stock /tg/.

Faxes are uncommon on Voidcrew maps. Some ship maps under `_maps/voidcrew/ships/`, a few ruins, and the outfitter trader outpost place one.

## How it works

- `faxes.dm` overrides `/obj/machinery/fax/Initialize(mapload)`. It calls `..()`, then sets `name = "[name] [fax_id]"`.
- Upstream `Initialize` in `code/modules/paperwork/fax.dm` assigns `fax_id` (via `assign_random_name()` when none is mapped) before returning, so the suffix is always populated.
- This changes the atom `name` only. The fax UI's destination list reads `fax_name`, not `name`, so it is unaffected. A multitool rename changes `fax_name` and leaves `name` alone.
- The admin/CentCom fax subtype sets its own `name` before `..()`, so it ends up as e.g. "CentCom Fax Machine central_command".

## Key files

- `voidcrew/modules/paperwork/faxes.dm` — the `Initialize` override (the whole module)
- `code/modules/paperwork/fax.dm` — upstream fax machine, `fax_id`/`fax_name` assignment (reference)
- `code/modules/paperwork/paperwork.dm` — upstream `/obj/item/paperwork` (reference)

## Related systems

- [[modules/cargo]] — the `papers_please` shuttle loan in `voidcrew/modules/cargo/shipping/_shuttle_loan.dm` ships every non-photocopy, non-ancient `/obj/item/paperwork` subtype to a ship for stamping. It does not depend on this override.
- [[edits/machinery]] — same pattern of small `Initialize` overrides on upstream machinery.

## Status & known issues

- Status: stable
- No FIXME/TODO markers.
- [ ] The suffix goes on the object name, not `fax_name`, so it does not help pick a destination in the fax UI. TODO: needs human input on whether UI disambiguation was the original goal.
- Last meaningful change: 2023-04-27 (module added with the roundstart ship-join work).

## Ideas / future work

- Set `fax_name` from the owning ship's name so the fax UI lists "<ship> fax" instead of a random ID.
- TODO: needs human input on whether more paperwork customization is wanted (per-ship letterhead, stamps) or whether this stays a one-file module.

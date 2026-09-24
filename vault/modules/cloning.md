---
name: Cloning
description: Researchable cloning vat — a living crewmember imprints their pattern, the vat grows a spare body, and their ghost can wake up in it after death.
type: feature
status: stable
category: bio-medical
related: [modules/research, modules/power, modules/cryo, core/datums]
last-touched: 2026-09-07
---

# Cloning

> Pre-paid respawns: imprint yourself on a cloning vat while alive, and if you die after the clone has grown, your ghost clicks the vat and wakes up in a fresh body.

## Overview

Voidcrew's take on cloning is the "phoenix" style rather than /tg/'s old scan-the-corpse cloner. You cannot clone a corpse. A living, conscious crewmember has to press their hand to the vat ahead of time. The vat then spends about 12 minutes growing a mindless spare body. If that player dies while the clone is ready, they get a prompt and can wake up in it, naked and groggy, with their gear still on the old corpse. The vat then starts regrowing from zero.

Each vat holds one imprint, so a ship that builds several vats can store several lives. The vat is a researched machine board, so it costs a crew research points, a machine frame and steady power.

## How it works

- **Machine.** `/obj/machinery/cloning_vat`, built from `/obj/item/circuitboard/machine/cloning_vat` (2 matter bins, 1 servo, 2 cable, 4 glass). The board design `cloning_vat` is unlocked by the `vat_cloning` techweb node (prereq `medbay_equip_adv`, tier-4 generic points). All three are defined in the module file.
- **Imprint (`try_imprint` → `do_imprint`).** Clicking the vat as a living human opens a confirm prompt. Requirements: conscious, has a mind and client, readable DNA (no `TRAIT_GENELESS`/`TRAIT_BADDNA`). The vat stores a weakref to the **mind**, the real name, age and a DNA snapshot. Re-imprinting (by anyone) wipes the old imprint and any growth.
- **Growth (`process`).** Growth advances in real time while the vat is anchored and operational, drawing active power. Base time is `CLONING_VAT_GROWTH_TIME` (12 minutes); each matter-bin tier above stock cuts 5%, capped at 30%. While unpowered, broken or unanchored, progress decays at half speed. A finished clone rides out short outages: it only stops being ready once decay drops it below 95% (`CLONING_VAT_READY_BAND`), so brownouts do not spam chimes.
- **Imprint expiry (`validate_imprint`).** The imprint is purged if the mind is deleted, or if that player is currently alive as a different character.
- **Death notice (`check_death_notify`).** When the clone is ready and the imprinted mind's body is dead, the player's ghost (or corpse, if still inside it) gets a chat message, sound, window flash and a clickable "Clone Ready" alert. Suicide and DNR do not block it. The notice re-arms each time they come back to life.
- **Claim (`attack_ghost` → `try_claim` → `claim`).** The imprinted ghost clicks the vat. It must be ready, powered and anchored, and the mind's current body must be dead. `create_clone_body()` builds a human from the stored DNA (identity, blood type, species, features; no mutations), then the mind transfers in. Wake-up debuff: 4 s paralysis, 40 oxy, 15 tox, confusion, dizziness and blur. Growth resets to zero.
- **Deconstruction.** Screwdriver/crowbar as usual. Deconstructing or destroying a vat more than 25% grown leaves human gibs.
- **Planet factions.** A unit test (`voidcrew_planetary_factions_clone` in `code/modules/unit_tests/voidcrew_planetary_factions.dm`) checks that a clone grown in a surface vat does not join the planet's wildlife faction.

## Key files

- `voidcrew/modules/cloning/cloning_vat.dm` — the whole module: machine, board, design, techweb node
- `voidcrew/icons/obj/machines/cloning_vat.dmi` — sprites (copied from /tg/'s cloning pod art, CC-BY-SA 3.0; `pod_ready` is a Voidcrew recolour)
- `code/modules/unit_tests/voidcrew_planetary_factions.dm` — clone faction test

## Related systems

- [[modules/research]] — the `vat_cloning` node sits in the ship techweb behind advanced medbay equipment.
- [[modules/power]] — the vat needs a powered, anchored spot; an outage slowly dissolves a growing clone.
- [[modules/cryo]] — cryo is how a player leaves the round or rejoins; cloning is the in-character way to come back as the same person.
- [[core/datums]] — planetary factions live on `/datum/map_footprint` (`voidcrew/datums/map_footprint.dm`); the unit test above guards that clones are not adopted by them.

## Status & known issues

- Status: stable (landed 2026-09-07; no FIXME/TODO markers)
- [ ] No mapped vats; every one must be researched and built. TODO: needs human input on whether any purchasable hull or outpost should ship with one.
- [ ] The vat is not scoped to a ship: anyone can imprint on any vat they can reach, and re-imprinting silently deletes someone else's stored life (with a visible chat line).
- [ ] Balance: one regrow per life at 12 minutes of power. TODO: needs human input on whether this is the intended pacing against the respawn rules.
- Last meaningful change: 2026-09-07 (module added).

## Ideas / future work

- Lock a vat to its ship's crew, or let the owner protect an imprint from being overwritten.
- A cheaper, slower variant for outposts.
- Show stored imprints on the crew manifest or a medical console.

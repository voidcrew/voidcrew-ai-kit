---
name: Transporter
description: Late-game molecular transporter. A pad and console beam crew between an orbiting ship and the planet, ruin or asteroid field below, with transponders for beam-up and research tiers for precise targeting.
type: feature
status: alpha
category: tech-systems
related: [modules/drop_pod, modules/research, modules/overmap, modules/shuttle]
last-touched: 2026-09-07
---

# Transporter

> Beam people and cargo down to whatever the ship is parked over, and pull them back up, without docking. The late-game answer to the drop pod.

## Overview

A transporter pad plus a control console let a ship put people on a site and recover them while holding position on the overmap. Crew going down carry a site-to-ship transponder so the console can find them, or so they can request a beam-up themselves. Research unlocks precise targeting (beam into structures, or grab someone without a transponder) and a biofilter that removes transit damage.

The pad does the work: beam timing, cooldown, part upgrades, passenger damage and emag sabotage. The console aims it and holds the research gating.

## How it works

- **Orbital lock** (`transporter_console.dm`) — the console finds its ship through `SSshuttle.get_containing_shuttle()`. `get_orbited_object()` picks a planet (not `planet/empty`), space ruin or meteor field from the ship's `close_overmap_objects`. `turf_in_range()` limits every target to that object's own footprint, never just "same z-level", because sites share reserved z-levels. Moving the ship (`COMSIG_VOIDCREW_SHIP_MOVED`) drops the lock and kicks the targeting user.
- **Site rules** — `validate_site()` returns a `TRANSPORTER_SITE_*` code. `NOTELEPORT` or `LOCAL_TELEPORT` areas are shielded. Without the targeting node only open ground under sky is allowed (planet surface or space, not caves or ruin interiors). Dense turfs, anchored dense objects and blacklisted mass (megafauna, `/mob/living/basic/boss`, mechs) block a site.
- **Beaming** — beam down uses the locked turf or a random open site (`get_random_site()`). Beam up works on a locked site (targeting node) or on any reachable paired transponder. `begin_transport()` gathers a payload from the source turf, living things first, up to the pattern buffer; a crate counts as one plus each mob inside it. After the beam cycle only what is still on the turf moves.
- **Pad upgrades** (`RefreshParts()`) — capacitors cut cooldown (base 100 s, floor 25 s) and power draw; servos cut beam time (10 s down to 4 s); the scanning module raises the buffer (base 2); matter bins shrink the "biofilter gap", which deals burn damage to living passengers until the biofilter node is researched. The biofilter node also takes 20 s off the cooldown.
- **Emag** — silent. Passengers of an emagged pad have a 25% chance to be gibbed, otherwise take heavy burn, toxin and brain damage. The biofilter node lets the console see tampering.
- **Transponder** (`transporter_transponder.dm`) — `/obj/item/transporter_transponder`, paired by touching it to a pad. Using it requests a beam-up through the pad; it does nothing if the pad is unpowered, mid-cycle, recharging or sabotaged.
- **Research** (`transporter_designs.dm`, nodes in `voidcrew/modules/research/techweb_nodes.dm`) — Molecular Transporter (tier 4, needs Bluespace Travel and advanced survey console upgrades): pad, console, transponder. Transporter Pattern Targeting (tier 5, needs superior survey upgrades): exact-turf targeting and roofed sites. Transporter Biofilter Matrix (tier 5, needs targeting and bluespace parts). Targeting and biofilter are research-only designs. The console reads them from an R&D server linked with a multitool. The pad board needs six bluespace crystals.
- **Visuals** (`_transporter.dm`) — beam column effect (tall under open sky, short indoors), particle motes and a dissolve mask, shown at both ends.

## Key files

- `voidcrew/modules/transporter/_transporter.dm` — defines, mass blacklist, beam visuals
- `voidcrew/modules/transporter/transporter_console.dm` — console, orbital lock, site validation, targeting eye, UI backend
- `voidcrew/modules/transporter/transporter_pad.dm` — pad, payload, beam cycle, upgrades, trauma, emag, board
- `voidcrew/modules/transporter/transporter_transponder.dm` — transponder
- `voidcrew/modules/transporter/transporter_designs.dm` — designs
- `voidcrew/modules/transporter/icons/` — pad, beam and mask sprites
- `tgui/packages/voidcrew_tgui/interfaces/TransporterConsole.tsx` — console UI

## Related systems

- [[modules/drop_pod]] — the earlier, one-way way to reach a site without docking
- [[modules/research]] — the three transporter nodes and their survey prerequisites
- [[modules/overmap]] — `close_overmap_objects`, site footprints and ship movement signals
- [[modules/shuttle]] — survey console research gates the transporter nodes

## Status & known issues

- Status: alpha. Landed in the 2026-09-07 merge with no later changes on master.
- Trap: the console only auto-links an unclaimed pad within 5 tiles, 1 s after it initializes. A pad built later must be linked with a multitool buffer, and only on the same vessel.
- [ ] TODO: needs human input on intended balance (emag lethality, cooldowns) and whether it has been playtested.
- Last meaningful change: 2026-09-07

## Ideas / future work

- Beam cargo straight into a docked cargo shuttle or ship hold.
- Interference from storms or electronic warfare on the lock.

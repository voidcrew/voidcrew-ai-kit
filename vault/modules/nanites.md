---
name: Nanites
description: Legacy /tg/ nanites kept as a Voidcrew module — programmable in-blood swarms with a research tree, ship-local cloud backups, a chamber/programmer/hub/cloud machine stack, and a library of utility, healing, buff, suppression, sensor, weapon and protocol programs.
type: feature
status: stable
category: bio-medical
related: [modules/research, modules/player_outposts, modules/reagents, modules/ship_upgrades, core/defines-and-helpers]
last-touched: 2026-09-07
---

# Nanites

> A port of the removed /tg/ nanite system. Crews research nanites, write programs to disks, inject swarms that run those programs inside a host, and keep them in sync through cloud backups stored aboard their own ship.

## Overview

Nanites are a late science track. The crew researches the nanite nodes, builds the chamber, chamber console, programmer, program hub and cloud controller, then loads programs into a host. The host gets a `/datum/component/nanites` that runs its loadout. Programs spend nanite volume; the swarm regenerates slowly. A host can be paired to a cloud backup (ID 1 to 100) so a whole crew shares and restores the same programming.

Voidcrew kept the system as a self-contained module after upstream deleted it. Machines, items, designs, programs and the virology and mood hooks all live under `voidcrew/modules/nanites/code/`. Several hull modules ship a nanite lab (the Phalanx lab module, the Nanobead nanite modules, the Metis nanite lab area).

## How it works

**Subsystem (`nanites_subsystem.dm`).** `SSnanites` is a processing subsystem (`wait = 10`, background, no init) that ticks every host component. It holds `cloud_backups`, `nanite_relays` and `nanite_monitored_mobs`. `get_cloud_backup(cloud_id, force, ship)` finds a backup by ID. When a ship (really any service site) is passed, only backups stored on a cloud controller at that site match. Without `force`, backups whose controller is unpowered or broken are skipped.

**Host component (`nanite_component.dm`).** `/datum/component/nanites` (`COMPONENT_DUPE_UNIQUE_PASSARGS`) is valid on living mobs with an organic or undead biotype, and on cloud backup datums. Defaults: `nanite_volume` 100, `max_nanites` 500 (`NANITE_DEFAULT_MAX_VOLUME`, defined locally in this file), `regen_rate` 0.5 per second, `safety_threshold` 50, `NANITE_PROGRAM_LIMIT` 20 programs. Other state: `cloud_id`, `cloud_ship_ref`, `cloud_active`, `programs`, `protocols`, `stealth`, `diagnostics`. Everything else talks to it through the `COMSIG_NANITE_*` signals in `voidcrew/_DEFINES/nanite_signals.dm`. EMPs and shocks cost volume, and an EMP can clear the cloud pairing. Hitting zero volume deletes the swarm.

**Ship-local clouds.** When a cloud ID is assigned, the component pairs to the service site the host is standing on (`get_service_site()`: the ship, or a player outpost). Every 30 seconds (`NANITE_SYNC_DELAY`) `cloud_sync()` looks only for a backup with that ID at that site. The same ID on another ship is an unrelated cloud. This closed the old exploit of guessing IDs 1 to 100 to hijack another crew's cloud. The cloud copy is authoritative. The first sync that changes anything tells the host once ("local changes replaced"). If the cloud cannot be reached, the host is warned at most every 2 minutes (`NANITE_CLOUD_WARNING_DELAY`) and each sync attempt has an 8% chance (`NANITE_FAILURE_CHANCE`) of a software error in a random program. Software errors (self-delete, lost codes, toggle, trigger, or rewrite into a rogue program) are now announced to the host.

**Programs (`programs/`).** Each program is a `/datum/nanite_program` subtype (`programs/_programs.dm`). It carries `use_rate`, trigger cost and cooldown, activation, deactivation, kill and trigger codes, restart/shutdown/trigger timers, sensor rules, and a `rogue_types` list for corruption. Program files by role: `buffing`, `healing`, `supression` (sic), `utility`, `weapon`, `sensor`, `protocols`, `rogue`. Per-program settings use the datums in `extra_settings/` (boolean, number, text, type, rules). Every program has a matching `/datum/design/nanites` in `nanite_designs.dm` (build type `NANITE_PROGRAM`, category `RND_CATEGORY_NANITE_PROGRAMS`), unlocked through the nanite nodes in [[modules/research]]. The two research-point programs (Distributed Computing, Neural Network) were removed in 2026-09.

**Machines (`machines/`).** All of them link to a research server with a multitool and use the same site checks as other research consumers (`can_link_site_techweb()`, `validate_research_site()`).
- `nanite_chamber.dm` — `/obj/machinery/nanite_chamber`. Scans, programs and injects its occupant. Injection needs a valid local research link. Scan level comes from the scanning modules.
- `nanite_chamber_control.dm` — the chamber console (tgui `NaniteChamberControl`): lock, safety threshold, cloud ID, inject, remove.
- `nanite_cloud_control.dm` — `/obj/machinery/computer/nanite_cloud_controller`. Creates and deletes cloud backups, uploads programs from a disk, and edits sensor rules on backup programs. An ID only collides with IDs already used at the same site. Backups work without a research link.
- `nanite_program_hub.dm` — writes any researched program design onto a disk. Needs a valid local research link.
- `nanite_programmer.dm` — edits activation, codes, timers and extra settings on a program disk.
- `public_chamber.dm` — `/obj/machinery/public_nanite_chamber`. Injects 75 volume and pairs the occupant to the cloud ID set on its board (multitool the held board, 1 to 100). Occupants with nanites on another cloud are moved to this one. Works without research.

**Items.** `scanner.dm` — `/obj/item/nanite_scanner`, which sends `COMSIG_NANITE_SCAN` and reports "No nanites detected" when nothing answers. `items/items.dm` — the program disk, preset disks and a disk box. `items/nanite_remote.dm` — the signal remote and the comm remote. `items/sign.dm` — the lab sign.

**Other hooks.** `nanite_disease.dm` adds two virology symptoms, Nano-symbiosis (`nanite_boost`) and Silicolysis (`nanite_destroy`), that act through `COMSIG_NANITE_ADJUST_VOLUME`. `mood_events.dm` adds `nanite_happiness` (+7) and `nanite_sadness` (-7) for the mood programs. `voidcrew/mapping/spawners/nanites.dm` adds a tech-storage board spawner. `voidcrew/modules/cargo/exports.dm` gives program disks an export value.

**Defines.** `voidcrew/_DEFINES/nanite_defines.dm` holds the sync delay, program limit, failure chance, warning delay, sync result flags, cloud toggle modes, protocol categories, `NANITE_PROGRAM` and `RND_CATEGORY_NANITE_PROGRAMS`. The research nodes are in `voidcrew/modules/research/techweb_nodes.dm`.

## Key files

- `voidcrew/modules/nanites/code/nanites_subsystem.dm` — `SSnanites`, site-scoped cloud lookup
- `voidcrew/modules/nanites/code/nanite_component.dm` — host component, cloud sync, signal handlers
- `voidcrew/modules/nanites/code/programs/` — program base and every program, by role
- `voidcrew/modules/nanites/code/extra_settings/` — typed per-program settings
- `voidcrew/modules/nanites/code/nanite_designs.dm` — one design per program
- `voidcrew/modules/nanites/code/designs.dm` — remote, comm remote, scanner, disk and machine board designs
- `voidcrew/modules/nanites/code/machines.dm` — computer board designs (chamber control, cloud control)
- `voidcrew/modules/nanites/code/circuits.dm` — circuit boards and `req_components`
- `voidcrew/modules/nanites/code/machines/` — chamber, chamber console, cloud controller, program hub, programmer, public chamber
- `voidcrew/modules/nanites/code/items/`, `scanner.dm` — disks, remotes, sign, scanner
- `voidcrew/modules/nanites/code/nanite_disease.dm`, `mood_events.dm` — virology symptoms and mood events
- `voidcrew/_DEFINES/nanite_defines.dm`, `nanite_signals.dm` — constants and `COMSIG_NANITE_*`
- `voidcrew/_HELPERS/data_huds.dm` — `hud_set_nanite_indicator()`
- `tgui/packages/voidcrew_tgui/interfaces/Nanite*.jsx` — chamber control, cloud control, program hub, programmer and remote UIs
- `code/modules/unit_tests/voidcrew_nanite_research.dm` — site-link tests for the nanite machines

## Related systems

- [[modules/research]] — hosts the nanite node tree and the design unlocks; nanite machines link to the site's research disk like any other consumer
- [[modules/player_outposts]] — outposts count as a service site, so an outpost can run its own cloud network
- [[modules/ship_upgrades]] — the Phalanx and Nanobead hull modules place nanite labs
- [[modules/reagents]] — healing and purging programs overlap with what medicine chemicals do
- [[core/defines-and-helpers]] — `nanite_defines.dm` and `nanite_signals.dm`

## Status & known issues

- Status: stable
- [ ] `programs/supression.dm` is misspelled (should be `suppression`). Cosmetic.
- [ ] The nanite diagnostic HUD does not show on humans. Both `hud_set_nanite_indicator()` and `set_nanite_bar()` paint on the `DIAG_HUD` image, which only silicons and bots carry.
- [ ] `linked_techweb` on the host component is stored but no longer used; the programs that paid research points were removed.
- [ ] The "Nanite Replication Protocols" node is hidden and experimental, so its designs only come from BEPIS design disks.
- [ ] `// NEED TO FIX ALL NANITE TECH IDS` in the research node file: most nanite nodes still use raw string IDs.
- [ ] Minor TODOs left from the port: chamber sounds, rule inversion (`extra_settings/rules.dm`), a defuse-on-retrigger for the explosive program (`programs/weapon.dm`).
- [ ] TODO: needs human input on whether the legacy nanite balance has been retuned for Voidcrew's smaller crews, or is a straight port.
- Last meaningful change: 2026-09-07 (#123: ship-local clouds, site-scoped research links on every nanite machine, host notifications for cloud takeover and software errors, research-point programs removed, physiology null guards)

## Ideas / future work

- Ship-combat-aware programs (auto-stim during an overmap engagement, signal-jam under EMP)
- Document the rogue-corruption tree for players — `rogue_types` exists on every program, and hosts are now told when a program turns rogue, but nothing explains what each one becomes
- Wire a nanite HUD for humans, or drop the dead indicator code
- Done: per-ship cloud isolation (clouds are now local to the ship or outpost where the ID was assigned)

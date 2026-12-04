---
name: Research
description: Per-site techwebs held on a physical server disk, site-scoped machine linking, outpost research relays, survey-gated nodes, and the Voidcrew node tree (shuttles, construction, survey, radar, transporter, ammunition, nanites).
type: feature
status: wip
category: tech-systems
related: [modules/shuttle, modules/overmap, modules/player_outposts, modules/nanites, modules/weapons_bench, modules/ship_combat, modules/missions, core/defines-and-helpers]
last-touched: 2026-09-19
---

# Research

> Every ship or outpost runs its own R&D techweb, stored on a physical disk in its R&D server. Machines only link to a server on the same site, and exploration (surveys) gates the advanced nodes.

## Overview

Stock /tg/ assumes one shared station techweb. Voidcrew has no station, so research is per site. A ship's R&D server (`/obj/machinery/rnd/server/ship`) holds a source-code disk (`/obj/item/computer_disk/ship_disk`). The disk owns the `/datum/techweb`. Pull the disk and the server stops serving research. Put it in another server and that site now has the research.

A crew gets its research bay from the ship's roundstart autolathe. The **R&D Kit** (`/obj/item/storage/box/rndboards/all`, design `rndkit`, 50 iron + 50 glass on a tier-1 autolathe) ships the server, protolathe, destructive analyzer and circuit imprinter as flatpacks, plus the console board, a source disk and the materials to frame the console. The disk is also printable on its own (`ship_disk`).

Points come from experiments, research notes (loot, theft, survey scanner output), dissection surgeries and the survey scanner. The Voidcrew tree adds shuttle engines and helm, construction-console upgrades, the survey console ladder, the radar array, transporters, generic ammunition, power generators, nanites and sleepers. Some nodes also require the crew to have surveyed a number of overmap objects, which ties progression to exploration.

## How it works

**Server and disk (`server.dm`).** The ship server clears its own web on Initialize and joins `GLOB.ship_research_servers`, a small registry used instead of scanning hull turfs. Inserting a disk makes the disk's web the server's `stored_research`. The server then adopts any unlinked experiment handlers on the same site (`claim_unlinked_experiment_handlers()`) and links the ship's survey console if it has no link (`claim_unlinked_survey_console()`). Removing or deleting the disk calls `detach_source_disk()`, which disconnects every consumer in `connected_machines` and unlinks experiment handlers. Disk webs set `requires_physical_server = TRUE` so they never fall back to being unscoped. A multitool on the server copies the web into its buffer.

**Research theft.** Right-clicking a ship server in combat mode starts a 10 second do-after. Each success siphons up to 100 generic points (`RESEARCH_STOLEN_PER_THEFT`) from the victim's real balance into a research-notes item. A server with no points pays nothing.

**No default link.** The config flag `no_default_techweb_link` is on fork-wide (`voidcrew/edits/config.dm`), and `CONNECT_TO_RND_SERVER_ROUNDSTART` in `code/__DEFINES/research.dm` is edited to leave machines unlinked instead of binding the global science web. Every consumer is linked by hand with a multitool carrying the server's web. Lathes, experiment handlers and consoles explain this on examine or when used unlinked.

**Site-scoped linking.** Docked ships share a z-level with their host, so z matching is not enough. Every consumer checks `can_link_site_techweb()` before linking and `validate_research_site()` before using the web. The site helpers live in `voidcrew/modules/player_outposts/outpost_research.dm` and `outpost_services.dm`. They compare service sites (`get_service_site()`: the ship a turf is on, else the player outpost that owns it). A link to another site's server is refused ("server belongs to another site"). A link that goes stale is dropped, except while a shuttle is mid-move (`research_link_in_transit()`). `SSresearch.find_valid_servers()` is overridden to use the same rule. The consumers covered by overrides in `edits/` and `machinery_rnd.dm` are: R&D machines and production lathes, the R&D console, server control console, DNA console, exosuit fabricator, component printer, medbot, operating computer, Science Hub tablet app, Experi-Scanner and destructive scanner. The nanite machines in [[modules/nanites]] follow the same pattern.

**Outpost research relays.** A player outpost can share its server's web with a docked ship. The outpost owner invites the ship from Outpost Management. A crew member then accepts at an R&D relay (`/obj/machinery/rnd/server/relay`, design `rdrelay`, added to Fundamental Science) built aboard the ship. While the link is valid and both endpoints are powered, the relay acts as a second physical server for the outpost's web, for machines on that ship only. The link survives undocking until revoked or replaced. Relay webs cannot be downloaded to a tech disk (`can_export_site_techweb()`). The link datum and relay live in `voidcrew/modules/player_outposts/outpost_relay.dm`; this module holds the relay board and design and the consumer-side checks (`edits/_relay_consumers.dm`).

**R&D console (`edits/_rd_consoles.dm`).** Research notes used on a linked console add their value in generic points. `loadTech` (download to disk) is refused for relay webs, for non-crew on a ship, and for non-residents at an outpost. The console's `ui_data` adds per-type surveyed-object counts, and `ui_static_data` adds each node's `required_surveyed_objects`. The front end is `tgui/packages/voidcrew_tgui/interfaces/Techweb.jsx`.

**Survey gates (`edits/_techweb.dm`, `edits/_techweb_node.dm`).** Nodes can set `required_surveyed_objects` (keys: nebulas, asteroids, electric_storms, emp_storms, planets, stars). `have_surveys_for_node()` returns FALSE when the web has no `survey_data` yet. The gate is enforced in both `can_unlock_node()` (UI button state) and `research_node()` (every real unlock path, including the queue), and `force` bypasses it. Survey data is recorded by the survey console in [[modules/shuttle]], kept on the overmap ship, and merged into the linked web's `survey_data`.

**Experiments (`edits/_experiments.dm`).** Each completed experiment pays a flat 200 generic points (`RESEARCH_POINTS_PER_EXPERIMENT`, one tier-5 node). Ordnance papers that complete an experiment pay it too. Handlers validate their site before acting, and non-forced links from the Experiment Configuration UI must reach a valid server. `SSresearch.is_core_available()` no longer applies the round-wide anomaly core cap. Core sources are therefore kept scarce elsewhere: planet anomalies are a per-planet chance, cargo no longer sells raw cores, Boffin sells a limited rotation of raw cores and anomaly charts ([[modules/trade]]), and research caches carry a random raw core in the prime tier. The Event Horizon rifle kit is not researchable; the rifle is a research-cache unique with 3 shots, no recharge, 20 seconds between shots, its stock scope and range, and no emitter or turret mounting (`TURRET_INCOMPATIBLE`). The hit mob takes 200 burn and dies without gibbing; the tear still eats turfs and objects but only throws other mobs (`voidcrew/edits/objects/items/event_horizon_rifle.dm`).

**Survey scanner (`survey_scanner.dm`).** A deployable machine that turns power into points. It runs off an internal power cell, not area power, because planet areas have no APCs. Every 10 seconds it adds `9 x servo rating x penalty` points. The penalty starts at 1 and drops by 4% per scan, divided by the matter bin rating. Below 20% the site is tapped out for the round. History is keyed per map region (the planet or encounter footprint, or a reservation), falling back to z-level. Better micro-lasers reduce cell drain. Right-click prints the stored points as research notes. The board is unlocked by the Survey Scanners node.

**Research notes (`research_notes.dm`).** Loot tiers on `/obj/item/research_notes/loot`: tiny 100, small 250, medium 500, big 750, genius 1000 (priced against the 40 to 200 point node ladder). The base item is upstream (`code/modules/surgery/experimental_dissection.dm`). Loot themes and spawners in other modules place them.

**Techweb nodes (`techweb_nodes.dm`).** All Voidcrew nodes use tg's tier costs (`TECHWEB_TIER_1_POINTS` 40 up to tier 5 at 200). Node IDs are defines in `voidcrew/_DEFINES/techweb_nodes.dm`. Branches:
- Shuttles: basic shuttle (engines, helm, heater, scoop, sublimator, cryo console board), experimental shuttle.
- Construction console: construction, piping, tiling, lighting, servos (mk1 to mk4), automation (queue), area construction, repair swarm.
- Power: RTG (plus radioactive nebula shielder), TEG and circulators.
- Survey: survey scanner; survey console, advanced, superior, elite (the last three are survey-gated).
- Radar array: three design-less tiers read by the overmap sensor procs ([[modules/overmap]] `ship_sensors.dm`, via `get_research_web()`). Tier 1 widens scan range, tier 2 identifies ruins, tier 3 tracks ships in range.
- Transporter: base, pattern targeting, biofilter (survey-gated; designs live in `voidcrew/modules/transporter/`).
- Ammunition: ballistic, automatic, specialist, experimental, explosive, plus bulldog, L6 and sniper specialty loads. Designs are in `designs/ammo_designs.dm` and `designs/ammo_catalogue.dm` (protolathe and away-lathe).
- Mission logistics (mission board and pad).
- Nanites: basic, smart, mesh, bio, neural, synaptic, harmonic, military, hazard, replication protocols (hidden, experimental).
- Sleeper unit construction.
- Patches to upstream nodes: removes `cargoexpress`, `cargorequest`, `account_console` and `bluespace_pod`; drops the low-yield bomb experiment requirement from Explosives; adds the dissection tiers to the surgery nodes; adds `rdrelay` to Fundamental Science; moves strong designs out of open upstream nodes into small gated nodes, so a node's `design_ids -=` line in `techweb_nodes.dm` or `edits/_techweb_node.dm` means the design lives elsewhere.
- Reputation on research: `zone_permission` on a node, checked in `edits/_techweb.dm`. Gating a node also gates what's behind it through prerequisites, so plain gear gets moved out first. `voidcrew_zone_research.dm` pins the full list of gated nodes and which designs they hold. Mechs, night vision, combat implants, riot gear, shuttle fabrication and more are gated as of November 2026.

Other modules add their own nodes: ship combat ([[modules/ship_combat]] `research.dm`), weapon part and ammo nodes ([[modules/weapons_bench]], prereqs off Riot Suppression and Exotic Ammunition), vat cloning ([[modules/cloning]]), and smart lockers (`voidcrew/modules/storage/`).

**Designs (`designs/`).** R&D Kit and ship disk on the autolathe, plus the common calibers (9mm, 10mm, .45, .310 surplus) unlocked on every autolathe. The `rdserver` board is redirected to build the ship server. Boards for the relay, RTG, nebula shielder, TEG, circulator, cryo console and sleeper. The Voidcrew cargo console board. Advanced, superior and elite dissection surgeries.

**Other readers of the web.** `/obj/structure/overmap/ship/get_research_web()` and `find_research_web()` (in the overmap module) walk the server registry first, then any valid outpost relay on the ship. The radar tiers, the survey console and `has_ship_combat_research()` use them. That last one is read by SSmissions, the onboarding orientation panel and the zone advisory.

## Key files

- `voidcrew/modules/research/server.dm` — ship server, source disk, server registry, handler and survey-console adoption, research theft
- `voidcrew/modules/research/machinery_rnd.dm` — base `/obj/machinery/rnd` and production-lathe link, unlink and site checks; destructive scanner multitool
- `voidcrew/modules/research/research_boards.dm` — ship server and relay boards, R&D Kit box and its storage
- `voidcrew/modules/research/research_notes.dm` — loot note tiers
- `voidcrew/modules/research/survey_scanner.dm` — cell-powered survey scanner, board and design
- `voidcrew/modules/research/techweb_nodes.dm` — Voidcrew nodes and upstream node patches
- `voidcrew/modules/research/edits/` — techweb survey gate, R&D console, experiments and handlers, relay consumers, lathes, DNA console, exofab, component printer, medbot, operating computer, Science Hub app, Experi-Scanner
- `voidcrew/modules/research/designs/` — autolathe, machine board, ammunition, cargo, medical and sleeper designs
- `voidcrew/_DEFINES/techweb_nodes.dm` — `TECHWEB_NODE_*` IDs
- `voidcrew/modules/player_outposts/outpost_research.dm`, `outpost_relay.dm`, `outpost_services.dm` — site helpers and the relay link
- `code/__DEFINES/research.dm` — tier costs and the edited `CONNECT_TO_RND_SERVER_ROUNDSTART`
- `tgui/packages/voidcrew_tgui/interfaces/Techweb.jsx` — R&D console UI with survey requirements
- `code/modules/unit_tests/voidcrew_rnd_kit.dm`, `voidcrew_research_movement.dm`, `voidcrew_research_lifecycle.dm`, `voidcrew_medical_research_links.dm`, `voidcrew_survey_research_links.dm` — unit tests

## Related systems

- [[modules/shuttle]] — shuttle, construction-console and survey designs live there and unlock here; the survey console records the surveys that gate nodes
- [[modules/overmap]] — the ship's sensor procs read the radar nodes from the ship's web
- [[modules/player_outposts]] — outposts host their own server; relays share it with docked ships; the service-site helpers live there
- [[modules/nanites]] — the whole nanite tree is rooted here, and nanite machines link to the web like any other consumer
- [[modules/weapons_bench]] — per-gun part and ammo nodes sit in this tree and gate printed receivers
- [[modules/ship_combat]] — ship combat nodes; `has_ship_combat_research()` reads the ship's web
- [[modules/missions]] — mission logistics node; SSmissions reads the ship-combat node to decide whether a ship is unarmed
- [[core/defines-and-helpers]] — `voidcrew/_DEFINES/techweb_nodes.dm`

## Status & known issues

- Status: wip (large rework landed 2026-09-07, R&D Kit changes through 2026-09-19)
- [ ] `// NEED TO FIX ALL NANITE TECH IDS` is still in `techweb_nodes.dm`: the bio, neural, synaptic, harmonic, military, hazard and replication nanite nodes use raw string IDs.
- [ ] There is still no protolathe board design anywhere (upstream has none either). A crew that loses its protolathe needs another R&D Kit.
- [ ] `edits/_production.dm` has an empty `Initialize` override that only calls the parent. Harmless leftover.
- [ ] `connected_ship_ref` on the R&D console is set in `connect_to_shuttle()` but never read; the crew check uses `SSshuttle.get_containing_shuttle()`.
- [ ] Minor category oddities: the sleeper board design is filed under computer boards, and the survey scanner board carries the medical department flag.
- Resolved since the last doc: `have_surveys_for_node()` now returns explicitly and fails closed with no survey data, and survey gates are also enforced in `research_node()`.
- Last meaningful change: 2026-09-19 (survey and shuttle boards moved to the right imprinter categories; R&D Kit flatpacks and reprice 09-16/17; anomaly core cap removed 09-11; site-scoped research, relays, ammo tree and scanner rework in #123 on 09-07)

## Ideas / future work

- Per-ship research trading: piping points across docked ships via the existing multitool relink path (outpost relays now cover the outpost-to-ship case)
- Surface the "stolen research" action to antagonist gear or objectives
- Replace the flat `RESEARCH_POINTS_PER_EXPERIMENT` with experiment-tier scaling
- **Rebalance survey-console upgrades and rewards** so they pace with the rest of the tree
- **Implement Voidcrew goals into the experimentor** — the upstream experimentor still rewards station-flavored objectives
- **Load specific research onto research disks** — let crews curate a partial techweb to share or trade
- **Survey scanner bonus near the sun** — proximity-to-star modifier on point yield (pairs with the [[modules/power]] solar idea)
- A dedicated radar console, instead of reading the radar tiers straight off the R&D web
- Dropped from the old list: "stop the Experi-Scanner auto-binding to whatever server is near". Experiment handlers now only auto-link to a server on their own site, and a multitool is the manual route.

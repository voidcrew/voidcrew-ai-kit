---
name: Player Outposts
description: Player-founded outposts on the overmap. Deed purchase, shell catalog, management console, residents, treasury, freight, shared research, shields and zone-gated raiding.
type: feature
status: alpha
category: combat-ships
related: [modules/trade, modules/overmap, modules/ship_combat, modules/shuttle, modules/cargo, modules/cryo, modules/research, modules/missions, modules/cyberware, modules/comms, modules/holopads, plans/outpost-services-market]
last-touched: 2026-09-16
---

# Player Outposts

> Buy a deed at a trader outpost, hold your ship still on an empty overmap tile, and found your own named outpost. Then build it out, move residents in, run a treasury and freight service, and share research with visiting ships.

## Overview

Trader outposts are server-authored. This module lets players found their own. A founded outpost is a permanent overmap object for the rest of the round. It gets its own z-level, a prefab shell, a hangar elevator with per-ship berths, a bank account, a freight receiver and a resident cryopod. The owner and their delegates run it from a management console, or remotely through a Registry uplink implant.

Nothing persists across rounds. The deed is charged in full on every purchase, and there is no ownership cap: one player can hold several outposts. (The SQL deed table and the one-outpost-per-ckey rule from earlier versions are gone.)

PvP follows the zone doctrine. Outposts founded in the GREEN band can never be targeted by ship weapons. YELLOW and RED claims are raidable by missiles and boarding pods only. Lasers, interdiction and siphons stay ship-to-ship. A define-gated siege exception lets launchers and pod launchers fire from YELLOW space at a raidable outpost.

This module absorbed the old `outposts` idea stub (permanent player-built stations patterned on the ship construction console). The built version differs from that stub in two ways: it is round-only, with no cross-round persistence, and it is anchored as its own overmap object with a dedicated z-level rather than a docking-port anchor.

## How it works

**Deed and founding** (`outpost_deed.dm`). `/datum/shop_sku/outpost_deed` sells at the general store and outfitter under "Colonial Registry" for `OUTPOST_DEED_COST_CREDITS` + `OUTPOST_DEED_COST_VOUCHERS`, one per restock. The deed is bound to the buyer's ckey. Using it in hand runs `get_founding_denial()`: the holder must crew a ship that is FLYING and still, on an overmap turf with no non-ship overmap object, and no bluespace jump may be in progress. It then opens `/datum/outpost_shell_catalog_ui` (tgui `OutpostShellCatalog`). The player picks a shell and a name (`reject_bad_text`, `MAX_CHARTER_LEN`). Everything is re-validated on confirm, then a `/obj/structure/overmap/dynamic/player_outpost` is created on the ship's tile and `found()` runs.

**Founding** (`player_outpost.dm`). `found()` records the founder (ckey, name, mind weakref), snapshots the founding ship's crew, and locks the zone band in once (`raidable = founded_zone != ZONE_GREEN`; zones are static). `load_level()` calls `SSovermap.spawn_dynamic_encounter(null, FALSE, tenant_class = MAP_TENANT_CLASS_OUTPOST)`. That gives the outpost a whole-level slot plus two reserve docks. The shell is centred in the footprint. `build_bounds` is the whole footprint, so every shell gets the same room to build. `link_interior_machinery()` finds the arrival landmark, elevator alcove landmarks, both consoles and the elevator panel. `install_home_bundle()` then binds the shell's cargo console, bank terminal and cryopod, and loads a freight receiver berth. If any required piece is missing, founding fails and the outpost deletes itself; the deed survives. On success the founder and the founding crew become residents with construction rights, and a `priority_announce` goes out.

**Docking.** `ship_act()` refuses interdicted ships, then runs `get_docking_denial()`. Ships in `banned_ships` are always refused. The owner's crew ship always passes. Otherwise `dock_mode` applies: OPEN, REQUEST (the owner is notified; approval via the console continues the approach automatically; requests time out after `OUTPOST_DOCK_REQUEST_TIMEOUT`) or LOCKDOWN. Approvals are per visit and are dropped on undock. The denial is re-checked when docking completes (`ship.dm`), so a ban or lockdown during approach still bites. Shells ship with a hangar elevator, so `has_hangar_elevator()` is normally true and visitors get trader-style berths through `allocate_berth()`. The two reserve pads are the fallback if the elevator is removed. Hulls docked at a player outpost are exempt from the derelict and abandonment clocks in `SSovermap`.

**Hangar elevator placement** (`outpost_elevator_placement.dm`). Three drone actions on the construction console: Plan (a green/red blueprint overlay of a 3x3 alcove, 3-tile backing wall and a panel ghost), Rotate and Confirm. Confirm clears anchored or dense obstructions, stamps titanium walls and a light-floor alcove, and spawns an `/obj/machinery/outpost_elevator` panel. One elevator per outpost; placing again relocates it and reverts the old footprint to plating. The berth stack itself (`berths`, `allocate_berth`, `get_floor_alcove`, `refresh_elevator_uis`, `on_ship_undock_complete`) lives on the `/obj/structure/overmap` base in [[modules/trade]]'s `outpost_hangar.dm`.

**Construction** (`outpost_construction.dm`). `/obj/machinery/computer/camera_advanced/base_construction/ship/outpost` subclasses the ship construction console. It keeps the internal RCD/RTD/RPD/RLD tools and ore-silo plumbing, but the build envelope is `build_bounds`. There is no docked-state gate. Access is `can_build()`: the owner plus `authorized_builder_ckeys`. Clicking it drops straight into drone mode.

**Power and area adoption.** `/area/voidcrew/player_outpost` requires power and has standard gravity. It is not `UNIQUE_AREA`, so each shell gets its own area instance (`outpost_area`). Built turfs must join that area to get APC power and gravity. Drone builds adopt immediately through the console's `expand_shuttle_to_turf()`. A `PLAYER_OUTPOST_AREA_SWEEP_INTERVAL` looping timer (`adopt_built_turfs()`) catches hand-built structures. `adopt_turf()` only claims turfs whose current area is `/area/space`, so docked ships keep their own areas.

**Management** (`outpost_management.dm`, `outpost_management_ui.dm`). The console opens a per-user `/datum/player_outpost_management_ui` (tgui `OutpostManagement`). The same panel can be opened remotely through the `/obj/item/organ/cyberimp/cyberware/registry_uplink` implant (ripperdoc SKU, see [[modules/cyberware]]). Authority comes in three tiers:
- **Owner** (ckey, survives death). Can do everything, including transfer, abandon and the builder list.
- **Stewards** (`can_manage`). Rename, memo, docking policy, requests and bans, residents, research invites.
- **Treasurers** (`can_spend`). Adverts, treasury withdrawals, outpost cargo orders and materials-market purchases.

Rename has a 5-minute cooldown, is announced galaxy-wide and renames the treasury. An unowned outpost (abandoned, or admin-created without an owner) can be claimed in person at its console (`can_claim()`).

**Adverts** (`outpost_adverts.dm`). These are paid from the outpost treasury (`OUTPOST_ADVERT_COST`, `OUTPOST_ADVERT_COOLDOWN`). An advert creates a `/datum/outpost_advert` in `GLOB.outpost_adverts`. That gives a one-time notice to every ship, a Broadcasts tab on the Mission Board, and a "colony" contact on every helm's nav list for `OUTPOST_ADVERT_DURATION`. Outposts are also `sensor_detectable` under "Outposts" for active scans.

**Residents** (`outpost_residents.dm`). Players in the lobby see founded outposts in the ship join menu (`join_outpost`). Admission follows `resident_mode`: open, password, approved (invite by ckey) or closed. There is also a ckey block list and a revision counter that clears saved clearance when the password is reset. Lockdown only admits cleared residents. The cryo rejoin cooldown applies per outpost. Arrivals spawn as assistants in a free, anchored resident cryopod on claim ground, with their headset bound to the outpost's comms network. Residents pass every `allowed()` check on objects on claim ground (a global `/obj/allowed` override).

**Treasury and freight** (`outpost_services.dm`, `outpost_freight.dm`). Each outpost has a `/datum/bank_account/outpost` treasury. Bank terminals on claim ground always represent it: anyone can deposit, and treasurers can withdraw. Cargo consoles on claim ground share one outpost cart and bill the treasury. `/datum/voidcrew_cargo_shuttle/outpost` reserves payment and market stock up front, then delivers crates to a Freight Receiving deck. That deck is an `outpost_hangar` template loaded into its own turf reservation and reached as an extra elevator floor (`OUTPOST_MAX_BERTHS + 1`). Anything left on the deck is exported to the treasury on departure. Failures refund reservations.

**Service-site ownership.** `get_outpost_from_atom()` resolves claim ground: build bounds, hangar berths and the freight deck. A docked ship always wins over its host. `get_service_site()` / `same_service_site()` are the shared "which ship or outpost is this machine on" API. Cameras (outpost-local network), holopads, comms, NTnet circuits, nanite clouds, the materials market, survey consoles (offline archive mode) and R&D consoles all use it.

**Shared research** (`outpost_research.dm`, `outpost_relay.dm`, `outpost_home_management.dm`). A ship R&D server with its disk on claim ground can be shared. A steward invites a docked, idle ship from the console. A crew member accepts at an `/obj/machinery/rnd/server/relay` aboard their ship. The relay then exposes the outpost's techweb to that ship's machines until the link is revoked, an endpoint is destroyed, or ownership changes. The link does not end on undock. `can_link_site_techweb()` gates every techweb connection by service site.

**Shields** (`outpost_shield.dm`). `/obj/machinery/outpost_shield_generator` is built from a board unlocked by the Shuttle Shield Systems node. It must be anchored and powered inside the build bounds. Only the first operational generator holds the field; the others are cold standbys. Missiles (and assault pods) that enter the build bounds call `try_outpost_shield_intercept()`. Charge drains by damage (with a minimum toll) and recharge pauses after each hit. The tuning defines live in `_DEFINES/player_outposts.dm`.

**Raiding.** The base `/obj/structure/overmap` combat-target API (`is_combat_targetable`, `get_combat_bounds`, `combat_camera_can_view`, and related procs) lets combat consoles list raidable outposts in range, lock them and camera over the build bounds. `is_siege_shot_allowed()` on the missile launcher and pod launcher is the YELLOW exception, gated by `PLAYER_OUTPOST_YELLOW_SIEGE_ENABLED`. The overmap token is never damaged; raids only wreck the interior.

**Admin.** The `Outpost Manipulator` admin verb (`outpost_admin.dm`, tgui `OutpostManipulator`) can:
- create an outpost in a chosen or random sector, with an optional owner;
- jump to an outpost, rename it, reassign or clear its owner;
- adjust the treasury;
- set dock and resident modes and manage residents and roles;
- relink bank, cargo and cryopod services;
- revoke research links;
- delete an outpost, which is refused while ships are docked, occupants are inside or a load is in progress.

The general Overmap Manager lists player outposts but defers deletion to this tool.

**Shells** (`outpost_shells.dm`, `voidcrew/_maps/map_files/outposts/player_outpost_shell_*.dmm`):
- `/small`, "Compact Habitat" (13x17).
- `/medium`, "Waystation Frame" (21x21).

Both contain the management and construction consoles, an ore silo, a cargo console, a bank terminal, a cryopod, the arrival landmark, a power bay (APC, charged ship SMES, unanchored PACMAN) and a pre-installed north hangar elevator. `/nothing`, "Bare Claim" (21x17: a pad plus a crate of console boards), still exists but cannot be founded (see known issues).

## Key files

- `voidcrew/modules/player_outposts/player_outpost.dm`: the overmap object, founding, level load, area adoption, docking and access control, ownership, combat-target hooks, shield registry.
- `voidcrew/modules/player_outposts/outpost_deed.dm`: deed item, shell catalog UI, deed SKU.
- `voidcrew/modules/player_outposts/outpost_shells.dm`: shell templates, outpost area, arrival landmark, Bare Claim crate.
- `voidcrew/modules/player_outposts/outpost_management.dm`, `outpost_management_ui.dm`: console and per-user management panel.
- `voidcrew/modules/player_outposts/outpost_construction.dm`, `outpost_elevator_placement.dm`: construction console subclass and elevator placement.
- `voidcrew/modules/player_outposts/outpost_residents.dm`: resident admission, lobby arrival, `/obj/allowed` override.
- `voidcrew/modules/player_outposts/outpost_services.dm`: `get_outpost_from_atom()`, service-site helpers, roles, treasury, bank and cargo binding.
- `voidcrew/modules/player_outposts/outpost_freight.dm`: freight shuttle, freight berth, home bundle install.
- `voidcrew/modules/player_outposts/outpost_research.dm`, `outpost_relay.dm`, `outpost_home_management.dm`: research links, R&D relay, site-scoped techweb and remote-materials rules, survey merge.
- `voidcrew/modules/player_outposts/outpost_shield.dm`: shield generator, board and design, missile intercept.
- `voidcrew/modules/player_outposts/outpost_adverts.dm`: paid broadcasts.
- `voidcrew/modules/player_outposts/outpost_admin.dm`: Outpost Manipulator admin verb.
- `voidcrew/_DEFINES/player_outposts.dm`: costs, cooldowns, dock modes, siege toggle, shield tuning.
- `tgui/packages/tgui/interfaces/OutpostShellCatalog.tsx`, `OutpostManagement.tsx`, `OutpostManipulator.tsx`; outpost list in `ShipJoinMenu.tsx`; Broadcasts tab in `MissionBoard.tsx`.
- Integration: `voidcrew/modules/trade/outpost_hangar.dm`, `outpost_elevator.dm` (berths and elevator); `voidcrew/modules/ship_combat/` (targeting, siege exception, missile and pod intercept); `voidcrew/edits/mobs/ship_join_menu.dm`; `voidcrew/modules/cryo/`; `voidcrew/modules/cyberware/ware_registry.dm`; `voidcrew/modules/overmap/code/modules/overmap/ship_sensors.dm` (advert contacts).
- Tests: `code/modules/unit_tests/voidcrew_outpost_*.dm`, `voidcrew_player_outpost.dm`, and the bank, cargo cart and research-link tests.

## Related systems

- [[modules/trade]]: sells the deed and owns the hangar berth and elevator stack that outposts reuse. The freight deck is the same hangar template.
- [[modules/overmap]]: the outpost is a `/dynamic` object loaded through `spawn_dynamic_encounter` with its own tenant class. Helms list adverts and scanned outposts.
- [[modules/ship_combat]]: the targeting stack accepts raidable outposts. Missiles and pods can siege under the YELLOW exception. The shield generator board sits on the shuttle shields node.
- [[modules/shuttle]]: the construction console is a subclass of the ship construction console. Survey consoles on claim ground act as archives.
- [[modules/cargo]]: outpost cargo consoles and bank terminals bind to the treasury. Freight uses the voidcrew cargo shuttle datum.
- [[modules/cryo]]: resident cryopods are arrival points. Cryo sets a per-outpost rejoin cooldown and strips residency.
- [[modules/research]]: outpost R&D servers share their techweb with docked ships through relays.
- [[modules/missions]]: the Mission Board hosts the Broadcasts tab for live adverts.
- [[modules/cyberware]]: the Registry uplink implant opens management remotely.
- [[modules/comms]] and [[modules/holopads]]: resident headsets bind to the outpost's comms, and the outpost counts as a holopad site.
- [[plans/outpost-services-market]]: the in-flight design for the next layer (decks, ship bay, fees, commodities). None of it is on master yet.

## Status & known issues

- Status: `alpha`. The whole services layer arrived in one squash (2026-09-07) and has unit-test coverage. TODO: needs human input on how much of the resident, freight and research loop has been playtested live.
- [ ] The Bare Claim shell is unreachable. The catalog hides it, `found()` and the admin tool only accept small or medium, and `install_home_bundle()` would reject it anyway (no consoles, elevator, cargo, bank or cryopod). TODO: needs human input on whether to delete it or rework it.
- [ ] Each outpost claims a whole-level slot (`MAP_TENANT_CLASS_OUTPOST`) plus a hangar-sized freight reservation, and there is no ownership cap. Many outposts means many z-levels.
- [ ] Global overrides live in this module and affect the whole game: `/obj/allowed` (residents pass access on claim ground), `/mob/living/Login` (owner mind resync), and `remote_materials` `check_z_level`, `can_use_resource` and `attempt_insert` (RCDs may use any silo on any z; other machines must share a service site). Look here when access or silo behaviour surprises you.
- [ ] `abandon()` clears ownership, stewards, treasurers and clearance, but keeps the `residents` list, so former residents keep door access on an unowned claim. TODO: needs human input on whether that is intended.
- [ ] Advert entries are snapshots. A rename during a live advert keeps the old name until it lapses.
- [ ] The combat console banner still reads "WEAPONS DISABLED IN YELLOW" when the siege exception makes launchers ready. The launcher ready flags are correct; the banner only shows zone policy.
- [ ] Hangar elevator placement is free (no silo draw).
- [ ] Total power loss also kills the construction console (`attack_hand` returns on NOPOWER). Recovery means hand-feeding the PACMAN.
- [ ] The shield generator links by z-scan (`link_to_outpost()`), not `get_outpost_from_atom()`. That works because an outpost owns its whole level, but it would break if outposts ever shared a level.
- Last meaningful change: 2026-09-16 (freight berth reservation now names its requester). Earlier: 2026-09-14 RCD silo access across z-levels, and docked hulls exempt from derelict clocks. 2026-09-07 squash: residents, stewards and treasurers, treasury, freight, research relays, shields, Registry uplink, Outpost Manipulator; SQL deed persistence and the one-per-ckey rule removed.

## Ideas / future work

- Cross-round persistence: serialize the built outpost with `write_map()` at round end (structures only, no loose items, to protect the extraction economy) and reload it through `found()`. This was the core intent of the old `outposts` stub.
- Owner-stocked vendors, docking fees and paid services (refuel depot, refinery, long-range scanners) that other crews pay into the treasury. See [[plans/outpost-services-market]].
- Capture of owned claims by force (a crew docks and contests the outpost), tied to red-zone PvP. Today only vacant claims can be claimed.
- Outposts as mission objectives: build or defend one, or raid an NPC-built one.
- Defense turrets for raidable outposts, alongside the shield generator.
- Red-zone deeds at the black market: cheaper, always raidable.

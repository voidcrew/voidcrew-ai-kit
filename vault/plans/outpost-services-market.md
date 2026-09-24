---
name: Plan — Outpost services market
description: Turn player outposts into player-run service hubs — owner-added decks, ship bay with hull registry (save/rebuild your ship), per-deck access + docking fees, paid room templates, and passive commodity production with NPC staff
type: plan
status: draft
related: [modules/player_outposts, modules/trade, modules/overmap, modules/shuttle, modules/colosseum, modules/cloning, Economy-audit]
created: 2026-09-16
---

# Plan: Outpost services market

> Outpost owners sell useful things to other crews: a safe bay to park in, a registry that can rebuild your ship after it dies, cloning, a stocked clinic, materials and goods. Everything is gated by the owner's access rules and paid into the outpost treasury.

Branch: `feature/outpost-services` (fast-forwarded to `master` @ `a5b95657a67` on 2026-09-21; all file:line anchors below were taken at `26e1ac0eff4` and re-verified unchanged at `a5b95657a67`). Nothing is implemented yet; this doc is the discussion base. Every "exists today" claim below was verified against that checkout on 2026-09-16.

---

## 0. What exists today (the seams we build on)

The [[modules/player_outposts]] doc predates the module as it now stands (it landed with #123 on 2026-09-07, 16 files, 3.6k lines). The pieces that matter here:

| Need | What already exists | Anchor |
|---|---|---|
| Money on the outpost | `/datum/bank_account/outpost` ("<name> Treasury"), `deposit_from` / `withdraw_to`, `treasurers` delegation, bank terminal + cargo console bound to it | `outpost_services.dm:53-127` |
| Docking access | `dock_mode` OPEN / REQUEST / LOCKDOWN, `approved_ships`, `banned_ships`, `pending_dock_requests`; owner approves at the management console and the approach auto-resumes | `player_outpost.dm:674-723` |
| Docking fee | **none anywhere** (grep-verified) | — |
| Extra floors | The hangar elevator is a *teleporter between 3×3 alcoves keyed by integer floor id*, not a z-mover. Berths are independent turf reservations (63×55 hangar template each). Freight Receiving is already a non-berth extra floor added with ~7 lines | `outpost_elevator.dm:157-187`, `outpost_freight.dm:240-276` |
| Floor access | **none** — `ui_act("goto")` only checks the floor exists and you're in the alcove | `outpost_elevator.dm:127-151` |
| Ship ↔ outpost consent | Research relay: outpost proposes, ship-side approves | `outpost_relay.dm:17-28,110` |
| Build envelope | Construction console pinned to one rect on one z by `is_turf_buildable()`; the camera eye itself has no z lock | `player_outpost.dm:450-457` |
| Service site | `contains_service_turf()` = build region ∪ freight berth ∪ berths; silo/research/resident access all key off it | `outpost_services.dm:22-45` |
| Map save | `/proc/write_map()` emits TGM for a rect: turfs, pipes (dir/layer/colour), cables, doors, machines (presence + anchored), docking ports (incl. `shuttle_id`, dims). Drops container contents, `component_parts`, carbons. Takes an `obj_blacklist` typecache. Returns a string; nothing retains it | `code/modules/admin/verbs/map_export.dm:199-332` |
| Map load from string | `/datum/parsed_map/New()` accepts text, not only a file | `reader.dm:182-184` |
| Loading a ship | `SSshuttle.create_ship()` → `load_template()` requires exactly one mobile port (exported hulls have one); spawns at a green-zone square | `subsystem/shuttle.dm:61-166`, `code/.../shuttle.dm:970-1022` |
| Ship identity | **none durable**: names aren't unique, `ship_team` is emptied on abandon and may be recreated on claim; only `WEAKREF(ship)` + ckey snapshots survive | `ship.dm:1057-1096, 1379-1418` |
| Cloning | `/obj/machinery/cloning_vat` (pre-paid, mind-bound, 12-min growth); no clonepod, no body storage | `voidcrew/modules/cloning/cloning_vat.dm` |
| Residents | `residents` / `stewards` / `treasurers`, cryopod arrival via `join_outpost()`, password + block list | `outpost_residents.dm` |
| Passive income | **none** — every `adjust_money()` in voidcrew is event-driven | survey §10.1 |
| Per-outpost tick | `process_home_services()`, 5-second `TIMER_LOOP`, treasury in scope, does almost nothing | `outpost_relay.dm:7-11` |
| Placement UX | Plan → green/red overlay → rotate → confirm → stamp (elevator kit) | `outpost_elevator_placement.dm` |
| Multi-z | The Colosseum mints **real z-levels** (`add_new_zlevel` + `ZTRAIT_UP/DOWN`), not reservations. Z-levels can't be deleted; ceiling 24 with 2 budgeted for "colosseum, ruins, headroom" | `colosseum_site.dm:313-324`, `voidcrew/edits/config.dm:26-63` |

**Two corrections to the brief:** (1) copying the Colosseum for owner-added levels would burn a permanent z-level per level per outpost, which is not survivable; the berth pattern (independent reservations + elevator teleport) already gives "levels" for free and is the only one proven in production. (2) The "colosseum visual bugs" are the plane-offset path (`hud.dm:315-321`, only the Colosseum raises `max_plane_offset`) and the total absence of a cordon on its z. Neither applies to reservation-backed decks.

---

## 1. Design principles

- **Decks, not z-levels.** Every owner-added level is a turf reservation reached by the elevator, like a berth. No `ZTRAIT_UP/DOWN`, no stairs, no openspace. Verticality is fiction sold by the elevator UI.
- **The owner sells, the visitor consents.** Any charge to a visiting ship's account requires an explicit approval on that ship's helm. Owner-side approval alone never debits anyone.
- **Structure and fixtures, never items.** The hull registry saves geometry, and optionally machinery. Loot, tools, container contents, silo stock and bodies are never duplicated by any outpost service.
- **One save, one rebuild.** A blueprint is consumed by its rebuild, which is only allowed once the original is gone or abandoned and which retires the original. No duplicates, no farms.
- **Bounded.** Hard caps on decks per outpost, registry entries, commodity stock and NPC staff; all as defines in `voidcrew/_DEFINES/player_outposts.dm`.
- **Keep UIs terse.** Labels, controls, status text. Instructions go to the wiki.

---

## 2. Decks (the foundation)

A **deck** is one owner-added level. Datum `/datum/outpost_deck` on the outpost (`decks[]`, capped at `OUTPOST_MAX_DECKS = 5`):

- `reservation` (`request_turf_block_reservation(w, h, 1)`), `bottom_left`, `template` (or null for blank), `name`, `kind` (blank / template id), `area` (its own instance of a new `/area/voidcrew/player_outpost/deck` so it has an APC and power like the main claim), `alcove_turfs` (3×3 in `block()` order, mapped by `outpost_elevator_alcove` landmarks exactly like berths), `panel`, `access_policy` (§3), `floor_id`.
- Floor ids: berths use 1..6, Freight is `OUTPOST_MAX_BERTHS + 1`; decks take `OUTPOST_MAX_BERTHS + 2 + index`. Elevator `floors[]` gains one entry per deck ("Deck 2: Clinic"); `get_floor_alcove()` gains a branch. That is the whole elevator surface — the freight berth proved it.
- **Build envelope becomes a list.** `build_bounds` (one rect on one z) becomes `build_regions[]` of `{z, x1, y1, x2, y2, area}`: main claim + every deck. `is_turf_buildable()`, `contains_site_turf()`, `contains_service_turf()`, `adopt_built_turfs()` and the missile approach test all iterate it. This single change unlocks the construction console, the ore silo and research on every deck.
- **Construction console up/down.** Two buttons on the outpost construction console cycle the drone eye between regions (teleport the eye to the region's arrival tile; the camera eye has no z restriction, only `can_move_to`). Player-facing label: "Deck ▲ / Deck ▼".
- **Blank decks** ship as a plating pad with the alcove, a starter APC + SMES + cable stub (the Bare Claim precedent), sizes Small 15×15 / Medium 25×25 / Large 35×35. Cheap: credits + sheets from the outpost silo.
- **Lifecycle.** Decks are permanent for the round like the outpost itself (no unload). Demolish = owner action: eject occupants to the concourse (existing `eject_occupants()` pattern), release the reservation, refund nothing.
- **Power.** Each deck has its own area and APC; the owner runs it like any room. Templates ship powered; blank decks ship with a charged starter SMES.

Budget: a reserved level is ~230×230 usable and packs ~9.4 hangar hulls (measured, `code/__DEFINES/shuttles.dm:64-70`). Five 25×25 decks ≈ one hangar. Ten outposts fully built out ≈ one extra reserved level, which does count against the 24-z ceiling. Add a fleet-wide `OUTPOST_MAX_DECK_TILES` guard so a full server can't mint more than one extra reserved level for decks.

---

## 3. Access control and docking fees

**Per-deck access policy** (elevator ride to that floor). Enforced in `ui_act("goto")` where nothing is enforced today:

| Policy | Who may ride there |
|---|---|
| `OWNER` | founder, stewards, owner-crew ships' crews |
| `RESIDENTS` | above + residents |
| `DOCKED` | above + crews of any ship currently docked (approved or open) |
| `PUBLIC` | anyone physically in the outpost |
| `LISTED` | above `RESIDENTS` + ships on this deck's own allow list |

The **concourse (floor 0) gets a policy too**, so a ship may be granted the ship bay and nothing else. Two invariants: you may always ride to your own ship's berth; ejections (berth release, deck demolition) always land on the concourse regardless of policy. Per-ship grants live on the existing `approved_ships` entry as a set of floor ids, managed from the management console's Docking tab ("Berths only" / "+ Ship Bay" / "+ Clinic"…).

**Docking fees.** Per berth kind: `dock_fee_hangar`, `dock_fee_ship_bay` (credits, owner-set, 0 = free; owner-crew ships exempt). Flow:

1. Helm dock picker already renders `get_dock_description()` verbatim → "Waystation Foo (hangar berth · 500 cr)". Free display.
2. On the dock attempt `get_docking_denial()` sees a fee with no matching consent → records `fee_quotes[ship] = amount`, returns "docking fee 500 cr — approve at the helm". Ship holds position exactly as REQUEST mode does today.
3. Helm `ui_data` gains `feeQuote {outpost, amount, ref}`; an **Approve fee** button (captain/management only, same gate as undock) stores `fee_consents[outpost] = amount` on the ship and re-fires `overmap_object_act()` like `approve_dock_request()` does.
4. Charge happens once, after `allocate_berth()` succeeds and before `dock()`: `ship_account.adjust_money(-fee, "Docking: <outpost>")` then `treasury.adjust_money(+fee, "Docking fee: <ship>")`; if `dock()` refuses, refund. Consent is keyed by amount, so a fee change invalidates it. REQUEST mode and fees compose: owner approval first, then the quote.
5. Approval only for now: no auto-pay toggle (decided 2026-09-21; can be added later if regulars find it tedious).

No new subsystem, no signal plumbing: this reuses the hold-position/auto-resume loop and the `*_denial()` house pattern (advert purchase is the closest template).

**Per-person fees** (charged to the visitor's ID account, not the ship account) cover services a walking player uses:

- **Deck access fee**: an owner-set price per deck, shown on the elevator floor button ("Deck 2: Cloning Bay · 300 cr"). Clicking a priced floor is the consent; the elevator charges the rider's ID account at ride start and refuses the ride if it can't pay. Riders already on that deck ride back to the concourse free.
- **Service fees**: per-machine prices for outpost-hosted services, starting with **per-pod cloning** (charged when a visitor imprints themselves into a vat on the outpost's deck). Machines resolve their outpost through `get_outpost_from_atom()` and read the price from it, so a fee is set once per outpost, not per machine.

**All prices live in one place: a Pricing tab on the outpost management console** (owner + treasurers). Dock fees (hangar, ship bay), registry fees (per tier), per-deck access fees, per-service fees (cloning pod first), later dispenser prices. Every charge logs to the treasury's transaction history with the payer's name. Nothing else in the game sets outpost prices.

---

## 4. Ship bay

A **ship bay** is a berth kind, not a persistent deck: bought once as an upgrade (counts as one deck slot), it adds `OUTPOST_SHIP_BAY_SLOTS = 2` bay berths beside the six hangar berths. Each is an ephemeral reservation loaded from a new `outpost_ship_bay.dmm` (same 63×55 envelope and 56×40 docking port as the hangar, so every ship that fits a berth fits a bay) and released on undock, exactly like berths today. Fixtures on the bay floor:

- **Bay construction console** — subtype of the ship construction console with `console_upgrades` set to every bit (all disks). It binds to the *docked* ship (`attempt_ship_connection()` → `berth.ship`) so its envelope is that hull and its access is that ship's crew. Because the ship is docked, `can_operate()` already passes.
- **Silo link, ship side** — on arrival the console scans the docked hull for an ore silo and links to the first one; no multitool. Needs a `remote_materials.check_z_level()` carve-out: a bay console and a silo aboard the ship in that bay are one service site.
- **Silo link, outpost side** — "Request outpost silo" on the bay console → appears on the management console → owner (or treasurer) approves → link established for the duration of that docking. Same two-sided pattern as the research relay. Owner can set a materials markup later (§6); v1 is just approve/deny.
- **Hull registry terminal** — the save/rebuild service, §5.
- Elevator floor entry "Ship Bay: <shipname>", governed by the bay's own access policy and `dock_fee_ship_bay`.

Why ephemeral like berths rather than a permanent deck (confirmed 2026-09-21): players will make a mess of the bay, and CPU on load/unload is preferred over holding it in memory. Berths already handle allocation, the 45 s arrival watchdog, release retries, occupant ejection, `COMSIG_VOIDCREW_SHIP_DOCKED` / `COMSIG_QDELETING` leak guards and unit tests; the bay reuses that lifecycle unchanged. Bay-specific state that must be torn down on release: the console's ship binding, any outpost-silo link (revoked, and the owner's approval does not carry over to the next docking), and any pending registry quote.

---

## 5. Hull registry (save and rebuild)

### What is saved — two tiers

Both tiers run `write_map()` over the docked ship's hull rectangle with `SAVE_TURFS | SAVE_OBJECTS | SAVE_OBJECT_PROPERTIES | SAVE_ATMOS | SAVE_SHUTTLEAREA_ONLY` (`SAVE_ATMOS` is required for turf `dir`/`icon_state`) and differ only in the `obj_blacklist` typecache. Items and `/obj/effect` are always blacklisted.

| Tier | Saved | Priced by |
|---|---|---|
| **Hull** (base) | turfs, walls, windows, grilles, structures (closets/tables/racks), the mobile docking port, and the *infrastructure* a hull is useless without: **all atmospherics** (pipes with layer + colour, vents, scrubbers, pumps, filters, mixers, manifolds), **all disposals** (pipes, chutes, units, outlets), cables, doors/airlocks, APCs, air alarms, light fixtures, shuttle engines/thrusters | material fraction of the structure |
| **+ Machinery** | every other `/obj/machinery` at **stock tier**: consoles, helm, SMES, generators, lathes, medical, science, vendors, cryopods, canisters, silo | per-machine material charge (sum of circuit-board + stock-part cost) |

**Everything rebuilds empty.** This is a hard requirement, not a side effect:

- Pipenet gas is never written by the exporter; new pipenets start empty.
- Turf air: strip `initial_gas_mix` from the exported turfs (the registry post-processes the TGM, or the `/turf/open/get_save_vars()` override is bypassed for registry saves), so rooms rebuild with the floor type's default air rather than whatever the crew had pumped in. Fresh hull, fresh air.
- Disposal holders, canister/tank contents, closet and crate contents, silo materials, lathe material stores, vat occupants, cryopod occupants: none are whitelisted vars, so none round-trip. Add a registry unit test that asserts zero `/obj/item`, zero disposal holders, zero moles in every pipenet and every canister after a rebuild.
- The exporter's `on_object_saved()` hooks must be **suppressed** for the registry: the ore silo's hook emits its stored materials as sheet stacks (`map_export.dm:57-67`), which would be a material duplication exploit; door and noticeboard hooks are harmless but skipped for consistency.

The infrastructure list is a typecache define (`OUTPOST_REGISTRY_INFRASTRUCTURE_TYPES`) so it can be tuned without touching the exporter. Upgraded `component_parts` are not saved in either tier (rejected for now; the side-table approach is recorded in the survey if it is ever wanted).

Stored as `/datum/hull_blueprint` on the outpost's `hull_registry[]`: `tier`, `tgm` string, `ship_name`, `source_template` type, `theme`, `upgrade_selections`, `width/height`, `saved_at`, `captain_ckey`, `ship_ref = WEAKREF(ship)`, `state` (SAVED / REBUILT). Cap `OUTPOST_MAX_BLUEPRINTS = 12` per outpost (a 56×40 hull is roughly 150 KB of TGM). Round-only, like the outpost itself; cross-round persistence is a follow-up that only makes sense once outposts themselves persist.

### Cost model (proposal)

- **Pay on save.** A crew whose ship just died has nothing, so the price is paid while they still have a ship. Save cost = tier material cost + owner's registry fee. Tier material cost is a fraction of the saved content's real build cost (`OUTPOST_REGISTRY_MATERIAL_FRACTION = 0.25` of the RCD/board cost of everything in the tier), drawn from the linked silo (the ship's own, or the outpost's if approved). The registry fee (credits, owner-set, per tier) goes to the treasury with helm-side consent as in §3 (the terminal shows the quote; the captain confirms).
- **Rebuild is free.** That is the insurance the crew paid for. Because the blueprint is consumed by the rebuild, "abandon and rebuild" is never a free repair loop: the next rebuild needs a new paid save.
- Re-saving the same ship overwrites its previous blueprint and costs again (that is how you update the snapshot after upgrading).

### The duplicate problem — proposed rules

1. **Rebuild requires the current hull to be gone or abandoned**: `ship_ref` resolves null (destroyed/despawned), or `abandoned == TRUE`. A living, crewed ship cannot be rebuilt.
2. **Rebuilding retires the derelict.** If it still exists it is flagged `retired_by_registry`: `claim_abandoned_ship()` refuses it ("hull retired"), and its despawn clock is set to now so the derelict sweep removes it at the next pass once nobody is aboard. Its `ship_account` balance transfers to the rebuilt ship. Loose loot aboard stays reachable until the sweep, which is fine because items were never part of the blueprint.
3. **One rebuild per save.** State flips to REBUILT and the entry is deleted after loading. To be covered again, the crew docks the new hull in a bay and pays for a fresh save.
4. **Only the captain may rebuild**: the ckey of `claimed_captain` (else `acting_captain`) at save time, stored as `captain_ckey`. It is a ckey check, so the captain may be in a new body. The rebuilt ship's team is seeded with the captain, who is granted captain management; the rest of the crew rejoin through the normal join password / invite paths. A save requires a captain to exist.

Net effect of the cheese path (save, deliberately abandon, rebuild): the crew paid for the save, receives a copy with no items and no silo stock, loses the original, and has spent their blueprint. That is a paid refit, not a duplicate. Two different crews saving the same hull class both get their own entry, so "multiple of the same ship" is fine.

### Rebuild mechanics

- Requires an empty ship bay at this outpost and the requester standing at its registry terminal (so the owner's deck access policy applies to the service).
- `/datum/map_template/shuttle/voidcrew/blueprint` built from the stored text (`parsed_map` accepts a string). A `create_ship_at_dock()` variant of `create_ship_impl()` spawns the overmap ship on the outpost's tile and hands `action_load()` the bay's stationary port as `dest_dock` instead of a green-zone square. `setup_from_template()` seeds a fresh `ship_account`; the retired derelict's balance is added if it existed.
- The blueprint hull has no `/obj/modular_map_root` markers (roots delete themselves after stitching), so it loads as a fixed hull; `upgrade_selections`/`theme` are recorded for the shop's info only.
- Name: original ship name (rename cooldown still applies afterwards).

### Things to verify during implementation

- `write_map()` on `smoothing_flags` atoms skips `icon_state`; rebuilt walls rely on re-smoothing — confirm on load.
- Airlock `id_tag`/`req_access` round-trip (they're in the whitelist) and `clear_door_access()` on the new ship.
- `tgm_encode()` strips `{ } " ; ,` from strings; ship names with those characters are sanitized for the blueprint only.

---

## 6. Deck templates and annex rooms

**Templates** (`/datum/outpost_deck_template`: id, name, dmm, size, credits, materials, later commodities) purchased from a new management console tab. First set:

| Template | Contents | Why |
|---|---|---|
| Ship Bay (upgrade) | adds 2 bay berths (§4) | the anchor service |
| **Cloning Bay** (first, decided 2026-09-21) | 6 cloning vats, scanner, morgue trays | die anywhere, wake here, walk to the ship bay. Priced two ways from the Pricing tab: a deck access fee at the elevator and/or a per-pod fee when a visitor imprints into a vat |
| Clinic | stocked medbay: sleeper, surgery table, chem dispenser, medkit racks, cryo tube | full-service medical for visitors |
| Workshop | autolathe, protolathe, techfab, R&D relay slot, silo terminal | material services, pairs with the outpost silo approval |
| Dormitory | 8 resident cryopods, lockers | raises resident capacity; the respawn entry point for the owner's people |
| Warehouse | crate pads, freight lift alcove, raises commodity cap (§7) | storage |
| Blank S/M/L | plating + power | hand-build anything |

Later: Armory (produces armaments, §7), Hydroponics (provisions/medical botanicals), Cantina/Market (owner-stocked vendors selling into the treasury — the old wishlist item), Brig, Mining deck (§7, one per outpost).

Each template `.dmm` is authored under `voidcrew/_maps/map_files/outposts/decks/` with the elevator alcove landmarks, a `player_outpost_arrival`-style deck landmark and a power bay; the dmm-mapping skill and merge-sim tooling apply. Duplicates allowed (two Cloning Bays) within the deck cap.

**Annex rooms on the main level** (the "place a weapons bay where you like" request): generalize `outpost_elevator_placement.dm` from one hard-coded kit into "stamp template T at the cursor": plan → footprint overlay → confirm → obstruction sweep → `template.load()`. No rotation (the loader has none; author 2–4 orientations where it matters). Annex rooms live inside `build_bounds` on the main z, cost materials + credits, and need no elevator entry. This is the cheaper way to add small production rooms (§7) without spending a deck slot; decks are for things that need their own footprint or their own access wall.

---

## 7. Commodities, production and NPC staff

The most open part; proposed v1 keeps it abstract and bounded.

- **Commodities** are per-outpost counters: `ARMAMENTS`, `MEDICAL`, `ORE`, `PROVISIONS`, `DATA`. Cap `OUTPOST_COMMODITY_CAP = 100` each, +100 per Warehouse deck. Shown on the management console.
- **Production sources** are decks or annex rooms with a `/datum/outpost_production` (kind, base rate per minute, staff slots). They run from `process_home_services()`: every tick, `rate × staffed/slots × powered` accrues; nothing accrues unpowered or unstaffed.
- **Staff** are hired NPCs: `/mob/living/basic/outpost_worker`, a reskin of `outpost_trader` (static, no `ai_controller`, godmode off but `outpost_property`-protected in green zones, killable in yellow/red raids). Hiring costs a lump sum; wages drain the treasury per minute; unpaid staff stop working. Staff count is capped per room and per outpost. Players can also fill a slot by standing at the room's work console ("clock in") for a higher rate — a real job for residents.
- **Sinks**: (a) templates and annex rooms cost commodities as well as credits/sheets once §7 lands; (b) each production room has a **dispenser** that converts units into real goods on demand: Armory → weapon/ammo crates from a fixed list, Clinic stock → medkits/chems, Ore → sheets into the outpost silo, Provisions → food crates; (c) visitors buy from the dispenser at owner-set prices (the market), paid from their ID account into the treasury.
- **NPC cargo runs**: "Dispatch courier" spends N units of a commodity, starts a timer (zone-scaled), rolls risk by zone band (green safe; red can lose the shipment), and pays credits to the treasury on success. v1 is a timer; v2 puts a real `/obj/structure/overmap/ship/npc` courier on the map that other crews can rob, using the existing NPC-ship AI.
- **Mining deck** (one per outpost): a large reservation of asteroid rock with regenerating ore vents; NPC miners produce `ORE` units; players can mine it by hand too. Regeneration on a long timer keeps it from being infinite per minute.
- **Raids** are the risk side: stock lives on the outpost, and a red/yellow siege that wrecks a production room halts it until rebuilt; the Warehouse's stock is destructible.

Economy note for [[Economy-audit]]: this is a new faucet of materials and goods from time. Upkeep (wages, power), caps, and zone-scaled risk are the sinks; tune rates so a fully staffed outpost yields on the order of one cargo order per 10 minutes, not a free lathe.

---

## 8. Limits (proposed defines)

| Define | Value | Why |
|---|---|---|
| `OUTPOST_MAX_DECKS` | 5 | user's number; ship bay upgrade counts as one |
| `OUTPOST_SHIP_BAY_SLOTS` | 2 | two crews can use the registry at once |
| `OUTPOST_MAX_BLUEPRINTS` | 12 | memory bound on TGM text |
| `OUTPOST_MAX_DECK_TILES` (fleet-wide) | ~45 000 | keeps decks to at most one extra reserved z-level server-wide |
| `OUTPOST_MAX_STAFF` | 8 | mob count |
| `OUTPOST_COMMODITY_CAP` | 100 (+100/warehouse) | stock bound |
| `OUTPOST_REGISTRY_MATERIAL_FRACTION` | 0.25 | save cost |
| `OUTPOST_DOCK_FEE_MAX` | 5 000 | owner can't set absurd fees |

---

## 9. Execution phases

Each phase: compile (`dm.exe`), unit tests via `tools/run_unit_tests_local.sh` (compare against the ~24-failure baseline), a headless smoke where practical, then a **human playtest** before the next phase starts. Nothing here can be called fixed or done without that playtest.

1. **Decks foundation.** `/datum/outpost_deck`, build-region list, elevator floor entries + `get_floor_alcove()` branch, blank deck templates S/M/L, per-deck area + APC, management tab "Decks" (buy blank / demolish / rename), construction console Deck ▲▼. Tests: allocate/demolish deck, build on a deck, silo reachable on a deck, cap enforced, no reservation leak on demolish.
2. **Access + fees.** Per-floor policies incl. concourse, per-ship floor grants, elevator enforcement, Pricing tab on the management console, dock fee quote → helm consent → charge → treasury, refund on refused dock, fee change invalidates consent, per-deck access fee at the elevator (ID account). Tests: ride refusals, exemption for owner crew, charge exactly once, no charge without consent, elevator refuses an unpaid priced ride, free ride back to the concourse.
3. **Ship bay.** Bay template dmm, bay berth kind in `allocate_berth()`, bay construction console (all upgrades, binds to docked ship), ship-silo auto-link, outpost-silo request/approve. Tests: bay allocation/release, console binds to the right ship, silo link cleared on undock.
4. **Hull registry.** Save with the two tiers (blacklist typecaches, suppressed `on_object_saved`, turf gas stripped), blueprint datum, cost + consent, captain-only rebuild into an empty bay via `create_ship_at_dock()`, retire rules, account transfer, blueprint consumed on rebuild. Tests: round-trip a test hull per tier (turf/pipe/disposal/cable/door/port counts equal, zero items, zero disposal holders, zero moles in pipenets and canisters, zero silo sheets, machine count matches tier), rebuild refused while the original is crewed, refused for a non-captain ckey, second rebuild refused, derelict retired and unclaimable.
5. **Cloning Bay + annex rooms.** Cloning Bay dmm first, per-pod cloning fee wired to the Pricing tab; then Clinic, Workshop, Dormitory, Warehouse; generalized stamp-a-template placement on the main level. Tests: each template loads with alcove + power landmarks (map-contract test like `colosseum_map_contract`), vat charges the visitor once and refuses when unpaid, placement validity, obstruction sweep.
6. **Commodities + staff.** Counters, production datums on the tick, worker mob, wages, dispensers, courier timer, mining deck. Tests: accrual math, unpowered/unstaffed = zero, caps, dispenser conversions, wage stop.

Phases 2 and 3 are independent of each other and could run in parallel worktrees once phase 1 lands. Phase 4 needs 3. Phase 6 needs 5 for the production rooms but its counters could start earlier.

---

## 10. Decisions log

Settled 2026-09-16 / 2026-09-21:

1. **Registry economics**: pay on save, free rebuild, one rebuild per save, original retired. (Briefly reconsidered, then confirmed.)
2. **Captain only** may rebuild (ckey of the captain at save time).
3. **Two save tiers**: Hull (including all atmospherics and disposals, everything empty) and + Machinery (stock tier). No part tiers for now.
4. **Ship bay is ephemeral** (berth lifecycle: timers, undock signals, release). CPU over memory.
5. **Concourse has its own access policy**; a ship can be granted only the bay.
6. **Fees are approval-only** on the helm; no auto-pay for now.
7. **Cloning Bay is the first template**, priced per deck access and/or per pod. All pricing lives on the management console's Pricing tab.
8. **Annex rooms stay in scope** (phase 5).
9. Player-facing term is **Deck**.

Still open (not blocking phases 1–5):

- **Commodity list** and the first production rooms (Armory, Hydroponics, Mining) for phase 6.
- **NPC couriers**: abstract timer v1 vs real overmap couriers.

---

## Related

- [[modules/player_outposts]] — the module being extended (doc predates the current code)
- [[modules/trade]] — hangar berths/elevator (`outpost_hangar.dm`, `outpost_elevator.dm`) reused as the deck transport
- [[modules/shuttle]] — construction console, ship templates, docking; hull registry rebuilds through `SSshuttle`
- [[modules/overmap]] — turf reservations, derelict sweep, ship abandonment ladder the retire rule hooks into
- [[modules/cloning]] — cloning vats used by the Cloning Bay template
- [[modules/colosseum]] — the multi-z approach explicitly *not* taken here
- [[Economy-audit]] — commodities are a new faucet; sinks listed in §7

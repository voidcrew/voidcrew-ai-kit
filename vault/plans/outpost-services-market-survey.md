# Player Outposts — code survey for the "services market" design

Checkout surveyed (read-only, nothing modified):
branch `feature/outpost-services`,
HEAD `26e1ac0eff4` ("Merge pull request #382 from voidcrew/feature/trader-outpost-management").
Working tree clean at survey time.

Paths below are relative to that checkout root unless absolute.
**VERIFIED** = read in the live file. **INFERENCE** = my reading, flagged as such.

---

## 0. Headline corrections to the brief's assumptions

1. **The whole `player_outposts` module is ~9 days old, not 2026-07-15 material.**
   `git log --diff-filter=A -- voidcrew/modules/player_outposts/player_outpost.dm`
   returns exactly one commit: `9ce5d954c2e` (2026-09-07, "Vestiges, Zone Economy,
   and the Roguelite Overmap (#123)"). The Obsidian doc predates the module's
   existence in this branch's history. Only four later commits touch it (§2).

2. **An outpost bank account ALREADY EXISTS.** `/datum/bank_account/outpost`
   ("<name> Treasury") — `voidcrew/modules/player_outposts/outpost_services.dm:53,67-72`.
   It is spent from (adverts, cargo), deposited to, delegated (`treasurers` list),
   and admin-adjustable. Design goal (c) does not need to invent an account; it
   needs a *charge path* into it.

3. **No docking fee, toll or rent of any kind exists.**
   `grep -rni "docking fee|dock_fee|landing fee|berth_fee|toll|rent"` over `voidcrew/`
   returns zero relevant hits. Docking access control exists (open/request/lockdown
   + ban list); money is not part of it.

4. **PR #382 is NOT about player outposts.** It is an *admin* panel for **trader**
   outposts, and its follow-up commit `952bb5cace8` explicitly *removes* player
   outposts from that panel. See §2.

5. **A "second z-level per outpost" is blocked at the map-zone layer as written.**
   `voidcrew/datums/map_zones.dm:48-50` (comment above the slot register):
   > "Slots are keyed to z_levels[1]. Every voidcrew map zone is single-z by design
   > (planets dropped their cave level; encounters never had one), and a multi-z
   > zone would need the register moved onto /datum/space_level."
   The cheap path for extra levels is **turf reservations + elevator floor ids**,
   which is exactly how hangar berths and the freight receiver already work (§3).

6. **The elevator already carries a non-berth extra floor.** Freight Receiving is
   floor id `OUTPOST_MAX_BERTHS + 1`, implemented purely by overriding
   `get_floor_alcove()` — `voidcrew/modules/player_outposts/outpost_freight.dm:262,273-276`.
   Working precedent for design goal (b).

7. **There is already a two-sided "outpost offers / ship crew accepts" consent
   protocol**: the research relay (`outpost_relay.dm`). Closest existing shape to
   "outpost quotes a fee, ship side approves, account is charged" (§6).

8. **A runtime map exporter DOES exist** (`/proc/write_map`, TGM output) — contrary
   to the usual assumption that this fork has none. It captures far less than a
   full ship though; see §5 for the exact loss list.

---

## 1. `voidcrew/modules/player_outposts/` — file-by-file

16 `.dm` files + `icons/outpost.dmi`. All included in `tgstation.dme:7215-7230`
(plus `voidcrew/_DEFINES/player_outposts.dm` at `tgstation.dme:6702`).

| File | Lines | What it does |
|---|---|---|
| `player_outpost.dm` | 778 | The overmap object: founding, z-level load, build bounds, area adoption, docking access control, abandon/transfer |
| `outpost_management_ui.dm` | 339 | `/datum/player_outpost_management_ui` — the tgui panel (data + act) |
| `outpost_admin.dm` | 320 | `ADMIN_VERB(outpost_manipulator …)` + `/datum/outpost_manipulator` tgui |
| `outpost_freight.dm` | 298 | `/datum/voidcrew_cargo_shuttle/outpost` cargo ferry, freight berth, `install_home_bundle()` |
| `outpost_elevator_placement.dm` | 298 | Construction-console workflow to plan/rotate/stamp the hangar elevator kit |
| `outpost_relay.dm` | 295 | `/datum/outpost_research_link` — outpost↔ship research sharing with two-sided consent |
| `outpost_shield.dm` | 239 | `/obj/machinery/outpost_shield_generator` — absorbs siege missile damage |
| `outpost_deed.dm` | 222 | `/obj/item/outpost_deed`, `/datum/outpost_shell_catalog_ui`, `/datum/shop_sku/outpost_deed` |
| `outpost_residents.dm` | 204 | Resident roster, cryopod arrival (`/mob/dead/new_player/proc/join_outpost`) |
| `outpost_services.dm` | 142 | `get_outpost_from_atom()`, treasury, bank terminal + cargo console binding, silo z-gate |
| `outpost_construction.dm` | 112 | `/obj/machinery/computer/camera_advanced/base_construction/ship/outpost` |
| `outpost_shells.dm` | 81 | `/area/voidcrew/player_outpost`, `/datum/map_template/player_outpost/{small,medium,nothing}` |
| `outpost_research.dm` | 81 | Service-site research gating + `remote_materials.check_z_level()` override |
| `outpost_management.dm` | 69 | `/obj/machinery/computer/player_outpost_management` + circuit board |
| `outpost_adverts.dm` | 61 | `/datum/outpost_advert` — paid galaxy broadcast |
| `outpost_home_management.dm` | 30 | Research server/ship option lists for the management UI |

### 1.1 The overmap object

`/obj/structure/overmap/dynamic/player_outpost` — `player_outpost.dm:20-75`.
Parent `/obj/structure/overmap/dynamic`
(`voidcrew/modules/overmap/code/modules/overmap/dynamic_object_defines.dm:1`),
`preserve_level = TRUE` (`player_outpost.dm:26`) so it never unloads.
Registry `GLOB.player_outposts` (`player_outpost.dm:19,84`).

Key vars (`player_outpost.dm:28-75`, extended in `outpost_services.dm:49-57`,
`outpost_residents.dm:1-10`, `outpost_relay.dm:3-5`):
- `founder_ckey`, `founder_name`, `founder_mind` (weakref) — ownership is by **ckey**, survives death/respawn.
- `raidable`, `founded_zone` — locked at founding from the zone band.
- `dock_mode` (`OUTPOST_DOCK_MODE_OPEN|_REQUEST|_LOCKDOWN`), `approved_ships`, `pending_dock_requests`, `banned_ships`.
- `authorized_builder_ckeys` — per-ckey construction-console access.
- `memo`, `current_advert`, `shell_template`, `build_bounds`, `arrival_turf`.
- `management_console`, `construction_console`, `outpost_area`, `area_sweep_timer`, `shield_generators`.
- `stewards` / `treasurers` (lists of `/datum/mind`), `treasury`, `freight`, `freight_berth`, `cargo_cart`, `home_bundle_installed`.
- `residents`, `resident_pods`, `resident_mode`, `resident_password`, `resident_access_revision`, `resident_clearance`, `invited_residents`, `blocked_residents`, `arrival_reservations`.
- `research_links`, `home_service_timer`.
- Inherited berth-host vars on `/obj/structure/overmap`: `berths`, `lobby_alcove_turfs`, `lobby_wall_turfs`, `lobby_panels` — `voidcrew/modules/overmap/code/modules/overmap/_overmap.dm:36-48`.

### 1.2 `found()` and `load_level()`

`found(founder, shell, outpost_name)` — `player_outpost.dm:312-350`. Snapshots the
founding ship's `ship_team.members` *before* map loading yields, calls
`load_level()`, then `sync_close_overmap_objects()`, `register_founding_crew()`,
`priority_announce`, `log_shuttle`, `message_admins`.

`load_level()` — `player_outpost.dm:357-437`. VERIFIED behaviour:
- `SSovermap.spawn_dynamic_encounter(null, FALSE, tenant_class = MAP_TENANT_CLASS_OUTPOST, tenant_owner = src)` returns `list(mapzone, reserve_dock, reserve_dock_secondary, footprint)` (`:369-375`).
- `var/datum/space_level/zlevel = mapzone.z_levels[1]` — **one z-level, index 1, everywhere** (`:377`, again at `:457` and `:484`).
- Shell centred inside the footprint rect (`:383-392`).
- `build_bounds = list(anchor_low_x, anchor_low_y, anchor_high_x, anchor_high_y)` — **the whole level** (`:411`, comment: "The claim owns the entire level").
- `outpost_area` is found by *scanning* the loaded shell block for an `/area/voidcrew/player_outpost` instance (`:419-429`) because corner tiles are `template_noop`.
- Starts the 30 s `adopt_built_turfs()` loop (`:430`; `PLAYER_OUTPOST_AREA_SWEEP_INTERVAL`, `voidcrew/_DEFINES/player_outposts.dm:12`).
- `ensure_home_services()` then `install_home_bundle()`; failure → `fail_load()` (`:433-436`).
- `home_service_timer` = 5 s loop calling `process_home_services()` (`:439`).

`MAP_TENANT_CLASS_OUTPOST` = `voidcrew/_DEFINES/planet_defines.dm:70`; its slot
capacity is **1 (whole level)** — `map_slot_capacity_for_class()`,
`voidcrew/datums/map_footprint.dm:330-335`; `map_slot_rect()` returns
`list(1, 1, world.maxx, world.maxy)` for capacity ≤ 1 (`:343-345`).

### 1.3 `build_bounds`, `outpost_area`, `adopt_turf`

- `is_turf_buildable(turf)` — `player_outpost.dm:450-457`. Requires `mapzone`,
  `target.z == mapzone.z_levels[1].z_value`, inside the `build_bounds` rect.
  **Single-z by construction.**
- `adopt_turf(turf)` — `player_outpost.dm:465-471`. Only reparents turfs whose
  current area `istype(/area/space)`; docked shuttles, ruins and anything else
  keep their own area. Uses `target.change_area(old_area, outpost_area)`.
- `adopt_built_turfs()` — `player_outpost.dm:478-494`. 30 s safety sweep over the
  whole build region, `CHECK_TICK` per turf, skips space turfs.
- `/area/voidcrew/player_outpost` — `outpost_shells.dm:30-40`:
  `static_lighting = TRUE`, `default_gravity = STANDARD_GRAVITY`,
  `area_flags = NOTELEPORT`, `repels_megafauna = TRUE`, deliberately **not**
  `UNIQUE_AREA` so each shell load instantiates its own area.

**Assessment for (a)/(b):** the build envelope is a single flat rect on one z. A
saved ship structure rebuilt "in a ship bay" would have to live either inside
`build_bounds` on that z (competes with the owner's own build space, and
`adopt_turf` would try to swallow it) or in a **separate turf reservation**, which
is what berths already do and what keeps the area/lighting/power story clean.

### 1.4 Dock modes, access control, ban lists

`ship_act()` — `player_outpost.dm:582-672`. Order of operations (VERIFIED):
1. reject if `acting.is_interdicted`, if `concerned` (traffic lock), if `!loaded`;
2. `get_docking_denial(acting)` — the access gate;
3. `concerned = TRUE`, `acting.state = OVERMAP_SHIP_ACTING`;
4. pick a dock: `acting.shuttle.port_destinations` (survey-console override) → else
   size gate against `RESERVE_DOCK_MAX_SIZE_LONG/SHORT` (56/40,
   `voidcrew/_DEFINES/shuttles.dm:10,12`) → else **if `has_hangar_elevator()` →
   `allocate_berth(acting)`**, otherwise the two padded reserve docks with
   `reset_free_reserve_docks_for()`;
5. `acting.dock(src, dock_to_use)`; a returned string means refusal.

`get_docking_denial()` — `player_outpost.dm:674-695`:
- `banned_ships[acting]` → refuse in all modes.
- `is_owner_crew_ship(acting)` → always allowed.
- `OPEN` → allow. `LOCKDOWN` → refuse. `REQUEST` → allow if in `approved_ships`,
  else queue `pending_dock_requests[acting] = world.time`, `notify_owner(...)`,
  `management_console?.on_dock_requests_changed()`, and return
  "docking clearance requested. Hold position."
- `OUTPOST_DOCK_REQUEST_TIMEOUT` = 2 MINUTES (`_DEFINES/player_outposts.dm:33`).

`approve_dock_request()` — `player_outpost.dm:697-706`. On approve it
**auto-resumes the approach**: `requester.overmap_object_act(null, src)` if the ship
is still parked, still flying, still, not interdicted. `deny_dock_request()` at
`:708-711`, `prune_dock_requests()` at `:713-723`. Approval is dropped on undock:
`approved_ships -= ship` in `on_ship_undock_complete()` (`outpost_services.dm:129-131`).

**Assessment for (c):** this is the exact hook point. `get_docking_denial()` runs
once, synchronously, before any dock slot is claimed, and already implements
"hold position → ask the owner → owner approves → approach resumes automatically".
A fee slots in as an extra denial reason plus a charge in `approve_dock_request()`.
What is missing is **ship-side consent** — today the *outpost owner* approves and
the *ship* merely waits. Charging the ship's account on outpost-side approval alone
would be a non-consensual debit; §6 covers the patterns that do ask the payer.

### 1.5 Berths and the hangar elevator (outpost side)

`has_hangar_elevator()` — `player_outpost.dm:446-448`:
`length(lobby_alcove_turfs) && length(lobby_panels)`.
Shells ship with an elevator pre-installed. `link_interior_machinery()`
(`player_outpost.dm:497-533`) scans the loaded shell block for
`/obj/effect/landmark/player_outpost_arrival`,
`/obj/effect/landmark/outpost_elevator_alcove`, the management console, the
construction console and `/obj/machinery/outpost_elevator`, consuming the
landmarks. Alcove turfs collect in `block()` order (y-major) so the tile-for-tile
ride mapping lines up between floors (`:508-510` comment).

`/obj/machinery/outpost_elevator` and `/datum/outpost_berth` live in the **trade**
module and are shared: `voidcrew/modules/trade/outpost_elevator.dm`,
`voidcrew/modules/trade/outpost_hangar.dm`. Full detail in §3.

### 1.6 Management console + its tgui

`/obj/machinery/computer/player_outpost_management` — `outpost_management.dm:16-43`.
Relinks on `LateInitialize()` via `get_outpost_from_atom(src)` (`:30-34`), so a
rebuilt console re-binds. Circuit board at `:11-14`. Holds per-user
`/datum/player_outpost_management_ui` panels (`:26`), one per (user, console turf)
pair (`ui_interact`, `:50-64`).

tgui interface name `"OutpostManagement"` (`outpost_management_ui.dm:47`),
file `tgui/packages/tgui/interfaces/OutpostManagement.tsx`.
There is also a cyberware route: `/obj/item/organ/cyberimp/cyberware/registry_uplink`
can host the same panel (`outpost_management_ui.dm:19-27,59-63`).

**`ui_data()` fields** (`outpost_management_ui.dm:77-153`): `linked`, `outpost_name`,
`founder_name`, `memo`, `is_owner`, `has_owner`, `can_claim`, `can_manage`,
`can_spend`, `raidable`, `dock_mode`, `rename_cooldown`, `advert_cost`,
`advert_cooldown`, `advert_remaining`, `advert_denial`, `advert_error`,
`dock_requests[]`, `approved_ships[]`, `banned_ships[]`, `builders[]`,
`candidates[]`, `resident_mode`, `resident_active`, `arrival_available`,
`resident_invites`, `resident_blocked`, `residents[]`, `research_servers[]`,
`research_ships[]`, `research_connections[]`, `research_error`.
**There is no `balance` field** — the treasury balance is *not* surfaced on the
management panel today (only on the admin panel, `outpost_admin.dm:74`, and the
bank terminal).

**`ui_act()` actions** (`outpost_management_ui.dm:155-252` + `service_action()` `:291-339`):
`claim`, `invite_research`, `revoke_research`, `rename`, `set_memo`, `buy_advert`,
`set_dock_mode`, `approve_request`, `deny_request`, `ban_ship`, `unban_ship`,
`revoke_approval`, `add_builder`, `remove_builder`, `transfer`, `abandon`,
`resident_mode`, `resident_password`, `invite_resident`, `block_resident`,
`unblock_resident`, `reset_resident_access`, `add_resident`, `remove_resident`,
`delegate` (steward/treasurer toggle).

Permission layering (VERIFIED, `outpost_management_ui.dm:160-171`): `ui_status` must
be `UI_INTERACTIVE`; then `is_current_management_user(user)`; then owner-only for
`transfer`/`abandon`/`add_builder`/`remove_builder`. `can_manage()` = owner or
steward; `can_spend()` = owner or treasurer (`outpost_services.dm:59-63`).
Destructive actions go through `confirm_ownership_action()` +
`ownership_prompt_valid()` re-validation (`:254-259`) — a good template for a
"confirm this charge" flow.

### 1.7 Construction console subclass + authorized builders

`/obj/machinery/computer/camera_advanced/base_construction/ship/outpost` —
`outpost_construction.dm:19-24`, board at `:14-17`.
- `attempt_ship_connection()` rebinds by footprint (`:34-38`)
- `is_crew_member()` → `outpost.can_build(user)` (`:44-49`)
- `can_operate()` unconditional — outposts don't fly (`:52-53`)
- `find_spawn_spot()` → `outpost.arrival_turf` (`:61-64`)
- `is_in_shuttle_area(T)` → `get_area(T) == outpost.outpost_area` (`:70-71`)
- `can_move_to(T)` / `can_build_at(T)` / `check_expansion_dimensions()` → `is_turf_buildable(T)` (`:76-92`)
- `expand_shuttle_to_turf(T)` → `outpost.adopt_turf(T)` (`:84-88`)
- Shuttle-only features stubbed off: `connect_to_shuttle()` (`:40-41`), `reset_fans()`
  (`:97-100`), `relocate_docking_port()` (`:102-105`), `cleanup_deconstructed_turfs()`
  (`:94-95`); `attack_hand()` skips the ship UI and drops straight into drone mode (`:109-111`).

`can_build(user)` — `player_outpost.dm:190-194` (owner or ckey in
`authorized_builder_ckeys`). Builders are seeded at founding from the ship roster
(`register_founding_crew()`, `outpost_residents.dm:14-22`) and edited with
`add_builder`/`remove_builder`.

**Elevator placement is the model for "paid room templates"** —
`outpost_elevator_placement.dm`. Three drone actions added in
`populate_actions_list()` (`:30-34`): `elevator_plan`, `elevator_rotate`,
`elevator_confirm`. Live client-image blueprint overlay tinted green/red per tile
(`update_elevator_preview()` `:71-104`, `make_elevator_preview_image()` `:107-114`),
footprint computation `get_elevator_footprint()` (`:123-150`), validity gate
`is_elevator_turf_clear()` (`:156-166`), stamp `build_elevator()` (`:186-235`) which
qdels the old panel, reverts the old alcove/wall turfs to plating, `ChangeTurf`s the
new ones, spawns the directional panel, and wires `lobby_panels` /
`lobby_alcove_turfs` / `lobby_wall_turfs` and `berths = new /list(OUTPOST_MAX_BERTHS)`.
`clear_elevator_obstructions()` (`:239-245`) qdels anchored/dense non-mob movables.

**Assessment for (b):** a "buy a room template and stamp it" flow is almost entirely
this file with a different footprint, a price check and a `map_template.load()`
instead of `ChangeTurf`. The overlay/rotate/confirm UX, the obstruction sweep and the
re-validate-at-confirm discipline are all reusable.

### 1.8 Transfer / abandon / claim

- `abandon(user, admin_override)` — `player_outpost.dm:725-745`. Clears
  `founder_ckey`/`_name`/`_mind`, `stewards`, `treasurers`, `resident_clearance`,
  `authorized_builder_ckeys`, `pending_dock_requests`, research links, the advert;
  sets `resident_mode = "closed"`, `dock_mode = OPEN`; `freight?.cancel_pending()`.
  **The physical outpost and its treasury survive.**
- `transfer_ownership(new_owner, user, admin_override)` — `:747-775`. Also the
  *claim* path (`claiming = new_owner == user && can_claim(user)`).
- `can_claim(user)` — `:777-778`: no `founder_ckey`, `loaded`, not `loading`,
  `is_management_candidate(user)` (on-site, minded, alive — `outpost_management.dm:67-69`),
  and `user.mind.current == user`.

**Assessment for (a):** abandonment is *ownership*, not destruction. An outpost is
round-permanent (`preserve_level = TRUE`; "never unloads and never moves",
`player_outpost.dm:11-13`), so an outpost-hosted ship-bay archive has a stable host
for the whole round — but nothing persists across rounds (`:14`).

### 1.9 SQL persistence

**There is no `player_outpost_db` and no SQL persistence for outposts at all.**
`grep -rn "player_outpost_db|outpost_db"` → no hits.
`grep -rln "SSdbcore|NewQuery|/datum/db_query" voidcrew/` → **no files**. Every SQL
access in this fork lives under `code/`.

The one relevant DB layer is `GLOB.ship_economy_db`
(`code/modules/ship_purchase/ship_economy_database.dm:35,41`), per-**ckey**,
cross-round, 5-minute cache (`cache_duration = 3000`, `:54`). Tables (header comment
`:13-18` plus live query strings):
- `player_ship_credits` (ckey, credits) — `:83,122-124`
- `player_ship_parts` (ckey, part_class, quantity) — `:166,213-215,266`
- `player_ship_unlocks` (ckey, ship_template_path) — `:312,346-348,386`
- `player_upgrade_unlocks` (ckey, ship_template, upgrade_id) — `:433,468-470,508`
- `player_theme_unlocks` (ckey, ship_template, theme_id) — `:588,623-625,663`
- `pending_ship_extractions` (id, ckey, part_class, part_uid, retry_count) — `:730,757,809`
- `ship_extraction_log` — `:840`

Part classes: `combat`/`science`/`trade`/`misc` (`:21-32`). Noted at
`code/modules/client/preferences_savefile.dm:222`: "ships_owned removed - now stored
in database via GLOB.ship_economy_db".

**Assessment:** if a saved ship structure must survive a round, this is the only
existing durable store, and it is keyed by **ckey**, not by ship. Nothing about an
outpost is currently persistent.

### 1.10 Outpost bank account / credit flows that exist today

`/datum/bank_account/outpost` — `outpost_services.dm:112-116` (with `claim` weakref
back to the outpost) — created in `ensure_home_services()` (`:66-72`) as
`new("[name] Treasury", player_account = FALSE)`; renamed with the outpost
(`player_outpost.dm:556-557`); `QDEL_NULL`'d in `Destroy()` (`player_outpost.dm:92`).

Flows (all VERIFIED):
- **In:** `deposit_from(user, amount)` — `outpost_services.dm:82-88`. Debits the
  user's ID `registered_account` first, credits the treasury only if that succeeded.
  No `can_spend` check (anyone may donate).
- **Out:** `withdraw_to(user, amount)` — `:90-96`, gated on `can_spend(user)`.
- **Bank terminal:** `/obj/machinery/computer/bank_machine/proc/resolve_outpost_bank()`
  — `:98-106`. A terminal on claim ground *always* represents the claim, never an
  inserted ID. Coin deposits at `voidcrew/modules/cargo/bank_machine.dm:55-66`.
- **Cargo:** `/obj/machinery/computer/voidcrew_cargo/proc/cargo_account()` — `:119-127`,
  returns the claim treasury and shares one `cargo_cart` across every console on the claim.
- **Freight:** `order.settle_ship_order(home.treasury)` + per-order
  `add_log_to_history`, refund on cancel, `SSeconomy.track_purchase()` on delivery,
  export income credited back — `outpost_freight.dm:51-58,83,202-203,242`.
- **Adverts:** `buy_advert()` — `outpost_management_ui.dm:274-289`: `advert_denial()`
  pre-check (owner/treasurer, cooldown, `has_money`) then
  `account.adjust_money(-OUTPOST_ADVERT_COST, "Paid to Colonial Registry by …")`.
  `OUTPOST_ADVERT_COST` = 2500 (`_DEFINES/player_outposts.dm:20`).
- **Admin:** `outpost_admin.dm:220-226` adjusts the balance with a reason string.
- **Materials market** refuses without spend rights:
  `voidcrew/edits/machinery/materials_market.dm:147` ("Outpost treasury spending
  permission required.").

**Assessment for (c):** the treasury is a real `/datum/bank_account`, so
`adjust_money()`, `has_money()`, `transaction_history` and `add_log_to_history()` all
work. A docking fee is a transfer from the visiting ship's account into this one. The
`advert_denial()` + `buy_advert()` pair is the cleanest existing "quote a price, check
funds, charge, log" template in the module.

### 1.11 Ore silo linking rules (the `fix/rcd-silo-same-z` question)

The same-z rule exists and was **relaxed** on 2026-09-14 by commit `bb49882211e`
("Allow RCD silo access outside ships and across z-levels (#283)").

```dm
/datum/component/remote_materials/check_z_level(obj/silo_to_check = silo)
	if(istype(parent, /obj/item/construction/rcd))
		var/turf/device_turf = get_turf(parent)
		var/turf/silo_turf = get_turf(silo_to_check)
		return device_turf && silo_turf
	return silo_to_check && same_service_site(parent, silo_to_check)
```
— `voidcrew/modules/player_outposts/outpost_research.dm:23-29`.

So **hand RCDs** may use a silo anywhere (both just need a turf); **machines** must be
on the *same service site*. `same_service_site()` (`outpost_services.dm:22-32`) resolves
each atom to a ship (`get_voidcrew_ship_for_turf`) or an outpost
(`get_outpost_from_atom`) and requires identity; only if neither side is on a site does
it fall back to `is_valid_z_level()`. Enforced at `outpost_services.dm:133-141` —
`can_use_resource()` and `attempt_insert()` both bail when `silo && !check_z_level()`.

`get_outpost_from_atom()` (`outpost_services.dm:3-16`) deliberately loses to a docked
vessel: if the turf is inside an `/obj/docking_port/mobile/voidcrew` or a
`get_voidcrew_ship_for_turf()` hull it returns null ("a docked vessel always wins over
its host"). `contains_service_turf()` for an outpost (`:37-45`) = build region ∪ freight
berth ∪ every allocated berth.

**Assessment:** a "ship bay" level must be added to `contains_service_turf()` (and to
`contains_site_turf()`, `player_outpost.dm:80-81`) or machinery there is off-site: no
silo, no research, no resident access.

### 1.12 Adverts — the only existing "paid outpost service"

`/datum/outpost_advert` — `outpost_adverts.dm:13-61`. Snapshots name/memo/coords at
purchase, `expires_at = world.time + OUTPOST_ADVERT_DURATION` (20 min,
`_DEFINES/player_outposts.dm:22`), `broadcast()` pushes a one-time `ship_notify()` to
every `SSovermap.simulated_ships` (`:51-53`), lives in `GLOB.outpost_adverts`.
Purchase cooldown 10 min (`:24`).

### 1.13 Deed / founding purchase

`/obj/item/outpost_deed` — `outpost_deed.dm:12-24`, ckey-bound (`owner_ckey`, `:20`),
`get_founding_denial()` at `:56-75` (must be a crew member, ship flying + still, on a
`/turf/open/overmap` with no other overmap structure, no bluespace jump in progress).
Catalog `/datum/outpost_shell_catalog_ui` (`:83-184`, tgui `"OutpostShellCatalog"`),
re-validates everything at confirm (`:156-181`).
SKU: `/datum/shop_sku/outpost_deed` — `:193-221`, `price_credits = OUTPOST_DEED_COST_CREDITS`
(10000) + `price_vouchers = OUTPOST_DEED_COST_VOUCHERS` (3),
`_DEFINES/player_outposts.dm:4,6`. `dispense()` stamps the buyer's ckey and real name
onto the deed (`:213-221`).

---

## 2. Recent commits touching outposts (since 2026-07-15)

`git log --since=2026-07-15 --no-merges -- voidcrew/modules/player_outposts voidcrew/modules/trade/outpost*.dm voidcrew/_DEFINES/player_outposts.dm voidcrew/_maps/map_files/outposts voidcrew/modules/admin/overmap_management.dm`

| Commit | Date | Summary |
|---|---|---|
| `9ce5d954c2e` | 09-07 | **"Vestiges, Zone Economy, and the Roguelite Overmap (#123)"** — *introduced* the entire `player_outposts` module. |
| `b3f8f80b5cd` | 09-07 | "Improve crew joining and fix outpost, banking, and prisoner bugs". Touches `outpost_residents.dm` (1 line), `trade/outpost.dm` (+29: personal self-defence at trader outposts), `cargo/bank_machine.dm` (stops bank terminals siphoning ID accounts), `ShipJoinMenu.tsx`. Adds `voidcrew_bank_deposits.dm`, `voidcrew_outpost_self_defense.dm`. |
| `4470c9a385e` | 09-09 | "Add overmap admin management and repair ship cleanup (#277)" — creates `voidcrew/modules/admin/overmap_management.dm` (704 lines), `OvermapManagement.tsx` (594), `voidcrew_overmap_management.dm`. Admin-only. |
| `bb49882211e` | 09-14 | **"Allow RCD silo access outside ships and across z-levels (#283)"** — the `check_z_level()` split in §1.11. 3 files, 10 lines. |
| `8ccf943a536` | 09-14 | "Preserve docked ships while crew visit connected facilities (#280)" — 3 lines in `player_outpost.dm` plus `_overmap.dm`, `ship.dm`, `colosseum_site.dm`, `overmap.dm`, `_DEFINES/overmap.dm`; adds `voidcrew_ship_abandonment.dm` (125 lines). Stops a docked ship being reaped while its crew are away in a connected facility (berth / colosseum). |
| `d8a475809cc` | 09-15 | "Protect trader outposts from destructive hazards" — singularity/tesla/BoH/explosion guards, `outpost_security.dm` +21, `voidcrew_outpost_protection.dm` (152 lines). **Trader outposts only.** |
| `986b1a2508d` | 09-15 | **PR #382 part 1** "Manage trader outposts from Overmap Management" — extends the admin `OvermapManagement` panel to trader outposts. `overmap_management.dm` +66, `OvermapManagement.tsx` +107, `trade/outpost.dm` ±66, test +100. |
| `952bb5cace8` | 09-16 | **PR #382 part 2** "Keep player outposts out of Overmap Management" — 2 files, 12 lines; *removes* player outposts from that admin panel (they have their own `outpost_manipulator`). |

**PR #382 contributes nothing to the player-outpost design surface.** The two commits
that matter here are `bb49882211e` (silo/service-site rules) and `8ccf943a536` (docked
ships preserved while crew are away in a connected facility — directly relevant to a
ship parked in a bay).

---

## 3. Hangar / berth / elevator stack

Files: `voidcrew/modules/trade/outpost_hangar.dm` (394 lines),
`voidcrew/modules/trade/outpost_elevator.dm` (187 lines).
Host vars on `/obj/structure/overmap`:
`voidcrew/modules/overmap/code/modules/overmap/_overmap.dm:36-48`.
Map `voidcrew/_maps/map_files/outposts/outpost_hangar.dmm`; template
`/datum/map_template/outpost_hangar` (`outpost_hangar.dm:18-20`), cached in
`GLOB.outpost_hangar_template` (`:16`).

### 3.1 How a berth is reserved

`/obj/structure/overmap/proc/allocate_berth(ship)` — `outpost_hangar.dm:325-368`:
1. lazily `berths = new /list(OUTPOST_MAX_BERTHS)` (6, `voidcrew/_DEFINES/trade.dm:24`);
2. first free index wins; **that index is the floor number**;
3. `SSmapping.request_turf_block_reservation(hangar_template.width, hangar_template.height, 1)` — **z_count = 1, one reservation per berth** (`:343`);
4. `hangar_template.load(bottom_left)` inside `try/catch` (`:349-353`);
5. `new /datum/outpost_berth(src, berth_number, ship)`, then `link_hangar_contents()`;
6. `setup_signals()`, `berths[berth_number] = berth`, `refresh_elevator_uis()`.

`/datum/outpost_berth` vars — `outpost_hangar.dm:106-130`: `outpost`, `berth_number`,
`ship`, `reservation`, `dock`, `alcove_turfs`, `panel`, `status_signs`,
`hangar_bottom_left`, `arrived`, `release_retries`, `arrival_watchdog`.

`link_hangar_contents()` — `:221-276`: sweeps the loaded block for
`/obj/effect/landmark/outpost_berth_dock` (consumed), elevator alcove landmarks
(consumed, collected in `block()` order), the `/obj/machinery/outpost_elevator`,
`/obj/machinery/status_display/outpost_berth` signs, `/obj/machinery/door/airlock/outpost`;
adds `/datum/element/outpost_property` to every machinery/structure fixture (`:250-255`)
— the docked ship arrives *after* this sweep so its own gear stays player-serviceable.
Then the stationary port: `dock = new /obj/docking_port/stationary(dock_turf)`,
`dir = NORTH`, `width = 56`, `height = 40`, `dwidth = dheight = 0` (`:266-272`).

### 3.2 Release / undock

`on_ship_undock_complete(ship)` — `outpost_hangar.dm:371-375`, called from
`complete_dock()`; finds the berth by `berth.ship == ship` and calls `release()`.
`release(force)` — `:170-179`: if a shuttle is still physically docked it retries every
1 s up to 10 times before forcing. `Destroy()` — `:137-163`: deregisters the floor
**first** (`outpost.berths[berth_number] = null`) so the elevator stops offering it,
then `eject_occupants()`, then `qdel(dock, TRUE)` (stationary ports refuse non-forced
qdel), then `qdel(reservation)`, then `refresh_elevator_uis()`.
`eject_occupants()` — `:282-314`: moves mobs (not observers) and any unanchored
container holding a living mob to `outpost.get_floor_alcove(0)`, falling back to
`template_bottom_left`.
Leak guards: `COMSIG_VOIDCREW_SHIP_DOCKED` / `COMSIG_QDELETING` on the ship
(`setup_signals()` `:182-185`) plus a 45 s arrival watchdog
(`OUTPOST_BERTH_ARRIVAL_GRACE`, `_DEFINES/trade.dm:31`; `check_arrival()` `:207-214`).

### 3.3 The elevator

`/obj/machinery/outpost_elevator` — `outpost_elevator.dm:17-39`. It is **a pure
teleporter, not a z-mover** (`:1-16` docstring: "Berths are independent turf
reservations at arbitrary coordinates, so the 'elevator' is a teleport").
- `get_current_floor()` — `:66-71`: `berth.berth_number`, 0 if `is_lobby`, else -1.
- `get_own_alcove()` — `:74-79`.
- `ui_data()` — `:95-125`: `current_floor`, `moving`, `linked`, and `floors[]` built as
  floor 0 ("Concourse: <name>") + `1..OUTPOST_MAX_BERTHS` ("Berth i: <shipname>" /
  "reserved" / "vacant"), each with `id`, `name`, `occupied`, `your_ship`. `your_ship`
  is live from `slot.ship.ship_team in user.mind.ship_teams` (`:113-114`).
  Then: `if(home?.freight_berth) floors += list(list("id" = OUTPOST_MAX_BERTHS + 1, "name" = "Freight Receiving", …))` (`:121-123`).
- `ui_act("goto")` — `:127-151`: rejects if `moving`, same floor, no own alcove,
  `!outpost.get_floor_alcove(floor_id)` ("floor unavailable!"), or the user is not
  standing in the alcove ("step into the elevator first!"). Then a 3 s timer
  (`OUTPOST_ELEVATOR_TRAVEL_TIME`, `_DEFINES/trade.dm:27`).
- `complete_ride(floor_id)` — `:157-187`: re-resolves both alcoves, then for
  `i in 1 to length(own_alcove)` moves every non-anchored, non-observer, non-buckled,
  non-`/obj/effect` movable from `own_alcove[i]` to `destination[min(i, length(destination))]`.
- tgui interface `"OutpostElevator"` → `tgui/packages/tgui/interfaces/OutpostElevator.tsx`.

`get_floor_alcove(floor_id)` — `outpost_hangar.dm:378-386` (base) and
`outpost_freight.dm:273-276` (player-outpost override adding `OUTPOST_MAX_BERTHS + 1`).
`refresh_elevator_uis()` — `outpost_hangar.dm:389-393`, `SStgui.update_uis()` on every
lobby panel and every berth panel.

### 3.4 Could the elevator carry extra destinations cheaply?

**Yes — VERIFIED, and the freight berth already proves it.**
`install_freight_receiver()` (`outpost_freight.dm:240-271`) reserves another
hangar-template block, builds a `/datum/outpost_berth` with
`berth_number = OUTPOST_MAX_BERTHS + 1` and **no ship**, and the only other changes
needed were the four-line `get_floor_alcove()` override and three lines in `ui_data()`.
The total surface for a new floor kind is:
1. somewhere to store its alcove turfs,
2. an entry in the `floors[]` list in `outpost_elevator.dm:101-124`,
3. a branch in `get_floor_alcove()`.

Constraints: the ride maps alcove tile *i* → destination tile *i*, so a new floor needs
an alcove of the same `block()`-ordered shape (3×3 in every existing template); floors
are plain integer ids with **no access check whatsoever** (`ui_act` only checks presence
and physical position) — **per-level access control for design goal (c) does not exist
and must be added here**; and `OUTPOST_MAX_BERTHS + 1` is already taken, so extra-level
ids need a non-colliding range (INFERENCE: start at `OUTPOST_MAX_BERTHS + 2`, or re-key
floors to strings).

---

## 4. Artificial multi-z: the Colosseum, reservations, and the 222×222 cap

### 4.1 MAJOR CORRECTION — the Colosseum does not use turf reservations at all

The brief assumed the Colosseum builds a *virtual* z-stack inside a
`request_turf_block_reservation(w, h, z_count)`. **That is false in this tree.**

**VERIFIED (I re-read this personally):** the Colosseum mints **real, consecutive
z-levels** with `SSmapping.add_new_zlevel()` and never calls
`request_turf_block_reservation()` for its interior at all:
```dm
for(var/stack_index in 1 to template.z_count)
	var/list/level_traits = list()
	if(stack_index > 1)
		level_traits[ZTRAIT_DOWN] = TRUE
	if(stack_index < template.z_count)
		level_traits[ZTRAIT_UP] = TRUE
	var/datum/space_level/level = SSmapping.add_new_zlevel("Grand Colosseum ([stack_index] of [template.z_count])", level_traits)
	if(length(interior_levels) && level.z_value != interior_levels[length(interior_levels)].z_value + 1)
		log_mapping("COLOSSEUM: interior z-levels came out non-consecutive …aborting load.")
		loading = FALSE
		return
	interior_levels += level
```
— `voidcrew/modules/colosseum/colosseum_site.dm:313-324`.

The module doc says so outright at `colosseum_site.dm:19-22`: *"Unlike trader
outposts the interior loads onto REAL stacked z-levels minted at open (linked with
ZTRAIT_UP/ZTRAIT_DOWN, so the engine's native multiz rendering and plane offsets
apply, **no reservation-faked verticality**)."*

So there are **three different "extra space" mechanisms** in this fork, and the design
must pick deliberately:

| mechanism | used by | verticality | cost |
|---|---|---|---|
| Real consecutive z-levels + `ZTRAIT_UP/DOWN` | **Colosseum only** | genuine multiz, stairs/openspace, plane offsets | charges the z-level ceiling (24) |
| `/datum/turf_reservation` with `z_size > 1` | **lazy templates / bitrunning only** (`code/datums/lazy_template.dm:63-68`) | synthetic — several rectangles **on the same real z**, stitched by `get_turf_above()/below()` | one reserved-level block per slice |
| Independent reservations + teleport | **trader + player outposts** (berths, freight) | none — it is a teleport | one reservation per "floor" |

`voidcrew/modules/trade/outpost_elevator.dm:4-11` says it plainly: *"Berths are
independent turf reservations at arbitrary coordinates, so the 'elevator' is a
teleport."*

### 4.2 The Colosseum's machinery: generic parts vs colosseum-specific parts

Generic, reusable as-is:
- `SSmapping.add_new_zlevel(name, traits, z_type, contain_turfs)` —
  `code/modules/mapping/space_management/zlevel_manager.dm:24`
- `SSmapping.z_headroom(levels_needed = 1)` — `voidcrew/mapping/_mapping.dm:175`.
  Its doc (`:165-174`) records the bug it was written for: *"A caller that mints
  several levels in a loop cannot use the single-level predicate… which is exactly how
  the colosseum walked two levels past the gate."*
- `SSmapping.report_z_mint()` `voidcrew/mapping/_mapping.dm:194`,
  `effective_z_ceiling()` `:73`, `at_z_level_ceiling()` `:122`

Colosseum-namespaced but generic in body (would have to be **copied**, they are not on
a shared base type):
```dm
/datum/map_template/colosseum
	var/z_count = 1                                                     // colosseum_site.dm:40
/datum/map_template/colosseum/preload_size(path, cache)                 // :42
/datum/map_template/colosseum/proc/load_z_slice(turf/placement, slice)  // :53
```
`load_z_slice()` (`:53-86`) exists because `/datum/map_template/proc/load()` never
passes `z_lower`/`z_upper` (`code/modules/mapping/map_template.dm:180-187`) while
`/datum/parsed_map/proc/load()` defaults them to ±INFINITY
(`code/modules/mapping/reader.dm:308`) — so the stock loader would splatter slice 2 of a
2-z dmm onto `T.z + 1`, whatever level that happens to be. `load_z_slice()` pins
`z_lower = slice, z_upper = slice`. **It references nothing colosseum-specific** and
could be lifted to `/datum/map_template` verbatim (INFERENCE).

Genuinely colosseum-specific: `load_level()` (`:280`), `link_interior()` (`:370`, which
hardcodes `/area/voidcrew/colosseum` `:386`, `/obj/effect/landmark/colosseum` `:393`,
the four service machines `:398-425`, the gate id prefix `"colo_"` `:408`),
`contains_site_turf()` (`:174`), `get_infirmary_turfs()` (hardcoded coords `x 49..55,
y 23`, `:492`), `var/list/datum/space_level/interior_levels` (`:145`).

**Blocker for outpost multi-z (VERIFIED):** `ZTRAIT_UP`/`ZTRAIT_DOWN` are set in exactly
**two** places in the whole tree — `voidcrew/mapping/_mapping.dm:325-326` (preloaded
roundstart planets, dead code because all `*_planet_count` vars are 0 at
`voidcrew/mapping/_mapping.dm:28-32`) and `colosseum_site.dm:316-318`. And the overmap's
own vertical helpers are unimplemented stubs:
```dm
// TODO - MULTI-Z VLEVELS
/datum/controller/subsystem/overmap/proc/calculate_turf_above(turf/T)
	return
// TODO - MULTI-Z VLEVELS
/datum/controller/subsystem/overmap/proc/calculate_turf_below(turf/T)
	return
```
— `voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm:1130-1136`.

**The Colosseum is currently the only multi-z construct in a live round.**

### 4.3 `GET_TURF_ABOVE` / `GET_TURF_BELOW` — two different code paths

`code/__DEFINES/multiz.dm:1-8`:
```dm
#define GET_TURF_BELOW(turf) ( \
	(turf.turf_flags & RESERVATION_TURF) ? SSmapping.get_reservation_from_turf(turf)?.get_turf_below(turf) : \
	(!(turf) || !length(SSmapping.multiz_levels) || !SSmapping.multiz_levels[(turf).z][Z_LEVEL_DOWN]) ? null : get_step((turf), DOWN))
```
- **Reservation turfs** route to `/datum/turf_reservation/get_turf_above()` /
  `get_turf_below()` (`code/modules/mapping/space_management/space_reservation.dm:359,375`),
  which index `bottom_left_turfs[z_idx ∓ 1]` — pure bookkeeping on one real z.
- **Everything else** (including the Colosseum) takes a plain `get_step(turf, UP/DOWN)`
  gated on `SSmapping.multiz_levels[z][Z_LEVEL_UP/DOWN]`, built from level traits in
  `generate_linkages_for_z_level()` (`code/controllers/subsystem/mapping.dm:318-332`).
- **`SSmapping.get_turf_above()` does not exist** in this tree. The only
  `get_turf_above`/`get_turf_below` procs are the two on `/datum/turf_reservation`.

Vertical movement in the Colosseum is **stairs, not ladders** (`grep -c ladder` on the
map = 0): `/obj/structure/stairs` on the arena level with `/turf/open/openspace`
directly above on the gallery level — the standard tg pattern documented at
`code/game/objects/structures/stairs.dm:6-7`. The shipping map
(`voidcrew/_maps/map_files/events/grand_colosseum_main.dmm`) has exactly **2** z-slices:
slice 1 = 25 stairs / 0 openspace (arena floor, bottom), slice 2 = 536 openspace /
0 stairs (gallery). **There is no `z_link` var anywhere in the tree.**

### 4.4 Known visual bugs — the "colosseum is buggy with visuals" report

**Four findings, in order of relevance.**

**(a) The plane-offset bug, named in a code comment (VERIFIED, already fixed in-tree).**
`code/_onclick/hud/hud.dm:315-321`:
> *"Note that this runs mid-round, whenever the first map of a given stack depth loads.
> By then our group is already attached to us, so nothing is going to call show_hud() on
> our behalf the way group creation does — we have to show the new planes ourselves.
> Skipping that leaves the new offset's planes off the client's screen entirely, and a
> plane with no plane master doesn't just go missing, it stops being managed: anything
> drawn to it (the parallax plane's mirror relays especially, which get added to the
> screen the moment the offset grows) renders raw and unmasked straight over the game,
> **which is where "the colosseum spawned and now I can see space through walls" came
> from**."*

Chain: minting a `ZTRAIT_DOWN` level → `manage_z_level()` → `update_plane_tracking()`
(`code/controllers/subsystem/mapping.dm:939-942, 966`) → `max_plane_offset` 0→1 →
`COMSIG_PLANE_OFFSET_INCREASE` (`:994-999`) → every HUD's `on_plane_increase()` →
`build_plane_groups()` (`hud.dm:309-313`), while the parallax plane master mirrors
relays into the new offset on the same signal
(`code/_onclick/hud/rendering/plane_masters/plane_master_subtypes.dm:89-101`).
The fix at `hud.dm:328-333` is `group.show_plane(plane)` per new plane plus
`group.build_planes_offset(src, current_plane_offset)`. It landed inside the big
voidcrew commit `9ce5d954c2e`.
**INFERENCE, and important for the design:** because the Colosseum is the *only* thing
that raises `max_plane_offset`, this entire code path is exercised only when the venue
spawns. **A second multi-z construct (an outpost extra level) would be the second-ever
caller of it.** If the design uses real z-levels, budget for re-finding this class of bug.

**(b) z-transparency 3×3 spillover (VERIFIED).**
`/datum/element/turf_z_transparency/proc/update_multi_z()` displays the below-turf for
**every turf in `range(1, below_turf)`** — a 3×3 block —
`code/datums/elements/turf_transparency.dm:200-206`. The colosseum map dodges it by
geometry, documented at `voidcrew/modules/colosseum/colosseum_dryrun.dm:121-124`:
> *"Rail sits 2 tiles off the glass (y=31/32 are a buffer strip) so the parapet turf is
> never Chebyshev-adjacent to a transparent tile, see turf_z_transparency's 3x3
> spillover, **which otherwise projects the arena floor onto any solid turf touching
> openspace/glass**."*
Nothing in the unit-test suite guards that geometry (§11).

**(c) There is NO cordon on the colosseum z-levels (VERIFIED) — this is most likely the
"stuff outside the outpost" complaint.**
`add_new_zlevel()` calls `manage_z_level(S, filled_with_space = TRUE, …)`
(`code/modules/mapping/space_management/zlevel_manager.dm:32`), and
`build_area_turfs(z, space_guaranteed = TRUE)` dumps the **entire** 255×255 plane into
`GLOB.areas_by_type[world.area]` (`code/controllers/subsystem/mapping.dm:952-958`).
`load_level()` then centres a ~62×58 template in the middle
(`colosseum_site.dm:326-327`; `colosseum_event.dm:52-53` calls it "a 62x58 template")
and **does nothing with the rest of the level**.
Contrast: turf reservations get `generate_cordon()` / `calculate_cordon_turfs()`
(`code/modules/mapping/space_management/space_reservation.dm:144-189`); lattice levels
get `/datum/space_level/proc/place_cordon()` (`voidcrew/datums/map_zones.dm:540`).
**The Colosseum gets neither.** Every colosseum z is a venue floating in ~64,000 raw
`/turf/open/space` tiles in `world.area`. Compounding it,
`contains_site_turf()` returns TRUE for **any** turf on an interior level
(`colosseum_site.dm:174-182`), so all that empty space counts as "at the site".
INFERENCE: sight-blocking is doing all the work; EVA/jetpack/teleport/explosion out of
the shell drops a player in unbounded empty space with no cordon, no world border, and
full space parallax.
**Note also `voidcrew/datums/map_zones.dm:568-570`: a whole-level tenant produces no
cordon either — which is exactly what a player outpost is.**

**(d) Parallax context is null on colosseum levels (INFERENCE from verified code).**
`/proc/get_overmap_parallax_source(turf)` resolves via `get_voidcrew_ship_for_turf()`
then `SSovermap_zones.get_overmap_object_for_turf()` —
`voidcrew/modules/overmap/code/modules/overmap/_overmap.dm:398-407`. The colosseum
interiors are not in a map zone (minted outside the lattice; `colosseum_site.dm:293-294`
says so). Both lookups miss, `overmap_parallax_key` is null = plain space (`_overmap.dm:427`),
and `update_overmap_parallax()` only re-runs on a z change
(`code/_onclick/hud/parallax/parallax.dm:207`).

**(e) Lighting / camera: no bug found (VERIFIED negative).** `/area/voidcrew/colosseum`
(`voidcrew/area/colosseum.dm:6-14`) is `static_lighting = TRUE`, `requires_power = FALSE`,
`default_gravity = STANDARD_GRAVITY`, `area_flags = UNIQUE_AREA | NOTELEPORT`.
No `lighting_corner`, `SSlighting`, `luminosity`, `/mob/camera`, `client.eye`,
`client.view` or `change_view` references anywhere in `voidcrew/modules/colosseum/`,
`voidcrew/modules/trade/` or `voidcrew/modules/player_outposts/`.

**(f) Marker-comment sweep (VERIFIED).** `TODO|FIXME|HACK|XXX|broken|bug|doesn't
work|workaround|buggy` across `voidcrew/modules/colosseum/` = **one hit**, and it is an
icon_state string (`colosseum_machinery.dm:207`). The relevant hits elsewhere are the two
`// TODO - MULTI-Z VLEVELS` stubs above, plus
`voidcrew/mapping/docking_port/_docking_port.dm:811` (`TODO - UPSTREAM - RECALCULATE BOUNDS`).

**(g) Abort paths leak z-levels (VERIFIED code, INFERENCE on impact).** The aborts at
`colosseum_site.dm:304`, `:322`, `:350` leave already-minted z-levels permanently
(`:222-224`: *"The interior z-levels themselves persist: z-levels can't be deleted"*).
A non-consecutive abort at `:320-323` leaves level N-1 flagged `ZTRAIT_UP` pointing at an
unrelated level — `GET_TURF_ABOVE` there would `get_step(UP)` into somebody else's map.
`Destroy()` nulls `interior_levels` without unlinking traits (`:224`).

### 4.5 `/datum/turf_reservation` and the size cap — the 222×222 number is STALE

Definition: `code/modules/mapping/space_management/space_reservation.dm:9`
(**not** `code/modules/mapping/reservations.dm` — that file does not exist here).
Vars: `reserved_turfs`, `cordon_turfs`, `pre_cordon_turfs`, `width`, `height`,
`z_size` (`:26`), `bottom_left_turfs`/`top_right_turfs` (`:29,32`, *"Indexed by what
their z index for this reservation is"*), `turf_type`, `turf_type_is_baseturf`,
`pre_cordon_distance`. Subtypes `/transit` (`:43`), `/turf_not_baseturf` (`:229`).

```dm
/datum/controller/subsystem/mapping/proc/request_turf_block_reservation(
	width, height, z_size = 1, z_reservation = null,
	reservation_type = /datum/turf_reservation, turf_type_override = null,
)
```
— `code/controllers/subsystem/mapping.dm:726-733`.

**The cap (VERIFIED, I re-read it):**
```dm
/datum/controller/subsystem/mapping/proc/reservation_can_ever_fit(width, height)
	if(width < 1 || height < 1)
		return FALSE
	var/max_width = world.maxx - (SHUTTLE_TRANSIT_BORDER * 2) - 1
	var/max_height = world.maxy - (SHUTTLE_TRANSIT_BORDER * 2) - 1
	return width <= max_width && height <= max_height
```
— `voidcrew/mapping/_mapping.dm:227-232`, geometry documented at `:221-226`. It is
enforced as the **first statement** of `request_turf_block_reservation`
(`code/controllers/subsystem/mapping.dm:734-744`, a VOIDCREW EDIT that refuses with
`log_mapping` and returns null before the leaky fallback can run).

`SHUTTLE_TRANSIT_BORDER` is **12** in this fork, not upstream's 16 —
`code/__DEFINES/shuttles.dm:62`, with an explicit `// VOIDCREW EDIT: 16 -> 12` rationale
at `:50-61`. With `world.maxx = 255` (confirmed by the lattice arithmetic:
`MAP_SLOT_MARGIN 2 + SIDE 123 + GUTTER 5 + SIDE 123 + MARGIN 2 = 255`,
`voidcrew/_DEFINES/planet_defines.dm:39-56`), the real ceiling is **230×230, not 222×222**.
Four comments still quote 222 and are historical prose only:
`code/modules/unit_tests/voidcrew_ruin_reservation.dm:17`, `voidcrew/datums/ruins/space.dm:28`,
`voidcrew/modules/overmap/code/modules/overmap/events.dm:216`,
`voidcrew/modules/overmap/code/modules/overmap/space_ruin.dm:253`.
Secondary weak guard inside `_reserve_area`: `space_reservation.dm:236-237`.

### 4.6 Are reservations per-z or one-spans-many? — **per-z, on the SAME real z**

```dm
/datum/turf_reservation/proc/reserve(width, height, z_size, z_reservation)
	src.z_size = z_size
	for(var/_ in 1 to z_size)
		if(!_reserve_area(width, height, z_reservation))   // same z_reservation every iteration
```
— `space_reservation.dm:312-325`; each iteration appends one BL/TR pair (`:301-302`).
So a `z_size = 3` reservation is **three separate rectangles side by side on one reserved
z-level**, with verticality entirely synthetic via `get_turf_below()` (`:359`),
`get_turf_above()` (`:375`) and `calculate_turf_bounds_information()` (`:328`), routed in
by the `RESERVATION_TURF` branch of the macros plus
`SSmapping.get_reservation_from_turf()` (a bare `used_turfs[T]` lookup,
`code/controllers/subsystem/mapping.dm:420-422`).

**Flagged inconsistency worth knowing before porting a map (VERIFIED code, INFERENCE on
which side is wrong):** `get_turf_above()` walks toward index **1**, so index 1 is the
**top** of the virtual stack — while the `z_size` doc at `:25` says reservations are
*"ALWAYS reserved from the bottom up"*. `code/datums/lazy_template.dm:79` loads dmm slices
`MAXZ to 1 step -1`, making dmm slice 1 the **top** — the exact opposite of the Colosseum's
convention (`colosseum_site.dm:37-39,328-335`: *"slice 1 is the BOTTOM of the stack"*).
Anyone moving a multi-z map between the two paths will get it inverted.

Reserved-level allocation: there is **no `SSmapping.reserved_level` var**; the counter is
`num_of_res_levels` (`code/controllers/subsystem/mapping.dm:91`). Levels are
`/datum/space_level` carrying `ZTRAIT_RESERVED`, minted by `add_reservation_zlevel()` as
`"Transit/Reserved #N"` (`:721-723`); `initialize_reserved_level(z)` (`:792-826`) flags the
inset block with `UNUSED_RESERVATION_TURF`, sets `blocks_air = TRUE`, and fills
`unused_turfs["[z]"]` as an assoc list keyed by turf.
Search order in `request_turf_block_reservation` (`:745-782`): iterate
`levels_by_trait(ZTRAIT_RESERVED)` → **VOIDCREW EDIT** drain-wait on `lists_to_reserve`
with a 30-second bounded deadline and a retry of the existing levels before minting
(`:753-766`) → `at_z_level_ceiling()` refusal (`:767-772`) → only then
`add_reservation_zlevel()` (`:773-776`).

`Release()` — `space_reservation.dm:65-142`, heavily rewritten by voidcrew (comment block
`:66-88`): rebuilds the release set from the **recorded corners** via `block()` rather than
from `reserved_turfs` (which SSshuttle/SSarea_contents mutate in place — measured leak
*"+152 used_turfs a cycle, monotonic"* at `:82-84`), unions in `reserved_turfs` and
`cordon_turfs` (`:99-104`), clears all four lists immediately so a reentrant `Release()`
across a yield is a no-op (`:106-109`), keyed dedupe (`:114-116`), skips turfs now
attributed to a different live reservation (`:119-123`), then `blocks_air = TRUE` +
`CALCULATE_ADJACENT_TURFS(…, KILL_EXCITED)` per turf with `CHECK_TICK` yielding past
`RESERVATION_RELEASE_YIELD_THRESHOLD` (2500, `:7`), finishing with
`INVOKE_ASYNC(SSmapping, reserve_turfs, release_turfs)` (`:142`).

**Voidcrew edits to reservation code are inline in `code/` with `VOIDCREW EDIT` markers,
plus new procs in `voidcrew/mapping/_mapping.dm` — there are no overrides under
`voidcrew/edits/`.** `git log` on `space_reservation.dm` shows its most recent commit is
`9ce5d954c2e`. Voidcrew-added content: `RESERVATION_RELEASE_YIELD_THRESHOLD` (`:4-7`),
`contains_turf()` (`:47-63`), the `Release()` rewrite, the grid-aligned origin scan using
`RESERVATION_ORIGIN_STRIDE` (`:248-256`; define + rationale
`code/__DEFINES/shuttles.dm:64-70`, *"measured 9.4 hulls per reserved level against an ideal
12-16"*), claim-before-convert ordering (`:279-308`), corner-list publication in the claim
pass (`:296-302`), `calculate_turf_bounds_information()` bounded by corner-list length
(`:331`). In `mapping.dm`: the fit gate (`:734-744`), the drain-wait retry (`:753-766`),
the ceiling refusal (`:767-772`), assoc-keyed `unused_turfs` (`:800-812`), and
`reconcile_used_turfs()` — a rate-limited (2 min) self-healing sweep for orphaned entries,
capped at 5000 reclaims per pass (`:834-888`).

### 4.7 The z-level budget

`/datum/config_entry/number/max_z_levels` default **24** — `voidcrew/edits/config.dm:60-63`,
with a documented budget at `:26-36` that explicitly reserves *"colosseum, isolated ruins,
headroom — 2"*. Pop scaling: `max_z_levels_pop_scale_start` 80, `_pop_scale_per` 10,
`_pop_floor`, `_warn_at` 20 (`:65-90`). Note `:51-54`: *"The colosseum's two budgeted levels
above are now actually charged against the ceiling."*

**Assessment for (b) — the single most important constraint in this survey.**
There are three routes to "owner-added extra levels", with very different costs:

1. **Real z-levels (the Colosseum route).** Gives genuine verticality, stairs/openspace,
   and native plane offsets. Costs a permanent z-level per level *per outpost*, charged
   against a ceiling of 24 that already budgets only 2 for "colosseum, isolated ruins,
   headroom". **z-levels cannot be deleted.** With multiple players founding outposts this
   is not survivable. It also re-opens the plane-offset bug class in §4.4(a).
2. **Reservation with `z_size > 1` (the lazy-template route).** Synthetic verticality on
   one real z, `GET_TURF_ABOVE/BELOW` handled by the reservation. Only ever used by
   `code/datums/lazy_template.dm` today, and its slice-order convention is the **opposite**
   of the Colosseum's (§4.6). Cheap on levels, but it inherits the z-transparency 3×3
   spillover and gives you an untested code path.
3. **Independent reservations + elevator teleport (the berth route).** No verticality at
   all, no z cost beyond the reserved-level packing, and it is **the only one of the three
   already proven in production for outposts** — six hangar berths plus a freight receiver
   per outpost, already released, already unit-tested (§11). Extra levels become extra
   `get_floor_alcove()` ids (§3.4).

**Route 3 is the one the existing code is shaped for.** Route 1 is the one that looks like
"the Colosseum does it" but costs a non-renewable global resource per outpost.

---


## 5. Ship structure serialization

### 5.1 A runtime map exporter DOES exist

**VERIFIED (I re-checked this personally.)** `/proc/write_map(...)` at
`code/modules/admin/verbs/map_export.dm:199`, producing a TGM-format string.

Entry points:
- Admin verb `ADMIN_VERB(map_export, R_DEBUG, "Map Export", …)` —
  `code/modules/admin/verbs/map_export.dm:1`. Prompts for z + corner coords;
  **single z only** (`:17`). Delivery is `/proc/send_exported_map()` (`:28`):
  `rustg_file_write()` to `data/[name].dmm`, `ftp()` to the client, `fdel()`.
  **Nothing is retained server-side.**
- Buildmode submode `/datum/buildmode_mode/map_export` —
  `code/modules/buildmode/submodes/map_export.dm:1`. Corner selection, **multi-z**
  (`minz..maxz`), toggleable save flags, shuttle-area filter, `R_DEBUG` gated
  (`:41`, `:60`), global re-entrancy latch `GLOB.map_writing_running` (`:57`).

Note the file is `code/modules/admin/verbs/map_export.dm`, **not** `verbs/mapping.dm`.

Flags: `code/__DEFINES/map_exporter.dm` — `SAVE_OBJECTS` (`:2`),
`SAVE_OBJECT_PROPERTIES` (`:7`), `SAVE_ATMOS` (`:8`), plus `SAVE_MOBS`/`SAVE_TURFS`/
`SAVE_AREAS`/`SAVE_SPACE`; `SAVE_SHUTTLEAREA_DONTCARE|IGNORE|ONLY` (`:11`-`:13`).

### 5.2 What it captures — it is a whitelisted var-dump diffed against `initial()`

**There is no `/datum/dmm_suite` in this codebase** (only a stale comment at
`code/controllers/controller.dm:11,14`).

`/proc/generate_tgm_metadata(atom/object)` — `map_export.dm:325`. The filter
(VERIFIED, quoted exactly):
```dm
if(value == initial(object.vars[variable]) || !issaved(object.vars[variable]))
	continue
```
plus `icon`/`icon_state` are skipped entirely when `object.smoothing_flags` is set.

Base whitelist `/atom/get_save_vars()` — `map_export.dm:79`:
`color, dir, icon, icon_state, name, pixel_x, pixel_y, density, opacity`, plus
`atom_integrity` (only if ≠ max), `max_integrity`, `integrity_failure`,
`damage_deflection`, `resistance_flags` when `uses_integrity`.
`/atom/movable` adds `anchored` (`:101`). `/obj` adds `req_access`, `id_tag` (`:113`).
`/obj/item/stack` adds `amount` (`:119`). `/turf/open` (`:106`) rewrites
`initial_gas_mix` to `return_air().to_string()` and adds it.

| Thing | Captured? | Anchor |
|---|---|---|
| Turf type path | **Yes** | `map_export.dm:306` |
| Turf vars (`dir`, `icon_state`, gas) | **Only when `SAVE_ATMOS` is on** — `if((save_flag & SAVE_TURFS) && (save_flag & SAVE_ATMOS) && !isspaceturf(pull_from))` | `map_export.dm:308` |
| Objs + modified vars | Yes, whitelist only | `:280`, `:325-332` |
| Pipe `dir` | **Yes** | `/atom/get_save_vars` `:82` |
| Pipe `piping_layer` + `pipe_color` | **Yes** | `/obj/machinery/atmospherics/get_save_vars()` `map_export.dm:133`; `/obj/item/pipe` `:139`; components (+`welded`) `code/modules/atmospherics/machinery/components/components_base.dm:22` |
| Pipenet gas contents | **No** (only turf `initial_gas_mix`) | — |
| Cables | Type path + `icon_state` yes; **no `get_save_vars()` override anywhere** | `code/modules/power/cable.dm:30,35-45` |
| Cable `cable_layer` | **Not written**; survives only because layer is a *subtype default* | same |
| Machines: `anchored` | Yes | `/atom/movable` `:101` |
| Machines: `component_parts` | **NO** — `grep "NAMEOF(src, component_parts)"` returns nothing (re-verified) | — |
| Machines: `panel_open` | **NO** — same | — |
| Machine per-type overrides | APCs (`code/modules/power/apc/apc_main.dm:156`), SMES (`code/modules/power/smes.dm:150`), power cells (`power_store.dm:41`), airlocks (`code/game/machinery/doors/airlock.dm:161`), buttons (`buttons.dm:40`), poddoors, air alarms (`_air_alarm.dm:90`), photocopier, painting signs | — |
| Container contents (closets, crates) | **NO.** Only via `/obj/proc/on_object_saved()` (`:53`, default null), and the only three implementations in the tree are ore silo (`:57`), noticeboard (`code/game/objects/structures/noticeboard.dm:16`), door-welded helper (`code/game/machinery/doors/door.dm:85`). The doc comment at `map_export.dm:50-51` claiming lockers save contents is **wrong** | — |
| Mobs | `/mob/living` only, **`/mob/living/carbon` explicitly skipped** (no humans), atom-level vars only — no inventory, mind, health or AI datum | `:298`, `:301` |
| Areas | **Type path only**, no area vars at all | `:253`, `:311` |
| Docking ports | **Yes**, incl. `dheight, dwidth, height, shuttle_id, width` (+ `roundstart_template` on stationary). A `/obj/docking_port` is a plain `/obj` so it survives the `/obj/effect` blacklist — **an exported ship rectangle includes a working mobile port** | `map_export.dm:124`; `code/modules/shuttle/stationary_port/stationary_port.dm:16` |
| `/obj/effect` | Blacklisted by default, except `/obj/effect/decal`, `/obj/effect/turf_decal`, `/obj/effect/landmark` | `:219` |
| Holograms / multi-tile tails | Dropped (`HOLOGRAM_1`, `loc != pull_from`) | `:284`, `:286` |

Two gotchas worth designing around:
- `tgm_encode()` (`:176`) strips `{ } " ; ,` from text values as an injection guard
  (`:180`) — **names/descs containing those characters are silently corrupted**.
- `tgm_encode()` does not handle pops, `new()`, `newlist()`, `icon()`, `matrix()`,
  `sound()` (`:189-191`); those fall through to a string.

**Assessment for (a):** `write_map()` is a genuine, working foundation for "save the
hull geometry and fixtures". It is enough for turfs, walls, pipes (with layer and
colour), cables, doors, windows, machine *presence* and anchored state — which is
exactly the brief's scope ("machines' presence but NOT items"). But note three
mismatches with a naive design:
1. **Turf vars require `SAVE_ATMOS`** — you cannot cheaply say "structure but no air"
   without also losing turf `dir`/`icon_state`.
2. **`component_parts` are not captured**, so a rebuilt machine is a stock-tier one.
   If that matters, a `get_save_vars()` override or an `on_object_saved()` per machine
   is needed — and `on_object_saved()` already exists as the designated escape hatch.
3. **The export path is client-side FTP with no server retention.** A "ship bay" needs
   its own in-memory/DB retention; `write_map()` returns a string, so retaining it is
   easy, but nothing today does so.
No `/datum/component/persistent`, no structural `SSpersistence`. `/datum/json_savefile`
(`code/datums/json_savefile.dm:6`) is prefs-only; painting persistence
(`code/controllers/subsystem/persistent_paintings.dm:302`) and
`/datum/outfit/save_to_file()` (`code/datums/outfit.dm:465`) are unrelated.
Python `tools/mapmerge2/dmm.py` (`save_tgm` `:269`) is **offline** merge tooling.

### 5.3 How modular ships are loaded

**Correction to the brief: there is no `/datum/overmap/ship/controlled` in this fork.**
The ship is **`/obj/structure/overmap/ship`**
(`voidcrew/modules/overmap/code/modules/overmap/ship.dm:14`). `/datum/overmap/*` exists
only as *planet behaviour* datums
(`voidcrew/modules/overmap/code/modules/overmap/behaviour/planets.dm:1`).

`/datum/map_template/shuttle/voidcrew` — `voidcrew/mapping/shuttles/_shuttle.dm:1`:
`prefix = "_maps/voidcrew/ships/"` (`:3`), `port_id = "ship"` (`:4`), plus `short_name`
(`:7`), `catalog_desc` (`:13`), `part_requirements` (`:20`), `job_slots` (`:23`),
`has_upgrade_slots` (`:29`), `upgrade_slot_ids` (`:32`), `theme` (`:36`),
`available_themes` (`:39`), `player_hidden` (`:42`), `force_purchasable` (`:45`).
Parent `/datum/map_template/shuttle` (`code/datums/shuttles/_shuttle.dm:1`) sets
`shuttle_id = "[port_id]_[suffix]"` and `mappath = "[prefix][shuttle_id].dmm"` in
`New()` (`:37-38`); `preload_size()` (`:42`) runs
`discover_offset(/obj/docking_port/mobile)` → `port_x_offset`/`port_y_offset`.

`voidcrew/modules/ship_upgrades/` contents: `_ship_upgrades.dm`,
`modular_map_root_ship.dm`, `ship_upgrade_selector.dm` (770 lines),
`ship_preview_assets.dm`, `admin_verbs.dm`, `ship_upgrades.toml`, `MAPPER_GUIDE.md`,
`TECHNICAL_GUIDE.md`, `ships/{delta,goon,kilo,phalanx,pill,scarab,test_modular}.dm`,
`previews/*.png` + `manifest.json`.

`/obj/modular_map_root/ship_upgrade` — `voidcrew/modules/ship_upgrades/modular_map_root_ship.dm:13`:
- `config_file = "voidcrew/modules/ship_upgrades/ship_upgrades.toml"` (`:15`)
- **`var/footprint` (`:24`)** — rows of `#`/`.` from the top down. The doc comment at
  `:22-23` states explicitly: **"The loader ignores it: module maps already use
  `template_noop` tiles outside the room."** It is metadata for the StrongDMM Ship
  Workshop / preview tooling only; nothing in DM reads it.
- `Initialize()` (`:29`) caches `SSshuttle.loading_ship` *before* the parent's
  `INVOKE_ASYNC(PROC_REF(load_map))` fires (`loading_ship` is nulled before the async runs).
- `load_map()` (`:37`) resolves `ship.upgrade_selections[key]` else
  `get_default_module_for_ship_slot()`; `load_module()` (`:76`) reads the TOML for the
  module directory, tries `get_themed_filename()` (`:110`) and falls back to the base
  file when `!fexists()`, then `new /datum/map_template/map_module` + `map.load()`
  (`:101-102`), then `qdel(src, force = TRUE)`.

Stitching mechanics — `code/modules/mapping/modular_map_loader/modular_map_loader.dm`:
`/obj/modular_map_root` (`:1`, `INITIALIZE_IMMEDIATE` `:14`),
`/datum/map_template/map_module` (`:40`) whose `load()` re-anchors via
`T = locate(T.x - x_offset, T.y - y_offset, T.z)` (`:46`), offsets discovered from
`/obj/modular_map_connector` (`:58`, `:71`). **Stitching = "the module's connector tile
lands on the root marker's tile".**

Registry datums — `voidcrew/modules/ship_upgrades/_ship_upgrades.dm`:
`/datum/ship_upgrade_module` (`:30`; `id, name, desc, slot, map_file, part_cost,
preview_icon, is_default, for_ship, for_theme, job_slots_add, job_slots_add_by_theme`;
self-registers at `:68`), `/datum/ship_theme` (`:83`; `id, name, desc, for_ship,
template_suffix, part_cost, is_default, upgrade_slot_ids, job_slots`; registers at `:104`),
`ensure_ship_upgrades_initialized()` (`:120`), `get_modules_for_ship()` (`:147`),
`get_themes_for_ship()` (`:179`), `get_module_job_definitions()` (`:246`),
`get_upgrade_slot_ids_for_theme()` (`:267`), `roll_random_ship_theme()` (`:292`),
`roll_random_upgrade_selections()` (`:306`).

The **merge-sim** is a unit test, not runtime code:
`code/modules/unit_tests/voidcrew_ship_assembly.dm` (header `:1-33`: "Nothing in this
file loads a ship. It reads the shipped `.dmm` files, runs the same placement arithmetic
`/datum/map_template/map_module/load()` runs, and asserts against the result."), with a
tile-flag bitfield at `:41-58`. Siblings `voidcrew_ship_hulls.dm`, `voidcrew_ship_modules.dm`.

### 5.4 How a ship gets its `shuttle_id`, mobile port and overmap object

1. `SSshuttle.create_ship(template, upgrade_selections, theme)` —
   `voidcrew/modules/overmap/code/controllers/subsystem/shuttle.dm:61`, wrapped in
   `run_template_load()` (the fork's serialization layer: `/datum/shuttle_template_load`
   `:8`, `acquire_template_load()` `:13`, `release_template_load()` `:27`,
   `run_template_load()` `:37`, guarding `preview_shuttle`/`loading_ship`/`SSair.can_fire`
   across yields).
2. `create_ship_impl()` — same file `:65`: theme rewrites the template *in place*
   (`suffix`, `mappath`, then re-`preload_size()`) at `:90-99`;
   `spawn_loc = SSovermap.get_unused_overmap_square_in_green_zone(tries = INFINITY)` (`:107`);
   `new /obj/structure/overmap/ship(spawn_loc)` (`:108`); `upgrade_selections`/`theme`
   set **before** map load (`:117-119`); `setup_from_template()` (`:123`);
   **`loading_ship = ship_to_spawn`** (`:130`); `SSair.can_fire = FALSE` (`:132`) →
   `action_load(...)` (`:133`); `loaded.current_ship = ship_to_spawn`, `ship.shuttle = loaded`
   (`:154-156`); `calculate_mass()` (`:164`);
   `SEND_SIGNAL(loaded, COMSIG_VOIDCREW_SHIP_LOADED)` (`:166`).
3. `setup_from_template()` — `voidcrew/modules/overmap/code/modules/overmap/ship.dm:682`:
   `source_template` (`:689`), `ship_team` (`:691`), job slots from theme-or-template
   plus `get_module_job_definitions()` (`:711-723`), **`ship_account = new(...)`** (`:730`)
   seeded with `starting_credits` 1000 (`:62`, `:731-732`),
   `SSovermap.simulated_ships += src` (`:742`), `clear_door_access()` (`:755`).
4. `shuttle_id` uniquification: `/obj/docking_port/mobile/register()` —
   `code/modules/shuttle/mobile_port/mobile_port.dm:239-250`, `SSshuttle.assoc_mobile`
   counter → `shuttle_id = "[shuttle_id]_[counter]"`, then `linkup()`.
   Mobile port subtype `/obj/docking_port/mobile/voidcrew` —
   `voidcrew/mapping/docking_port/_docking_port.dm:246` (`current_ship` backref `:267`,
   `spawn_points` `:270`, `cryo_console` `:273`).

### 5.5 What SSshuttle needs to load a template into a reservation

`SSshuttle.load_template()` — `code/controllers/subsystem/shuttle.dm:970` → `load_template_impl()` `:973`:
- `SSmapping.request_turf_block_reservation(width, height, 1, reservation_type = /datum/turf_reservation/transit)` (`:977-982`).
  **Voidcrew edit at `:983-991`:** a null reservation now returns FALSE with `log_mapping()`
  instead of upstream's `CRASH()`.
- `loading_template.load(bottom_left, centered = FALSE, register = FALSE)` (`:993`).
- Scans `get_affected_turfs()` for docking ports (`:1003-1013`): **exactly one
  `/obj/docking_port/mobile` is required** — extras are qdel'd and logged; a
  `/obj/docking_port/stationary` inside the template is a logged mapping error; **zero
  mobile ports aborts the import and `empty()`s the turfs** (`:1014-1022`).
- `post_load()` (`:1024`).

`SSshuttle.action_load()` — `:889` / `action_load_impl()` `:892`: clears a stale preview,
`load_template()`, picks `dest_dock` (explicit → `existing.get_docked()` when `replace`
→ **else `generate_transit_dock(preview_shuttle)`**, `:916-924`), `canDock()` check
(`:929-934`), `register(replace)` (`:939`), `mode = SHUTTLE_PREARRIVAL` +
`initiate_docking(dest_dock)` (`:940-944`), `postregister()` (`:953`).

**A `/obj/docking_port/stationary` is mandatory.** `generate_transit_dock()` —
`code/controllers/subsystem/shuttle.dm:631` — manufactures one when none is supplied
(angle math `:638`, sizes swapped for EAST/WEST `:646-652`, transit turf type `:659-668`,
reservation `:670-676`, placement from `M.return_coords(0, 0, dock_dir)` `:683-703`,
`/area/shuttle/transit` at `:712`).

Dimension matching — `canDock()` at `code/modules/shuttle/mobile_port/mobile_port.dm:287`:
```
dwidth  > stationary.dwidth                           -> SHUTTLE_DWIDTH_TOO_LARGE   (:294)
width-dwidth   > stationary.width-stationary.dwidth   -> SHUTTLE_WIDTH_TOO_LARGE    (:297)
dheight > stationary.dheight                          -> SHUTTLE_DHEIGHT_TOO_LARGE  (:300)
height-dheight > stationary.height-stationary.dheight -> SHUTTLE_HEIGHT_TOO_LARGE   (:303)
```
plus an occupancy check (`:306-315`). `override_can_dock_checks` on the stationary port
bypasses all of it (`:291`; declared `code/modules/shuttle/stationary_port/stationary_port.dm:14`).

**Assessment for (a):** rebuilding a saved ship *as a ship* is the hard part, and it is
gated by `load_template()`'s "exactly one mobile port" rule. Good news: `write_map()`
**does** save `/obj/docking_port` with `shuttle_id`/`width`/`height`/`dwidth`/`dheight`,
so an exported hull round-trips into something `load_template()` will accept. Rebuilding
it as an *inert structure* in a bay is far simpler — a plain
`/datum/map_template.load()` into a reservation, no port, no `SSshuttle` involvement.

### 5.6 Ship parts / prices

Two parallel currencies:
- **PARTS** (`GLOB.ship_part_classes`: `combat`/`science`/`trade`/`misc`) buy hulls,
  themes and modules. Hull cost `var/list/part_requirements`
  (`voidcrew/mapping/shuttles/_shuttle.dm:20`); theme cost `part_cost` on `/datum/ship_theme`
  (`_ship_upgrades.dm:95`); module cost `part_cost` on `/datum/ship_upgrade_module`
  (`_ship_upgrades.dm:42`; e.g. `ships/delta.dm:131` `list(PART_CLASS_TRADE = 6)`,
  `:149` `list(PART_CLASS_COMBAT = 10)`, `:203` `list(PART_CLASS_SCIENCE = 6)`).
  Upstream `credit_cost` on `/datum/map_template/shuttle` (`code/datums/shuttles/_shuttle.dm:22`)
  is **unused** by the voidcrew shop.
- **CREDITS** in `GLOB.ship_economy_db` — per-ckey, cross-round, awarded at round end
  (`voidcrew/modules/shuttle/ship_parts/user_client.dm:46`, reason `"round_end_reward"`)
  and by admin verb (`voidcrew/modules/ship_upgrades/admin_verbs.dm:62`).

Purchase UI `/datum/ship_upgrade_selector` — `voidcrew/modules/ship_upgrades/ship_upgrade_selector.dm:22`,
tgui `"ShipUpgradeSelector"`. `can_afford_theme()` `:653`, `can_afford_module()` `:714`,
both spending through `GLOB.ship_economy_db.spend_parts()` (`:699`, `:760`).
`ui_act("confirm")` `:615` re-validates and invokes the completion callback (`:644`).
Hull unlock `/proc/attempt_ship_unlock()` — `code/modules/ship_purchase/ship_catalog_ui.dm:172`.
Note `:214-219`: **no compensating transaction** — if `unlock_ship()` fails after
`spend_parts()` succeeded, the parts are simply gone.
Helpers: `ship_template_total_part_cost()` `:113`, `is_ship_free()` `:127` (also TRUE under
`CONFIG_GET(flag/free_ships)`), `get_purchasable_ship_templates()` `:154`.

**Dead code warning:** `code/modules/ship_purchase/transaction_helpers.dm` (550 lines,
`purchase_ship_unlock()` `:34`, credits-based with SQL retry/refund against a
`player_credits` table) has **no callers**. The live path is parts-based.

---

## 6. Ship account and payments

### 6.1 How ships hold money

`var/datum/bank_account/ship/ship_account` —
`voidcrew/modules/overmap/code/modules/overmap/ship.dm:60`; `starting_credits = 1000` (`:62`).
Created in `setup_from_template()` (`:730`) as
`new(newname = ship_team.name, job = job_slots[1], player_account = FALSE)` and seeded at
`:731-732` with `"Fleet: commissioning funds"` — **money is minted, not transferred from
anywhere**. `QDEL_NULL(ship_account)` in `Destroy()` (`:778`).

`/datum/bank_account/ship` — `voidcrew/modules/cargo/bank_account.dm:54-59`. Thin:
`New()` registers into `SSeconomy.department_accounts`, `Destroy()` removes it. **It has
no id, no owner ckey, and no back-pointer to the ship** (the `ship` argument at `:54` is
accepted and discarded). Contrast `/datum/bank_account/outpost`, which *does* carry
`var/datum/weakref/claim` (`outpost_services.dm:113`).

Fork edits on the parent `/datum/bank_account` (`voidcrew/modules/cargo/bank_account.dm`):
`siphon_lock_until` (`:9`), `mark_siphoned()` (`:18`), `is_siphon_locked()` (`:21`),
`forced_withdraw(amount, reason)` (`:33-40`), and a `has_money()` override (`:48-51`) that
returns FALSE while siphon-locked — load-bearing, because upstream `adjust_money()` calls
`has_money()` on negative amounts, so a frozen account refuses **every** spend path
automatically.

**Crew ID cards point at the ship account.** `register_crewmember()` —
`ship.dm:1004-1021`: the crewmate's personal `/datum/bank_account` is qdel'd,
`card.registered_account = ship_account` (`:1017`), `ship_account.bank_cards += card`
(`:1018`), `mind.assigned_role.paycheck_department = ship_team.name` (`:1021`).
**Consequence: every trader purchase made by a crewmember is already "charged to the ship
account".** Bank machine link at `voidcrew/modules/cargo/bank_machine.dm:144-155`;
`link_id_account()` (`:69-95`) lets a *current crew member* rebind an ID.

**The helm console never touches money** — zero `ship_account`/`adjust_money` references
in `_helm.dm`.

**No DB persistence for `ship_account`.** The `GLOB.ship_economy_db` tables are per-ckey
blueprint-unlock scoped. Migration `SQL/migrations/voidcrew_ship_parts.sql` defines
exactly the 7 tables listed in §1.9. `SQL/database_changelog.md:20-38` describes a
*different* six-table v5.33 design pointing at `SQL/ship_economy_phase0_migration.sql`,
**which does not exist** — the changelog is stale. `config/dbconfig.txt:6` has
`SQL_ENABLED` commented out (commit `63c74775c04 "disabled db by default lol"`), so every
DB proc short-circuits in the default config.

### 6.2 Helm console and docking requests — who approves what

DM: `voidcrew/modules/shuttle/helm/_helm.dm` (1363 lines), `/obj/machinery/computer/helm`.
tgui: `tgui/packages/voidcrew_tgui/interfaces/HelmComputer.tsx` (4725 lines).

**For player outposts: the SHIP requests, the OUTPOST OWNER approves. The ship's helm
plays no part in approval.** Chain:
1. Helm `ui_act("dock")` `_helm.dm:1249-1291` (or `act_overmap` `:1126-1138`, or autopilot
   arrival `voidcrew/modules/overmap/code/modules/overmap/ship_autopilot.dm:365`)
2. → `overmap_object_act()` `ship.dm:1864-1869`, which `INVOKE_ASYNC`s `ship_act()`
3. → `player_outpost.dm:582-672`, line `:594` calls `get_docking_denial(acting)`
4. → the gate at `player_outpost.dm:674-695` (see §1.4). In `REQUEST` mode it
   **side-effect-registers** the request and returns "hold position"
5. Owner approves at the **outpost management console**, and
   `approve_dock_request()` auto-resumes the approach (`player_outpost.dm:704-705`)

**There is no signal** for docking requests — direct proc calls plus `SStgui.update_uis()`
via `on_dock_requests_changed()` (`outpost_management.dm:46-48`).

Helm ui_data docking fields (`_helm.dm:339-520`): `state` `:388`, `docked` `:389`,
`dockOptions` `:493` (built `:472-492`, each `{name, ref}`), `dockAssistMaxSpeed` `:463`,
`undockCooldown`/`Remaining` `:496-497`, `undockLocked`/`undockLockoutRemaining` `:500-501`,
`integrityLockout` `:505-506`, `dockWarmup`/`Remaining` `:509-510`,
`undockWarmup`/`Remaining` `:513-514`, `otherInfo` `:371-386`
(`{name, integrity, hazard, ref}` per same-tile object), `isAbandoned` `:345`,
`transmissions` `:409-420`.
Option label source: `describe_dock_candidate()` `_helm.dm:663-667` →
`get_dock_description()`; candidate list `get_dock_candidates()` `:675-682`.
The outpost's own label is `"[name] (hangar berth)"` (`player_outpost.dm:572-573`) with an
explicit comment: *"Access control still runs on the actual dock attempt, this only
promises the button will ask."*
Helm act() docking actions: `"dock"` `:1249`, `"act_overmap"` `:1126`, `"undock"` `:1322`,
`"autopilot"` with `params["dock"]` `:1176-1192`, `"autopilot_cancel"`,
`"claim_abandoned"` `:1080-1092`, `"bluespace_jump"` `:1240`, `"broadcast"` `:1059`.
TSX: `DockOption` `HelmComputer.tsx:213-218`, `dockOptions` `:323`, `DockPickerMenu`
`:3352-3385` dispatching `act('dock', {target: option.ref})` at `:3381`/`:4475`.

**Ship-to-ship docking is a symmetric handshake**, and a better model for a two-sided fee
agreement: `/obj/structure/overmap/ship/ship_act()` at `ship.dm:3813-3910` — ship A clicks
B, `pending_dock`/`pending_dock_target` set on A (`:3905-3906`) with a 30-second
`clear_pending_dock` timer (`:3909`); B accepts by clicking A back (`:3870-3888`).
Helm label `"[label] (request docking)"` —
`voidcrew/modules/overmap/code/modules/overmap/ship_sensors.dm:276-280`.

### 6.3 Existing charge-with-consent patterns

House pattern: a pure `*_denial()` predicate feeding **both** the tgui (as a disabled
state / tooltip) and the charge proc, then `has_money()` → `adjust_money(-x, reason)` with
the return value checked. `tgui_alert` confirmation is reserved for *irreversible ownership*
actions, not money.

- **A — Outpost advert from the treasury (closest analogue to a docking fee).**
  `advert_denial(user)` `outpost_management_ui.dm:261-272` is the single source of truth;
  surfaced as `data["advert_denial"]` and `data["advert_cost"]` (`:96`, `:93`) and rendered
  at `tgui/packages/tgui/interfaces/OutpostManagement.tsx:51,592,617`. **This is already
  the "show the price before you confirm" data flow.** `buy_advert()` `:274-289` re-runs
  the denial server-side, then `adjust_money(-OUTPOST_ADVERT_COST, "Paid to Colonial
  Registry by …")`, setting `advert_error = "Payment declined"` on FALSE with no side effects.
- **B — Trader shop SKU from the buyer's ID account.** `voidcrew/modules/trade/shop.dm`:
  `can_afford()` `:487-494`, `get_denial_reason()` `:517-534`, `try_purchase()` `:540-565`
  (validates the credit half *before* consuming vouchers, `:547-551`, then
  `adjust_money(-credit_price, "Trader Outpost: [name]")` `:555`).
  `get_account()` `:589-591` = `user.get_idcard(TRUE)?.registered_account`.
- **C — Ship-account cargo order, settle-or-leave-in-cart.**
  `settle_ship_order(account)` `code/modules/cargo/order.dm:110-130`: double-payment guard
  (`:112`), then on refusal `ship_settlement_error = "Insufficient credits; order remains
  in the cart."` (`:125-127`). Caller turns it into a per-order
  `ship_notify(... SHIP_NOTIFY_WARNING)` — `voidcrew/modules/cargo/shipping/purchasing.dm:33-40`.
- **D — Bounty escrow with refund-on-failure.**
  `voidcrew/modules/npc_ships/code/bounty/bounty_subsystem.dm:226-252`: balance precheck
  `:235`, `adjust_money(-reward, "Bounty: escrow")` with abort on FALSE `:242-243`,
  compensating re-credit if datum creation fails `:248`. Console-side gate with feedback at
  `voidcrew/modules/missions/mission_board.dm:370-378` (`is_siphon_locked()` →
  `balloon_alert(usr, "accounts locked - intrusion!")`).
- **E — `tgui_alert` confirm-then-revalidate (ownership, not money).**
  `confirm_ownership_action()` `outpost_management_ui.dm:254-255` paired with
  `ownership_prompt_valid()` `:257-259`, which re-validates identity, authority and UI
  state *after* the sleep. Also `_helm.dm:1240-1244` before `calibrate_jump()`.
  **This is the template for "confirm then charge".**
- **F — the only existing rental/service fee:** `OUTPOST_LOCKER_RENTAL_FEE` charged from
  an ID account at `voidcrew/modules/trade/outpost_amenities.dm:122-126`.

### 6.4 Where a fee could surface, ranked

1. **`get_dock_description()` → `dockOptions[].name`** (`player_outpost.dm:569-573` →
   `_helm.dm:663-667` → `HelmComputer.tsx:3352-3385`). The outpost already owns this
   string and the helm renders it verbatim in the picker the crew clicks. Cheapest place
   to show "Outpost Foo (hangar berth — 500 cr)". Cosmetic only.
2. **`otherInfo[].hazard` via `get_hazard_note()`** (`_helm.dm:379-383`) — the comment at
   `:380-381` describes it as exactly "what going down there costs, on the card the crew
   reads with a finger on the Dock button". A structured `fee` field beside it follows the grain.
3. **`get_docking_denial()`** (`player_outpost.dm:674-695`) — the only place today that
   could both quote *and* charge, since it holds both the outpost and the `acting` ship
   (hence `acting.ship_account`). Structural caveat: it is reached through an
   `INVOKE_ASYNC`'d `ship_act()` (`ship.dm:1869`) and returns a plain string, so adding a
   blocking `tgui_alert` there needs the `ownership_prompt_valid()` re-validation discipline.

---

## 7. Ship destruction / abandonment / durable identity

### 7.1 The abandonment ladder

Driven by `SSovermap.sweep_derelicts()` —
`voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm:203-267` (documented
`:170-202`), at most one despawn per sweep.
Clocks (`voidcrew/_DEFINES/overmap.dm`): `SHIP_SITE_DEAD_UNDOCK_TIME` 5 MIN (`:97`),
`SHIP_CREWLESS_ABANDON_TIME` 20 MIN (`:76`), `SHIP_DERELICT_DESPAWN_TIME` 20 MIN (`:81`).
Ship state vars (`ship.dm:34-50`): `abandoned` `:35`, `abandoned_at` `:40`,
`crewless_since` `:44`, `site_dead_since` `:48`, `site_dead_undock_refused` `:50`.

- `has_active_crew()` `ship.dm:1637-1663` — living, client-having, non-DEAD team members
  either on the hull's z or within `docked.contains_site_turf()`. Ghosted/cryoed/logged-off
  count for nothing.
- `abandon_ship(crash = TRUE)` `ship.dm:1057-1096` — `abandoned = TRUE`, `abandoned_at`,
  `joining_allowed = FALSE`, **nulls `join_password` and clears `password_cleared_ckeys`**
  (`:1064-1065`), clears `crew_only_airlocks`, snapshots then **empties** the team
  (`:1075-1080`), optional `enter_integrity_failure()`, notifies ex-crew (`:1094-1096`).
  **`ship_account` is untouched — the credits survive abandonment and go to whoever claims the hull.**
- `claim_abandoned_ship(claimer)` `ship.dm:1379-1418` — clears the abandoned flags,
  **recreates `ship_team` if missing** (`:1392-1395`), `add_member()`,
  `password_cleared_ckeys[ckey] = TRUE`, `claimed_captain`, `grant_captain_management()`.
  Reached from helm `ui_act("claim_abandoned")` `_helm.dm:1080-1092`.
- `despawn_derelict()` `ship.dm:1459-1500+` — refuses while a connected living player
  `is_aboard()` (`:1465-1467`) or a guest ship is parked inside (`:1470-1472`); releases the
  berth via `release_berth_flags(site)` + `site.on_ship_undock_complete(src)` (`:1487-1488`).
- `destroy_ship(force, ignore_crew)` `ship.dm:1443+` — `force = FALSE` redirects to `abandon_ship`.
- `Destroy()` `ship.dm:771+` — `detach_shuttle()` then `owned_shuttle?.intoTheSunset()`
  (`:774-775`), `QDEL_NULL(ship_account)` (`:778`), `QDEL_NULL(ship_team)` (`:782`).

`fix/hangar-abandonment` is **stale/divergent**: `git diff --stat HEAD fix/hangar-abandonment`
= 93 files, +695/−4436; tip `92f5ed13c99`. Not pending work.

### 7.2 Durable per-ship identity — **there is none**

| field | file:line | lifetime | durable id? |
|---|---|---|---|
| `name` / `display_name` | `ship.dm:81`; rename `:2998-3044` | renameable every 5 min (`SHIP_RENAME_COOLDOWN`, `ship.dm:8`) | **No.** `set_ship_name()` validates only text/length/cooldown (`:3000-3012`) — **names are not unique-checked; two ships may share one.** |
| `ship_team` (`/datum/team/voidcrew`) | `ship.dm:64`; type `voidcrew/modules/teams/_team.dm:5-7` | `QDEL_NULL` in `Destroy()` (`:782`); **emptied not deleted** by `abandon_ship()`; **recreated fresh** by `claim_abandoned_ship()` (`:1392-1395`) | **No** — not stable across abandon→claim |
| `ship_account` | `ship.dm:60` | qdel'd in `Destroy()`; survives abandon/claim | no id; holder string = ship name, mutated on rename (`:3025-3028`) |
| `claimed_captain` / `acting_captain` | `ship.dm:99`, `:102` | mind refs | no ckey stored |
| `password_cleared_ckeys` | `ship.dm:76` | **wiped by `abandon_ship()` (`:1065`)** | closest to "owner ckeys", deliberately not durable |
| `source_template` | `ship.dm:26` | **nulled in `Destroy()` (`:773`)** | type path only |

**No `ship_id`, no UID, no `owner_ckey`, no DB row, no stable GLOB key.** The only
`owner_ckey` hits in the tree are on *outposts* (`outpost_deed.dm:20`, `outpost_relay.dm:36`).

**The existing idiom for "this belongs to that crew" is a weakref to the
`/datum/team/voidcrew`, plus a name snapshot.** Two working precedents:
- `/obj/structure/extraction_point` (fulton beacon) — `voidcrew/modules/mining/edits/fulton.dm:11,13,31`:
  `owner_team_ref` + `owner_mind_ref`, set by `set_beacon_owner()` (`:20-41`), checked by
  `can_configure()` (`:44+`).
- `/obj/structure/destructible/garrison_standard` — `voidcrew/modules/loot/uniques/armory.dm:596-600,613-620,641-650`:
  `owner_team_refs` (a **list** of weakrefs), `planter_ref` fallback, `owner_name` snapshot
  for examine, membership test `flies_our_colors()` (`:641-650`) via
  `LAZYFIND(friendly.mind.ship_teams, crew_team)`.
The outpost does the coarse-grained version: `founder_ckey` + `founder_name` +
`founder_mind` weakref (`player_outpost.dm:25-31`), with `is_owner_crew_ship()` resolving
through `owner_mind.ship_teams` (`:196-202`).

**Assessment for (a):** *"tie a saved structure to the same ship and detect the original is
gone"* is achievable but needs a deliberate key, because no durable one exists:
- A `WEAKREF(ship)` resolves null after `Destroy()` — that is the "it's gone" signal, and
  `abandoned` / `abandoned_at` distinguish "derelict but alive" from "despawned".
  **A weakref to the ship object is more stable than one to its team**, because
  `abandon_ship()` keeps the team datum alive while `claim_abandoned_ship()` may substitute
  a brand-new one.
- Nothing survives a full despawn except a **ckey snapshot** (and ckeys are what the outpost
  already uses for ownership, builders, residents and cryo cooldowns).
- Ship **names are not unique**, so they are unusable as a key, and two same-named ships
  would already collide on `SSeconomy.department_accounts` and paycheck routing
  (`ship.dm:1021`, `bank_account.dm:55`) — INFERENCE.

### 7.3 Ownership / crew membership tracking

`/datum/team/voidcrew` — `voidcrew/modules/teams/_team.dm:5-7`
(`var/obj/structure/overmap/ship/ship`). The mind side is `mind.ship_teams`, a **lazy list**
— a mind can belong to several ships.
`add_member()` `_team.dm:9-22` dedups via `LAZYFIND`, `LAZYADD`s, and attaches a silent
`/datum/antagonist/crew` carrying `crew_team` (`voidcrew/modules/antagonist/crewmember/crew.dm:13`).
`remove_member()` `_team.dm:24-35+`.
Two deliberately different add paths:
- `register_crewmember()` `ship.dm:1004-1021` — **fresh spawns**: team + password clearance
  + folds the personal bank account into `ship_account` + `mind.wipe_memory()`.
- `enlist_crewmember()` `ship.dm:1038-1047` — **already-living players** (invite accept,
  outpost claim): team + manifest + password clearance only; no memory wipe, no banking
  change, and does **not** strip other ship memberships (documented `:1024-1036`).
Standard lookup: `/proc/get_crew_ship(mob/user)` — `voidcrew/modules/trade/shop.dm:670-676`,
returns the first team in `user.mind.ship_teams` that still has a `ship`. Used by the deed,
the embargo, the contract board and outpost claiming.
Access layers: `joining_allowed` (`ship.dm:67`), `join_password` (`:71`),
`password_cleared_ckeys` (`:76`), `crew_only_airlocks` + `GLOB.crew_locked_ships` (`:81`),
`crew_applications` (`:96`), `pending_invites` (`:94`). **There is no `ship_access` var.**
No `/datum/job` is per-ship-instance; `job_slots` / `initial_job_slots` (`ship.dm:122,124`)
are assoc `job datum -> remaining slots`, and paycheck routing is by *string*
(`paycheck_department = ship_team.name`, `:1021`).

---

## 8. Cloning / body storage / respawn

### 8.1 `/obj/machinery/clonepod` does NOT exist

**VERIFIED personally:** `grep -rn "clonepod|clone_pod" --include=*.dm .` → **zero hits**.
Likewise `/datum/component/cloning` → zero. Upstream cloning is fully removed.

### 8.2 What replaced it: `/obj/machinery/cloning_vat`

`voidcrew/modules/cloning/cloning_vat.dm` (474 lines; the **only** file in
`voidcrew/modules/cloning/`). Doc header `:1-28` (I read it directly).
- A **living, conscious** human imprints at the vat (`try_imprint()` `:281`,
  `do_imprint()` `:311`), binding to the **mind datum**
  (`imprint_mind_ref = WEAKREF(user.mind)`, `:314`).
- The vat grows a mindless body over `CLONING_VAT_GROWTH_TIME` = 12 MINUTES (`:31`),
  reduced up to 30% by matter-bin tiers (`RefreshParts()` `:82-91`).
- Growth is driven by `/obj/machinery/cloning_vat/process(seconds_per_tick)` (`:180`) —
  i.e. **SSmachines**, no custom subsystem. Unpowered/unanchored decays at
  `CLONING_VAT_DECAY_MULT` 0.5 (`:33`); a ready clone stays viable down to
  `CLONING_VAT_READY_BAND` 0.95 (`:36`).
- Death hook `check_death_notify()` (`:236`) throws a `notify_action` toast at the
  imprinted player's ghost; `attack_ghost()` (`:274`) → `try_claim()` (`:281`) wakes the
  ghost in the clone. **The old corpse and its gear stay where they fell.**
- One imprint per vat; several vats = several stored lives. Rules in the header: no cloning
  corpses, no claiming while the imprinted mind's body still lives, suicided/DNR ghosts may
  still claim, re-imprinting discards the old imprint.

### 8.3 `voidcrew/modules/cryo/` — arrival point and round exit, NOT body storage

Three `.dm` files: `console.dm` (221), `despawn.dm` (319), `machine.dm` (138), + `icons/cryogenic.dmi`.

- **`machine.dm` — `/obj/machinery/cryopod` (`:2`)** registers itself as a **spawn point**
  on its ship's mobile port (`linked_ship.spawn_points |= src`, `:38`, `relink_to_ship()`
  `:53-70`) and on player outposts as `linked_outpost.resident_pods |= src` (`:62`).
  `INDESTRUCTIBLE|LAVA_PROOF|FIRE_PROOF|UNACIDABLE|ACID_PROOF` (`:10`) and
  `INTERACT_MACHINE_OFFLINE` (`:13`) — deliberately works on a dead ship.
  `relink_to_ship()` re-runs on every `Moved()` (`:72-77`).
  `crew_can_modify()` (`:100-109`): outpost → `is_resident(user) || can_build(user)`;
  ship → mind in `owner.ship_team.members`; unlinked/abandoned → anyone.
- **`despawn.dm` — voluntary round exit.** `try_return_to_cryo()` `:105` →
  `begin_cryo_countdown()` `:165` → `finish_cryo_countdown()` `:184` → `do_cryo_despawn()` `:197`.
  `CRYO_DESPAWN_GRACE` 15 s (`:47`), `CRYO_REJOIN_COOLDOWN` 10 MINUTES (`:49`).
  **Everything the leaver carries is `qdel`'d** (`:238-245`) plus a sweep of pod contents
  (`:254-255`) — an explicit anti-dupe rule. Blocked while carrying
  `GLOB.cryo_undeletable_items` = `/obj/item/ship_key`, `/obj/item/mission_recovery`
  (`:75-78`, checked `:83-87`). Cooldown ledger `GLOBAL_LIST_EMPTY(cryo_rejoin_cooldowns)`
  (`:52`) keyed `"[ckey]@[REF(ship)]"` (`:61`) and `"[ckey]@[REF(home)]"` for outposts
  (`:219`), read by `/proc/cryo_rejoin_wait()` (`:58`). `release_ship_seat()` (`:270`) puts
  the job slot back capped at `min(initial*2, 6)` (`:274`). `detach_from_crews()` (`:284`)
  strips the mind off every `/datum/team/voidcrew`. The player returns to the **lobby**
  (`new /mob/dead/new_player()` + `PossessByPlayer()`, `:233-234`), not a ghost.
- **`console.dm` — `/obj/machinery/computer/cryopod` (`:11`)**, tgui `"CryoStorageConsole"`
  (`:37`): toggles `ship.joining_allowed` (`:190`), ship memo, captain elections, and
  **per-job slot counts** with a 2-minute cooldown (`adjustJobSlot` `:201-211`, hard cap 6).
  The ship's **last** console cannot be deconstructed (`:103-111`).

### 8.4 How a dead player gets back in — four routes

1. **Cloning vat** (pre-paid): ghost clicks a grown, self-imprinted vat →
   same character, new body (`cloning_vat.dm:274`, `:281`).
2. **Respawn button → lobby → ship join menu.** `voidcrew/edits/mobs/ghost_respawn.dm` grants
   `/datum/action/cooldown/respawn` on `create_mob_hud()` (`:102-109`); `Activate()` calls
   `abandon_mob()` (`:90`). Config `config/config.txt:135` `ALLOW_RESPAWN 1`, `:138`
   `RESPAWN_DELAY 4200` (**7 minutes**). Then `/datum/ship_join_menu`
   (`voidcrew/edits/mobs/ship_join_menu.dm`); `get_joinable_ships()` (`:23`) requires
   `length(candidate.shuttle.spawn_points) > 0 && candidate.joining_allowed` (`:28`).
   Spawn: `voidcrew/edits/mobs/new_player.dm:244`
   `var/atom/destination = pick(joined_ship.shuttle.spawn_points)` — **the spawn point list
   is literally the ship's cryopods**; `/obj/machinery/cryopod/JoinPlayerHere()`
   (`voidcrew/modules/cryo/machine.dm:111`) closes the pod over the arrival.
3. **Join an outpost as a resident** — `/mob/dead/new_player/proc/join_outpost()`
   (`outpost_residents.dm:73`), gated by `resident_admission_error()` (`:49-67`): outpost
   open, ckey not blocked, clearance/password satisfied, cryo cooldown expired, and an
   `available_resident_pod()` (`:39-47`) — an anchored, unoccupied, unbroken cryopod linked
   to that outpost.
4. **Requisition a fresh hull** — `can_requisition_hull()`
   (`voidcrew/edits/mobs/ship_join_menu.dm:57`); the cryo cooldown does not apply.

**There is no body-storage or corpse-retrieval mechanic.** Death is either covered by a
pre-grown vat clone, or a full character reset through the lobby after 7 minutes.

**Assessment:** design goal (d) and the "ship bay" both intersect here. `resident_pods` +
`join_outpost()` already give an outpost a *population*, complete with per-ckey clearance,
a password mode, a block list and a rejoin cooldown. An outpost job market would reuse that
roster verbatim. The vat is the only "stored life" concept and is per-machine, mind-bound,
and SSmachines-ticked — a clean precedent for an outpost-hosted service that costs
uptime/power rather than credits.

---

## 9. Construction console (full detail)

Base type is **upstream**: `/obj/machinery/computer/camera_advanced/base_construction` at
`code/game/objects/structures/construction_console/construction_console.dm:10`.
The fork's ship subtype is at
**`voidcrew/modules/shuttle/construction/construction_console.dm:954`**.

`voidcrew/modules/shuttle/construction/`:

| file | lines | contents |
|---|---|---|
| `construction_console.dm` | 2177 | internal RCD/RTD/RPD/RLD, the `/ship` console, envelope checks, silo link, shuttle expansion, port relocation, tgui |
| `hull_survey.dm` | 1568 | `hull_claim_*` envelope rules, `validate_hull_claim()` |
| `construction_actions.dm` | 691 | the drone's granted actions |
| `repair_drones.dm` | 638 | repair drone mobs |
| `construction_queue.dm` | 394 | `/datum/ship_construction_job`, brush sizes, queue worker |
| `repair_damage.dm` | 251 | `SUBSYSTEM_DEF(ship_repairs)` |
| `construction_areas.dm` | 140 | `survey_ship_room()` compartment flood-fill |
| `repair_drone_parts.dm` | 145 | drone parts |
| `construction_decoration.dm` | 126 | decal painter |
| `construction_drone.dm` | 24 | `/mob/eye/camera/remote/base_construction/ship` |

### 9.1 Upgrade disks

Base `/obj/item/ship_construction_upgrade` —
`voidcrew/modules/shuttle/construction/construction_upgrades.dm:12`, `var/upgrade_flags` (`:19`).
Flags in **`voidcrew/_DEFINES/ship_construction.dm:7-18`**.

| disk | file:line | flag | unlocks |
|---|---|---|---|
| `/rtd` | `construction_upgrades.dm:21` | `UPGRADE_RTD` 1<<0 | floor tiles; creates `internal_rtd` |
| `/rpd` | `:28` | `UPGRADE_RPD` 1<<1 | atmos/disposal pipes |
| `/rld` | `:35` | `UPGRADE_RLD` 1<<2 | lights/glowsticks |
| `/tray` | `:42` | `UPGRADE_TRAY` 1<<3 | T-ray, pipe-connection, thermal modes |
| `/servo` | `:49` | `UPGRADE_SERVO` 1<<4 | build speed ×0.75 |
| `/servo/mk2` | `:56` | `SERVO_MK2` 1<<5 | ×0.5 |
| `/servo/mk3` | `:61` | `SERVO_MK3` 1<<8 | ×0.2 |
| `/servo/mk4` | `:65` | `SERVO_MK4` 1<<9 | ×0 (instant) |
| `/queue` | `:69` | `UPGRADE_QUEUE` 1<<6 | 128-job queue (`SHIP_CONSTRUCTION_QUEUE_LIMIT`) |
| **`/area`** | `:73` | `UPGRADE_AREA` 1<<7 + QUEUE | **2×2 and 3×3 build brushes** |
| `/repair` | `:82` | `UPGRADE_REPAIR` 1<<10 | flight-damage journal + repair drones |
| `/decal` | `:86` | `UPGRADE_DECAL` 1<<11 | remote decal painter |

Unlock state lives in `var/console_upgrades = NONE` on the console
(`construction_console.dm:975`), set by `item_interaction()` (`:1233-1240`,
`console_upgrades |= upgrade_disk.upgrade_flags`), which also lazily constructs the
internal tools and **inherits the already-linked silo** (`:1257-1288`), ending with
`refresh_actions()` (`:1291`).
Speed: `get_build_speed_mod()` (`:1040-1049`, highest tier wins) → `internal_rcd.delay_mod`
via `update_build_speed()` (`:1058-1061`); mods at
`voidcrew/_DEFINES/ship_construction.dm:22-25`.
Area brush gating: `construction_queue.dm:191` and `:366`; exposed to tgui as
`"areaUnlocked"` (`:344`).
**Acquisition is techweb research, not cargo:** designs at
`voidcrew/modules/shuttle/design.dm:90+`, nodes at
`voidcrew/modules/research/techweb_nodes.dm:34,35,45,46,56,66,76` (early tiers) and
`:692` (queue), `:700` (area), `:708` (repair), `:716` (servo mk3), `:724` (servo mk4).

**This matches the user rule already in the private notes**: don't require earlier disks to
install another, keep progression in R&D. Verified: `item_interaction()` only rejects a disk
whose flags are *already* fully installed (`:1236`) — there is no prerequisite chain.

### 9.2 Build envelope

Ship console authority — `construction_console.dm:1647-1671`:
```dm
if(is_in_shuttle_area(T)) return TRUE
if(!is_adjacent_to_shuttle(T)) return FALSE
if(T.density) return FALSE
if(!is_valid_expansion_area(T)) return FALSE
return TRUE
```
- `is_in_shuttle_area(T)` (`:1583-1589`): `return (get_area(T) in port.shuttle_areas)` —
  **area ownership via the ship's mobile docking port**, not z-level, not `/area/ship`.
- `is_adjacent_to_shuttle(T)` (`:1594-1600`) → `hull_claim_touches_port()`
  (`hull_survey.dm:889-896`), any **cardinal** neighbour in `port.shuttle_areas`.
- `is_valid_expansion_area(T)` (`:1606-1607`) → `hull_claim_area_valid()`
  (`hull_survey.dm:878-886`: rejects `/area/ruin` and `isshuttleturf()`, accepts only
  `/area/space` or `/area/overmap_encounter/planetoid`) **or** `can_build_over_hangar()`
  (`construction_console.dm:1610-1625`: `/turf/open/indestructible` in
  `/area/voidcrew/outpost_hangar`, no `TRAIT_OUTPOST_PROPERTY` fixture, **and
  `map_regions_match(get_turf(src), target)`**).
- Size/legality: `validate_hull_claim()` (`hull_survey.dm:903+`) — `HULL_SURVEY_MAX_TILES`
  cap (`:910`), rejects enclosures open to >1 hull (`:916`), `hull_size_refusal()` (`:920`),
  port-overhang reseatability (`:929`).

Outpost override replaces the whole envelope (`outpost_construction.dm`):
`is_in_shuttle_area()` → area identity (`:70-71`); `is_adjacent_to_shuttle()` →
**`return FALSE`** (`:73-74`); `can_move_to()` / `can_build_at()` → `is_turf_buildable()`
(`:76-80`); `get_docking_port()` → null (`:58-59`); `expand_shuttle_to_turf()` →
`adopt_turf()` (`:84-88`).

Access gate: `can_use()` (`construction_console.dm:1491-1512`) requires ship connection +
`is_crew_member()` + `can_operate()` (ship must be docked). The outpost overrides both.

### 9.3 Ore silo link

Silo is upstream (`/obj/machinery/ore_silo`, `code/modules/mining/machine_silo.dm:26`); the
fork's only change is `ID_required = FALSE` (`voidcrew/edits/ship_access.dm:186`).
The console's RCD gets the component at construction (`construction_console.dm:1008-1010`):
```dm
internal_rcd.construction_upgrades |= RCD_UPGRADE_SILO_LINK
internal_rcd.silo_mats = internal_rcd.AddComponent(/datum/component/remote_materials, mapload, FALSE)
```
Linking is by **multitool buffer** — `multitool_act()` `:1311`, gated at `:1319-1322`:
```dm
var/obj/machinery/ore_silo/silo = M.buffer
if(!same_service_site(src, silo))
	balloon_alert(user, "silo belongs to another site")
	return TRUE
```
and per-device at `:1297-1298` (`link_internal_device()` re-checks `same_service_site`).
`get_linked_silo()` `:1307`.
`same_service_site()` is quoted in §1.11; its fallback `is_valid_z_level()` is
`code/__HELPERS/levels.dm:13-19` (**note: it returns TRUE for any two station levels**, and
in this fork every ship z is a station level).
There is a **second, independent** same-z check inside the component:
`/datum/component/remote_materials/proc/check_z_level()` at
`code/datums/components/material/remote_materials.dm:190-194`, called at `:137` (multitool
link on ordinary machines) and `:198` (`on_hold()`) — **and this is the proc the voidcrew
override at `outpost_research.dm:24-29` replaces.**
Silo consumption rate `SHIP_RCD_SILO_USE_AMOUNT (SHEET_MATERIAL_AMOUNT / 4)`
(`construction_console.dm:19`); deconstruction refunds go back into the silo
(`refund_materials()` `:258`, `can_refund_materials()` `:251`).

**Flagged asymmetry (INFERENCE, from a delegated read, matches the `fix/rcd-silo-same-z` branch
name):** `/obj/item/construction/rcd/internal/ship/useResource()`
(`construction_console.dm:202-220`) goes straight to
`silo_mats.mat_container.has_enough_of_material()` / `use_materials()` with
`SILICON_OVERRIDE`, never calling `can_use_resource()`. `checkResource()` (`:223-237`)
*does* call it. So **the read path is z-checked and the spend path is not.** Also note the
component's `parent` is the RCD *inside the console*, so `get_turf(parent)` is the console's
turf, not the drone's. I did not check out the `fix/rcd-silo-same-z` branch — it is **not in
the local branch list**.

### 9.4 Can the camera eye change z-level?

Chain, outermost first:
1. `/mob/eye/camera/remote/base_construction/ship/setLoc()` —
   `voidcrew/modules/shuttle/construction/construction_drone.dm:14-24`: returns early unless
   `ship_console.can_move_to(destination)`.
2. `can_move_to()` — `construction_console.dm:1630-1642`.
3. Upstream parent `setLoc()` —
   `code/game/objects/structures/construction_console/construction_console.dm:115-119`, only
   checks `linked_console.allowed_area`.
4. Base `/mob/eye/camera/proc/setLoc()` — `code/modules/mob/eye/camera/camera.dm:50-64`,
   **no z restriction at all**.
5. Input: `/mob/eye/camera/remote/relaymove()` — `code/modules/mob/eye/camera/remote.dm:119-137`
   uses **`get_step_multiz(src, direction)`** (`:126`), so UP/DOWN *are* offered, plus
   `transition_step()` (`:139-142`) for cross-level edges.

**There is no explicit z check anywhere in the eye movement chain.** Containment is entirely
emergent from `can_move_to()`:
- **Ship console**: a turf on another z is not in `port.shuttle_areas` and cannot be
  cardinally adjacent to one, so multi-z movement fails — unless a hull's `shuttle_areas`
  themselves span levels (not confirmed for any hull in this fork).
- **Outpost console**: `can_move_to()` → `is_turf_buildable()` → explicit
  `target.z != zlevel.z_value → FALSE` (`player_outpost.dm:454`). **Hard single-z lock, VERIFIED.**

**Assessment for (b):** this is the single most concrete blocker for "owner-added extra
levels built with the construction console". The drone infrastructure *would* move multi-z
(the base eye already offers `get_step_multiz`), but `is_turf_buildable()` pins it. If extra
levels are turf reservations at arbitrary coordinates (like berths), they are not "another
z" at all — they are another rectangle, possibly on the same z — and the fix is to widen
`is_turf_buildable()` / `build_bounds` into a *list of rects* rather than to touch z logic.
That is the cheapest structural change I can see and it also fixes
`contains_service_turf()`, `adopt_built_turfs()` and the missile-approach test in one move.

---

## 10. NPC / passive systems that could back outpost jobs

### 10.1 Passive income — **NONE EXISTS** (verified negative result)

Searched `voidcrew/**` for `passive_income`, `passive income`, `dividend`, `payout`,
`upkeep`, `rent`, `tax_`, `stipend`, `salary`, `wage`, `accrue`, `per_minute`,
`idle_income`, `tithe`, `royalt`. **Zero hits meaning money-over-time.**
**Every `adjust_money()` call site in `voidcrew/` is event-driven; none is in a
`process()`/`fire()`.** Full inflow inventory:

| file:line | trigger |
|---|---|
| `voidcrew/modules/missions/_missions.dm:977` | mission turn-in |
| `voidcrew/modules/missions/player_bounty.dm:298`, `:358` | player bounty claim / refund |
| `voidcrew/modules/npc_ships/code/bounty/bounty.dm:353` | NPC bounty claim |
| `voidcrew/modules/npc_ships/code/bounty/bounty_subsystem.dm:248` | escrow refund |
| `voidcrew/modules/npc_ships/code/npc_ship.dm:227` | NPC hull funded once at spawn |
| `voidcrew/modules/npc_ships/code/negotiation/pirate_negotiation.dm:478` | pirate tribute |
| `voidcrew/modules/overmap/.../ship.dm:732` | one-time commissioning funds |
| `voidcrew/modules/cargo/shipping/purchasing.dm:133`, `cargo_shuttle.dm:96` | cargo export / loan bonus |
| `voidcrew/modules/player_outposts/outpost_freight.dm:83`, `:242` | freight refund / export sale |
| `voidcrew/modules/player_outposts/outpost_services.dm:84-95` | manual deposit / withdrawal |
| `voidcrew/modules/player_outposts/outpost_admin.dm:222` | admin adjustment |
| `voidcrew/modules/trade/shop_buyback.dm:216` | selling to a trader |

**`outpost_adverts` is the opposite of income** — it *costs* `OUTPOST_ADVERT_COST`.

**Trader favor is standing, not money** — `voidcrew/modules/trade/trader_favor.dm`: stored
per-ship in `var/list/trader_favor` on `/obj/structure/overmap/ship` (`:21`), keyed by the
outpost's main shop typepath (`favor_key()` `:29`), earned only by completing that trader's
board contracts (`grant_favor()` `:93`), 4 tiers (`get_favor_tier()` `:45`), buys a discount
% (`get_discount_pct()` `:67`) and unlocks `SHELF_FAVOR` uniques at top tier. Explicitly
**dies with the hull** (header `:11-12`). Vouchers are never discounted.

### 10.2 The tick points that exist

- **`process_home_services()`** — armed at `player_outpost.dm:439` as a 5-second
  `TIMER_LOOP | TIMER_STOPPABLE | TIMER_DELETE_ME`, body at `outpost_relay.dm:7-11`
  (only `freight?.check_stalled()` + research-link reconcile).
  **This is the obvious hook point for a passive-income / job tick**: it is already per-outpost,
  already looping, and `home.treasury` is in scope. (INFERENCE — that it is the *right* place;
  VERIFIED that it exists and does almost nothing.)
- `adopt_built_turfs()` — the 30 s area sweep (`player_outpost.dm:430`).
- `SSovermap.fire()` → `sweep_derelicts()` once a minute
  (`voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm:140-161`) if you want
  fleet-scoped accrual instead.
- Voidcrew's own subsystems (`grep "^SUBSYSTEM_DEF" voidcrew/`): `idlenpcpool`,
  `instance_census`, `planet_mobs`, `autotranslate`, `colosseum_dryrun`, `dynamic_events`,
  `missions`, `nanites`, `bounty`, `npc_ships`, `overmap`, `overmap_zones`, `ship_repairs`.
  **No `SSeconomy` override.**

### 10.3 NPC ships

`voidcrew/modules/npc_ships/` — 30 `.dm` files. `/obj/structure/overmap/ship/npc`
(`code/npc_ship.dm`) driven by `/datum/ai_controller/npc_ship`
(`code/npc_ship_controller.dm:11`), behaviour trees in `code/subtrees/combat_subtree.dm` and
`movement_subtree.dm`, leaves in `code/behaviors/ship_combat_behaviors.dm` /
`ship_movement_behaviors.dm`. Boarding parties are JPS-pathing mobs (`code/mob_patrol.dm`,
2100+ lines). 7 pirate factions (`code/spawner_subsystem.dm:53-61`).
Spawning: `SUBSYSTEM_DEF(npc_ships)` — `code/spawner_subsystem.dm:24`, `wait = 30 SECONDS`,
`RUNLEVEL_GAME`, `init_order = INIT_ORDER_OVERMAP + 2`. Keeps `pirate_count_target = 4` alive
across ZONE_RED/YELLOW (`:41`, `:65`); `fire()` (`:198`) is a low-frequency reconcile
(`reconcile_pool()` `:236`) because the event-driven path demonstrably wedged (header `:19-23`).
Event path `on_pirate_resolved()` `:122` → `claim_spawn_slot()` `:146` → `spawn_npc_ship()`
`:362` → `create_npc_ship_impl()` `:399`. Ships are ticked by `SSovermap`
(`SSovermap.dirty_npc_ships`, declared `overmap.dm:89`, drained in `fire()` `:140`).
NPC hulls are funded **once at spawn**: `fund_hold()` `code/npc_ship.dm:212-227`.
Also `SUBSYSTEM_DEF(bounty)` — `code/bounty/bounty_subsystem.dm:7`, one bounty per pirate
hull keyed to a physical `/obj/item/ship_key`.

### 10.4 Missions / cargo

`SUBSYSTEM_DEF(missions)` —
`voidcrew/modules/missions/code/controllers/subsystem/missions.dm:7`, **`wait = 30 SECONDS`,
`flags = SS_BACKGROUND`**. `fire()` (`:28`) sweeps dead missions then loops
`SSovermap.simulated_ships` calling `refresh_ship_missions(ship)` with `CHECK_TICK` between
hulls (`:40-44`); NPC ships skipped (`:53-55`). Rolling via `get_weighted_mission_type()`
(`:107`) over `/datum/mission` subtypes with `weight > 0` (`:22-24`), zone preference
`roll_offer_zone_preference()` (`:87`), `create_mission()` (`:137`).
~14 archetypes in `voidcrew/modules/missions/missions/`; objectives in `objectives/`.
Reward: `distribute_rewards()` `voidcrew/modules/missions/_missions.dm:971-990` —
`servant.ship_account.adjust_money(value)` at `:977` plus item bundles.
**Two reward currencies:** credits for SSmissions-rolled missions; **outpost/trader board
contracts pay goods + vouchers, never credits** (`_missions.dm:955-965`,
`voidcrew/modules/trade/outpost_quests.dm:1-30`) plus **favor** (`trader_favor.dm:136`).
Outpost cargo: `/datum/voidcrew_cargo_shuttle/outpost` (`outpost_freight.dm:2`), buying via
`dispatch_orders()` (`:38`) / `settle_ship_order()` (`:49`) and **selling** via
`complete_departure()` (`:229-249`, treasury credited at `:242`). Event-driven.

### 10.5 Mining

`voidcrew/modules/mining/` is **thin** — 7 edit/reskin files only
(`edits/fulton.dm`, `edits/order_consumables.dm`, `equipment/explorer_gear.dm`,
`lavaland/ash_flora.dm`, `lavaland/edits/{machine_redemption,mining_order,necropolis_chests}.dm`).
No silo, no vents, no passive ore of its own.
Ore silo and ore vents are upstream (`code/modules/mining/machine_silo.dm:26`;
`code/game/objects/structures/lavaland/ore_vent.dm`), ticked by upstream
`SUBSYSTEM_DEF(ore_generation)` (`code/controllers/subsystem/ore_generation.dm:2`,
**`wait = 60 SECONDS`**). **That is the closest thing in the codebase to a passive-resource
tick — but it produces boulders, not credits, and has no voidcrew override.**
Outpost shells are required to ship exactly one ore silo to feed the construction console
(`outpost_shells.dm:11`).

### 10.6 NPC staff / worker mobs

The closest existing thing is **`/mob/living/basic/outpost_trader`** —
`voidcrew/modules/trade/trader_npc.dm:29`:
- Static, `move_resist = INFINITY` (`:36`), `INDESTRUCTIBLE|LAVA_PROOF|FIRE_PROOF|UNACIDABLE|ACID_PROOF`
  (`:43`), `faction = list(FACTION_TURRET, FACTION_NEUTRAL)` (`:41`). **No `ai_controller` at all.**
- Job vars: `var/obj/structure/overmap/trader_outpost/outpost` (`:46`), `shop_type` (`:49`),
  `/datum/outpost_shop/shop` (`:51`), plus two tgui facet datums `shop_ui`/`contracts_ui`
  (`:53`, `:55`) so Trade and Contracts windows can be open at once.
- Interaction: radial menu Trade/Talk/Contracts (`:21-23`, `open_trader_menu()` `:169`),
  served within `TRADER_COUNTER_RANGE 2` (`:27`, `customer_in_reach()` `:159`),
  `ranged_attack_hand()` (`:145`) for across-the-counter clicks.
- "Work" happens on `Life()` (`:222`) — idle chatter scanning `view(7, src)` (`:230`).
  Appearance/voice from the shop datum (`setup_from_shop()` `:104`, `speak_line()` `:210`).
- Drag-blocked (`:129`); hitting one is aggression against the outpost (`:247`, `:252`,
  enforced by `voidcrew/modules/trade/outpost_security.dm`).
- **Reskin precedent:** `/mob/living/basic/outpost_trader/colosseum` —
  `voidcrew/modules/colosseum/colosseum_shop.dm:168`.

`/datum/ai_behavior` usage in this fork is **combat/creature only** (12 files: npc_ships
subtrees, antag_ruins vestige mobs, lich thralls, hoarfrost). **There is no job/work
behaviour tree and no `/datum/ai_behavior` that produces or moves resources.**

Outpost "staffing" today is **players only**: `residents`, `stewards`, `treasurers` as
`/datum/mind` lists (`outpost_residents.dm`), and `active_resident_count()` (`:30-37`) counts
only *connected, alive* players. Nothing counts or employs NPCs.

**Assessment for (d):** three seams, in order of cheapness —
1. `process_home_services()` (`outpost_relay.dm:7`) — a live 5-second per-outpost loop with
   `treasury` in scope. Drop-in accrual point.
2. `/mob/living/basic/outpost_trader` (`trader_npc.dm:29`) — a proven static-staff pattern
   with outpost back-ref, godmode, security integration and a subtype precedent. Giving it
   *work* means writing the first job-shaped `/datum/ai_behavior` in the fork.
3. The **favor** model (`trader_favor.dm`) is the existing template for "standing that is
   not money", already keyed per-ship and dying with the hull — directly reusable if outpost
   services want reputation rather than a fee.

---
## 11. Unit tests and the headless smoke harness

### 11.1 There are no test directories under `voidcrew/`

**VERIFIED:** no `voidcrew/**/unit_tests/` or `voidcrew/**/tests/` directories exist.
Everything lives in `code/modules/unit_tests/`, wired into `_unit_tests.dm`
(`:339` colosseum, `:375-382` outposts, `:395` ruin reservation).

### 11.2 Tests touching player outposts

| file | datum(s) | what it asserts |
|---|---|---|
| `code/modules/unit_tests/voidcrew_player_outpost.dm` | `/datum/unit_test/voidcrew_player_outpost` (`:5`) | **Calls `outpost.load_level()` directly** (`:11`); `outpost_area` non-null (`:12`); `construction_console` linked (`:14`); all four level corners pass `can_move_to`/`can_build_at`/`check_expansion_dimensions` (`:18-23`); **construction is refused on another z** (`:24`); a hand-built floor at `(5, maxy-5)` is adopted by `adopt_built_turfs()` (`:27-30`); siege missiles enter from the map edge per cardinal (`:32-51`) |
| `voidcrew_outpost_founding.dm` | `_founding_recovery` (`:2`), `_docking_clearance` (`:95`), `_no_resident_cap` (`:165`) | founding failure recovery; the REQUEST-mode clearance flow; no resident cap |
| `voidcrew_outpost_management.dm` | `/voidcrew_outpost_management` (`:17`) | management-UI confirmation boundary; helpers `make_player()` `:40`, `act()` `:47`, `set_owner()` `:53`, `retarget_console()` `:56`; uses a second outpost subtype `/management_destination_test` (`:11`) and stages on `get_turf(home.freight_berth.panel)` (`:72`) |
| `voidcrew_outpost_management_lifecycle.dm` | `:2` | console authority follows the owner mind |
| `voidcrew_outpost_admin.dm` | `:11` | admin ops without a client; `:32` asserts `home.treasury && home.freight_berth?.dock && length(home.resident_pods)`; `:48-52` service rescan must not replace the treasury or create/remove funds |
| `voidcrew_outpost_services.dm` | `assert_outpost_cargo_bundle()` `:6`; `outpost_home` fixture `:51`/`:113`; `_permissions` `:515`; `_medium_bundle` `:561`; `_service_site_nullspace` `:577`; cancel-during-generation `:647`, partial refund `:705` | freight lifecycle, refunds, the shared cart; **berth/elevator assertions at `:122` ("Freight receiver is inaccessible by elevator"), `:198-205` (a departed ferry must not keep a berth turf in its area; the restored turf appears exactly once in its area registry), `:243-246`, `:729`** |
| `voidcrew_outpost_protection.dm` | abstract `:2`; `/boundaries` `:18`, `/bags` `:39`, `/singularities` `:52`, `/teslas` `:91`, `/explosions` `:108`, `/fixtures` `:145` | **the only test that constructs a `/datum/turf_reservation` directly** — `:30-32` `berth.reservation = allocate(/datum/turf_reservation)` with `width = 1, height = 1`; `:19-20` asserts protection does not leak to another site on the same z |
| `voidcrew_outpost_self_defense.dm` | `:2` | personal self-defence at trader outposts |
| `voidcrew_bank_deposits.dm` | `:187-243` | coin deposit consumes the coin and credits **only** the treasury, never `ship.ship_account` (`:195`); swiping an ID does not rebind it to the treasury (`:204-205`); unauthorized withdrawal refused (`:209-211`); a moved terminal drops its former claim (`:240`) |
| `voidcrew_cargo_cart.dm` | `:13-42` | both consoles share one claim cart; clearing unpaid orders leaves the balance alone |
| `voidcrew_overmap_management.dm` | — | the admin panel (PR #382) |
| `voidcrew_ship_abandonment.dm` | — | added by `8ccf943a536`; docked ships preserved while crew are in a connected facility |
| `voidcrew_ruin_reservation.dm` | `_fit` `:27` | every ruin template resolvable with readable bounds; non-slot-fitting ruins still pass `ruin_fits_in_level()`; ≥ half the pool packs into a slot (`:77-80`). **Its doc at `:17` is the source of the stale "222x222".** |

**The key reusable seam:** `voidcrew_player_outpost.dm:8-11` shows an outpost can be stood
up inside a unit test with nothing but
```dm
var/datum/map_template/player_outpost/shell = allocate(/datum/map_template/player_outpost/small)
var/obj/structure/overmap/dynamic/player_outpost/outpost = allocate(/obj/structure/overmap/dynamic/player_outpost)
outpost.shell_template = shell
TEST_ASSERT(outpost.load_level(), "Could not load the purchased outpost")
```
i.e. `found()` (and therefore a founder mob, a ship and a deed) is **not** required.

### 11.3 Colosseum tests

- `code/modules/unit_tests/voidcrew_colosseum.dm:18` `/datum/unit_test/colosseum_map_contract`
  — a **text grep against the `.dmm`**, no world loading (`:24-74`): map file exists; no
  plain `/turf/open/misc/beach/sand,`; the `/colosseum` sand subtype present; all four gate
  ids; all 8 landmark subtypes; the 4 service machines + the colosseum trader; all 5 area
  subtypes; `/obj/structure/stairs`; `/turf/open/indestructible/glass`.
  Its doc (`:9-12`) is blunt: *"The map has already drifted out from under the dryrun
  harness once (colosseum_dryrun.dm's gallery coordinates are stale), and the dryrun cannot
  live in this suite."*
- `voidcrew_colosseum.dm:77` `/datum/unit_test/colosseum_terrain_explosions` — the colosseum
  sand/lava subtypes must have null `fish_source`, no `TRAIT_FISHING_SPOT`, and survive
  `EX_ACT` at all three severities without spawning contents, while normal sand/lava keep
  theirs (`:87-110`).
- **Gap (VERIFIED by absence): nothing in the suite asserts the venue's two-z geometry at
  runtime** — no `GET_TURF_ABOVE`, no `interior_levels`, no plane-offset assertion. Only the
  *strings* `/obj/structure/stairs` and `/turf/open/indestructible/glass` existing somewhere
  in the file text.

### 11.4 The `colosseum_dryrun.dm` harness pattern

`voidcrew/modules/colosseum/colosseum_dryrun.dm`, 271 lines.

**Gating:** the entire body is wrapped in `#ifdef COLOSSEUM_DRYRUN` (`:15` … `#endif` `:271`).
The file **is** unconditionally in the build (`tgstation.dme:6932`) but compiles to nothing.
`COLOSSEUM_DRYRUN` appears in **exactly two places in the whole repo**, both inside this file
(`:4`, `:15`) — **there is no script, no `.dme` variant, no CI job, no juke target and no
build flag that defines it.** The header (`:4-5`) says *"The define is injected into a scratch
.dme copy"*, i.e. the operator does it by hand. **That tooling does not exist in the tree.**

**It is a subsystem, not a verb and not a `world/New()` hook** (`:17-20`):
```dm
SUBSYSTEM_DEF(colosseum_dryrun)
	name = "Colosseum Dryrun"
	flags = SS_NO_FIRE
	var/failures = 0
```
`Initialize()` (`:22-33`) does the three things that make headless operation possible, each
with its reason in-comment:
1. `Master.sleep_offline_after_initializations = FALSE` — *"The MC suspends a clientless
   world's tick after init (sleep_offline), which freezes every sleep/timer. The harness
   would die at its first sleep. Same opt-out the autowiki harness uses."*
2. `SSticker.delay_end = TRUE` — *"A playerless headless round 'ends' instantly and reboots
   the world about 45 seconds after init."*
3. `INVOKE_ASYNC(src, PROC_REF(launch))` — *"NOT addtimer: timers scheduled from
   init-context never fire in this environment (verified empirically 2026-07-18). Engine
   sleeps do."*

`launch()` (`:35-42`): `UNTIL(SSticker.current_state >= GAME_STATE_PREGAME)`,
`sleep(15 SECONDS)` to settle, re-assert `delay_end`, then `run_test()`.
**Output contract:** `report(label, ok, detail)` (`:44-47`) increments `failures` and writes
`log_game("COLOSSEUM DRYRUN: [PASS|FAIL], [label] ([detail])")`; final line `:269`
`log_game("COLOSSEUM DRYRUN: COMPLETE: [failures] failure\s")`. Everything lands in
`game.log` under the `COLOSSEUM DRYRUN` prefix — **no `unit_tests.json`, no `clean_run.lk`,
no exit code.**

What it covers (~60 `report()` calls): venue spawn/link (`:74-98`); **multi-z gallery
(`:100-131`)** guarded by `if(length(site.interior_levels) >= 2)`, asserting
`GET_TURF_ABOVE` of specific coordinates and the round-trip
`GET_TURF_BELOW(GET_TURF_ABOVE(arena_mid)) == arena_mid` — *these coordinates are the ones
the unit test at `voidcrew_colosseum.dm:9-10` calls stale*; a full deathmatch cycle
(`:138-208`) including wager settlement (`:193` "winning bet pays 370"); a tournament cycle
(`:210-267`). Helpers `make_dummy()` `:49-53`, `stage_roster()` `:56-66`.

### 11.5 Test mechanics for adding new coverage

- `#define TEST_FOCUS(test_path) ##test_path { focus = TRUE; }` —
  `code/modules/unit_tests/_unit_tests.dm:42`. Deliberately **not** `#undef`'d at `:441`
  (*"used by vscode unit test extension"*), unlike `TEST_ASSERT`/`_EQUAL`/`_NOTEQUAL`.
  A stray `TEST_FOCUS` silently disables the rest of the suite.
- The define is `UNIT_TESTS` (plural), set by `-DCIBUILDING` via
  `code/_compile_options.dm:153`. Tests compile under
  `#if defined(UNIT_TESTS) || defined(SPACEMAN_DMM)` (`_unit_tests.dm:4`).
  Ordering constants `TEST_PRE` / `TEST_DEFAULT` / `TEST_LONGER` /
  `TEST_CREATE_AND_DESTROY` at `:30-33`.
- Boot chain: `world/New()` → `RunUnattendedFunctions()` (`code/game/world.dm:177`) →
  `HandleTestRun()` sets `SSticker.start_immediately` → 10 s after roundstart
  `RunUnitTests()` (`code/modules/unit_tests/unit_test.dm:365`) → `data/unit_tests.json` →
  `world/FinishTestRun()` (`code/game/world.dm:288`), which writes `clean_run.lk`
  **only** on zero failures **and** `GLOB.total_runtimes == 0`.
- `tools/run_unit_tests_local.sh [port=1342] [boot_timeout_min=25] [suite_timeout_min=75]`
  (97 lines): compiles `tools\build\build.bat dm -DCIBUILDING` with up to 5 retries
  (`:31-39`, DMI-rewrite race), wipes `data/logs/ci`, launches DD detached/minimised with
  `-close -trusted -invisible -params "log-directory=ci"` (`:52`), polls for `game.log`
  then for `clean_run.lk` (exit 0) or a fresh `unit_tests.json` (exit 1, with an inline
  Python failure summary `:74-85`); timeout → exit 2. Doc `docs/UNIT_TESTING_LOCAL.md`
  lists 12 numbered traps; trap 6 notes the suite runs on the **live voidcrew map**, so
  several tg-inherited tests fail in this fork regardless of your change.

**Assessment:** new outpost features can get real coverage cheaply — the outpost fixture is
a two-line `allocate()` + `load_level()`, and `voidcrew_outpost_protection.dm:30-32` shows
how to fake a berth reservation without loading the hangar template. A *dryrun*-style
harness is a heavier commitment: the pattern is sound and well-documented, but the
`COLOSSEUM_DRYRUN` tooling it depends on **does not exist in the repo**, and its own
coordinates have already gone stale under a map edit — which is precisely the failure mode
the `colosseum_map_contract` grep test was written to replace.

---

## Explicitly NOT INSPECTED

Mine:
- `outpost_shield.dm` beyond its proc/var outline; `outpost_admin.dm` beyond `ui_data`
  and the first half of `manage_outpost()`; `outpost_relay.dm` past line ~90.
- Any `.tsx` file. I read the DM `ui_data`/`ui_act` (authoritative for fields and actions)
  but did not open `OutpostManagement.tsx`, `OutpostElevator.tsx`, `OutpostShellCatalog.tsx`,
  `OutpostManipulator.tsx` or `HelmComputer.tsx`.
- Any `.dmm`: the three outpost shells, `outpost_hangar.dmm`, `grand_colosseum_main.dmm`.
- The bodies of the outpost unit tests (I read `voidcrew_player_outpost.dm` in full and
  outlined the rest).
- `voidcrew/modules/trade/outpost.dm` (the trader outpost) beyond greps.
- I did not compile, boot or run anything. No runtime verification of any claim.
- I did not check out or diff `fix/rcd-silo-same-z` or `fix/hangar-abandonment`.

Delegated areas — each delegated reader's own "not inspected" list applies and was substantial.
The most relevant gaps they flagged:
- `HelmComputer.tsx` (4725 lines) and `ship.dm` (4707 lines) were both read only in the
  docking/economy/abandonment sections.
- `voidcrew/modules/shuttle/construction/construction_actions.dm` (691 lines),
  `hull_survey.dm` beyond `:878-930`, and `construction_console.dm` lines 341-953 and
  1680-2177 are unread — **`voidcrew/modules/shuttle/construction/` is the most likely place
  a second structure-serialization path could have been missed.**
- `grand_colosseum_main.dmm` was only counted, not read, so *which* of the dryrun's gallery
  coordinates are stale is unknown.
- `code/modules/ship_purchase/ship_economy_database.dm` (919 lines) was outlined, not read.
- `world.maxx` was inferred from the lattice define arithmetic (2+123+5+123+2 = 255), not
  read from a map JSON.

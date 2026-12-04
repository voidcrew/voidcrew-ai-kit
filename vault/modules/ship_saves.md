---
name: Ship Saves
description: Captains pay ship parts, by what is aboard, and those parts carry upgrades, research and funds across rounds, to save a ship in a player outpost's ship bay into a chosen slot, then load it once, free, from the lobby or a shipyard console. Replaced the round-only checkpoints.
type: feature
status: alpha
category: economy-supply
related: [modules/player_outposts, Ship-parts, modules/shuttle, modules/captain_management]
last-touched: 2026-11-10
---

# Ship Saves

> A captain pays ship parts to save their ship while it sits in a player outpost's ship bay, and gets it back once, for free. Saves are the only way to keep a ship: the round-only credit checkpoints were removed on 2026-11-05.

## Overview

Each player has three save slots (`SHIP_SAVE_SLOTS`), chooses which one to use, and may overwrite a used one. The price follows what's on the ship, in matching part classes, with no cap and a minimum of 5 parts. The shipyard screen shows the machines behind each number. Loading is free, from the lobby's join menu (loads the ship and seats the player, like buying a hull) or from the Saved ships tab of a shipyard console in any player outpost's ship bay (drones build it in the bay) or any trader outpost berth (drones build it in a fresh berth; see [[modules/trade]] "Berth shipyards", branch `feature/trader-ship-bays`). Saving works from either: a ship docked in a trader berth can be saved there at the usual price, with no docking fee. Loading uses the save up and frees the slot. Saves can be loaded in the round they were made, once the ship they came from is lost or abandoned.

Credits cover the basics only: the hull's misc parts, at `SHIP_SAVE_CREDITS_PER_PART` (2500). Specialized parts pay only for progress that carries: upgraded machines on the price table, research and funds. A priced machine at its stock parts is free and comes back the same (changed 2026-11-08: the per-machine charge made a built-up ship cost 20-30 parts against a captain's ceiling of about 6 a round). The New ship tab still sells hulls for credits; that's separate.

## How it works

**Pricing.** `ship_save_survey.dm`. `ship_save_survey(port)` walks the hull's owned tiles once and counts what a save would keep (`ship_save_keeps_object()`). `GLOB.ship_save_priced_machines` is a zebra typecache giving each priced machine a class, parts each and an optional bill label; a null entry takes a subtype back off the table, so drink dispensers don't count as chem dispensers. Pricing uses `checkpoint_type()`, what comes back, rather than the instance's type. A machine is only billed if `ship_save_machine_upgraded()` (`ship_save_progress.dm`): a stock part above tier 1, or a kept cell holding more than its board's default (`ship_save_default_charge()`, which reads `def_components`, so a chem dispenser's stock high cell isn't an upgrade). `read_progress()` uses the same check, so what's carried is exactly what's billed. Lines are grouped by label and each rounds up, so six turrets at 0.5 each cost 3. Misc is `SHIP_SAVE_MASS_PER_PART` only (1 part per 150 t, computed from the tiles with `get_turf_mass_weight_instance()`); machines not on the table are free. A "Yard minimum" line in misc brings the total up to `SHIP_SAVE_PRICE_MIN` (5). Misc parts can be paid in credits at `SHIP_SAVE_CREDITS_PER_PART` (2500) from the docked ship's account: `ship_save_payment_options()` offers each real choice (Parts, Parts and credits, Hull in credits, Credits) and nothing if a combat, science or trade part is short. `write_claimed_save()` refunds parts and credits on a failed write. Research adds a science line, `SHIP_SAVE_NODES_PER_PART` (1 part per 50 nodes above a fresh web, rounded up). Upgraded machines and research together stop at `SHIP_SAVE_PRICE_MAX` (10): parts come off the biggest class first, shown as a negative "Yard discount" line in each class touched. Hull and funds are on top of the cap. Funds add a trade line through `ship_save_add_funds()`, which copies the cached survey. `ship.save_survey()` caches it for `SHIP_SAVE_SURVEY_LIFE` (10 seconds) so an open window doesn't rescan the hull every tick; saving forces a fresh one. When you add a weapon, lab or cargo machine that can sit on a ship, add it to that table, or it saves for free and at default tier.

**Survey shape.** `{ mass, crew, plan, bill, total }`, plus `cost` (class -> parts) for `spend_parts()`. `bill` is one entry per class with parts, in class order, each with its machine lines. `plan` is the hull from above as rows of runs joined by `/`: `5.3#2o` is five empty, three wall, two floor. Marks by priority: `w` combat, `s` science, `t` trade, `e` engine, `#` closed turf, `g` window or grille, `o` other owned tile, `.` not hull. Null above `SHIP_SAVE_PLAN_MAX_LENGTH`. The survey minus `cost` is stored as JSON in the `summary` column, so a save's card needs no decompression. `ship_save_read_summary()` treats bad JSON as no survey, and the cards cope with that.

**Storage.** One row per used slot in `player_ship_saves`, primary key `(ckey, slot)`, schema 5.35 (`SQL/migrations/voidcrew_ship_saves.sql`). `/datum/ship_save_store` is the only thing that touches the table. Every query is async and can sleep. `write(..., overwrite)`: a new save is a plain INSERT, so a duplicate key fails, and an overwrite is an `ON DUPLICATE KEY UPDATE`, one statement, so a failure leaves the old row.

**Compression.** `write()` runs `COMPRESS(:payload)` and `read_payload()` runs `UNCOMPRESS`, so the work is on the database server, not the game thread. Measured through a real client and MariaDB: a Hiryu, 66,578 bytes of text, stored as 6,158; a Box, 65,348 as 6,524.

**Payload.** `encode()` writes JSON: `format`, `name`, `class`, `width`, `height`, `port_x`, `port_y`, `rooms`, `jobs`, `tgm` (the map text), `machine_parts`, `research` and `funds`. Paths are stored as text so saves outlive code changes. `decode()` falls back where it can: an unknown room becomes a plain ship room, a job whose outfit is gone is dropped, and the map reader skips unknown objects.

**Format define.** `SHIP_SAVE_FORMAT` in `voidcrew/_DEFINES/ship_saves.dm`. Bump it when the payload layout or the saved var list changes. Older rows are then refused (`retrieve_denial()` returns "This record can't be read.", and `decode()` returns null); they are not migrated, though a player can now overwrite one.

**Fixed saved var list.** Loading a map with a var its type doesn't have throws, so the vars a save writes are fixed in `/datum/ship_checkpoint/proc/atom_text()` (`outpost_checkpoint_snapshot.dm`) and checked by `check_saved_vars()` in the unit test:

- Everything: `dir`, `color`, `pixel_x`, `pixel_y`, `name`, and `icon_state` unless the atom smooths.
- Any obj: `anchored`, `req_access`, `id_tag`.
- SMES: `input_level`, `output_level`. Power machinery: `cable_layer`.
- Closets: `icon`, `icon_door`, `base_icon_state`, `enable_door_overlay`, `has_opened_overlay`, `has_closed_overlay`, `wall_mounted`, `horizontal`, `locked`, `req_one_access`, `contents_initialized`. Crates also `lid_icon`, `lid_icon_state`.
- Lights: `start_with_cell`.
- Atmos: `piping_layer`, `pipe_color`. Trinary: `flipped`. Tanks: `open_ports`.
- Ducts: `duct_layer`, `duct_color`, `connects`.
- Salvage stripping: `sheet_type` on walls, `floor_tile` on mineral floors, `assemblytype` on mineral airlocks.

**Progress.** `ship_save_progress.dm`. `read_progress()` reads what the map text can't hold, and doesn't sleep. `machine_parts` is `machine_key()` (position relative to the port, plus the type it comes back as) -> stock part paths per machine, only for machines on the price table. Power parts are limited to the plain tiers in `GLOB.ship_save_kept_power_parts`, so no unique or self-charging cell comes back. Stock part items hold only iron and glass, and a restored cell has its materials cleared. `research` is one `/obj/machinery/rnd/server/ship`'s nodes above the starting set and its completed experiment types, from the server with the most, and only if its disk is really installed. Banked points and survey data stay behind. `restore_progress()` runs in one tick after the scrub, on both paths (`saved/prepare_copy()`, `finish_loaded_copy()`). A machine that doesn't match stays default and the count is logged. `restore_saved_research()` makes a new disk with forced nodes and experiments marked done without running their completion. `settle_saved_research()` runs once the hull has a crew: it links the lab machines and marks the crew's reward ledger, so a second disk can't earn the same experiments. `save_ship()` refuses with "The ship changed." if `progress_changed()` after the question box.

**Funds.** `SHIP_SAVE_FUNDS_PER_TRADE_PART` (5000). `funds_parts` on `ship_save_store` is checked in `save_ship()`. The credits leave the account in `write_claimed_save()` with any hull credits, so a same-round load can't copy them, and go in the payload as `funds`. A console build adds them to `held_balance` at `consume_source()`; a lobby load deposits them after the spend. Overwriting a save holding funds loses them, and the question box says so.

**What a save leaves out.** Machines off the price table come back at default tier. `strip_salvage()` makes walls drop iron and mineral floors drop iron tiles while keeping the look, gives any airlock with a mineral assembly (titanium included) a plain one, and saves false walls and mineral doors as their plain versions. It checks `initial()`, so a wall stripped once stays stripped through later saves. `get_deconstruction_materials()` treats stripped walls and floors as iron, so drones refund iron too. `ship_save_refuses_object()` drops structures made of anything in `GLOB.ship_save_precious_materials`, except `GLOB.ship_save_kept_structures` (windows, grilles, false walls, mineral doors, operating tables), and any door assembly with a `mineral`. `ship_save_strip_board_salvage()` takes precious stacks off a restored machine's own board, because `handle_deconstruct` spawns a board's `req_components` stacks whether or not the machine holds them; an RTG still runs, and its dropped board can rebuild one without uranium. A save stores no items, so nothing the crew put aboard carries over. `GLOB.ship_save_stocked_fixtures` (in `ship_save_capture.dm`) lists the fixtures that come back with what a new one of their type holds: emergency, fire, tool, engineering, atmos, radiation, medical, chemical, bio and clothing lockers, kitchen fridges, blood freezers, EVA and work suit units, preloaded chem fridges, oxygen dispensers, extinguisher cabinets and everyday vendors. Security, armory and command lockers, armored suit units and other vendors stay off it and come back empty. A machine on the list keeps its type in `checkpoint_type()` rather than its board's product, a locker on it skips `contents_initialized`, and `checkpoint_clear_stock()` leaves what such a fixture holds (`checkpoint_held_by_restocked()`). Tank dispensers keep oxygen but never plasma. An emergency closet saves as `/obj/structure/closet/ship_emergency`, with fixed stock, because the map's own type can delete itself as it loads. `ship_save_restocked()` is that list plus air, fuel and water, without plasma tanks, so a hull full of them isn't gas to sell. A loaded ship has no starting funds, with charged batteries and engine fuel from provisioning. The `copyTurf()` overrides in `ship_save_capture.dm` carry `sheet_type` and `floor_tile` across shuttle moves, which would otherwise undo the stripping.

**Memory.** The payload is never kept in the game. `GLOB.ship_saves.cache` holds only metadata and the survey per ckey. `saves_for()` is the only read `ui_data` may use: null means not loaded, which must not read as three free slots. `refresh(ckey)` reloads metadata and the parts total in the background and updates open windows; the console and the join menu call it on open.

**Spent rows.** `spend()` removes the row from the cache, adds its key to `spent_rows` and deletes the row in the background (`delete_spent()`), because a console build spends mid-placement and must not sleep. The slot stays locked until the delete is done, so a new save can't be overtaken by it. Reads leave out anything in `spent_rows`. If the delete fails the key stays there for the round and admins get a message; an overwrite of that slot clears it, otherwise the row returns next round.

**Locks.** `retrievals` holds a per-slot lock across the lobby and every console (`begin_retrieval()`, `cancel_retrieval()`), including during a write and a delete. `retrieve_denial()` covers offline, missing row, wrong format, already under way, and the original hull's state.

**Same-round loading.** `live_sources` is slot key -> weakref to the ship the save came from, in memory only, set by `commit_save()` and cleared on spend and overwrite. While that ship is in service, `retrieve_denial()` refuses: "The original hull is still in service." Once it's lost or abandoned the save loads, and the old hull is retired through `retire_replaced_hull()`, with its balance moving to the new ship. So a load never deletes a crewed ship. A save from an earlier round has no source. Parked hulls at a player outpost don't tick towards abandonment (`sweep_derelicts()`), and an abandoned hull in the bay blocks a console build there.

**Saving.** `/datum/ship_checkpoint_ui/proc/save_ship(user, bay, slot)` captures, surveys fresh, asks the captain with the price by class, checks again that the ship and slot haven't changed, then `commit_save()` claims the slot, pays with `spend_parts()`, writes, and refunds if the write fails.

**Console path.** `/datum/ship_checkpoint_ui/proc/retrieve_ship()` reads the save, checks again, then runs `/datum/checkpoint_construction/saved`. The save is spent at the first piece (`consume_source()`). A build stopped before that leaves the save as it was; after that it stays spent. The build shows in `rebuilds` like a shipyard order.

**Lobby path.** `/datum/ship_saves/proc/launch(player, slot)` in `ship_save_lobby.dm`. The save is spent once the ship has loaded. `finish_loaded_copy()` does in one tick what a console rebuild does to its hidden copy. The join menu closes at once; a refusal or failure reopens it through `select_ship()` and explains in chat. It sets `checkpoint_rebuilding` on the original for the length of the load, so nobody claims it meanwhile.

**Carried parts** (2026-11-24, branch `feature/ship-parts-exchange`). In `save_ship()` (`ship_save_console.dm`), ship parts anywhere in the captain's `get_all_contents_type(/obj/item/ship_parts)` count with their banked parts, once per ckey per round. `ship_save_carried_parts()` returns none once `GLOB.ship_save_carried_used[ckey]` is set. Carried are counted after the banked read and before the question; after the answer `ship_save_pick_carried()` picks the carried parts again (carried first, up to the pre-question count) or fails with "Your parts changed. Try again." The ckey is claimed and the parts go to nullspace (`ship_save_hold_parts()`) before `commit_save()`, which then only spends the banked remainder. On failure the claim is dropped and the parts go to the captain's hands or feet (`ship_save_return_parts()`); on success they are deleted and the captain gets one chat line. A save that used no carried part doesn't use the turn. `saved_ships_data()` sends `parts` (banked + carried while the turn is free), `banked`, `carried_spent` (carried parts that no longer count, for the short tooltip) and `exchange_rate`. Lobby loading and `spend_any_parts()` are unchanged.

**Join passwords.** Same module, different payment. `/obj/structure/overmap/ship/proc/buy_join_password()` charges `SHIP_PASSWORD_PRICE` (3) from any class for a new password, through `spend_any_parts()`. Clearing it and re-entering the same one (`check_join_password()`: trimmed, any case) are free. `set_join_password()` itself stays free for other callers. `CaptainManagement.tsx` makes the same comparison to show the price on the button.

## Screens

- `ShipCheckpoint.tsx`: Saved ships and New ship tabs. Saved ships shows the ship in the bay with its hull drawing, total, and a bill with one column per part class listing the machines behind each number and what the player holds, red when short. Under it are three slot cards with Save, Build here and Overwrite buttons. Actions `ship_save_store { ref, slot }` and `ship_save_retrieve { slot }`. Data comes from `saved_ships_data()`.
- `SavedShipCards.tsx`: `HullPlan`, `SlotCard` and the part class colours, shared by both screens. Colours match the physical parts: combat red, science blue, trade gold, misc grey.
- `ShipJoinMenu.tsx`: a Saved Ships section of the same cards, shown only when there is at least one. Action `launch_saved_ship { slot }`.
- The owner asked for the itemised price, so it's an exception to the kit's rule against explaining mechanics on screen. The rest of the rules are on the wiki's Player Outposts page under Saved ships.

## Key files

- `voidcrew/modules/ship_saves/ship_saves.dm`: `GLOB.ship_saves`, the cache, commit, denial, locks, spend, `saved_ship_entry()`.
- `voidcrew/modules/ship_saves/ship_save_survey.dm`: the price table, the survey, the plan encoder.
- `voidcrew/modules/ship_saves/ship_save_store.dm`: `GLOB.ship_save_store`, the SQL.
- `voidcrew/modules/ship_saves/ship_save_capture.dm`: what is left out, `encode()`, `decode()`.
- `voidcrew/modules/ship_saves/ship_save_progress.dm`: stock parts and research, captured and restored.
- `voidcrew/modules/ship_saves/ship_save_console.dm`: console denial checks, save, load, `saved_ships_data()`.
- `voidcrew/modules/ship_saves/ship_save_construction.dm`: `/datum/checkpoint_construction/saved`.
- `voidcrew/modules/ship_saves/ship_save_lobby.dm`: `finish_loaded_copy()`, `launch()`.
- `voidcrew/_DEFINES/ship_saves.dm`: format, slots, price numbers, password price.
- `voidcrew/modules/player_outposts/outpost_checkpoint_snapshot.dm`: capture and the saved var list. The type names still say checkpoint; maps place `/obj/machinery/computer/ship_checkpoint`, so they stayed.
- `voidcrew/modules/unit_tests/voidcrew_ship_saves.dm`: tests, using `/datum/ship_save_store/fake`.
- `SQL/migrations/voidcrew_ship_saves.sql`: the 5.35 migration.

## Related systems

- [[modules/player_outposts]]: saving and console loading happen only in its ship bay, through the shipyard console.
- [[Ship-parts]]: saves spend banked parts in matching classes, and join passwords in any class, through `ship_economy_db` (`voidcrew/modules/ship_purchase/ship_economy_database.dm`). Lobby loading seats the player the way buying a hull does.
- [[modules/shuttle]]: both load paths wait in the shared shuttle loader's queue.
- [[modules/captain_management]]: the panel that sells the paid join password.

## Status & known issues

- Status: `alpha`, draft PR voidcrew/Voidcrew#491. On 2026-11-05 a save at the old flat price and a lobby load both worked in a real client; pricing, slots, overwrite, same-round loading and restocked fixtures have only been tested in test worlds. Production schema 5.35, with the `summary` column, has to be applied by the owner before it can work live. Setting a join password needs it too, since it spends parts.
- Prices at the current numbers (hull plus cheapest and dearest modules, from the maps): Goon 6 to 9, Kilo 8 to 9, Delta 12 to 17, Scarab 11 to 13, Phalanx 22 to 24. Income is about 3.5 parts a round engaged and 1.5 casual. All numbers are defines or the table, for tuning after a playtest.
- [ ] A captain short of a combat, science or trade part can't save, however many credits they hold. Misc is the only class credits cover.
- [ ] Parts are not priced by tier: a tier 4 laser turret costs what a tier 1 costs, so a 1-part machine is also a way to bank tier 4 parts into the next round and pull them out with an RPED. Owner decision to review after a playtest.
- [ ] A captain can spend the ship's account on a personal save, as hull credits or carried funds. Logged, not blocked.
- [ ] Carried research ignores reputation and zone gates on the nodes it restores, like an imported disk.
- [ ] After a same-round load, the old hull's disk can still be looted until the hull despawns, so its research exists twice until then.
- [ ] Two saves of one hull can both be loaded in one round once the hull record is gone, each paid for. Same as loading both in a later round.
- [ ] An ex-captain's same-round save can take the balance and retire an abandoned hull that someone else might have claimed. Checkpoints did the same.
- [ ] A same-round load swaps a wrecked or hunted hull for a fresh one in a bay, and the old hull stays lootable until it despawns. It follows from allowing same-round loading.
- [ ] A ChemMaster board can be dialled to a CondiMaster before saving to dodge a science part, then dialled back. Accepted: it means rebuilding the machine.
- [ ] A row whose DELETE fails comes back next round unless the slot is overwritten or an admin deletes it.
- [ ] An area or turf type removed from the code is replaced in the map text at decode: rooms become `/area/shuttle/voidcrew`, turfs plain plating with their properties dropped, and the removal is logged.
- [ ] An unreadable save, such as after a `SHIP_SAVE_FORMAT` bump, holds its slot until it's overwritten or someone deletes the row. Think before bumping.
- [ ] Left in on purpose: operating tables and plasma windows drop their material, and the heater's provisioned plasma tank can be swapped out.
- [ ] Anything a machine spawns on a lobby-loaded hull after `finish_loaded_copy()`, on a timer for one, stays aboard. On the console path it stays with the hidden copy and is wiped.
- [ ] A lobby load shows in metrics as both `ship_purchased` and `ship_retrieved`, so purchase counts must allow for it.
- There is no discard button and no admin screen. A save goes away by being used, overwritten, or by deleting its row.
- Last meaningful change: 2026-11-05.

## Ideas / future work

- TODO: needs human input on the price table and the slot count after a playtest.
- Check carried research against `round_metric`: top crews end a round on 65 to 90 nodes (live logs, 2026-11-06 and 07).

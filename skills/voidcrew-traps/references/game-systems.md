# Game system traps

### Radio is keyed by network, never by z-level

Voidcrew radio skips telecomms. `talk_into_impl` creates a
`/datum/signal/subspace/vocal/voidcrew`, which stamps `data["voidcrew_net"]` and broadcasts at
once; receivers filter on that key. Keys are `ship_[REF(port)]` for a radio bound to a ship,
then `outpost_[REF]`, `site_[REF(region)]` or `zone_[z]` by physical location. A radio hears
its bound ship or where it stands, so boarders keep their crew channel and overhear the host
ship. Binding is sticky (`comms_ship_ref`); a multitool re-tunes it. Wideband, Syndicate,
Entertainment and CentCom are unscoped. Any z-keyed radio logic is wrong here, because sites
share levels.

Where: `voidcrew/modules/comms/comms.dm`; `VOIDCREW EDIT` markers in `code/__DEFINES/radio.dm`,
`code/game/communications.dm`, `code/modules/mob/living/living_say.dm`,
`code/game/objects/items/devices/radio/`.

### Sensors: the view ring is fixed, research only extends the scan ring

The helm shows everything within `SHIP_VIEW_RANGE` (4) live, for free, and that radius never
grows. `get_sensor_range()` (4 to 10 with radar research) is only the reach of an active scan,
which charts contacts into the waypoint list. Anything seen is remembered for the round in
`discovered_contacts`; vessels never are, because they move. Hazards cannot be scanned
(`sensor_detectable = FALSE`) and are learned by flying past or from star charts. Keep the two
rings separate.

Where: `voidcrew/modules/overmap/code/modules/overmap/ship_sensors.dm`, `voidcrew/_DEFINES/overmap.dm`.

### Rules about where a ship may go belong in `tick_move()`

`tick_move()` is the only live overmap movement path. It steps the ship one tile per axis by
`SIGN(speed[n])`, so the signs of the velocity decide direction and magnitude only sets the
rate. Ships usually burn to speed and then coast, and `burn_engines()` only runs while a burn is
lit, so a rule placed there is skipped by every coasting ship. The zone-crossing gate lives in
`tick_move()` through `zone_crossing()`. `handle_wraparound()` is dead code.

Where: `voidcrew/modules/overmap/code/modules/overmap/ship.dm` (`tick_move`, `zone_crossing`).

### A new dockable overmap type needs `get_dock_description()`

The helm's Dock button docks into whatever shares the ship's tile, and it finds dock targets
through `get_dock_description()`, which returns null by default. A new overmap type with a
docking `ship_act()` but no override makes the helm offer to dock into empty space on top of
it.

Where: `voidcrew/modules/overmap/code/modules/overmap/_overmap.dm`.

### Player outposts must be `/obj/structure/overmap/dynamic/player_outpost`

DM inheritance is by path. A sibling type gets none of `/dynamic`'s vars (map zone, reserve
docks, dock flags), and ship code frees dock flags only for `/dynamic` and `/planet` types
(`/planet` is a sibling of `/dynamic`, not a child). The combat-target API (`display_name`,
`ship_notify`, `is_combat_targetable`, `get_combat_target_areas` and friends) and the berth
API live on `/obj/structure/overmap`, and weapon consoles hold targets typed that way, so cast
before reading ship-only vars. `berths` can be null until first use; use `LAZYACCESS`.
Anything built on an outpost's level outside the shell must join its area through
`adopt_turf()`, or it is dark, weightless and unpowered.

Where: `voidcrew/modules/player_outposts/player_outpost.dm`,
`voidcrew/modules/overmap/code/modules/overmap/_overmap.dm`.

### Protected outpost machinery: block the tool signals, not damage

`INDESTRUCTIBLE` stops damage and the RCD but no tool: deconstruction never reads resistance
flags. `/datum/element/outpost_property` blocks crowbar, screwdriver, wrench, welder and
wirecutter on both `COMSIG_ATOM_TOOL_ACT` and `COMSIG_ATOM_SECONDARY_TOOL_ACT` (tables and
chairs deconstruct on right-click), plus the part replacer. It is idempotent through
`TRAIT_OUTPOST_PROPERTY` and returns bare when already applied, because returning
`ELEMENT_INCOMPATIBLE` makes `AddElement` crash. Contents such as food and medkits are not
protected on purpose.

Where: `voidcrew/modules/trade/outpost_security.dm`, `code/datums/elements/_element.dm`.

### Missions are a shell plus sequential objectives

A mission type provides `setup_target()`, `generate_details()`, `build_objectives()` and
`update_text()`. Shared state (the target, the tracked quest atom, loss policy) lives on the
`/datum/mission` shell, not on objectives. Objectives run strictly in order, and polling
objectives such as escorts only work as the last step. Band pay comes from
`apply_zone_scaling()`.

Where: `voidcrew/modules/missions/_missions.dm`, `voidcrew/modules/missions/objectives/`.

### Forget a quest atom before consuming it

The shell watches its quest atom's `COMSIG_QDELETING`, and that fires synchronously inside
`qdel()`. Deleting a turned-in item while it is still tracked runs the loss policy and voids
the contract at the moment of success. Call `mission.forget_quest_atom(item)` first.

Where: `voidcrew/modules/missions/_missions.dm` (`forget_quest_atom`),
`voidcrew/modules/missions/objectives/deliver.dm`.

### `get_spawn_turf()` picks anywhere on the site

`/datum/mission_target/*/get_spawn_turf()` returns a random open turf across the whole planet
footprint or ruin block, not near the crew, and does not check reachability. That is fine for
the first spawn of a field objective and wrong for anything after the crew has arrived: scatter
follow-ups from a known anchor with `get_nearby_open_turf()` and `contains_turf()`. Give each
separate mark its own beacon with `add_gps_beacon()`.

Where: `voidcrew/modules/missions/mission_target.dm`,
`voidcrew/modules/missions/objectives/combat.dm`, `_missions.dm` (`add_gps_beacon`).

### Contract rewards are built to a value, and must beat the buyback counter

`roll_contract_reward()` is the one entry point for board contract pay. It targets a credit
band by difficulty times the archetype's `contract_pay_mult`, and never less than the asked
goods' counter value times `CONTRACT_ASK_PREMIUM`, so accepting a contract always beats selling
the goods at the same trader. It only draws stock inside the band, so a posting shop needs SKUs
spread across roughly 1200 to 4000 credits or its rewards repeat. Stack rewards spawn one unit
unless the channel honours `mission.reward_amounts`; any new reward path must read it. Favor
back-room SKUs are excluded from contract and special rolls.

Where: `voidcrew/modules/trade/shop.dm` (`roll_contract_reward`, `get_counter_value`),
`voidcrew/_DEFINES/trade.dm` (`CONTRACT_*`), `voidcrew/modules/missions/_missions.dm`
(`distribute_rewards`).

### A SKU only shows if its category is in the shop's list

`/datum/shop_sku.category` is a hand-typed string that must appear in the selling shop's
`categories` list, or the item is stocked and priced but never displayed.
`voidcrew_shop_catalog` checks this.

Where: `voidcrew/modules/trade/shop.dm`, `code/modules/unit_tests/voidcrew_shop_catalog.dm`.

### Zone loot: one pool per theme, and draw counts compound the odds

Each `/datum/loot_theme` has four tiers (`loot_common`, `loot_uncommon`, `loot_prime`,
`loot_uniques`). The zone band sets only the number of draws and the tier odds, and every band
can reach every tier. A cache rolls several draws, so a 3% unique weight in red is about 13%
per cache; work out the per-cache rate before changing odds. Keep the balance defines in
`voidcrew/_DEFINES/loot.dm` (the admin preview verb compiles before the loot module). An entry
may sit in only one tier of a theme, and deleting a table requires diffing its paths first,
since some items exist in one table only.

Where: `voidcrew/modules/loot/zone_loot.dm`, `voidcrew/modules/loot/themes/`,
`voidcrew/_DEFINES/loot.dm`, `code/modules/unit_tests/voidcrew_loot.dm`.

### The abandoned crate is a separate, flat loot channel

`/obj/structure/closet/crate/secure/loot` rolls a fixed profile from standalone lists in
`voidcrew/modules/loot/abandoned_crate.dm`, gated by its code lock rather than the zone (a
forced crate pays nothing). Do not make it a `/datum/loot_theme` or a `zone_loot` crate: the
loot tests would then demand uniques, guard markers and map placements. Keep its ceiling below
the guarded themed caches.

Where: `voidcrew/modules/loot/abandoned_crate.dm`, `voidcrew/_DEFINES/loot.dm`
(`ABANDONED_CRATE_*`).

### Rumor-chart ruins need three pieces

A chart ruin is a datum in `voidcrew/datums/ruins/rare_space.dm`, a `.dmm` in
`_maps/voidcrew/RandomRuins/SpaceRuins/`, and a `/datum/shop_sku/ruin_chart` subtype in a shop
catalog whose `category` matches that shop. The SKU's `spawn_zone` sets both the danger and the
loot band. The loot test requires caches and a boss-tier guard marker in every chart ruin.

Where: `voidcrew/modules/trade/rumor_charts.dm`, `voidcrew/datums/ruins/rare_space.dm`,
`code/modules/unit_tests/voidcrew_loot.dm`.

### Money: two currencies, vouchers, and buybacks

"Credits" means two things: the persistent per-ckey meta currency in `GLOB.ship_economy_db`
(store, ship upgrades) and the round's `ship_account` bank account. Station paychecks and
budgets are zeroed. Trade vouchers are physical items, never sold for credits, and a buyback
may pay vouchers only for goods a ship cannot manufacture. A buyback must never pay more than
the same item costs to buy anywhere, or it is a money printer. `/datum/shop_buyback` only buys
`/obj/item` from the seller's inventory, so machinery such as canisters cannot be ledger goods.

Where: `code/modules/ship_purchase/ship_economy_database.dm`,
`voidcrew/edits/subsystem/economy.dm`, `voidcrew/modules/trade/shop_buyback.dm`,
`voidcrew/modules/trade/voucher.dm`, `code/modules/cargo/exports.dm` (header rule).

### Check the result of every withdrawal

`/datum/bank_account/has_money()` returns FALSE while a data siphon is draining the account, and
`adjust_money()` consults it for every negative amount, so frozen accounts refuse all spending.
Code that spends and then acts must check `adjust_money()`'s return; cargo orders and player
bounties once handed out goods or escrow for a withdrawal that had failed.
`forced_withdraw()` is the deliberate bypass for the siphon itself and for paying pirate
tribute.

Where: `voidcrew/modules/cargo/bank_account.dm`.

### Ship ownership goes through `get_effective_unlocked_ships()`

A hull with zero total part cost (or every hull, with the `FREE_SHIPS` config) is owned by
everyone and never written to the database. `get_effective_unlocked_ships(ckey)` merges those
free hulls into the bought list; check ownership through it, not the raw database. Shelf
visibility is `is_player_purchasable_ship()`: modular hulls with slots or themes, plus hulls
marked `force_purchasable`, minus `player_hidden`.

Where: `code/modules/ship_purchase/ship_catalog_ui.dm`.

### Tune NPC pirate difficulty where they spawn, not on the mob type

The same faction pirate types fill green-zone ruins, planet spawns and bounty targets. NPC
ships multiply health at the spawn site through `scale_npc_ship_pirate_health()`, after `new`,
because some bosses set their real health in `Initialize()`. Editing `maxHealth` on the type
changes every other use too.

Where: `voidcrew/modules/npc_ships/code/npc_ship.dm`,
`voidcrew/modules/npc_ships/code/_defines.dm` (`NPC_PIRATE_*_HEALTH_MULT`),
`voidcrew/modules/npc_ships/code/boarding_pod.dm`.

### Price research nodes with the tier defines

Price Voidcrew tech nodes with `TECHWEB_TIER_1_POINTS` to `TECHWEB_TIER_5_POINTS`, never raw
numbers. Voidcrew and tg nodes share one point pool, so a raw number drifts out of line with
the rest of the tree.

Where: `voidcrew/modules/research/`, `code/__DEFINES/research.dm`.

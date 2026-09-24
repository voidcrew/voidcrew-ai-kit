---
name: Next steps — working plan
description: Human-maintained ordered work plan. What we're building next and in what order. Currently: the loot & trade economy line.
type: plan
---

# Next steps — working plan

> The actionable, ordered to-do list across initiatives. Unlike [[Roadmap]] (auto-aggregated doc statuses), this page is **human-maintained and is the source of truth for what gets worked on next.** Check items off as they land; reorder freely.
>
> Design rationale lives in [[Loot-economy]], [[Antag-boons|Antag-extraction]], and [[Progression]] — this page is just the sequence.

## Current line: loot & trade economy

### 1. Ruin recovery missions → vouchers
*No dependencies; reuses the existing mission-pad pipeline ([[modules/missions]]).*

- [x] New `/datum/mission` subtype: **item recovery** — mission spawns/marks an item in a ruin, turn-in on the existing mission pad *(2026-06-10: `missions/recovery.dm`; spawns on ruin load, retargets if the ruin despawns)*
- [x] Proof-of-kill variant (target mob drops a turn-in item) *(`/datum/mission/recovery/kill` — named faction-pirate target drops an ID tag)*
- [x] **Voucher item** + voucher as a mission-reward type *(`voidcrew/modules/trade/voucher.dm`; generic `voucher_count` on the mission base)*
- [x] ~~Voucher examine text + mission listing print the redeeming trader's coordinates/zone~~ *(descoped 2026-06-10: vouchers are **vendor-agnostic** — any trader honors them; no per-trader binding or coordinate stub. Trader location display belongs to the outpost work (item 2), pulling from the real trader list)*
- [x] While in there: verify `survey.dm` / `exploration.dm` ruin wiring (open item on [[Roadmap]]) *(verified: survey wires at type level and works; exploration has no ruin wiring at all — details in [[modules/missions]])*

### 2. Trader outpost v1
*The store half. Static, invincible, sanctuary. See [[Loot-economy]] § Trader outposts. Landed 2026-06-10 — details in [[modules/trade]].*

- [x] Outpost overmap structure + interior map (indestructible turfs/machinery, CentCom-style) *(`voidcrew/modules/trade/outpost.dm`; permanent space_ruin-style lazy load, one outpost per zone band at roundstart; shared 21×15 interior `_maps/map_files/outposts/trader_outpost.dmm`)*
- [x] ~~Docking: z/virtual level per dock + elevator~~ *(descoped to **v1 reservation docks** — two external landing pads like space ruins, walk/EVA commute. Elevator/per-dock-z deferred: `calculate_turf_above/below` are still TODO stubs, so multi-z is net-new infra; exposed dock parking also matches "fights happen at the docks". Moved to follow-up in [[modules/trade]] § Ideas)*
- [x] Shop terminals (multiple, shared per-round stock) — fixed prices in vouchers + credits; item-barter as its own SKU type *(`shop.dm` + `shop_terminal.dm` + `TraderShop.tsx`; stateless payment — hold vouchers/barter, credits off the ID account)*
- [x] Trader-as-machine/hologram with personality lines (no killable mob) *(`trader_hologram.dm`; per-shop voice on the shop datum — Vex/Sarge/Barnaby)*
- [x] Aggression response: turrets + per-ship trade embargo *(`outpost_security.dm`; attacks mark the mind → turrets engage only them; their `ship_teams` ships embargoed 15 min. Interior player-vs-player sanctuary enforcement still open — see [[modules/trade]] § Status)*
- [x] Zone-specific shop types; deep-zone **black market** carries the syndicate gear ([[Antag-boons|Antag-extraction]] bucket 1) *(black market red / outfitter yellow / general green; one shared interior map for v1; stock lists are first-pass balance)*
- [ ] *Stretch:* shop-specific mission board (complete → free item), rotating discounts *(skipped for v1 — not cheap enough)*

*Playtest 2026-06-10: hologram now visible (pirate-style preset holoimage) with lit pad; turrets now fire on embargoed crews, not just the original attacker. Deferred follow-ups (see [[modules/trade]] § Status): dock/structure alignment waits for the elevator work; interior wants a design pass; trader lines want a text review.*

*Interior design pass 2026-07-09: the shared 21×15 interior is gone — three per-zone maps in `voidcrew/_maps/map_files/outposts/` (green Waystation Halcyon / yellow Quartermain Depot / red Undertow Exchange), compiled from `tools/ascii2dmm/*.toml`. Wall skins now vary per zone (white titanium / riveted / dark plastitanium — new indestructible outpost wall subtypes in `outpost_security.dm`). Halcyon rebuilt as the 45×33 pilot: clinic wing (pharmacy chem bench, surgery theater, exam bay), greenhouse conservatory (new `/turf/open/indestructible/grass`, hydro trays + soil + seed vendors + resident cat), bigger garden atrium. Outfitter/black market are next for the same treatment.*

### 3. Zone-aware loot container
*Wants the zone-scaling hooks from [[Progression]] Phase 1 (tables keyed off `current_zone.zone_type`).* Landed 2026-06-11 — details in [[modules/loot]].

- [x] One generic container type that rolls contents from a per-zone loot table on spawn *(`voidcrew/modules/loot/zone_loot.dm`; zone pinned to the **spawn turf** via new `SSovermap_zones.get_zone_type_anywhere()` — resolves ruin reservations, outpost reservations and planet z-levels back to their overmap tile; moving an unopened cache can't retier it; table roll rides the closet base's lazy `PopulateContents()` on first open)*
- [x] Tables include ~~blueprints,~~ weapons, gear; syndicate box as the first config *(blueprints join when item 6 lands — TODO marker in the file; syndicate tables mirror the black-market price ladder in `shop.dm`)*
- [x] *Option:* "rare" chest variants for the top of a zone's table *(`rare = TRUE` + per-zone `rare_loot_*` tables; `/syndicate/rare` — not mapped anywhere yet)*
- [x] Placement is **by mapping, not auto-spawn** *(decided 2026-06-11, auto-spawn removed same day: caches are hand-placed in ruin dmms in guarded spots. First pass: both beach ruins — fishing hut's Cold Storage, push-it's grow-lab. Rolling caches into the other ruin sets IS the TG-ruin-loot rebalance vehicle, [[Progression]] Phase 2)*
- [ ] **Review the per-zone loot tables** — first-draft weights/contents, never balance-passed. They live in `voidcrew/modules/loot/zone_loot.dm` on the `/syndicate` config (`loot_green/yellow/red` + `rare_loot_*`); tune against the black-market price ladder in `voidcrew/modules/trade/shop.dm` so the gamble and certainty channels stay on one curve

### 4. Helm waypoint readout
*QoL; no detection code. Can land any time.* Landed 2026-06-12.

- [x] `waypoints` list on the ship; helm UI section: "Trader Vex — (34, 12), 18 units NE" (delta math exists in `exploration.dm`) *(`voidcrew/modules/overmap/.../ship_waypoints.dm`: `/datum/ship_waypoint` keyed by source ref so re-pushes update in place; helm computes live distance + 8-point bearing each tick; per-waypoint clear button)*
- [x] Missions push their target on accept; ~~vouchers push the trader on examine/use~~ traders are **always on the readout** *(generic `get_waypoint_info()` hook on the mission base — exploration, recovery and kill override it; recovery re-pushes on retarget; waypoint removed when the mission datum dies. Voucher-as-tracker was cut same day — vouchers are dumb scraps of paper; the helm appends `GLOB.trader_outposts` to every ship's readout permanently, no clear button. Pirate-bounty paid tracking also charts a live-following waypoint — `tracked_target` weakref resolved at helm read time)*

### 5. Sensors & discovery
*Landed 2026-06-13 — details in [[modules/overmap]] (sensors). Core files: `voidcrew/modules/overmap/code/modules/overmap/ship_sensors.dm` + `star_chart.dm`. **Discovery is active/manual** — nothing auto-charts, and the green zone is not pre-charted (revised 2026-06-13 from the first passive-scan pass).*

- [x] **Active scan** for a chosen object type, charting in-range **static** objects to the waypoint list *(helm "Active scan: Planets / Ruins" buttons → `active_scan(category)`; sweeps `range(get_sensor_range(), ship)` for `sensor_detectable` objects of that `sensor_category` and adds each as a waypoint keyed by `REF(object)`, dedup on re-scan. **1-minute cooldown** (`SENSOR_SCAN_COOLDOWN`), server-enforced — `active_scan` returns -1 while recharging; helm disables the buttons + shows a countdown. **Cooldown is only spent on a productive scan** — an empty sweep (nothing in range) can retry immediately. Only planets & ruins are scanned; stars dropped (one per system, pointless))*
- [x] Discovered statics persist on the readout (per round); **nothing auto-charts** *(scan results are ordinary waypoints — permanent for the round, individually clearable. No passive scan, no green pre-chart)*
- [x] Readout categories: **Planets / Ruins (scanned) · Outposts (always listed) · Ships (live, top radar tier) · Missions / Bounties (pushed)** *(traders stay permanently visible — helm injects `GLOB.trader_outposts` every tick under "Outposts", no scan needed; decided 2026-06-13 to keep the step-4 always-on behavior)*
- [x] Star charts as a trader SKU *(`/obj/item/disk/star_chart/{yellow,red}`; one-use, charts a whole zone band of statics onto the readout on `attack_self` when aboard a ship — the bulk/certainty alternative to tile-by-tile scanning. Yellow chart at the outfitter (400 cr), red chart at the black market (2 vouchers))*
- [x] **Radar research tree** — its own ladder, separate from surveys ([[modules/research]]) *(three design-less techweb nodes `radar_array` → `radar_array_advanced` → `radar_array_elite`, prereq off fundamental sci. Tier 1 widens scan radius (`get_sensor_range()` base 4 → 6 → 8 → 10); **tier 2 identifies ruins** (charts the true name instead of "unknown signal" with no survey, `can_identify_ruins()`); **tier 3 adds live ship tracking** (`can_scan_ships()`). Reads the ship's real techweb from its onboard R&D server (`/obj/machinery/rnd/server/ship`, cached + 10s-throttled lookup) — **not** the survey-console link, which is usually unset; no dedicated radar console yet)*
- [x] **Live ship tracking** (top radar tier) *(helm appends ship contacts within `get_sensor_range()` each tick under a "Ships" category — ephemeral, not charted: a contact vanishes when either ship leaves the bubble. **All vessels register, pirates included** — that's the point of vessel tracking; only nebula-hidden ships and self are skipped)*
- [x] **Unified helm readout** *(one "Navigation" section: outposts, missions, bounties, scan contacts and live ships merged into a single list, grouped under category subheaders with All/per-category filter chips. Each entry carries a `category` (new var on `/datum/ship_waypoint`, new `add_waypoint` arg))*

### 6. Blueprint pipeline
*Non-cargo weapons only. See [[Loot-economy]] § Blueprint → gun pipeline.* Landed 2026-06-13 — details in [[modules/weapons_bench]].

- [x] Blueprint physical items (ruin loot-table entries + trader SKUs) *(`/obj/item/gun_blueprint`; seeded into the syndicate cache — c20r yellow, l6_saw/sniper red + rare-red — and sold as SKUs: SAW/sniper at the black market for 5 vouchers, C-20r at the outfitter for 3)*
- [x] Per-blueprint **part node** in the existing techweb, depth matched to weapon rarity — the locking mechanism behind prints *(**always-on nodes, radar-style** — decided 2026-06-13; the blueprint is the bench key, not a research-reveal. C-20r off `riot_supression` T3; L6 SAW + sniper off `exotic_ammo` T4)*
- [x] **Ammo node** unlocked after the part node; ammo prints at the standard lathe *(tier-2 node hanging off each part node)*
- [x] Part prints at the protolathe (ordinary material costs) *(`/obj/item/gun_part/*` + `/datum/design/gun_part_*`, PROTOLATHE; materials are flavor — node depth is the tuning knob)*
- [x] **Weapons bench** machine: stores the blueprint (removable/stealable), consumes part + materials, assembles the gun *(`/obj/machinery/weapons_bench` — a dumb assembler needing no techweb link; **added firing pins as a build requirement**, installed into the gun; built from a cheap T1 board node. Bench materials beyond part+pin deferred — non-load-bearing)*

## Current line: production polish (antag-dispersal branch)

All 6 loot-economy items are checked off above. The branch has five features in `alpha` / `wip` state that need polish before the branch can be considered shippable. Per-feature plans with P0/P1/P2 checklists live in the `plans/` folder:

**2026-07-14: the five-phase trade overhaul landed** (details in [[modules/trade]] § Trade overhaul + [[modules/weapons_bench]]): storefront v2 (shelves/rotating/rare/specials, ~130 SKUs, TraderShop rebuild), wanted ledger + planetary goods (raw telecrystal veins, fauna harvests, bulk sell), contract board v2 (salvage/kill/courier archetypes, board turn-ins, shop-exclusive rewards), blueprints v2 (crafting-menu recipes + ckey neural imprinter, 6 guns), and the alive pass (22-min convoy restocks, rumor SKUs, trader voice barks, text rewrite, cantina bartender). Compiles clean; **needs its first playtest**, and the outfitter/general interior rebuilds are still the blocking map gap (their dmms are renamed OLD_*, so those outposts have no interior — rebuilds must include the elevator alcove + an imprinter).

- [[plans/ruin-bounty-missions]] — stress tests, zone-scaled kill targets, mission board polish, balance
- [[plans/trader-outpost]] — per-shop interior maps, embargo edge cases, trader text review, balance
- [[plans/waypoint-tracker]] — lifecycle leak audit, bulk-clear, waypoint cap, helm UI overflow
- [[plans/radar-sensors]] — scan sounds, tier-3 playtest, nebula verification, balance
- [[plans/weapons-bench]] — first playtest (never tested!), TGUI panel, sprite audit, balance
- [[plans/zone-loot-containers]] — loot table balance, placement in more ruin sets, rare variant use

**Suggested order**: weapons-bench first (hasn't been playtested at all) → ruin-bounty-missions (directly feeds vouchers into trader) → zone-loot-containers (placement coverage is the biggest gap) → trader-outpost (most visible polish gap) → radar-sensors → waypoint-tracker (already solid, just cleanup).

---

## Deferred / needs brainstorm

- **Ability provisioning** ([[Antag-boons|Antag-extraction]] bucket 2) — injectors / one-use spellbooks in loot tables? rare chests? dissection/flora/artifact routes? Needs its own design session first.
- **Roaming NPC trader ships** — rare timed encounters, special/discounted stock ([[modules/npc_ships]])
- **Flag-plant / capture mission types** — needs new objective infra
- **Moving-ship sensor detection** — deliberate PvP decision; interacts with nebula concealment
- All ruins need to be updated with loot boxes
- Need new sprites for weapons crafting stuff

## Cross-dependencies on the [[Progression]] build order

- Progression **Phase 0 (starter ship fixes)** and **Phase 1 (zone-scaling keystone + mob audit)** are the surrounding initiative; item 3 above leans on Phase 1's hooks.
- Ore is **not** zone-gated by type — deeper zones may scale ore *amounts* only. Materials never gate blueprint prints.
- New guns/items for loot tables and trader stock are spriting-gated (Progression Phase 3).

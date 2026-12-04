---
name: Gas economy — nebulas & extraction
description: SHIPPED 2026-07-18 — how ships acquire gases (engine fuel, atmos) beyond roundstart supply; nebula scooping, a plasma sublimation machine, and trader/wanted-ledger integration.
type: design
---

> [!note] Snapshot
> Notes below that call work uncommitted or unbuilt are out of date: it shipped to master in #123 (2026-09-07). Current behaviour: [[modules/shuttle]], [[modules/overmap]].

> [!warning] Cargo gas exports (2026-10-18, balance PR #488)
> On master, tg's canister export (`code/modules/cargo/exports/large_objects.dm`) pays for 14 exotic gases at
> `base_value/0.00033 × (1−e^(−0.00033×moles))` each. The cap is per gas per canister, so splitting gas across
> cheap canisters beats it, nebula scoops never deplete, and an antinoblium seed turns any gas into ~21k a can.
> #488 overrides it in `voidcrew/edits/modules/cargo/exports/large_objects.dm`: cargo and outpost freight pay the
> empty shell only. Gas still pays through Vex's tank buybacks and Gas Harvest contracts. A gas market (shared,
> falling prices like the materials market) and rarer exotic nebulas are planned for the gas overhaul.

# Gas economy — nebulas & extraction

> [!done] Implemented 2026-07-18 (uncommitted)
> All six sketch steps landed; compiled clean + headless smoke-tested. What shipped:
>
> - **Gas-bearing nebulas** (`voidcrew/modules/overmap/code/modules/overmap/events.dm`): every nebula rolls a real `/datum/gas` typepath from its zone band's weighted table at Init (green: plasma/N2/water vapor; yellow: + tritium/miasma; red: tritium-heavy + hypernoblium/pluoxium/nitrium). Nebula is renamed "<gas> nebula", tinted with the gas's `primary_color`. Fixed-gas subtypes (`/nebula/plasma` … `/nebula/nitrium`) exist for admin spawning; natural spawns stay the base type. Survey console shows the gas name (survey datum now stores the readable name; exact-type match bug for nebula subtypes fixed in `_survey_datum.dm`).
> - **Nebula ram scoop** (`voidcrew/modules/shuttle/engine/gas_harvest.dm`, new file, in dme): unary atmos component in the heater family. Harvests only when the ship is FLYING, still, and on a nebula tile; feeds its pipenet at the nebula's per-gas rate (8 mol/s common, 5 tritium, 3 exotics at stock parts; scales with micro-lasers; caps at `MAX_OUTPUT_PRESSURE`). Intake toggle on click. NOTE: SSair calls `process_atmos()` with no time arg — rates are scaled by a 0.5 s/tick constant in the file.
> - **Loud scooping** (`ship.dm`): every harvest tick calls `notify_scoop_activity()` → blocks `can_hide_in_nebula()` for 10 s (`SCOOP_EMISSIONS_LOCKOUT`) and force-unhides/cancels warmup with a crew warning. No stealth-scoop, per decision.
> - **Plasma sublimation chamber** (same file): hopper takes 50 plasma sheets, bakes 30 mol/sheet at 2.5 mol/s × laser rating into the pipenet — beats the 20 mol/sheet beaker jank, slower than scooping.
> - **Boards/designs/techweb**: both machines have circuit boards (`machine_circuitboards.dm`), designs `shuttle_scoop`/`shuttle_sublimator` on the basic-shuttle node — and the orphaned `shuttle_heater` design is now actually on that node too (the [[Ship-parts]] heater orphan fix).
> - **Trade**: "Fuel & Gas" category — full plasma canister (~3700 mol) at Halcyon 1200 cr / Quartermain 750 cr; scoop board SKU at Halcyon 400 cr. Undertow wanted ledger buys tanks holding 200+ mol of hypernoblium (2 vouchers) / pluoxium / nitrium (1 voucher each) via a gas-content-matching `/datum/shop_buyback/exotic_gas` subtype (`shop_buyback.dm`) — tank consumed with the gas.
> - **Free taps closed**: plasma miners in `atmosasteroidruin.dmm` + `lavaland_surface_syndicate_base1.dmm` (live voidcrew copies) swapped for full plasma canisters; the blackbeard ship's mapped miner deleted. Breathing-gas miners (O2/N2/CO2/N2O) left alone — air was never the scarce good.
>
> Answer to "where does the gas go": scoop/sublimator → ship pipe network → engine heater **in pipe mode** (alt-click toggles tank/pipe) → thrusters; or route to a connector port to fill canisters/tanks for trade. Machine examine text explains this in-game.
>
> Not done / follow-ups: in-game rate playtest (2–4 min refuel target is theoretical), nebula-tint eyeball check on the overmap, optional deep-zone plasma-atmosphere planet (v2 idea from §4).

> Answers the todo item *"Gas generation options — nebulas and gas extraction?"* Survey finding: plasma — the main thruster fuel — is deliberately **not cargo-purchaseable**, and the only renewable in-round routes are accidents (ruins that happen to map infinite gas miners) or jank (boiling ground-up ore in an open beaker). Meanwhile the nebula overmap event already exists, is guaranteed every round, and carries a vestigial `gas_type` var that was clearly meant for this. The proposal: make nebulas the fuel stops of the overmap, add one small machine to legitimize the ore→gas route, and let deep-zone exotic nebulas feed the trade economy.

## Current state (code survey, 2026-07-18)

### Demand — what ships burn gas for

- **Plasma thrusters** burn 20 mol plasma per full burn, **expulsion thrusters** 80 mol of *any* gas, both mass-scaled and drawn from an adjacent **engine heater** (`voidcrew/modules/shuttle/engine/fuel.dm`, `shuttle_heater.dm`). The heater buffers gas from the ship pipenet or a swappable internals tank (alt-click toggles; `heater/tank` ships spawn with one full plasma tank). Ion thrusters burn SMES charge, oil thrusters a reagent (`electric.dm`, `liquid.dm`).
- Fleet reality check (grep over `_maps/voidcrew/ships/`): most ships mix ion + plasma thrusters, so plasma refueling is a live concern for nearly every hull.
- **Crew air** — mapped canisters/tanks, no renewable source aboard.
- **Burn-chamber power** (the Scarab's TEG engine-room module, `voidcrew/modules/ship_upgrades/ships/scarab.dm`) wants plasma + O2 continuously.
- Helm already surfaces fuel state (`avg_fuel_amnt` warning under 25% on undock, `voidcrew/modules/shuttle/helm/_helm.dm:834`) — the UI half of a fuel economy exists.

### Supply — how gas enters a ship today

1. **Roundstart mapping** — canisters and heater tanks placed in ship dmms. Finite.
2. **Cargo canisters** — auto-generated supply packs for every gas with `purchaseable = TRUE` (`code/modules/cargo/packs/materials.dm:74`): **O2, N2, CO2, water vapor, N2O, BZ only**. Plasma, tritium and all the noble/exotic gases are not purchaseable (`code/modules/atmospherics/gasmixtures/gas_types.dm` — `/datum/gas/plasma` lacks the flag). Breathing air is solved; fuel is not.
3. **The reagent-boiling exploit-turned-mechanic** — grind plasma sheets (20u reagent/sheet), heat past 50°C in an open container, and the reagent flashes to plasma gas (`code/modules/reagents/chemistry/reagents/toxin_reagents.dm:123-141`). This is the *de facto* ore→fuel refinery: undocumented, room-flooding, ignition-prone (auto-ignites at 325°C).
4. **Ruins with infinite taps** — `/obj/machinery/atmospherics/miner` (indestructible, infinite gas fountain, `code/modules/atmospherics/machinery/other/miner.dm`) is mapped in `atmosasteroidruin`, `deepstorage`, the lavaland syndicate base — and one **player ship** (`ship_syndicate_blackbeard.dmm`). Finding one is a jackpot nobody designed.
5. **Planetary atmospheres** — `planetary_atmos` turfs endlessly regenerate toward `initial_gas_mix`, so a docked ship can pump planet air forever. All current planet mixes are O2/N2 blends (`OPENTURF_DEFAULT_ATMOS` / `FROZEN_ATMOS` / `LAVALAND_DEFAULT_ATMOS` on `voidcrew/turfs/open/`); the plasma-bearing `BURNING_COLD` define exists upstream but no Voidcrew turf uses it. Free infinite air, zero fuel.
6. **Nebulas** — `/obj/structure/overmap/event/nebula` (`voidcrew/modules/overmap/code/modules/overmap/events.dm:74`): guaranteed at least one per round, weight-60 in the random pick list, opaque (blocks weapon LOS), and grants concealment via `ship_act` → `hide_in_nebula()` (`ship.dm:1168+`). It declares `var/datum/gas/gas_type = "plasma"` — an untyped string **read by nothing** (verified by grep). Gas-bearing nebulas were the intent; only the stealth half was built.

### The shape of the problem

- Fuel has no deliberate renewable source, so long rounds strand slow ships or push everyone to all-ion builds.
- The channels that *do* exist (miner ruins, planet pumping) are unpriced infinite taps that will undercut any future fuel economy if left as-is.
- Gas never touches the [[Loot-economy]] loops — nothing buys it, nothing sells it (one barter SKU takes plasma *sheets*: `shop_catalog_general.dm:528`), no danger gates it.

## Proposal

Four pieces, ordered by leverage. The theme: **fuel is the overmap's food** — cheap enough that flying is never miserable, danger-priced enough that deep-zone operation is logistics.

### 1. Nebula gas scooping (the headline)

Make nebulas dual-purpose: hide in them, or **harvest them**.

- **Nebula subtypes carry a real gas.** Replace the dead `gas_type` string with `gas_id` + `scoop_moles_per_tick` on `/obj/structure/overmap/event/nebula`. Spawn table by zone band (same static-zone logic everything else uses): green/yellow — **plasma nebulas** (the common fuel stop) and inert N2 wisps; yellow — **tritium**; red — rare **hypernoblium / pluoxium / nitrium** pockets, i.e. exactly the gases that are `purchaseable = FALSE` and precious to atmos/science players. Deeper nebula = better gas, per "loot tiers by where it drops."
- **The scoop is a ship system.** New external-mount machine (`/obj/machinery/atmospherics/components/unary/shuttle/scoop`, sibling of the heater in `voidcrew/modules/shuttle/engine/`): registers with the ship via `connect_to_shuttle()` like engines do, and on `process_atmos()` checks whether the ship's overmap tile contains a nebula (`get_turf(ship)` contents — the same check `can_hide_in_nebula()` does). If so, it feeds `gas_id` into its pipenet at the nebula's rate × stock-part efficiency. Board + design on the basic-shuttle techweb node; also a trader SKU.
- **Scooping requires holding still and is loud.** Reuse the hide-in-nebula posture: speed must be zero, and an actively scooping ship **cannot be concealed** (emissions light it up) — add the check next to `can_hide_in_nebula()` in `ship.dm`. The fuel stop is therefore also the ambush spot: opaque tile, known traffic, stationary target. That is "power costs danger" applied to fuel, and it gives pirates a watering hole without any new AI.
- Expulsion thrusters quietly become the budget option: scoop any inert nebula, burn 80 mol of whatever — weak thrust, free forever. A nice low-tier niche that already works with zero changes.

### 2. Legitimize ore→gas: the sublimation chamber

A small machine (`/obj/machinery/atmospherics/components/unary/sublimator`, new file under `voidcrew/modules/shuttle/engine/` or a tiny `voidcrew/modules/gas_mining/`) that consumes **plasma sheets** and outputs plasma gas into its pipenet at a stock-part-scaled rate — the sanctioned version of the beaker trick (which can stay; it's charming jank). Design on the same T1/T2 shuttle node as the heater (whose orphaned design needs fixing anyway — see [[Ship-parts]]). Effect: **mining feeds fuel** through the ordinary ore flow, deeper zones scale ore *amounts* (per [[Progression]]), and a crew with a miner never strands. Tune so bulk refueling via nebula scooping stays faster — the sublimator is the reliable trickle, the nebula the tanker stop.

### 3. Wire gas into the trade economy

- **Fuel dock SKUs:** trader outposts sell full plasma canisters for credits — general store at a comfort premium, outfitter cheaper (deeper = closer to supply). Keeps plasma **out of cargo** (cargo-anywhere refueling would delete the logistics game; the outpost commute *is* the price).
- **Wanted ledger buys exotic gas:** black-market ledger entries pay **vouchers** for canisters of red-zone nebula gas (hypernoblium/nitrium) — danger-gated, un-farmable-safely, exactly the voucher doctrine from [[Loot-economy]]. Slots into the existing buyback/wanted machinery (`voidcrew/modules/trade/planetary_goods.dm`, `shop_buyback.dm`) as new entries, no new systems.
- This gives non-combat crews a full loop: fit a scoop → fly deep → sit exposed harvesting → run the gauntlet home → vouchers.

### 4. Close the free taps (cleanup, ride the ruin overhaul)

- Swap the `/obj/machinery/atmospherics/miner` instances in dockable ruins for large-but-finite canister farms or damaged (repairable, slow) miners; an infinite indestructible fountain next to a free dock beats every priced channel. The blackbeard ship's mapped miner should just be removed.
- Planet-air pumping for *breathing* gas is fine to keep free — air was never the scarce good; fuel is. Optionally, one deep-zone planet variant later adopts a plasma-bearing atmosphere (`BURNING_COLD`-style mix) as a landable fuel source with weather/mob pressure — v2, not needed for the loop to work.

## Open questions

- **Scoop-vs-stealth exclusivity** is proposed above (scooping breaks concealment) — confirm, or allow slow stealth-scooping at some fraction rate as a red-zone tech-tier perk? - Keep it loud, no stealth
- **Rates and canister math** — how many minutes of sitting still fills a heater? Target: a full refuel ≈ 2–4 minutes exposed for a mid-size ship; needs the mass-multiplier tables from `get_mass_fuel_multiplier()` to tune against. - That sounds good but im not sure where this gas goes exactly. how does it get to the engines?
- **Do nebulas deplete?** Lean no (per-round resets make regen bookkeeping pointless), but a soft per-round cap per nebula would let "claimed" fuel fields be fought over. Decide once the PvP event design lands — a contested nebula is a natural event site. - Sure
- **Water-vapor / miasma flavor nebulas** for atmos sickos — cheap to add once subtypes exist; worth it? - sure why not
- Should the **TEG module** get a matching O2 story, or is planet/cargo O2 enough? (Probably enough.) - nah planet / cargo o2 is enough
- Sprites: nebula tint variants per gas (recolor of the existing `nebula` icon state), scoop machine sprite — dmi-editor recolors first per the sprite doctrine. - nah

## Implementation sketch

1. **Nebula subtypes** — `events.dm`: type the var properly (`gas_id` string const from `code/__DEFINES/atmospherics/`), subtypes `/nebula/plasma`, `/nebula/tritium`, `/nebula/exotic` with zone-banded spawn weights in the guaranteed/pick lists; per-gas tint.
2. **Scoop machine** — new file beside `shuttle_heater.dm`; `connect_to_shuttle` registration, `process_atmos` harvest gated on overmap-tile nebula lookup + zero velocity; board in `boards.dm`, design + node hookup in `voidcrew/modules/shuttle/design.dm` / `voidcrew/modules/research/techweb_nodes.dm`.
3. **Concealment interlock** — small edits in `ship.dm` (`can_hide_in_nebula()` + a `scooping` flag check in the hide path and vice versa).
4. **Sublimator machine** — same file family; sheet hopper + pipenet output; design on the shuttle node (bundle with the heater-design orphan fix from [[Ship-parts]]).
5. **Trade entries** — canister SKUs in `shop_catalog_general.dm` / `shop_catalog_outfitter.dm`; exotic-gas wanted-ledger rows in the black-market catalog.
6. **Tap cleanup** — ruin dmm edits via the ruin-overhaul pipeline; delete the blackbeard miner.

Steps 1–3 are the feature; 4–6 are each independently landable. Nothing needs a new subsystem — the overmap tile check, atmos components, techweb, and shop catalogs are all existing surfaces.

## Related systems

- [[modules/overmap]] — nebulas are overmap events; zone bands drive the gas table; concealment interlock lives on the ship structure
- [[Loot-economy]] — voucher doctrine (exotic gas = danger-gated ledger good), trader SKU machinery, "power costs danger" applied to fuel
- [[Ship-parts]] — sibling doc: the machines that burn this gas, and the heater/oil design holes to fix in the same pass
- [[modules/trade]] — fuel-dock SKUs and wanted-ledger entries slot into the phase-2 storefront/ledger systems
- [[modules/mining]] — plasma ore becomes fuel via the sublimator; ore-amount zone scaling is the depth knob
- [[Progression]] — fuel logistics as a ship-axis pressure; nebula harvesting as a non-combat climb activity
- [[Ideas]] — resolves the "Oxygen / atmos generation options" backlog line (air side: planet pumping + cargo canisters already cover it; this doc adds the fuel side)

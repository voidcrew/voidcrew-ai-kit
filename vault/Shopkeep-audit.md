---
name: Shopkeep audit
description: Every trader-outpost SKU audited against what players can already print, already spawn with, or already loot (2026-07-25). Headline — 13 SKUs are literally free on a stock ship autolathe, the Infiltration shelf has no game to play, star charts sell the map of the zone you're standing in, and no shop sells a single ship system in a game about ships.
type: audit
related: [modules/trade, modules/loot, modules/missions, modules/ship_combat, modules/ship_upgrades, Loot-economy, Loot-audit, Progression, Gas-economy, Ship-parts]
last-touched: 2026-07-25
---

> [!note] Snapshot
> Snapshot. Out of date: trader outposts now sell ship-system boards (engines, heaters, scoops, turrets, shields, the interdictor, the data siphon and the EW suite). Current behaviour: [[modules/trade]].

# Shopkeep audit

> Justifying every purchasable line at the three trader outposts, their five vendor stalls, and the Colosseum's rack — against the question "will a player realistically pay for this, given what they can already print, spawn with, or find for free?" Read alongside [[Loot-economy]] (the intent this checks against) and [[Loot-audit]] (the free-loot half of the same economy).

All claims verified against live code on branch `antag-dispersal`, 2026-07-25.

---

## 0. Method

Every SKU was cross-referenced against four things a player can get without paying:

1. **The ship autolathe.** 31 of 48 ship maps carry one. Its design set is *not* the full `AUTOLATHE` list — `/datum/techweb/autounlocking/New()` only auto-adds designs tagged `RND_CATEGORY_INITIAL` (151 paths), plus 23 more behind wire-hacking and 21 that need an imported design disk. I built the exact free-on-a-stock-lathe set and diffed the catalogue against it.
2. **Roundstart ship contents.** Counted item paths across all 48 `_maps/voidcrew/ships/*.dmm`.
3. **Zone loot tables.** All `loot_green/yellow/red/rare*` entries across the nine themes in `voidcrew/modules/loot/`.
4. **Competing channels.** Cargo console (6/48 ships), protolathe/research (9/48), blueprint imprinter, ore redemption (31/48).

Economic frame: crew ID cards are all registered to the **ship account** (`ship.dm:763`), so credits are one shared crew budget, not pocket money. Missions pay 400–3000 cr and 0–4 vouchers. A medium contract ≈ 1000 cr. Vouchers only come from danger content; there is no credits→vouchers conversion anywhere.

### Catalogue size

| Shop | Trader | Core | Rotating | Rare | Buyback |
|---|---|--:|--:|--:|--:|
| Waystation Halcyon (green) | Barnaby | 49 | 5 | 2 | 6 |
| ├ The Potting Shed | Fern | 21 | 6 | 2 | 3 |
| └ Pike's Bait & Tackle | Pike | 10 | 4 | 1 | 3 |
| Quartermain Depot (yellow) | Sarge | 46 | 7 | 4 | 6 |
| └ The Skunkworks | Boffin | 14 | 4 | 2 | 4 |
| Undertow Exchange (red) | Vex | 32 | 4 | 2 | 8 |
| ├ The Dregs | Dram | 8 | 5 | 2 | 4 |
| └ Patch-Up Clinic | Sawbones | 20 | 6 | 2 | 5 |
| The Lanista's Rack | Verra | 3 | 3 | 3 | 0 |
| **Total** | | **203** | **44** | **20** | **39** |

267 purchasable lines. Exactly one outpost of each band spawns per round (`setup_trader_outposts()`), so all nine shops exist in every round.

---

## 1. The five structural findings

These affect whole shelves at once and matter more than any individual item.

### 1.1 No shop sells a single ship system

This is the headline. Voidcrew is a game about ships, and the catalogue is 267 lines of **personal inventory**. The ship-side item families that exist in code:

- Engine boards: `shuttle/engine/{plasma,electric,expulsion,oil,void}`, `shuttle/heater`, `shuttle/scoop`, `shuttle/sublimator`
- Combat boards: `ship_combat/{laser_turret,shield_generator,missile_launcher,interdictor,cloak_device,data_siphon}`

Of these twelve, the shops sell **one** (the ram scoop board, 400 cr at Barnaby) and hand out one more as a hard-contract exclusive (missile launcher board).

All six combat boards are protolathe-only research designs (`ship_combat/research.dm`). Only **9 of 48 ships** have any research capability. So 39 out of 48 ships can never build a shield generator, turret, launcher, interdictor or cloak — and cannot buy one either. A crew that spawns without a shield generator has no route to one, all round, at any price, from any of the nine traders. The one alternative is the cargo console's ship-part packs, which 6/48 ships have.

Meanwhile Sarge sells armed missiles — ammunition for a launcher those crews can't obtain.

**This is where the dead SKUs should be redirected.** A "Shipwright" shelf at Quartermain (yellow, mid-tier, fits Sarge's ordnance identity) selling engine boards, heater, and a laser turret board; a red-band shelf at Vex for shield generator / cloak / interdictor at voucher prices. This one change converts the trade loop from "buy a nicer gun" to "the reason to fly out and earn money at all."

### 1.2 The Infiltration shelf has no game to play

Vex's Infiltration category (7 SKUs, priced 1–5 vouchers — the most expensive shelf in the galaxy) is built on a station-access fantasy this fork deleted:

- **Player ships call `clear_door_access()` on spawn** (`ship.dm:609`) — every door on every player ship has `req_access = null`. There is nothing an ID opens that a hand doesn't.
- **Trader outposts set `req_access = null`** too (`outpost_amenities.dm:82`).
- So `/obj/item/card/id/advanced/chameleon` (agent ID, 2 vouchers) has zero access utility. It is a name-changer.
- `/obj/item/card/emag` at **5 vouchers** — the joint most expensive item in the game, equal to a gun blueprint — has exactly three targets in this fork: outpost rental lockers, the cargo console's contraband list, and some colosseum machinery. Five missions' worth of vouchers for a locker.
- `/obj/item/encryptionkey/syndicate` (1 voucher + 300 cr): `comms.dm` explicitly **removed** the syndicate hear-everything case. `FREQ_SYNDICATE` is on the unscoped list, so this key buys you a galaxy-wide channel shared with every other buyer — i.e. a worse Wideband, which every headset already has for free.
- The chameleon mask, sleepy pen and dart pistol survive only as PvP-boarding tools, which is a real but very thin niche.

Every one of these also **drops free in the syndicate loot theme** (agent ID at weight 4–6, emag in syndicate:red, thermals, noslips, sleepy pen).

### 1.3 Star charts and rumors sell you the map of the room you're standing in

`/datum/shop_sku/rumor/find_rumor_target()` filters candidates to `SSovermap_zones.get_zone_type(get_turf(shop.outpost))` — the outpost's *own* zone. And each shop sells its own band's star chart:

| Shop | Zone it sits in | Chart / rumor it sells |
|---|---|---|
| Barnaby | green | green-band rumor |
| Sarge | yellow | yellow chart (400 cr), yellow-band rumor |
| Vex | red | red chart (2 vouchers) |

You must already have flown to the lawless deep to buy the map of the lawless deep. The certainty channel is sold to people who no longer need it.

**Fix is a one-line swap:** each shop sells the chart and rumors of the band *outward* from itself. Halcyon sells the yellow chart ("here's what's out there before you commit"), Quartermain sells the red chart, Vex sells... something else, or the deep-band signal charts nobody else can reach. That turns a chart from a souvenir into an expedition-planning purchase.

The named `ruin_chart` SKUs (Bastion-6, Eventide, Helios-Betna, CSV Meridian, The Scuppers, Pilgrim's Vow) do **not** have this problem — they spawn a specific ruin on purchase and are among the best items in the catalogue. See §4.

### 1.4 Two of Sarge's four "never sold" exclusives are common loot

`exclusive_rewards` is documented as "the back room: hard contracts only, never sold" — the depth hook that makes chasing a trader's board worthwhile.

| Exclusive | Shop | Also drops as |
|---|---|---|
| `/obj/item/storage/belt/military/assault` | Quartermain | armory:red (weight 5) |
| `/obj/item/shield/riot/tele` | Quartermain | armory:red (weight 3) |
| `/obj/item/clothing/gloves/tackler/combat` | Quartermain | wardrobe:yellow |
| `/obj/item/circuitboard/machine/ship_combat/missile_launcher` | Quartermain | — genuinely exclusive |
| Halcyon's three (ore bag of holding, master rod, jackhammer) | Halcyon | — genuinely exclusive |
| Undertow's three (chameleon kit, edagger, syndi explorer suit) | Undertow | — genuinely exclusive |

Only Quartermain's list is compromised, and it's the one that most needs to feel special (it's the combat shop). Swap the assault belt and telescopic shield for things not in `armory:red` — the obvious candidates are the ship boards from §1.1.

Note also that the Undertow's "exclusives" are all Infiltration-category items, so §1.2 applies: the reward for the hardest contracts in the red zone is a chameleon kit in a game with no access control.

### 1.5 The shelf is ~85% one-time permanent purchases

Once a crew has bought their armor, their meson goggles and their toolbelt, the shop is *finished* for the round. What brings a crew back is consumables, and the consumable shelf is thin: ammo boxes, medipens, plasma canisters, missiles, grenades. Notably absent:

- **Welding fuel / oxygen refills** — every ship needs them, they're pure consumable, and they're perfect low-value shelf filler.
- **Hull stock** — plasteel/iron/glass in bulk. Ships take damage. The trader is the obvious place to buy repair material when you can't mine.
- **Power cells as a ladder.** Boffin's cells are one of the few genuinely great shelves in the catalogue precisely *because* laser turrets have replaceable internal cells (`laser_turret.dm:40`) — a hyper cell is a real ship upgrade. This should be leaned into, not left as three lines.

Every dead SKU identified below should be replaced by a consumable or a ship part, not by another permanent trinket.

---

## 2. Dead on arrival — free on a stock ship autolathe

These 13 have a design tagged `RND_CATEGORY_INITIAL` on the autolathe 31 of 48 ships spawn with. A player who has walked past their own lathe will not pay for them.

| SKU | Price | Shop | Verdict |
|---|--:|---|---|
| `welding_helmet` | 150 cr | Barnaby | Cut. Printable. |
| `plunger` | 40 cr | Barnaby | Cut. Printable. |
| `fishing_rod` | 250 cr | Barnaby | Cut. Printable — and Pike sells the rods worth buying. |
| `camera` | 150 cr | Barnaby | Cut. Printable, and no mechanical use in this fork. |
| `spraycan` | 60 cr | Barnaby | Cut. Printable. |
| `plant_analyzer` | 150 cr | Fern | Cut. Printable. |
| `watering_can` | 60 cr | Fern | Cut. Printable. |
| `cultivator` | 50 cr | Fern | Cut. Printable. |
| `secateurs` | 80 cr | Fern | Cut — *but see §5, it feeds her graft buyback.* |
| `aquarium_kit` | 200 cr | Pike | Cut. Printable. |
| `fish_case` | 50 cr | Pike | Cut. Printable. |
| `multitool` | 150 cr | Boffin | Cut. Printable, and 19/48 ships spawn with one. |
| `handcuffs` | 200 cr | Sarge | Cut. Printable on a hacked lathe; see also §3. |

**Functionally free (empty variant prints, refill costs nothing):**

| SKU | Price | Printable as | Verdict |
|---|--:|---|---|
| `extinguisher` | 100 cr | `/extinguisher/empty` (INITIAL) | Cut |
| `cable_coil` (30u) | 30 cr | `/cable_coil/five` (INITIAL) | Cut — harmless, but shelf noise |
| `big_welder` | 200 cr | `/largetank/empty` (HACKED) | Weak; keep only if the shelf needs a cheap rung |
| `emergency_oxygen` | 50 cr | `/engi/empty` (HACKED) | Weak; the *filled* tank is the value |
| `radio` | 80 cr | `/radio/off`, `/radio/headset` (INITIAL) | Cut |
| `light_box` (mixed) | 100 cr | `/light/tube`, `/light/bulb` (INITIAL) | Cut |

Items I checked and **cleared** — the design exists but needs an imported design disk, so the shop is a real channel: `pickaxe`, `signaler`, all tier-1 stock parts and cells. (This makes Boffin's tier-2 retrofit shelf legitimately valuable: only 9/48 ships can research parts at all.)

---

## 3. Dead by mechanics — the system they need isn't here

| SKU | Price | Why it's dead | Swap |
|---|--:|---|---|
| `sechud` (security HUD sunglasses) | 500 cr | Wanted status is set by a security records console. **2 of 48 ships have one.** For 46/48 crews the HUD shows job icons and nothing else. Also drops in armory:green. | Diagnostic HUD (Boffin's, actually reads ship machinery) or a mining/med HUD |
| `handcuffs` / `zipties` | 200 / 100 cr | No brig, no arrest loop, no prisoner mechanic outside ad-hoc PvP. Zipties craft from cable coil, cuffs print. | Bola already covers the "stop that person" niche and is on the same shelf |
| `agent_id` | 2 vouchers | §1.2 — nothing checks access | — |
| `emag` | 5 vouchers | §1.2 — three targets, all minor. Price is absurd relative to reach. | Reprice to 1–2 vouchers, or give it a real target (outpost stock rooms, NPC ship doors, the rare-ruin vaults) |
| `syndie_key` | 1v + 300 cr | §1.2 — a strictly worse Wideband | A **ship-channel scanner** would be the honest version of this item: eavesdrop on another crew's scoped channel. That's a real thing to sell in a black market and the comms layer already keys on network. |
| `mod_flashlight` / `mod_tether` | 300 / 500 cr | MOD modules for MODsuits that **8 of 48 ships** have, and that no shop sells. Buying accessories for a machine you can't buy. | Either stock a bare MOD control unit at Sarge (making the modules make sense), or cut both |
| `binoculars` | 200 cr | Zoom-out on a ship-scale game where the helm already shows the overmap | Cut |
| `starter fishing rod`, `camera`, `soap`, `d20`, `bikehorn`, `plushies` | 20–150 cr | Pure flavor. Not *harmful* — a general store should sell junk — but they're 8 of Barnaby's 49 core lines, which is a lot of shelf for zero decisions. | Trim to 3–4; a joke shelf works better small |

---

## 4. What genuinely earns its place

Not everything is broken. These are the lines that survive the "would a real crew pay?" test, and they should be the model for replacements.

**Best-in-catalogue — items that create expeditions rather than fill inventory:**

- **`ruin_chart` SKUs** (Bastion-6, Eventide, Helios-Betna, CSV Meridian, The Scuppers, Pilgrim's Vow). Buying one *spawns a ruin that did not exist*, one buyer per rumor per round, revealed on your own helm. This is the single best mechanic in the trade module: it converts money into content, it's un-farmable, and the "one buyer ever" rule makes it a race. **More of these.**
- **`outpost_deed`** (Colonial Registry, sold at two shops) — money into a permanent structure.
- **Armed missiles** (`light` 1v+400, `standard` 1v+800, `heavy` 2v+800) — genuine ship consumables, correctly voucher-gated, and the only thing on the shelf that gets *used up* in a fight.
- **Plasma canisters at two prices** (1200 cr Halcyon / 750 cr Quartermain) — the commute *is* the discount, and 31/48 ships run plasma engines. This is a clean, honest economic design and it should be copied for other consumables.
- **Boffin's tier-2 stock parts + power-cell ladder** — 39/48 ships can't research parts, laser turrets take replaceable cells, and an RPED is on the same shelf. Everything about this shelf works.
- **Gun blueprints** (3–5 vouchers) — reusable, imprintable, feed the weapons bench, and the firing pin (`firing_pin`, 300 cr, Sarge) is a required crafting component for all six of them. That pin is a quietly excellent SKU: cheap, consumable, and it gates a whole other system.
- **Star charts** — the *item* is good, the *placement* is wrong (§1.3).
- **Mining scanner, meson goggles, ore bag, jackhammer/drill** — not printable, not in green loot, and mining is a primary income loop.
- **Bluespace bodybag** (2000 cr) — rescue and recovery missions require bringing a body back. Expensive and correct.
- **Holofan projector** (400 cr) — hull breaches happen constantly and nothing else on any shelf solves them.
- **Sawbones' organ counter + autosurgeon** — 39/48 ships have no research and few have surgery capability; the sell price (300 cr heart) is correctly above the buy price (150 cr) so there's no loop.
- **Exotic gas buybacks** (hypernoblium/pluoxium/nitrium, voucher-paying) — correctly gated on red-band nebula scooping, which requires the scoop board, which Barnaby sells. That's a complete, three-shop economic chain and it's the best-designed thing in the module.
- **Planetary goods buybacks** — telecrystal, glacial cores, goliath plates, sinew, spice pods, pearl clams. Each is a specific reason to land on a specific biome. Exactly what a trader should be for.

**Justified but marginal — keep, don't expand:**

Barnaby's survival/EVA shelf (0/48 ships map an EVA suit directly; 19 carry a `suit_storage_unit/mining/eva`, so ~29 crews have a real reason to buy one). Medkits and medipens (they drop in medical:green, but the shop is the *reliable* channel — that's a legitimate role). Dram's bar (pure flavor, correctly priced as flavor, and his buyback ledger deliberately avoids Booze-O-Mat stock so there's no loop). Fern's seed rack (soil crafts from 3 sand, so seeds are plantable on any ship — the *tools* are the dead part, not the seeds).

---

## 5. Loops and leaks to watch

- **Fern's graft ledger.** She sells secateurs (80 cr) and seeds (30–50 cr), and buys `/obj/item/graft` at **200 cr**, demand 2–4, refreshing every convoy. Seeds → soil (free, 3 sand) → grow → graft is a self-funding loop. Capped at ~800 cr/cycle by demand, so it's a slow leak rather than a break, but the secateurs SKU is both dead (§2) *and* the loop's enabler — cutting it helps twice.
- **Fern's produce ledger** (15 cr × demand 8–15) is the same shape, smaller.
- **Vex's `hot_iron`** buys `/obj/item/gun` with `match_subtypes = TRUE` — every gun in the game, including energy weapons Sarge pays *more* for (350 vs 250). No exploit, but it means the red-zone fence is the worst place to sell energy weapons, which reads backwards.
- **Checked and clear:** the autolathe-printable "Liberator" pistol is `RND_CATEGORY_IMPORTED` (design-disk only), so there is no print-and-fence money printer. Worth keeping an eye on if that design is ever moved to INITIAL.

---

## 6. Recommended actions, in order of value

1. **Add a ship-systems shelf** (§1.1). Engine/heater boards + laser turret at Quartermain; shield generator, interdictor, cloak at the Undertow for vouchers. This is the highest-value change in the audit and it fixes the exclusives problem (§1.4) at the same time.
2. **Move charts and rumors one band outward** (§1.3). Small code change, turns a dead category into an expedition-planning purchase.
3. **Cut the 19 lathe-dead SKUs** (§2) and backfill with consumables: welding fuel, filled oxygen tanks, bulk plasteel/iron/glass, ammunition.
4. **Rebuild the Infiltration shelf around what this fork actually has** (§1.2): comms interception, outpost/NPC-ship breaching, PvP boarding tools. Reprice the emag to match its three real targets.
5. **Swap the two compromised Quartermain exclusives** (§1.4) out of `armory:red` overlap.
6. **Write more `ruin_chart` SKUs** (§4). Six exist; they are the best content-per-line in the module, and the pattern generalizes to any rare ruin template.

---

## Open questions for the owner

- Should the **Colosseum rack** (9 lines, all bespoke gear from `colosseum_gear.dm`, zero overlap with anything) stay purely cosmetic-plus-arena, or should the spoils vault feed back into the trader economy?
- Is **PvP boarding** meant to be a first-class loop? If yes, the Infiltration shelf is salvageable as-is and only needs repricing. If no, it should be replaced wholesale.
- **MODsuits**: are they intended to be obtainable mid-round at all? Two module SKUs currently hang off a system 8/48 crews have access to.

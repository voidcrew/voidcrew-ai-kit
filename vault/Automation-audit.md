---
name: Automation audit
description: Every player-buildable automation system that can move, cook, serve, clean or produce items (belts, big manipulator + monkey workers, circuits, plumbing, disposals, bots, dish drive, vending, botany), what each can really drive, and the abuse patterns any feature that pays for items or services must survive. Written for the outpost kitchen; applies to the prison and any future payout loop.
type: audit
related: [Economy-audit, Shopkeep-audit, Loot-audit, modules/player_outposts, modules/trade]
last-touched: 2026-09-24
---

> [!note] Snapshot
> Static code reading on `feature/cooking-job` at 12a01bea89c (2026-09-24), with the top claims
> spot-checked by a second reader. **Nothing was tested in game.** Line numbers drift; verify before
> building on a claim.

# Automation audit

> Question this answers: "if my feature pays players for delivering an item or keeping something in a
> good state, what will players automate, and what rule stops that from being free money?"
> Read it before designing any payout loop: venues, contracts, buybacks, upkeep stipends.

## Facts every design depends on

1. **Almost everything is reachable from roundstart.** The ship autolathe opens the full R&D suite
   (`voidcrew/modules/research/designs/autolathe_designs.dm:4-11`, `voidcrew/modules/research/research_boards.dm:38-50`).
   Belts and switches are in the starting Material Processing node; the **Big Manipulator** board is in
   the starting Construction node (`code/modules/research/techweb/nodes/engi_nodes.dm:114-133`); basic
   circuits (voice activator, to-string, string-contains, view sensor) are in the starting Programming node.
   Outposts accept hand-built machines anywhere in the claim.
2. **AI mobs are off when no living client is on the z-level** (`code/datums/ai/_ai_controller.dm:272`,
   `SSmobs.clients_by_zlevel`). Machines (belts, manipulators, plumbing, hydroponics) keep running. So
   any NPC-driven feature stops while its owner is away, **unless someone leaves an AFK body on the z**.
   Passive features need an abstract tally mode, not live mobs.
3. **Vending is free in voidcrew.** `onstation = FALSE` on every vendor (`voidcrew/modules/vending/_vending.dm:1-3`),
   and payment only runs when `onstation` (`code/modules/vending/_vending.dm`). Any vended item is a
   free source for anything that pays for that item type.
4. **Type checks are not provenance.** Code that accepts "an item of type X" accepts a bought, vended,
   cargo-ordered, teleported or belt-delivered X. Example: tg robot customers eat any matching item on
   the tile in front of them every ~0.8 s (`code/datums/ai/robot_customer/robot_customer_behaviors.dm:84-89`,
   match is `object_used.type == wanted_item`, `code/modules/food_and_drinks/restaurant/generic_venues.dm:37-39`).
5. **`TRAIT_FOOD_CHEF_MADE` is not proof a player cooked it.** It is added with a mind ref by baking,
   grilling, microwaving, crafting, slicing and drying (`bakeable.dm:99-100`, `grillable.dm:167-168`,
   `microwavable.dm:72-73`, `_food.dm:135-136`, `_atom.dm:683-684`, `dryable.dm:66`), but also:
   - the **deep fryer** adds the frying player's mind to an existing item without changing its type
     (`code/modules/food_and_drinks/machinery/deep_fryer.dm:201-202`): a one-second dip "launders"
     bought food;
   - the **Hotdoggo-Vend** stamps vended food with `VENDING_MACHINE_TRAIT` (`code/modules/vending/hotdog.dm:55-59`);
     one is mapped at the black-market outpost;
   - slicing a whole cake/pizza re-stamps the slices.
   The **food processor adds no stamp at all** (`processor.dm:72`), so honest processor dishes fail
   "chef-made only" checks.
6. **Mindless monkeys are free labour.** The Big Manipulator's USE mode puts the item in a mindless
   monkey's hand and runs `melee_attack_chain` on the target (`code/game/machinery/big_manipulator.dm:500-529`).
   Nothing that checks `user.mind` credits a monkey, but anything that only checks `user` does.

## Inventory

| System | What it can do | Limits | Anchor |
|---|---|---|---|
| Conveyor belts + switch | Move every item on them, 0.2-20 s per tile; switch has circuit inputs | No item cap; **no kitchen machine accepts belt input** | `code/modules/recycling/conveyor.dm:30,275-287,710-760` |
| Big Manipulator | Take one item from a tile; drop it, throw it 0-6 tiles, or use it via a mindless monkey on a mob/machine/structure; empty-hand clicks | ~4 s per item (tier 1) to ~0.4 s (tier 4); one type filter; cannot plate food (plating needs click coordinates) | `big_manipulator.dm:12-15,451-601,611-634` |
| Monkey-drivable machines | Microwave load + start, processor load + start, griddle via tray, table placing, handing items to mobs | Microwave fouls after ~20 items; griddle contents cannot be picked back out | `microwave.dm:380-483,603`; `processor.dm:94-150`; `griddle.dm:71-120` |
| Circuits | Voice Activator hears speech and speaker; To String reads names; dispenser shell (20 items) vends onto its own tile; launchpad component sends/retrieves | Clock 0.9 s; view sensor 1/s | `code/modules/wiremod/components/atom/hear.dm:25-57`; `wiremod/shell/dispenser.dm`; `launch_pad.dm:426-455` |
| Plumbing (service RPLD) | Endless water, sugar, cream, juices; reaction chamber makes dough, batter, cheese, synthmeat as items; bottler fills bowls/glasses on a belt | Reagents carry no timestamp | `plumbing/plumbers/synthesizer.dm:119-154`; `recipes/food_mixtures.dm:73-78,160-208`; `bottler.dm:80-102` |
| Disposals / outlet | Chute takes belt items; outlet throws them | Thrown items fly over tables | `recycling/disposal/bin.dm:716-730`; `outlet.dm:72-79` |
| Cleanbot | Cleans food decals, dirt, vomit, glass; burns trash in trash mode | AI mob: off with no client on z | `mob/living/basic/bots/cleanbot/cleanbot.dm:75-107` |
| Dish drive | Vacuums empty plates, bowls, forks, glasses within 2-6 tiles, beams them to a disposal bin | Ignores spoons | `code/game/machinery/dish_drive.dm:14-23,117-168` |
| Hydroponics + biogenerator | Plumbing-fed autogrow trays; biogenerator makes flour, sugar, milk, cream, enzyme, monkey cubes | Harvest is a hand action (manipulator harvest untested) | `hydroponics/hydroponics.dm:173,550-556`; `research/designs/biogenerator_designs.dm:6-74` |
| Silver industrial slime | One random food/drink per 1u plasma, forever; a bottler can feed it | Output tagged `TRAIT_FOOD_SILVER` | `xenobiology/crossbreeding/industrial.dm:31-45,112-123` |
| Finished-food sources | Free vendors; Hotdoggo-Vend (C2-C4, "chef-made"); cargo Pizza Crate (1% infinite pizza box); Roux's counter | Exact type matches anything that pays by type | `vending/hotdog.dm:13-30`; `cargo/packs/organic.dm:155-196`; `pizzabox.dm:363-410`; `voidcrew/modules/trade/shop_catalog_diner.dm` |
| Vanilla tg restaurant | Portal board in the starting Cafeteria node, seat projectors in Holographics; pays holochips | voidcrew never removed it | `techweb/nodes/service_nodes.dm:136`; `research/designs/machine_designs.dm:1014-1018` |

voidcrew's own drones (repair/construction) do not clean or carry items; outpost freight is another
item channel into a claim (`voidcrew/modules/player_outposts/outpost_freight.dm`).

## Abuse patterns (feature-agnostic)

| Pattern | How | Counter |
|---|---|---|
| **Buy and resell** | Pay for type X from a vendor, shop or cargo; deliver X | Provenance stamp set only when a player-driven transformation **creates** the object; exclude shop/vendor/cargo types from what you pay for |
| **Launder** | Deep-fry, slice, or re-process a bought item to gain "chef-made" | Do not stamp at the fryer; slices inherit the parent's stamp |
| **Pre-staging** | Leave the answer on the delivery tile before the request exists | Only count items that arrive **after** the request (register `COMSIG_ATOM_ENTERED` on the tile at request time) |
| **Monkey labour** | Manipulator + mindless monkey does the "work" | Full credit only when `user.mind` did the delivery; machine delivery pays a lower staff rate and earns no XP/progress |
| **Circuit listener** | Voice Activator hears a spoken request; dispenser/launchpad fulfils it | Same as monkey labour: legal, paid as automation |
| **AFK body** | One idle client on the z keeps AI mobs awake while machines work | "Present" means a recent credited player action, not a connection |
| **Stockpile** | Make a pile before demand appears; store in fridges (fridges and tables stop decomposition) | Timestamp + decay of pay; stale items rot to trash (also bounds item counts) |
| **Filler item** | If "wrong item" still pays something, spam the cheapest free item | Wrong item pays 0 and only via a player hand-off |
| **Endless reagent** | Plumbing tanks hold a cooked reagent forever | Store the cook time in reagent `data`; score the oldest |
| **Soft supply gate** | Rank-gating ingredient purchases is bypassed by seeds + biogenerator + plumbing | Gate what is **requested/paid for**, not what can be obtained |

## Applying it

- **Outpost kitchen** (planning, 2026-09-24): robot guests + waves + freshness. Needs all of the counters
  above; the table scan and exact-type match make pre-staging and buy-and-resell the biggest holes, and
  neither needs any automation. Also remove the vanilla restaurant portal/seat designs so a parallel
  unscored venue cannot exist.
- **Outpost prison** (step 1 built, uncommitted, 2026-09-24): prisoners are basic mobs, and its pay reads
  fed / clean uniform / treated / conditions. **To verify when step 2 is designed:** a manipulator's
  monkey can hand items to living mobs, so rations, uniforms and bruise packs could be delivered by
  machine; cleanbots can hold the cleanliness score at max; a washing machine can be belt-fed via a
  manipulator. Decide which of those count as good care (probably fine: it is the owner's engineering)
  and whether the prison, like the kitchen, needs a "someone was here" rule for full pay.
- **Existing holes found on the way** (not fixed): deep-fryer and Hotdoggo-Vend laundering already pass
  Kitchen Order contracts (`voidcrew/modules/missions/objectives/deliver.dm:229-231`) and Roux's
  "home-cooked" buybacks (`shop_catalog_diner.dm:443-460`). Profitability not checked.

## Performance

| Build | Cost | Runs with nobody on the z? | Risk |
|---|---|---|---|
| Belt loops | One move loop per moving item on SSconveyors; no cap; closed loops never stop | Yes | Medium; bound with item decay |
| Big manipulators | Idle is free (signal-driven), but empty-hand mode and failed USE re-arm timers forever (`big_manipulator.dm:553-573`) | Yes | Medium past ~10 |
| Circuits | Event-driven; clock 0.9 s | Yes | Low |
| Item makers (slime, harvest/processor lines) | Make objects forever with no sink | Yes | Medium-high for memory under the 4 GB DreamDaemon wall |
| AI mobs (cleanbots, customers) | Off without a client on z | No | Low |

## Not inspected

Oven tray paths, stove and soup pot, ice cream vat, mass driver, quantum pad, BCI/MOD/scanner-gate
shells, voidcrew cargo prices and food exports, monkey upkeep inside manipulators, and whether
xenobiology is reachable in normal rounds. No runtime tests of any build above.

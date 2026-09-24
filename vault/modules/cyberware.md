---
name: Cyberware
description: Black-market chrome sold by the ripperdoc "Splice" at the Undertow — unique-ability implants across 4 tiers, a body-wide chrome capacity limit, an operating-cradle install flow, and chrome salvage on death.
type: feature
status: alpha
category: economy-supply
related: [modules/trade, modules/surgery, modules/research, modules/player_outposts, Progression]
last-touched: 2026-09-16
---

# Cyberware

> Buy chrome from a back-alley ripperdoc at the red-zone black market, lie in his operating cradle, and walk out changed. Cheap ware makes your job faster; the flagships make you a monster — but your nervous system only carries so much load, so you build, you don't collect.

## Overview

Cyberware is the body-upgrade track, alongside the MODsuit (armor/EVA) and gun tracks as a third progression spine. Every piece is an installed organ with a unique ability rather than a stat line: a mining drill fist, a data-spike that turns hostile ruin turrets, folding forearm blades with a lunge, a spinal "sandevistan" that gives you eight seconds where everyone else is furniture. It is sold only by Splice, a ripperdoc who runs the Chop Shop parlor off the Undertow Exchange (the black market outpost), and priced up the voucher ladder.

The design pillar is scarcity of self, not only of money. A body has a fixed chrome capacity (20 neural load). Ware costs load and flagships cost most of the budget, so chrome forces a build (a chromed miner, a blade-dancer, a walking tank) rather than a checklist. Same-slot ware forms upgrade ladders, and installing the upgrade evicts the old piece, which Splice buys back.

Because this is a PvP server, strong effects are legible (afterimages, shimmer, sparks, audible pings, telegraphed lunges), and heavy chrome fears EMP, which is the counter the system is balanced around.

## How it works

### Chrome load and capacity (`cyberware_component.dm`)

Every cyberware organ carries a `/datum/component/cyberware` holding `chrome_load`, `tier` and any `capacity_bonus`. Load is never stored as a counter: `get_chrome_load(mob)` sums it live from installed organs, so nothing desyncs when organs move by surgery, autosurgeon, admin action or deletion. Capacity is `CYBERWARE_BASE_CAPACITY` (20) plus bonuses. Governor Delete (load 0, +6) is the only bonus source.

Over capacity, the brownout monitor sets `ORGAN_FAILING` on all installed chrome (abilities dark) until load drops. Removal is never blocked. The monitor listens to organ implant/remove signals on both the organ and the bearer, so it settles no matter which path changed the body.

EMP: each ware fails now and reboots after `CYBERWARE_EMP_DOWNTIME` (9 s) divided by severity.

### The install gate (`cyberware_base.dm`)

Three organ bases share one gate: `/obj/item/organ/cyberimp/cyberware` (generic ware), `/obj/item/organ/eyes/robotic/cyberware` (the optics ladder, on tg's eyes slot) and `/obj/item/organ/cyberimp/arm/toolkit/cyberware` (deployable arm weapons on tg's extend/retract toolkit). All three:

- Net the capacity check against whatever incumbent they would evict, so a same-slot upgrade fits even at 20/20.
- Refuse `Insert()` outside organ-manipulation surgery, the Chrome Cradle, or `special = TRUE` (init/admin). A bare autosurgeon fails. The fork gives every carbon `TRAIT_SELF_SURGERY` (`voidcrew/edits/surgery/self_surgery.dm`), so DIY table surgery works but is slow and risky.
- Show a BIOS boot splash on live install that doubles as the "new ability button" tutorial.

Abilities hang off `/datum/action/cooldown/cyberware`, which adds the owner and `ORGAN_FAILING` guard. A shared dodge resolver keeps evasion from different wares highest-wins, never additive.

Slot rules, both enforced by unit tests:

- One hardware slot per arm. All arm-mounted chrome shares tg's `ORGAN_SLOT_*_ARM_AUG` per side, so a new piece evicts the incumbent. Gecko Grip stays on its own hands slot.
- A ware's zone must be one surgery can open. Leg wares (Shock Coils, Hopper, Piledriver) rely on `voidcrew/edits/surgery/leg_manipulation.dm`, which adds leg organ-manipulation surgeries.

### The Chrome Cradle (`chrome_cradle.dm`, `cradle_ui.dm`)

An indestructible alien operating slab (abductor `bed` sprite) on the outpost machine kit: no power, resolves its outpost lazily, blocks tool deconstruction. You buckle onto it, stasis-bed style. Clicking always opens the TGUI (`ChromeCradle.tsx`) instead of unbuckling. The UI groups chrome by body system (`GLOB.cyberware_ui_groups`) and quotes Splice's price for each piece (`get_cyberware_price()`, built from the ripperdoc SKUs).

- Install is a 4 s sedated sequence. The evicted incumbent goes to the machine's tray. Removal returns the organ to your hands.
- Consent guard: only the occupant can start install, remove or tune-up; they must be conscious and unrestrained; any unbuckle cancels. Bystanders can watch, eject the tray and unbuckle, nothing more.
- Tune-up (`CYBERWARE_TUNEUP_FEE`, 200 cr, cash first) repairs EMP-scrambled and damaged ware. It cannot fix brownout, which is a load problem.

### Other behaviour

- Worn chrome: visible ware renders on the body under clothing through tg's cyberimp aug-overlay pipeline, from `cyberware_worn.dmi`. Internal ware (Atlas) and Ghostskin show nothing on purpose.
- Chrome Read (`cyberware_scan.dm`): every cyberware optic has a click-to-target scan (12 s cooldown, 7 tiles, line of sight). It lists signature count, neural load and, at itemized resolution (T2+ optics), each piece and whether it is offline. It reads all robotic organs; non-parlor ones show as `UNRATED`. `ORGAN_HIDDEN` chrome never resolves, Ghostskin's `TRAIT_CYBER_CAMO` scatters the read, and a subject with chrome always feels the scan.
- Ghostskin stealth (`cyberware_stealth.dm`) overrides the NPC targeting chain so camo actually hides you from mobs.
- Dead Channel (`cyberware_feedback.dm`): the pain editor hides the bearer's own damage readouts; this file chains the upstream self-examine and health readouts it cannot reach by signal.
- Chrome salvage (`cyberware_salvage.dm`): chrome survives body-destroying deaths. `cyberware_eject_all()` runs before `spill_organs()` (gibbing) and `dust()`, and a severed limb being destroyed drops its chrome. Meat organs keep tg's rules.
- Registry uplink (`ware_registry.dm`): a T2 head implant that opens player outpost management from anywhere, for whoever currently holds management authority. Goes dark on EMP or brownout.
- Rigger socket: its remote helm uplink now also requires the bearer to be crew of that ship (`is_crew_member` / `check_crew_access` on the helm).

### Wares

Around 38 ware types (not counting left-arm variants), grouped by tier and role in `ware_street.dm`, `ware_second_wind.dm`, `ware_arm_utility.dm`, `ware_pro_utility.dm`, `ware_pro_combat.dm`, `ware_military_arms.dm`, `ware_military_body.dm`, `ware_legend.dm` and `ware_registry.dm`. The Meteor Piledriver is not sold by Splice; it is one of Vex's `exclusive_rewards` in `voidcrew/modules/trade/shop_catalog_black_market.dm`.

## Key files

- `voidcrew/_DEFINES/cyberware.dm` — capacity, slot strings, tiers, accent colours, timings
- `voidcrew/modules/cyberware/cyberware_component.dm` — load, capacity, brownout, EMP component and helpers
- `voidcrew/modules/cyberware/cyberware_base.dm` — the three organ bases, install gate, action bridge, boot splash
- `voidcrew/modules/cyberware/chrome_cradle.dm` — the cradle machine, consent guard, install/remove/tune-up
- `voidcrew/modules/cyberware/cradle_ui.dm` — cradle UI grouping, price index, UI art asset
- `voidcrew/modules/cyberware/cyberware_scan.dm` — Chrome Read
- `voidcrew/modules/cyberware/cyberware_stealth.dm` — NPC targeting override for Ghostskin
- `voidcrew/modules/cyberware/cyberware_feedback.dm` — Dead Channel's upstream readout hooks
- `voidcrew/modules/cyberware/cyberware_salvage.dm` — chrome drops on gib, dust and limb destruction
- `voidcrew/modules/cyberware/ware_*.dm` — the wares
- `voidcrew/modules/cyberware/ripperdoc_catalog.dm` — Splice's `/datum/outpost_shop/vendor/ripperdoc`, SKUs, buyback ledger, trader lines, `/datum/outfit/ripperdoc_splice`
- `voidcrew/modules/cyberware/parlor_fixtures.dm` — `/obj/machinery/chrome_sign` neon board (64x32; map it on the left tile of a two-tile blank wall)
- `voidcrew/modules/cyberware/icons/` — ware, worn, in-hand, weapon and sign sprites, plus `chrome_cradle_plate.png` for the cradle UI
- `voidcrew/_maps/map_files/outposts/trader_outpost_black_market.dmm` — the Chop Shop parlor at the Undertow
- `tgui/packages/voidcrew_tgui/interfaces/ChromeCradle.tsx` — the cradle UI
- `code/modules/unit_tests/voidcrew_cyberware.dm` — capacity, brownout, arm slots, scan, second wind, cradle console and prices, gecko, ink, surgical reach, salvage and EMP tests

## Related systems

- [[modules/trade]] — Splice is a vendor stall built on the outpost shop and trader-NPC pattern; the Piledriver is a Vex contract reward.
- [[modules/surgery]] — ware installs through organ-manipulation surgery; universal self-surgery is why the capacity gate lives on the organ, not the machine.
- [[modules/research]] — tg cyberimps are printable fleet-wide, so wares with a free printable rival are built to visibly outclass it.
- [[modules/player_outposts]] — the Registry uplink opens outpost management remotely.
- [[Progression]] — cyberware is the body upgrade spine next to MODsuits and guns.

## Status & known issues

- Status: alpha. TODO: needs human input on how much live playtesting it has had since landing in #123.
- [ ] Balance (loads, prices, ability tuning) is first-draft against the design ladder.
- [ ] EMP is thin in PvE outside ion storms and the EMP grenade. A raid boarder carrying EMP grenades is the planned counterweight (lives in the boarding-raid code, not here).
- [ ] Brownout disables signal and action behaviours but leaves always-on stat mods (armour, traits, passive speed) active, matching tg organ convention. Stripping passives would need each ware to gate its mod on `ORGAN_FAILING`.
- Last meaningful change: 2026-09-16 (Rigger helm uplink limited to the ship's crew; #123 on 09-07 added salvage, the cradle console rework and the Registry uplink)

## Ideas / future work

- Raid ion-breacher boarder as the PvE EMP counter (see above).

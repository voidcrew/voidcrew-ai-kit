---
name: Outfits
description: Faction-themed `/datum/outfit/job/*` subtypes that ship templates assign to their job slots (corporate, pirate factions, syndicate, western, IRA).
type: feature
status: stable
category: crew-rp
related: [modules/shuttle, modules/ship_upgrades, modules/npc_ships, modules/clothing]
last-touched: 2026-09-07
---

# Outfits

> Faction-themed outfits built on existing /tg/ job outfits, so each ship template can dress its crew to match the hull.

## Overview

Every ship template declares its own job slots, and each slot names an outfit. This module holds the themed outfits those slots point at: corporate, several pirate factions, syndicate, Wild West and IRA. They are pure data. Each one inherits from a stock `/datum/outfit/job/<role>` and overrides clothing slots. Every item used is a stock /tg/ item.

## How it works

- **Consumption.** A ship template's `job_slots` is a list of definitions (`name`, `outfit`, `category`, `slots`, optional `officer`/`role`). The shuttle template code in `voidcrew/mapping/shuttles/_shuttle.dm` builds one `/datum/job` per definition. For normal crew, the job type comes from the outfit's `jobtype`, and the outfit is set on the job. So the outfit decides both the look and the base job.
- **Consumers.** Hull templates in `voidcrew/mapping/shuttles/` (e.g. `high.dm`, `pirate_silverscale.dm`, `syndicate/geneva.dm`) and ship themes in `voidcrew/modules/ship_upgrades/ships/` (e.g. the Goon "Syndicate Cutter" theme, Kilo) set `outfit = /datum/outfit/job/...` on their slots. NPC pirate ships load the `pirate_*` hull templates.
- **Overrides only.** Outfits override `uniform`, `suit`, `head`, etc. A few null out an inherited slot (e.g. `suit_store = null` on the IRS and Medieval security outfits, whose suits cannot hold the inherited disabler). The syndicate assistants override `give_jumpsuit()` to force a camo jumpsuit.

Coverage by file:

- `corporate.dm` — Captain, Quartermaster, Security, Engineer, Assistant. Suits and ties.
- `pirate.dm` — Captain, HoP, Security, Engineer, Doctor, Assistant. Russian-officer coats, sailor suits, pirate hats.
- `pirate_factions.dm` — the NPC-pirate factions: Silverscale (aristocratic lizards: monocles, crowns, top hats), Interdyne (ex-pharmacists: coroner scrubs, lab coats), Grey Tide (ancient grey jumpsuits), IRS (charcoal suits, IRS jackets), Lustrous (ethereal tunics), Medieval (gambesons, knight armour).
- `syndicate.dm` — two sets:
  - Legacy syndicate outfits (`.../syndicate`) for the `syndicate/` hull templates (Blackbeard, Geneva, Hyena). These carry antag-tier kit (Mateba, energy saber, thermal eyepatch on the captain; a pistol on the assistant) and syndicate command IDs. Those hulls are non-modular, so `is_player_purchasable_ship()` keeps them off the purchase shelf and the roundstart roll; in practice they appear through admin "Spawn Specific Ship".
  - Syndicate Cutter outfits (`.../syndicate_cutter`, added 2026-09-07) for the purchasable Goon theme. Same look, but standard job IDs, access and kit, so buying the theme does not hand out syndicate access or weapons.
- `western.dm` — Captain, Quartermaster, Engineer, Miner. Cowboy hats and white suits.
- `misc.dm` — IRA assistant (`/datum/outfit/job/assistant/provo`).

## Key files

- `voidcrew/modules/outfits/corporate.dm` — corporate outfits
- `voidcrew/modules/outfits/pirate.dm` — generic pirate outfits
- `voidcrew/modules/outfits/pirate_factions.dm` — Silverscale, Interdyne, Grey Tide, IRS, Lustrous, Medieval
- `voidcrew/modules/outfits/syndicate.dm` — legacy syndicate outfits plus Syndicate Cutter reskins
- `voidcrew/modules/outfits/western.dm` — western outfits
- `voidcrew/modules/outfits/misc.dm` — IRA assistant
- `voidcrew/mapping/shuttles/_shuttle.dm` — turns `job_slots` definitions into `/datum/job` instances (consumer)

## Related systems

- [[modules/shuttle]] — hull templates in `voidcrew/mapping/shuttles/` assign these outfits to their job slots.
- [[modules/ship_upgrades]] — ship themes carry their own `job_slots`, so a theme can re-dress the whole crew (Goon Syndicate Cutter, Kilo western).
- [[modules/npc_ships]] — NPC pirate ships load the `pirate_*` hull templates whose slots use the pirate-faction outfits.
- [[modules/clothing]] — no outfit uses Voidcrew-only clothing, but the clothing module gives stock sunglasses welder-grade flash protection, which the corporate, western and IRS outfits hand out.

## Status & known issues

- Status: stable
- Upstream's `outfit_sanity` unit test equips every `/datum/outfit` subtype, so broken slot assignments in this module fail CI. Item paths are compile-checked.
- [ ] The legacy syndicate outfits hand out weapons and syndicate access. They are harmless while their hulls stay off the shelf, but anyone making those hulls purchasable (or giving them slots) should switch them to Cutter-style reskins first.
- [ ] Several non-modular hull templates in `voidcrew/mapping/shuttles/` (legacy syndicate, corporate, western, IRA) are not purchasable and only reachable by admin spawn. TODO: needs human input on whether those hulls and their outfits are kept on purpose.
- Last meaningful change: 2026-09-07 (Syndicate Cutter theme outfits; `suit_store` fixes for IRS and Medieval security). Pirate-faction outfits landed 2026-02-07 with NPC pirate ships.

## Ideas / future work

- Procedurally generate dirty or worn variants for older ships.
- Faction outfits for jobs not yet covered (e.g. Western security, Corporate doctor).
- Move faction definitions into one data file keyed by faction, so a new faction is one entry.

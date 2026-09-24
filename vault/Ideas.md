---
name: Voidcrew brainstorm backlog
description: Half-formed ideas, feature wishes, brainstorm space
type: ideas
---

# Ideas

Brainstorm space. Each entry can be a one-liner or a paragraph. Cross-link to feature docs with `[[wikilinks]]` when an idea touches an existing system.

Per-feature ideas (specific to one module) live in that module's **Ideas / future work** section. This page is for cross-cutting items, candidate new modules, and ideas that haven't found a home yet.

## Candidate new modules

Ideas big enough that they'd want their own folder under `voidcrew/modules/` and their own doc here.

- **Engineering console** — power-routing console that distributes ship power between weapons / shields / interdictor / engines, supports shield bursts, and hosts hacking minigames against enemy shields/weapons. Currently noted in [[modules/ship_combat]]; if it grows beyond combat it should split out. Touches [[modules/power]], [[modules/ship_combat]], [[modules/ship_upgrades]].
- **Holopad / ship-comms** — ship-to-ship voice/radio over a holopad; the negotiation flow in [[modules/npc_ships]] already uses a `pirate_comms_holopad`, generalize that into a player-usable comms surface for inter-ship RP and trade.
- **RPG skills + character traits** — job-specific skills (surgery, piloting, gunnery, etc.) and traits (positive and negative). Today a player's effective ability is implicit in their job loadout. A skill module would let preferences and progression carry across roles. Touches [[modules/preferences]], [[modules/surgery]], [[modules/research]].
- **[[modules/player_outposts]]** — built: permanent player-founded outposts (see the module page).

## Cross-cutting changes

Ideas that touch multiple modules and don't belong to any one of them.

- **Fast-travel beacon / hyperspace anchor** (2026-07-01, from an [[modules/trade]] outpost brainstorm) — docking at a trader outpost lets a ship set it as a cheap warp-back waypoint. Flagged as the most interesting pick of that batch, but it's really an [[modules/overmap]] ship-movement feature that outposts would be the first anchor points for, not a trade-shop feature — needs its own scoping pass on cost (voucher/credit fee? cooldown?) and how it interacts with zone-gated PvP (does a beacon let you skip the "commute" danger the outpost design leans on?).
- **Dynamic events on ships and planets** — a generalized event-spawn layer that drops scripted situations (boarders, breach, contagion, bounty target arrives) on a ship's z-level or a docked planet. Cross-cuts [[modules/overmap]], [[modules/npc_ships]], [[core/datums]] weather.
- **Voidcrew art / asset overhaul** — lobby screen, menu buttons, generic UI assets, and overmap iconography retuned to a coherent voidcrew theme. Currently a mix of stock /tg/ assets and ad-hoc additions.
- **Replace consoles with wall computers** — convert most floor-tile consoles into wall-mounted computers to free up floor space on cramped ships.
- **Oxygen / atmos generation options** — early-round and emergency air sources beyond the canister-and-prayer model; especially relevant on small ships and outposts.
- **Console QA sweep** — pass over every voidcrew machine/console to confirm it actually works in current build (the comment in plans-doc was "make sure all consoles that need to work" — implying some don't).
- **Cinematics-grade round presentation** — coherent art style, soundscape, UI motion, and interaction polish so each round feels like a movie. Aspirational but should drive style decisions on individual modules.
- **AI upgrade pass** — the silicon AI's role on a ship is underdeveloped; needs a design pass deciding whether AI is a player ally, antag tool, or a per-ship admin.

## Quality-of-life

- _small wins_

## Long shots

- _ambitious / speculative_

I want a fishing seller outpost who sells fishing poles and stuff and buys fish. or maybe a single npc on an existing outpost who sells fish.
---
name: Voidcrew docs index
description: Hub page — flavor intro and categorized links to every doc in the vault
type: index
---

# Voidcrew

> A doctor frantically stitches up their Captain as missiles bombard the outer hull. Their shields have gone down, and it's looking grim. They're the only ones on the ship, and they've been targeted by pirates. Another missile sneaks through the destroyed hull, but this one is different. It's carrying hellfoam. The doctor and the captain are near instantly disintegrated.
>
> Another day in the Void.

Voidcrew is a shuttle-based /tg/station fork. Crews launch ships into an overmap, explore planets / asteroids / ruins, fight pirates and each other, and try not to die.

This vault documents what's been built on top of /tg/. The fork's own code is under `voidcrew/` in the game checkout. System pages (modules, edits, core, world) were last checked against `master` at f35d1ad8551 (2026-09-22). Treat every page as orientation and check specifics against the code.

---

## Hub pages

- [[Next-steps]] — human-maintained working plan: what we build next, in order
- [[remaining]] — human-maintained to-do list
- [[Roadmap]] — in-flight work across features, reconciled against master
- [[Ideas]] — brainstorm backlog
- [[Feature-History]] — timeline of when/why features landed
- [[_agent-guide]] — for AI agents reading or writing these docs
- [[_template]] — per-feature doc template

## Plans

Build specs and production checklists. Some describe work that has since landed; check the matching module page.

- [[plans/outpost-services-market]] — outposts as player-run service hubs: decks, ship bay + hull registry, access/fees, templates, commodities
- [[plans/outpost-services-market-survey]] — code survey backing the outpost services plan
- [[plans/choir]] — design spec for the second galaxy-wide threat (relay-hulk signal entity)
- [[plans/hoarfrost-matriarch]] — build spec for the first purpose-built elite-tier boss
- [[plans/ruin-bounty-missions]] — recovery + kill mission types
- [[plans/trader-outpost]] — static outpost shops + embargo
- [[plans/waypoint-tracker]] — helm navigation readout
- [[plans/radar-sensors]] — active scan, R&D tiers, star charts
- [[plans/weapons-bench]] — blueprint → part → gun pipeline
- [[plans/zone-loot-containers]] — zone-aware loot crates (syndicate caches)
- [[plans/helm-ui]] — HelmComputer UI (navigation readout, scan controls, category filtering)
- [[plans/integration-playtest]] — end-to-end loop test before a branch ships

## Design

The vision backbone — read these before doing planet-content work. Audits are snapshots from the date they were written; each one says at the top what has changed since.

- [[Progression]] — the core loop, four power axes, zones as the difficulty dial, two-branch endgame, and the build order
- [[Antag-boons]] — the vestige ruin/patron/trial/boon system: antag abilities as earnable player content
- [[Antag-ascension]] — the endgame capstone tier on top of Antag-boons: solo one-way arenas, 3 bosses, body-deleted-on-death
- [[Antag-ability-catalog]] — every TG antag ability audited KEEP/ADAPT/CUT
- [[Loot-economy]] — how high-tier gear enters the round: ruin drops, trader outposts + vouchers, cargo, and the blueprint→R&D→weapons-bench pipeline
- [[Rare-loot-uniques]] — the hand-made unique items and where they drop
- [[Ship-parts]] — the four meanings of "ship part" and how each is acquired
- [[Gas-economy]] — nebula gas scooping, plasma sublimation from ore, fuel-dock SKUs and exotic-gas wanted ledger
- [[Mob-catalog]] — every Voidcrew-specific mob type and where it spawns
- [[Planets-audit]] — audit of the planet types + phased improvement plan (July 2026 snapshot)
- [[Shopkeep-audit]] — every trader SKU justified against what players can already get (snapshot)
- [[Economy-audit]] — every credit/voucher faucet vs. sink (snapshot)
- [[Loot-audit]] — every player-obtainable loot channel (2026-07-21 snapshot)
- [[Missions-audit]] — the mission system: types, lifecycle, pain points, refactor proposals (2026-07-21 snapshot)
- [[Automation-audit]] — every player automation system (belts, manipulator + monkeys, circuits, plumbing, bots) and the abuse patterns any payout feature must survive (2026-09-24 snapshot)

## Ship studies

- [[ship-studies/index]] — per-hull map studies, the anatomy checklist and tone kit used for ship mapping

---

## Reference

- [[Other-codebases]] — other SS13 codebases to take content from: repos, licences, mob AI frameworks, scouted mobs, gun sprite paths, how to fetch

---

## Infrastructure

- [[OpenDream-Port]] — running voidcrew on OpenDream (SS14-engine BYOND reimplementation): toolchain, boot-parity findings
- [[OpenDream-Multicore]] — OpenDream fork with native multithreaded planet generation
- [[Tg-upgrade-2026]] — campaign doc for merging upstream tgstation (2026-08); not on master

## Modules

The bulk of Voidcrew's custom features. One doc per folder in `voidcrew/modules/`.

### Ships and flight
- [[modules/ship_upgrades]] — Modular hulls: Shipyard sells hulls, themes, room modules; loader stitches rooms in
- [[modules/shuttle]] — Ship hardware: helm, thrusters, construction console, hull survey, parts extraction, survey
- [[modules/overmap]] — Star-system map: zones, hazards, lazy planets and ruins, sensors, autopilot, derelicts
- [[modules/ship_combat]] — weapons console: locks, missiles, lasers, assault pods, shields, cloak, interdictor, siphon
- [[modules/gun_feel]] — Shiptest-style firing feel: camera kick, muzzle flash, flying casings, gunshot sounds, bullet streaks, hit flinch, faster bullets
- [[modules/plasma_weapons]] — Cinder and Furnace plasma guns (flasks, heat, venting, ash limbs), Kestrel and Hornet lasers, plasma pirates
- [[modules/electronic_warfare]] — ship hacking inside ship_combat: EW suite, exploit chips, trace and purge
- [[modules/drop_pod]] — one-shot planet drop pod and ship-combat assault pod boarding
- [[modules/transporter]] — Orbit-to-surface beam pad, console and transponders
- [[modules/comms]] — telecomms-free ship/site-scoped radio, Wideband, per-ship communications console
- [[modules/voip]] — branch implementation of proximity voice with automatic captions for voice-disabled players
- [[modules/holopads]] — site-aware ship-to-ship holo-calls; the same pads ring for pirate hails
- [[modules/circuits]] — Ship-scoped NTNet and NFC for circuits; USB links survive shuttle moves

### Threats and events
- [[modules/npc_ships]] — Pirate AI pool: yellow shakedowns, red boarding gauntlets, negotiation, keys, bounties
- [[modules/human_npcs]] — Human NPC base: real human bodies with AI, locked gear, throttled spawns, corpse cleanup
- [[modules/bounties]] — Bounty hunting: wanted criminals, the kingpin and kill-only lairs on human bodies; live hand-ins at trader lockups, dead/trophy turn-ins on ship pads
- [[modules/hyperviolence]] — Gore layer: hit lines, blood, head bursts, aimed crits, executions, finishers
- [[modules/outpost_police]] — Outpost security: wanted stars, radio witnesses, stealth patrols, arrest/fine/jail, mixed stun/lethal squad, accomplices and the ban, bomb blame, killable traders, recovery crews and medics, stick-up, gate emag
- [[modules/outpost_jobs]] — Fixer jobs: a fixer at each trader outpost hands out crime jobs (sabotage, smuggling, the safe, a hit, evidence, a jailbreak), graded for noise on the outpost police's crime signal
- [[modules/dynamic_events]] — ship-scoped /tg/ random events; one crewed ship per firing, zone and hull-size gated
- [[modules/lich]] — The Verdigris: opt-in galaxy-announced lich raid, persistent four-layer lair, hoard reward
- [[modules/colosseum]] — Grand Colosseum PvP event venue with modes, wagering, spoils vault, gear shop
- [[modules/contested_cache]] — Scheduled galaxy-announced PvP vault event paying a crate of ship parts
- [[modules/antag_ruins]] — vestige ruins trading ported antag abilities for trials; solo ascension capstones
- [[modules/mob]] — planet fauna: biome-faction reskins, hoarfrost matriarch boss, hermits, LRP elites
- [[modules/mob_spawn]] — wasteland hermit corpse presets and outfits dropped when hermits die

### Outposts, trade and economy
- [[modules/trade]] — Vouchers and three sanctuary trader outposts: shops, contracts, charts, crew reputation, security (see [[modules/outpost_police]])
- [[modules/trade_prison]] — Trader-outpost lockups: six-cell prison block and yard per outpost, player arrest sentences and yard jobs, NPC guards/prisoners/riots, front-desk warden and live bounty hand-ins
- [[modules/player_outposts]] — Player-founded overmap outposts: deeds, residents, treasury, freight, research sharing, service rooms and ship bays
- [[modules/ship_saves]] — Pay ship parts to save a ship in a ship bay, retrieve it once in a later round; three slots per player
- [[modules/cargo]] — per-ship bank, cargo console, ephemeral cargo shuttle, siphon lock, shuttle loans
- [[modules/missions]] — contract board built from objective datums: ruins, planets, research, hunts, outposts
- [[modules/drug_smuggling]] — Vex's drug-run contract: recipes, lab minigames, NT customs patrol
- [[modules/loot]] — zone caches with four-tier theme pools, zone guard markers, flat abandoned-crate channel
- [[modules/weapons_bench]] — Blueprint-gated gun recipes in the crafting menu, plus neural imprinting
- [[modules/cyberware]] — Splice's black-market chrome, capacity limit, Chrome Cradle, chrome salvage
- [[modules/gear_catalog]] — what every item does and how players get it, tracked tier ratings, and the pull request check on gates and prices
- [[modules/metrics]] — round_metric SQL event log for balance work: money, trade, missions, research, pirates, combat, deaths; ready queries
- [[modules/vending]] — Free vending override and marine gun-voucher vendors
- [[modules/mining]] — mining tweaks: survivor gear, WhiteSands flora, crew-owned fultons, tendril chest table

### Crew and players
- [[modules/captain_management]] — Ship Management panel, command transfer, crew elections, lobby crew applications
- [[modules/crew_management]] — Admin panel to promote, demote, kick or add crew on any ship
- [[modules/teams]] — Per-ship crew team datum, friendly HUD, multi-ship membership
- [[modules/cryo]] — per-ship cryo console and pods: join gate, job slots, return to cryosleep
- [[modules/preferences]] — Lobby ship-role category preferences feeding roundstart crew dealing and captain selection
- [[modules/onboarding]] — First-time notice, unarmed-ship zone advisories
- [[modules/tutorials]] — Passive tutorial checklist panel, opens on spawn, saved per ckey
- [[modules/outfits]] — Faction-themed job outfits that hull templates and ship themes assign to crew
- [[modules/clothing]] — SolGov clothing set plus welding-rated sunglasses override
- [[modules/intents]] — opt-in classic help/disarm/grab/harm intent selector replacing the combat toggle
- [[modules/voice_barks]] — Per-character speech blip sounds with listener preferences
- [[modules/antagonist]] — silent per-ship crew datum for the friendly HUD, plus leftover antag content
- [[modules/autotranslate]] — opt-in Russian/English chat and runechat auto-translation
- [[modules/paperwork]] — One-line override appending each fax machine's ID to its name

### Science, medical and chemistry
- [[modules/research]] — Per-ship/outpost disk techwebs, site-scoped linking, relays, survey-gated Voidcrew node tree
- [[modules/surgery]] — Research-gated experimental dissection tiers with reopenable corpses
- [[modules/cloning]] — Researchable cloning vat: imprint while alive, wake in a grown clone
- [[modules/nanites]] — Legacy tg nanites: programmable host swarms, ship-local cloud backups, research-gated programs
- [[modules/chemistry]] — monkestation chemistry ports: novelty reagents, drinks, pour sounds
- [[modules/reagents]] — Legacy medicine reagents; only puce essence and sarsaparilla are obtainable
- [[modules/food_and_drinks]] — Sandblast Sarsaparilla bottles, bottle crate and sandstar collectible (WhiteSands port)

### Other
- [[modules/power]] — PACMAN generator retune: longer burn, part-driven scaling, toned-down uranium mode
- [[modules/vehicles]] — Keyless beach ATV subtype
- [[modules/storage]] — Smart locker: catalogued storage for loose items
- [[modules/throwing]] — Thrownthing leak fix and live-throw diagnostics counter
- [[modules/admin]] — Overmap Management panel and feature-testing admin debug verbs
- [[modules/unit_tests]] — fork unit tests, tg runner hookup, local running

---

## Edits — overrides to base /tg/

Patches and overrides to upstream code. One doc per area in `voidcrew/edits/`.

- [[edits/overview]] — how voidcrew/edits overrides chain, hook pattern, doc map
- [[edits/_onclick]] — scaled HUD action buttons, bare-hand clicks at range
- [[edits/machinery]] — ship camera networks, crew monitor, AI scoping, power, plumbing, market
- [[edits/misc]] — root overrides: config, jobs, ChangeTurf, lighting, planet air, access, overboard
- [[edits/mobs]] — ship join menu and spawn pipeline, respawn button, green-zone waiver
- [[edits/objects]] — planetary tendrils, extinguisher, container bans, wrenchable fixtures
- [[edits/subsystem]] — no antagonists, roundstart fleet and jobs, no BSA, no station money
- [[edits/surgery]] — natural decapitation, leg organ surgery, self-surgery

---

## Core — top-level non-module systems

Infrastructure that supports the modules.

- [[core/overview]] — Map of core folders and where other voidcrew folders are documented
- [[core/controllers]] — Planet fauna manager, idle simple-animal wakeup, and memory census subsystems
- [[core/datums]] — Planet definitions and generator, packed map slots and footprints, weather sites, ruins
- [[core/defines-and-helpers]] — Shared voidcrew defines, signals, traits, and berth, turret and stock-part helpers
- [[core/machinery]] — Hull defense turret plus beach jukebox and ERT suit storage map variants
- [[core/mapping]] — SSmapping overrides, z-level ceiling, ship templates, voidcrew docking port, Workshop ship files

---

## World — maps, gamemodes, areas, objects, turfs

- [[world/overview]] — where maps, areas, objects and turfs live
- [[world/maps]] — hull, module, ruin, outpost and planet map folders
- [[world/gamemodes]] — round ends when the bluespace jump completes
- [[world/areas]] — colosseum, lich lair, kudzu and megafauna bans, asteroid fields
- [[world/objects]] — unowned props: permit, engine boards, loot caves, radiation, flora
- [[world/turfs]] — planet ground, zone-scaled ore walls, lava, themed ship turfs

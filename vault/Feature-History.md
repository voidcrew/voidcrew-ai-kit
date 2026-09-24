---
name: Voidcrew feature history
description: Timeline of when and why custom features landed, mined from git log
type: history
---

# Feature history

Chronological view of what was added, when, and (where the commit message reveals it) why. Built by mining the git log of the game checkout, filtered to the `voidcrew/` subtree. Last extended 2026-09-23, up to master at 2026-09-22 (PR #438).

## Shape of the project

Voidcrew is a long-running fork of /tg/station that converts the single-station model into a multi-ship overmap game: every player starts on a small flyable ship, jumps between star-system tiles, fights pirates, surveys planets, and races to a bluespace exit before the round ends. The fork's code lives entirely under `voidcrew/` (modules, edits, datums, controllers, etc.) and replaces or layers on /tg/'s station/round flow with overmap-driven content.

Master's history for the `voidcrew/` subtree starts in August 2022. The fork was brought up to then-current tg in January 2024. Mid-2024 added engine fixes, the survey console, drop pods and a first procgen planet stack. July 2025 enabled ship parts. The fast phase starts in **late November 2025**, when the modern overmap-with-planets stack landed (the "broken lighting" / "planets spawning and showing up on overmap" commits on Nov 22). An "own-your-ship" line through late November and December laid down ship currency, a clothes shop, the helm console rework and the per-ship economy. Ship-to-ship combat (missiles, lasers, shields, interdictor, cloak) took most of December 2025 into early January 2026. January brought zones, missions, cargo, modular ships and ship-parts purchasing, monke-tts voice barks and the intent system. NPC pirate ships landed on Feb 7.

After #120 (Feb 9) master was quiet for seven months. Work went on elsewhere: a `planets` branch (Feb to Jun, never merged as a branch), then the long-running `antag-dispersal` branch (Jun 10 to Sep 6). That branch landed on master as one squash commit, **#123 "Vestiges, Zone Economy, and the Roguelite Overmap", on 2026-09-07**. It brought trader outposts and vouchers, player outposts, Vestige ruins and boons, the Colosseum, cyberware, electronic warfare, drug smuggling, the lich raid, dynamic events, roundstart fleet randomization, dynamic planets and a large bug-fix wave. From Sep 7 master moves through ordinary PRs (#271 to #438 by Sep 22).

Recent activity (September 2026) is mostly stabilization after #123: planet and ruin cleanup timers, z-level packing, docking and cargo edge cases, trader outpost protections, NPC ship behaviour, and CI checks on ship map assets. New content in the same window: trader outpost management, independent room crews and silicon crews for ship variants, and two community hulls (Squab, Nanobead).

Sources: master's first-parent log (137 first-parent commits touch `voidcrew/`, 332 commits in total), PR titles since Sep 9, the #123 squash message, and the pre-squash branch log for dates. Entries up to May 2026 were reconstructed earlier from branch reflogs and file mtimes, so they include branch work that did not reach master as-is (see `## Method`).

## Timeline

> Entries from here through May 2026 were reconstructed from branch reflogs and file mtimes, not from master. Dates are branch dates. Master's own first-parent milestones for the same period are listed where they matter.

### Pre–November 2025 (baseline)

Master's first-parent log does reach this period. Milestones visible there:

- **2022-08**: the `voidcrew/` subtree first appears.
- **2024-01-02**: fork updated to then-current tg ("enough fixes to let it build").
- **2024-06**: engine, surgery and planets-on-init fixes (#2 to #23). **Jun 26**: survey console, "the beginning of a new progression system" (#30). **Jul 9**: [[modules/drop_pod]] (#31).
- **2024-07 to 2024-08**: first procgen planet stack with lighting, rivers, ruins, megafauna and multi-z caves; reserve docks removed; "working with modern tg".
- **2025-07**: planet lighting work, ship act (#46), ship parts enabled (#49 to #53).

The fork already contained, by the time the reflog window opens: [[modules/overmap]] (zones, ships, jumps), [[modules/shuttle]] (helm, ship_parts, survey, engines), [[modules/ship_combat]] scaffolding, [[modules/cargo]], [[modules/nanites]] (reintroduced legacy /tg/ system), [[modules/research]] (per-ship techweb), [[modules/missions]], [[modules/antagonist]], [[modules/teams]], [[modules/clothing]], [[modules/outfits]], [[modules/mob]] / [[modules/mob_spawn]], [[modules/mining]], [[modules/drop_pod]], [[modules/reagents]], [[modules/surgery]], [[modules/vending]], [[modules/vehicles]], [[modules/power]], [[modules/paperwork]], [[modules/preferences]], plus the [[edits/subsystem]] and [[edits/mobs]] overrides that turn /tg/'s station-centric ticker/economy/jobs into ship-centric flows. Treat everything in those modules as "already there" — the timeline below tracks _changes after that_.

### November 2025

- **Nov 22**: [[modules/overmap]] gets a major rework — "planets spawning and showing up on overmap" lands; lighting initially broken, then fixed.
- **Nov 22**: New [[modules/drop_pod]] activity (latest mtime aligns with this window).
- **Nov 22**: [[modules/nanites]] tweaks (machine code touched).
- **Nov 23**: TGUI fixes for voidcrew UIs ("working voidcrew uis"); doc cleanup.
- **Nov 24**: `own-your-ship` branch begins — economy work, working clothes shop, working shop menu with credits — foundation of the store module (removed in #123) and the per-ship credit system.
- **Nov 26**: Helm console rework + "ship currency" implementation lands.
- **Nov 28**: the store module and the `custom_slots` module (both since removed) consolidate (latest mtime in those folders).
- **Nov 30**: [[modules/preferences]] rework, weather audio additions, weather controller subsystem.

### December 2025

- **Dec 1**: "all planets" commit — full set of planet biomes (beach, jungle, lava, snow, wasteland, debug). [[core/datums]] mapgen suite consolidated.
- **Dec 1**: `tg-voidcrew-ship-combat` branch created; first pass of weapons + tools.
- **Dec 2**: Working weapons/tools, interdictor first pass.
- **Dec 2**: `dynamic` branch — atmos turf equalization, breathable mix on planets.
- **Dec 4**: Various turf fixes; admin verb to use helm console in AI mode; ship disk in autolathe.
- **Dec 4–6**: Combat stack hardening — "removed unneeded weapon tech", "general improvements" on ship combat.
- **Dec 6–8**: Missiles work in progress, then chemical missiles, then moveable missile launchers; sprite work.
- **Dec 8–9**: Ship shields land — boundary logic, working generator mesh, then full per-ship auto-generated shields.
- **Dec 9–10**: Lasers in progress, then "FIRING MY LASER BLAAAAAAA"; turret lasers; multi-beam fixes.
- **Dec 21**: `tg-voidcrew-construction-console` branch — mobile port direction issues, then working mobile-port moving, deconstruction, blast-door tinyfan preservation, full shuttle constructor circuit added to research tree.
- **Dec 23**: Cargo rework — `tg-voidcrew-cargo` branch — fixed cargo console, ship-to-ship purchase, crate delivery, shuttle-loan events.
- **Dec 23–25**: Combat polish — require external turrets, working turret lasers, alignment, multi-beam fixes, pocket-turf shield fixes; all ships get auto-generated shields working.
- **Dec 26**: Sound work — TGMC rocket sledge / rocket whistle imported. UI changes for combat console.
- **Dec 27**: Shield/cloak optimizations, mesh shield gen, performance pass.
- **Dec 27–28**: Interdictor polished — first activation stops ship, 5-second timer, kinesis effect.
- **Dec 29**: Combat console UI refactor; research tree modified for ship combat; protolathe icons for missiles fixed.
- **Dec 29–30**: Big bug-fix wave; ship-interior visibility scales with damage; themed combat consoles; delayed docking.
- **Dec 30**: Forcefield restrictions lifted in space, restricted while docked; shield adjustments for planets; cloak fixes; shield gibbing replaces dead meteor code.

### January 2026

- **Jan 4**: NPC ships branch (`tg-voidcrew-npc-ships`) created; first npc movement + combat behavior. Player bounty / mission board polish in [[modules/missions]].
- **Jan 5**: Working NPC patrol; fleet engagement gating ("won't move when engaging unless player does"); force dock on crash; massive code optimization. Cargo-shuttle [[modules/cargo]] rework lands.
- **Jan 6**: Improved AI; event-driven pathing — major perf win. Shuttle integrity system rewritten "250x less cpu intensive". Mass shown as raw numbers in helm repair console.
- **Jan 7–8**: Shield-bursting + mutual exclusion with cloak; nebula hiding; pirate factions added to npc ships; yellow zone for weaker pirates.
- **Jan 11**: `modular-ships` branch — modular ship system, documentation, ship purchase UI, upgrade-perma purchasing — foundation of [[modules/ship_upgrades]].
- **Jan 12**: `scarab` ship theme; ship parts admin verb (`tg-voidcrew-ship-parts-admin-verb`).
- **Jan 13–14**: `ship-themes` branch — themes consolidated, better modularity, job slots per theme; map-diff-bot and modular spawn added to shuttle manipulator; shuttle purchase menu improved.
- **Jan 14**: Test-bot CI scaffolding (`test-bot`).
- **Jan 16**: `monke-tts` branch — Monkestation TTS port; then `port-monke-tts` (re-port of monkestation2.0 tts). [[modules/voice_barks]] modularization of the tgui voice stuff.
- **Jan 17**: [[modules/intents]] branch — full classic 4-quadrant intents, keybinding fixes, pref fixes.
- **Jan 23–25**: NPC AI improvements — pirate ship claiming, abandonment system replaces ship-ruin system, pirate missions implementation, universal bounty missions, bounty loot improvements.
- **Jan 25–26**: Pirate negotiation — comms holopad, hologram negotiation, decapitation, custom bounties POC.

### February 2026

- **Feb 4**: Pirate-ship coordinates added; decapitation + custom bounties checkpoint.
- **Feb 5–6**: Pirate negotiation fully working; new join menu; increased shield regen; cargo broken-then-fixed; signal events for zone transition + long voice barks.
- **Feb 6–7**: Combat sounds restricted to cordoned areas. Ship-combat integration polish.
- **Feb 7**: NPC spawn waves foundation (drop pods, pathing, bosses, loot still TODO); mob AI improvements.
- **Feb 8**: Multi-zone NPC distribution; door access fixes; job-slot fixes; power leaks; NPC ship claiming. Cleanup commits before merge.
- **Feb 8**: `bug-fixes` branch — pirate-code cleanup. `ci-stuff` / `ci-2` — compile/integration test scaffolding.
- **Feb 8**: Outfit and corpse improvements; data-siphon rework; combat balance pass; multi-ship roundstart.
- **Feb 9–10**: Mostly upstream merges and small tweaks.

### Late February – March 2026

These entries track the `planets` branch. It never merged into master; its last commit is dated 2026-06-09. Planet work reached master later, through #123.

- **Feb 21**: `planets` branch becomes the active line. Reverts `Swaptostatic` (#88), atmos balancing on planets, atmos fixes.
- **Feb 21**: [[edits/subsystem]] update (latest mtime in subsystem).
- **Feb 24**: "Smaller planets, cordoned areas, jaunt fixes, weather performance improvements (only living mob checks)".
- **Feb 27**: Midround planet spawning works.
- **Mar 4**: Weather optimization. [[core/mapping]], [[core/controllers]], [[core/datums]] all see latest activity in this window — the planet pipeline is being tightened.
- **Mar 4**: [[modules/shuttle]] `survey/survey_computer.dm` updated.
- **Mar 9**: Dynamic planet spawning, then "planet recycling" — the `planets` branch HEAD at the time.

### April – May 2026

- **May 9**: [[modules/overmap]] sees fresh activity (latest mtime under `controllers/subsystem` and `modules/overmap`) — overmap subsystem and overmap module touched on the working tree.
- Otherwise mostly upstream merges / no reflog activity in this window.
- Note: there are no commits in this window on master or on the branch that became #123. The May 9 entry came from file mtimes and has no matching commit.

### June – early September 2026: the #123 line

Nothing landed on master between #120 (Feb 9) and Sep 7. This period's work lived on the `antag-dispersal` branch and reached master as one squash commit, #123, on 2026-09-07. Dates below are branch commit dates. Everything in this section is on master from Sep 7.

#### June 2026

- **Jun 10**: [[modules/missions]] ruin bounty missions (kill targets, object retrieval) paid in trade vouchers. See [[plans/ruin-bounty-missions]].
- **Jun 11**: [[modules/trade]] trader outpost proof of concept. See [[plans/trader-outpost]].
- **Jun 12**: Waypoint tracker; [[modules/loot]] first appears. See [[plans/waypoint-tracker]].
- **Jun 13**: Radar and sensors with an upgrade tree ([[plans/radar-sensors]]). Blueprint proof of concept in [[modules/weapons_bench]] ([[plans/weapons-bench]]).

#### July 2026

- **Jul 14–15**: [[modules/player_outposts]] land, with rare ruins, blueprint imprinter and shop improvements. Vestige ability ruins and the roguelite boon rework. See [[Antag-boons]].
- **Jul 16**: The weapons workbench machine is removed; blueprints feed the crafting menu instead ([[modules/weapons_bench]]).
- **Jul 17**: Large ruin update and custom loot ([[modules/loot]]).
- **Jul 18**: [[modules/dynamic_events]], [[modules/holopads]], landable asteroids, outpost shields, and an atmos and weather performance pass. The [[modules/colosseum]] arena lands the same day. Contested caches and cloning modules appear.
- **Jul 24**: [[modules/drug_smuggling]].
- **Jul 25**: The Hoarfrost and the lich raid ([[modules/lich]], [[plans/hoarfrost-matriarch]]).
- **Jul 28**: Vestige ascension endgame ([[Antag-ascension]]) and shopkeep overhaul ([[Shopkeep-audit]]). Large tgui overhaul. MODsuit bench changes and job packs in the [[modules/trade]] shop catalogs.
- **Jul 30**: Roundstart fleet randomization (random modular hull, theme and modules, fleet scaled to population). Transporter module (pad, console, transponder). Standard ship starting equipment. Ship-part pricing pass. Dynamic planets. Bitrunning made reachable, with a Delta bay and the Nullstack Arcade ruin.
- **Jul 31**: Player wiki (`wiki/`). A merge-readiness audit fixes 60+ bugs. 15 fork conformance unit tests added.

#### August 2026

- **Aug 1–2**: Fixes for hull tiles and thrusters stranded on undock; collapsed engine mounts rebuilt before every move. Lobby fixes.
- **Aug 4**: [[modules/cyberware]]: the Chop Shop parlor, the Chrome Cradle, a chrome capacity limit and four tiers of implants. Trader favor and better piloting.
- **Aug 5**: [[modules/electronic_warfare]] suite and combat console faceplate. Each ship-part class gets its own sprite. MonkeStation chemistry port.
- **Aug 12**: Planets re-enabled.
- **Aug 14**: Autopilot and survey improvements; survey from a nearby tile; techweb requirement reduction.
- **Aug 16–18**: Overmap object lifecycle and hard-delete fixes.
- **Aug 20**: Memory campaign: encounter packing, a max-z ceiling, leak fixes, worldgen performance.
- **Aug 21**: Admin crew management panel and automatic captain assignment ([[modules/captain_management]]).
- **Aug 22**: A fix batch: planet junk and fauna are swept from a landing footprint, USB links and NTNet work aboard ships, crew-built cameras join the ship network, missiles take chemical payload cores, player ships show in the ghost orbit menu. Live RU/EN speech translation is ported (`voidcrew/modules/autotranslate/`).
- **Aug 23**: Smart lockers. Cryo re-entry cycle with a per-ship rejoin cooldown ([[modules/cryo]]). Z-level budget with a population-scaled ceiling and a Colosseum gate.
- **Aug 25**: Derelict lifecycle, assault pod boarding, and guns that fire out of ruins.

#### September 1–6, 2026

- **Sep 1**: Abandoned crates become the flat loot channel ([[modules/loot]]).
- **Sep 2**: Bug-fix branches merge: numbered issue fixes across construction, combat, docking, cargo, HUD, planets, pods and ship maps.
- **Sep 4**: Feature branches merge. Research: ammunition nodes and construction servo upgrades restored. SOS: distress beacon on the helm. Hazards: overmap hazards spawn as local clusters, planet storms capped, radiation shielding for tritium nebulas. Crew: ship applications, crew-only airlocks, command transfer and captain elections ([[modules/captain_management]]). Construction: bolted fixtures unbolt. Ship maps: Phalanx options, firelocks and cameras on purchasable hulls.
- **Sep 5**: Vestige overhaul: passive rites and field counters replaced with active solo trials ([[Antag-boons]]). Launch progression pass: cargo quotes, specialist repricing, trader supplies ([[Economy-audit]]).
- **Sep 6**: Player outpost expansion: home services, a compact management registry, an admin outpost manipulator, fleet research through ship relays, and remote management via Registry uplink cyberware ([[modules/player_outposts]]). Autopilot simplified; the helm chart shows the planned route ([[modules/overmap]]).

### September 2026 (master)

- **Sep 7**: **#123 "Vestiges, Zone Economy, and the Roguelite Overmap" lands on master.** Same day: ship-parts and respawn-timer config (#271); base hulls made free; crew joining improvements (ship password filters, crew pings); outpost self-defense, banking and prisoner fixes; the screentip shows the current overmap zone when idle; abandoned planets are cleaned up and Vestige ruins capped at five; ship parts wiki guide.
- **Sep 8**: Mission arrival is detected while ships coast. Mapping and ship-authoring guides rewritten; feral demon heart drops removed. Megafauna aggro logging; translation output restrictions load from server config. Automatic starter supplies removed from player ships. Beach ruins remapped (#273). The Colosseum vault uses the smart locker UI. CI publishes compiled resource archives.
- **Sep 9**: Shipped config turns the database off by default. Overmap admin management and repair-ship cleanup (#277).
- **Sep 10**: Planet generation settings move into planet definitions (#286). See [[core/datums]].
- **Sep 14**: Upgrade room shapes recorded for the map editor via a marker `footprint` var (#294, [[modules/ship_upgrades]]). Ship expansions no longer announced to admins (#290). MonkeStation soft-crit item use (#284). Cyrillic runechat fonts (#278). RCD silo access outside ships and across z-levels (#283). Crew can link IDs to ship bank accounts (#279). Elite Dissection fix (#287). Every loaded planet interior gets an unload countdown (#285). Docked ships are preserved while crew visit connected facilities (#280).
- **Sep 16**: Independent room crew for ship variants (#385). Trader outposts: protection from singularities and hazards (#380), management from Overmap Management (#382). Plumbing survives docks and rotation (#378). Hull powernets survive jumps (#295). Helm consoles protected from non-crew (#383). Ship and outpost mobs protected from planet cleanup (#282). Module floors keep their mapped dir (#395). Preview fixes (#388, #397). Free ships enabled by default in config.
- **Sep 17**: [[modules/npc_ships]] stop retreating between shots (#288) and stop re-scanning the same ship (#387). Ruin cleanup timers start when interiors load (#392). Trader outpost turrets shoot xenos and hostile wildlife (#396).
- **Sep 18**: No respawn delay for deaths in the Neutral Zone (#401). Outpost-docked ships exempt from abandonment timers (#402). Outpost aggressor marks expire (#403). The R&D kit becomes a flatpack (#399). CI rejects incompatible R&D servers in ship maps (#398).
- **Sep 20**: Silicon ship crew and mapped AI core validation (#425). Squab-class multipurpose frigate (#293) and Nanobead (WIP, #384), both community hulls. Kudzu blocked on trader outposts (#426). Bluespace Artillery removed from the station goal roll and cargo catalogue (#427).
- **Sep 21**: Large fix batch. Planets: shared gas mixture for untouched planetary turfs (#407), fauna keep carried player corpses (#421), duct salvage cleared with encounters (#435). Overmap: no unused roundstart space levels and every z-level mint logged (#406), autopilot avoids radioactive nebulae (#410), space drift fixes (#419). Cargo: rotated-hull deliveries (#420), passenger safety on departure (#408). Also windoor seals (#423), duplicate Siege docking port (#422), Pandora arena portals (#412), MOD night vision (#415), thrownthing leak (#405), laser breach camera reveal (#417), armor upgrades (#409), imprinter board categories (#411), construction upgrade disk salvage (#413), puzzle pillars (#414), Legion cleanup (#424). CI rejects orphaned ship maps and previews (#432); ship preview metadata split per ship (#431); obsolete Squab files removed (#430).
- **Sep 22**: Ship catalog no longer latches empty when opened during boot (#437). CI PR-notification workflow trimmed (#438).

## Method

This pass (2026-09-23) mined the game checkout at master `f35d1ad8551`:

```
git log --first-parent --format="%h %ad %s" --date=short -- voidcrew/
git log --first-parent --merges --format="%h %ad %s%n%b" --date=short --since=2026-09-07
```

- **Master first-parent log.** Direct commits and squash-merged PRs give titles and dates. Merge commits carry the PR title in their body.
- **The #123 squash message.** It lists about 220 squashed commit subjects, mostly from Aug 22 to Sep 6.
- **The pre-squash branch.** `git log 8b2f75e5d26..antag-dispersal` supplied dates for June to early September. Its merge base with master is #120.

Entries from November 2025 to May 2026 come from an earlier pass that had no `git log` access. It used branch reflogs (which cover about Nov 22, 2025 to Mar 9, 2026) and file mtimes. Those entries follow branch dates, include the unmerged `planets` branch, and were only checked here where master clearly disagreed.

To extend this page, run the first-parent log from the last date covered and read PR titles from merge bodies.

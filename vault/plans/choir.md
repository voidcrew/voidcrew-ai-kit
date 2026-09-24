---
name: The Choir — galaxy threat 2
description: Full design spec for the second galaxy-wide threat (relay-hulk signal entity); build started 2026-08-11 on the `choir` branch
type: plan
status: built — awaiting playtest
last-touched: 2026-08-12
---

# The Choir

Second galaxy-wide threat, built on the skeleton proven by [[modules/lich]] (The Verdigris): a named site surfaces late in yellow/red space, announced to everyone; an escalation clock fires band-gated events at every crewed ship; the only off-switch is a raid on a persistent interior. Where the lich attacks bodies and minds, the Choir attacks **machines and trust**.

Build lives on branch `choir`, based off `antag-dispersal`. Five phases; see *Build plan* below.

## The identity razor

**The Choir never creates — it records and replays.** Every ability must be describable as "playback through something that was already there": a voice it heard, a face it saw, a machine it reached. Consequences, all deliberate:

- No bargaining or negotiation. It has nothing original to offer. Dialog (via holopad) is flavor and intel only — it will state how many masts still stand, and it will quote your own planning back at you.
- No mind control, hallucinations, or biology. The lich owns minds; the Choir owns machines. Keeps the two threats' territories disjoint.
- No fabrication. Hardlight projections are *recordings given light*; the moment it invents matter or tactics it's a generic rogue AI and the identity dissolves.

**Voice** (per the project prose rule — normal register, no mysticism): it signs nothing; its fakes are formatted exactly like real traffic. When it speaks as itself it is flat, plural, and plain: "We heard you. You said you would come here. We waited." Delivery reuses the pirate-hologram voice-bark stack (`voidcrew/modules/npc_ships/code/negotiation/pirate_hologram.dm`) with a *different borrowed pack per appearance* — recognizable by inconsistency.

## How it hears (USER RULE: no counterplay)

The listening is **not a mechanic** — no tap component, no sweep verb, no purge for it. The moment listening is a removable bug, the playerbase debugs it out the round the threat is announced. Instead: the Choir hears anything sent over any ship radio, by fiat (it is a relay; ship radios are subspace equipment). Implementation: one global hook on radio traffic feeding capped per-ship ring buffers stored on the site object. Nothing attaches to ships; there is nothing to find.

Only *behavioral* counterplay exists: talk off-radio and it has less of you. Wideband is nearly unused on this server — ships talk on their own network-keyed channels ([[core/defines-and-helpers]] comms architecture) — so the recorded material is each crew's own internal chatter, which is the point.

## Atmosphere vs. obstacles (USER RULE: deceptions are atmosphere, never mechanics)

Players habituate to any information trick within a couple of rounds — scripts repeat, nobody calls their own ship, real crew are identifiable instantly. So impersonation is **texture**: no counterplay needed, no harm done, unstoppable while it lives.

**Atmosphere inventory** (potency-gated ambient beats): the machine chorus — every powered machine on the ship says the same recorded line simultaneously, then silence; light-chases down corridors; holopads flaring with static figures, later crew-shaped doubles speaking recorded lines; vendors in unison; forged PDA messages; fabricators printing junk (never usable items — lich loot rule 1 holds); doors deny-chiming in rhythm.

**Obstacles** (honest difficulty: compounding failures, untrustworthy infrastructure, bodies interrupting tasks, attention scarcity):

- The 14 EW payloads ([[modules/ship_combat]] electronic_warfare) fired as beats. The purge-from-weapons-console + loud subsystem warning contract stays intact for payloads. Hardened ships get a mimicry fallback beat instead of a wasted beat. This doubles as PvE playtest coverage for the whole unplaytested EW module. *Plumbing:* payloads type their attacker as an overmap ship — the site needs an attacker shim, and every fired payload's `can_apply()` must be audited for silent site-attacker no-ops (same silent-gate class the lich file documents around `allow_magic`).
- **The pad intruder** (user-ratified contract): a hardlight hostile that acts like a normal hologram minus the camera/AI plumbing. Spawns at a powered holopad; leashed to `holo_range = 5`, same-z (deliberately dropping the stock same-area clause — `code/game/machinery/hologram.dm:708` — so it can cross a doorway); dissipates instantly if the pad is unpowered, broken, or switched off. Build: `/mob/living/basic` + `DEL_ON_DEATH` + `/datum/component/holographic_nature` (free glitch visuals; precedent `/mob/living/basic/carp/holographic`) + a small pad-tether. Crew-shaped variants wear recorded crew appearances (zero sprite work). Pad-adjacent at mid bands; powered-fixture-anywhere reserved for potency 7 so safe corners dry up at the top of the ramp.
- High-band events are internally compound *by design* (one event datum = blackout **and** an intruder off the pad in the dark), because single failures are rote and pairs are stories.

Band sketch: 0–1 listens (static + fragments, sensor ghosts, cameras), 2–3 mimics (fake alerts, roll-call, klaxons/lights payloads, first intruders), 4–5 speaks as you (forged announcements/radio/PDA, vendors, utility payloads), 6–7 conducts (heavy payloads — helm fights the pilot, runaway burns, breaker trips — plus compound events and two round-long one-shots on the `tongues_of_the_dead` precedent).

## The kill path

1. **Masts (most of the raid).** N amplifier masts on the station exterior — catwalk EVA territory. Masts are **indestructible and tool-sequence-only** (ward precedent: smashable = skippable): weld housing → cut feeds → pry emitter, real do_after time under harassment from shootable defense drones/turrets. **Each mast down lowers the potency cap galaxy-wide, immediately and announced** — the Choir *degrades*; a bloodied partial raid still permanently improves the galaxy. Mast count also degrades hologram fidelity (visible progress bar on every projection).
2. **The last mast opens the shutters.** The core sits in an inner alcove behind site-driven poddoors (colosseum-gate drive pattern; poddoors crush, can't be wedged). No shield bar, no hackable circuit, indestructible shell, NOTELEPORT areas throughout.
3. **The fight — door-cycle model, three phases** ("movements" is flavor only; code says phase):
   - Shutters open → the room pattern runs, this phase's mirror wave spawns, core exposed.
   - Core accepts **one third of max HP per window, per-hit clamped to the remaining budget** (this is the bomb answer). Budget spent → shutters slam: the thing seals *itself*, diegetically. No abstract armor state — when you can't hurt it, you can't see it.
   - Sealed: clear the surviving wave (the only gate — no timer; low-DPS parties just take longer, and turtling advances nothing) → shutters reopen into the next, harder phase.
   - Window 3's budget is the last third: no reseal, it dies.
4. **Death:** every projection in the galaxy pops; every holopad flares once, plays one final borrowed line, goes quiet; genuine all-clear. Site persists as a lootable husk (lich never-unload precedent — masts stay cut, floors stay reached, and *surviving mirror copies linger as garrison for the next attempt*).

**Boss kit** — per the locked elite-mob principle (telegraphed spatial demands; the rejected direction is "rules about the fight" gimmicks solved at the loadout screen). Hierophant-shaped, stationary, each ability a different positional question:

- *Sweep*: wall speaker array charges visibly → linear blast crosses the chamber ("which lane are you in?")
- *Chord rings*: concentric pulses with survivable gaps ("are you moving?")
- *Spotlight*: a fixture tracks one raider with lag → hardlight slam on the lit tile ("are you near your friends?" — the light-chase atmosphere piece weaponized)
- *Pad flare*: chamber pads glow in sequence marking where the next mirror wave spawns ("collapse on the spawn or hold?")

Phase 1 = one pattern, slow; phase 2 = two patterns, faster; phase 3 = compound at max tempo. **Mirror waves are the pressure, not the boss**: hardlight copies of the raid party, snapshot of carried weapons *per wave* (closes the stash-gear exploit), archetype-matched (melee/ballistic/laser — not literal gun cloning), auto-scaling with bodies in the room. All summons route through a capped registry with `DEL_ON_DEATH` (never-unloading map: leaks are forever — lich_mob.dm doctrine). Boss type is megafauna-*tier*, never megafauna-*typed*: `/mob/living/basic/` sharing no prefix with the banned strings the ruin test scans for.

**Sound doctrine (USER-RATIFIED):** audio cannot be auditioned during the build. Telegraphs are **visual-first** — floor overlays, turf glows, fixture states, verifiable in renders — and the fight must read fully muted. Sounds reuse existing battle-tested tg combat assets, shortlisted for the **user to audition**. Nothing custom-composed; nothing gameplay-synced to a beat.

## Loot

Two-part payout mirroring lich_loot.dm (idempotent hoard drop at a mapped landmark + galaxy-wide dispersal), calibrated by its doctrine: bounded, narrow, or retunes of gear already in the economy; at most one argued exception.

**Hoard** (aimed at EW/engineering players, not the lich's occult melee kit):
- Exploit cartridge library — the full EW set incl. heavy tiers; existing shop items bundled, zero new power.
- **Global listen-only radio** (USER SWAP, replaced the recorder box): hears every ship's channel at once, prefixed by ship, cannot transmit. The Choir's actual organ as a trophy.
- Conductor's interface — speak through any machine on your own ship. PA toy, social artifact.
- **Hardlight projector** (the one argued exception): pocket pad deploying a hardlight double of the user that draws NPC aggro briefly. Self-balancing: useless against humans (players clock holograms instantly), works exactly on the dumb AI it should — same boundedness argument as the siphon staff. Bridle-style pricing on top: charges, cooldown, loud deploy.
- Salvage layer — cut masts and the dead core strip into telecomms-grade parts. Materials, not credits (no new faucet).
- CUT: "the Chorus" cartridge (fired the chorus at an NPC ship — no mechanical meaning, joke item).

**Dispersal**: every living player receives a one-charge **echo** — a hardlight after-image decoy of yourself. The lich hands everyone a spell; the Choir hands everyone a small piece of the playback.

Hoard stays a single contested pile (lich precedent; masts and dispersal already pay every crew).

## Build plan

Branch `choir`; five separately gated phases; every phase gates on `tools/build/build.bat dm` clean.

- **Phase 0** — extract `galaxy_threat` base from lich_site.dm (clock, fire-on-every-ship, roster filter, broadcasts, persistence, waypoint/spent), generalize `schedule_lich_lair()` → `schedule_galaxy_threat()` (single slot, identical gates: 120 min, 30%, ≥4 players, one per round), add additive `driven_only` flag on the voidcrew event base. Zero lich behavior change; lich unit test stays green.
- **Phase 1** — ears & voice: defines, global radio hook + ring buffers, speaker enumeration, forged announcement/radio/PDA emitters, pad projection + borrowed barks, minimal site object. Gate: debug verbs (dump buffer, force chorus).
- **Phase 2** — beat roster: atmosphere events, EW attacker shim + `can_apply()` audit table + hardened fallback, pad intruder, compound events, one-shots. Gate: force-fire admin verbs + roster test (every band ≥1 eligible repeatable event).
- **Phase 3** — the site dmm (≤222×222, indestructible shell, mast catwalks, core alcove + poddoor ring), mast machinery, garrison (NOT ship-defense turrets — those deliberately can't hit players), core boss + mirror waves, loot. Gate: render review, smoke dock-and-board, megafauna-ban test.
- **Phase 4** — broadcasts, sound shortlist for audition, admin verbs, wiki page, playtest-knob list, full unit-test run vs. the known-failure baseline.

**Open playtest knobs (deliberately not invented):** core HP and window budgets, pattern tempi, wave archetype damage tables, intruder health/cadence, echo/projector charges and durations, hardening-vs-beat-interval tuning, mast count (leaning 3).

## Build outcome (2026-08-11 → 08-12)

All phases shipped on branch `choir` (cut from antag-dispersal `56282d854db`), each independently reviewed and gated: phases 0–3 + loot on focused unit runs, phase 4 on the **full suite** — 412 tests, 397 passed, 15 failed, all 15 baseline-attributed (14 by name vs the 08-05 list; `create_and_destroy` by content: monkechem chemistry runtimes, a docking-port index error, brain-organ spam — zero Choir frames, zero Choir types in the harddel list, zero choir/galaxy_threat symbols in 37k runtime entries).

Not in the original plan but shipped: two real bugs the full-suite gate caught (marksman mirror's missing ranged-attacks component; an `apply_cuffs`-adjacent contamination) and one upstream fix — a **dead-area guard in SSmapping's reservation-return loop** (`code/controllers/subsystem/mapping.dm`, marked VOIDCREW EDIT): a reaped transit dock's dead area ([[modules/overmap]] SSshuttle reaping) could wedge `fire()` into a permanent runtime storm that was randomizing baseline test failures. Root cause (areas deleted with queued turfs) flagged as its own follow-up.

Go-live is armed: `/datum/galaxy_threat_entry/choir` at lich-parity gates (120 min / 30% / ≥4 players); with two entries in the slot, each threat now lands in ~15% of rounds by design. Wiki page `wiki/content/the-choir.md` built; **not yet published** (user's call). Sound assets all reused stock, consolidated for **user audition** in the phase-4 report. Everything remains **uncommitted** on the branch pending the user's decision. Open: playtest (debug verbs cover spawn/beats/raid), sound audition, bespoke art follow-ups (mast, core, hoard items, intruder).

## Related

- [[modules/lich]] — the skeleton this reuses; its loot and boss doctrines are adopted wholesale
- [[modules/ship_combat]] — EW payloads are the Choir's hands; this build is their first PvE exercise
- [[modules/npc_ships]] — pirate hologram/negotiation stack supplies projection + voice barks
- [[modules/dynamic_events]] — the ambient framework the beats crowd out (last_dynamic_event stamping)
- [[plans/hoarfrost-matriarch]] — source of the locked telegraphed-spatial-demand boss principle

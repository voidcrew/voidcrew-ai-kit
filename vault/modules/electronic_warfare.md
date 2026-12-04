---
name: Electronic Warfare (Ship Hacking)
description: Fourth ship-combat discipline. A multitool-linked EW suite runs exploit cartridges against a locked enemy ship's subsystems (lights, doors, atmos, drive, weapons, shields), balanced by a signature/trace risk loop and a target-side purge.
type: feature
status: wip
category: combat-ships
related: [modules/ship_combat, modules/overmap, modules/npc_ships, modules/trade, modules/comms, core/defines-and-helpers]
last-touched: 2026-09-07
---

# Electronic Warfare (Ship Hacking)

> Buy an intrusion suite and some exploit chips, link it to the weapons console, hold a lock on an enemy ship, and start breaking their systems, while a rising "signature" meter threatens to trace you and their crew tries to purge you out.

This is a sub-system of [[modules/ship_combat]]. There is no top-level `voidcrew/modules/electronic_warfare/` folder; the code lives in `voidcrew/modules/ship_combat/electronic_warfare/`.

## Overview

Electronic warfare is a fourth ship-combat discipline beside missiles, lasers and interdiction. It reuses the existing weapons console and target-lock loop; there is **no new console**. A crew gets an **electronic warfare suite** (a machine), links it to the ship's weapons console, and loads physical **exploit cartridges** (`/obj/item/ew_exploit`). Each cartridge carries one payload and a limited number of charges. With a weapons lock held on an enemy ship in range, the operator executes a loaded exploit from the console. After a warmup the payload lands on the target ship for a fixed duration, then fully reverts.

The discipline is defined by its risk and counterplay loop more than by the raw effects:

- **Signature and trace (attacker risk).** Every execution adds signature to the suite. At `EW_SIGNATURE_MAX` (100) the target traces the connection: the suite locks out for `EW_TRACE_LOCKOUT` (3 minutes), signature resets, and the target crew is told exactly who was attacking them. Signature decays while idle (`EW_SIGNATURE_DECAY` per second), so spamming exploits is what gets you caught.
- **Intrusion warnings and purge (target counterplay).** A target-side component (`/datum/component/ship_ew_intrusion`) attaches on the first payload, escalates `ship_notify` warnings as payloads stack, and exposes a **Purge** action on the victim's own weapons console (no suite needed). Purging ends all active payloads early and hardens the ship for `EW_PURGE_HARDENED_TIME` (2 minutes), refusing new connections. NPC crews auto-purge after `EW_NPC_AUTOPURGE_TIME` (45 seconds), and hostile NPC hulls treat the intrusion as player aggression.

Zone gating matches the rest of ship combat: no execution if either ship is in the green (Neutral) zone, and the attacker's zone must allow weapons.

## How it works

Type layout under `voidcrew/modules/ship_combat/electronic_warfare/`:

- **`/obj/machinery/ship_combat/ew_suite`** (`ew_suite.dm`) — the machine. Circuit-board buildable, wrenchable and deconstructable (loaded chips drop out). RPED-upgradeable: capacitors cut signature cost, micro-lasers cut power draw, servos cut warmup. It auto-links to a free weapons console aboard the same ship two seconds after spawning; otherwise buffer it on a multitool and use the multitool on the console. Chips are inserted by hand and ejected from the console UI; chip bookkeeping rides the `Entered`/`Exited` contents boundary. `execute_payload()` runs the full validation chain (power, not traced, not already executing, chip loaded and not spent, console linked and target locked, range within `COMBAT_MISSILE_LOCK_RANGE`, zone rules, per-type cooldown, NPC compatibility, target not hardened, `payload.can_apply()`), then starts a warmup timer. The completion callback **revalidates everything** before creating the payload. Power loss or chip removal aborts a warmup. Signature and trace live here.
- **`/obj/item/ew_exploit`** (`ew_exploit.dm`) — the cartridge. Holds `payload_type` and `charges`/`max_charges`. `use_charge()` burns one; at zero it becomes a burned-out cartridge that refuses to run. Chip subtypes sit beside their payload.
- **`/datum/ew_payload`** (`ew_payload.dm`) — base class, **one instance per application**. `New(target, attacker, mode)` stores weakrefs, `LoadComponent`s the target's intrusion component and registers with it (which fires the warning and NPC reaction), calls `on_apply(mode)`, and schedules `expire()`. Subtypes override **only** `can_apply()` / `on_apply()` / `on_expire()`, never `New()`. A **prototype registry** (`get_ew_payload_prototype()`) caches a target-less instance per typepath so the UI and validation can read metadata and call `can_apply()` before an instance exists.
- **`/datum/component/ship_ew_intrusion`** (`ew_intrusion.dm`) — target-side tracker for the counterplay loop above. Deletes itself (deferred by timer) once no payloads are active and the hardened window has passed.
- **`ew_console.dm`** — integration into the weapons console with **no edits to the `console/` files**, using DM duplicate-override chaining. Adds `linked_ew_ref` and chains `examine`, `ui_data`, `ui_act` (`ew_execute`, `ew_cancel`, `ew_eject_chip`, `ew_purge_intrusion`) and `multitool_act` on `/obj/machinery/computer/camera_advanced/ship_combat`. **Include-order invariant:** `ew_console.dm` must be included *after* the `console/` files in `tgstation.dme` so its overrides are outermost and `..()` reaches the console's own bodies. The alphabetical `electronic_warfare\` block after `console\` satisfies this.
- **`ew_payloads_utility.dm`** (tiers 1–2) and **`ew_payloads_heavy.dm`** (tiers 3–4) — the 14 payloads, their chips, and the chained ship overrides they need.

### Movement, weapon and comms gating

Movement and fire payloads gate in the **ship's thrust and fire layer, not the helm UI**, so coasting ships and NPC hulls are affected too. All are chained overrides from the payload files (no `ship.dm` edits):

- `can_thrust()` — checked by the player burn loop, the autopilot and every NPC movement behavior; one gate (`ew_drive_locked_until`) locks the drive for all three.
- `change_heading()` / `burn_engines()` — chained on both the base ship and the NPC subtype (whose `burn_engines` does not call parent), so a hijacked throttle drives real momentum (`ew_forced_burn_until` / `ew_forced_burn_dir`). Any other heading, including braking and autopilot corrections, is swallowed while the throttle is hijacked.
- `can_fire()` on `laser_turret` and `missile_launcher` — both the player console and the NPC combat interface run it before every shot (`ew_fire_control_locked_until`).
- `get_contact_snapshot()` — appends `ew_phantom_contacts` for Ghost Contacts.
- `/datum/signal/subspace/vocal/voidcrew/broadcast()` — drops ship-scoped radio traffic whose network key is in `GLOB.ew_jammed_comms_nets` (Comms Blackout).

These ship vars and the jam list hold `world.time` deadlines, so a missed `on_expire()` self-heals when the deadline passes. Overlapping payloads only clear a deadline they imposed themselves. The tier-4 helm payloads also break autopilot: Runaway Burn calls `disengage_autopilot()` on apply, and Poltergeist calls `interrupt_autopilot()` on every shove.

### From a cyberdeck (unmerged, branch `feature/cyberdeck-hacks`, 2026-11-09, compiled only)

A Facilities or Blackbox cyberdeck runs a cartridge with no suite and no lock (`voidcrew/modules/quickhacks/deck_exploits.dm`, `/datum/machine_quickhack/exploit`; see [[modules/cyberware]]). The hacker stands aboard the target hull holding the cartridge and points the deck at one of that ship's APCs or consoles; the upload is the payload's own warm-up with a clear line, then `new payload_type(target_ship, the hacker's nearest crewed hull or null, mode)` as the suite does. It burns a charge, honours `works_on_npc`, `can_apply`, hardened firewalls and the Neutral Zone, keeps the payload's cooldown per deck, and leaves no signature. It works in the yellow zone, where a suite cannot fire. One edit in `ew_intrusion.dm`: an idle NPC hull only turns on the attacking ship if it is flying and within lock range, since a deck's attacker may be far away or absent.

## Payload roster

Launch balance values; none have been retuned in code since.

| Tier | id | Name | Effect | Dur | Sig | Charges |
|---|---|---|---|---|---|---|
| 1 | lights_out | Blackout | All lights off (flicker tell) | 45s | 10 | 5 |
| 1 | phantom_klaxons | Phantom Klaxons | Fire alarms and firelocks drop shipwide | 30s | 10 | 5 |
| 1 | door_seize | Bolt Override | Bolt all airlocks, or unbolt all (modes) | 30s | 15 | 5 |
| 2 | overvolt_doors | Overvolt | Electrify all airlocks | 30s | 20 | 4 |
| 2 | vent_purge | Vent Purge | All air alarms to panic siphon | 45s | 25 | 4 |
| 2 | comms_blackout | Comms Blackout | Jam internal radio net (Wideband still works) | 60s | 20 | 4 |
| 2 | sensor_ghosts | Ghost Contacts | Phantom contacts on the target's helm | 120s | 15 | 4 |
| 2 | system_scramble | Scrambler | Interdictor offline and cloak forced down, both blocked | 45s | 25 | 4 |
| 3 | drive_lockout | Drive Lockout | Engines cut, all thrust blocked | 25s | 35 | 3 |
| 3 | fire_control_freeze | Fire-Control Freeze | Launchers and turrets can't fire | 20s | 35 | 3 |
| 3 | shield_collapse | Shield Collapse | Shields forced down, reactivation blocked | 30s | 35 | 3 |
| 3 | breaker_trip | Breaker Trip | Every APC equipment and lighting channel off | 30s | 30 | 3 |
| 4 | runaway_burn | Runaway Burn | Throttle pinned at full burn on current heading | 15s | 45 | 2 |
| 4 | helm_poltergeist | Poltergeist | Course shoved to a random heading every 3s | 20s | 40 | 2 |

`comms_blackout` and `sensor_ghosts` are `works_on_npc = FALSE` (NPC crews do not use vocal radio or read the helm picture). Every payload produces a target-visible tell on apply (sparks, flicker, alarm, sound) and fully restores on expire (idempotent, ownership-checked, so a crew member who reverts something by hand keeps their setting).

## Acquisition

- **Black market (primary):** Vex at the Undertow Exchange (`shop_catalog_black_market.dm`). The suite board is on the "Ship Systems" shelf (3200 cr + 3 vouchers). The "Exploit Software" shelf carries tier 1 (500–700 cr), tier 2 (900–1400 cr) and tier 3 (1800–2600 cr, scarce: `stock_min 0`). The tier-4 chips (`runaway_burn`, `helm_poltergeist`) are voucher-only rotating stock (2–3 vouchers).
- **Research (limited):** `TECHWEB_NODE_SHIP_COMBAT_EW` ("Electronic Warfare Systems", in `ship_combat/research.dm`), prerequisite `TECHWEB_NODE_SHIP_COMBAT`, tier-4 cost. Unlocks the suite board and **only the three tier-1 chips** as designs. Everything above tier 1 is black-market only.

## Key files

- `voidcrew/modules/ship_combat/electronic_warfare/ew_suite.dm` — suite machine and circuit board
- `voidcrew/modules/ship_combat/electronic_warfare/ew_exploit.dm` — cartridge item
- `voidcrew/modules/ship_combat/electronic_warfare/ew_payload.dm` — payload base and prototype registry
- `voidcrew/modules/ship_combat/electronic_warfare/ew_intrusion.dm` — target-side intrusion component (purge, harden, NPC reaction)
- `voidcrew/modules/ship_combat/electronic_warfare/ew_console.dm` — weapons-console integration (chained overrides, no console edits)
- `voidcrew/modules/ship_combat/electronic_warfare/ew_payloads_utility.dm`, `ew_payloads_heavy.dm` — the 14 payloads, chips, and ship/comms gate overrides
- `voidcrew/modules/ship_combat/electronic_warfare/ew_admin.dm` — Debug-category admin verbs: Spawn EW Suite (loaded or board only), Spawn EW Cartridge, Apply EW Payload to Ship (skips lock and warmup), Clear EW Effects on Ship
- `voidcrew/_DEFINES/ship_combat.dm` — `EW_*` tuning defines and `COMSIG_SHIP_EW_*` signals
- `voidcrew/_DEFINES/techweb_nodes.dm` — `TECHWEB_NODE_SHIP_COMBAT_EW`
- `voidcrew/modules/ship_combat/research.dm` — EW node plus suite and tier-1 chip designs
- `voidcrew/modules/trade/shop_catalog_black_market.dm` — Vex's EW SKUs
- `tgui/packages/voidcrew_tgui/interfaces/ShipCombatConsole.tsx` — the console's **Exploits** tab (suite status, searchable and sortable cartridge list with tier filter) and **Defense** tab (active intrusions, Purge button, hardened timer). Intrusions also show in the alert strip and ops panel, and add to the red Defense badge.

## Related systems

- [[modules/ship_combat]] — the parent module: console, target lock, zone gating, the machines EW reuses.
- [[modules/npc_ships]] — the intrusion component drives NPC auto-purge and aggro through the `/datum/ai_controller/npc_ship` API; drive and fire gates also stop NPC movement and weapons.
- [[modules/trade]] — Vex's catalog, with trade vouchers as the tier-4 currency.
- [[modules/comms]] — Comms Blackout jams the ship-scoped network key from `get_comms_net()`; Wideband is left open on purpose.
- [[modules/overmap]] — helm contact snapshot, autopilot and the thrust layer the movement payloads hook.

## Status & known issues

- Status: `wip` — compiled and shipped to master in the 2026-09-07 merge. TODO: needs human input on whether EW has been playtested; the duration and signature numbers are still the first-pass values.
- **comms_blackout** jams only the ship-scoped internal net; Wideband hailing still works by design, so a jammed crew can still call for help.
- **runaway_burn / helm_poltergeist vs NPCs:** NPC AI moves by discrete `forceMove`, not momentum, so the hijacked burn adds drift on top of AI steering but does not fully suppress it. Both stay `works_on_npc = TRUE` since the shove is real. `drive_lockout` does fully stop NPCs.
- **shield_collapse** uses the damage-break path (`break_ship_shields(graceful = FALSE)`), so stored health resets to 0 and shields come back at half charge (`SHIP_SHIELD_RAISE_CHARGE_MULT`). A ship whose shields were already below half comes out ahead once it wears off.
- **Balance watch:** `sensor_ghosts` has the best signature-per-second in tier 2; `fire_control_freeze` is short versus its cooldown, but two suites could nearly chain it, since only the purge/harden loop caps stacking (no per-ship stack limit). `runaway_burn` is weak against a stationary target and dangerous against a ship already at speed.
- Last meaningful change: 2026-09-07

## Ideas / future work

- The Choir plan ([[plans/choir]]) proposes firing EW payloads from a non-ship site as PvE beats. That needs an attacker shim, since payloads type their attacker as an overmap ship.
- A per-ship stack limit if double-suite chaining proves oppressive.

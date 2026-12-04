---
name: Cyberware
description: Chrome sold by two ripperdocs, Splice at the Undertow and Ratchet at Quartermain — unique-ability implants across 4 tiers and in tiered lines, a body-wide neural capacity limit, an operating-cradle install flow, a half-price trade-in, and chrome salvage on death.
type: feature
status: alpha
category: economy-supply
related: [modules/trade, modules/surgery, modules/research, modules/player_outposts, Progression]
last-touched: 2026-11-09
---

# Cyberware

> Buy chrome from a back-alley ripperdoc (the red-zone black market, or a cheaper street doc at the yellow depot), lie in his operating cradle, and walk out changed. Cheap ware makes your job faster; the flagships make you a monster — but your nervous system only carries so much load, so you build, you don't collect.

## Overview

Cyberware is the body-upgrade track, alongside the MODsuit (armor/EVA) and gun tracks as a third progression spine. Every piece is an installed organ with a unique ability rather than a stat line: a mining drill fist, a data-spike that turns hostile ruin turrets, folding forearm blades with a lunge, a spinal "sandevistan" that gives you eight seconds where everyone else is furniture. Splice, who runs the Chop Shop parlor off the Undertow Exchange (the black market outpost), sells the whole roster priced up the voucher ladder. Ratchet, at the Back Bay off Quartermain Depot (the yellow-zone outpost), sells only the credit-priced street chrome, including the street models of the lines, and has his own Chrome Cradle.

The design pillar is scarcity of self, not only of money. A body has a fixed chrome capacity (20 neural load). Ware costs load and flagships cost most of the budget, so chrome forces a build (a chromed miner, a blade-dancer, a walking tank) rather than a checklist. Same-slot ware forms upgrade ladders, and installing the upgrade evicts the old piece, which either ripperdoc buys back if it was credit-priced.

Because this is a PvP server, strong effects are legible (afterimages, shimmer, sparks, audible pings, telegraphed lunges), and heavy chrome fears EMP, which is the counter the system is balanced around.

## How it works

### Chrome load and capacity (`cyberware_component.dm`)

Every cyberware organ carries a `/datum/component/cyberware` holding `chrome_load`, `tier` and any `capacity_bonus`. Load is never stored as a counter: `get_chrome_load(mob)` sums it live over `get_installed_capacity_items()`, so nothing desyncs when organs move by surgery, autosurgeon, admin action or deletion. The same budget is shared with non-chrome installs (`GLOB.installed_capacity_costs`): ordinary implants, robotic organs and bioware cost 1, mindshields and prosthetic limbs 0, and nanite programs their own `capacity_cost()`. Capacity is `CYBERWARE_BASE_CAPACITY` (20) plus the `capacity_bonus` of installed chrome. The bonus sources are the Governor line, all load 0 in the chest OS slot: Governor Patch +5, Governor Bypass +10, Governor Delete +15.

Over capacity, the brownout monitor sets `ORGAN_FAILING` on all installed chrome (abilities dark) until load drops. Removal is never blocked. Each ware's passive layer (`organ_traits` and the `chrome_passives_on/off` hooks) is gated on `ORGAN_FAILING` by `settle_passives()`, so a brownout, an EMP reboot or damage failure turns passives off too. The monitor listens to organ implant/remove signals on both the organ and the bearer, so it settles no matter which path changed the body.

EMP: each ware fails now and reboots after `CYBERWARE_EMP_DOWNTIME` (9 s) divided by severity.

### The install gate (`cyberware_base.dm`)

Three organ bases share one gate: `/obj/item/organ/cyberimp/cyberware` (generic ware), `/obj/item/organ/eyes/robotic/cyberware` (the optics ladder, on tg's eyes slot) and `/obj/item/organ/cyberimp/arm/toolkit/cyberware` (deployable arm weapons on tg's extend/retract toolkit). All three:

- Net the capacity check against whatever incumbent they would evict, so a same-slot upgrade fits even at 20/20.
- Refuse a body that lacks the limb the ware lives in (`cyberware_has_limb()`), through the Cradle, surgery and even a forced window. Before this a Cradle install into a body with no arm seated the chrome in nothing, ran a runtime in `bodypart_insert` and still counted its load.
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

- Worn chrome: visible ware renders on the body through tg's cyberimp aug-overlay pipeline, from `cyberware_worn.dmi`, at `CYBERWARE_WORN_LAYER` (27.5, `voidcrew/_DEFINES/cyberware.dm`): over the jumpsuit, under the ID, hands, gloves, shoes and suits. A stowed Mantis housing hides while its blade is deployed and comes back when the blade is stowed, knocked loose, EMP'd away or the housing is pulled. Internal ware (Atlas) and Ghostskin show nothing on purpose.
- Chrome Read (`cyberware_scan.dm`): every cyberware optic has a click-to-target scan (12 s cooldown, 7 tiles, line of sight). It reads signature count, neural load and, at itemized resolution (T2+ optics), each piece and whether it is offline. It reads all robotic organs; non-parlor ones show as `UNRATED`. `ORGAN_HIDDEN` chrome never resolves. `cyberware_scan_report()` is the data; `cyberware_scan_readout()` is the old text built on it.
- Chrome Read overlay (`cyberware_scan_overlay.dm`, `/datum/chrome_readout`): the reader sees it drawn over the subject. Brackets lock while a crimson outline pulses, then a panel with name, tier-coloured sockets, names and a load bar holds 6 s. Nothing goes to the reader's chat. The images are client images parented to the subject on the above-lighting plane, so walls, flashes and blindfolds hide them as they hide the subject. Street optics show static sockets and no names. Ghostskin (`TRAIT_CYBER_CAMO`) breaks the lock ("NO LOCK", pinned to the turf where it failed). Bystanders see an eye glint; the subject sees a red flinch plus the chat line naming the reader.
- Chrome wheel (`chrome_wheel.dm`, `chrome_wheel_hud.dm`, `chrome_wheel_keybindings.dm`): `/datum/component/chrome_wheel` puts every ability of the bearer's installed chrome on one wheel, on four rebindable keys: Chrome wheel (V, hold to open, point and release or click to pick), Use chrome (Shift+V, fires the pick on key down), Use OS chrome (Ctrl+V, fires the OS-slot ability whatever is picked) and Deploy arm chrome (Alt+V). A chip is the bearer's own `/datum/action`, fired through its `Trigger()`, so cooldowns, `ORGAN_FAILING` and targeting modes behave as they would on a button. Look (owner D21, 2026-11-08): an outline of the body inside a ring cut into one arc per region, art in `chrome_wheel.dmi` and `chrome_wheel_ring.dmi`. Each ware sits in a socket (`chrome_wheel_socket()`: eyes, head, OS, skin, left arm, right arm, legs; chest chrome rides the OS arc, hand chrome its arm's) on fixed positions (`GLOB.chrome_wheel_sockets`), so one socket's chrome never moves another's; a full arc starts a second row further out. `GLOB.chrome_wheel_reserved` holds the first OS position for the OS and the first three eyes positions for optics (their ability, Chrome Read and zoom). Pointing is by bearing from the centre, so a flick outward picks the first-row chip in that direction. A fixed readout names the chip (`chrome_wheel_name()`, overridable: the zoom says "Zoom", the deck "Cyberdeck") and the ware. Sub-options through `chrome_wheel_options()` still exist but are not drawn; deck hacks open on the target instead (owner D22).
- Chrome HUD button (`chrome_hud.dm`, `icons/chrome_hud.dmi`, owner D26): chrome abilities get no action button. `is_chrome_ability()` (an action whose target is an organ carrying `/datum/component/cyberware`, plus Arm chrome) makes `GiveAction()` and `ShowTo()` skip them, tg's ninja-dash way, so they stay granted (owner, keydown, check_flags, cooldown, click intercepts) but never join `mob.actions`. Code that looks for a chrome ability must use `get_chrome_wheel_actions(bearer)` or the organ's own `actions`, never `mob.actions` (the Mantis lunge lookup in `ware_military_arms.dm` was moved for this). One Chrome button (the wheel's `hud_button`) shows the pick (or the wheel with no pick), red with a countdown while it cools down or is offline, lit while it is out or armed, and opens the wheel on click. With no viewers (an NPC) it never redraws. Printable tg implants keep their buttons.
- Arm chrome (`chrome_wheel_arms.dm`, `/datum/action/chrome_arms`, owner D26): one ability that deploys every arm toolkit with something to hand out, or stows them all if any is out. It skips an arm that is offline, can't be used or whose hand is full, and never drops a held item. The wheel owns it (`sync_abilities()`), with a fixed chip at the top of the right arm's arc.
- Camo coverage (`cyberware_stealth.dm`): `cyberware_camo_hides(target, viewer)` is the one question, keyed on `TRAIT_CYBER_CAMO`. Ghostskin hides its bearer from basic mobs (the targeting strategy), simple_animal hostiles (`CanAttack()`), every `porta_turret` subtype including trader and player outpost turrets and a player the outpost has marked (owner D9), human NPCs from #509 (the human NPC strategy inherits the check: pirate crews and boarders, ruin NPCs, patrols, bounty criminals and their crews, the club's people), and the scripted picks that ask the helper directly: the mafia lair's `mafia_target_ok()`, lich thralls and the outpost experiment forms (the hook moved into the form's victim check in `outpost_prison_experiment_forms.dm`). It never hides from anything within 2 tiles (`CYBERWARE_CAMO_SPOT_RANGE`), from `GLOB.cyberware_camo_piercing_types` (megafauna, mining elites and the bosses and mini bosses that are still basic mobs) or from a human NPC of boss rank (`npc_rank >= HUMAN_NPC_RANK_BOSS`: faction pirate bosses, the NT patrol's director, bounty bosses, the kingpin, the club's don). The street Flickerskin never sets the trait, so it only fools eyes. The field drops on attacking (a Gorilla or Scrapper punch, a Mantis lunge and a Piledriver landing included), shooting, throwing, being hit or cuffed, an EMP, the weave going offline (a deck's Glitch, brownout, damage), and when the bearer lands a deck hack on a person or runs Arc Flash.
- Dead Channel (`cyberware_feedback.dm`): the pain editor hides the bearer's own damage readouts; this file chains the upstream self-examine and health readouts it cannot reach by signal.
- Animations, visual only. Batch 1 (`cyberware_anim.dm`, `cyberware_anim.dmi`, `cyberware_anim_large.dmi`): Mantis unfold/fold on self-deleting vis_contents holders; Ghostskin and Flickerskin "signal flicker" (owner D27): hard alpha steps with a pixel of jitter on the way up, the same steps backwards when the field runs out or is switched off, a sharper stutter and sparks when something knocks it down, nothing but plain alpha while it holds (moving still flashes it brighter); Cascade spine nodes boot neck-to-hips and die on the crash (timed overlay swaps) with a floor ring; EMP static, arcs, pieces going dark 0.2 s apart and a reboot blink. A backpack hides the spine nodes. Impacts (owner D28): Mantis-line blades and the Widowline override `animate_attack()` to play their own impact over the target (`cyberware_play_impact()`, upright, mirrored to the attacker's side) instead of tg's flying item; the Mantis lunge lands with it. The Scorch's impact is its slash, plus an ember burst on landed cuts; the Arc plays no impact at all: its landed hit is the blue-white wire lash (held 0.5 s), a small crackle along the wire, a small burst and sparks where it touched, and no lightning bolt (owner, 2026-11-08: "it should be a wire, not a giant lightning attack"). The Mantis, Shiv and Scorch item is the "Crescent" sprite. Batch 2 (`cyberware_anim2.dm`, `cyberware_anim2.dmi`, `cyberware_anim2_large.dmi`, `cyberware_anim_ping.dmi`, `chrome_cradle_rig.dmi`): Redline nodes flash and run red-hot with red eyes and a halo, a roar ring and a steaming crash slump; the Lazarus charge (magenta, arcs, a drop-shadow filter cleared when the windup ends either way) and jolt; Hopper and Piledriver leaps arc with a shadow while the body stays on its tile until it lands; deck packet trace, door glitch and Ping sweep with outlined marks; the Arc's wire lash and crackle; idle LED breathing and the brownout stutter (`/datum/component/chrome_brownout_show`); the Chrome Cradle's rig arms on the install beats. Every timing and number the chrome runs on is unchanged by them.
- Balance after the final pass: every credit-priced piece has a half-list trade-in at both ripperdocs (a test pins it); Glitch picks a piece weighted by load plus capacity bonus (load-free ink is never picked); hacks that hurt a person are refused for pacifists; Silence or Electrify at a trader outpost counts as an attack.
- Pacifists and the incapacitated (final pass, 2026-11-08): the Scrapper and Gorilla punches step aside for a pacifist so the ordinary punch refuses him, and the Mantis lunge and the Piledriver refuse one outright. The Hopper, Piledriver, Mantis lunge and Skyhook buttons carry `AB_CHECK_INCAPACITATED | AB_CHECK_IMMOBILE` (lunge and Skyhook also `AB_CHECK_HANDS_BLOCKED`), so a stunned, paralysed or bound body cannot leap or winch out of it. Open: a pacifist can still run a cyberdeck hack that hurts a person.
- Chrome salvage (`cyberware_salvage.dm`): chrome survives body-destroying deaths. `cyberware_eject_all()` runs before `spill_organs()` (gibbing) and `dust()`, and a severed limb being destroyed drops its chrome. Meat organs keep tg's rules.
- Registry uplink (`ware_registry.dm`): a T2 head implant that opens player outpost management from anywhere, for whoever currently holds management authority. Goes dark on EMP or brownout.
- Rigger socket: its remote helm uplink now also requires the bearer to be crew of that ship (`is_crew_member` / `check_crew_access` on the helm).

### Wares

Around 38 base ware types before the lines and phase 2 (not counting left-arm variants), grouped by tier and role in `ware_street.dm`, `ware_second_wind.dm`, `ware_arm_utility.dm`, `ware_pro_utility.dm`, `ware_pro_combat.dm`, `ware_military_arms.dm`, `ware_military_body.dm`, `ware_legend.dm` and `ware_registry.dm`, plus the line models below. The Meteor Piledriver is not sold by any shop; it is a guarded-mission prize (`mission_prize_pool()` gadgets for hunt, waves, stake and lair, `voidcrew/modules/overmap/code/modules/overmap/ship.dm`).

### Lines (`ware_line_*.dm`)

Six flagship wares come in lines of cheaper models (owner decisions 2026-11-07: Cyberpunk-style lines, damage variants are separate named items, no mod chips). Each model is a subtype of the flagship in the same slot, so installing one evicts the other. The parent's tuning lives in vars on the organ (or its action and status effect, copied from the organ on activation), and a model retunes by setting vars. Street (T2) models sell for credits at YELLOW permission from both ripperdocs; service (T3) models and the fire and shock variants sell for vouchers from Splice only.

| Line | Flagship | Street (T2, credits) | Service / variant (vouchers) | File |
|---|---|---|---|---|
| Reflex | Cascade lattice | Spliced reflex rig `/cascade/street` | Service reflex lattice `/cascade/milspec` (ADVANCED) | `ware_line_sandy.dm` |
| Rage | Redline core | Hothead core `/redline/street` (no stun immunity, no roar) | Vanguard core `/redline/milspec` (ADVANCED) | `ware_line_berserk.dm` |
| Camo | Ghostskin weave | Flickerskin weave `/ghostskin/street` (fools eyes, not mobs or Chrome Read) | none | `ware_line_camo.dm` |
| Blades | Mantis Blades | Shiv Blades pair `/mantis/street` (no lunge) | Scorch Blades pair `/mantis/scorch` (fire, ELITE) | `ware_line_mantis.dm` |
| Wire | Widowline | none | Widowline Arc `/monowire/live` (shock, robotic bonus, shorts turrets and consoles; ELITE) | `ware_line_widowline.dm` |
| Governor | Governor Delete | Governor Patch `/governor_delete/street` (+5) | Governor Bypass `/governor_delete/milspec` (+10, ADVANCED) | `ware_line_governor.dm` |

Loot: street models sit in uncommon tiers (armory: Patch, Hothead; syndicate: Flickerskin, reflex rig), service models in prime (armory: Bypass, Vanguard; syndicate: service lattice). The Shiv pair is a yellow plunder melee extra, the Scorch pair a red one, and the Arc a red syndicate melee extra beside the Widowline. Legend chrome stays shop-only.

### Phase 2 lines (2026-11-08)

Phase 2 (owner D6, D9-D12, D21, D22) added a model under or over most of the remaining chrome, the optics zoom, the cyberdeck line and six street passives. Same shape as phase 1: subtypes in the parent's slot that retune vars, SKUs and trade-ins defined beside the organs. Every credit model sells at both ripperdocs; voucher models at Splice only.

| Parent | Model (path) | Shelf | File |
|---|---|---|---|
| Hopper | Spring calves `/hopper/street` (3 tiles, 14 s) | 1,800 cr, YELLOW | `ware_line_models_a.dm` |
| Hopper | Vaulter pistons `/hopper/milspec` (5 tiles, 6 s, soft landings) | 3 vouchers, ADVANCED | `ware_line_models_a.dm` |
| Gorilla Arms | Brawler myomers pair `/gorilla_arms/street` (14 punch, 20 to structures, so airlocks shrug it off; no hurl, never pries doors) | 2,400 cr the pair, YELLOW | `ware_line_models_a.dm` |
| Fixer's Fingers | Tinker's fingers `/fixers/street` | 700 cr | `ware_line_models_a.dm` |
| Rockjaw | Deepcore drill fist `/rockjaw/deepcore` (drill 0.3) | 2,400 cr | `ware_line_models_a.dm` |
| Popup Ronin | Holdout housing `/ronin/holdout` (.38 revolver arm, hand-loaded) | 2,400 cr, YELLOW, the one gun arm on a shelf | `ware_line_models_a.dm` |
| Dermal Mesh | Hardweave plating `/dermal_mesh/hardweave` | 3,000 cr, YELLOW | `ware_models_b.dm` |
| Atlas frame | Strut frame `/atlas/street` (bones only, `TRAIT_CYBERWARE_UNBREAKABLE_BONES`) | 1,500 cr, YELLOW | `ware_models_b.dm` |
| Second Wind | Deep-lung bladder `/second_wind/deep` (6 minutes of air) | 1,800 cr | `ware_models_b.dm` |
| Coolant Loops | Heat-sink lining `/coolant/street` (heat, no burn cut); Frostline lining `/frostline` (cold twin) | 1,500 cr each | `ware_models_b.dm` |
| Slipwire | Twitchwire `/slipwire/street` (8%); Weaver shunt `/slipwire/milspec` (20%) | 1,800 cr YELLOW; 3 vouchers ADVANCED | `ware_models_b.dm` |
| Heartbeat Doppler | Thumper ear `/doppler/street` | 1,500 cr, YELLOW | `ware_models_b.dm` |

The seal slot now holds five choices (Second Wind, Deep-lung, Heat-sink, Frostline, Coolant Loops), still one slot, so an air bladder and a cold lining never share a body. The Second Wind lines name the bladder fitted, so a Deep-lung never calls itself a Second Wind.

### Optics zoom (`cyberware_zoom.dm`, `ware_line_zoom.dm`)

Every chrome optic zooms (owner D11 made it an action button; since D26 it is on the wheel and the Chrome button like every chrome ability). The toggle drives tg's scope component with the optic's `optics_zoom` as its range; cheap optics tax walking while zoomed (`zoom_walk_penalty`). Zoom is look-only: firing is refused (`COMSIG_MOB_TRYING_TO_FIRE_GUN`, autofire stops), and clicks on the zoomed view reach nothing except `COMSIG_CYBERWARE_ZOOM_CLICK`, which an armed cyberdeck takes (owner D10). The zoom drops on EMP, brownout, damage failure, the eyes coming out, blindness, a flash, stuns and any stat change. Optics by reach: Spyglass 400 cr and Assay optics (`/prospector/street`) 900 cr at 1, Nightshade 1, Prospector and Deadeye 1.5, Longsight 2,400 cr YELLOW at 2, Marksman link (`/deadeye/milspec`) 3 vouchers ADVANCED at 2, Lookout 3 vouchers ADVANCED at 2.5. Binoculars (4) stay the ceiling.

### Cyberdecks and the shared quickhacks (`ware_line_deck.dm`, `voidcrew/modules/quickhacks/`)

The Machine Communion boon's hacks moved to `voidcrew/modules/quickhacks/` (`quickhacks.dm`, `masshacks.dm`, `quickhack_kit.dm`); the boon (`antag_ruins/ascension_mech.dm`) keeps exactly its nine quickhacks and three room hacks through `/datum/quickhack_kit/communion`, with its own cooldowns and numbers. A `/datum/quickhack_kit` is one source's half: which hacks, reach, upload time, line-of-sight rule, and either a cooldown multiplier (the boon) or a buffer (a deck). Cut the Safeties and Wake the Machines are boon-only and a deck kit refuses them.

Decks sit in their own head slot (`ORGAN_SLOT_CYBERWARE_DECK`), so a hacker can still run an OS ware. Using the deck arms targeting; the next click (or a click through the zoom) checks reach on the bearer's own tile, then a radial opens on the target with only the hacks it would take (owner D22). Clicking yourself opens the room hacks.

**Everything below this line is the hacks build on branch `feature/cyberdeck-hacks` (2026-11-09): built on the polish branch, compiled, unit tests written but never run, not playtested, not merged.** The owner's answers and every departure from the proposals are in that worktree's `data/cyberdeck/DECISIONS.md`, with the abuse review and the fight simulation beside it.

| Deck | Tier | Load | Range | Upload | Buffer | Refill | Adds | Shelf |
|---|---|---|---|---|---|---|---|---|
| Junker `/deck` | T1 | 2 | 5 | 2 s | 3 | 15 s a point | Bolts, Cut the Lights, Trip the Alarm, Ping | 1,500 cr |
| Street `/deck/street` | T2 | 3 | 6 | 1.5 s | 4 | 15 s | Kill the Power, Reboot Turret, Short Out | 2,400 cr, YELLOW |
| Facilities `/deck/control` | T3 | 6 | 7 | 1 s | 7 | 10 s | Cutout, Electrify, Silence, Squeal, Backdoor, exploit cartridges | 4 vouchers, ADVANCED |
| Breacher `/deck/assault` | T3 | 6 | 7 | 1 s | 7 | 10 s | Overload, Feedback Surge, Glitch, Whiteout | 4 vouchers, ADVANCED |
| Blackbox `/deck/flagship` | T4 | 9 | 8 | 0.5 s | 12 | 10 s | both T3 sets, Crash, Subvert Turret, Arc Flash; its hacks jump | 7 vouchers, ELITE, Legend (shop only) |

How a hack goes out (`/datum/action/cooldown/cyberware/deck`): `Activate` -> `run_quickhack` -> `pick_quickhack` (radial) -> the hack's `pick_detail` -> `upload_quickhack` (trace, chirp, `do_after`) -> `hack_ready` -> `land_quickhack` (execute, logs, aggression, the rest) -> the kit's `spend` -> `hack_landed` (the jump). `npc_quickhack()` is the same path with no radial. An upload is lost at no cost to a step, losing sight, an EMP or a stun.

- **Buffer** (`quickhack_kit.dm`). A deck holds `buffer_size` points, a hack spends its `buffer_cost` (`QUICKHACK_COST_*` in `_DEFINES/cyberware.dm`) and a point returns every `buffer_refill`. It is worked out from the clock when read, so nothing ticks. The deck's chip on the chrome wheel and the Chrome button draw it as pips (`chrome_wheel_pips()`, `chrome_pip_row()`), and a slice the deck can't pay for is greyed.
- **Hack fields** (`/datum/machine_quickhack`): `hack_class` (`QUICKHACK_CLASS_QUIET / CONTROL / HURTS / ULTIMATE`), `hurts_people` (it is an attack on a person: pacifists refuse it, an EMP-shielded body eats it, it drops camo, it is a strike at a trader outpost), `fixed_upload`, `can_jump`, `line_only`; hooks `valid_for`, `execute(target, user, detail)`, `menu_name`, `pick_detail`, `own_upload`, `jump_note`, `jump_fits`.
- **Upload by class** (`hack_upload()`): quiet and control take the deck's time, hurts twice that (floor 1 s), ultimate four times (floor 2 s), and any attack on a person at least 1 s.
- **A deck's own version of a boon hack** is a `/deck` subtype beside its parent in `quickhacks.dm`: `bolts/deck` (shuts an open door first, with its safeties), `kill_power/deck` (tg's `energy_fail()` for 60 s; the APC then refuses another for 2 minutes, `QUICKHACK_LOCK_OUTAGE`), `feedback_surge/deck` (clothing and PDA cells add no shock, 12 burn a cell to 40, a 4 s knockdown from 24). A deck lists the subtype and never the parent; `find_quickhack()` matches subtypes.
- **Deck-only hacks.** `deck_hacks.dm`: Ping (room; APCs, alarms, turrets, powered doors, locked containers, mindless hostile robots), Reboot Turret, Glitch (aimed after a Chrome Read, `aimable_chrome()`), Trip the Alarm, Cut the Lights. `deck_hacks_people.dm`: Squeal (tg's bang with only the deafness), Whiteout (tg's flash as a picture), Crash (light-pulse reboot of all running chrome). `deck_hacks_machines.dm`: Subvert Turret (shares `cyberware_subvert_turret()` with the Icepick, `ware_pro_utility.dm`) and Short Out (`emp_act(EMP_LIGHT)` on a robot, bot, cyborg or mech; never a boss or a body over 250 max health). `deck_backdoor.dm`: Backdoor. `deck_exploits.dm`: Run Exploit, a ship exploit cartridge run from inside the target hull (see `ship_combat`).
- **Timed locks** (`quickhack_lock()` / `quickhack_locked()`, `GLOB.quickhack_locks`): one list, by target and key, read from the clock. A person hacked with a `hurts_people` hack rests 10 s from every deck (`QUICKHACK_LOCK_PERSON`; a mech rests the same way; a hack from the victim's own crew starts no rest). Also the APC outage rest, the lights cut, the ship alarm gap and the per-payload exploit cooldown.
- **Reach through walls** (`can_reach()`, `reaches_through()`): a machine a Facilities or Blackbox deck's Ping still marks (`ping_marks`), or a machine on the circuit of an APC the bearer has backdoored (`cyberdeck_backdoor_for()`). Only for hacks whose `needs_line()` is false: quiet and control hacks that are not `line_only`. Never a person. Refusals (`refuses()`: outpost property, prison wings, another crew's hull in the Neutral Zone) run before any reach rule.
- **Jumps** (`hack_landed()`, `jump_target()`, `jump_takes()`, `jump_quickhack()`): from a deck with `jumps` set (the Blackbox), a quiet or control hack with `can_jump` goes on once to the nearest other target within `CYBERDECK_JUMP_RANGE` that would take it, through the same landing code. Never the hacker's own crew, never a person without a clear line from the first target.
- **Trace-back** (`trace_back()`): a victim with a working deck gets a `cyberware_hud_mark()` on the hacker for the upload and 3 s after.
- **Ships.** A crewed ship's helm and engines refuse Overload (`strands_a_crew()`); nothing on another crew's hull answers in the Neutral Zone (`neutral_zone_hull()`); every machine hack on another crew's ship rings their intrusion alarm at most once per 20 s per ship (`cyberware_turret_intrusion_alarm()`, shared with the Icepick).
- **What stops a pulse stops a push.** `push_absorbed()` asks the victim `COMSIG_ATOM_PRE_EMP_ACT`; a body that answers `EMP_PROTECT_CONTENTS` eats any `hurts_people` quickhack, and the deck still pays.
- **The trace** (`cyberware_deck_trace.dm`, `icons/cyberdeck_trace.dmi`, `cyberdeck_backdoor.dmi`): `/datum/cyberdeck_trace`, one per upload, drawn in tile-long pieces on `ABOVE_GAME_PLANE` with emissive twins, from the back of the hacker's head (`cyberware_deck_origin()` in `cyberware_anim2.dm`) to the target, by class. The deck calls `cyberdeck_trace_start()` then `land()` or `lose()`; `cyberdeck_jump_line()` and `cyberdeck_backdoor_overlays()` are the other two entry points.
- **Enemy hackers** (`bounties/chrome/bounty_chrome_deck.dm`): bounty criminals can roll a real Street, Facilities or Breacher deck as a chrome piece and use it through `npc_quickhack()`: Cutout or Glitch on the hunter, else Bolts on a door behind them. See `bounties`.
- **Limits kept from before:** no deck grants access or opens an ID lock; outpost property and outpost prison doors refuse every hack; Overload refuses any machine on an outpost (owner D12); Arc Flash does not run on a trader outpost; a person hacked at a trader outpost counts as an attack there.
- **Not built, on purpose:** Cook Off, Wiretap, and the stealth-branch hacks (a decoy, a camera loop).
- **Tests** (compiled, never run): `voidcrew_cyberware_deck.dm` (boon kit, ladder, exact lists), `_buffer`, `_rules` (rest, trace-back, backdoor, jump, set-ups, own crew), `_new_hacks`, `_versions`, `_people`, `_machines`, `_exploits`, `_npc`, `_trace`. The hull rules (Neutral Zone, helm and engines, the alarm) have no test: they need a real ship and zone.

### Street passives (`ware_street_passives.dm`)

Six cheap pieces with no button, all on the failing-gated passive layer: Clotter node (heart aux, halves blood loss, 900 cr), Adrenal pump (heart aux, once every 4 minutes a bad run of stamina damage is cut and the bearer gets a short rush; it stands down during a Cascade or Redline crash so it never pays the legend ware's bill; 2,400 cr YELLOW), Medic's palms (hands, nitrile-glove speed, 600 cr), Cuffer's wrists (hands, faster cuffing, 500 cr), Subvocal mic (larynx, radio lines spoken at range 0, 600 cr) and Muffler ear (ears, flashbang bang protection, 700 cr).

### Phase 2 loot

Every phase 2 piece except the Blackbox deck rides the zone loot themes at the tier its price suggests: armory (Cuffer's wrists and Muffler ear common, Hardweave uncommon, Marksman link, Lookout and Facilities deck prime), expedition (Frostline, Spyglass and Assay optics common; Spring calves, Deepcore, Longsight and Junker deck uncommon; Vaulter pistons prime), industrial (Heat-sink, Tinker's fingers and Junker deck common, Strut frame uncommon, the Brawler pair a yellow melee extra), medical (Clotter node and Medic's palms common, Deep-lung uncommon), syndicate (Subvocal mic common; Twitchwire, Adrenal pump and Street deck uncommon; Weaver shunt and Breacher deck prime), research (Thumper ear and Longsight uncommon, Lookout prime), wardrobe (Spyglass common) and plunder (the Holdout housing a yellow gun extra). Each theme's `theme_skus` lists the matching SKUs.

### Admin test kit, soak and interaction matrix (final pass, 2026-11-08)

- `Chrome: Test Kit` (`voidcrew/modules/admin/chrome_test_kit.dm`, Debug category, R_ADMIN or R_DEBUG, logged like the other feature-testing verbs). Drops a Chrome Cradle beside the admin (an existing one in view is reused), 30 trade vouchers and a holochip of 20,000 cr, then offers Blade dancer, Hacker, Tank, Street kid, Everything (one of each ripperdoc piece plus the Piledriver, in a crate) and a chrome dummy (`/mob/living/carbon/human/npc/chrome_dummy`, a human NPC body that never moves or fights, carrying any of the builds, for Chrome Read, deck and Glitch; its chrome burns out to scrap like any NPC's). A build goes into the admin's body with special inserts or into a crate. A piece that would not fit the body's neural capacity, or whose limb is missing, goes into a crate beside the admin instead, and the chat report names it; Blade dancer and Tank are over capacity as listed (the Cascade and Redline cores share the OS slot with the Governors), so each leaves its last piece in the crate. The builds are the `GLOB.chrome_test_loadouts` list at the top of the file.
- The cradle returns no checkpoint type, so a ship checkpoint never rebuilds one the kit dropped on a hull.
- Soak: `/datum/unit_test/voidcrew_opt_in/cyberware_soak` (`voidcrew_cyberware_soak.dm`). Ten humans with random chrome for five minutes of game time: every ability pressed at real targets, body and single-piece EMPs, forced brownouts, cradle installs, removals and tune-ups, sell-backs, deaths and revivals, gibs and dustings, lost limbs, stuns, cuffs, pacifism, zoom, mech rides. A sweep every two seconds checks the ware's own bookkeeping; the survivors are then stripped, left alone and compared with a snapshot taken before they had chrome, and everything is deleted and checked for being collected. `voidcrew_opt_in` tests are left out of a general run (`_voidcrew_test_selection.dm`) and run only when `test_only` names them. The first five-minute run found no runtimes.
- Interaction matrix: `voidcrew_cyberware_matrix.dm` walks the whole roster against EMP, brownout, death and revival, gib and dust, a missing limb, removal, pacifism, stun and mech, camo and a ship save. A new ware is covered by adding it.

### Selling chrome back

Both ripperdocs run an intake ledger (`/datum/shop_buyback/ripperdoc`; Ratchet's entries are `/street_doc` subtypes with his own wording). They buy only credit-priced chrome: the street rungs, the line street models and every credit-priced phase 2 piece (models, optics, the Junker and Street decks, the passives, the Deepcore at 1,200), at half list, credits only. Voucher chrome is never bought back and has no ledger entry. Ledgers whose piece has a pricier subtype are exact-type (`match_subtypes = FALSE`): the Second Wind and Dermal Mesh entries no longer take a Deep-lung or a Hardweave at the cheaper rate.

Owner decision 2026-11-07: shop goods carry `TRAIT_TRADER_GOODS` and every ledger and export refuses them, except the ripperdoc trade-in. `/datum/shop_buyback/ripperdoc` sets `buys_shop_stock`, and `takes_shop_stock()` (`voidcrew/modules/trade/shop_buyback.dm`) honours it only for credit-only entries. So a piece bought from a ripperdoc, installed and pulled again sells back there and nowhere else. It can't be farmed: each entry pays at most half the lowest shelf price of the piece, and a special takes at most 30% off. The cased Shiv pair sells at 2,400 and buys back at 600 per housing. `voidcrew_ripperdoc_resale` pins all of it.

No ledger reaches into the seller's body: `find_offered_items()` skips anything inside an installed organ or attached limb (`shop_buyback_inside_body()`). Before that, a ledger could match and delete chrome still installed in the seller.

## Key files

- `voidcrew/_DEFINES/cyberware.dm` — capacity, slot strings, tiers, accent colours, timings
- `voidcrew/modules/cyberware/cyberware_component.dm` — load, capacity, brownout, EMP component and helpers
- `voidcrew/modules/cyberware/cyberware_base.dm` — the three organ bases, install gate, action bridge, boot splash
- `voidcrew/modules/cyberware/chrome_cradle.dm` — the cradle machine, consent guard, install/remove/tune-up
- `voidcrew/modules/cyberware/cradle_ui.dm` — cradle UI grouping, price index, UI art asset
- `voidcrew/modules/cyberware/cyberware_scan.dm` — Chrome Read action and `cyberware_scan_report()`
- `voidcrew/modules/cyberware/cyberware_scan_overlay.dm` — the Chrome Read overlay (`/datum/chrome_readout`), with `icons/chrome_read.dmi` and `icons/chrome_read_bar.dmi`
- `voidcrew/modules/cyberware/chrome_wheel.dm`, `chrome_wheel_hud.dm`, `chrome_wheel_keybindings.dm` — the chrome wheel
- `voidcrew/modules/cyberware/chrome_hud.dm`, `chrome_wheel_arms.dm` — the one Chrome HUD button (chrome abilities hidden from `mob.actions`) and Arm chrome
- `voidcrew/modules/cyberware/cyberware_anim.dm`, `cyberware_anim2.dm` — the animations (batch 1 and impacts, batch 2)
- `voidcrew/modules/cyberware/cyberware_stealth.dm` — NPC targeting override for Ghostskin
- `voidcrew/modules/cyberware/cyberware_feedback.dm` — Dead Channel's upstream readout hooks
- `voidcrew/modules/cyberware/cyberware_salvage.dm` — chrome drops on gib, dust and limb destruction
- `voidcrew/modules/cyberware/ware_*.dm` — the wares
- `voidcrew/modules/cyberware/ripperdoc_catalog.dm` — Splice's `/datum/outpost_shop/vendor/ripperdoc`, SKUs, buyback ledger (the `buys_shop_stock` base), trader lines, `/datum/outfit/ripperdoc_splice`
- `voidcrew/modules/cyberware/street_doc_catalog.dm` — Ratchet's `/datum/outpost_shop/vendor/street_doc` (lists Splice's own SKU types, so prices never drift), his ledger subtypes, outfit and NPC `/mob/living/basic/outpost_trader/ripperdoc/street_doc`
- `voidcrew/modules/cyberware/ware_line_*.dm` — the line models and their SKUs and ledger entries (phase 2: `ware_line_models_a.dm`, `ware_line_zoom.dm`, `ware_line_deck.dm`)
- `voidcrew/modules/cyberware/ware_models_b.dm`, `ware_street_passives.dm` — phase 2 seal, frame and nerve models, and the six street passives
- `voidcrew/modules/cyberware/cyberware_zoom.dm` — the optics zoom (scope component, fire block, zoom click seam)
- `voidcrew/modules/quickhacks/` — the shared quickhacks, room hacks and `/datum/quickhack_kit` (the boon and the decks both use them)
- `voidcrew/modules/cyberware/cyberware_deck_trace.dm` — the cyberdeck's upload trace by class, the jump line and the backdoored APC look (hacks build, unmerged)
- `voidcrew/modules/cyberware/parlor_fixtures.dm` — `/obj/machinery/chrome_sign` neon board (64x32; map it on the left tile of a two-tile blank wall)
- `voidcrew/modules/cyberware/icons/` — ware, worn, in-hand, weapon and sign sprites, plus `chrome_cradle_plate.png` for the cradle UI
- `voidcrew/_maps/map_files/outposts/trader_outpost_black_market.dmm` — the Chop Shop parlor at the Undertow
- `voidcrew/_maps/map_files/outposts/trader_outpost_outfitter.dmm` — the Back Bay at Quartermain, with its own Chrome Cradle
- `tgui/packages/voidcrew_tgui/interfaces/ChromeCradle.tsx` — the cradle UI
- `voidcrew/modules/unit_tests/voidcrew_cyberware.dm` — capacity, brownout, arm slots, scan and scan overlay, second wind, cradle console and prices, the street doc, gecko, ink, surgical reach, salvage, EMP, every line, and the ripperdoc resale tests
- `voidcrew/modules/unit_tests/voidcrew_cyberware_mantis.dm` — the Shiv and Scorch blade tests
- `voidcrew/modules/admin/chrome_test_kit.dm` — the admin `Chrome: Test Kit` verb and its builds
- `voidcrew/modules/unit_tests/voidcrew_cyberware_{kit,matrix,soak}.dm` — the kit tests, the roster-wide interaction matrix, and the opt-in soak
- `voidcrew/modules/unit_tests/voidcrew_chrome_wheel.dm` — chrome wheel layout and firing, the Chrome button (`voidcrew_chrome_hud`) and Arm chrome (`voidcrew_chrome_arms`)
- `voidcrew/modules/unit_tests/voidcrew_cyberware_anim.dm`, `voidcrew_cyberware_anim2.dm` — the animation tests
- `voidcrew/modules/unit_tests/voidcrew_cyberware_npcs.dm` — chrome on human NPCs and the gore layer: burn-out to scrap at death, gib, dust and a lost limb, the scrap never reinstalled or bought, Chrome Read and Glitch on NPCs, Atlas and Strut against bursts and fractures, Hardweave in the crit armour gate, Lazarus against a burst head, blades cutting as slashes
- `voidcrew/modules/unit_tests/voidcrew_cyberware_{camo,deck,models_a,models_b,passives,zoom}.dm` — phase 2 tests, one file per part

## Related systems

- [[modules/trade]] — Splice and Ratchet are vendor stalls built on the outpost shop and trader-NPC pattern; the ripperdoc ledger is the one buyer that takes shop goods.
- [[modules/missions]] — the Meteor Piledriver is a guarded-mission prize.
- [[modules/bounties]] — on the unmerged `feature/bounty-chrome-hn`, bounty criminals, companions and the cyberpsycho mini-boss carry these real implants and fire them through `Trigger()` after a tell of at least 0.8 s. That branch also touches this module: `cyberware_is_ally()` (`ware_pro_combat.dm`) treats a criminal's own gang as allies (`bounty_ai_same_gang()`), the Slipwire dodge line from a bearer with no client shows at most every 1.5 s, the Lazarus windup shows red lightning (`ware_lazarus_lightning.dm`, `/datum/status_effect/cyberware_lazarus_charge`, `cyberware_lazarus_burst()`, a picture only), and Chrome Read sends `COMSIG_CARBON_CHROME_READ` on the subject (`cyberware_scan.dm`).
- [[modules/surgery]] — ware installs through organ-manipulation surgery; universal self-surgery is why the capacity gate lives on the organ, not the machine.
- [[modules/research]] — tg cyberimps are printable fleet-wide, so wares with a free printable rival are built to visibly outclass it.
- [[modules/player_outposts]] — the Registry uplink opens outpost management remotely.
- [[Progression]] — cyberware is the body upgrade spine next to MODsuits and guns.

## Status & known issues

- Status: alpha. TODO: needs human input on how much live playtesting it has had since landing in #123.
- [ ] Balance (loads, prices, ability tuning) is first-draft against the design ladder.
- [ ] EMP is thin in PvE outside ion storms and the EMP grenade. A raid boarder carrying EMP grenades is the planned counterweight (lives in the boarding-raid code, not here).
- [ ] Line models (2026-11-07), the chrome wheel and the Chrome Read overlay (2026-11-08), and all of phase 2 (2026-11-08: the new models, zoom, decks, passives, camo coverage, the draft C wheel) are compile- and unit-tested only, not playtested. Numbers are first draft.
- [ ] Final pass (2026-11-08): a five-minute soak of ten chromed bodies found no runtimes, and the roster-wide matrix found and fixed eight things (installs into a missing limb, arm housings listening to old bearers, pacifists, camo on punches and lunges, leaps while stunned, Gecko through an EMP, the Angler's barb at its own bearer, the cradle on a ship). Compile- and test-world only, not played.
- [ ] Camo gaps left on purpose: the Vestige Oracle's word frenzy, the prison guards, changelings and horrors are not hooked (bosses and scripted fights), and boss-rank human NPCs such as the kingpin see through camo anyway; ship weapons target ships, not people.
- [x] Decks refuse a player outpost prison wing entirely: its doors, APC, lights and turrets, and every room hack (Ping and Arc Flash) run inside it (lead decision 2026-11-08).
- [ ] The cyberdeck hacks build (`feature/cyberdeck-hacks`, 2026-11-09: buffer, uploads by class, eight new hacks, set-ups, jumps, Backdoor, exploit cartridges from a deck, enemy hackers, the new trace) is compiled only: no unit test was run and nothing was played. Not merged into the cyberware PR.
- [ ] On that branch the Street deck is Junker plus a timed Kill the Power, Reboot Turret and Short Out at 2,400 cr; check its price in the balance pass.
- [ ] Weak sprites flagged for the looks pass: the Holdout housing organ icon, the Subvocal mic and the Muffler ear.
- [ ] Inherited from the flagships: ability cooldowns reset when a piece is swapped out and back in at a cradle (the action is rebuilt on insert); removing a Cascade mid-crash ends the slow early.
- [ ] Energy blades (Mantis, Scorch) carry `heat = 3500`, so they can light plasma on the wielder's turf. Left as tg behaviour.
- Last meaningful change: 2026-11-09 (the cyberdeck hacks build on `feature/cyberdeck-hacks`, see the cyberdeck section; before that, the same day, cyberdeck polish on `feature/cyberdeck-polish`: hacks offered only where they work, EMP shielding stops person hacks, hull rules for Overload and trader outposts, zoomed room hacks, the trace leaves from the head); before that 2026-11-08 (PR #508 rebased onto #509: camo covers human NPCs with boss-rank piercing, the chrome dummy is an NPC body, NPC and gore tests; batch-2 animations, Ghostskin flicker, Crescent blades and impacts; one Chrome HUD button and Arm chrome); before that 2026-11-08 (phase 2 integrated on `feature/cyberware-phase2`: new models, optics zoom, cyberdecks and the shared quickhacks, street passives, camo coverage, draft C chrome wheel); before that 2026-11-08 (chrome wheel, Chrome Read overlay, new Mantis and Gorilla sprites, worn chrome over the jumpsuit; PR #508); before that 2026-11-07 (cyberware lines, Ratchet's Back Bay, ripperdoc trade-in of bought chrome); before that 2026-09-16 (Rigger helm uplink limited to the ship's crew)

## Ideas / future work

- Raid ion-breacher boarder as the PvE EMP counter (see above).
- Final pass done 2026-11-08 (owner D19): review fixes and balance changes are on `feature/cyberware-phase2`; open owner calls are slow overall pacing (no ELITE piece by 6 h unless a crew pools vouchers) and the OS slot's long game (Governor Delete beats the Cascade for gun builds past ~4 h). Batch-2 animations were built (owner D24) and are in PR #508.

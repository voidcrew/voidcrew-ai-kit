---
name: Bounty hunting
description: Wanted criminals on the mission board, hunted on real human bodies - live catches are handed in through Processing at a trader outpost's lockup, dead targets and trophies settle on the ship's mission pad, and cuffs, crit, stamina and revival are tg's
type: module
related: [human_npcs, hyperviolence, missions, trade_prison, outpost_police, cyberware]
last-touched: 2026-11-14
---

# Bounty hunting

> Crews take wanted criminals off the mission board, find them on planets, ruins, pirate ships and trader outposts, walk live catches into a trader outpost's lockup for full pay, or turn corpses, evidence tags and kill-only trophies in on their ship's mission pad; live catches go on to serve time in the outpost lockups.

## Overview

`voidcrew/modules/bounties/` (about 23k lines). The board posts public bounties (Wanted, Most Wanted) and private Petty offers per ship; the kingpin and kill-only lairs (the mafia club, the lich) are special postings. The criminal is spawned when its site loads, near the players' route; the board's sighting beacon moves near it every two minutes. Player-facing rules are on the wiki page `wiki/content/bounty-hunting.md`.

Phase D of the human NPC migration (branch `hn/d-criminals`, 2026-11-08) moved every bounty person onto `/mob/living/carbon/human/npc` (see [[modules/human_npcs]]), and `feature/outpost-prison` (2026-11-14, see [[modules/trade_prison]]) split turn-ins between trader lockups and ship mission pads. Owner rulings that shape it: no gameplay shortcuts (D5); live catches are handed in only at a trader outpost's lockup Processing room (cuffed or stunned 100%, in crit 60%) while ship mission pads take only dead bodies, evidence tags (25%) and kill-only trophies (no worst-state ratchet; a bounty pays once); gear is locked to NPC bodies (D3); dodges come from real cyberware (OC-6 ruling); NPC chrome burns out at death.

## How it works

### Who is who

- `/mob/living/carbon/human/npc/bounty_criminal` and `/meek`, `/normal`, `/decoy` (trader-outpost look-alikes), `/boss/<juggernaut|pyromaniac|demolitionist|ghost|heavy>`, `/kingpin`. Shared vars in `bounty_types.dm` (`record`, `posting_ref`, `hidden`, `companions`, `blended`, `grudge`, `site_bounds`).
- `/mob/living/carbon/human/npc/bounty_companion` (0-2 per normal criminal; mini-bosses call more in per extra hunter).
- `/mob/living/carbon/human/npc/bounty_kingpin_goon`.
- The mafia club's people (see `bounty_lair_mafia.dm`). The don's mech `/mob/living/basic/bounty_lair_boss/mafia_mech` stays a basic mob (OC-5): its posse health, repair and EMP lock-up are machine behaviour.

### The body (`bounty_criminal.dm`, `bounty_restraints.dm`, `bounty_outfits.dm`)

- Spawned by `spawn_bounty_criminal(record, where, posting)`: `spawn_human_npc(immediate = TRUE)` with `look = record` (the base applies the record's face and features), then `body_setup()` (name, site, `TRAIT_MISSION_FIELD_MOB`, toughness).
- Dressed through `/datum/human_npc_outfit_table/bounty`, which calls `bounty_build_outfit(zone)` on the NPC; every bounty family overrides it. The record is set from the spawn order before dressing (an `Initialize` override), so outfits read tier, style and kit. `bounty_add_tier_armour()`: Wanted an armour vest, Most Wanted vest and helmet. Weapons are carried and drawn, with real spare ammunition.
- Toughness: `body_toughness()` sets `npc_damage_taken` by tier (petty and meek 1.0, Wanted 0.9, Most Wanted 0.8); bosses and the kingpin set their own (0.6) with `body_tier_toughness = FALSE`. Never maxHealth.
- `capture_state()` reads tg: dead, then in crit (`TRAIT_CRITICAL_CONDITION`, even cuffed), then restrained (`TRAIT_RESTRAINED`), then stunned (stamcrit, knockdown, stun, paralysis including `*surrender`, unconscious, asleep), else free. `body_state_changed()` only binds the reputation work zone.
- `npc_target_stat = HUMAN_NPC_SPARES_DOWNED`, `npc_corpse_lifetime = 0` (the posting owns the body). `hv_can_execute()` is FALSE without a client (OC-9 deliberate boss executions are not built).
- `npc_bark()` speaks `bounty_say()` (`strings/bounty_criminals.json`), so the base reactions use the criminal lines; plead falls back to the downed lines; the cuffed line is forced (BUG-1). `npc_on_downed()` adds "collapses." and `COMSIG_BOUNTY_CRIMINAL_DOWNED`; `npc_on_recovered()` adds "gets back up." and `COMSIG_BOUNTY_CRIMINAL_RECOVERED`.
- Cuffs are tg's. `COMSIG_CARBON_CUFF_ATTEMPTED` -> `COMSIG_BOUNTY_CUFF_REACHED` (a handler returning `COMPONENT_BOUNTY_CUFF_HANDLED` takes over; the trader-outpost blend does) -> `body_on_cuff_attempt(user)`: while it can still move it grudges the cuffer and, `BOUNTY_CUFF_REACTION_DELAY` into tg's 4 s do_after, steps away (breaking it) and calls `on_confronted()`. `COMSIG_BOUNTY_CRIMINAL_RESTRAINED`/`_UNRESTRAINED` come from `TRAIT_RESTRAINED`; unrestrained carries null when it worked the cuffs off itself.
- Kept anti-abuse: no teleports (also on the outermost container or carrier holding it, `body_set_holder()`), no polymorph or type change, no fulton; the bluespace body bag won't fold with a conscious live criminal (`bounty_blocks_bag_fold`, PL-20); transporters won't take anything holding a living one.
- Leash: `leash_ok()`/`body_move_allowed()` (site rectangle minus ships, hangars, player outposts and dock strips). No `Move()` override: the AI movement (`/datum/ai_movement/jps/bounty`) and any hand-made AI step check it; the body can always be dragged, carried or shoved.
- Proof: the corpse is the proof; a body destroyed with its posting open (gib, dust, chasm) leaves `/obj/item/bounty_proof` via `bounty_drop_proof()`. Removals on purpose carry `TRAIT_BOUNTY_REMOVED`.

### Shared AI pieces for human pawns (`bounty_ai_human.dm`)

- `/datum/ai_planning_subtree/bounty_escape_captivity`: tg's escape_captivity without resisting a chair it sat on or a locker it hid in.
- `/datum/ai_planning_subtree/bounty_treat_self` (N6): hurt and unthreatened, it uses a medipen (`human_npc_treat_self`) or a medical stack on its worst limb (`/datum/ai_behavior/bounty_apply_medical`).
- `bounty_ai_use_injector(controller, pen)`: stimulants and stimpacks as real reagents.

### Pay, lockup hand-ins and the ship pad (`bounty_turn_in.dm`, `bounty_posting.dm`, `trade_prison/outpost_prison_claim.dm`)

- `board_share_for(state)` (one argument) = `bounty_state_share(state)`; kingpin (alive 100 including crit, dead 80) and kill-only (dead or nothing) override it.
- **Live catches at a trader lockup** (`try_start_processing_claim()`, `processing_claim_tick()`, `/datum/criminal_bounty/proc/lockup_claim()` in `voidcrew/modules/trade_prison/outpost_prison_claim.dm`, see [[modules/trade_prison]]). Pulling or fireman-carrying (`claim_held_catch()`) a restrained, stunned or crit criminal with an open posting to `processing/outer` (or clicking the front-desk warden) while the lockup warden is up at `desk_turf` opens `outer` (with `inner` shut) for only the hunter and catch. Once every player steps back out and `outer` shuts, `lockup_claim()` reads `capture_state()` once, refuses dead/free/kill-only/private-to-other-ship/bound-kingpin (`lockup_bound_refusal()`), closes the posting before anything can sleep, pays credits to `resolve_lockup_claim_ship()` (offered crew hull first on private offers, else berthed crew hull at that outpost, else first crew hull, else a holochip on `claim_turf`), drops vouchers, any `CAPTURED` poster and crew items (`bounty_return_crew_items()`) on `claim_turf`, adds the record to `GLOB.bounty_prisoner_pool` with `preferred_prison = WEAKREF(prison)` and `hurt_fraction`, deletes the criminal inside shut Processing, and speaks the warden's line.
- **Dead targets, proof tags and trophies on the ship pad** (`turn_in()`, `board_target_refusal()`, `board_pad_preview()`, `board_claim()` in `bounty_turn_in.dm`). On non-kill-only postings, the ship mission pad refuses any living criminal with `"Alive. The lockup takes those."` (matching `bounty_pad_line()` and the Mission Board tooltip). Corpses (`BOUNTY_STATE_DEAD`), `/obj/item/bounty_proof` tags and `/datum/criminal_bounty/kill_only` trophies continue to settle on the ship pad through `board_claim()`, which closes the posting first, leaves non-gear and crew items on the pad, and records `bounty_claimed_dead` (`outpost_prison_metrics.dm`).
- A site unloading with the criminal alive deletes it and respawns it unhurt on the next load; one that was dead comes back as proof (`board_worst_state` now only records DEAD).

### Meek and normal criminals, companions (`bounty_ai.dm`, `bounty_ai_meek.dm`, `bounty_ai_normal.dm`, `bounty_styles.dm`, `bounty_activities.dm`, `bounty_companions.dm`)

- Controllers (`/datum/ai_controller/basic_controller/bounty` and its criminal, meek, normal, decoy and companion subtypes) run on human pawns: `human_npc_ai_able_to_run()`, `human_npc_ai_stat_changed()`; every planning list starts `human_npc_soft_crit`, `bounty_escape_captivity`, `human_npc_walk_out`. Targeting is `/datum/targeting_strategy/basic/bounty` (grudges, `may_attack()`, the aggro range, packed regions). Movement `/datum/ai_movement/jps/bounty` checks `body_move_allowed()` on every step; hand-made steps go through `bounty_ai_step()`.
- Styles (`bounty_styles.dm`, `GLOB.bounty_styles`): each is a real carried item drawn when a fight starts (`bounty_arm`): brawler fists and real shoves; knife (combat knife for Wanted+); bat (in hand: it has no slot); Stechkin APS in a shoulder holster with a spare magazine (on the port branch below: single shots by its own selector, in strings); a pump shotgun on the back with buckshot on a bandolier (Wanted+: `/obj/item/gun/ballistic/shotgun/automatic/combat/bounty`, loaded with buckshot); beer bottles in a satchel thrown through tg's throw; the meek holdout Makarov in a pocket. Shots are clicks through `ai_interact()`, reloads the player's (shotguns shell by shell, `human_npc_reload/bounty_tube`). Wind-ups keep their sounds and lines; damage during one fumbles it. `bounty_ai_line_blocked()` holds a shot with its own side, faction or a bystander in the line.
- Outfits: `bounty_fighter_outfit()` = plain clothes by zone, tier armour, the style's kit and spares, a bruise pack (normal, companion) or a stimpack (meek).
- Surrender (CR-10): `/datum/human_npc_surrender/bounty` (40% health, 60% minus 20 per standing companion, 25% retries every 5 s, 2 hunters in view); tg `*surrender`; companions lose heart on `COMSIG_HUMAN_NPC_SURRENDERED`. `ai_surrender()` wraps `npc_surrender()`.
- Meek (CR-14): Slipwire chrome for the dodge, a stimpack injected on a fresh bolt, `winded` at real stamina loss of 40; hiding in a real closet, as a potted plant (it holds a real kirbyplant and tg's tactical component disguises it) or in the dark (its own alpha); cornered, a Makarov volley of real trigger pulls.
- Companions (CR-11): toughness 1.0; after a real stamcrit, near hunters, they give up or run. `bounty_spawn_companion(leader, where, on_spawned, immediate)` queues one; `ai_join()` adds it to the criminal's and the posting's lists.
- Activities: sitting is a real buckle, crouching `set_resting()`, bar drinks are a real glass sipped through its own `attack()` (they get tipsy, then nurse it).

### Trader-outpost fugitives and decoys (`bounty_outpost.dm`)

- Decoys (`/decoy`) are built by `bounty_outpost_spawn_decoy()` through the human NPC queue with the decoy record's face and the patron outfit, then `outpost_become()` and the core's `body_match()`. A fugitive changes into the same patron clothes (`outpost_wear_patron_clothes()`; its tier armour comes off, so at an outpost it is only as tough as its `npc_damage_taken`).
- No shot passes through anyone and nobody refuses a pull. The blend answers `COMSIG_BOUNTY_CUFF_REACHED`: reaching for a decoy's wrists is an outpost strike and raises the alert; for the blended fugitive it ends the act and the core's reaction runs.
- Leaving (two alerts, a posting closing) is `npc_walk_out()` to the nearest lift alcove: no godmode, catchable on the way; the bounty relists only when the fugitive actually leaves (`outpost_fugitive_left`).

### Mini-bosses (`bounty_boss.dm`, `bounty_boss_kits.dm`)

- Rank BOSS, `npc_damage_taken` 0.6, real kit armour (riot, SWAT, firefighter suit and helmet, hard hat and hazard vest, chaplain hoodie). Never surrender. Two ephedrine stimpacks (`BOUNTY_BOSS_STIMULANT`): one at the start of a fight, one for the second wind (on the port branch below, `boss_supplies()` packs them and combat sense takes them when it tires); "worn out" (stamina loss over 60 or health under 40%) is an AI read with the line, the balloon to hunters, the `<kit>_exhausted` bark and a short fall-back.
- Posse (OC-8): each hunter beyond the first brings one companion (up to 3), one every 6 s, spawned 5-14 tiles away out of every client's sight. No health scaling.
- Attacks on players go through tg (CB-8..CB-11): fire is `adjust_fire_stacks()` + `ignite_mob()` (the floor patch still makes no gas); blasts are `EX_ACT(victim, EXPLODE_LIGHT)` per person in the ring (the scripted explosive breaches nothing); the Ghost's dash ends in a real combat-knife attack; the Heavy fires a real L6 in telegraphed bursts and changes the box the player's way (`bounty_heavy_reload`). `boss_effect_hits()` never checks the victim's stat; only target choice spares the downed.
- The Juggernaut is big through tg gigantism; hitting a wall gives it real brute, stamina, Paralyze and Knockdown. The Ghost has Slipwire and Cascade chrome and fires the Cascade Surge at the start of a dash. The Heavy throws real barrier grenades (`/obj/item/grenade/barrier/bounty_boss`).

### The kingpin and his goons (`bounty_kingpin.dm`)

- `/bounty_criminal/kingpin`: rank BOSS, 0.6, armoured trenchcoat, a .357 revolver in a detective holster with speedloaders. `/bounty_kingpin_goon` (`/pistol`, `/smg`, `/shotgun`): armour vests, Stechkin, Uzi or a buckshot combat shotgun with real spares. Both controllers are `/datum/ai_controller/basic_controller/human_npc` subtypes; `/datum/bounty_kingpin_crew` still drives the fight, but every shot is a real pull and every reload a real reload. Their own `line_blocked()` holds a shot with anyone but a hunter in the line.
- Surrender: `/datum/human_npc_surrender/bounty_kingpin` (crew down, 40% health, 60/25). On his sofa he answers cuffs with a real shove. Goons flee by `npc_walk_out()` once he falls; bodies go to the corpse sweep, his only when he has no open posting. `board_share_for(state)`: alive 100 (crit included), dead 80.

### Lairs and the mafia club (`bounty_lair.dm`, `bounty_lair_mafia.dm`, `bounty_lair_types.dm`)

- `/mob/living/carbon/human/npc/bounty_mafia` (knife), `/pistol`, `/smg`, `/lieutenant`, `/lieutenant/tommy`, `/lieutenant/brute`, `/don`. Lieutenants ELITE 0.8 in real armour; the don BOSS 0.6, never surrenders, cuffable (he barks and steps away while he can), walks home instead of teleporting. Club Volga outfits are their real outfits; guns are held from spawn (the Thompson has no slot) with two spare magazines; `/datum/ai_behavior/bounty_mafia_fire` clicks through `ai_interact()`.
- Markers queue their goons; gatekeepers are queued and hold the gate until built (`lair_pending_gatekeepers`).
- The mech stays a basic mob (OC-5) with its posse health, repair, EMP stall and eject; its rockets now `ex_act(EXPLODE_LIGHT)` everyone on a marker, whatever their state; its LMG rounds hit whoever is in the way.
- `kill_only/board_share_for(state)`: dead pays, nothing else.

### Admin panel and the convict (`bounty_admin.dm`, `voidcrew/modules/ambient_npcs/convict.dm`)

- Admin forced states use tg: crit by real chest brute (no wound), stunned by Paralyze, restrained by real handcuffs, dead by `death()`, free by `revive(HEAL_ALL)` plus uncuffing and clearing stuns.
- The convict (`/meek/convict`, AM-6) is a human in prison orange with the meek holdout; on being sighted it gives up through `npc_surrender()`. Talked down, the same body follows the crew: its posting closes unpaid, its bounty traits and component go, its faction becomes neutral and its controller becomes `/datum/ai_controller/basic_controller/convict_follower`. Losing `TRAIT_NO_TELEPORT` from `BOUNTY_BODY_TRAIT` frees it from the transport and bag rules (`bounty_body_bound()`).

### Unmerged: #503 and #507 ported onto human bodies (branch `feature/bounty-chrome-hn`)

Not merged and not playtested as of 2026-11-08. PRs #503 (`feature/bounty-guards-eva`) and #507 (`feature/bounty-chrome`) were written on the old **basic-mob** criminals and are retargeted onto PR #509 (`origin2/feature/human-npcs`, phase D above). The ports are `feature/bounty-guards-eva-hn` (#503) and `feature/bounty-chrome-hn` (#507, which also merges the #503 port and `feature/npc-combat-sense`, a separate combat-sense PR); worktree `tg-voidcrew-port-c7`. The old #507's basic-mob health tables, posse health and chrome health multiplier are gone: toughness stays `npc_damage_taken` and real armour, as phase D ruled. Everything below is `feature/bounty-chrome-hn`, compile- and unit-tested by the lead, nothing more.

**Suits where the air kills (#503, `bounty_suits.dm`).** Criminals and companions breathe, freeze and suffocate like anyone, so they dress for their site. At a space ruin a criminal is always dressed for vacuum; on a planet, when a few random tiles of its site have air that would hurt a person (`bounty_site_dress_for(context)`, `bounty_planet_site()`). Companions dress for what their criminal was. The suit matches the armour class of the good-air outfit (`bounty_sealed_gear()`, `bounty_tier_sealed_gear(tier)`): petty and meek criminals and companions a soft suit (`GLOB.bounty_soft_suits`), Wanted and Most Wanted an armoured one (`GLOB.bounty_armoured_suits`), a mini-boss its kit's own. It is locked gear (D3) and never loot. A hunter can put their own pressure suit or helmet on a downed, cuffed, stunned or dead criminal through the strip menu (`suits_garment_offered()`, `suits_swap_now()`): the locked piece in that slot is deleted and the hunter's goes on. The pad hands back everything the crew put on the body (`bounty_return_crew_items()`, `bounty_crew_item()`). Test: `voidcrew_bounty_suits.dm`.

**Guns (#503, `bounty_styles.dm`; numbers in `voidcrew/_DEFINES/bounty_ai.dm`).**
- SMG: a WT-550 on the belt at every tier. A burst is `BOUNTY_SMG_BURST` (4) separate trigger pulls `BOUNTY_SMG_BURST_GAP` apart, so it stops as soon as the shooter can't fire or the target is gone (`burst_under_way()`, `end_burst()`).
- Revolver: a .38 in a shoulder holster and a speedloader, reloaded the player's way.
- Pistol: set to single shots with the gun's own fire selector (the holder's fire-mode action if it has one, else `burst_select()`), fired in strings of `BOUNTY_PISTOL_STRING_SHOTS` (6).
- Draw: a gun drawn from a holster, back or bag says a line and plays the holster sound, and the draw is the first shot's telegraph: at least `BOUNTY_DRAW_TIME` (0.6 s), fumbled by a hit (`/datum/ai_behavior/human_npc_draw/bounty`).
- Companions' guns are backup: style vars `companion_string` and `companion_burst` (`BOUNTY_COMPANION_PISTOL_STRING` 3, `BOUNTY_COMPANION_SMG_BURST` 2), `BOUNTY_COMPANION_DRAW_DELAY` 1 s.
- Test: `voidcrew_bounty_guns.dm` (a unit test; the gun code is in `bounty_styles.dm`).

**Companions (#503, `bounty_companions.dm`).** Any species a criminal can be (`bounty_company_species()`, weighted by `GLOB.bounty_species_weights`), with a face from the criminals' look builder and a species name. Crews on NPC ships, planets and ruins wear rough clothes picked per crew (`bounty_company_clothes(site_kind)`, `bounty_wear_clothes_of()`), so no two crews look alike.

**Pirate ships (#503).** A criminal hides only aboard a plain pirate ship, a grey tide ship or an Interdyne ship (`bounty_ship_hides_criminals(npc_ship)`: no `pirate_faction`, or `"grey"`/`"interdyne"`), never a themed crew's (skeletons, knights, customs and so on). `bounty_placement.dm` checks it when it picks a ship.

**Combat sense (`bounty_combat_sense.dm`; the base is in [[modules/human_npcs]]).** Normal criminals and companions use `/datum/npc_combat_sense/bounty`: cover stays on the criminal's leash (`leash_ok()`), its gang is its side (`bounty_ai_same_gang()`), and it acts only while not hidden or blended. A Wanted normal criminal packs a stimpack and a Most Wanted one a combat stimpack, if its style leaves a pocket free (brawler, club, bottle, shotgun). Ranged styles run for cover from stun fire; brawler, knife, club and shotgun styles charge the shooter. Meek criminals and decoys don't have it. Bosses use `/datum/npc_combat_sense/bounty/boss` (`bounty_boss.dm`) with the two stimpacks from `boss_supplies()`.

**NPC chrome (#507, `bounty_chrome.dm`, `voidcrew/_DEFINES/bounty_chrome.dm`).** The real player implants, installed through the human NPC base's `npc_cyberware`; nothing stands in for an implant, and it burns out to scrap at death.
- Who carries what: one `/datum/bounty_chrome_piece` subtype per key in `GLOB.bounty_chrome_pieces` (Cascade, Redline, Piledriver, Gorilla, Mantis, Lazarus, Deadeye), each with weight, minimum tier, archetypes, styles, kits and exclusions. `bounty_chrome_roll(tier, archetype, style, kit, existing_organs)` rolls once per record: Petty 10%, Wanted 35%, Most Wanted 60%, a second piece 30% of the time from Wanted up. `bounty_chrome_roll_companion()` rolls at a third of that, one piece, never Lazarus or Piledriver. A roll never doubles an organ slot or goes over the body's capacity, kit chrome included (`bounty_chrome_kit_organs(kit)` must match each kit's `npc_cyberware`; a test checks).
- Unmerged, branch `feature/cyberdeck-hacks` (2026-11-09, compiled only): three more pieces, `/datum/bounty_chrome_piece/deck` and its subtypes, hand a criminal a real player cyberdeck (Street at Petty; Facilities or Breacher from Wanted up; never a mini-boss; companions can roll one). The move is `/datum/bounty_chrome_move/deck` in `chrome/bounty_chrome_deck.dm`: its tell is the deck's own upload through `npc_quickhack()` (see [[modules/cyberware]]), Cutout or Glitch on the hunter it is fighting, else Bolts on the nearest shut, breakable door within three tiles behind them, never on a crew's ship, a hangar or an outpost. The Bounty Panel's chrome menu lists them.
- Gorilla Arms roll only for normal brawlers, never on a mini-boss (the Juggernaut's shield filled a hand, so its grab never fired). Mantis never rolls on a mini-boss either.
- The body: `bounty_chrome_prepare()` and `bounty_chrome_equip()` turn the record's pieces into `npc_cyberware` before the base installs it; `bounty_chrome_expose_outfit()` dresses carriers light enough that worn chrome shows (a pressure suit stays shut over it).
- Moves: `/datum/bounty_chrome_move` subtypes in `chrome/bounty_chrome_<cascade|deadeye|gorilla|mantis|piledriver|redline>.dm`, driven by `/datum/component/bounty_chrome`. Each shows a tell of at least `BOUNTY_CHROME_TELL_MIN` (0.8 s), then calls `Trigger()` on the implant's own action, as a player's click would. Downed, stunned, cuffed, killed or EMP'd during the tell, nothing fires. The first move waits `BOUNTY_CHROME_OPENING` (1.5 s) into a fight, then `BOUNTY_CHROME_MOVE_GAP` (4 s) between moves. Lazarus has no move: the node jolts its bearer up by itself (its red charge look is the cyberware module's `ware_lazarus_lightning.dm`).
- Bystander gate: `bounty_chrome_area_clear(npc, turfs, aimed, ignore_faction = FALSE)` refuses an area move while anyone outside the fight (any person, anyone with a player behind them, its own side) stands where it lands. With `ignore_faction = TRUE` its own gang doesn't count: the Redline roar spares its companions, so they don't block it.
- Redline (`bounty_chrome_redline.dm`): burns at 75% health or 50 stamina loss in a fight, after a 1 s tell; then the implant's own Redline Burn and its crash into stamina crit, which is the hunters' window.
- Mini-bosses use moves through their ability rotation (`/datum/action/cooldown/mob_cooldown/bounty_boss/chrome`). An EMP shows sparks and a flicker (`bounty_chrome_malfunction_fx()`, a picture only). A bounty NPC tells off whoever Chrome Reads it (`COMSIG_CARBON_CHROME_READ`, sent from `cyberware_scan.dm`).
- Tests: `voidcrew_bounty_chrome*.dm` (one per piece, Lazarus included), `voidcrew_bounty_pace.dm`, `voidcrew_bounty_companions_backup.dm`.

**The cyberpsycho (#507, `chrome/bounty_cyberpsycho.dm`, kit `BOUNTY_KIT_CYBERPSYCHO`).** The rarest mini-boss kit (8 of 108 in `bounty_roll_kit()`, `bounty_identity.dm`). Six implants (`bounty_psycho_organs()`): Redline core, a right-arm Mantis housing, left Gorilla Arms, Piledriver, Lazarus and Deadeye optics. Cascade is left out because it needs Redline's slot. Their load is 32 against a body's 20, so the Redline core carries `BOUNTY_PSYCHO_EXTRA_CAPACITY` (15) through the cyberware component's real `capacity_bonus`, set as the core goes in first, so nothing browns out; the core burns to scrap if it is taken out. Redline is its phase two and its answer to disablers (`psycho_burn_due()`): at 75% health or 25 stamina loss it drops its wind-up and burns, once a spawn; `psycho_roar_clear()` gates the roar and ignores its own companions. Deadeye is only its eyes (no gun). Its empty Gorilla hand punches through glass (`boss_start_smash()`). Toughness is the boss default (0.6). In prison its chrome stays out and it uses the Juggernaut's charge. Test: `voidcrew_bounty_cyberpsycho.dm`.

**Each kit's answer to disablers (#507, `bounty_boss_kits.dm`, item defines in `_DEFINES/bounty_bosses.dm`).**
- Juggernaut: a Phalanx buckler (`BOUNTY_JUGGERNAUT_SHIELD`, `/obj/item/shield/riot/phalanx_buckler`) raised as the fight starts, stopping shots from in front; flank it.
- Heavy: an ablative hooded coat (`BOUNTY_HEAVY_COAT`, `/obj/item/clothing/suit/hooded/ablative`): energy armour and reflected beams. Inside its vacuum suit it has no reflection.
- Demolitionist: tg's CNS rebooter (`BOUNTY_DEMOLITIONIST_REBOOTER`, `/obj/item/organ/cyberimp/brain/anti_stun`), inserted in its `Initialize()`; `boss_rebooted()` on `SIGNAL_ADDTRAIT(TRAIT_STUNIMMUNE)` shows it getting up. It isn't chrome: it doesn't count in the roll and doesn't burn out.
- Ghost: `/datum/npc_combat_sense/bounty/boss/ghost`. Shot with a disabler from beyond its dash, it breaks off and comes again from cover (`BOUNTY_GHOST_COVER_STEPS`, `BOUNTY_GHOST_COVER_MOVES`).
- Pyromaniac: `/datum/npc_combat_sense/bounty/boss/pyromaniac`. It charges the shooter until its flamer reaches; shot from past that reach, it throws one of its two smoke grenades (`/obj/item/grenade/smokebomb`, one per pocket, `boss_smoke_grenade()`, ability `/datum/action/cooldown/mob_cooldown/bounty_boss/smoke`) halfway to the shooter and comes through the cloud.
- Cyberpsycho: Redline (above).

**Boss reach, cover and glass (#507, `bounty_boss.dm`).** Turning hostile engages every playing crew member of a hunting ship at its site, seen or not (`boss_engage_hunting_crews()`), so each one brings a reinforcement companion. Hurt by someone it can't get at, it shuns them for `BOUNTY_BOSS_SHUN_TIME` (60 s) (`boss_note_reach()`, `boss_shuns()`) and gets out of their sight (`boss_find_cover()`, blackboard `BB_BOUNTY_BOSS_COVER`). `boss_goes_through(barrier)` says which kits break through (the Juggernaut's charge, the Demolitionist's grenades and breaching charge, the Pyromaniac's molotovs, the Heavy's rounds, real Gorilla Arms); `boss_breaks_through_now()` walks it to the barrier only while that ability is ready. With Gorilla Arms and an empty hand it smashes a window, grille, table or door after a tell, with the implant's own punches (`boss_start_smash()`). Test: `voidcrew_bounty_boss_reach.dm`.

**Build trap.** These branches add many variable names, and the BYOND variable id 65535 bug can break a build in a file nobody touched. The fix, `__byond_var_id_padding.dm`, is on `fix/dm-var-id-padding` (worktree `tg-voidcrew-varpad`, based on master) and not yet in `feature/bounty-chrome-hn`. See the kit's `skills/voidcrew-traps/references/testing-and-builds.md`.

## Key files

- `voidcrew/modules/bounties/bounty_types.dm` — shared types and vars
- `voidcrew/modules/bounties/bounty_criminal.dm` — the criminal body on a human NPC
- `voidcrew/modules/bounties/bounty_restraints.dm` — tg cuffs, the reach-for-the-wrists reaction, fulton refusal
- `voidcrew/modules/bounties/bounty_outfits.dm` — the outfit table, plain clothes, tier armour
- `voidcrew/modules/bounties/bounty_ai_human.dm` — escape captivity, self-treatment, injectors
- `voidcrew/modules/bounties/bounty_ai.dm`, `bounty_ai_meek.dm`, `bounty_ai_normal.dm`, `bounty_styles.dm`, `bounty_activities.dm`, `bounty_companions.dm` — criminal and companion AI, fighting styles
- `voidcrew/modules/bounties/bounty_outpost.dm` — trader-outpost fugitives, decoys, the alert and the walk-out
- `voidcrew/modules/bounties/bounty_boss.dm`, `bounty_boss_kits.dm` — mini-bosses
- `voidcrew/modules/bounties/bounty_chrome.dm`, `chrome/bounty_chrome_*.dm`, `chrome/bounty_cyberpsycho.dm` — NPC chrome and the cyberpsycho kit (unmerged, `feature/bounty-chrome-hn`)
- `voidcrew/modules/bounties/bounty_suits.dm` — sealed suits by site and tier, suiting up a catch, crew items back at the pad (unmerged, #503 port)
- `voidcrew/modules/bounties/bounty_combat_sense.dm` — the bounty family's combat sense rules (unmerged)
- `voidcrew/modules/bounties/bounty_kingpin.dm` — the kingpin and his crew
- `voidcrew/modules/bounties/bounty_lair.dm`, `bounty_lair_mafia.dm`, `bounty_lair_types.dm`, `bounty_lair_maps.dm` — kill-only lairs and Club Volga
- `voidcrew/modules/bounties/bounty_admin.dm` — admin panel; `voidcrew/modules/ambient_npcs/convict.dm` — the escaped convict
- `voidcrew/modules/bounties/bounty_weapons.dm` — `bounty_real_weapon()`, now used only by the mech and by other phases' NPCs (delete in phase E)
- `voidcrew/modules/bounties/bounty_turn_in.dm`, `bounty_posting.dm`, `bounty_placement.dm`, `bounty_board.dm` — the board, dead/proof/trophy pad turn-in, placement; `voidcrew/modules/trade_prison/outpost_prison_claim.dm` and `outpost_prison_bounty.dm` — live lockup hand-in and the prisoner transfer pool
- `voidcrew/_DEFINES/bounties.dm`, `bounty_criminals.dm` and the per-family defines
- `voidcrew/modules/unit_tests/voidcrew_bounty_*.dm`, `voidcrew_trade_prison_claim.dm`, `voidcrew_outpost_prison_bounty.dm` — tests

## Related systems

- [[modules/human_npcs]] — the human body, AI, gear lock, barks, surrender, soft crit and walk-outs every bounty person is built on.
- [[modules/hyperviolence]] — gore and executions; HV-7 (the criminals' own helpless test) is gone, and phase E2 deleted the corpse layer. `bounty_real_weapon()` (`bounty_weapons.dm`) stays: the mafia mech and ambient planet fighters (phase E1's) still use it.
- [[modules/trade_prison]] — trader-outpost lockups handle all live criminal hand-ins through Processing (`lockup_claim()`) and admit pooled bounty records (`GLOB.bounty_prisoner_pool`) into `GLOB.outpost_prisons`; concourse clue procs (`bounty_outpost.dm`) skip the lockup warden subtype.
- [[modules/cyberware]] — meek criminals and the Ghost carry real Slipwire/Cascade chrome that burns out when they die; on `feature/bounty-chrome-hn` rolled chrome is the real player implants, fired with `Trigger()` after a tell.
- [[modules/missions]] — the mission pad and board host the bounty tab.

## Status & known issues

- Trader-outpost decoys copy the fugitive at a glance: species, sex, build, skin, eyes, crowd clothes, name, toughness and pace, plus its chrome (`body_match()`) and an empty, gear-locked copy of its bag and belt (`outpost_match_kit()`). Features (glasses, scarves, scars) differ on purpose: they are the clues.
- A plasmaman fugitive keeps its envirosuit and helmet when it changes into crowd clothes (`bounty_outpost_kept_for_life()`).
- [ ] Open: a fugitive's visible weapon (a shotgun on the back, a bat in hand) has no match on its decoys, which carry no weapons. Needs a design call.

- Status: `alpha`. Phase D compiled; tests rewritten but run by the lead; nothing playtested.
- [ ] Balance (defaults 1.16): hits to stamcrit by tier, how often cuffed criminals escape with tg breakout times, how often criminals in crit die before the pad, boss TTK by posse size.
- [ ] Deliberate boss executions (OC-9) are not built; bounty NPCs never execute.
- [ ] A carrier who teleports while fireman-carrying a criminal: not verified whether tg leaves the criminal behind (pre-existing).
- [ ] Balance: finite ammo everywhere (old NPC guns never ran dry); the Stechkin APS bursts; the mech's rocket is now tg's light blast (up to 16 s knockdown, possible limb loss) and so is the Demolitionist's grenade; tg handcuffs come off in a minute.
- [ ] A neutral player standing in a kingpin goon's line of fire holds its shot (human shield).
- [ ] A trader-outpost fugitive's belt and back kit can differ from its decoys' (only clothes are matched).
- [ ] The talked-down convict has no deckhand routine aboard (recruit.dm is phase E's).
- [ ] `feature/bounty-chrome-hn` (#503 and #507 ported onto #509, plus combat sense): unmerged, compile- and unit-tested only, not playtested. The old #507 balance model (basic-mob health tables) no longer applies; boss TTK, the disabler answers and chrome pace need a fresh look.
- [ ] `bounty_boss_kits.dm`'s header still calls the Juggernaut's shield a tower shield; the item is the Phalanx buckler.
- Last meaningful change: 2026-11-14

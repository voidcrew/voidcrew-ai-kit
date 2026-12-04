---
name: Human NPCs
description: Real carbon human bodies driven by an AI, the base for pirates, troopers, hermits and bounty criminals; gear locked to the body (D3), crits for elites and executions for bosses (D4, OC-9), dormancy, throttled spawns, corpse cleanup, and the shared family pieces (barks, surrender, soft crit, out-of-fight, walk-outs, outfit tables by zone and site)
type: module
related: [hyperviolence, npc_ships, cyberware, Mob-catalog]
last-touched: 2026-11-11
---

# Human NPCs

> Combat NPCs that are real `/mob/living/carbon/human` bodies, so fighting them gives the same wounds, crit, bleeding, dismemberment and gore as fighting players.

## Overview

Phases A, A2, B, C and D of the human NPC migration (branch `feature/human-npcs`, worktree `tg-voidcrew-humannpc`; phase B on `hn/b-pirates`, phase C on `hn/c-ruins`, phase D (bounty criminals, companions, the kingpin's crew and the mafia club, see [[modules/bounties]]) on `hn/d-criminals`, 2026-11-08). Phase E1 (`hn/e1-prison-ambient`, 2026-11-08): prisoners, prison guards, Kessler staff, ambient townsfolk, planet and stray NPCs, the rescue survivor and NT customs (see "Phase E1" below). Phase E2 (`hn/e2-experiments-cleanup`, 2026-11-08): outpost experiment subjects, the portal storm and shuttle-loan troopers, and the deletion of the hyperviolence corpse layer (see "Phase E2" below). The owner decided (D1) that combat humanoid NPCs move from basic mobs with a corpse swap to real human bodies with an AI. This module is the base the later phases build on: B ports PR #500's pirate crews, C ruin and planet pirates, troopers and hermits, D bounty criminals, E the rest, then deletes the hyperviolence corpse layer.

Owner rule (2026-11-07, kit `rules/AGENTS.md`): no gameplay shortcuts. Medical, bleeding, crit, death, revival, cuffs, stuns and stamina go through the same tg code as for players. The only deviations are listed under "What differs from a player" below. Nothing is playtested.

## How it works

### The body: `/mob/living/carbon/human/npc` (`human_npc.dm`)

Vars a subtype sets:
- `npc_outfit`: an outfit typepath. Weapons in `r_hand`/`l_hand`, spare magazines in pockets or `belt_contents`, air with `suit_store` or `back` plus `internals_slot`.
- `npc_look`: null for a random ordinary person, or an `/obj/effect/mob_spawn` typepath (species, hair, skin, and its outfit if `npc_outfit` is unset). `spawn_human_npc(look =)` also takes a `/datum/bounty_look` or `/datum/bounty_record` (then glasses and scarf from the record's features too).
- `npc_name`, `faction` (default `FACTION_HOSTILE`).
- `npc_rank`: `HUMAN_NPC_RANK_REGULAR`, `_ELITE` or `_BOSS`. Only elites and bosses land aimed crits (D4, `hv_can_land_aimed_crits()`); only bosses execute (OC-9, `hv_can_execute()`). Elites and bosses also fire wild from soft crit.
- `npc_damage_taken`: brute and burn multiplier through physiology (`set_npc_toughness()` on a live NPC; it rescales, keeping other physiology changes). Never stamina or stuns.
- `npc_body_armor`: a `/datum/armor` added to physiology armour (dermal plating on a player). Batons and disablers respect armour through tg.
- `npc_cyberware`: cyberware typepaths installed at spawn (`npc_install_cyberware()`, `Insert(special = TRUE)` like the cyberware tests). It works as in a player (the Slipwire dodge arbiter works for AI humans: AI movement sends `COMSIG_MOVABLE_MOVED`).
- `npc_internals`: it minds its own valve (`npc_update_internals()`, from `Life()` before the breath and at spawn): a tank it carries is opened while the air it would breathe hurts it (`human_npc_air_hurts()`: pressure, and its own lungs' oxygen, plasma, CO2 and N2O limits) and shut once the air is fine again (with `HUMAN_NPC_AIR_MARGIN` so it doesn't flap). Not while it can't use its hands, below soft crit, or for lungs that need plasma or nitrogen.
- `npc_death_loot` (typepaths) and `npc_death_cash` (holochip): designed drops, once per life (`npc_drop_death_loot()`; override `npc_roll_death_loot()` for ladder rolls). Admin-spawned NPCs drop no guns, as `death_drops` does.
- `npc_corpse_lifetime`: default 10 minutes; 0 means the owning system cleans the body up.

Per-family vars (phase A2; a family sets them on its own subtype):
- `npc_outfit_table`: a `/datum/human_npc_outfit_table` typepath, used when `npc_outfit` is unset (see Outfits).
- `npc_always_site`: `HUMAN_NPC_SITE_*` flags it always dresses for (a boarder crossing vacuum sets `HUMAN_NPC_SITE_VACUUM`).
- `npc_voice`: a `/datum/human_npc_voice` typepath (see Barks), or null.
- `npc_surrender`: a `/datum/human_npc_surrender` typepath (see Surrender), or null for never.
- `npc_target_stat`: written into `BB_TARGET_MINIMUM_STAT` at spawn. `HUMAN_NPC_FINISHES_DOWNED` (= `HARD_CRIT`, the default: pirates, troopers, hermits, raiders, NT customs keep shooting someone in crit, as tg troopers do) or `HUMAN_NPC_SPARES_DOWNED` (= `CONSCIOUS`: criminals, companions, bosses, prisoners, guards stop once the target is in crit). The value is the worst stat a target may have and still be attacked.
- `npc_gear_locked`: default TRUE. FALSE locks nothing and opens the strip menu (prisoners, owner ruling OC-11); their guards keep the lock.
- `npc_combat_sense` (unmerged, see Combat sense below): a `/datum/npc_combat_sense` typepath, or null. `Initialize()` adds `/datum/component/npc_combat_sense` with it; the controller must list `/datum/ai_planning_subtree/npc_combat_sense`.

Setup order in `Initialize(mapload, datum/human_npc_order/order)`: look, species life kit (`give_important_for_life`), outfit (`equipOutfit()` directly, so the ladder strip in `ladder_outfits.dm` never runs; that strip also exempts human NPCs explicitly), name, faction, cyberware, concealment (PDA off messenger lists, sensors off), gear lock, weapons switched on, internals, toughness, armour.

### Spawning (`human_npc_spawning.dm`)

A human costs about 11 ms to build. Never `new` them in bulk.
- `spawn_human_npc(npc_type, where, on_spawned, look, outfit, name, faction, context, immediate)` queues an order and returns it (`qdel()` cancels). `on_spawned` runs the same tick with the mob. With a `/datum/npc_spawn_context` the body is built through `spawn_npc_in_zone()` and the context finalised after `on_spawned`.
- `SShuman_npcs` builds `HUMAN_NPC_SPAWNS_PER_FIRE` (1) per fire. Measured: 100 queued built in 7.3 s.
- Maps place `/obj/effect/spawner/human_npc` with `npc_type`. The spawner's `dir` is passed through (`spawn_human_npc(dir =)`). A family root sets `abstract_spawner_type` to itself so it places nothing quietly; nothing is queued during the create-and-destroy test.
- An order remembers its spot's area and map region; `fulfil()` drops it if either changed while it waited (`spot_still_valid()`: the ruin unloaded and the ground was reused). A region that registers late is fine.
- Admin verb "Spawn Human NPCs" (Debug, R_SPAWN|R_DEBUG) queues N of a type around you.

### Gear lock, D3 (`human_npc_gear.dm`)

- Locked gear (`/datum/element/human_npc_gear`): a drop that would leave the NPC is refused (`COMSIG_ITEM_PRE_UNEQUIP`), so disarms and gib drops don't work on it; anything forced out (severed arm, head knocked off, species change, admin undress) is deleted next tick unless it is back on an NPC (a tactical reload drops the old magazine and catches it). Locked and issued items carry `TRAIT_NO_STRIP`: tg's strip menu opens as on anyone but shows their slots empty and won't take them, so what isn't gear (a captain's key, proof, a paper) can be pickpocketed off a cuffed or downed NPC. Not exportable, no materials (recycler).
- Not gear (`GLOB.human_npc_not_gear`): ship keys, mission recovery items, bounty proof. Never locked; dropped at the NPC's feet when it dies.
- Consumables (`GLOB.human_npc_consumable_gear`, `/datum/component/human_npc_consumable`): grenades, bottles, syringes, medipens, pills, spears, throwing stars, bolas. They leave the body like a person's (thrown, fired, dropped, knocked away) and may lie loose or fly; in anyone's hands or bags but a human NPC's they are deleted; loose ones go when their NPC is deleted.
- Not gear also covers `/obj/item/paper` (quest papers, bounty warrants). Consumables also cover `/obj/item/stack/medical` (bandages, brute packs) and barrier grenades (they are `/obj/item/grenade`).
- An NPC with `npc_gear_locked = FALSE` locks nothing; `npc_lock_item()` does nothing on it.
- Organs and limbs are body: harvestable as from players. Cyberware is the exception (owner ruling 2026-11-08): it burns out to `/obj/item/burnt_chrome` scrap when the NPC dies or the ware leaves its body by any route (surgery, a lost limb, gib or dust ejection).
- A non-admin player who ends up in the body (brain transplant) loses all locked gear (`Login()`).
- `npc_lock_item(item)` locks or issues anything handed to an NPC after spawn.

### AI (`human_npc_ai.dm`)

`/datum/ai_controller/basic_controller/human_npc`, all through `controller.ai_interact()` (a player's click):
- Planning order: `human_npc_soft_crit`, `escape_captivity`, `human_npc_walk_out`, `human_npc_surrender`, `simple_find_target`, `human_npc_arm`, `human_npc_shoot`, `human_npc_melee` (the combat-sense branch adds `npc_combat_sense` after `simple_find_target`).
- `escape_captivity` (tg): resists grabs, buckles, containers and cuffs. The controller's `get_able_to_run()` is `human_npc_ai_able_to_run()`: it ignores `INCAPABLE_RESTRAINTS` (tg's basic controller stops the AI while cuffed, so the subtree never ran) and lets the AI run in soft crit (only the soft-crit subtree plans then). Its `on_stat_changed()` calls `human_npc_ai_stat_changed()`, which cancels whatever it was doing when it falls into soft crit. A controller of another type (PR #500's pirate crew) calls both procs from its own overrides.
- `simple_find_target` with `/datum/targeting_strategy/basic/human_npc`: range-less checks use `BB_AGGRO_RANGE` (9) instead of `can_see()`'s 5, and never pick someone in another packed encounter (`map_region_excludes_turf`).
- `human_npc_arm`: reloads a ballistic gun the player's way (spare magazine from pocket, belt or bag into the free hand, click the gun with it, rack, drop the empty) or draws a carried weapon. Energy guns can't be reloaded; a dry NPC fights with its backup or its fists.
- `human_npc_shoot`: fires the held gun (real fire path) within `BB_HUMAN_NPC_FIRE_RANGE` (7), one pull per `BB_HUMAN_NPC_SHOT_DELAY` (3 s), steps back inside `BB_HUMAN_NPC_KEEP_AWAY` (2), closes in when out of sight, sidesteps when a standing ally is in the line.
- `human_npc_melee`: tg melee with the best held weapon or a fist.
- `BB_TARGET_MINIMUM_STAT` comes from the NPC's `npc_target_stat`.
- Phase B's pirate controller (`/datum/ai_controller/basic_controller/pirate_crew/human`, `npc_ships/code/pirate_crew_human.dm`) runs `human_npc_soft_crit` first, then `escape_captivity`, PR #500's targeting, self-care, doors, `human_npc_arm`/`human_npc_melee` subtypes and its own gun subtree, then the crew's post, hunt and leash. It has no walk-out; crewless faction pirates surrender through `human_npc_surrender/crewless`. The combat-sense branch adds `npc_combat_sense` after self-care. The helpers (`human_npc_held_gun`, `human_npc_find_ammo`, `human_npc_ready_weapon`, `human_npc_take_in_hand`, ...) are global procs.

### Shared family pieces (phase A2)

**Barks (N3, `human_npc_barks.dm`).** `/datum/element/human_npc_reactions` hangs on real tg changes and calls the NPC's overridable procs, which call `npc_bark(kind, force)`:
- entering crit (`SIGNAL_ADDTRAIT(TRAIT_CRITICAL_CONDITION)`) calls `npc_on_downed()`: `HUMAN_NPC_BARK_DOWNED` (forced) and `COMSIG_HUMAN_NPC_DOWNED`;
- leaving crit, or stamcrit ending (`COMSIG_LIVING_STATUS_REMOVED`), calls `npc_on_recovered()`: `_RECOVER` and `COMSIG_HUMAN_NPC_RECOVERED`;
- handcuffs on and off (`TRAIT_RESTRAINED`): `_CUFFED`, `_UNCUFFED`; starting `cuff_resist()` (`COMSIG_MOB_REMOVING_CUFFS`): `_SLIPPING`;
- breaking a grab by resisting (`COMSIG_LIVING_RESIST`, then `COMSIG_ATOM_NO_LONGER_PULLED` in the same tick), or squirming off a carry within 6 s: `_PULLED_FREE`;
- giving up: `_SURRENDER` (forced); crawling in soft crit, every `HUMAN_NPC_PLEAD_INTERVAL`: `_PLEAD` (falls back to the downed lines);
- death (`COMSIG_LIVING_DEATH`): `hv_death_throes()` (HV-21; the deathgasp is tg's own) and `_DEATH` (forced, emote only).

A `/datum/human_npc_voice` subtype supplies `lines` (spoken) and `emotes` (third person, "collapses.") per kind, optional `chances`, and a `cooldown` (default 4 s per NPC). Speech is `say()` without `forced`, so gags and mutes work; tg whispers it in soft crit; nothing is said in hard crit or dead (emotes only). Any kind string works (`npc_bark("alert")`). Bounty criminals can override `npc_bark()` to call `bounty_say()`.

**Surrender (N2, `human_npc_surrender.dm`).** A `/datum/human_npc_surrender` subtype holds the numbers (`chance` 60, `retry_chance` 25, `ally_penalty` 20, `health_share` 0.4, `hostiles_needed` 2, `range` 7, `retry_delay` 5 s, `flees`, `flee_time` 20 s) and overridable `hurt_enough()`, `should_consider()`, `odds()`, `hostiles_near()`, `allies_near()`. The `human_npc_surrender` subtree rolls; `npc_surrender()` stows held weapons on the body (`equip_to_best_slot`; D3: never dropped), barks, runs tg's `*surrender` (real 20 s Paralyze) and sends `COMSIG_HUMAN_NPC_SURRENDERED`. When the Paralyze ends uncuffed (`npc_surrender_ended()`, `COMSIG_HUMAN_NPC_SURRENDER_ENDED`) it decides again at once: give up again, flee (`run_away_from_target` from the nearest hostile), or fight on. There is no surrender trait or mark. Call `npc_surrender()` directly for "gives up on sight".

**Combat sense (unmerged: branch `feature/npc-combat-sense`, its own PR, also merged into `feature/bounty-chrome-hn`; `human_npc_combat_sense.dm`).** Armed hostile NPCs that opt in answer stun weapons the way a player would, through the body's own systems. Nothing touches the body: no immunity and no stamina, health or stun change.
- Stimulants: past `HUMAN_NPC_SENSE_STIM_SHARE` (0.5) of the stamina loss that would stamcrit it, in a fight, it takes a stimulant pen it carries into a free hand and uses it (tg use in hand, real reagents), never while a stimulant is already in its blood, and retries no sooner than `HUMAN_NPC_SENSE_STIM_RETRY`. It only uses what its outfit packs.
- Stun fire: hit by a shot that does stamina damage, a gunner walks to the nearest tile out of the shooter's line (`human_npc_find_cover(npc, threat_turf, max_steps, pass_flags, tile_ok)`, up to `HUMAN_NPC_SENSE_COVER_STEPS` 4), keeps down for `HUMAN_NPC_SENSE_PEEK_AFTER` (2.5 s; up to `HUMAN_NPC_SENSE_MAX_HOLD` 10 s while winded), then its family's own subtrees walk it out to shoot. After `HUMAN_NPC_SENSE_COVER_MOVES` (3) runs in one exchange it stands and fights. A fighter whose reach is at most `HUMAN_NPC_SENSE_CLOSE_IN_REACH` (3: blades, fists, shotguns) charges the shooter instead. Every move goes through the controller's own movement (so a family's leash pathing applies) and shows a line first ("ducks for cover!").
- Does nothing while cuffed, in crit, stunned, stamcrit, knocked down, grabbed, surrendering or walking out (`can_act()`).
- Rules: `/datum/npc_combat_sense`, one shared instance per type, with the numbers as vars and each step an overridable proc (`can_act`, `in_fight`, `winded`, `find_stim`, `allied`, `threat_ok`, `reach`, `may_move`, `tile_ok`, `find_cover`, `hold_until`, `telegraph`, `plan`, `plan_stim`, `plan_cover`, `plan_close_in`). The component `/datum/component/npc_combat_sense` notes stun hits (`on_shot()`, `under_fire()`, `threat()`).
- Who has it: ruin troopers (`/datum/npc_combat_sense` on `/npc/ruin/trooper`), faction pirates including NT customs and boarders (`/datum/npc_combat_sense/pirate_crew`, `npc_ships/code/pirate_crew_combat_sense.dm`: cover only on the crew's battlefield or near its post, holds ground when told to, shotgunners and melee charge), prison guards (`/datum/npc_combat_sense/prison_guard`, `player_outposts/outpost_prison_guard_combat_sense.dm`: on duty only, cover inside the wing, no stims, never charges), bounty criminals, companions and bosses ([[modules/bounties]]). Civilians, townsfolk and prisoners never set it.
- Test: `voidcrew_human_npcs_combat_sense.dm`. Not playtested.

**Out of the fight (N4, `human_npc_states.dm`).** `human_npc_out_of_fight(body)`: dead, `TRAIT_CRITICAL_CONDITION` (soft or hard crit, asleep or not), or `TRAIT_RESTRAINED`. Stamcrit and stuns don't count. A basic mob is out only once dead. Used by the hull turret (`ship_defense_turret.dm`) and surrender morale; phases B and D use it for waves, the pool slot and pay (OC-7).

**Soft crit (N5, `human_npc_soft_crit.dm`).** In soft crit the AI keeps running (Voidcrew's soft-crit item use, PR #284) and does only this: plead, use a medipen it carries (`human_npc_treat_self`, the player's "use in hand", `execute_mode()`; brute packs need a do_after, which tg refuses while incapacitated, for players too), crawl away from the nearest threat (`run_away_from_target`), and for elites and bosses fire wild (`human_npc_fire_wild`, a click on a turf next to the attacker, half rate). Hard crit stops the AI.

**Walking out (N8, `human_npc_states.dm`).** `npc_walk_out(exit, on_left)` sends it walking to the exit for real (switches its AI movement to JPS; `npc_stop_leaving()` undoes it). `npc_may_vanish()`: conscious, not out of the fight, not incapacitated, pulled, buckled or carried, and on the exit tile or with no player within 10 tiles (`human_npc_watched()`). `SShuman_npcs.sweep_leavers()` checks every second and calls `npc_vanish()`: `COMSIG_HUMAN_NPC_LEFT`, the callback, not-gear dropped, then deleted. No godmode beams.

### Outfits by zone, rank and site (N7, `human_npc_outfits.dm`)

- `/datum/human_npc_outfit_table`: weighted lists `green`, `yellow`, `red` (regulars; null falls back down), `elite`, `boss` (null falls back to the zone's regulars); `always_site`; `vacuum_layer` and `cold_layer` (`/datum/human_npc_layer` typepaths). Override `outfits_for(npc, zone)` to pick by anything else (a bounty tier). `pick_outfit(npc, zone)` returns a typepath.
- Use it as `npc_outfit_table` or `spawn_human_npc(outfit = table_type)`. Precedence in `npc_dress()`: the order's outfit, `npc_outfit`, a table pick, the spawner look's outfit.
- Zone: the order's (`human_npc_order.zone`, `resolve_zone()`), else the spawn context's, else `get_zone_type_for_player_turf()` (a ship's overmap tile when aboard), else green. A queued order dressed by a table whose context is still resolving waits in the queue up to `HUMAN_NPC_ZONE_WAIT` (60 s), then takes green; immediate orders never wait.
- Site: `human_npc_site_at(turf)` reads the spawn turf's air: `HUMAN_NPC_SITE_VACUUM` (pressure under 20 kPa), `_BAD_AIR` (O2 under 16 kPa, plasma over 0.5, CO2 over 10), `_COLD` (under -10 C). `npc_fit_outfit_to_site()` then layers: vacuum replaces an unsealed suit and helmet with the table's sealed layer and adds a tank (suit storage, else a pocket, back or belt); bad air adds a breath mask if nothing takes internals, and a tank; cold fills empty slots with a winter coat, ushanka, gloves and scarf and swaps the shoes for winter boots. Species traits skip what they don't need (skeletons). The NPC opens its tank and switches on its space suit's thermal regulator.
- Sample: `/datum/human_npc_outfit_table/sample_raiders` (rags, a vest, a vest and helmet with an SMG) on `/mob/living/carbon/human/npc/sample/raider`.

**Pirate faction outfits (`human_npc_outfits_pirates.dm`).** Worn by the shared faction pirates (`/mob/living/carbon/human/npc/faction_pirate`, see Phase C below and [[modules/npc_ships]]). Children of today's faction corpse looks (`/datum/outfit/piratecorpse/faction/<faction>/...`) with the real weapon and its spares: `melee/armed`, `ranged/<energy_gun|laser_rifle|pistol|smg|shotgun>` per the faction's `crew_gun_weights` (medieval: `ranged/crossbow`), `captain/armed`, and the boss (`highlord`, `davyjones`, `robust`, `radiant`, `prime`, `chief`, `blackknight`) `/armed`. Ballistic gunners carry two magazines or a bandolier of eight buckshot; energy gunners a survival knife; melee crew a crowbar for unpowered doors. Bosses hold their own weapon subtypes (`faction_pirate_humans.dm`). Tables: `/datum/human_npc_outfit_table/pirate/<faction>` (crew mix, captain as elite, boss as boss) and `.../<faction>/gunners`. Vacuum layers: the pirate space suit (most), the Silverscale designer suit and tophat helmet, plain EVA for the grey tide, black syndicate suits for Interdyne (med) and the IRS.

### Phase C: ruin, planet and mission NPCs (`ruins/`, branch `hn/c-ruins`)

Everything humanoid that ruins, planets and missions placed as a trooper or hermit is a human NPC under `/mob/living/carbon/human/npc/ruin`:
- `ruin/trooper/pirate` (+`/gunner`, `/space`, `/space/gunner`, `/beach`, `/beach/gunner`, `/cosplayer` = the Hightide's Timothy, 2x damage taken), `ruin/trooper/syndicate` (knife; `/sword`, `/gunner`, `/gunner/smg`, `/gunner/shotgun`, `/gunner/pilot`, `/commando`, `/commando/gunner`, `/commando/smg`, `/stormtrooper` (+`/shotgun`, `/sword`; elites, 0.8 damage)), `ruin/trooper/nanotrasen` (M1911), `ruin/trooper/russian` (+`/gunner`); `ruin/hermit` (+`/hunter` .38 + speedloaders, `/gunslinger` WT-550); Boat pirates are the beach types (their old sprite was the tg pirate costume).
- Faction pirates in ruins and contracts are the same types that crew NPC ships and board in pods: `/mob/living/carbon/human/npc/faction_pirate/<silverscale|skeleton|grey|lustrous|interdyne|irs|medieval>/<melee|ranged|captain|boss>` (`npc_ships/code/faction_pirates/faction_pirate_humans.dm`; captains elite 0.8, bosses 0.6). Not under `/npc/ruin`: the shared base does the ruin jobs itself (planet alliance, contract cash through `npc_payout_mission`, `npc_home_zone()` for loot). Without a crew they run the pirate controller alone and call `PIRATE_BARK_SPOT` when they pick a target; a crew calls its own. Merged from phase C's `ruin/faction_pirate` copy on 2026-11-08.
- Root behaviour (`ruin_npc_base.dm`): joins the planet's native alliance (`should_inherit_planetary_faction()` TRUE, re-added after a mapped faction replaces the list); a `"spot"` bark (`RUIN_NPC_BARK_SPOT`, element `human_npc_spot_bark` on `COMSIG_AI_BLACKBOARD_KEY_SET(BB_BASIC_MOB_CURRENT_TARGET)`, once per new target); `npc_payout_mission` (weakref) gates a kill-contract target's death cash through `claim_boss_cash()`; `npc_home_zone()` = context zone, else the order's zone (`npc_dressed_zone`), else the turf's.
- Zone tables (`/datum/human_npc_outfit_table/ruin/...`): green = the trooper's corpse look, yellow + armour vest, red + helmet and a medipen (pocket, belt or bag). The weapon ladder lives in the tables: Syndicate SMG/shotgun and the pilots' SMG are Makarovs outside red, the sword guard a knife in green; stormtrooper tables ignore rank and pick by zone. Syndicate cold layer `/datum/human_npc_layer/cold/coat/syndicate` replaces the suit with the Syndicate explorer suit on cold sites; hermits' survivor suits are warm already (base cold layer adds hat, scarf, boots). Faction pirates use the pirate outfits on their faction's species (`npc_look` = faction corpse spawner): `npc_outfit_table` by `crew_role` and rank, the sealed `boarding_outfit_table` for pod boarders, and their faction table's space suit in vacuum.
- Designed drops: Russians a kitchen knife / Nagant; faction pirates the basic mobs' rolls (`npc_roll_death_loot()`: `loot_pool`, `rare_loot_pool` rolled at spawn by `npc_ladder_red_drop()`, `pirate_roll_ladder_weapon(zone)` for rank and file, captains' zone blade, one odds-and-ends pick from `random_loot_2`) and cash 300 melee / 25 gunner / 1000 captain / 3000 boss. Everything else drops nothing: trooper and hermit corpse clothing is gear now (D3).
- Spawning: maps place `/obj/effect/spawner/human_npc/ruin/<family>` (`ruin_npc_spawners.dm`); the base spawner gained `npc_name` and `npc_faction` (mapped camp sides like `"adobe"`/`"saloon"`). `spawn_npc_in_zone_or_queue()` queues human types from planet population (`SSplanet_mobs`), biome terrain, `PlanetGenerator` and zone markers. Beach barrels (`/obj/structure/spawner/cave/beach`, tg spawner component) build one directly per 30 s.
- Maps: all Voidcrew ruins, the caravan ambush's four derelict shuttles (copied to `_maps/voidcrew/shuttles/ruin_*.dmm`, templates redirected by `prefix`), and `ship_hightide.dmm` (not modular, so no preview). The mafia club lieutenants are phase D's (now human NPCs, [[modules/bounties]]).
- Missions: `kill_named` queues a human target (`quarry_order`, cancelled on `deactivate()`), names it, tracks it in `on_quarry_built()`; guards queue untracked. `kill_count` counts the basic faction pirates (`mob_base_types`) or any human NPC with `FACTION_PIRATE` (ruin pirates and ship crews alike, `counts_victim()`), once per body (`counted_kills`); zone gate in `kill_zone_counts()`. `wipe_camp` queues human poachers (`pending_poachers`, head count from the start, failed orders dropped by `check_pending_poachers()`).
- Removed: `/mob/living/simple_animal/hostile/asteroid/hermit` (and its HV-9 corpse hooks, its `npc_blood` entry and its freeze-list entries), the basic beach and boat pirates (`hostile/pirate.dm`). Also PI-28 (lich bolt and codex recoil toxin no longer `forced`; the mirage stings the active arm) and PI-29 (cave bite hits the active hand through the gloves' melee armour).
- Tests: `voidcrew_human_npcs_ruins.dm` (families dress, arm and lock in every zone; ladder; faction pirate loot once; spawner name/faction; queue helper; suppression once per body; kill contract queue, payout and cancel; poacher squad; no trooper/hermit left in Voidcrew maps; shuttle redirects).

### Phase E1: prison, outpost and ambient NPCs, NT customs (branch `hn/e1-prison-ambient`)

Compiled (normal and CI builds), unit tests rewritten but not run, nothing playtested (2026-11-08).

**Prison wing** (`voidcrew/modules/player_outposts/outpost_prison*.dm`, see [[modules/player_outposts]]):
- `/mob/living/carbon/human/npc/outpost_prisoner` (ordinary and bounty prisoners, caught bosses, the kingpin): `npc_gear_locked = FALSE` (OC-11: jumpsuits, contraband and shivs are ordinary items), spares anyone down. Random base looks; grime is a colour on the real jumpsuit (`/obj/item/clothing/under/rank/prisoner/outpost`).
- `/mob/living/carbon/human/npc/outpost_prison_guard`: locked kit (blueshirt vest and helmet, a loaded stun baton on the belt, a bruise pack). OC-2: real crit and death; in crit the corrections service medevacs the real body after 10 s, a dead guard's body is collected after a minute, from wherever it lies (a bag, a locker), wages stop while down, the record sends the same face back after 10 minutes; a death is logged with the killer and announced when a visitor did it. Self-treatment (`patch_up`) with their own pack, then the wing's first-aid kit. Bad air recalls them for a minute.
- `/mob/living/carbon/human/npc/outpost_kessler_staff` (`/researcher`, `/agent`), OC-3: real bodies; the first damaging hit gets "I'm leaving!" and the beam 2 s later; killed on a visit, an angry log and a 90-120 minute wait; agents fire a real chloral hydrate dart.
- Real states everywhere: "beaten" is tg crit, stamcrit, knockdown or lying down; fights are real punches and real shivs (a loser yields by resting); tg handcuffs (members-only cuffing on `COMSIG_CARBON_CUFF_ATTEMPTED`; the Ghost works free with `cuff_resist()`); revival works and the death stays on the books; tg pulling; turret pass-through deleted (the turret still chooses whom to shoot and forces a disabler on prisoners). Built one at a time with `new`, not through the spawn queue.
- Q3: `outpost_prison_breach.dm` places one emergency locker (4 masks, 4 tanks) per 60 cell-block tiles when the wing is laid out; a prisoner in bad air walks to one, puts on a mask and tank and opens internals; `npc_update_internals()` shuts it again in good air.
- Helpers in `outpost_prison_npc_bodies.dm`: `outpost_prison_npc_hit()` (blows through real hands), saved guard faces, `set_prison_pace()` (walk and run intent instead of basic-mob speed).

**Ambient NPCs** (`voidcrew/modules/ambient_npcs/`): `/mob/living/carbon/human/npc/ambient_npc` and subtypes; `/mob/living/carbon/human/npc/mission_survivor` (rescue missions).
- One face for life: `/datum/outpost_npc_look` (`outpost_npc_looks.dm`) stores gender, skin tone, hair and facial hair styles and colours and eye colour; the NPC wears it idle, working, holding something and dead; strays coming back carry name, outfit and a copy of the face. Held and work looks are real items in hand (tools come off the body and go back; props are locked and deleted when put down; the drink glass is unlocked). The old appearance-cache procs stay for bounty code.
- AM-1: zone-band health deleted; planet families dress from outfit tables by band. AM-2: an escape subtree resists grabs, carries, cuffs, fire, containers and wrong buckles; teleports refused only alive and only at an outpost; bodies can be dragged, bagged and operated on. AM-3: no immunity traits; lifeboat crew and the rescue survivor wear a real softsuit, helmet, mask and tank (jet harness for the lifeboat crew). AM-4: no godmode fade; vanish only conscious, free, and on the exit or unwatched. AM-5: real drinking through the glass, stages from tg drunkenness, real sleep; a forced vomit at drunkenness 51 (TRAIT_NOHUNGER blocks tg's own); hidden toxin counts as violence at the outpost. AM-7 real resting and Sleeping. AM-8 real cleaver, spear, pickaxe, bat; spear throws are tg throws, the landed spear only its camp picks up. AM-10 the survivor's follow controller. AM-16 cash, loot and `COMSIG_AMBIENT_NPC_DIED` once. AM-18 (N9): bodies follow the base corpse sweep (5 minutes at an outpost, never for ship deckhands, the default elsewhere). AM-19 empty hand talks only while up. AM-20 the dancer's tg `*scream`.
- The pack pony stays a basic animal. Caravan ambushers are human faction pirates; fishers look for the human ruin pirates.

**NT customs** (`npc_ships/code/faction_pirates/nt_patrol.dm`, see [[modules/npc_ships]]): `/mob/living/carbon/human/npc/faction_pirate/nt_customs/<officer|inspector|sergeant|director>`, on the pirate crew AI, faction `ROLE_DEATHSQUAD`, looks from tg's Nanotrasen trooper corpse spawners, the basic mobs' zone ladder in the outfit table (M1911 outside red; WT-550 and rifle in red), CentCom ID cards locked. Crew drop nothing; the Director drops his e-gun, baton and 2,000 cr.

**Traders and checkpoint guards** were invulnerable basic-mob fixtures (OC-1). On the outpost-police branch they are `/mob/living/carbon/human/npc/ambient_npc/outpost/trader` (guards a subtype) and killable; the security squad, morgue crews and janitors are ambient outpost subtypes too. See [[modules/outpost_police]].

**Base follow-ups** (in the sections above): internals follow the air, queued orders recheck their spot, spawners keep their dir (and the 14 dir edits phase C's map swap dropped are restored), the abstract spawner is quiet, the strip menu shows non-gear only, crewless faction pirates surrender by family and keep near home, captains pocket the ship key.

### Phase E2: experiments, events, the corpse layer (branch `hn/e2-experiments-cleanup`)

**Experiment subjects** (`voidcrew/modules/player_outposts/outpost_prison_experiment_forms.dm`). A serum form is `/datum/component/outpost_experiment_form/{hulk,fly,nightmare}` on a human body, so it can go on the prisoner's own body once prisoners are human NPCs (phase E1). `outpost_experiment_turn(body, form, prison, personality)` adds it and `change_body()` does the change once: tells off, the form's biology, the prisoner's name kept (tg nightmares rename), faction `FACTION_OUTPOST_EXPERIMENT`, toughness by `set_npc_toughness()` (hulk 0.6, nightmare 0.8, fly 1; no per-player health, EX-4), and a new AI (`/datum/ai_controller/basic_controller/human_npc/outpost_experiment`, `/fly`).
- Hulk: `dna.add_mutation(/datum/mutation/hulk)` and `/gigantism` (a non-human body is made human first; tg's hulk gene is human-only). tg drops the gene when the body falls below crit, and `SIGNAL_REMOVETRAIT(TRAIT_HULK)` gives the "spent" line. Its punches are tg's hulk punches; `on_punch()` (`COMSIG_LIVING_EARLY_UNARMED_ATTACK`) knocks a standing prisoner flat or throws someone a tick later. Walls by tg's hulk smash (AI-chosen, only `can_break()` interior walls), doors by `force_door()`, furniture by `smash()`. Charge: `/datum/action/cooldown/mob_cooldown/charge/basic_charge/outpost_hulk`.
- Fly: `set_species(/datum/species/fly)` (tg's flyswatter weakness and fly stomach, which throws up what it eats) and a Slipwire (OC-6) through `npc_install_cyberware()`, which burns out at death. No flight: tg wings only fly with a client. Darts by `outpost_fly_dart`, eats real food by `outpost_fly_eat` (pick up, use on itself out of combat mode).
- Nightmare: `set_species(/datum/species/shadow/nightmare)` (its brain dodges shots in the dark, nyxosynthesis heals and burns, a flash sears it, its heart grows the light eater). The species drops the jumpsuit and shoes. Keeps the jaunt ability (ripple, lunge through armour).
- EX-7: `outpost_experiment_ability_hit()` (in `outpost_prison_creatures.dm`): a body zone, `run_armor_check()`, wounds allowed. Used by the charge and the lunge.
- Kessler (EX-1 to EX-3, EX-15, OC-3; `outpost_prison_experiments.dm`): `outpost_experiment_down_state()` reads tg state (dead; floored = crit, stamcrit, asleep; held = cuffed or asleep; subdued = floored and held). `creatures_tick()` polls live forms once a second; death comes through `COMSIG_LIVING_DEATH`. Down, the creature waits `OUTPOST_EXPERIMENT_PICKUP`; `kessler_collect()` re-reads the state (got up: loose again, `experiment_creature_back_up()`), sends the team (`outpost_kessler_team()`, tranquilise FALSE) and fires a real chloral hydrate dart (`outpost_kessler_dart()`) at a living one; `kessler_finish_collect()` pays if still down and calls `kessler_take()`: the transporter (immobilised, AI off, no godmode, the crew's cuffs dropped). A dead creature pays its bonus at death; one taken alive at collection, by the state at pickup. Contained when nothing is loose or down alive (`experiment_check_contained()`). Recoveries off the outpost and called-off experiments use `kessler_take()` directly.
- Bridge until E1: a basic prisoner can't take a gene, so `outpost_experiment_subject_body()` builds `/mob/living/carbon/human/npc/outpost_experiment_subject` dressed as them and deletes the basic prisoner (the old roster path). With human prisoners the subject is its own body and the lead must remove it from the roster another way.
- Changeling host (EX-8): a carbon host carries `/obj/item/organ/body_egg/outpost_specimen` (cut out by surgery: the specimen is lost), lies down with `set_resting()` and real `Knockdown()`, and heaves with tg `vomit()`. A basic host keeps the trait collapse until E1.
- The horror stays a basic mob (OC-4); its absorb now kills, then tg's `Drain()` on a carbon (EX-13: husk and bad DNA).

**Events** (PI-24): the portal storm (`dynamic_events/events/portal_storm.dm`) sends `ruin/trooper/syndicate/commando`, `/commando/gunner` and a `stormtrooper/sword` boss through `spawn_human_npc()` (portal flash on build); shuttle loans (`cargo/shipping/_shuttle_loan.dm`) use `spawn_npc_in_zone_or_queue()` with `ruin/trooper/syndicate/gunner/infiltrator` (suppressed Makarov) and the ruin Russians.

**Corpse layer deleted** (HV-6, HV-8 to HV-11): see [[modules/hyperviolence]]. `hv_death_throes()` now lives in `hyperviolence/_core.dm`. PL-3: tg's `trooper.dm` and `pirate.dm` are upstream again (no static-sprite gate, the pirate swashbuckler's esword loot is back; nothing in Voidcrew places one).

### What differs from a player (the only deviations)

- Dormancy (performance). `Life()` returns before `..()` while no player is on the z-level, alive or dead (the AI uses the same test). Paused: bleeding, wounds, organs, metabolism, breathing, temperature, pressure, crit oxygen loss, healing, disease. Not paused: stamina recovery (a timer), status effects, rot. A corpse that wakes catches up the organ decay it slept through in one `handle_organs()` call, so the defib window matches a player's; its body temperature is not caught up.
- No mood datum; `TRAIT_NOHUNGER`.
- D3: kit can't be stripped, dropped or disarmed; cuffed and paralysed NPCs keep holding their weapon (their hands are blocked). tg's shove message still says "drops the X" when the drop is refused.
- D4: regular NPCs never land aimed crits; only bosses execute (OC-9).
- D3 in practice: a cuffed, paralysed or soft-crit NPC keeps holding its weapon where a player would drop it (the drop is refused). A surrendering NPC holsters what it can first.
- Weather (`code/datums/weather/weather.dm`, `code/controllers/subsystem/weather.dm`, marked) skips mindless mobs; awake human NPCs are let in through `human_npc_weathered()`.

### Corpses

Dead NPCs keep their gore (they are humans). `SShuman_npcs` sweeps tracked corpses every 30 s and deletes, at most 2 per fire, any dead past `npc_corpse_lifetime` with no client mob within 10 tiles and not dragged, carried or buckled, together with the limbs and organs it lost that lie unwatched on the floor. Revival removes it from the list. Checkpoints only save `/obj` on hull tiles (`outpost_checkpoint_snapshot.dm`), so mobs and their gear are never captured; the ship saves module isn't on this branch.

### Other systems changed for human NPCs

- Hull defense turrets (`voidcrew/machinery/ship_defense_turret.dm`) shoot human NPCs as boarders; people stay exempt (client, mind, other carbons).
- `pirate_crew_can_enlist()` (`pirate_crew.dm`) accepts human NPCs, and `check_members()` no longer skips them. Since phase B human members shoot through `/datum/pirate_gun_handling` and breach doors themselves (`pirate_crew_human.dm`); the `pirate_gun` component is gone. See [[modules/npc_ships]].
- Hyperviolence: `hv_can_land_aimed_crits()` gates crits and executions (D4); executions are a real boosted shot (see [[modules/hyperviolence]]).

## Performance

Measured 2026-11-08 with the harness's dormancy mode (`-DHUMAN_NPC_SPIKE_HARNESS`, world param `spike_mode=dormancy`), 100 sample laser gunners, one clientless world. ms of server time per second, Mobs subsystem:
- baseline 1.03; dormant 1.07 (0 Life passes); awake, no target 6.95 (0.5 Life passes per NPC per second) plus about 5.8 for the AI subsystems;
- 100 corpses, no player on z: 1.02 (0 passes); with a player on z: 6.86 (dead NPCs run Life like a player's corpse, about 58 µs/s each, so decay is real).
- Organ decay catch-up confirmed: a corpse's brain went from 0.22 to 7.99 damage across 40 s asleep and 30 s awake.
- Spawn spike data and the trooper comparison: scratchpad `human-npc-spike.md`.

## Key files

- `voidcrew/modules/human_npcs/human_npc.dm` — the body, dormancy, dressing, death, cyberware, corpses
- `voidcrew/modules/human_npcs/human_npc_gear.dm` — D3 gear lock and its exception lists
- `voidcrew/modules/human_npcs/human_npc_ai.dm` — controller, subtrees, behaviours, weapon helpers
- `voidcrew/modules/human_npcs/human_npc_barks.dm` — voices, the reactions element, death throes (N3, HV-21)
- `voidcrew/modules/human_npcs/human_npc_surrender.dm` — surrender rules, subtree, `npc_surrender()` (N2)
- `voidcrew/modules/human_npcs/human_npc_soft_crit.dm` — soft-crit branch and the shared run check (N5)
- `voidcrew/modules/human_npcs/human_npc_states.dm` — `human_npc_out_of_fight()` (N4), walking out (N8)
- `voidcrew/modules/human_npcs/human_npc_combat_sense.dm` — combat sense rules, subtree, component, `human_npc_find_cover()` (unmerged)
- `voidcrew/modules/human_npcs/human_npc_outfits.dm` — outfit tables, site detection and layers (N7)
- `voidcrew/modules/human_npcs/human_npc_outfits_pirates.dm` — pirate faction outfits and tables (the faction pirates' boarding tables and role pick are in `npc_ships/code/faction_pirates/faction_pirate_humans.dm`)
- `voidcrew/modules/human_npcs/human_npc_spawning.dm` — `spawn_human_npc()`, `SShuman_npcs`, map spawner, corpse sweep
- `voidcrew/modules/human_npcs/human_npc_samples.dm` — sample types and outfits (gunner, laser, swashbuckler, spacer, elite, thug, raider), a sample voice, surrender rules and zone table
- `voidcrew/modules/human_npcs/human_npc_admin.dm` — Spawn Human NPCs verb
- `voidcrew/modules/human_npcs/human_npc_spike_harness.dm` — measurement harness, compiled only with `-DHUMAN_NPC_SPIKE_HARNESS`
- `voidcrew/modules/human_npcs/ruins/` — phase C: `ruin_npc_base.dm` (root, spot bark, queue helper, shuttle redirects), `ruin_npc_troopers.dm` (also the E2 infiltrator), `ruin_npc_hermits.dm`, `ruin_npc_spawners.dm`
- `voidcrew/modules/player_outposts/outpost_prison_experiment_forms.dm` — phase E2: serum forms on human bodies, their AI, the bridge subject body
- `voidcrew/_DEFINES/human_npcs.dm` — ranks, traits, blackboard keys, tunables (not visible to unit tests)
- `voidcrew/modules/unit_tests/voidcrew_human_npcs.dm`, `voidcrew_human_npcs_shared.dm` — tests
- Also changed for A2: `voidcrew/modules/npc_scaling/zone_profiles.dm` (`set_npc_zone_health()` and `resize_npc_zone_health()` stack-trace and refuse on any carbon, PI-1), `voidcrew/machinery/ship_defense_turret.dm` (skips anyone out of the fight)

## Related systems

- [[modules/hyperviolence]] — the gore; its corpse layer is deleted in phase E once every humanoid NPC is a human.
- [[modules/outpost_police]] — outpost security officers, killable traders and gate guards, morgue crews and janitors built on this base (ambient outpost subtypes with stealth patrol brains).
- [[modules/npc_ships]] — pirate crews (PR #500) run on this base since phase B; their faction pirate types are the ones ruins and contracts use.
- [[modules/cyberware]] — NPC chrome works, then burns out to scrap. On the unmerged bounty port, bounty NPCs fire their implants through `Trigger()` after a tell ([[modules/bounties]]).

## Status & known issues

- Status: `alpha`. Phases A, A2, B, C, E1 and E2 compiled (normal and CI builds); unit tests written but run by the lead; nothing playtested.
- E1/E2 merged (2026-11-08): E2's bridge body is gone; the serum turns the prisoner's own body (`transform_subject()` calls `stand_down_for_experiment()` and `forget()`), a turned body no longer counts as an inmate (`experiment_turned`, `is_outpost_prisoner()`), and the changeling host's basic trait path is gone. Two Kessler darts exist: E2's `outpost_kessler_dart()` (a dart fired from a tile beside the creature at collection) and E1's agent firing its own syringe gun (`tranquilise = TRUE`); unify later.
- [ ] E1: prisoners are human bodies with sellable organs; a wing owner can kill one, carry the body out, sell the organs and get a fresh prisoner in 60-120 s. Owner call (fine deaths in custody, collect the body, or longer refills).
- [ ] Build trap, cause found: the "<name>: invalid variable" CI failures on a `var/static` in unrelated upstream files (leaper_abilities.dm, legionnaire.dm, disposal holder.dm) are BYOND's broken variable id 65535, not a size limit; PR #509 is past that id in the test builds. The fix is `__byond_var_id_padding.dm` on branch `fix/dm-var-id-padding` (worktree `tg-voidcrew-varpad`, not merged yet, and not in #509 or the bounty port). Until it lands, see the kit's `skills/voidcrew-traps/references/testing-and-builds.md` for how to move the count.
- [ ] E1: prisoners and guards have no soft-crit behaviour yet; the prisoner "sleeping" activity is still a flag.
- [ ] E1: planet camps build up to six humans at once on arrival (about 66 ms), not through the queue.
- [ ] Hot sites (lava) aren't detected; there is no fire-suit layer.
- [ ] The cold layer only fills empty slots (and swaps shoes): an armour vest stays, so an NPC in a vest on an ice planet is only partly covered. Ice-planet tables should bring their own cold outfits.
- [ ] Space suits from the vacuum layer slow most families (EVA and syndicate suits have slowdown 1; pirate suits 0).
- [ ] The IRS enforcer's telescopic baton is a real tg baton now: it knocks players down. Balance call, still open after phase B.
- [ ] NPC executions are still an accident of aim (a boss's point-blank head click); OC-9 wants a deliberate, telegraphed choice. Phase B/D.
- [ ] Only the bounty families (phase D, [[modules/bounties]]) answer a cuff attempt (defaults 1.4: step away or fight); other families don't yet.
- [ ] Batons, disablers, pax and sedatives work on NPCs as on players; that may make them easy. Tune with armour, not body exemptions.
- [ ] Fights last 4-5x longer than against troopers (spike).
- [ ] Organ export of corpses (about 160 cr a body, more for lizard and cat tails) as with today's trooper corpses.
- [ ] Living NPCs' organs can be harvested by surgery like players'.
- [ ] Map packing: dormancy and AI wake on any client on the z-level, not per tenant.
- [ ] Code that treats any `ishuman()` without a client check as a person (`GLOB.human_list` loops in a few voidcrew modules) will see NPCs.
- [ ] Phase C: hermit corpses no longer give survivor suits (cargo export 1000 + 300 cr each, speed -0.3); with D3 the wasteland loses that faucet and the suit is left in one ruin map. Trooper corpses no longer give armour vests, helmets, insulated combat gloves or chameleon IDs. Owner/balance call.
- [ ] After E1 nothing in the game places the basic faction pirate types (`faction_pirate_mobs.dm`, `faction_pirate_bosses.dm`, their finisher hookups in `finisher_users.dm`); only tests and dead code paths use them (`voidcrew_planetary_factions.dm`, `voidcrew_missions.dm` and `voidcrew_mission_console_rewards.dm` mission_rewind_test boss, `voidcrew_hv_finishers.dm`, `voidcrew_npc_boarding_docking.dm`, the two turret targeting tests, `voidcrew_pirate_crew_human.dm` suppression, `voidcrew_npc_zone_profiles.dm`; code: `zone_profiles.dm` elite lists, `missions/objectives/combat.dm` kill counts, `pirate_crew.dm:92`, `boarding_pod.dm` basic boss branch, `weapon_drops.dm` ladder). Delete once those tests move to the human types. Traders and checkpoint guards stay basic by design (OC-1) until the outpost-police branch (`modules/outpost_police`) merges, which makes them human NPCs.
- [ ] Phase E2: the experiment forms are written for human bodies but a basic prisoner still needs the bridge body; once E1's human prisoners land, `transform_subject()` must take the prisoner off the roster without deleting the body, prisoner code must stand down on a body with a form, and typed `/mob/living/basic/outpost_prisoner` vars in the forms and experiment files need E1's rename.
- [ ] Phase E2: tg's upstream portal storm and shuttle loan (`code/modules/events/`) still name basic troopers; whether tg's own event controls can fire in Voidcrew was not checked.
- [ ] Phase C: suppression now counts any human pirate (`FACTION_PIRATE`), including tg's stock ruin pirates, which the basic version didn't.
- [ ] Phase C: beach barrels respawn two beach pirates every 30 s while players are present; their corpses carry exportable organs (as the basic corpse swap did).
- Last meaningful change: 2026-11-08

## Test-fix notes (2026-11-08)

- Bounty criminals hear cuffs by overriding tg's `on_restrained_trait_gain/loss` and calling the parent. Registering `SIGNAL_ADDTRAIT(TRAIT_RESTRAINED)` on the mob itself replaced tg's handlers, so cuffed criminals never had their hands blocked.
- Human NPCs have no mood datum. tg mood reads they can reach are guarded with one-line `VOIDCREW EDIT CHANGE`s: drunk, eigenstasium, balloon mallet, hypnosis vulnerability, empath examine, Wellcheers, inverse happiness.
- Two-handed weapons count by their wielded force (`human_npc_melee_force()`), and the NPC makes the weapon's hand active before wielding. An NPC's own tool goes back to the slot it came from.
- Vacuum NPCs stay unsealed only if they resist both low pressure and cold. Silverscale and lustrous don't breathe but still freeze, so they get a suit.
- Prison: `outpost_prison_bruise()` / `outpost_prison_set_health()` set health exactly over the limbs (limbs count 0.75); emergency lockers stock at placement; `patrol_melee_attack()` lets human patrollers hit doors and closets; prisoners' `held_item` follows tg catches and hand-overs; getting up re-checks drag resistance.
- Bounties: `body_match()` copies the fugitive's chrome onto its decoys, so they share its pace and dodge; the Heavy fires its L6 from either hand; admin "force downed" sizes its blows to the body.
- Test pitfalls: `adjustBruteLoss` spreads over limbs at 0.75, so put exact damage on the chest; 50+ oxygen damage knocks a carbon out (use toxin for soft crit); `ClickOn` drops a second click in the same tick; tg get-up takes a second.

## Ideas / future work

- Self-treatment while conscious (N6: bruise packs, stimulants) can reuse `human_npc_treat_self`, which handles medipens today.
- Crawling to real cover instead of just away.

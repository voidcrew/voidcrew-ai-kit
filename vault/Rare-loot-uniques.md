# Rare Loot Uniques — design catalog

**Status:** IMPLEMENTED (2026-07-17). All 9 themes live in `voidcrew/modules/loot/uniques/<theme>.dm` (in `tgstation.dme`), wired into the `rare_loot_*` tables at weight ~4 beside 2-3 surviving stock entries. `TRAIT_NO_REPLICATE` lives in `voidcrew/_DEFINES/loot.dm`; the Helios pattern stamp is its consumer. Nothing playtested yet — all numbers are first-pass.

**2026-07-21 update ([[Loot-audit]] § 0):** tables moved from `zone_loot.dm` to the theme datums in `voidcrew/modules/loot/themes/<theme>.dm`. The wardrobe line is now REACHABLE — three couturier's trunks are mapped (spacehotel, film_studio, vaporwave), closing the audit's § 3.1 dead-content finding. Caches roll without replacement, so "unique" is now genuinely unique **per cache**; a reachability unit test (`code/modules/unit_tests/voidcrew_loot.dm`) keeps every unique obtainable from some placed rare cache.

**Implementation notes / deviations worth knowing (full detail in each file's doc comments):**
- Typepaths mostly nest under sprite-donor parents (e.g. Housecall = `revolver/c38/housecall`, compass = `pinpointer/old_hands_compass`, Vow = `neck/beads/vow_ring`) rather than the flat paths below — no new sprites exist, everything reuses shipped DMIs.
- Sprite mismatches to revisit when a sprite pipeline exists: censer (mining lantern), night sister's watch (stethoscope), Fence's eye (eyepatch), stage presence (pirate captain hat), longwalk rig (jump boots), Vow rings (neck beads — no ring slot exists), third hand kit (lockbox).
- Static cuff shows cosmetic camera static only (per-viewer feeds are impossible); the real half is anti-track + AI HUD hiding. Second Shadow's dodge direction is random (no mid-signal prompt possible). Chronal splint is a glove (no wrist slot). Winterkiss grants 1-min re-application immunity after stasis ends (anti-grief). Lunch pail's buff is TRAIT_QUICK_BUILD (narrower than "all construction/repair"). Triage pen streams vitals to holder via chat (no new HUD icons). The Occasion spawns its matched top hat alongside itself.

**Scope:** unique items to replace/supplement the `rare_loot_green/yellow/red` tables in `voidcrew/modules/loot/zone_loot.dm`. Normal tables untouched.

Design rules used:
- Every item has a unique *mechanic* (proc override, signal hook, status effect, ability), not a stat bump.
- Rare green = "nice find," rare yellow = build-around, rare red = round-changing.
- Flavor voice matches the cache descriptions: dry, worn-in, understated.
- Nothing here is antag gear; these are found-in-the-world prizes.

Weights are a suggestion: uniques sit alongside 1–2 of the existing rare-table entries so a rare cache isn't *guaranteed* a unique (keeps them stories, not entitlements). Suggested: uniques at weight 3–5 next to existing entries at 6–8.

---

## SYNDICATE — reinforced syndicate cache

### Green
**"Ferryman" listening coin** — `/obj/item/listening_coin`
*A worn credit-chit with a hairline seam. It's heavier than it should be.*
Plant it (table, locker, someone's pocket). Local speech near the coin relays to a private encryption channel keyed to the paired earpiece it ships with. Close-range examine (adjacent, 2s do_after) reveals and burns it.
*Impl:* hidden `/obj/item/radio` internals, `Hear()` override, broadcast on a bespoke frequency; `examinate` signal hook for discovery.

**Courier's palm** — `/obj/item/clothing/gloves/courier` (single glove, fits either hand)
*One thin glove, kid leather, fingertips shiny with use. The other one is wherever the courier is.*
While worn, your strip/plant/pickpocket attempts on a target's pockets and hands are instant and produce no warning message. 30-second internal cooldown; the glove clicks its knuckles when it's ready again.
*Impl:* signal hook on strip-time calculation (`COMSIG_ITEM_PRE_STRIPPED` / strippable element), zeroing `do_after` + suppressing the to_chat warning while off cooldown.

### Yellow
**Static cuff** — `/obj/item/static_cuff`
*A wrist unit with no branding and one switch. The switch position is labeled in grease pencil: NO.*
Toggle: while active, any camera that can see you shows static and AI tracking on you fails. Runs ~4 minutes on an internal cell, recharges slowly while off. Doesn't hide you from people — just the wallpaper.
*Impl:* proximity loop marking cameras in view with the existing EMP-static effect; `can_track()` override via a trait on the wearer.

**"Housecall"** — `/obj/item/gun/ballistic/revolver/housecall`
*An integrally-suppressed .38 with a doctor's-bag handle. For patients who talk too much.*
Quiet as a stapler. Rounds carry a subdermal anesthetic: targets hit cannot speak, shout, or scream for 15 seconds (radio included). Modest damage. Comes with 12 bespoke rounds; when they're gone, they're gone.
*Impl:* projectile subtype applying a mute status effect (`TRAIT_MUTE` timed); `fire_sound` nulled, suppressed = TRUE.

### Red
**Second Shadow** — `/obj/item/clothing/suit/hooded/second_shadow`
*A cloak the color of a corridor at 3 AM. It moves a half-second after you do.*
Worn with hood up: the first disabling hit (stun, knockdown, crit-threshold hit) every 3 minutes is intercepted — a holographic decoy of you takes the blow where you stood, and you go invisible for 3 seconds and slip one tile in a direction of your choosing. Attackers see themselves hit *you*.
*Impl:* signal hooks on `COMSIG_LIVING_STATUS_KNOCKDOWN`/incoming damage; spawn `/obj/effect/dummy` with wearer's appearance; brief `alpha = 0` + `TRAIT_UNKNOWN`.

**"Understudy"** — `/obj/item/knife/understudy`
*A chameleon-finish knife that never has fingerprints on it, including yours.*
A solid combat knife. When you down or kill someone with it, you may (within 10 seconds) "take their part": copy their full appearance, worn-outfit look, name, and voice for 10 minutes. One performance at a time; taking a new face ends the old one.
*Impl:* on-kill/knockdown signal from the knife; appearance copy via existing chameleon/`copy_appearance` helpers + temporary `real_name`/voice override with a timed status effect.

---

## RESEARCH — priority specimen cache

### Green
**Calibration prism** — `/obj/item/clothing/glasses/calibration_prism`
*Lab glasses with a wedge of doped crystal where the left lens should be. Property of E.E.A. — return if found, please.*
Examine any reagent container to see its exact contents and volumes. Cloaked, invisible, or phased things shimmer at the edge of the lens — you can't target them, but you know they're there.
*Impl:* examine signal hook for reagent readout; `see_invisible` bump + a render plane tweak for the shimmer.

**Annex notebook, vol. IX** — `/obj/item/annex_notebook`
*A lab notebook in three different handwritings. The third one was in a hurry.*
Use on any machine: prints its full parts manifest, and one random component upgrades itself a tier (the notes explain a modification the manufacturer never approved). Three legible pages; then it's just a diary.
*Impl:* iterate `component_parts`, swap one `/obj/item/stock_parts` for its next-tier type, `RefreshParts()`. Charge counter.

### Yellow
**Entangled pair** — `/obj/item/reagent_containers/cup/beaker/entangled` (spawns as a linked set)
*Two beakers, serial numbers identical. The manual says not to separate them. There is no manual.*
Whatever is poured into one beaker instantly exists in the other instead — any distance, any z-level. Remote chemistry: dose a patient two decks away, feed a distant IV, or leave one somewhere very unwise.
*Impl:* `reagents.trans_to` intercept on `on_reagent_change` — contents teleport to the twin if it has room; weakref pairing.

**Displacer fork** — `/obj/item/displacer_fork`
*A tuning fork machined from something that hums back.*
Strike it (use in hand): you swap positions with the nearest mob or movable object in the direction you're facing, up to 5 tiles. Both ends of the swap are briefly dizzy. 20-second cooldown, walls don't matter, the fork doesn't care.
*Impl:* `do_teleport`-free direct `forceMove` swap along `get_step` ray; dizziness status effect; balance valve = cooldown + facing requirement.

### Red
**Chronal splint** — `/obj/item/chronal_splint`
*A wrist brace of overlapping brass leaves, ticking very slightly out of sync with the room.*
Wear it. The splint continuously remembers where and what you were ten seconds ago. The moment you enter hard crit or die, it disagrees with the present: your body snaps back to that position and condition. Then it cracks in half. One rewind per splint.
*Impl:* ring buffer of (turf, health/damage snapshot, blood, stamina) sampled every 2s via processing; trigger on `COMSIG_MOB_STATCHANGE`; restore + `qdel(src)`.

**Eventide courier coat** — `/obj/item/clothing/suit/eventide_courier`
*A lab coat with one inside pocket the tailor refuses to discuss.*
The inside pocket holds exactly one object of any size. A crate. A body. A gibtonite boulder. The coat weighs the same either way. Retrieval is a 2-second rummage that produces the object at your feet.
*Impl:* single-slot storage with no `max_w_class` and `big_item` allowance, or a dedicated `contents`-holder with insert/eject verbs; block anchored objects and mobs that are alive-and-unwilling.

---

## PLUNDER — quartermaster's strongbox

### Green
**Cheat's deck** — `/obj/item/toy/cards/deck/cheats`
*Fifty-two cards, all of them marked, none of them consistently.*
Draw a card (30s cooldown): a small, random stroke of luck or misfortune lands on you — a short burst of speed, a dropped coin, a lucky dodge on the next hit, or your shoelaces tied together. Fifty-two draws in the deck, then it's spent. The house edge is real but it's *usually* your house.
*Impl:* weighted effect table (~70% minor boon / 30% minor jinx) of short status effects; draws tracked, deck deletes at zero.

**The bottomless ration** — `/obj/item/reagent_containers/cup/glass/bottle/bottomless_ration`
*A rum bottle with a false bottom that turned out not to be false enough.*
It never runs empty. A swig heals a touch of brute and ignores pain slowdown for 30 seconds — liquid courage, honestly labeled. The second swig inside a minute slurs you; the third makes you a hazard to rigging.
*Impl:* refill-on-empty in `attack_self`/`gulp`; bespoke reagent granting a short `TRAIT_NOSOFTCRIT`-style pain-ignore + stacking drunkenness.

### Yellow
**Marlinspike** — `/obj/item/marlinspike_hook`
*A boarding hook on six meters of braided line. The knots have names.*
Throw it: yanks a target mob or item up to 4 tiles into arm's reach (a person arrives off-balance, briefly staggered). Hook a heavy structure instead and the line pulls *you*. Boarding actions, chasm rescues, and disagreements about who holds the gun.
*Impl:* projectile with `on_hit` doing stepwise pull loop (like the meat hook, tuned down) or self-pull via `throw_at` toward anchored targets.

**Fence's eye** — `/obj/item/clothing/glasses/fences_eye`
*A jeweler's monocle on a chain of five different broken chains.*
Examine anything to see its exact trade-in value at the outpost. Once per 10 minutes, squint ("call the market"): the most valuable item in view glints, visibly, through containers and closed crates.
*Impl:* examine hook querying the trade/export datum price; scan proc iterating view contents by export value, applying a temporary outline filter.

### Red
**"Parley"** — `/obj/item/melee/parley_cutlass`
*A cutlass with a swept guard full of notches. They're not kills. They're confiscations.*
A proper sword — blocks like one. Strike someone's *held weapon* and Parley may twist it out of their grip and into your off-hand (better odds if they're staggered or you just blocked). Its whole philosophy is that the fight ends when only one of you is armed.
*Impl:* `attack` override checking target's active held item; disarm chance rolls on their stagger/stamina; `put_in_hands` on success.

**Dead man's compass** — `/obj/item/deadmans_compass`
*The needle is a splinter of bone. It doesn't point north. It never claimed to.*
The needle points at the most valuable object on your deck (z-level), by trade value. Shake it and it sulks for a moment, then points at the *next* most valuable. It has led everyone who owned it to exactly what they wanted, which explains the previous owners.
*Impl:* periodic scan of z-level export values (cached, throttled); overlay needle via `setDir`/transform pointing at tracked target; shake cycles an index.

**No Quarter** — `/obj/item/gun/ballistic/no_quarter`
*A flintlock hand cannon. The bore is wide enough to be a design statement.*
One shot: it breaches a wall turf outright, or throws a person six tiles with the dignity removed. Reloading takes a full minute at a bench with gunpowder and a metal slug — this is a door key and an argument-ender, not a firearm you *use*.
*Impl:* projectile with high `demolition_mod` + `ex_act`-grade turf damage on wall impact; mob hit applies big `throw_at` + knockdown; bespoke slow craft-reload.

---

## OCCULT — reliquary casket

### Green
**Widow's candle** — `/obj/item/flashlight/flare/candle/widows`
*A squat candle of gray wax. The wick was braided by someone patient.*
Light it beside the dead: the departed may speak one last sentence through the flame — their ghost, if still lingering, gets a single audible say from the candle before the light gutters. People confess to it. Sometimes they name names.
*Impl:* on-lit proximity check for corpses; offer the corpse's ghost (if `client`) a one-shot input → `audible_message` from the candle; then extinguish.

**Pallbearer's gloves** — `/obj/item/clothing/gloves/pallbearer`
*Black cotton gloves, worn thin at the palms. They've carried more than their share.*
The dead weigh nothing to you: dragging or carrying bodies doesn't slow you at all, and a body in your care doesn't rot. Nothing in the stitching explains this and the stitching prefers it that way.
*Impl:* trait negating pull-slowdown for dead mobs; `TRAIT_PRESERVED_ORGANS`-style stasis applied to pulled/carried corpses while worn.

### Yellow
**Censer of the Quiet Parish** — `/obj/item/censer_quiet_parish`
*A brass censer on a short chain, dented in a pattern suggesting it has been used as a censer and also not.*
While it's lit and hanging from your belt, wild fauna won't start a fight with you — they watch, and keep their distance. Strike first, and the parish's patience with you ends for the next 5 minutes. Incense refills from any plant matter.
*Impl:* aura component applying faction-neutrality (`faction` add or retaliate-only AI flag) to simple mobs that target the wearer; harm-intent action breaks it via a timed status effect.

**Confessor's stole** — `/obj/item/clothing/neck/confessor_stole`
*A purple stole gone gray at the fold. It has heard everything and repeats none of it.*
Anyone you hold in an aggressive grab goes quiet inside — pacified, unable to fight, entirely able to talk — until you let go. People say true things in that grip. Not because they must. Because it finally seems easier.
*Impl:* grab-state signal hook applying `TRAIT_PACIFISM` status effect while grabbed by the wearer at aggressive+; drops on release.

### Red
**The Vow** — `/obj/item/vow_ring` (pair)
*Two plain iron rings. The inscriptions inside have worn each other smooth.*
Two willing wearers speak the vow. From then on: each always senses the other — health, direction, distance — and either may, at will, pull the other's fresh wounds onto their own body. Removal requires the other's consent, or a funeral.
*Impl:* paired weakrefs; HUD element for partner vitals; active ability transferring a fraction of partner's recent damage to user (`adjustBruteLoss` mirror w/ cap per activation); `TRAIT_NODROP` unless partner confirms.

**Shepherd's crook** — `/obj/item/shepherds_crook`
*A tall crook of black wood, smooth as a church rail. Flocks are a matter of perspective.*
A firm tap on a hostile beast brings it to your side — it follows, it defends, it stops asking questions. Three conversions held at once; a beast that dies frees its place. Megafauna decline the invitation, firmly.
*Impl:* `attack` override on valid simple-mob targets: faction swap + ai_controller befriend (existing tamed-behavior reuse); cap of 3 via weakref list; megafauna typecheck excluded.

---

## INDUSTRIAL — certified goods cache

### Green
**Helios lunch pail** — `/obj/item/storage/helios_lunch_pail`
*A steel lunchbox, HELIOS-BETNA CANTEEN SERVICES. The thermos has never once been washed.*
Restocks itself every hour: hot coffee, a sandwich, a boiled egg. Finish a full meal from it and the work goes easier — construction, repair, and machine interaction times run 20% faster for a few minutes. The union negotiated hard for this box.
*Impl:* hourly restock timer; food subtypes granting a timed status effect that hooks the do_after speed-multiplier signal for construction-flagged interactions.

**The honest gauge** — `/obj/item/honest_gauge`
*An analyzer with the plastic worn through to the metal. The needle has never been wrong, which cost it three owners.*
On machines: exact part tiers, power draw, and what's underperforming. On walls and floors: integrity, and every pipe and wire inside, no unwrenching, no t-ray timing windows. It just tells you. Some people can't live with that.
*Impl:* combined `machine.examine` deep-report + persistent t-ray-style overlay while held on the wall clicked; no new scanning tech, just merged readouts.

### Yellow
**Slagmaw** — `/obj/item/weldingtool/slagmaw`
*A welding torch rebuilt around an intake hopper. The hopper has teeth marks. Outgoing.*
It doesn't take fuel; it takes *things*. Feed it almost any object and the mass becomes burn time. As a repair tool it's in a class of one: a single pass restores a wall, a window, a hull breach to full.
*Impl:* `attackby` consuming items → fuel by material amount; `reinforced`-grade repair proc restoring turf/structure integrity in one `do_after`.

**Line gauntlet** — `/obj/item/clothing/gloves/line_gauntlet`
*A power-assisted work glove stenciled STATION 6 — DISASSEMBLY. Six was the fast station.*
One firm strike deconstructs a machine or structure — cleanly, into stacked parts and sheets at your feet, at RCD speed with no power cell. It cannot so much as bruise anything alive; the interlock is the one part nobody ever managed to remove.
*Impl:* unarmed-attack signal intercept on `/obj/machinery` & `/obj/structure`: call their `deconstruct(TRUE)` after a short do_after; `attack_hand` on mobs unaffected (interlock = typecheck).

### Red
**Forge-heart** — `/obj/item/stock_parts/power_store/cell/forge_heart`
*A power cell that ticks like a cooling engine block. It has never read below full.*
It never runs dry. Anything you slot it into — a weapon, a MOD suit, an APC — runs forever. But the heart remembers the foundry: it sheds heat, always, and the room slowly learns what August feels like. Portable equipment runs warm in your hands.
*Impl:* `use()` always returns charge / `charge = maxcharge` on tick; processing loop adding heat to the loc's turf air (modest W, real over time); flavor burns at extremes.

**Helios pattern stamp** — `/obj/item/helios_stamp`
*A heavy seal-stamp, FINAL INSPECTION — PASSED. Inspection was apparently very thorough.*
Press it against an item and the stamp memorizes it — one pattern held at a time. Feed the stamp matching raw materials and it strikes a copy, once every five minutes. It will not memorize anything it considers dishonest work: no cells inside, no stored contents, no guns.
*Impl:* store target's typepath + material costs from its `custom_materials`; blacklist (storage contents, cells above tier X, `/obj/item/gun`, unique items via a `NO_REPLICATE` flag — set that flag on every item in this doc); material-fed `new` on cooldown.

---

## MEDICAL — cold-chain pharmacy cache

### Green
**Night sister's watch** — `/obj/item/clothing/neck/night_sisters_watch`
*A fob watch on a chain, the kind nurses pinned upside-down so patients couldn't read their own odds.*
While worn, it chimes — once, softly — whenever someone on your deck drops into crit, and the hands swing to point the way. It has never once chimed for nothing, which is worse, if you think about it.
*Impl:* register to a z-level crit signal (hook `COMSIG_MOB_STATCHANGE` globally, filter by z); to_chat chime + directional hint via `get_dir`.

**Triage pen** — `/obj/item/pen/triage`
*A red grease pencil, chewed at one end. Somebody's system for deciding who goes first.*
Mark a patient (draw on them): their live vitals stream to your PDA, and every med HUD in the sector flags them until they're stable. Three patients marked at once, tops — triage means choosing.
*Impl:* status effect on target broadcasting `health` deltas to a pen-linked PDA app/message stream + med HUD icon override; cap 3 via weakref list.

### Yellow
**Meridian drip** — `/obj/structure/meridian_drip` (folds into a carry item)
*A wheeled IV stand with a chemistry unit where the bag should hang. The Meridian's wards ran short-staffed; the drip did not complain.*
Hook up a patient and it synthesizes what they actually need — the right chem for their worst damage type, in small careful doses, from nothing but power. Slow, tireless, and better bedside manner than most.
*Impl:* processing: read attached mob's damage profile, `reagents.add_reagent` the matched healer at 0.5u/tick with an OD guard; internal cell.

**Hospice blanket** — `/obj/item/hospice_blanket`
*A wool blanket, hospital corners ironed in permanently. Warm the way a hand on your shoulder is warm.*
Tuck a downed patient in: while they stay under it, they don't deteriorate — no bleeding out, no creeping crit — and they mend, slowly. It fixes nothing you couldn't fix. It buys the time you didn't have.
*Impl:* blanket-on-mob applies soft-stasis status effect (halt `handle_crit` deterioration + minor passive heal) that self-removes on movement/removal.

### Red
**The Meridian heart** — `/obj/item/organ/heart/cybernetic/meridian`
*A cybernetic heart, cold-chain crated. The label reads DO NOT INSTALL IN STAFF. The label lost that argument.*
Beats like a top-shelf cybernetic heart. Holds one full defibrillation charge: thirty seconds after its owner dies, it spends it — a jolt from inside, no paddles, no crowd. Recharges over an hour of the owner staying alive, which is the general idea.
*Impl:* on owner death, `addtimer` 30s → internal `defibrillate()` reuse (respect DNR/decapitation checks); cooldown var recharged by `on_life`.

**Winterkiss ampoule** — `/obj/item/reagent_containers/winterkiss`
*A frosted glass ampoule from the bottom drawer of the cold-chain. The name is handwritten. The handwriting is fond.*
One dose drops the subject into hard stasis where they stand — frozen, untouchable, unhurtable, five minutes exactly. Syringe-gun compatible. A rescue tool, a surgical pause button, or the politest possible way to remove someone from a conversation.
*Impl:* reagent applying the stasis status effect + `TRAIT_GODMODE`-adjacent damage immunity + immobilize for a fixed 5 min; works on any living mob.

**Lazarus line** — `/obj/item/reagent_containers/syringe/lazarus_line`
*One glass syringe in a velvet case. The case has room for regrets.*
Revives the long-dead: no defib window, no decay excuses, no husk complaints — the line reaches wherever they went and pulls. The returned keep a flatline scar over the sternum and a body that never quite forgets (a small, permanent fragility — they take a little more of everything, forever).
*Impl:* bespoke revival proc bypassing `DEFIB_TIME_LIMIT`/decomposition checks, `fully_heal` then apply a permanent `incoming_damage_multiplier`-style trait/element (+10%) and a scar; one use.

---

## ARMORY — sealed ordnance cache

### Green
**Handloader's vise** — `/obj/item/handloaders_vise`
*A pocket reloading press, armory-issue, serial filed by regulation rather than intent.*
Clamp it to a table: spent casings plus a little metal become live rounds again, most common ballistic calibers. Slow, honest work — a magazine's worth a minute. Out here nobody ships you ammunition; you make peace with the brass you've got.
*Impl:* table-mount item with an interaction menu; consume `/obj/item/ammo_casing` (spent) + iron sheets → reset `loaded_projectile` via `newshot()` per casing on a do_after loop.

**Sergeant's whistle** — `/obj/item/sergeants_whistle`
*A brass pea whistle on a bootlace. It has outlasted four owners and intends to continue.*
One sharp blast (60s cooldown): everyone who hears it shakes off stagger and knockdown a beat faster, and moves quick for a few seconds — toward you, ideally, but the whistle can't legislate that. Loud. Everyone means everyone.
*Impl:* hearers in range get a short status effect: stun/knockdown durations ×0.5 and small speed buff; audible to hostiles too (the drawback is the noise).

### Yellow
**Phalanx buckler** — `/obj/item/shield/phalanx_buckler`
*A tower shield cut down and re-plated until it stopped being anyone's design in particular.*
Raise it (toggle): you and whoever stands directly behind you are covered against projectiles from your facing — the shield eats what would have hit either of you. You walk like you're carrying a door, because you are. Lower it to fight normally.
*Impl:* raised-mode component intercepting projectiles on wearer's tile + the tile behind (rear neighbor `get_step` opposite dir), directional check vs `dir`; heavy slowdown while raised.

**Marksman's cant** — `/obj/item/clothing/glasses/marksmans_cant`
*Shooting glasses with a spirit level etched into the top rim. Breathe. Settle. Squeeze.*
Stand still for two full seconds and the level settles: your next ballistic or energy shot flies true — no miss, target staggered by the hit. Move a muscle and the cant is lost. Patience, externalized.
*Impl:* movement-signal-reset timer; when settled, flag on wearer consumed by `COMSIG_MOB_FIRED_GUN` → force `Hit()` accuracy + stagger effect on impact.

### Red
**The garrison standard** — `/obj/item/garrison_standard`
*A unit banner, colors faded to roughly the idea of colors. Someone carried this out of somewhere.*
Plant it (wrench to floor): friendlies within sight of the standard take reduced damage and shrug off stuns notably faster. It does not move while flying, and neither, historically, do the people under it. Enemies can cut it down, if they can get to it.
*Impl:* anchored structure with an aura component (faction/crew filter): damage-taken multiplier ×0.85 + stun-duration reduction; structure health so it's an objective.

**"Knock-Knock"** — `/obj/item/clothing/gloves/knock_knock`
*A powered breaching gauntlet. The knuckle plate is stamped with a courtesy: AFTER YOU.*
Two punches take down a wall; airlocks give up in one and a half. A person you hit goes back four tiles into whatever furniture was trusting them not to. It's an entry tool. Entries are wherever you decide they are.
*Impl:* unarmed-strike override on turfs/machines dealing structure-grade damage (`attack_generic`-scale); on mobs, moderate damage + `throw_at` 4 tiles; internal cell per punch.

---

## EXPEDITION — prospector's claim chest

### Green
**Old hand's compass** — `/obj/item/old_hands_compass`
*A prospector's compass, glass sanded to frost. It has never pointed north in its working life.*
The needle points toward the nearest place worth finding — the closest ruin or point of interest on this level you haven't set foot in yet. When you've been everywhere, it finally points north, which is how you know it's time to leave.
*Impl:* scan level's ruin reservations / template landmarks; track visited via a turf-entered signal per POI area; overlay needle toward nearest unvisited.

**Claim stake** — `/obj/item/claim_stake`
*A steel stake with a brass claim-plate. The frontier respects exactly one thing and this is the shape of it.*
Drive it into the ground: wild fauna keep out of the claim — a five-tile circle they simply decline to enter — and the stake broadcasts on GPS under your name. One claim per stake; pulling it up ends the arrangement.
*Impl:* anchored post with proximity aura repelling simple-mob pathing (AI blackboard avoid-area or retaliate-only inside radius); built-in GPS component with owner's name.

### Yellow
**"Second Season"** — `/obj/item/clothing/suit/second_season_duster`
*A duster gone the color of every planet it's been on. The weather gave up on the previous owner's schedule.*
Weather doesn't touch you: ash storms, blizzards, and rad squalls walk right past like you're a rock they've already worn down. Rough terrain doesn't slow you either. It is not armor. It is persistence, tailored.
*Impl:* weather-immunity traits (`TRAIT_ASHSTORM_IMMUNE` etc. per weather datum's immunity flag) + ignore turf `slowdown` via movespeed modifier on rough-terrain turf types.

**Divining pick** — `/obj/item/pickaxe/divining`
*A pickaxe with a forked tip and opinions. It hums when you're warm.*
It hums louder as you face richer rock — and the veins it cracks have a habit of running further than they should: mining an ore wall has a solid chance to cascade into adjacent ore, the seam giving way tile by tile while the pick is warm.
*Impl:* directional proximity scan of `/turf/closed/mineral` ore density → hum feedback; on `gets_drilled`, chance to auto-drill adjacent mineral turfs (1 hop, chaining chance decays).

### Red
**Deepwell** — `/obj/item/deepwell_sampler` (deploys to structure)
*A core sampler crated in claim-office gray. The warranty excludes 'attention.'*
Deploy it on ore and it works the whole vein by itself — down to refined product, stacked neatly at its base, no supervision required. The drilling carries for a kilometer, and the local wildlife will absolutely be coming to see. Somebody should stay with the machine.
*Impl:* deployed machine flood-fills connected mineral turfs, drills one every few seconds, auto-smelts drops; loud `playsound` pulses + periodic fauna-attraction pings (spawn/path nearby mobs toward it).

**Longwalk rig** — `/obj/item/longwalk_rig`
*A leg harness of pistons and cable, trail-patched. Built by someone who was tired of going around.*
Dash: four tiles of simply not touching the ground — over chasms, lava, water, or an inconveniently placed argument. Short cooldown. The frontier stops being a maze the day you stop respecting its floors.
*Impl:* belt/legs item granting a dash action: `throw_at`-style zoom with `movement_type |= FLYING` for the duration (no hazard `Entered` procs fire); ~8s cooldown.

---

## WARDROBE — couturier's trunk

### Green
**Understudy's cravat** — ~~`/obj/item/clothing/neck/understudys_cravat`~~ **CUT 2026-07-28.**
Removed after playtest ("remove this. no good way to make it work"). Per-slot appearance mutation isn't reachable from a module file, and the shipped fallback — one flat `getFlatIcon()` overlay stuck on the wearer — interacted with nothing. Type and its `rare_loot_green` entry are both deleted; the green tier is one item lighter, no replacement.

**Winter's loafers** — `/obj/item/clothing/shoes/winters_loafers`
*Loafers, resoled so many times the soles are the original part. Mrs. Winter knew what she was about.*
Whatever you're wearing stops slowing you down — the loafers absorb the clumsiness of armor, hardsuits, the lot. And carpet never hears you coming, which Mrs. Winter considered simple good manners.
*Impl:* on-equip: negate worn-equipment slowdown movespeed modifiers; silent footsteps on carpet/wood turf footstep types.

### Yellow
**Stage presence** — `/obj/item/clothing/head/stage_presence`
*A plumed cavalier hat that has never once entered a room quietly.*
Doff it (activate): everything nearby looks at you — people turn, and every hostile creature in the room decides you are its problem now. Your voice carries like a megaphone for the next few seconds. Somebody has to be the show; the hat merely insists it's you.
*Impl:* activation: `setDir` all mobs in view toward user; retarget nearby simple-mob AI to user (taunt via ai_controller target override); brief megaphone-style say modifier.

**Third hand sewing kit** — `/obj/item/third_hand_kit`
*A rosewood sewing kit. The needle threads itself, which the previous owner found either delightful or damning.*
Re-tailor any garment into the look of another: sacrifice a donor piece, and your working piece takes its appearance — permanently, stats untouched. Riot armor cut as a peacoat. A hardsuit that reads as a summer dress. Style is a decision, not an allocation.
*Impl:* two-item interaction copying donor's `icon`/`icon_state`/`worn_icon*` onto target permanently, then `qdel` donor; slot-compatibility check (suit→suit etc.).

### Red
**The heirloom coat** — `/obj/item/clothing/suit/heirloom_coat`
*A long coat, older than the shipping line that lost it. It takes a while to decide about people.*
It fits better the longer you wear it. Every twenty minutes of unbroken wear, the weave sets a little harder — four steps, ending somewhere around turning away knives like plate. Take it off and it forgets you completely, and you start again as strangers.
*Impl:* equipped timer stepping through 4 armor datums (none → light → vest → riot-ish) with a fitting message each step; on unequip, reset to step 0.

**"The Occasion"** — `/obj/item/clothing/suit/the_occasion` (+ matched `/head` top hat)
*Formalwear in a garment bag labeled only FOR THE OCCASION. It does not specify. It expects you to know.*
Riot-rated protection, zero slowdown, impeccable lines — as long as it's *clean*. Blood, soot, slime, or vomit and it is, until laundered, merely a very good suit. The washing machine has never been this load-bearing in anyone's build before.
*Impl:* armor swap driven by the wash/clean signals: full armor datum while free of decals/germs, near-none once `add_blood_DNA`/dirt overlay applies; `COMSIG_COMPONENT_CLEAN_ACT` restores it.

---

## Cross-cutting implementation notes

- **`NO_REPLICATE` flag:** add an item flag set on every unique above, checked by the Helios pattern stamp (and any future duplicator) so uniques stay unique.
- **One-per-round?** Not enforced in this draft — tables can roll the same unique twice across different caches. If that stings, keep a global `GLOB.spawned_uniques` list checked in `PopulateContents()` with a reroll.
- **Table integration:** slot uniques into the existing `rare_loot_*` lists at weight 3–5 alongside 1–2 surviving base-game entries; don't fully empty the old tables (a rare cache that's *only* uniques makes them feel stock).
- **Sprites:** every item needs a DMI state; sprite tooling is available. Suggest batching after mechanics are approved.
- **Balance flags:** the loudest items (Forge-heart, Lazarus line, Deepwell, No Quarter, Knock-Knock) all carry built-in costs — heat, permanent fragility, fauna attraction, reload time — tune those knobs rather than damage numbers.

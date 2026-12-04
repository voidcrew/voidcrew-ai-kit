# tg framework traps

How tg's items, signals, mobs, machines and cleanup code actually behave, where that differs from what the names suggest. Paths are repo-relative.

## Items and the attack chain

### `attack_self()` never fires while the item is worn
`attack_self()` is the in-hand "use" click. An item whose ability should work while worn (belt, neck, head, eyes) needs an action button: `actions_types = list(/datum/action/item_action/toggle)`. The default action click calls `ui_action_click()`, which calls `attack_self()`.
Where: `code/game/objects/items.dm` (`ui_action_click`), `code/datums/actions/items/toggles.dm`.

### `afterattack()` never runs when the target is an item
Items have `obj_flags = NONE`, so they lack `CAN_BE_HIT`. `/obj/attackby()` returns before `attack_atom()`, and `attack_atom()` is what calls `afterattack()`. An item-on-item tool (sewing kit, scanner, applicator) written on `afterattack()` silently does nothing. Implement `interact_with_atom()` instead; `base_item_interaction()` runs it before any attack. Clicks at range go through `ranged_interact_with_atom()`, not `afterattack()`.
Where: `code/_onclick/item_attack.dm` (`melee_attack_chain`, `/obj/attackby`, `attack_atom`), `code/game/atom/atom_tool_acts.dm`, `code/_onclick/click.dm`.

### `COMSIG_LIVING_UNARMED_ATTACK` fires on every empty-hand click
It is sent for any empty-handed click on an adjacent atom: opening a door, pressing a button, helping someone up. A handler meant for punches must check `source.combat_mode`, or it hijacks ordinary interaction.
Where: `code/_onclick/other_mobs.dm` (`/mob/living/UnarmedAttack`).

### `relay_attackers` counts any combat-mode empty-hand click as a damaging attack
`/datum/element/relay_attackers` relays `ATTACKER_DAMAGING_ATTACK` from `COMSIG_ATOM_ATTACK_HAND` whenever the clicker has combat mode on. That is also the click that opens a machine's UI, so "used the console with combat mode on" reads as an assault, even on an indestructible target that took no damage. It also reports the mech, not the pilot, for mech attacks. For punitive responses on interactable machines, register the force-carrying routes yourself: `COMSIG_ATOM_AFTER_ATTACKEDBY` (fires even when `take_damage()` returns 0), `COMSIG_PROJECTILE_PREHIT`, `COMSIG_ATOM_PREHITBY`, `COMSIG_ATOM_HULK_ATTACK` and `COMSIG_ATOM_ATTACK_MECH`. When several routes can report the same hit, add a short dedupe window.
Where: `code/datums/elements/relay_attackers.dm`, `voidcrew/modules/trade/outpost_security.dm` (reference implementation).

### `custom_materials` is keyed by material datum instances, not type paths
Index it with `GET_MATERIAL_REF(/datum/material/iron)`. A stack's `material_type` is a type path; convert it before looking it up. The list can be shared between objects, so change it with `set_custom_materials()`, never in place.
Where: `code/game/atom/atom_materials.dm`, `code/__HELPERS/construction.dm`, `code/game/objects/items/stacks/stack.dm`.

### `process(seconds_per_tick)` is in seconds; `X SECONDS` constants are deciseconds
An accumulator fed `seconds_per_tick` and compared against `10 SECONDS` is off by a factor of ten, because `X SECONDS` expands to `X * 10`. Keep one unit: compare seconds with plain numbers, or convert explicitly.
Where: any `process()` override.

### Do not branch on `forceMove()`'s return value for an item a mob might be holding
Newer tg (upstream PR #93967) reroutes a held item's move through `transferItemToLoc()` and returns null even when the move succeeds. On the current base, `/obj/item/doMove()` still returns `..()`, but this arrives with the next upstream merge. Code like `if(!item.forceMove(src)) return` then leaves the item swallowed and unregistered. Take items from a mob with `user.transferItemToLoc(item, src)` and check that, or move it and then check `item.loc == src`.
Where: `code/game/objects/items.dm` (`/obj/item/doMove`).

### Legacy `armor = list(...)` compiles and breaks every hit
Modern armor is a datum: set `armor_type = /datum/armor/<name>` and define that datum. `armor` itself is a private cache that `get_armor()` fills with `armor ||= ...`, so a legacy list assigned to it is returned as-is and every damage calculation runtimes on it. The atom becomes effectively unkillable. There is no `rad` rating any more. Convert ported Shiptest or old tg armor when you touch it.
Where: `code/game/atom/atom_defense.dm`, `code/datums/armor/_atom_armor.dm`, `code/datums/armor/_armor.dm`.

## Signals

### Registering the same signal twice without `override = TRUE` logs a stack trace and replaces the handler
`RegisterSignal()` on a signal the datum already listens to prints "... overridden. Use override = TRUE to suppress this warning" as a `stack_trace` and swaps in the new proc. In a unit test that is a failure. Inside a `try` block, such as a map load, it aborts the whole load. Any path that can run twice (start a scan, enter a mode, open a map) must register once in `Initialize()`, unregister on both completion and cancel, or pass `override = TRUE`.
Where: `code/datums/signals.dm`.

### A broad `Initialize` hook that registers a mob on itself collides with that mob's own handlers
The limit is one handler per signal per listener, and `RegisterSignal(src, ...)` makes the mob the listener. A hook added to every `/mob/living` that way replaces, or is replaced by, any handler a subtype registers on itself for the same signal. A blood-spray hook on `COMSIG_MOB_AFTER_APPLY_DAMAGE` silently broke the mafia don's and the prison's damage handlers. Put cross-cutting hooks on an element or component, so the listener is that datum.
Where: `voidcrew/modules/hyperviolence/blood/blood_spray.dm` (`/datum/element/hv_blood_hooks`).

### Unregister from the object you registered on, not from a fresh lookup
A cancel path that calls `UnregisterSignal(get_current_target(), ...)` targets whatever the lookup returns now, which may be null or a different object. The real registration leaks and the unregister runtimes. Store the registered-on object in a var and unregister from that.
Where: any handler registered on a looked-up object.

### Turfs keep their signal registrations when they are replaced
`/turf/_clear_signal_refs()` is a deliberate no-op, and ChangeTurf copies `_listen_lookup` and `_signal_procs` onto the new turf. A turf that registers a signal on itself (context screentips, elements added in `Initialize`) therefore meets its own leftover registration when the same spot is rebuilt, for example on a recycled reservation. Pass `override = TRUE` for self-registrations on turfs.
Where: `code/game/turfs/turf.dm`, `voidcrew/edits/turf.dm`, `code/datums/screentips/atom_context.dm`.

### Living mobs never send `COMSIG_ATOM_START_PULL`
`/mob/living/start_pulling()` does not call the `/atom/movable` parent, so the movable signal never fires for a living puller. Listen for `COMSIG_LIVING_START_PULL`. `/mob/living/stop_pulling()` does call its parent, so `COMSIG_ATOM_NO_LONGER_PULLING` still fires, which is why only the release half of such a feature appears to work.
Where: `code/modules/mob/living/living.dm`, `code/game/atoms_movable.dm`.

## Mobs

### Player-controlled basic mobs have no AI when placed on a map
Some basic mobs are built for players or wizard summons and have `ai_controller = null`, for example `/mob/living/basic/demon`. A copy placed in a ruin stands still while players loot around it. Before placing a mob, check that its type sets an `ai_controller`. For demons use the `/feral` subtypes.
Where: `code/modules/mob/living/basic/space_fauna/demon/demon.dm`, `voidcrew/modules/mob/living/basic/demon.dm`.

### Cancelling `COMSIG_LIVING_LIFE` does not stop a carbon's Life()
Carbon and human `Life()` run organs, wounds, temperature, the heart and the liver around the parent call, so returning `COMPONENT_LIVING_CANCEL_LIFE_PROCESSING` still leaves most of the cost: dormant AI humans measured 3.7 ms/s per 100 that way. Guard `Life()` on the NPC's own type and return before `..()` (0.14 ms/s per 100).
Where: `code/modules/mob/living/carbon/life.dm`, `code/modules/mob/living/carbon/human/life.dm`.

### Stock AI target finding only sees 5 tiles
`find_potential_targets` doesn't pass a range to `can_see()`, so it uses that proc's default of 5, not the 9 the controller advertises. Pass the range when a mob must spot targets further off.
Where: `code/datums/ai/basic_mobs/basic_ai_behaviors/targeting.dm`.

### Trooper gunners stall in crowds and shoot at deleted targets
The trooper friendly-fire check means only the front rank of a packed group fires. A burst's delayed shot fires after its target died and was deleted, throwing a runtime (`projectile.dm:796`, nine in one 25-a-side fight).
Where: `code/modules/mob/living/basic/trooper/`, `code/modules/projectiles/projectile.dm`.

### Basic mob AI sleeps with no player within 10 tiles
`should_idle()` switches a controller to `AI_STATUS_IDLE` whenever no client mob is in its spatial-grid cells (`interesting_dist`, 10 tiles). An idle controller runs only its `idle_behavior`, so a guard on the far side of a ship never notices a fight on the other side. To keep a group awake through a fight, set `controller.can_idle = FALSE` and call `reset_ai_status()`. Set it back when the fight ends.
Where: `code/datums/ai/_ai_controller.dm` (`should_idle`, `recalculate_idle`), `voidcrew/modules/npc_ships/code/pirate_crew.dm` (`wake`).

### A cuffed mob's AI never runs, so `escape_captivity` never resists cuffs
The basic controller's `get_able_to_run()` stops on any incapacitation except the ones `ai_traits` waives, and no AI trait waives `INCAPABLE_RESTRAINTS`. Handcuffs set it, so the AI turns off and tg's `escape_captivity` subtree, which exists to resist restraints, never plans. A cuffed player can still walk and resist. An AI human that should work at its cuffs needs a controller that ignores `INCAPABLE_RESTRAINTS` in `get_able_to_run()`; `escape_captivity` then queues the resist first and finishes planning, so nothing else acts while cuffed, and `PAUSE_DURING_DO_AFTER` holds it still through the breakout.
Where: `code/datums/ai/basic_mobs/base_basic_controller.dm`, `code/datums/ai/basic_mobs/basic_subtrees/escape_captivity.dm`, `voidcrew/modules/human_npcs/human_npc_ai.dm`.

### A point-blank shot lands inside `process_fire()`
`fire_casing()` passes an adjacent target to the projectile's `fire()` as `direct_target`, and `fire()` calls `impact()` on it at once. So for an adjacent target the hit, the damage and any death have all happened by the time `process_fire()` returns, and a temporary change to the gun (such as `projectile_damage_multiplier`, read in `ready_proj()`) applies to that shot only. Later rounds of a burst fire on timers.
Where: `code/modules/projectiles/ammunition/_firing.dm` (`throw_proj`, `ready_proj`), `code/modules/projectiles/projectile.dm` (`fire`), `voidcrew/modules/hyperviolence/overlays_exec/executions.dm`.

### Stock melee and ranged attacks drop the target the moment line of sight breaks
`basic_melee_attack` and `basic_ranged_attack` call `targeting_strategy.can_attack()`, which runs `can_see()`. When it fails, `finish_action()` clears the target key. A mob that loses sight of a player around a corner forgets them and goes back to idling. `attack_obstacle_in_path` melees any dense object on the straight-line step toward the target, so closed doors get smashed even when they would open. Troopers (`trooper_ai.dm`) also use `basic_avoidance` movement, which does no pathfinding. For NPCs that should pursue, use JPS movement, record the last-seen turf before the target is cleared (`COMSIG_AI_BLACKBOARD_KEY_PRECLEAR` is sent on the pawn), and walk there.
Where: `code/datums/ai/basic_mobs/basic_ai_behaviors/basic_attacking.dm`, `code/datums/ai/basic_mobs/basic_subtrees/attack_obstacle_in_path.dm`, `code/modules/mob/living/basic/trooper/trooper_ai.dm`.

### Basic mobs on tg defaults die in about 40 seconds without air
`unsuitable_atmos_damage` and `unsuitable_cold_damage` both default to 1. In vacuum the mob takes brute every Life tick and drops below `NPC_DEFAULT_MIN_TEMP` within a tick, so a 60 HP mob is dead in roughly 40 seconds. Nobody sees it in a quick test spawn. Any NPC that must still be standing when players arrive (objective, trader, survivor) sets `unsuitable_atmos_damage = 0`, `unsuitable_cold_damage = 0` and `unsuitable_heat_damage = 0`. Zero skips the atmos and temperature elements entirely; the temperature element needs both temperature vars at 0.
Where: `code/modules/mob/living/basic/basic.dm` (`apply_atmos_requirements`, `apply_temperature_requirements`).

### Legacy hostile simple animals with no projectile never shoot
A `/mob/living/simple_animal/hostile` ranged mob with both `projectiletype` and `casingtype` null runs `Shoot()` as a silent no-op. Set exactly one of them.
Where: `code/modules/mob/living/simple_animal/hostile/hostile.dm` (`Shoot`).

### Basic mob `speed` is a movement slowdown, not a legacy delay value
On `/mob/living/basic`, `speed` is added on top of the config run delay every living mob already gets (`update_move_intent_slowdown()`, RUN_DELAY 1.5), so `speed = 0` is a running human and `speed = 2.5` a walking one; tg's move loop also rounds each step up to the next tick. Old simple-animal or Shiptest values like 10 or 15 make a ported mob crawl. Retune speed when porting.
Where: `code/modules/mob/living/basic/basic.dm`.

### Reviving from inside a death signal re-kills the mob
Calling `revive()` from a `COMSIG_MOB_STATCHANGE` handler at `DEAD` runs inside the death chain. Defer it with `addtimer(..., 1)`, and restore enough health before `revive()`, or the next health update kills the mob again.
Where: `code/modules/mob/living/living.dm` (`revive`).

### Cure sweeps over `GLOB.player_list` miss dead players
`GLOB.player_list` only holds mobs with a client. A player who died and ghosted has a clientless body that is not on it. A cleanup sweep over `player_list` leaves the effect on that body, and the player revives still afflicted after the cure is gone. Applying an effect through `player_list` is usually fine. Undoing it must walk the carriers: `GLOB.carbon_list` for body effects (make the cure a no-op on unaffected mobs), or a registry of afflicted mobs.
Where: `code/modules/spells/spell_types/tower_of_babel.dm` (fixed example with a comment).

### An organ is only surgically installable in zones some surgery lists
The organ manipulation step refuses any insert where `target_zone != organ.zone`, and a surgery is only offered in its `possible_locs`. Upstream organ surgeries never covered legs; Voidcrew added leg variants. When adding an organ in a new zone, check those lists first.
Where: `code/modules/surgery/organ_manipulation.dm`, `voidcrew/edits/surgery/leg_manipulation.dm`, test `voidcrew_cyberware_surgical_reach` in `code/modules/unit_tests/voidcrew_cyberware.dm`.

## Machines and stock parts

### `component_parts` holds stock parts in two forms depending on how they got in
Mapped, shop-bought and hand-built machines hold `/obj/item/stock_parts` objects. A frame built with an RPED converts every part to its `/datum/stock_part` singleton, whatever `req_components` declared. A loop like `for(var/obj/item/stock_parts/P in component_parts)` matches nothing on an RPED-built machine, and every rating reads 0. It looks like "it broke when I upgraded it", because an RPED is how people install good parts. Call `total_part_rating(/datum/stock_part/<category>)`, which sums both forms, and floor it with `max(..., 1)`. If you must loop by hand, write two loops like upstream `RefreshParts()`. Ratings are `.rating` on objects and `.tier` on datums. Power cells have no datum form.
Where: `voidcrew/_HELPERS/stock_parts.dm`, `code/game/machinery/machine_frame.dm`, `code/game/machinery/_machinery.dm` (`RefreshParts`).

### `circuit = null` on a mapped machine leaves it with no parts
`/obj/machinery/Initialize()` only applies default parts when `circuit` is set. With it nulled, `component_parts` stays empty, and every var that `RefreshParts()` computes stays at its initial value, often empty or zero. The machine looks furnished and does nothing. To stop players pulling the board, keep the circuit and block deconstruction another way; sleepers have `deconstructable = FALSE`, which deletes the board after the parts are applied.
Where: `code/game/machinery/_machinery.dm`, `code/game/machinery/sleepers.dm` (`/obj/machinery/sleeper/syndie/fullupgrade/nt`).

### Sleepers and similar pods cannot be used from inside by default
With `controls_inside = FALSE`, a sleeper's `ui_state()` is `GLOB.notcontained_state`, which closes the UI for anyone inside the machine. That is fine on a station with a doctor, useless for a solo crew. Self-service pods need `controls_inside = TRUE`. Cryo cells, hypnochairs and implant chairs use the same state.
Where: `code/game/machinery/sleepers.dm`, `code/modules/tgui/states/notcontained.dm`.

### `process_atmos()` receives no time argument on this tg base
SSair calls `M.process_atmos()` with no arguments. A `seconds_per_tick` parameter arrives null and zeroes rate maths. Scale per-second rates by SSair's wait (0.5 s) instead. Upstream tg now passes the argument, so recheck every override after a tg merge.
Where: `code/controllers/subsystem/air.dm` (`process_atmos_machinery`), `voidcrew/modules/shuttle/engine/gas_harvest.dm` (`HARVEST_SECONDS_PER_TICK`).

## Closets

### Closets and crates are empty until first opened
`PopulateContents()` runs lazily from `dump_contents()` behind `contents_initialized`, not in `Initialize()`. Any scan, x-ray, search, unload or price check on a closed closet sees nothing. Prime it first: set `contents_initialized = TRUE`, call `PopulateContents()`, then send `COMSIG_CLOSET_CONTENTS_INITIALIZED`.
Where: `code/game/objects/structures/crates_lockers/closets.dm`, `code/modules/manufactorio/machines/unloader.dm` (priming precedent).

## qdel, Destroy and garbage collection

### Clean up before `return ..()` in `Destroy()`
With `. = ..()` as the first line of `Destroy()`, the parent teardown has already nulled or deleted the refs and contents you then try to clean. Do your cleanup first and end with `return ..()`.
Where: any `Destroy()`.

### A `Destroy()` that notifies neighbours can re-acquire the dying object
During qdel the object is still on its turf. If `Destroy()` tells neighbours to rescan, a rescan can find the dying object again, update it, and notify again. That recursion aborts `Destroy()` and leaves a qdel-marked zombie ("destroy proc called multiple times", "taking damage after deletion"). Any turf-scan re-acquire loop needs `if(QDELETED(found)) continue`.
Where: connector and network machines that rescan their turf.

### `qdel()` on a type that returns `QDEL_HINT_LETMELIVE` does nothing
Docking ports answer a non-forced `qdel()` with `QDEL_HINT_LETMELIVE`, and transit ports do all their cleanup inside `if(force)`. `qdel(port)` or `QDEL_NULL(port)` just drops your reference and leaves the port alive and registered. Use `qdel(port, force = TRUE)`. Check a type's `Destroy()` return before assuming `qdel()` worked.
Where: `code/modules/shuttle/shuttle.dm`, `voidcrew/mapping/docking_port/_docking_port.dm`. Docking-specific consequences are in `ships-and-docking.md`.

### Every list a datum joins needs a matching removal
Hard deletes almost always come from one stale holder: a registry the datum was added to and never removed from, an assoc entry left as a key (see `dm-language.md`), a back-reference on a linked machine, or a partner found by position in `Destroy()` that has since moved. Store linked partners in a var and unlink through it. Register `COMSIG_QDELETING` on things you hold hard refs to.
Where: any `Destroy()`.

### Diagnosing hard deletes: the ref count tells you how many holders are left
With reference tracking on (unit-test builds), a failed collection logs `## TESTING: GC: -- [ref] | /type was unable to be GC'd -- (ref count of N)` to the runtime log. `REFS_WE_EXPECT` is 2, so N minus 2 is the number of stale references. The same N across every corpse of a type means one systematic holder, not a race. The per-type qdel log (failures, hard deletes, time) is only written at shutdown.
Where: `code/controllers/subsystem/garbage.dm`.

## Radios

### A radio's frequency is clamped to 1441–1489 unless `freerange = TRUE`
The starting `frequency` and every UI tuning go through `sanitize_frequency()`, which clamps to `MIN_FREQ`–`MAX_FREQ` and forces an odd number. A radio meant to use a special frequency needs `freerange = TRUE`. `set_frequency()` itself does not clamp, so direct calls behave differently from the UI.
Where: `code/game/objects/items/devices/radio/radio.dm`, `code/__HELPERS/radio.dm`, `code/__DEFINES/radio.dm`.

## Appearance, vision and stealth

### Copying an `/appearance` copies transform, dir, layer and pixel offsets too
A disguise built by copying a target's appearance also copies whether they were lying down or turned. Nothing rebuilds `transform` from scratch afterwards, so the wearer can stay rotated. Re-assert the wearer's own body vars after the copy, and restore them on removal.
Where: any appearance-swap item.

### Alpha stealth is not invisibility
Ninja and MOD cloaks animate the wearer's `alpha`. `see_invisible` and `invis_override` cannot reveal them; a counter has to restore alpha itself. Alternate-appearance swaps (chameleon projector, heretic cloak) are a third mechanism that neither lever touches.
Where: `code/modules/mod/modules/modules_ninja.dm`, `code/modules/mod/modules/modules_antag.dm`.

### Glasses `invis_view` can only reduce sight
Carbon vision takes `min(glasses.invis_view, see_invisible)`. To let glasses see more, set `invis_override`.
Where: `code/modules/mob/living/carbon/carbon.dm`.

### Blood colour is cached and cleaning does not reset it
`get_blood_dna_color()` stores `cached_blood_color`. Adding blood clears the cache; `wipe_blood_DNA()` does not. A "still bloody?" check built on the colour stays true after washing. Test `GET_ATOM_BLOOD_DECAL_LENGTH(atom)` instead.
Where: `code/modules/forensics/forensics_helpers.dm`, `code/modules/forensics/_forensics.dm`, `code/__HELPERS/forensics.dm`.

## Movement

### Anchored and indestructible objects can still be shoved and turned
`/mob/living/PushAM()` force-pushes anchored objects when the pusher's `move_force` is at least twice the object's `move_resist`, and `/obj/force_pushed()` always agrees. `Move()` then sets the object's `dir` even when the step is blocked. With default `move_resist` (1000), any `MOVE_FORCE_VERY_STRONG` mob (2999) re-points or slides anchored structures. `INDESTRUCTIBLE` only stops damage. Structures that must never move or turn need `move_resist = INFINITY`, which also exempts them from air-pressure shoves. `set_dir_on_move = FALSE` alone stops the turning but not the sliding.
Where: `code/modules/mob/living/living.dm` (`PushAM`), `code/game/objects/obj_defense.dm`, `code/game/atoms_movable.dm`, `code/__DEFINES/move_force.dm`, `voidcrew/modules/ship_combat/shield_wall.dm`.

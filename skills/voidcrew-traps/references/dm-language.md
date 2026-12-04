# DM language traps

DM behaviour that compiles clean and fails quietly at runtime. Paths are repo-relative.

## Overrides and proc dispatch

### Defining the same proc twice chains the definitions instead of erroring
Two files may both define `/some/type/SomeProc()` for the same type. DM does not warn. The definitions stack like an inheritance ladder: the file included later in `tgstation.dme` runs first, and its `..()` calls the earlier one, then the parent type. All `voidcrew\` includes come after all `code\` includes, so a Voidcrew redefinition is always the outermost layer. This is the clean way to patch upstream from `voidcrew/` without editing `code/`: put `. = ..()` first and your code runs after upstream's. The flip side is that an accidental name collision silently wraps someone else's proc, and leaving out `..()` silently deletes the upstream body. Grep the proc name before declaring one.
Where: `voidcrew/modules/voice_barks/integration.dm` (a second `/mob/living/carbon/human/Initialize`), `voidcrew/edits/surgery/self_surgery.dm` (drops `..()` on purpose), `voidcrew/edits/subsystem/job.dm`.

### `call(src, /parent/type::proc())` can't skip an override
It starts at the parent's version, but the first `..()` in there walks back into src's own chain, so a subtype's override still runs. Checked with a small test world on 516.1667: an Event Horizon override that called `/obj/item/gun/energy::process_fire()` to get around the upstream scope check landed in that check through energy's `..()`, and the rifle refused every shot. To drop part of an upstream override, edit that override with a `VOIDCREW EDIT` marker.

### Some `voidcrew/edits/` files are full copies, and the upstream original is dead code
`/turf/ChangeTurf` has two complete bodies. `voidcrew/edits/turf.dm` holds a full copy that never calls `..()`, and it is included later, so only that copy ever runs, even when subtypes call `..()`. An edit to `code/game/turfs/change_turf.dm` compiles and does nothing. Put ChangeTurf changes in `voidcrew/edits/turf.dm` and mirror them upstream only to limit drift. The upstream body still handles `CHANGETURF_GENERATE_SHUTTLE_CEILING` and the post-change `refresh_gravity()` loop, so neither runs in this fork. Before editing an upstream proc, check `voidcrew/edits/` for a full-copy override of it.
Where: `voidcrew/edits/turf.dm`, `code/game/turfs/change_turf.dm`.

### An override that drops the parent's default argument values gets null instead
DM fills an omitted argument from the signature of the proc it dispatches to, not from the parent. If an override writes `list/suggested_wounding_types` where the parent had `= required_wounding_types`, every caller that passes fewer arguments now sends null. No compile error, no runtime, the behaviour just stops. Copy the parent's full argument list, including every `= default`, when you override. Do not copy the style of a nearby upstream override; several omit defaults and are only safe because nobody calls them short.
Where: `code/datums/wounds/_wound_static_data.dm` (parent), `voidcrew/modules/cyberware/ware_military_body.dm` (correct override), `code/datums/wounds/_wounds.dm` (short caller).

### An explicit `null` argument takes the default too
DM substitutes a parameter's default both for an omitted argument and for an explicit `null`. `get_face_name(null)` runs with `if_no_face = "Unknown"` and returns "Unknown", never "". A recognition check written as "the face name is empty, so read the ID card" could therefore never fire: a masked person was always named "Unknown" and never read by their papers, with no runtime and a clean compile. Pass `""` (or whatever sentinel you mean) explicitly when you want no fallback, and never probe for a "missing" result by handing a defaulted parameter `null`. The same applies to your own procs: `proc/f(x = 5)` called as `f(null)` sees 5.
Where: `code/modules/mob/living/carbon/human/human_helpers.dm` (`get_face_name(if_no_face = "Unknown")`, `get_id_name(if_no_id = "Unknown")`); the Backgrounds hunter recognition procs in `voidcrew/modules/backgrounds/hunter/` had this and a spec that cited the null form.

### A bare `..()` forwards this proc's own arguments, by position
`..()` with no arguments passes along exactly what the current proc received, in order. If an override inserts a new parameter in the middle of the parent's list, the parent receives the shifted values and binds them to the wrong names. An override's list should mirror the parent's order: a parameter the parent already has goes in the parent's position, and only parameters the parent lacks go at the end. Otherwise call `..()` with explicit arguments. A parameter missing from the override shifts everything after it too, and naming it at a call site is a `bad arg name` runtime.
Where: any override; this matters most after an upstream merge changes a signature. `throw_at()` overrides that left out or appended `force` (facehugger, bola, freeze cube, paper plane) handed `quickstart` to the parent's `gentle`.

### Named arguments fail on overrides that declare no parameters
tg often overrides a proc with an empty parameter list and forwards through `..()`. For example `/mob/living/carbon/human/breathe()` has no parameters, while `/mob/living/carbon/proc/breathe(seconds_per_tick, times_fired)` declares them. Calling `human.breathe(seconds_per_tick = 2)` is a `bad arg name` runtime, not a call. In a unit test that runtime kills the test on its first line, so every later assertion silently never runs. Call positionally unless you have checked the override that will actually run.
Where: `code/modules/mob/living/carbon/human/life.dm`, `code/modules/mob/living/carbon/life.dm`, `code/modules/unit_tests/voidcrew_cyberware.dm`.

### A positional string equal to a named argument's name breaks the call
If a call passes a positional argument whose value is a string that matches the name of a named argument in the same call, BYOND mis-binds it. `f("ship", "e", ship = x)` throws `positional parameters must precede all named args` at runtime, and the proc receives only the named value. `f("c", "subject", subject = "s")` is worse: no error, and the positional value silently becomes null. It compiles cleanly, the value can come from a define, and it happens only for certain values, so it looks like a data bug. Never let a category, event or key string equal a parameter name of the proc it is passed to. Verified on BYOND 516.1667.
Where: `voidcrew/_DEFINES/metrics.dm` (why `METRIC_SHIP` is `"player_ship"`), `voidcrew/modules/metrics/metrics_helpers.dm` (`record_metric()` parameters).

## Types and lists

### A path with vars set on it isn't a path
`/obj/item/stack/sheet/mineral/gold{amount = 15}` in a list is a modified type. `new` builds it fine, but `ispath()` is false and reading `.type` on it is a runtime (`Cannot read .type`), which is what `is_type_in_typecache` does with anything that isn't a path. A check added to `make_item` that assumes a plain path makes those loot rolls give nothing, and only when that entry is picked. Return early on `!ispath()`, then check the path.
Where: `code/game/objects/effects/spawners/random/exotic.dm` (the tables), `voidcrew/edits/objects/items/weapon_ladder.dm` (the guard).

### `istype()` on a type path is always FALSE
`istype(A, B)` asks whether the instance A is of type B. Passing a path as the first argument returns FALSE every time, compiles clean, and dreamchecker does not flag it, so the guarded branch never runs. The tell is a `var/atom/thing` assigned from `pick()` or `pickweight()` over a list of paths. Use `ispath(thing, /obj/...)`. `istype(instance, path_var)` is fine; only a path in the first slot is wrong.
Where: `voidcrew/datums/mapgen/PlanetGenerator.dm` (fixed instance).

### A hard-deleted datum becomes null inside every list that held it
When the garbage collector gives up on a datum it hard-deletes it, and BYOND turns every remaining reference into null. Entries inside lists are nulled in place, not removed. A typed loop `for(var/obj/item/organ/O in L)` skips the null for free; `for(var/obj/item/organ/O as anything in L)` does not, and the body runtimes on it. A runtime inside `ui_data()` or `process()` aborts the proc, so a UI built from that list renders empty rather than erroring visibly. Use typed loops over lists of atom refs that can be deleted under you. `as anything` is right for lists of type paths, where a typed loop would filter everything out. Call `list_clear_nulls(L)` before reading a long-lived list, or `length(L)` stays wrong. With reference tracking on, the line `## TESTING: GC: -- [ref] | /path was unable to be GC'd --` in the runtime log predicts which list is about to grow a null.
Where: `code/__HELPERS/_lists.dm` (`list_clear_nulls`), `code/controllers/subsystem/garbage.dm`.

### Setting an associative value does not remove the key
`L[src] = FALSE` or `L[src] = null` leaves `src` in the list as a key. In a `Destroy()` that is a live reference and a hard delete. Remove the entry with `L -= src`.
Where: any registry list cleaned up in `Destroy()`.

### A bare identifier as a key in `list()` is a string, not the variable
`list(hull_area = TRUE)` builds `list("hull_area" = TRUE)`; the variable is never read. The string then flows into typed code, and an `as anything` loop will not filter it out. Wrap the key in parentheses, `list((hull_area) = TRUE)`, which is the tg idiom, or assign by subscript: `L = list(); L[hull_area] = TRUE`.
Where: `code/datums/materials/_material.dm` (`list((src) = amount)`), `code/modules/unit_tests/voidcrew_hull_survey.dm` (comment on the subscript form).

### Number keys in `list()` are dropped; `alist()` keeps them, and loops then see the keys
`list(1 = "a", 2 = "b")` builds the plain list `list("a", "b")`: the number keys are ignored and the values are placed in order, so `list(3 = "x")` has length 1 and `L[3]` is out of bounds. tg uses this form with consecutive number defines (`FOOD_QUALITY_*`, `DYNAMIC_TIER_*`, the gas reaction priority groups). `alist()` keeps real number keys. `L[2]` reads the same value from either, but `for(var/x in L)` and `x in L` walk the values of a list and the keys of an alist, and a typed loop such as `for(var/list/group in L)` over an alist sees only numbers and never runs. SpacemanDMM flags the `list()` form. Do not quiet it by switching to `alist()` without checking every reader. PR #292 did that to the gas reaction table: the cull loop found no groups, nulled every gas, and no gas reaction or fire ran while it was test-merged.
Where: `code/modules/atmospherics/gasmixtures/reactions.dm` (`init_gas_reactions()`), `code/modules/research/ordnance/_scipaper.dm` (`0 in gains`).

### Declaring a subtype of a path that no longer exists creates a silent stub
DM happily creates `/mob/living/simple_animal/foo/beach` even after upstream moved `foo` to `/mob/living/basic`. You get a bare, invisible type chain with none of the parent's behaviour, and nothing warns. Map references to paths that really are gone fail only when the map loads. After an upstream move, grep the fork for the old path and repoint every subtype and map reference.
Where: fork subtypes of upstream mobs and items; map files under `_maps/voidcrew/`.

## Comments, errors and control flow

### Block comments nest
A `/*` inside a `/** ... */` doc comment opens a second level. Writing a glob such as `guns/*.dm` in prose eats the rest of the file. The compiler then reports "end of file reached inside of comment" at the `.dme` include line, not in the real file. When that error appears, count `/*` against `*/` in the files you just touched.
Where: any doc comment.

### A runtime ends only its own proc, unless something above it has a `try`
Without `try`, a runtime (including `stack_trace()`, which is built on `CRASH()`) ends the proc it happened in and the caller carries on with null. That is why tg scatters `stack_trace()` warnings freely. Inside a `try`, the same warning unwinds every frame up to the `catch`. Around `template.load()` that turns a harmless registration warning into a half-loaded, dead map. Warnings during map reloads are routine, because recycled reservation turfs keep their old signal registrations. Never wrap `template.load()` in try/catch. A missing .dmm needs no try: the template's `width` and `height` stay 0. The other side of this rule: because one runtime only aborts its own frame, later code keeps running against half-initialized state. In tests, one bad value can show up as a cluster of unrelated-looking failures.
Where: `code/__HELPERS/stack_trace.dm`. The pattern is still present in `voidcrew/modules/trade/outpost_hangar.dm`, `voidcrew/modules/trade/outpost.dm` and `voidcrew/modules/colosseum/colosseum_site.dm`. The comment in `voidcrew/modules/overmap/code/modules/overmap/space_ruin.dm` explains why that site has none.

## Timers

### A timer cancelled from inside its own callback is not deleted without `TIMER_DELETE_ME`
SStimer marks a timer spent before it runs the callback. `deltimer(id)` and the `_active_timers` sweep in `/datum/Destroy()` both skip spent timers unless the timer has `TIMER_DELETE_ME`. So "stop the timer, then qdel myself" from inside the callback leaves the timer alive. With `TIMER_LOOP` it rejoins forever, keeps its owner referenced, the owner hard-deletes, and every tick then throws `Cannot read null.type` from `getcallingtype()`. The flood breaker hides most of these in a normal build, so it shows up only as a huge runtime count. Any timer that may be cancelled from its own callback needs `TIMER_STOPPABLE | TIMER_DELETE_ME` (plus `TIMER_LOOP` if it loops). Passing the `/datum/timedevent` itself to `deltimer()` deletes it regardless, but the usual string id does not.
Where: `code/controllers/subsystem/timer.dm` (`deltimer`, the fire loop), `code/datums/datum.dm` (`Destroy`), `voidcrew/modules/autotranslate/text_morph.dm` (fixed example with a comment).

# DM language traps

DM behaviour that compiles clean and fails quietly at runtime. Paths are repo-relative.

## Overrides and proc dispatch

### Defining the same proc twice chains the definitions instead of erroring
Two files may both define `/some/type/SomeProc()` for the same type. DM does not warn. The definitions stack like an inheritance ladder: the file included later in `tgstation.dme` runs first, and its `..()` calls the earlier one, then the parent type. All `voidcrew\` includes come after all `code\` includes, so a Voidcrew redefinition is always the outermost layer. This is the clean way to patch upstream from `voidcrew/` without editing `code/`: put `. = ..()` first and your code runs after upstream's. The flip side is that an accidental name collision silently wraps someone else's proc, and leaving out `..()` silently deletes the upstream body. Grep the proc name before declaring one.
Where: `voidcrew/modules/voice_barks/integration.dm` (a second `/mob/living/carbon/human/Initialize`), `voidcrew/edits/surgery/self_surgery.dm` (drops `..()` on purpose), `voidcrew/edits/subsystem/job.dm`.

### Some `voidcrew/edits/` files are full copies, and the upstream original is dead code
`/turf/ChangeTurf` has two complete bodies. `voidcrew/edits/turf.dm` holds a full copy that never calls `..()`, and it is included later, so only that copy ever runs, even when subtypes call `..()`. An edit to `code/game/turfs/change_turf.dm` compiles and does nothing. Put ChangeTurf changes in `voidcrew/edits/turf.dm` and mirror them upstream only to limit drift. The upstream body still handles `CHANGETURF_GENERATE_SHUTTLE_CEILING` and the post-change `refresh_gravity()` loop, so neither runs in this fork. Before editing an upstream proc, check `voidcrew/edits/` for a full-copy override of it.
Where: `voidcrew/edits/turf.dm`, `code/game/turfs/change_turf.dm`.

### An override that drops the parent's default argument values gets null instead
DM fills an omitted argument from the signature of the proc it dispatches to, not from the parent. If an override writes `list/suggested_wounding_types` where the parent had `= required_wounding_types`, every caller that passes fewer arguments now sends null. No compile error, no runtime, the behaviour just stops. Copy the parent's full argument list, including every `= default`, when you override. Do not copy the style of a nearby upstream override; several omit defaults and are only safe because nobody calls them short.
Where: `code/datums/wounds/_wound_static_data.dm` (parent), `voidcrew/modules/cyberware/ware_military_body.dm` (correct override), `code/datums/wounds/_wounds.dm` (short caller).

### A bare `..()` forwards this proc's own arguments, by position
`..()` with no arguments passes along exactly what the current proc received, in order. If an override inserts a new parameter in the middle of the parent's list, the parent receives the shifted values and binds them to the wrong names. Add new parameters at the end, or call `..()` with explicit arguments.
Where: any override; this matters most after an upstream merge changes a signature.

### Named arguments fail on overrides that declare no parameters
tg often overrides a proc with an empty parameter list and forwards through `..()`. For example `/mob/living/carbon/human/breathe()` has no parameters, while `/mob/living/carbon/proc/breathe(seconds_per_tick, times_fired)` declares them. Calling `human.breathe(seconds_per_tick = 2)` is a `bad arg name` runtime, not a call. In a unit test that runtime kills the test on its first line, so every later assertion silently never runs. Call positionally unless you have checked the override that will actually run.
Where: `code/modules/mob/living/carbon/human/life.dm`, `code/modules/mob/living/carbon/life.dm`, `code/modules/unit_tests/voidcrew_cyberware.dm`.

## Types and lists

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

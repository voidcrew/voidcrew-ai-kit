# Reviewing generated DM: semantic checklist

The compiler catches missing symbols. It does not catch the bug classes below, and each of them has shipped in this codebase from generated or ported code that compiled clean. Run through the list for every diff you review. Each item names the file in this skill that has the detail and code pointers.

How to use it: grep the diff for the trigger in each item (`istype(`, `as anything`, `afterattack`, `RegisterSignal`, `Destroy()`, `addtimer`, `ui_data`, `icon_state`, and so on), and read the surrounding code with the item's question in mind. Grep signal argument lists and activation paths in the real code rather than trusting the author's claim that they were verified.

### Overrides, signatures and includes
- [ ] **Every new `.dm` file is included.** New game files need a `tgstation.dme` line; new unit tests need a line in `code/modules/unit_tests/_unit_tests.dm`. The IDE auto-includes and hides the omission. (`testing-and-builds.md`)
- [ ] **Overrides copy the parent's default argument values.** A dropped `= default` makes every short caller pass null. (`dm-language.md`)
- [ ] **No call passes `null` to get "no fallback".** An explicit `null` takes the parameter's default; pass `""` when that is what you mean. (`dm-language.md`)
- [ ] **Overrides keep the parent's return value.** An override ending in a bare `..()` instead of `return ..()` or `. = ..()` returns null for a proc whose callers read the result.
- [ ] **`..()` is present, or its absence is deliberate and commented.** Leaving it out deletes the upstream body. (`dm-language.md`)
- [ ] **No parameter was inserted mid-list in an override that calls bare `..()`.** Bare `..()` forwards arguments by position. (`dm-language.md`)
- [ ] **A new proc name does not collide with an existing one.** Same-type redefinitions chain silently. Grep the name. (`dm-language.md`)
- [ ] **Edits to upstream procs land in the body that actually runs.** Check `voidcrew/edits/` for a full-copy override first; `/turf/ChangeTurf` is one. (`dm-language.md`)
- [ ] **Named-argument calls target a proc whose running override declares those names.** Otherwise it is a `bad arg name` runtime. (`dm-language.md`)

### Types, lists and values
- [ ] **`istype()` is only given instances.** A path in the first slot is always FALSE; use `ispath()`. (`dm-language.md`)
- [ ] **Loops over lists of atom refs are typed, not `as anything`.** Hard deletes leave nulls in place. `as anything` is right for lists of type paths. (`dm-language.md`)
- [ ] **No bare identifier is used as a key inside `list()`.** It becomes a string; use `list((var) = x)` or subscript assignment. (`dm-language.md`)
- [ ] **Cleanup removes assoc keys with `-=`.** `L[src] = FALSE` keeps the reference. (`dm-language.md`)
- [ ] **Subtype paths still have a real parent.** A path under a type upstream moved or removed compiles as an invisible stub. (`dm-language.md`)
- [ ] **`custom_materials` is indexed with material datums** (`GET_MATERIAL_REF`), not type paths, and is changed through `set_custom_materials()`. (`tg-apis.md`)

### Units and timers
- [ ] **Seconds and deciseconds are not mixed.** `seconds_per_tick` against `X SECONDS` is off by ten. (`tg-apis.md`)
- [ ] **`process_atmos()` overrides do not expect a time argument** on this tg base. (`tg-apis.md`)
- [ ] **Timers that can be cancelled from their own callback carry `TIMER_DELETE_ME`.** Otherwise a looping timer becomes a per-tick zombie. (`dm-language.md`)

### Activation paths (does the code ever run?)
- [ ] **Abilities that work while worn have an action button.** `attack_self()` is in-hand only. (`tg-apis.md`)
- [ ] **Item-on-item tools use `interact_with_atom()`, not `afterattack()`.** Items are not `CAN_BE_HIT`, so `afterattack()` never fires on them. (`tg-apis.md`)
- [ ] **`COMSIG_LIVING_UNARMED_ATTACK` handlers check `combat_mode`.** The signal fires on every empty-hand click. (`tg-apis.md`)
- [ ] **Punishments are not wired to `relay_attackers` on interactable machines.** It treats a combat-mode UI click as an attack. (`tg-apis.md`)
- [ ] **Pull features listen for `COMSIG_LIVING_START_PULL`.** Living mobs never send `COMSIG_ATOM_START_PULL`. (`tg-apis.md`)
- [ ] **Anything that inspects a closet primes its contents first.** Closets are empty until opened. (`tg-apis.md`)
- [ ] **Self-service pods set `controls_inside = TRUE`.** (`tg-apis.md`)
- [ ] **Map-placed mobs have an `ai_controller`.** Player-summon types stand inert. (`tg-apis.md`)
- [ ] **Ranged legacy hostiles set `projectiletype` or `casingtype`.** With neither, `Shoot()` does nothing. (`tg-apis.md`)
- [ ] **NPCs meant to survive in vacuum zero all three `unsuitable_*` damage vars.** (`tg-apis.md`)
- [ ] **New organs sit in a zone some organ surgery lists.** (`tg-apis.md`)

### Signals and lifecycle
- [ ] **Registrations on repeatable paths cannot double up.** Register once, unregister on every exit, or pass `override = TRUE`. (`tg-apis.md`)
- [ ] **Unregistration uses the stored object that was registered on**, not a fresh lookup. (`tg-apis.md`)
- [ ] **`Destroy()` cleans up before `return ..()`**, and nothing it notifies can re-acquire the dying object (`QDELETED()` checks in rescans). (`tg-apis.md`)
- [ ] **Every registry the datum joins has a matching removal in `Destroy()`**, and linked partners are unlinked through a stored var, not found by position. (`tg-apis.md`)
- [ ] **`qdel()` actually deletes.** Types returning `QDEL_HINT_LETMELIVE` (docking ports) need `force = TRUE`. (`tg-apis.md`)
- [ ] **Revives from a death signal are deferred** and health is restored first. (`tg-apis.md`)
- [ ] **Undo sweeps do not walk `GLOB.player_list`.** Ghosted players' bodies are not on it. (`tg-apis.md`)
- [ ] **No `try`/`catch` wraps `template.load()`.** (`dm-language.md`)
- [ ] **Nothing uses a tracked `ui_user` after `ui.close()`.** Prefer `ui.user` from `ui_act()`. (`tgui.md`)

### Machines
- [ ] **Stock part ratings count both part forms.** Use `total_part_rating()`; RPED-built machines hold datums. (`tg-apis.md`)
- [ ] **Mapped machines do not null `circuit`.** It leaves them with no parts. (`tg-apis.md`)

### Icons and visuals
- [ ] **Every icon state the code can apply exists in the DMI**, including states added by the parent chain: casing `-live`, component `aggro_state`, radio overlays. (`rendering-and-icons.md`)
- [ ] **Greyscale donors are copied with their greyscale vars.** (`rendering-and-icons.md`)
- [ ] **`icon =` overrides are not dead code** because of runtime appearance builders such as `apply_dynamic_human_appearance()`. (`rendering-and-icons.md`)
- [ ] **Sustained visuals do not rely on `flick()`.** (`rendering-and-icons.md`)
- [ ] **Appearance-copy disguises re-assert the wearer's own transform, dir and offsets.** (`tg-apis.md`)
- [ ] **Stealth counters handle alpha cloaks separately from invisibility**, and sight upgrades use `invis_override`, not `invis_view`. (`tg-apis.md`)
- [ ] **"Is it bloody" checks use `GET_ATOM_BLOOD_DECAL_LENGTH`**, not the cached colour. (`tg-apis.md`)
- [ ] **Through-wall markers are images on the viewer's turf.** (`rendering-and-icons.md`)
- [ ] **Objects leaving an orbit get `animate(thing)`.** (`rendering-and-icons.md`)

### Radios
- [ ] **Radios meant for special frequencies set `freerange = TRUE`.** (`tg-apis.md`)

### tgui
- [ ] **No bare `&&` renders a DM number.** Run `bun tgui/lint/check-leaked-render.mjs <files>`. (`tgui.md`)
- [ ] **`ui_data()` keys match the TSX `Data` type exactly.** (`tgui.md`)
- [ ] **Static catalogs are in `ui_static_data()`**, and mid-round changes refresh all viewers. (`tgui.md`)
- [ ] **Techweb-holding machines null-guard their UI procs.** (`tgui.md`)

### Ported legacy code (Shiptest, older tg)
- [ ] **No `armor = list(...)`.** Modern armor is `armor_type = /datum/armor/<name>` plus a datum; a list compiles and runtimes on every hit, leaving the atom effectively unkillable. (`tg-apis.md`)
- [ ] **Movement `speed` values were retuned** for basic mobs. (`tg-apis.md`)
- [ ] **Nothing branches on `forceMove()`'s return for held items.** (`tg-apis.md`)

### Unit tests
- [ ] **Test calls use positional arguments** where the running override has no parameter names. (`dm-language.md`)
- [ ] **Vacuum fixtures use a space turf, not nullspace.** (`testing-and-builds.md`)
- [ ] **Tests use literals, not Voidcrew defines**, which are not yet defined where tests compile. (`testing-and-builds.md`)
- [ ] **No `TEST_FOCUS` line is left in the diff.** (`testing-and-builds.md`)
- [ ] **A cluster of failures was traced to its first runtime.** One runtime aborts only its own proc, and later assertions then fail against half-built state. (`dm-language.md`)

# Taking over, transforming, feeding and poisoning

How players change what a mob is, who controls it, and what goes into it. Mostly about NPC basic
mobs (`/mob/living/basic`). Paths are repo-relative. **VC** marks Voidcrew code.

## Taking over

### `sentience_type` decides who can take over a basic mob
The sentience potion and the transference potion work only on a basic mob whose `sentience_type`
equals theirs (`SENTIENCE_ORGANIC`), and every basic mob defaults to that. The comparison is exact,
and the base `/mob/living` version returns FALSE, so carbons are never valid. The sentience potion
runs a ghost poll, puts the ghost in the mob and binds it to the creator; the transference potion
moves the user's own mind in, copies their faction and kills their old body. When a client logs
in, the mob's AI turns off; when it logs out, the AI comes back.
Both potions are reachable in Voidcrew: lightpink and rainbow slime extracts (ship xenobiology
modules on the Phalanx and Nanobead carry live slimes and a processor), and two ruins map sentience
potions directly. The lazarus injector uses the same type check.
Ask: must this mob stay an NPC? What does the feature do if a player is driving it (its routine
stops, it walks off, it talks)?
Safe pattern: set `sentience_type = SENTIENCE_HUMANOID` (Voidcrew prisoners, traders, loiterers,
patrons and rescue targets do) or `SENTIENCE_NONE` (antag-ruin themes). Every new Voidcrew basic mob
that skips this accepts both potions and the lazarus injector.
Where: `code/__DEFINES/mobs.dm:359-364`, `code/modules/mob/living/basic/basic.dm:90,299-300`,
`code/modules/research/xenobiology/xenobiology.dm:706-750,777-822`,
`code/modules/reagents/chemistry/recipes/slime_extracts.dm:392-397,555-560`,
`code/datums/ai/_ai_controller.dm:572-583`.

### Mind swap and admin possession
The mind swap spell needs a living target with a mind and a key, so it cannot enter a mindless NPC,
and no Voidcrew source for it was found. Admins can possess anything; that is fine, but the feature
should not break (runtime, lose track of the mob) when it happens.
Where: `code/modules/spells/spell_types/pointed/mind_transfer.dm:80-86`.

## Transforming

### Polymorph deletes the mob and leaves a random one
`wabbajack()` builds a brand-new random mob (an animal, a xeno, a human body, a borg, a slime and
so on), then `qdel`s the original, so every list and blackboard that held it loses it and the
feature's `Destroy()` handling runs as if the mob had simply vanished. The new mob is outside all
of the feature's logic and may be hostile. Sources in Voidcrew: the polymorph wand in prime-tier
research loot and the chaos staff in occult loot.
Ask: does losing the mob this way skip a penalty (an escape fine, a death rule)? What is the random
mob left standing in the feature's room?
Safe pattern: return `STOP_WABBAJACK` from `COMSIG_LIVING_PRE_WABBAJACKED`, and block
`COMSIG_PRE_MOB_CHANGED_TYPE` too, as the vestige ascension bosses do. `TRAIT_NO_TRANSFORM` also
stops it.
Where: `code/modules/mob/living/living.dm:1444-1449,1488-1707`,
`voidcrew/modules/loot/themes/research.dm:75`, `voidcrew/modules/loot/themes/occult.dm:74`,
`voidcrew/modules/antag_ruins/ascension.dm:502-507`.

### Revival: strange reagent and the lazarus injector
Strange reagent revives any dead mob with `MOB_ORGANIC` biotype, and non-carbons can simply be
splashed; it fails on husks, suicides and badly damaged bodies. The lazarus injector revives
matching-sentience mobs with full heal, befriends the reviver and replaces the mob's faction
(neutral, or the reviver's own if the injector was EMP'd). Defibrillators work on carbons only.
Voidcrew cloning vats clone only a living, conscious human who imprinted beforehand, so NPCs cannot
be cloned.
Ask: the feature already reacted to the death (removed the mob from a roster, started a pickup,
spent a penalty). What happens when the mob stands up again? Is reviving a form of treatment the
design forbids?
Safe pattern: handle revival on purpose: block it (for example by treating the death as final and
removing the body at once) or listen for revival and restore the mob's state.
Where: `code/modules/reagents/chemistry/reagents/medicine_reagents.dm:1010-1052`,
`code/modules/mining/equipment/lazarus_injector.dm:26,37-44`,
`code/modules/mob/living/living.dm:2759-2783`, `voidcrew/modules/cloning/cloning_vat.dm:281-290`.

### Husking, monkeyfying, taming, faction changes
Husking works on any living mob. Monkeyfying and humanizing are carbon-only. The `tameable`
component befriends whoever feeds the mob (it listens for `COMSIG_MOB_ATE`). `befriend()` adds the
friend's ref to the mob's faction and friends list, which changes what its AI, and turrets that
read faction, will attack.
Ask: can feeding, reviving or taming change whose side the mob is on?
Where: `code/modules/mob/living/status_procs.dm:501-510`, `code/modules/mob/transform_procs.dm:7,47`,
`code/datums/components/tameable.dm:26,58-60`, `code/modules/mob/living/living.dm:2774-2783`.

### Antagonists and pacification
A mindless NPC cannot be made an antagonist. `TRAIT_PACIFISM` does nothing to basic mob AI; no basic
mob planning code checks it.

## Feeding and poisoning

### Basic mobs do not take in reagents
Basic mobs have no reagent holder unless their type creates one (carbons, turtles and snails do),
and `expose_mob()` returns early without one. So pax, drugs, poison, sedatives, sleep gas, smoke and
foam do nothing to them. Reagent subtypes can still act on touch in their own override: plasma adds
fire stacks. `basic_eating` never passes a food's reagents on either: eating heals or hurts by a
flat amount, then deletes the food or puts it in the mob's contents. A poisoned meal is a normal
meal.
Ask: does the design expect chemicals to matter (a sedative, a poison, a medicine)? If yes, the
feature must add it; tg will not.
Where: `code/modules/reagents/chemistry/reagents.dm:124-127`,
`code/modules/mob/living/carbon/carbon.dm:111`, `code/datums/elements/basic_eating.dm:48-55,79-86,105-113`,
`code/modules/reagents/chemistry/reagents/toxin_reagents.dm:147-151`.

### "Feed it" accepts any food from anyone
`basic_eating` lets anyone out of combat mode hand-feed any type in its food list. Food can come
from free vendors, cargo, plumbing, a big manipulator's monkey, or a pile left on a table (food on
tables and in fridges does not rot). A feature that pays for fed NPCs pays for all of those.
Ask: which of those sources count, and is automated care fine?
Safe pattern: see the vault's Automation audit and the "pay for work" rule in the traps skill's
`design-principles.md`.

# Antag Ascension — the endgame capstone tier

> [!note] Snapshot
> Written during the build. The work shipped to master in #123 (2026-09-07). Ascension unlocks after 90 minutes (`VESTIGE_ASCENSION_UNLOCK_TIME` in `voidcrew/_DEFINES/antag_ruins.dm`), not the test value below. Current behaviour: [[modules/antag_ruins]].

**Status:** BUILT 2026-07-25, uncommitted, compile clean (0 errors), **UNPLAYTESTED**. Framework +
3 bosses + 3 capstones + 3 arena maps + 3 sprite sheets. Timings are on **test values**; see below
before this goes near a real round.

**Reviewed 2026-07-25 (full second-model pass):** four bugs found and fixed same day — the victory
exit portal was invisible (bad icon state, now the stock anomaly portal), Specimen Zero's sweep fired
its whole volley in 0.9s instead of one aimed shot per 1.5s (deciseconds mixup), Cutout/Silence's
"switch their radios off" was a silent no-op (`set_broadcasting` is the open-mic flag; radios now
actually go dead for 45s via the EMP machinery), and the run's "return you to the patron" path could
never fire (it z-rejected all reservations; now it checks the ruin's area still stands). Everything
else — EMP override, Voice of God trigger regexes, lich_thrall reuse, orbiter/leash contracts, all
icon states, landmark contracts — verified clean. Known accepted edges: a body-swap inside the arena
escapes the death rule; the Warframe punches path obstacles for 0 damage.

The top of the [[Antag-boons]] ladder. A patron whose every trial you have fulfilled will, late
enough in the round, offer one last thing: it opens a way into a private arena, sends you through
**alone**, and what waits there is a boss on the hoarfrost/lich tier. Kill it and you walk out with
a deliberately round-warping ability. Die and the arena keeps the body.

## The rules

| Rule | Detail |
|---|---|
| **Gate** | Every trial that patron has, fulfilled. 3 for most patrons, 2 for changeling/cult. Read off the ckey-keyed `/datum/vestige_record`, so it survives death and can't be refarmed. |
| **Time** | `VESTIGE_ASCENSION_UNLOCK_TIME`, currently **60 SECONDS (test)**. Production value is 90 MINUTES, noted in the define's comment. |
| **Solo** | One mind goes in. No overmap object, no docking port — just a turf reservation the run owns and frees. Arena areas are `NOTELEPORT` so nothing shortcuts the walls in either direction. |
| **Death** | Body ghostized with no re-entry, then deleted. Nothing to clone, nothing to drag home, arena unloads behind you. **A retry is allowed** on a respawn that still meets the gate. |
| **One per soul** | `record.ascension_boon` locks out all three the moment a capstone is granted. |
| **Solo-defeatable** | Every boss faces exactly one player, always. Tuned as a hard solo fight, not a raid boss with the HP divided. |

Discovery is deliberate: the **Ascend** radial option appears only once you've maxed that patron out,
so it's a visible reward for finishing its work. Every *other* refusal (too early, already ascended,
mid-pact elsewhere) is spoken aloud by the patron rather than hidden.

## The three

### The Last Recitation — the Magister's Echo (wizard, the Athenaeum)
**Boss:** the Ancient Oracle, 1500 HP. Four abilities, all words used as weapons, each with a clean
counter: **Word of Falling** (says DOWN, knocks down everything in view — break line of sight),
**the Antiphon** (burns along all four axes — step off the axis), **the Called Word** (one forced
step per second for 6s, no other loss of control), and phase-two **the Last Line**, an 8-second
channel that ends the fight — unless you deal 200 damage inside the window, which makes it lose the
line and stagger. That is the patron's "talk over it" advice implemented as a mechanic. Phase change
at 50% is *the Stammer*.

**Capstone — Voice of the Word.** Power ×8, flat 3min cooldown for every order, 9 tiles in **line of sight**. Ignores
hearing, ear protection, name-focusing and magic resistance. Three new commands on top of upstream's
roster: mass **sleep** (~32s room-wide), mass **immolate**, and a **frenzy** that reuses the lich's
real possession status effect, re-attributed to the shouter with a rewritten `retarget()` (the parent
skips fellow thralls, so a fully-possessed room would otherwise just stand still).

### Specimen Zero — the Curator (abductor, the Menagerie)
**Boss:** the Mutant, 1500 HP, entirely telekinetic — it throws the room at you. **Sweep the Room**
strips every loose item within 7 tiles and volleys them at your *current* tile (so standing still
eats it; picking a lifted item up removes that shot). **Pin** marks a floor tile. **Repulse** shoves
you out and redistributes Sweep's ammunition. Phase two adds **Confiscation**: it rips your active
held item away and throws it back at you.

**Capstone — Greater Telekinesis.** A toggle, not a targeted cast. Out of combat, left-click lifts up
to **5** items into orbit around you; in combat, left-click hurls one at where you clicked and
right-click hurls all. Reach 9, throw range 12 at speed 4, +25 brute on top of the item's own
throwforce, 1s knockdown for bulky-or-larger. It yanks items out of other people's hands but not out
of bags. Shift/ctrl/alt/middle clicks pass straight through so normal play still works.

### The Standing Opponent — the Hollow Master (ninja, the Silent Dojo)
**Boss:** the Warframe, 1400 HP, and the only one of the three that **reads you**. It samples every
tick whether you're closing or kiting, commits to a stance, *says so out loud*, and re-weights its own
ability roll. **Iai** punishes kiting, **the Standing Guard** punishes mashing (deflect + riposte —
counterplay is to stop swinging), **Sweep of the Lower Hall** punishes hugging, and phase two adds
**Live Floor** plus a guard that starts catching bullets.

**Capstone — Machine Communion.** A passive and *two* buttons.

Passively grants `TRAIT_SILICON_ACCESS` + `TRAIT_AI_ACCESS`, so machines treat you as the AI.

**Machine Communion** (click, 8–60s cooldowns) — click anything within 9 tiles for a radial of 9
quickhacks scoped to what it is: Overload, Cut the Safeties, Bolts, Electrify, Kill the Power, Burst
the Lights, **Feedback Surge** (drains every cell a person carries and shocks them 5–60 burn scaled to
the charge), **Cutout** (same drain, kills their radio, silent), and Silence.

**Mass Hack** (no target, 2–3 min cooldowns, added 2026-07-28) — takes the room you are standing in,
7 tiles of line of sight, and does one of three things to every machine in it. This is the button that
puts the capstone on the Voice of the Word / Greater Telekinesis tier; the quickhack list alone was an
infiltration kit next to two fight-enders.
- **Overload the Room** (3 min) — up to 12 machines nearest-first buzz for 5 seconds, then all detonate
  0.2s apart at **full single-target strength**, heavy 1 / light 3 / flash 3 each. Lights burst free and
  outside the cap. This is a nuke by design (owner call, 2026-07-28): `EXPLODE_HEAVY` always dismantles
  a wall and `EXPLODE_LIGHT` takes one at `prob(hardness)`, so it strips the room to girders and
  **will breach a hull** if an outer wall is in the pattern. The caster is standing in the middle of it
  and gets the same five seconds everyone else does.
- **Arc Flash** (2 min) — 5 volleys 1.5s apart; each volley, everyone in the room but the caster takes
  one 14-burn arc from the nearest powered machine with LOS to them. `SHOCK_NOGLOVES|SHOCK_NOSTUN`.
  Iterates *victims*, not sources, so standing in front of ten machines is the same as one.
- **Wake the Machines** (3 min) — up to 8 free-standing (dense, non-door) machines become
  `/mob/living/basic/mimic/copy/machine/communion` friendly to the caster for 2 minutes, ×2 health and
  melee. The machines are consumed permanently. They know the caster and nobody else — crewmates
  included.

## Design notes worth keeping

- **The bosses are deliberately not `/mob/living/basic/boss` or megafauna.** `voidcrew_loot.dm`
  text-scans every ruin `.dmm` and hard-fails those strings outside a legacy whitelist. The stat tier
  is hand-copied, never inherited. See [[Mob-catalog]].
- **Arena templates bypass `SSmapping.map_templates` entirely.** `preloadTemplates()` only walks
  `_maps/templates/` and `/datum/map_template/ruin` subtypes and keys by `.name`, not `.id` — so an
  arena would never be registered. They set `mappath` directly and the run instantiates the typepath.
  Subtyping `/ruin` to get registered would be worse: it drops them into the seeding pool.
- **Arena areas are `requires_power = FALSE`.** No APC is coming. Without this every mapped light
  loads dead.
- **`/mob/living/basic/emp_act` deals maxHealth to robotic basic mobs** — one EMP grenade would have
  deleted the Warframe outright. Its `emp_reaction` is overridden to a stagger plus a small chunk.
- Every boss carries the matriarch's `handle_disengagement` anti-cheese clause, and the loot
  abilities are literal subtypes of the boss's own abilities, so retuning a boss retunes its drops.
- **A boon may grant more than one action.** `/datum/vestige_boon/spell` grants exactly the one in
  `spell_type` (which is also where the reward radial gets its icon), so Machine Communion overrides
  `grant()` to hand out Mass Hack alongside it. Both go on the *mind*, same as the parent, so they
  follow the player across bodies.
- **Mass Hack's machine filter is not `ismachinery`.** `communion_mass_machines()` drops atmospherics
  and plumbing (most of a room's pipework is machinery *and* under the floor — eating a distribution
  loop is an atmos incident, not a hack), anything at `invisibility > SEE_INVISIBLE_LIVING`, power
  terminals and turret covers, on top of `GLOB.blacklisted_malf_machines`.
- **Woken machines need `/datum/targeting_strategy/basic/not_friends`.** The stock mimic controller
  uses plain `/basic`, which only reads factions — and `befriend()` writes the owner's REF into the
  *mimic's* faction list, not the owner's, so a plain faction check does not match and the machine
  attacks whoever woke it. `not_friends` is the strategy that reads `BB_FRIENDS_LIST`.
- **But `not_friends` then makes factions worthless**, and this bit in playtest: it overrides
  `faction_check` to return FALSE unconditionally, so sharing `FACTION_MIMIC` stopped sparing anyone
  and a woken batch beat itself to death. Under that strategy the friends list is the *only*
  authority — `wake/execute` cross-befriends every machine in a batch after they are all built.
  Anything else that should be spared has to go on the list; adding a faction will not do it.
- **Arc Flash is deliberately not `tesla_zap`.** That proc chains, damages every machine and structure
  it hops through, electrolyses air on each landing, and recurses out of the room unbounded.

## Open

- **Unplaytested, and the balance is the real risk.** "Solo-defeatable but hoarfrost-tier" is a narrow
  target and 1400–1500 HP with damage-heavy kits is a guess. Expect the first live run to show these
  are either too hard for anyone not already stacked with boons, or trivial for someone who is. All
  the numbers are file-local defines, so tuning is a one-line change per boss.
- **Timings are test values.** Flip `VESTIGE_ASCENSION_UNLOCK_TIME` to 90 MINUTES before this is live.
  The base vestige schedule (`VESTIGE_FIRST_SPAWN_TIME` / `_INTERVAL`) is still at its own 15-second
  test values too — unchanged by this work, but they interact.
- Admin verb **Events → Open Vestige Ascension** skips the gate and drops you straight into an arena
  with the real death rule live. That is the playtest path.
- The Oracle arena lights itself with 38 `/obj/effect/light_emitter`s, built before the area power fix
  landed. Works fine; would be normal light fixtures if rebuilt.
- The frenzy command is the one capstone effect that antimagic still stops, because it reuses
  `can_be_lich_thralled()`. Deliberate seam, documented in the file.
- **Mass Hack is brand new and barely playtested.** Overload the Room being a full room-nuke is a
  deliberate owner call, not an oversight — it was built at heavy 0 / light 1 and raised to the
  single-target's heavy 1 / light 3 on request. Do not "fix" it downward. Wake the Machines is ×2 on
  both health and melee, which on a dense anchored machine is 200 HP hitting for 32–48, eight times
  over. Every scale is a file-local define.

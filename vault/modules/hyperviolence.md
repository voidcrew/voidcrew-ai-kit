---
name: Hyperviolence
description: Gore layer on top of tg's wounds — combined hit lines, bleeding NPCs, directional blood spray, growing pools, zero-G blood, stumps and skull wounds, gun executions, brain burst, gut spill and tether, aimed critical wounds, boss finishers
type: module
related: [Other-codebases, Mob-catalog, human_npcs]
last-touched: 2026-11-08
---

# Hyperviolence

> Makes fights read as brutal: one bold line per hit, blood that sprays and pools, heads that burst, guts that spill, and bosses that finish downed crew.

## Overview

Built on 2026-11-07 on branch `feature/hyperviolence`, from the gore survey in [[Other-codebases]] ("Gore sources"). It adds to tg's wound and dismemberment systems; it doesn't replace them. Lead rules:
- **No audio from other servers.** Only sounds already in the repo are used.
- **The brain always survives.** Head bursts and executions throw the brain out intact, with its mind and short of failing, so revival still works.
- **Head bursts need hard crit or death** (crits and automatic bursts). Executions need a helpless target.

## How it works

Shared hooks live in `voidcrew/modules/hyperviolence/_core.dm`; each part owns one body:
- `hv_add_hit_line(text, severity, self_text, range)` (hitlines): queues a bold line onto the hit being resolved; the attack line is held (`hv_hold_attack_message`) and sent with them as one message. Lines with no hit behind them flush next tick.
- `hv_blood_spray(dir, strength)` (blood): streak decals along a line, wall smears, drenches the first mob in the way.
- `hv_burst_head(dir)` (braingut): gibs the head and throws the brain 1-3 tiles.

Parts, each in `voidcrew/modules/hyperviolence/<part>/`:
- **hitlines**: combined messages (upstream edits marked VOIDCREW EDIT in `item_attack.dm`, `carbon_defense.dm`, `living_defense.dm`, `_species.dm`, `_wounds.dm`, `loss.dm`, `dismemberment.dm`); organic basic and simple mobs get `blood_volume` by biotype (`npc_blood.dm`); NPC blood overlay at 75/50/25% health (Aurora art).
- **blood**: spray on brute hits of 12+ after armour; pools grow from the base blood splatter as `bloodiness` rises, drawn 64x64 so they overflow their tile, and tier 3-4 pools run lobe decals onto up to 3 open neighbours (never through walls, doors, windows or into space); zero-G blood floats as beads (Paradise art) and lands when gravity returns (`refresh_gravity`, plus a 15 s sweep while any bead floats).
- **overlays_exec**: CM-SS13 stump and skull-wound overlays; gun executions (point-blank, HEAD or MOUTH selected, helpless target by tg's states only: crit, out cold, lying, cuffed, stunned or stamcrit, aggressive grab; 1.5 s wind-up). The execution is the gun's own round at the head with its damage doubled (`HV_EXECUTION_POINT_BLANK_MULT`) through tg's normal damage; it kills only if that damage kills, and bursts the head only if the round dealt 80+ to it (2026-11-08: the forced head top-up, forced oxygen kill, 200 max-health exemption and basic-mob 20%-health rule were removed). Human NPCs execute only if elite or boss (D4).
- **braingut**: brain burst; the intestines (`/obj/item/hv_intestines`) come out every time tg's chest organ spill happens (a `/obj/item/bodypart/chest/dismember` override; tg only spills on hard crit, death or curse). A living victim gets the disembowel wound (`/datum/wound/slash/flesh/critical/disembowel`) and a gut tether beam that drags and can be cut; a corpse just drops them.
- **crits**: six aimed crits as tg wound subtypes (eye, tongue, throat, aorta, skull, jaw), rolled in an `apply_damage` override; only carbon attackers crit, and human NPCs only if elite or boss (D4, `hv_can_land_aimed_crits()`, [[modules/human_npcs]]). Armour gates (`hv_crit_cover_rating`) stack the best worn armour with physiology armour, so cyberware plating (Slabskin, Dermal Mesh) counts; Atlas frame's TRAIT_NODISMEMBER blocks every burst, beheading and spill. Only carbons take crits (the basic-mob status-effect crits were deleted in human NPC phase E2).
- **corpses**: deleted in human NPC phase E2 (2026-11-08, HV-6, HV-8 to HV-11). Every human-looking combat NPC is a real human body ([[modules/human_npcs]]), so the corpse swap, the per-zone damage tally, the drawn-only gore on basic bodies (skull overlay, masked headless sprite) and the status-effect crits are gone; basic mobs that still drop tg corpses get tg's own even damage spread. `hv_death_throes()` (the shudder human NPCs give from their death signal) moved to `_core.dm`. Executions trigger on HEAD or MOUTH (one marked edit in `fire_gun()`) on carbons and on basic humanoids that are stunned, cuffed or held; a basic mob just takes the boosted shot.
- **finishers**: `/datum/hv_finisher` stage engine with an AI subtree; used by the hoarfrost matriarch, Black Knight, derelict alien empress and the Robust One. Never use `sound/effects/hallucinations/` sounds on real mobs (the matriarch once shipped the hallucination zombie growl).
- **visuals** (2026-11-08, branch `feature/gore-animations`): the animation pass, all code animation on existing sprites. The folder sorts last on purpose: it overrides procs of the other parts, and an override included before its declaration is silently dead. Every animation is a named `animate()` sequence (`tag =`, BYOND 515+) that ends where it began, so the server-side `transform` and pixel offsets never change and tg's lying turn, offsets, height filters and scaling stay right. Helpers in `_motion_core.dm`: `hv_vis_play(tag, steps)` (steps are `list(pixel_w, pixel_z, transform, time, easing)`), `hv_vis_play_over()` (non-parallel, only to hold a body upright over tg's fall; never on floating mobs), `hv_vis_release()`, `hv_vis_stop()`. Corpse poses are held by the animation and let go by `/datum/component/hv_motion_hold` on move, stand-up or revive. Hooks come from `/datum/element/hv_motion_hooks` (damage before and after, death, stat change, `*surrender`, lost limb) plus chained overrides:
  - Getting hit (`hit_reactions.dm`): flinch along the blow scaled by the tick's total damage (pellets add up; 40+ staggers), head snap, hit-stop (sever, burst, crit hold the flinch 3 frames, the victim flashes pale through a colour filter removed by timer, the attacker holds its pose; visual only), lurch toward a lost limb, `/datum/component/hv_limp` while one leg is gone.
  - Dying (`death_falls.dm`): a `set_lying_angle()` override points the fall away from a side blow that landed this tick (also for knockdowns); `hv_vis_death_kind()` picks headshot (instant drop), burned (curl), bled out (kneel and sway), executed (beat, then slump) or a hit (slide in the tile, twitches). A killing blow of 40+ slides the corpse one real tile next tick (`Move()` with a slow glide), never into walls, closed doors, standing mobs, space, lava, chasms or no gravity, nor while pulled, buckled, thrown or in a finisher.
  - Flying gore (`flying_gore.dm`): an `/obj/item/throw_at()` override tumbles parts marked `hv_vis_tumble` (`/datum/component/hv_tumble`: arc, spin, streaks, bounce, heads roll). Dismembered limbs fly along the last blow (`hv_vis_fling_dir`) instead of tg's random direction, stopping before space, lava and chasms; tumbling throws run at speed 1 and start on the next throw tick. Burst-head organs and arcing gibs come from an `hv_burst_head_apart()` override. Arterial spurts: a `/mob/living/carbon/human/bleed()` override spawns one pulsing temp visual per Life tick from a wound with `blood_flow` 3+, only while the heart beats.
  - Blood (`blood_motion.dm`): spray decals paint in by distance from the spray origin, wall smears run down (6 s), pools spread between sizes (`hv_pool_show()` override), floating blood drifts and sheds a fading bead. tg's `update_blood_color()` stops all of a decal's animations when more blood lands, so these get cut short then.
  - Guts (`gut_motion.dm`): the intestines unspool from the body; the tether exists at once but its beam fades in after (an existing test needs the strand at once); dragged guts slither (`Moved()`).
  - Executions and finishers (`execution_motion.dm`, `finisher_motion.dm`): the press (shooter leans in, victim trembles, still beat), a big muzzle flash with a light flash, hit-stop; the windup rear (scaled from the feet), victim lifts (stage var `hv_vis_lift`), the matriarch's dog shake, bisect halves sliding apart, a kill beat with hit-stop and a small screen shake for viewers (skipped for players with the screen-shake preference).
  - People losing (`npc_motion.dm`): `*surrender` trembles until they stand; `/datum/component/hv_crawl` in soft crit heaves each self-move and leans up to plead on `say()`; self-injection with a hypospray or medipen while badly hurt shakes. These ride the same tg actions the human NPC soft-crit and surrender AI uses.
  - Previews: GIFs simulated from the animate steps on real sprites, with a contact sheet, in the main checkout's ignored `data/gore-animations/` (`index.html`, `gifs/`, `tools/` to regenerate).

Tunables are in `voidcrew/_DEFINES/hyperviolence.dm` and are untuned guesses.

## Key files

- `voidcrew/modules/hyperviolence/` — all parts
- `voidcrew/_DEFINES/hyperviolence.dm` — shared defines and tunables
- `voidcrew/modules/hyperviolence/visuals/` — the animation pass; its tunables are in its own `_defines.dm`
- `voidcrew/modules/unit_tests/voidcrew_hyperviolence_*.dm`, `voidcrew_hv_finishers.dm` — tests (`voidcrew_hyperviolence_visuals.dm` checks transforms and offsets come back and holds are released)

## Related systems

- [[Other-codebases]] — where each piece came from, with licences.
- [[Mob-catalog]] — the bosses that got finishers.

## Status & known issues

- Status: `alpha` — compiled and unit-tested, not playtested.
- [ ] Balance numbers untuned (crit odds, spray chance, finisher break threshold, tether ranges).
- [ ] Guts items never decay.
- [ ] Shotgun pellet summaries and some alien/hulk attack paths are not routed through the combined line.
- [ ] Animations (visuals) are compiled and unit-tested on the server side only; nobody has seen them in a client. Named sequences, matrix interpolation and long held poses on corpses need an in-game look.
- Last meaningful change: 2026-11-08

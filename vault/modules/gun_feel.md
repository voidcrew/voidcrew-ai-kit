---
name: gun_feel
description: Shiptest-style firing feel for every gun: directional camera kick, muzzle flash and light, flying casings, fuller gunshot sounds, bullet streaks, impact sounds, hit flinch, NPC blood and faster bullets
type: module
status: wip
last-touched: 2026-11-07
---

# gun_feel

> Makes shooting feel punchy, after Shiptest: what you see, hear and feel when a gun fires and a bullet lands. It changes no aiming rules.

## Overview

Applies to every existing gun; it adds no new guns. Each shot kicks the shooter's camera back along the line of fire, flashes and lights the muzzle, and throws a casing that arcs, bounces and skids. Gunshots use Shiptest's fuller recordings at a steady pitch. Bullets fly as a long glowing streak, faster than tg's (pistols 25, rifles and SMGs 33, shotgun 28.6, .50 sniper 50 tiles/s). Near misses whizz, hits make the target flinch, impacts sound like what they hit, and human NPCs bleed.

The research behind it (a ranked comparison of Shiptest and tg shooting, with citations in both repos) is summarised under "Shiptest shooting-feel code" in [[Other-codebases]].

## How it works

Everything is a chained override in the module, which loads after `code/`:

- **Kick**: `shoot_live_shot()` calls `gun_feel_on_shot()`, which calls `gun_feel_recoil_camera()`. The kick is a named parallel `animate()` on the client (`tag = GUN_FEEL_RECOIL_ANIM_TAG`) that starts and ends at the client's resting offset, so it never drifts the view or fights scopes, choking or shake. It's skipped for players with the screen-shake darkening preference and while scoped. Kick strength is per class (`gun_feel_pick_class()`, from type, weight and size). The old `recoil` var adds 0.15 tiles per point. Upstream `shake_camera` on fire is removed in `gun.dm` (VOIDCREW EDIT).
- **Muzzle flash**: `/obj/effect/temp_visual/gun_feel_muzzle_flash` (tg's `muzzle_bullet` state), rotated to the shot angle and placed on the barrel in the shooter's `vis_contents`. A reused `moblight/gun_feel_muzzle` cone light is on for 0.3 s; repeated shots extend it. Not shown for suppressed, energy, hitscan-with-muzzle or opted-out casings.
- **Casings**: ballistic `handle_chamber()` stamps an eject angle; the `bounce_away()` override adds `/datum/component/movable_physics` (ported from Shiptest, processed by `SSmovable_physics`). It moves tiles only through `Move()`, never ends on a dense turf, and removes itself when settled, after 3 s, or when the casing is moved or picked up. At most 60 casings fly at once; past that they drop the old way. Floor casings get a random 22.5° turn and some scatter.
- **Sounds**: `vary_fire_sound = FALSE` on ballistics. Energy guns get ±6% pitch through `gun_feel_fire_frequency()`. Stock shot files are swapped for Shiptest's per class at Initialize (`GLOB.gun_feel_fire_sounds`), including for NPCs using `ranged_attacks`. SMGs, rifles and LMGs get per-class handling sounds. The shooter's own "You fire X!" line is removed (VOIDCREW EDIT in `gun.dm`).
- **Bullets**: `/obj/projectile/bullet` uses `icon_state = "gauss"` (.50 uses `gaussstrong`, slugs `gauss`; pellets keep `pellet`). Speeds are set per caliber family in `bullet_speed.dm`, with values in `voidcrew/_DEFINES/gun_feel.dm`. Damage is unchanged. Rockets, darts, arrows, rebar, foam, shrapnel, turrets and bounty NPC rounds keep their speeds.
- **Impacts**: bullet `hitsound` and `hitsound_wall` are nulled; a chained `on_hit` plays metal, glass, stone, wood, snow or flesh by what was hit. There are no ricochets. Flesh hits play at full volume.
- **Near miss**: a chained `scan_moved_turf()` whizzes and flinches conscious mobs within 1 tile, once the bullet is 3+ tiles from the muzzle. Suppressed rounds don't whizz.
- **Flinch**: a chained `/mob/living/apply_damage` plays a small relative `pixel_w`/`pixel_z` shake on brute or burn hits that have an attacker item or direction. It's capped and rate-limited, and never touches `transform`.
- **NPC blood**: organic troopers, ambient NPCs, mission survivors and outpost staff get `BLOOD_VOLUME_NORMAL`. Basic mobs never run `handle_blood`, so it's cosmetic only.

## Key files

- `voidcrew/modules/gun_feel/gun_feel.dm`: gun classes, per-shot hook, camera kick
- `voidcrew/modules/gun_feel/muzzle_flash.dm`: flash effect and cone light
- `voidcrew/modules/gun_feel/casings.dm` and `movable_physics.dm`: casing flight, the physics component and subsystem
- `voidcrew/modules/gun_feel/sounds.dm`: pitch, fire and handling sound swaps
- `voidcrew/modules/gun_feel/impacts.dm`: bullet sprite, impact sounds, near miss
- `voidcrew/modules/gun_feel/flinch.dm`, `npc_blood.dm` and `bullet_speed.dm`
- `voidcrew/modules/gun_feel/sound/` with `attribution.txt`: 53 Shiptest sounds, about 1 MB. Most fire sounds trace back to CEV Eris; `pistol/shot.ogg` is CC BY-NC-SA (TGMC), which is allowed under the no-monetization ruling
- `voidcrew/_DEFINES/gun_feel.dm`: every tunable
- `voidcrew/modules/unit_tests/voidcrew_gun_feel.dm`
- Upstream edits (VOIDCREW EDIT): `code/modules/projectiles/gun.dm`, `guns/ballistic.dm`, `guns/ballistic/revolver.dm`, `guns/energy.dm`

## Related systems

- [[Other-codebases]]: the Shiptest comparison this came from, and asset licence rules
- [[Progression]]: faster bullets are a straight buff to every gun; gear ratings don't model projectile speed
- [[modules/npc_ships]]: pirate NPCs fire the faster rounds and now bleed

## Status & known issues

- Status: `wip`. PR #502 (`feature/gun-feel`), opened 2026-11-07 after the owner playtested it; not merged yet.
- Shouldering (wield delay and hip-fire spread) was ported and then removed at the owner's request; aiming is tg's.
- [ ] NPC shots still vary in pitch: `ranged_attacks` and `fire_projectile` hard-code `vary = TRUE`
- [ ] Bounty AI weapons read `initial(gun.fire_sound)` and keep tg's sounds
- [ ] Buckshot pellets keep tg's `pellet` sprite (Shiptest's is the same); a short pellet streak would be new art
- [ ] Shiptest's casing art isn't ported (its spent/live state scheme differs from our `-live` states)
- Last meaningful change: 2026-11-07

## Ideas / future work

- A damage retune to go with the faster bullets (Shiptest's 9mm does 20; ours does 30)
- The mechanics Shiptest has that this leaves out: safeties, aim down sights, slot attachments, ammo HUD, jams and cleaning, revolver hammers, faster semi-auto, reload timing

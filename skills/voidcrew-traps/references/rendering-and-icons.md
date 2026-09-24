# Rendering and icon traps

Icons, overlays, planes, lighting and client images. Paths are repo-relative. The common thread: DM never checks icon state names at compile time, and a missing state draws nothing rather than an error sprite.

## Missing icon states

### A missing icon state makes the atom invisible, and nothing reports it
The compiler does not check `icon_state` strings, and a state absent from the DMI renders as nothing. The failure often comes from code far from the subtype you wrote: a parent proc, a component, or a suffix the base class adds. Whenever you point an atom at a new DMI, list that DMI's states and compare them with every state name the whole parent chain can apply. `icon_exists(file, state)` lets code guard optional states.
Where: `code/__HELPERS/icons.dm` (`icon_exists`).

### Ammo casings append `-live` to their icon state while loaded
`/obj/item/ammo_casing/update_icon_state()` sets `icon_state = "[initial(icon_state)]-live"` whenever `loaded_projectile` is set, and it runs on spawn. A custom casing whose DMI has `foo` but not `foo-live` is invisible from the moment it spawns, and a caseless round is loaded its whole life, so it is never visible. Add the `-live` state, or copy the rocket casing: override `update_icon_state()` with `. = ..()` then `icon_state = "[base_icon_state]"`.
Where: `code/modules/projectiles/ammunition/_ammunition.dm`, `code/modules/projectiles/ammunition/ballistic/rocket.dm`.

### A fork subtype that swaps `icon` still inherits the parent's state names
If a Voidcrew mob subtype points `icon` at a fork sheet, every state string the parent hands to components still applies. `/datum/component/appearance_on_aggro` writes `aggro_state` straight onto `icon_state` with no existence check, so a hivelord re-skinned onto a sheet without `hivelord_alert` looked fine idle and vanished the moment it found a target. Grep the parent chain's `Initialize()` for every state it names (`aggro_state`, `dead_state`, `"[initial(icon_state)]_attack"` patterns) and check the new sheet. To override, re-add the component in the subtype's `Initialize()`; components default to `COMPONENT_DUPE_HIGHLANDER`, so yours replaces the parent's.
Where: `code/datums/components/appearance_on_aggro.dm`, `voidcrew/modules/mob/living/simple_animal/hostile/mining_mobs/hivelord.dm`.

### Radio overlay states resolve against the radio's own icon file
`/obj/item/radio` draws `overlay_speaker_idle`, `overlay_mic_idle` and their active twins as bare state strings on its own `icon`. A radio subtype with a custom `icon` renders error overlays unless it nulls those vars, as `/obj/item/radio/headset` does, or ships matching states.
Where: `code/game/objects/items/devices/radio/radio.dm`, `code/game/objects/items/devices/radio/headset.dm`.

### Copying `icon` and `icon_state` from a greyscale item breaks it
GAGS items are drawn from `greyscale_config` and `greyscale_colors`, not from a fixed state in their `icon`. Copying only `icon`/`icon_state` from a greyscale donor gives a blank or error sprite. Copy the greyscale vars too, or use a non-greyscale donor.
Where: `code/game/atom/atom_greyscale.dm`.

### `apply_dynamic_human_appearance()` overwrites `icon` at runtime
Troopers and outpost NPCs build their look from an outfit at runtime, so an `icon =` override on a trooper subtype is dead code. The Voidcrew gate is `use_dynamic_appearance = FALSE` on the subtype.
Where: `code/__HELPERS/dynamic_human_icon_gen.dm`, `code/modules/mob/living/basic/trooper/trooper.dm`, `voidcrew/modules/mob/living/simple_animal/hostile/pirate.dm`.

### `flick()` cannot hold a state
`flick()` plays a state once and hands control back to `update_icon_state()`. To keep a visual on for a while, listen for `COMSIG_ATOM_UPDATE_ICON_STATE` and set your state after the atom's own update, then remove the listener when the effect ends.
Where: `code/__DEFINES/dcs/signals/signals_atom/signals_atom_main.dm`.

## Mob overlays

### Worn arm hardware cannot cover the hand with one overlay
Voidcrew worn cyberware draws at `-CYBERWARE_WORN_LAYER` (31.5), deliberately under clothing. The bodypart draws the hand as a separate image at `-BODYPARTS_HIGH_LAYER` (25), which is above `UNIFORM_LAYER` (28). Bare skin therefore paints over chrome on the hand, and raising the chrome layer would lift all chrome above clothing. Emit a second overlay, as tg's arm implants do: `"[get_overlay_state()]_hand"` at `-BODYPARTS_HIGH_LAYER`, next to the normal arm plate. `/obj/item/organ/cyberimp/arm` does this already; anything on the generic cyberware base must override `get_overlay()`. The sheet needs both states per side, and `icon_exists()` keeps it a no-op when the hand plate is missing.
Where: `voidcrew/_DEFINES/cyberware.dm`, `code/__DEFINES/mobs.dm`, `code/modules/surgery/organs/internal/cyberimp/augments_arms.dm`.

### Arm implant inhands draw the tool only
An arm implant with `aug_overlay` already draws its housing on the limb through the bodypart overlay, whether the tool is out or not. An inhand sprite that also draws the housing stacks a second copy, and because inhands anchor at the hand while limb overlays anchor at the arm, it floats on the bicep. Inhand states show the blade or tool alone. Keep worn limb overlays no wider than the limb.
Where: `code/modules/surgery/organs/internal/cyberimp/augments_arms.dm`.

## Client images and animation

### A client image attached to the target is hidden by walls just like the target
Raising an image's plane or layer gets it through darkness, never through walls; occlusion happens before layering. For any "see X through walls" marker, attach the image to the viewer's own turf and offset it with `pixel_w`/`pixel_z` to sit over the target, as tg's MODsuit sonar ping does. Keep the offset current with `COMSIG_MOVABLE_MOVED` on both ends, and tear the image down on target death, deletion, leaving range, and viewer relog (`COMSIG_MOB_LOGIN`). A world-space `/obj/effect/temp_visual` cannot do this.
Where: `code/game/objects/effects/temporary_visuals/miscellaneous.dm` (`/obj/effect/temp_visual/sonar_ping`).

### Ending an orbit does not stop the spin on objects
`/datum/component/orbiter/end_orbit()` "stops" the spin with `SpinAnimation(0, 0)`, but `SpinAnimation` defaults to `parallel = TRUE`, which starts a new animation track and leaves the endless one from `begin_orbit()` running. Ghosts hide this because their float animation overwrites everything. A released object keeps circling its tile, even while thrown. Call `animate(thing)` with no other arguments to clear all tracks when a non-mob leaves an orbit, before starting any new spin.
Where: `code/datums/components/orbiter.dm`, `code/__HELPERS/visual_effects.dm`.

## Lighting

### A raw `new turf_type(old_turf)` swap must carry the lighting corners
ChangeTurf saves and restores the four `lighting_corner_*` refs and `dynamic_lumcount` around its `qdel`/`new` pair. A raw swap gets the type defaults, null corners. The next light source then generates new corners, and a new corner writes itself into all four adjacent turfs, replacing a neighbour's lit corner with an empty one. The result is boundaries lit on one side and black on the other. Any raw swap must call `release_light_for_raw_swap()` on the old turf, read its corners, then call `adopt_lighting_from_raw_swap()` on the new one.
Where: `voidcrew/edits/turf.dm`, `voidcrew/datums/mapgen/PlanetGenerator.dm` (caller), `code/modules/lighting/lighting_corner.dm`, `code/modules/lighting/lighting_source.dm`.

### "Wait until lighting is done" must count `current_sources` and must not wait for zero
Each non-resumed `SSlighting.fire()` moves the whole `sources_queue` into `current_sources` and leaves the queue empty, so a check of the queues alone can read "settled" in the middle of a drain. A live server also never reaches zero: moving lit mobs, fires and weather refill the queues forever. Scope any wait to the area you care about, count `current_sources`, and stop when the backlog stops reaching new lows. A tiny non-zero count in a timeout means the predicate is wrong, not that work is pending.
Where: `code/controllers/subsystem/lighting.dm`, `voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm` (`wait_for_lighting_settle`).

## Planes and client rendering

### Headless tests cannot see client-side rendering bugs
Plane master `show_to()` works through the mob's `canon_client`, which a clientless test world does not have, so plane, HUD and popup bugs pass every unit test. Verify them in a live client. Bugs that only hit clients connected before some mid-round change are cheap to confirm: an affected player who relogs is fixed. A known case, now fixed: a mid-round `max_plane_offset` increase (the first multi-z load, such as the Colosseum) built new plane masters without showing them, which let space show through walls. Any code that adds planes mid-round must also show them, as `build_plane_groups()` now does.
Where: `code/_onclick/hud/rendering/plane_masters/_plane_master.dm`, `code/_onclick/hud/hud.dm` (`build_plane_groups`).

## Image tooling

### Pillow's `getbbox()` compares only alpha on RGBA images
Since Pillow 9.4, `getbbox()` on an RGBA image scans only the alpha channel by default. `ImageChops.difference(a, b).getbbox()` on two renders that are opaque in the same places returns `None` however different the colours are. Use `getbbox(alpha_only=False)`, convert both images to RGB first, or compare file hashes when byte equality is enough.
Where: any Python script that diffs renders, such as work around `tools/ship_previews/`.

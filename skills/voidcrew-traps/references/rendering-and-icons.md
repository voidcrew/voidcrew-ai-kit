# Rendering and icon traps

Icons, overlays, planes, lighting and client images. Paths are repo-relative. The common thread: DM never checks icon state names at compile time, and a missing state draws nothing rather than an error sprite.

## DMI files

### IconDiffBot needs the Description in a `zTXt` chunk
BYOND reads a DMI whose state list is a plain `tEXt` chunk, but CI's IconDiffBot2 fails the PR with "Cannot find the description chunk, make sure that a proper zTXt chunk exists, and is placed before the IDAT chunks". DMIs written by PIL or hand scripts often use `tEXt`. Write the Description compressed as `zTXt`, before the first `IDAT`, the way BYOND saves it.
Where: any generated `.dmi`; `voidcrew/modules/hyperviolence/braingut/icons/gore_guts.dmi` on PR #509.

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

## A vis_contents picture draws over its parent's overlays (found 2026-11-09, Mantis swing)
An object in a mob's `vis_contents` draws over all of that mob's overlays (held items, worn clothing), whatever
float layer you give it, negative ones included. So a far-arm effect shown that way covers the near hand's held
item. To put it behind, cut it with an inverse alpha mask built from the overlay that must stay in front (for
example the near hand's held sprite at the current facing), and rebuild the mask when the mob turns or the item
changes.

## SIDE_MAP: rows beat layers (found 2026-11-09, Mantis/Gorilla finisher rigs)
The game runs `map_format = SIDE_MAP` (`code/world.dm`). BYOND sorts by screen row first (turf y plus `pixel_y`), and
`layer` only orders things on the same row. A stand-in piece centred with `pixel_x/pixel_y = -32` sits one row in front
of the mob it belongs to, so every layer you give it is ignored against neighbouring mobs: a "behind the target" blade
draws over the target. Centre pieces with `pixel_w`/`pixel_z` (visual only, no row change) and put each piece on the row of
the body it must sort against, then set its layer. vis_contents/underlays with negative layers also didn't sort under a
body in the client; separate objects on the right row with explicit layers are what worked. Check occlusion in a real
client recording, never a composite.

## Heavy thrown items shove what they hit
tg's `dismember()` throws the limb or head; a head (WEIGHT_CLASS_BULKY) that hits a mob steps it a tile
(`/atom/movable/hitby`). A finisher that pops a head next to the attacker can knock the attacker back a tile and end the
finisher early. Take the part off without the throw when it should stay put.

## Moving an object one tile glides it
An object moved to the next tile with Move/forceMove animates the step unless `animate_movement = NO_STEPS`. Puppets or
props relocated mid-animation will visibly slide unless you set that.

## A stretched one-pixel line breaks up when it turns (found 2026-11-09, monowire garrote)
A 1 px line drawn by stretching a sprite with a transform must turn about the middle of its base pixel and start half
a pixel early, or its ends land a pixel off. One tween across a big turn (40 degrees or more) makes the line thinner
than a pixel mid-blend, so it flickers into fragments: split big turns into several short beats.

## The gore animation pass reacts to every finisher and limb loss (found 2026-11-09, PR #512 merge)
`voidcrew/modules/hyperviolence/visuals/` rears the attacker back (scaled 12%, tipped 7 degrees, shifted) in every
finisher wind-up and reels a body whenever a limb is lost. A move with its own poses and timing must opt out, or its
effects start from where the hand was before the rear-up and its victim staggers while the limb is still drawn on.

## Whole tiles decide the SIDE_MAP row (found 2026-11-09, Gorilla slam)
A `pixel_y` of 1 to 31 either way keeps an object on its own row, where layer decides; at 32 it changes row. tg's
64x64 ring and dust effects (drawn from -16,-16) therefore still draw over a body lying on the row above. Put a floor
effect on the tile's own row and floor layer, not on the shared game-plane effect.

## A picture made at runtime is drawn as nothing until the client has fetched it (found 2026-11-09, Gorilla puppet rig)
An `/icon` built at runtime (`getFlatIcon()`, `Blend()`, cuts) is a new file each client must fetch before it can draw
anything that uses it. Until it lands, an object showing it is drawn as nothing. Hide the real thing in the same tick
and it vanishes for that long: two or three frames on a quiet machine, most of a second on a busy one. Several such
pictures land one by one, so a body can stand armless while its arms are still on their way. Keep something that needs
no new picture on screen until the new ones can be drawn: the puppet rig stands a copy of the body's own `appearance`
there, cut out by an alpha mask whose `render_source` is an object drawn from the SAME file as the puppets (one
`/icon` with a state per picture), so the copy goes and the puppets show in one frame. Swapping a visible object's
`icon` for a fresh picture blanks it the same way: draw the new one as an overlay over the old.
Where: `voidcrew/modules/hyperviolence_gorilla/chrome_puppet_rig.dm` (`conceal()`, `/datum/chrome_rig_sheet`, `repaint()`).

## The client keeps fetched pictures between sessions, so a repeated recording hides the wait
The same scene recorded twice builds byte-identical runtime pictures, which the client already has from the last run:
nothing is fetched and the vanish above never shows. Recordings of anything drawn from runtime pictures must give the
bodies a look the client has never seen (the recorder's `gf_*` rows tint every worn item by a shade too faint to see).
A clean recording of a stock scene proves nothing about what a player sees the first time.

## Copying an `appearance` onto an object does not copy the facing
`thing.appearance = mob.appearance` brings the icon, overlays, transform, offsets, layer and filters, but the object keeps
its own `dir` (SOUTH for a new one): a copy of a mob facing north stands facing the viewer. Set `dir` as well, as tg's
decoy effect does. It does not bring `vis_contents` either, and `add_filter()` on the copy rebuilds its filters from its
own `filter_data`, dropping the copied ones unless that list is copied too.

## One straight animate step between two turns half a turn apart shrinks the thing to nothing
`animate(transform = ...)` from a 90 degree turn to a 270 degree one blends the matrices straight through zero: the
sprite shrinks away and grows back. tg's grab flips a lying body to face the grabber, so "how it lies" and "how the
move holds it" are often exactly half a turn apart. Cut any turn over 90 degrees into short steps the way you want it
to go (the backbreaker's hoist, the rig's arm swings).

## Big scaled pictures and lighting them (found 2026-11-16, landing view)

Where: `voidcrew/modules/landing_animation/landing_view*.dm`.

- **An overlay's pixel offset is not scaled by its parent's transform.** Each overlay scales about its own middle, so a picture made of offset overlays spreads apart or bunches up when the parent is scaled. Scale and move each part itself (`Scale(s)` then `Translate(offset * s)`), or make the whole thing one `KEEP_TOGETHER` group.
- **A `KEEP_TOGETHER` group is scaled without smoothing; a single sprite is scaled bilinear.** A planet or cloud drawn many times its size must be plain sheets, not a kept-together group.
- **A screen object whose icon reaches past the edge of the view widens the client's viewport** and pushes everything off centre. Anchor big screen art the way parallax does (`CENTER-7,CENTER-7` with 480 px icons).
- **Copies of real tiles cost the client frame rate by the tile, drawn or not** (alpha 0 and off screen included). 16,000 copied tiles gave 2-10 pictures a second. Hand each viewer only the chunks their own screen can show, a few per tick, and take them back afterwards.
- **`BLEND_MULTIPLY` does not respect transparency.** A multiply quad over nothing is drawn as an opaque quad of its own colour. Never multiply light over anything that is not fully covered underneath.
- **Do not bake light into a picture of the world.** Anything drawn over space is lit by the lighting plate already; it only looks unlit because space turfs relay to the emissive plate (`EMISSIVE_SPACE_LAYER`), which cuts them out of lighting. Block that with a relay of your own mask to `RENDER_PLANE_EMISSIVE` in `GLOB.em_block_color`, and relay a plane of light onto `RENDER_PLANE_LIGHTING` (plane number above `RENDER_PLANE_TURF_LIGHTING` so it draws over the turf lighting). Night vision and observers then see it as they see the real thing.
- **A planet tile's light is two things**: the area's base lighting (`base_lighting_color` x `base_lighting_alpha`, surface) and the tile's lighting object (four corners, `cache_r/g/b`; caves, ruins, anything that lights itself). Ground that glows (lava) is full bright whatever the light.
- **Daylit ground only lights a hull once the hull stands on it** (ambient bleed, `voidcrew/edits/lighting.dm`), and in transit the hull's edge is lit by starlight. A hull changes colour the instant it lands unless the transit turfs around it are made to cast the ground's light first.
- **`rustg_dmi_create_png` writes a barely compressed RGBA file, and `new /icon(path)` keeps those bytes.** One engine pass (`icon.Blend("#ffffff", ICON_MULTIPLY)`) re-encodes it 16x smaller if the colours are few. A client can still hold still for up to a second when it receives a picture made at runtime, so hand it over long before it is needed.
- **`icon(file, state, dir, frame)` per state is slow; `GetPixel(x, y, state, dir, frame)` on one `/icon` per file is not.** And `GetPixel` with a dir that is not a real direction never returns: pipes keep a bitmask in `dir`.
- **`BlendRGB(a, b, 1)` returns `a`**: the gradient loops. Take the far end yourself.
- **One-argument `round(x)` floors.** Use `round(x, 1)` for nearest.
- **Shuttle landing ripples stay drawn over a landed hull until the end of `initiate_docking()`**, several ticks after the hull has moved. `remove_ripples()` right after the move in `takeoff()`.
- **Unit tests are compiled before `voidcrew/_DEFINES`.** A voidcrew `#define` used in a test is an undefined var; write the value with the name in a comment.
- **`key` and `to` are reserved words** as proc argument names.

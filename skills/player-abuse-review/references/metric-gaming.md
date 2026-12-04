# Metric padding and performance griefing

Any score a feature works out by counting things in the world can be moved by adding or removing
those things. Players will build a hundred lights, dump five hundred decals, fill a room with
junk, or put up forty doors, either to push a score where they want it or just to make the server
do more work. This file is about both. Paths are repo-relative.

### A ratio of fixtures can be padded from anywhere in the counted area
"Working lights / all lights in the area" goes to 100% if the player builds enough extra lights
somewhere nobody stands, such as an office corner, while the room that matters stays dark.
Removing broken fixtures raises the ratio too. The same goes for any "share of X that is OK":
sinks that work, doors that are powered, beds that are made. A count ("at least N chairs") is
padded by building N cheap chairs in a pile.
Ask: does this number describe what the NPC or player actually experiences, where they are?
Safe pattern: measure the experience, not the fixture list. For light, sample
`turf.get_lumcount()` on the tiles the NPCs actually walk and count the share that is "bright
enough" (saturate: a tile at 0.3 is as good as a tile at 1.0). That is four corner reads per
tile, so a few hundred tiles every few seconds costs nothing. It returns 1 when a turf has no
lighting object (fullbright or unlit-area setups), so keep a fallback. Coloured light sums the
three channels, so red emergency light reads as about a third as bright; pause the score during
a scripted light show.
Where: `code/modules/lighting/lighting_turf.dm` (`get_lumcount`),
`code/modules/power/lighting/light.dm` (`has_power` includes the light switch).

### Penalty counts saturate, and can be dodged by moving the mess
"100 minus 5 per decal" floors at zero after 20 decals, so counting the 500th decal is wasted
work. A penalty counted over a whole area can also be dodged by moving the mess to a tile that
still counts less (or not at all), or by hiding it in a closet or a bin (closet contents are not
on the turf).
Ask: which tiles should the penalty cover? Is hiding the mess the same as cleaning it (usually
yes, and that is fine)?
Safe pattern: count only on the tiles that matter (where the NPCs live), stop counting at the
floor, and treat "put in a container or a bin" as cleaned.

### Extra copies of a fixture must not multiply a reward
If an activity, a mood bonus or a payment is granted per fixture (per hoop, per bed, per
bookcase), building copies multiplies it. Per-type weights are safe: an NPC picks "play
basketball" once whether there are one or ten hoops.
Ask: is anything granted per object rather than per NPC or per activity?
Safe pattern: grant per NPC per time unit, and cap it.

### Capacity from counted structures
If capacity comes from "beds found" or "cells found", players build more beds or cells. If it is
found once at placement, later building is ignored, which players will read as a bug.
Ask: is capacity a design number (fixed, or bought) or a count of the world? Say which in the UI.
Safe pattern: fix capacity in a define or sell it as an upgrade. If it is found from the map,
find it once and document that building more does nothing.

### Scanned areas: every loop over tile contents is a lever
A proc that walks every tile of an area and every atom on it costs as much as the players make
it cost. Five thousand items dumped in a room turn a cheap five-second refresh into a heavy one,
and a flood fill that checks every atom on every tile for density does it once per NPC. Signal
handlers on every turf are not cheaper to set up.
Ask: what is the worst case if a player fills the scanned area with items? How often does it run,
and per what (per room, per NPC, per UI viewer)?
Safe pattern: compute shared data once per refresh (one passability map, then flood from each
NPC over it); use `density` and `is_blocked_turf()` rather than looping every atom; stop counting
at the cap; split rarely-changing scans (furniture) onto a slower cadence than fast ones; keep a
`CHECK_TICK` in any loop over a player-sized area.

### Light, sound and visual effects scale with what players built
A strobe that calls `set_light()` on every light in an area twice a second makes SSlighting
recalculate every source each time. With a hundred player-built lights that is a lighting storm.
The same goes for effects spawned per fixture and sounds played per door.
Ask: does the effect's cost grow with the number of player-built things?
Safe pattern: cap the number of atoms an effect drives (the nearest N), and change colour or power
at a low rate.

### Path and room builds grow with doors
A patrol or room map built from every door on an outpost costs roughly the square of the door
count (nearest-unvisited ordering with list membership checks), and runs in one go unless it
yields. Players build outposts with dozens of doors.
Ask: what does the build cost with 200 doors and a 150x150 outpost? Does it yield?
Safe pattern: cap the stops (the N nearest to where the patrol starts), cache the result and
rebuild only when a watched door changes, and `CHECK_TICK` inside the room flood.
Where: `voidcrew/modules/npc_ships/code/outpost_patrol.dm` (`rebuild`, `next_stop`).

### Surveys and UI payloads grow with the claim
A placement survey over "the outpost's bounding box plus a margin" is one entry per tile. A
sprawling outpost makes it tens of thousands of tiles and a static-data string of the same size.
Ask: what is the largest this payload can get? Who can trigger a rebuild, and how often?
Safe pattern: clamp the surveyed window to a fixed maximum, cache it, allow one survey at a time,
and keep large payloads in `ui_static_data()`.
Where: `voidcrew/modules/player_outposts/outpost_upgrades.dm` (`build_upgrade_survey`).

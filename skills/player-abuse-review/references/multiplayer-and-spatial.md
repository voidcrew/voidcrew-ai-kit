# Multiplayer and spatial

Who else is in the room, and what else is on the map. Paths are repo-relative. **VC** marks
Voidcrew code.

## Multiplayer

### Visitors can go anywhere on a player outpost
**VC** Player outposts have no door access system: nothing under `voidcrew/modules/player_outposts/`
sets `req_access` except checkpoint rebuilding, which clears it. Docked visitors, raiders and
residents can walk into every room, open every door that is not bolted, press every button and use
every machine whose code does not check membership. Management actions check `can_manage()` and
spending checks `can_spend()`; residents are a separate list. The outpost prison's ration
dispenser is an example of a members-only machine (owner, stewards, treasurers, residents).
Ask: for each control the feature adds (doors, buttons, consoles, dispensers, levers like the APC
and light switch), who may use it: the owner, members, or anyone? When a stranger misuses it, who
suffers (the owner's treasury, the owner's NPCs)?
Safe pattern: default player property to members only; give the owner a switch if visitors should
sometimes be let in; make the consequence of misuse land on the misuser where possible, and log
who did it either way.
Where: `voidcrew/modules/player_outposts/outpost_services.dm:60-64`,
`voidcrew/modules/player_outposts/outpost_prison_fixtures.dm:252-254`.

### "Staff" means anyone who is not the NPC
Features that react to "being hit by staff" or "staff nearby" usually count every non-NPC: the
owner, a visitor, a raider, a borg, a turret's projectile (`relay_attackers` reports its firer). So
anyone can make the NPCs angry at the owner, and the owner's own turrets can too.
Ask: who does the feature mean by staff, and can a stranger set it off on purpose?
Where: `code/datums/elements/relay_attackers.dm`.

### Two players, one UI
tgui's base `ui_act()` bails unless the window's cached status is interactive, and it does not
re-check between a player's click and the action. Voidcrew's outpost management panel re-runs
`ui_status()` inside `ui_act()`, and its ownership prompts re-validate after the `tgui_alert()`
returns. The ship bay install checks, yields for its map load, checks again, then pays. The upgrade
purchase has no yield between check and payment, so a double click only gets "already bought".
Ask: can two players (or two clicks) pass the check before either pays or claims? Does anything
yield (a map load, an alert, a sleep) between the check and the effect?
Safe pattern: claim the thing (set a "placing" flag, reserve the stock) before the first yield,
and check again after it.
Where: `code/modules/tgui/external.dm:87-92`, `code/modules/tgui/tgui.dm:378-382`,
`code/modules/tgui/states.dm:62-123`, `voidcrew/modules/player_outposts/outpost_management_ui.dm:185,282-302`,
`voidcrew/modules/player_outposts/outpost_ship_bay.dm:90-112`,
`voidcrew/modules/player_outposts/outpost_upgrades.dm:230-242,390-398`.

### Stale windows and stale data
A window left open shows data from when it last refreshed; a cached survey or map can be half a
minute old. Machines stop being interactive when unpowered or broken, but a UI opened before the
power cut may still send actions.
Ask: does every action re-check the world at the moment it runs?
Where: `code/game/machinery/_machinery.dm:632-684` (`can_interact`).

### NPCs as a proxy for PvP
Zones limit what players may do to other players. An NPC a player can provoke, release, arm or
deliver somewhere (a rioting inmate, an escaped creature, a monster from an experiment, a mob
carried to another ship) lets them hurt other players where they could not do it directly.
Ask: can a player aim the feature's hostile NPCs at other players, in a zone that forbids PvP?
Safe pattern: keep hostile NPCs leashed to their home, decide whether they may attack visitors,
and check the zone. See the traps skill's `design-principles.md` ("Zones limit PvP, not power").

## Spatial

### Docking ships and landing pads
**VC** Each player outpost has two reserve docks (56x40, north-facing) at the claim's corner, and a
ship arriving takes one, or a hangar or bay berth when a hangar elevator is installed. Before each
arrival the docks reset to their home positions, then `adjust_reserve_dock_to_shuttle()` moves and
can turn the dock to fit the ship (it swaps width and height when the ship's port is on its side).
The outpost construction console may build on the dock pads, and anything built there is deleted,
and anyone standing there gibbed, by the next landing. Upgrade placement avoids every docking
port's current rectangle and the reserve docks' home rectangles.
Ask: can a ship land on the feature, or on something the feature needs? Does the protected area
cover a dock turned sideways?
Where: `voidcrew/modules/overmap/code/controllers/subsystem/overmap.dm:1643-1682`,
`voidcrew/modules/player_outposts/player_outpost.dm:621-680`, `voidcrew/_HELPERS/docking.dm:8-58,104-117,220-224`,
`voidcrew/modules/player_outposts/outpost_construction.dm:74-81`,
`voidcrew/modules/player_outposts/outpost_upgrades.dm:270-305`.

### Placing a template over what is already there
A template load replaces turfs and adds its atoms, but atoms already on the footprint stay:
loose items, decals, and anything that walks onto the footprint while the load yields. They can end
up inside the new walls. A check made before the load ("no living mob here") is stale by the time
the load finishes.
Ask: what is left on the ground under the feature, and can someone step in during the load?
Safe pattern: sweep loose movables off the footprint (to the entrance side) before loading, and
re-check or push out mobs afterwards.
Where: `voidcrew/mapping/rotated_template_load.dm:80-146`,
`voidcrew/modules/player_outposts/outpost_upgrades.dm:313-329`.

### Distance rules follow what players build
A rule like "within N tiles of the outpost" measured from the outpost's area grows as players
build: every floor they add joins the area. A line of floor tiles carries the rule anywhere on the
claim, and grows anything that scans "the outpost plus a margin".
Where: `voidcrew/modules/player_outposts/outpost_upgrades.dm:336-364`.

### Z-levels, reservations and "where am I"
**VC** Player outposts own their z-level; the permanent ship bay is a turf reservation on a shared
level; ships are on their own levels, and `is_station_level()` means "some ship is here". A mob
carried from an outpost to a ship changes z-level. Code that assumes "same z = same site" is
wrong on shared levels (see the traps skill's `overmap-and-worldgen.md`).
Ask: does the feature notice when its mob or object changes z-level?
Safe pattern: check the area (or the owning site) on the feature's tick, not the z number.

### Rotation
Shuttle rotation turns `dir` and pixel offsets only. Stored coordinates, turf lists and offsets
kept in variables are not updated, and docking ports ignore `shuttleRotate()` (a template that
places a port must turn it itself, as the outpost cargo dock does).
Ask: does the feature keep coordinates or turf lists on anything that can be rotated or moved as
part of a shuttle?
Where: `code/modules/shuttle/mobile_port/shuttle_rotate_callbacks.dm:9-26,51-55`,
`voidcrew/modules/player_outposts/outpost_cargo_dock.dm:31-37`.

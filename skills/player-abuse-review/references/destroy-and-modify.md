# Destroy, deconstruct and modify

What players can do to the walls, doors, fixtures, power and air a feature depends on. Paths are
repo-relative. **VC** marks Voidcrew code or a `VOIDCREW EDIT`.

## Destroy

### Explosions and ship weapons reach player outposts
`explosion()` runs through SSexplosions (`code/controllers/subsystem/explosions.dm:212`).
`/obj/ex_act` skips `INDESTRUCTIBLE` and `BOMB_PROOF` objects; walls, windows, airlocks, APCs and
every ordinary structure take the blast. **VC** suppresses blasts, singularities and tesla balls
only where `is_trader_outpost_protected()` is true, which is the trader outpost area or footprint.
Player outposts are not covered. Yellow and red player outposts are raidable: other crews can shell
them with ship weapons (`is_combat_targetable()` returns `raidable`).
Ask: what does the feature do when any wall of its room is gone? Does anything treat the hole as
"outside"? Who is blamed, and who pays, when an enemy made the hole?
Safe pattern: make the fixtures the feature cannot live without outpost property; derive "inside"
from what currently contains the mob; decide the rule for damage done by enemies (a fine for the
owner, or none) and put it on the owner's question list.
Where: `code/game/objects/obj_defense.dm:10-12`, `voidcrew/modules/trade/outpost_security.dm:24-28`,
`voidcrew/modules/player_outposts/player_outpost.dm` (`is_combat_targetable`).

### Fire, plasma floods and vacuum
Basic mobs take atmos and temperature damage only through two elements, and setting
`unsuitable_atmos_damage`, `unsuitable_cold_damage` and `unsuitable_heat_damage` to 0 skips both.
Burning does not damage a basic mob directly: `/mob/living/basic/on_fire_stack()` only raises body
temperature, so a mob with no heat damage is fireproof. Flammable structures (beds, tables,
bookcases, chairs) still burn unless `FIRE_PROOF`. So a room of air-immune NPCs can be vented or
set on fire without hurting them, while players need suits: space becomes a free moat.
Ask: should air matter to the NPCs? If not, can players use vacuum or fire as a free barrier or
weapon against other players in the room?
Safe pattern: decide it explicitly. If air should matter but must never kill, give the feature an
"air" condition that costs pay and mood instead of health.
Where: `code/modules/mob/living/basic/basic.dm:139-150` (element setup), `:302-303`
(`on_fire_stack`), `code/datums/elements/atmos_requirements.dm`,
`code/datums/elements/body_temp_sensitive.dm`.

### Acid and EMP
Acid attaches an acid component to any object without `UNACIDABLE` and melts it. EMP pulses wires,
drains and can break machines, drains APC cells, and gives every airlock and window door a
20%/severity chance to open by itself, bolted state aside. A single EMP grenade can open a cell
door or black out a wing at the worst moment.
Ask: does an EMP open a door, drain a battery or reset a machine the feature relies on?
Safe pattern: `outpost_property` adds full EMP protection (`/datum/element/empprotection`); for
doors, re-check the lock state on the feature's tick rather than trusting it.
Where: `code/game/objects/obj_defense.dm:110-119`, `code/game/machinery/doors/door.dm:430-435`,
`code/game/machinery/_machinery.dm:339`, `code/modules/power/apc/apc_tool_act.dm:460`.

### Singularity, tesla and the bag of holding
The singularity, tesla ball and reality tear exist in the code and are neutralised only at trader
outposts (**VC** checks in `singularity.dm`, `energy_ball.dm`, `reality_tear.dm`). No singularity or
tesla research nodes were found under `voidcrew/modules/research`, but a bag of holding rift needs
no research: it is refused only in `NO_BOH` areas or trader outposts, and player outpost areas set
`NOTELEPORT` only.
Ask: can one player erase the feature, or the whole claim, with one item?
Where: `code/datums/storage/subtypes/others/bag_of_holding.dm:51-55`,
`voidcrew/modules/player_outposts/outpost_shells.dm:37`.

### Gibbing skips whatever waits for a body
`gib()` kills and then deletes the mob, so `Destroy()` runs at once. Any timer that waits on a
corpse (a pickup delay before a replacement, an inspection, a body you must return) is skipped.
Gibs are cleanable decals, so they also count as mess in any cleanliness score.
Ask: does gibbing skip a cooldown or a penalty that an ordinary death would have applied?
Where: `code/modules/mob/living/death.dm:11`.

## Deconstruct and modify

### Hand tools take apart almost everything, and none of them check INDESTRUCTIBLE
Tool deconstruction paths ignore `resistance_flags`: screwdriver and crowbar on machines and
computers, screwdriver then wrench on buttons, screwdriver on an empty light socket, crowbar on an
unanchored bookcase, right-click tools on tables, chairs and beds, crowbar and welder on airlocks,
crowbar, screwdriver and welder on APCs, and unwrenching a washing machine. There is no
`NODECONSTRUCT` flag any more; `NO_DEBRIS_AFTER_DECONSTRUCTION` only suppresses the drops. The RCD's
deconstruct mode does refuse `INDESTRUCTIBLE` targets, and refuses sealed or reinforced airlocks.
Ask: for each fixture the feature uses, what happens when it is removed?
Where: `code/game/machinery/_machinery.dm:886,1009`, `code/game/machinery/buttons.dm:178-203`,
`code/modules/power/lighting/light.dm:386-391`, `code/modules/library/bookcase.dm:129-133`,
`code/game/objects/structures/tables_racks.dm:319,327`, `code/game/objects/structures/beds_chairs/`,
`code/game/machinery/doors/airlock.dm:927,981,1629-1645`, `code/game/objects/items/rcd/RCD.dm:262`.

### What `outpost_property` blocks, and what it does not
**VC** `/datum/element/outpost_property` (machines and structures only) adds `INDESTRUCTIBLE`,
fire, lava and acid proofing and full EMP protection; blocks crowbar, screwdriver, wrench, welder
and wirecutter tool acts on both clicks; blocks part replacers; and reports real hits as outpost
aggression. It does **not** block emags, multitool wire hacking, a mech clamp prying an airlock,
pulling, teleporting an unanchored object, or a shuttle landing on it (only `SHUTTLE_CRUSH_PROOF`
survives a landing). Trader outposts and hangars sweep it over every placed machine and structure;
on player outposts it is attached only where a subtype adds it.
Safe pattern: attach it to every fixture the feature cannot survive losing, and make each such
fixture unanchored-proof or anchored.
Where: `voidcrew/modules/trade/outpost_security.dm:344-487`.

### Construction drones delete airlocks outright
**VC** The outpost construction console works for the owner and authorised builders anywhere in the
claim's build bounds, except under the docked cargo ferry. Its deconstruct action refuses a tile
with a blast door or any `INDESTRUCTIBLE` object or turf, deletes cameras and airlocks directly
(bypassing seals and reinforcement), and sends everything else through `rcd_vals`. Owners will
redesign rooms with it.
Ask: which of the feature's doors and walls can a drone delete, and does the feature notice?
Where: `voidcrew/modules/player_outposts/outpost_construction.dm:44-49,74-81`,
`voidcrew/modules/shuttle/construction/construction_actions.dm:156-235`.

### A replacement is a plain version
When a player removes a special fixture (a prisoner-proof door, a numbered cell door, a linked
button) and builds a new one, the new one is the ordinary tg type. It has none of the subtype's
rules, and any weakref or id the feature kept points at nothing.
Ask: can the owner repair the feature at all after losing a special part? If not, should the part
be protected, or should the feature recognise any door or button in that position?
Safe pattern: resolve parts by position when the stored ref is gone, or make them outpost property
with a scripted way to damage them.

### Walling off, sealing in, re-laying the room
Players will build walls in front of doors, weld doors shut, wall an NPC into a corner, wall the
whole room off from the outpost, knock down an inner wall to merge two rooms, or move a partition.
State found once at placement (a room's tiles, a "cell block" flood, a list of doors) goes stale the
moment they do. A rule written against one mechanism ("bolted door = locked in") misses the others
(a wall, a weld, a missing door with a table in the gap).
Ask: for each structural element, what if it is removed, replaced, added to or walled around? Is
the room's layout the owner's to change, or fixed?
Safe pattern: define states by what the NPC can actually reach (its walkable tiles), not by one
door's flag; treat walls as part of a room's boundary rather than as "outside"; recompute on a
cheap layout check, or make the shell fixed and say so.

### Power, lights and air are player controls
Anyone at an APC can pry the cover, pull the cell, cut wires or EMP it. The light switch turns the
area's lights off (`has_power()` includes the switch). Lights break or unscrew. Air can be vented
through any breach or pumped full of plasma. If a feature scores or reacts to power, light or air,
each of those is a lever for whoever can reach it, including visitors.
Ask: who can reach each lever, what does pulling it cost the owner, and is that intended?
Where: `code/modules/power/apc/apc_tool_act.dm:236,303,350`,
`code/modules/power/lighting/light.dm:471-473`.

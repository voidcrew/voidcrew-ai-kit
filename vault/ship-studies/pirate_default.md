# Ship Study — Rogue-class Pirate Vessel (ship_pirate_default.dmm)

Source files: `_maps/voidcrew/ships/ship_pirate_default.dmm` (17×16, 272 tiles: 130 floor, 82 wall, 60 `/turf/template_noop` skipped on load), template `voidcrew/mapping/shuttles/pirate_default.dm`, NPC binding `voidcrew/modules/npc_ships/code/npc_ship.dm:539-569`. Conversion of the classic tg pirate galleon; every claim below was checked against the TGM source (all object coordinates verified by programmatic grid expansion).

## Identity & role

- **Class/name:** "Rogue-class Pirate Vessel" (short_name "Rogue-class"), `/datum/map_template/shuttle/voidcrew/pirate_default` (`pirate_default.dm:5-9`). Header comment: "Converted from the default TG pirate ship."
- **Purpose:** combat/raiding hull. This is the dedicated pirate-flavored PvP/PvE ship: helm + ship-weapons console, laser/missile/shield/cloak hardware, an armory, a piratepad for fencing loot, and a credit-stealing data siphon.
- **Unlock cost:** `part_requirements = list(PART_CLASS_COMBAT = 1)` — 1 combat-class part, the cheapest combat tier (compare: pirate_dutchman = 2, blackbeard = 1).
- **Crew complement (7 slots, `pirate_default.dm:11-43`):** Captain ×1 (officer), First Mate ×1, Buccaneer ×2 (security), Motorman ×1 (engineering), Deckhand ×2 (assistant). Job outfits (`voidcrew/modules/outfits/pirate.dm`) are costume coats — **no space suits in any outfit**.
- **Layout serves the role:** bridge in a shuttered glass cage at the bow (y=11-14), armory/loot room amidships (y=7-9) directly under it, engines aft (y=1-3), twin external docking/EVA arms flanking the engines, gun batteries port and starboard. A raider can spawn, arm up 5 tiles from the helm, and fight the ship from one room.
- **NPC double life:** yes — `/obj/structure/overmap/ship/npc/pirate` uses this exact template (`npc_ship.dm:550`): hostile, attacks on sight, crew 3-6 `trooper/pirate/melee|ranged/space` mobs, boarding pods enabled, accepts hails/negotiation (demands 500-10 000 cr), and runs the siphon behavior that locates `/obj/machinery/shuttle_scrambler/ship_siphon` **by searching the shuttle area** (`ship_combat_behaviors.dm:815-817`). Any edit that removes the siphon or re-areas the bridge breaks the NPC version.

## Systems inventory

| System | Status | Evidence |
|---|---|---|
| Mobile docking port | 1 | `/obj/docking_port/mobile/voidcrew/pirate_default` at **(12,1)**, inside the starboard aft external airlock. `port_direction = 2` (south, matches aft port), `preferred_direction = 4` (fleet-wide convention, drives `parallax_movedir`, `_docking_port.dm:77-79`) |
| Spawn points | **1 cryopod only — deficit** | `/obj/machinery/cryopod` at **(3,5)**, inside the Captain's Quarters. Cryopods self-register into `linked_ship.spawn_points` (`voidcrew/modules/cryo/machine.dm:18-21`); join code does `pick(shuttle.spawn_points)` (`voidcrew/edits/mobs/new_player.dm:142`). **7 job slots share a single pod, and it sits in the captain's bedroom.** Cryopod oversight console `/obj/machinery/computer/cryopod` is embedded in the wall at (2,5), usable only diagonally from (3,4) |
| Helm | 1 | `/obj/machinery/computer/helm` (9,13), chair at (9,12) |
| Ship combat console | 1 | `/obj/machinery/computer/camera_advanced/ship_combat` (7,11) — fire control; the siphon auto-links to it (`pirate_siphon.dm:108,126`) |
| Engines | 7 | `/obj/machinery/power/shuttle_engine/ship/electric`: (3,2),(4,2) port bank; (8,1),(9,1),(10,1) center bank; (14,2),(15,2) starboard bank |
| Power storage | 7× `/obj/machinery/power/smes/full`, one per engine, in **three isolated cable networks** (walls at (5,2-3),(7,2),(11,2),(13,3) block bridging) |
| Generation | 1× `/obj/machinery/power/port_gen/pacman` (8,3), anchored, plasma ×10 on the rack at (9,3) — feeds the **center bank only**; port/starboard SMESs start full but can never be recharged |
| Distribution | 4 terminals ((8,3), two stacked on (9,3), (10,3)); 1 APC (10,5) — but **every map tile var-edits `requires_power = 0`**, redundant since `/area/shuttle` already has `requires_power = FALSE` (`code/game/area/areas/shuttles.dm:7`). Gravity from area default (`default_gravity = STANDARD_GRAVITY`, shuttles.dm:9) |
| Atmospherics | **Crippled/decorative.** 11× `vent_pump/on`, **0 scrubbers**, 9 air alarms (all with `all_access` helpers), 5 fire alarms. Hidden supply manifolds thread every room, but the sole gas source — `/obj/machinery/atmospherics/components/tank/air` at (7,5) — has **no pipe on its tile**, so the entire distro loop is source-less |
| External airlocks | 2 cyclelinked pairs: port (6,3)+(6,1) id `pirateportexternal`, starboard (12,3)+(12,1) id `piratestarboardexternal`; all `/airlock/external/glass/ruin`, locked + cutaiwire helpers, `/obj/structure/fans/tiny` under the outer doors (6,1),(12,1); bolt buttons at (7,4) and (11,4) |
| EVA/emergency gear | **NONE.** Zero suit storage units, zero space suits/hardsuits, zero breath masks, zero fire extinguishers anywhere in the DMM. One oxygen tank dispenser (12,5) with no masks to pair with. Job outfits contain no suits (`outfits/pirate.dm`) |
| Defenses/offense | 2× `ship_combat/laser_turret` (5,11),(13,11), north-facing, on space-exposed decks; 2× `ship_combat/missile_launcher` (2,15),(16,15) on airless prow platforms; 2× `ship_combat/shield_generator` (4,11),(14,11); `ship_combat/cloak_device` **(4,9) — sitting in the bar**; `ship_combat/interdictor` (11,11); `shuttle_scrambler/ship_siphon` (7,12); 4× wall-embedded porta turrets — energy: (1,5),(17,5); ballistic: (5,1),(13,1) — run lethal/unlocked from `/obj/machinery/turretid` (8,11) |
| Pirate identity machines | `/obj/machinery/piratepad` (9,8) + `/obj/machinery/computer/piratepad_control` (10,7); `/obj/machinery/loot_locator` (11,12, tg antag equipment, `pirate_shuttle_equipment.dm:123`) |
| Medical | **Nothing.** No medbay, no healing items on the entire map (closest: donk pockets in the fridge) |

Missing-essential flags: spawn capacity (1 pod / 7 slots), no scrubbers, unpiped air tank, no EVA gear on a hull with two external airlock pairs, no medical supplies, SMES (8,2) has no free adjacent tile (boxed in by engine/PACMAN/SMES/wall).

## Layout structure

Nose points north (helm and both weapon types face `dir = 1`); engines aft. Mirrored across the x=9 axis for exterior systems; deliberately asymmetric interiors.

| Zone | Bounds (x,y) | Tiles | Function |
|---|---|---|---|
| Bridge | 7-11 × 11-13 | 13 + hatch (9,10) | Helm, combat console, siphon, interdictor, loot locator, turret control, 2-gun table |
| Shutter cage | arc y=12-14 + (4,10),(14,10) | 13 | `poddoor/shutters/preopen` + reinforced plasma window + grille stacks, id `piratebridge`; lockdown button (10,13), bolt button (10,11) |
| Armory/loot hold | 7-11 × 7-9 | 15 + hatches (6,8),(12,8) | Piratepad, 4 laser guns, 3 energy swords, combat shotgun, X-4 duffel, smokebombs, loot crate (gold/silver/money bag), rechargers, cell charger |
| Bar/galley | 2-5 × 7-9 | 12 | Fridge, microwave, drink dispenser, boozeomat, cigarette table, stool — and the cloak device |
| Engineering | 7-11 × 3-5 | 13 + door (9,6) | PACMAN, APC, air tank, fuel/water tanks, space heater, tool rack |
| Engine/SMES banks | (3-4,2-3), (8-10,1-2), (14-15,2-3) | 14, airless | 7 SMES + 7 electric engines behind hazard-stripe decals |
| Docking arms | port x=6, stbd x=12, y=1-5 | 5 each | Cyclelinked external airlock pairs; port arm adds "decontamination shower" (6,5); starboard arm holds the mobile docking port (12,1) and O2 dispenser (12,5) |
| Captain's Quarters | 3-4 × 4-5 | 4 + door (4,6) | **The only cryopod**, personal closet, wood chair, rum/cigar table |
| Crew Cabin | 14-15 × 4-5 | 4 + door (14,6) | **Empty** — one air alarm, one poster, zero beds/lockers |
| Starboard commons strip | 13-16 × 7-9 | 8 | Locker nook linking armory → cabin → starboard gun battery |
| Restroom | (16,7) + door (15,7) | 2 | Toilet + sink + vent on one tile |
| Gun batteries | (2,10-12), (16,10-12) | 3 each | Named hatches, gunner chair, vent, broken computer frame, crude wooden barricade in the doorway |
| Gun decks | (4-5,11), (13-14,11) | 2 each | Shield gen + laser turret, **open to space on the north edge**, separated from interior only by window/shutter stacks |
| Prow platforms | (2,13-15), (16,13-15) | 3 each, airless | Missile launcher + girder/rods + machine/computer frames — half-built greebles |

**Topology:** a single load-bearing spine — engines (y1-2) → engineering (door 9,6) → armory (y7-9) → bridge (hatch 9,10). The bar hangs off the armory's port hatch (6,8); the commons strip off the starboard hatch (12,8); cabins sit under bar/strip with doors into them ((4,6),(14,6)); gun batteries are dead ends at (2,10)/(16,10); docking arms are dead-end corridors flanking the aft banks. All internal doors carry `cutaiwire` helpers. There are no true corridors — every room is a through-room, which is correct at this scale but makes the armory the ship's unavoidable chokepoint.

**Lint dispositions** (`pirate_default_lint.txt`, 18 warnings — verified): the 4 "unreachable pockets" are the intentional space-exposed gun decks (5,11),(13,11) and prow greebles (2,14),(16,14) — real only in that the laser turrets are **maintenance-inaccessible without EVA the crew doesn't have**; all 11 "door has no clear through-path" hits are the window/shutter `ey` stacks — false positives; "machine at (8,2)" is a genuine boxed-in SMES; "furniture-locked (2,7)" is the corner microwave table (climbable, cosmetic); the (3,8) stool mount is cosmetic.

## Visual language & vibe

**(a) Inventory.** Walls: exclusively `/turf/closed/wall/mineral/plastitanium` (82, dark blue-grey). Floors by zone: bridge dark iron with **red** tile decals (`tile/red`, `red/anticorner/contrasted`, `red/half`); armory mixes dark pod floors (center/pad strip) with light pod floors (rack tiles); bar grey iron covered in checkerboard `tile/bar/opposingcorners` on nearly every tile; captain's quarters warm `/turf/open/floor/wood`; engineering/docking arms/banks raw plating with yellow `stripes/line` hazard trim; restroom white `showroomfloor` (2 tiles, the only "clean" floor aboard). Decals: 10.31 per 10 tiles — dirt cleanables on the majority of floor tiles, plus old vomit (4,9), oil-blood (8,5), bot/delivery markers. Lighting: **17/17 fixtures are small directional bulbs** — zero full tubes (1.31 lights/10 tiles), walls carry 1.92 signage items/10 (contraband posters incl. revolver and bounty-hunter prints, vacuum warnings at the airlocks). Clutter 3.38/10, pixel-nudged atoms 3.08/10 — six cigarette brands + lighter on the bar table, rum bottle and shotglass nudged on wood, guns offset on racks. Overall density 3.57 objects/floor-tile: busy but legible.

**(b) The read.** This hull is going for **lived-in, scrappy outlaw** — a stolen ship kept flying with spit and contraband. The color story is dark iron and plastitanium relieved by exactly three accents: **blood-red trim in the command cage** (martial, "this is the serious room"), the **bar's red/black checkerboard** (the one place the crew actually lives), and **wood + rum + cigar in the captain's room** (old-money pirate cosplay). Small bulbs pool warm light and leave the corners dirty; the dirt/vomit decals and bounty-hunter posters tell you the crew eats donk pockets, smokes six brands at once, and never cleans. The storytelling peaks are deliberate: a **cloak machine parked next to the drink dispenser** like a jukebox, a **wooden barricade nailed into the gun-battery doorway**, **half-built girders and machine frames rusting on the prow** next to live missile launchers — the ship is visibly still under construction by people who rob for a living. Symmetry is reserved for the exterior silhouette (engine banks, gun decks, docking arms); interiors are happily lopsided (bar port, bunks starboard).

Camera moments: **(1)** the bridge viewed through its own glass cage — helm chair centered on red-trimmed dark iron behind 13 shuttered plastitanium windows, turret control and siphon flanking; **(2)** the bar: checkerboard floor, boozeomat, cigarette spread, old vomit, and the hulking cloak device — the ship's personality in one 4×3 room; **(3)** the prow from outside: twin missile tubes on bare plating amid construction debris.

Rules a swapped-in module MUST follow to feel native:
1. **Match the palette hierarchy** — plastitanium walls only; dark iron/pod floors with red or checkerboard trim in lived spaces, raw plating + hazard stripes in work spaces; white/clean floors are reserved for joke-utility rooms only.
2. **Light small and warm** — small directional bulbs, never full tubes; keep dim corners; dress with dirt/vomit/oil cleanables and contraband posters.
3. **Furnish scrounged, not issued** — mismatched tables, girders, barricades, cig packs and booze as narrative clutter; interior asymmetry is the default (symmetry belongs to the hull silhouette).

## Modularization assessment

Borderline but worthwhile. At 130 floor tiles it's near the minimum for conversion, but it's a fleet-visible combat hull *and* the NPC pirate template, so reusable variants have outsized value. Proposed slots:

1. **Port amenity slot — bar/galley**, bounds (2-5, 7-9), 4×3 (12 tiles). Connections: east hatch (6,8), north battery hatch (2,10), south captain's door (4,6). Variants: bar/galley (default), bunkroom **with cryopods** (fixes the spawn deficit), medbay nook (fixes the medical void), brig, hydroponics.
2. **Starboard cabin slot — crew cabin + restroom**, bounds (14-16, 4-7), ~3×4 irregular (7 tiles incl. doors). Variants: actual bunk cabin (the stock room is empty), cryo annex, medbay, brig cell, armory annex.
3. **Port gun battery slot**, bounds (2,10-12) + gun deck (4-5,11), 1×3 + 2. Variants: laser battery (default), missile bay, shield bay, boarding-pod launcher, empty hardpoint.
4. **Starboard gun battery slot**, bounds (16,10-12) + deck (13-14,11) — mirror of 3. Keeping 3/4 as a mirrored pair preserves the hull's signature exterior symmetry.
5. (Optional, shallow) **Armory rack row**, (7-11,9), 5×1 — only if the piratepad strip (9,7-8) stays hull. Variants: gun racks (default), medical storage, smuggler's hold.

**Must stay permanent:** the bridge + shutter cage (helm, siphon, interdictor, combat console, turret control, loot locator — all required by the NPC behavior that area-searches for the siphon), the x=9 spine (bridge hatch → armory → engineering door), the piratepad, engineering core (PACMAN/APC/tanks), all three engine/SMES banks, both docking arms with the mobile port at (12,1), the prow missile platforms (silhouette), and the sole cryopod at (3,5) until spawn capacity is fixed elsewhere. Conversion prerequisite: fix the powernet segmentation and atmos source first, or every module inherits dead pipes and dead-ended SMES banks.

## Patterns worth copying / anti-patterns

**Copy:**
- **One-button command lockdown** — 13 window/shutter stacks (id `piratebridge`) + dedicated shutter and bolt buttons ((10,13),(10,11)) turn the bridge into a panic room; ideal pattern for combat hulls.
- **Mirrored exterior systems** — engine banks, gun decks, docking arms, prow platforms mirror across the centerline; makes a tiny hull read as deliberately engineered.
- **Ship-grade external airlocks** — cyclelinked pairs, locked + cutaiwire helpers, tiny fans under the outer door, interior bolt buttons ((7,4),(11,4)), vacuum warning signage ((6,2),(12,2)).
- **Named hatches as wayfinding** — "Port Gun Battery", "Armory Access", "Unisex Restrooms" doors make a corridor-less ship navigable.
- **Themed machine clusters sell role** — piratepad + control console + loot locator + siphon is a complete "piracy loop" in 4 objects; modules should ship role-defining machine sets the same way.

**Avoid:**
- **Spawn capacity ≠ crew size** — 7 job slots vs 1 cryopod (`pick(spawn_points)`, `new_player.dm:142`), and the pod is inside the Captain's Quarters, so Deckhands wake up in the captain's bedroom. Spawn points ≥ slots, in a communal room.
- **Zero EVA provision on an EVA-shaped hull** — no suits in outfits, no suit storage, O2 dispenser with no masks, while the laser turrets sit on decks reachable only by spacewalk. If a system requires EVA maintenance, stock the means.
- **Decorative atmospherics** — 11 vents, 0 scrubbers, and the only air tank (7,5) has no pipe: the whole distro loop is a prop. Either wire a real source + scrubbers or don't pretend.
- **Buried maintainables** — turrets sealed behind window stacks with space above; SMES (8,2) with no adjacent free tile; cryopod console embedded in a wall ((2,5), diagonal-only access).
- **Conversion legacy cruft** — `requires_power = 0` var-edited onto every tile (redundant with `/area/shuttle`), 4 template sub-areas (`/bridge`, `/cargo`, `/commons`, `/engineering`) defined but never used on the map, two terminals stacked on one tile (9,3).
- **Segmented powernets with one generator** — three isolated SMES banks, PACMAN feeds only the center; port/starboard banks are dead-ended batteries.
- **Facilities not matching jobs** — 4 of 7 crew (Deckhands + Buccaneers) get an empty 4-tile "Crew Cabin" (no beds/lockers); zero medical capability on a ship whose entire job is getting shot at.


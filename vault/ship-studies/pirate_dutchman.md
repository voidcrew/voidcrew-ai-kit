# Ship Study — Dutchman-class Ghostship (ship_pirate_dutchman.dmm)

Source files: `_maps/voidcrew/ships/ship_pirate_dutchman.dmm` (21×25 grid, 108 keys, verified by full TGM expansion), template `voidcrew/mapping/shuttles/pirate_dutchman.dm`, NPC def `voidcrew/modules/npc_ships/code/faction_pirates/faction_pirate_ships.dm:70-120`, render `data/minimaps/ship_pirate_dutchman-1.png`. Coordinates are BYOND (x right, y up, origin 1,1 bottom-left).

## 1. Identity & role

- **Class/name**: "Dutchman-class Ghostship", `/datum/map_template/shuttle/voidcrew/pirate_dutchman`, suffix `pirate_dutchman` (`voidcrew/mapping/shuttles/pirate_dutchman.dm:5-9`). Header comment: "TG Pirate Ship (Flying Dutchman) — Undead skeleton crew seeking booty. Heavy threat."
- **Unlock cost**: `part_requirements = list(PART_CLASS_COMBAT = 2)` — 2 combat ship parts, the "unlocking warships and combat vessels" currency (`voidcrew/modules/shuttle/ship_parts/ship_item.dm:29-32`).
- **Crew (8 job slots)**: Captain ×1 (officer, `/datum/outfit/job/captain/pirate`), First Mate ×1, Buccaneer ×3 (security), Deckhand ×3 (assistant) — template .dm lines 11-37.
- **NPC double duty**: yes. This template is the hull of `/obj/structure/overmap/ship/npc/pirate/skeleton` ("ghostship vessel"), crew 3–6 skeleton troopers + captain, 2–4 boarding pods, skeleton boss in phased combat, negotiable for 400–8000 cr (`faction_pirate_ships.dm:70-120`).
- **Heritage**: near-verbatim port of tg's `_maps/shuttles/pirate_dutchman.dmm` (the Flying Dutchman ghost-role event ship, area `/area/shuttle/pirate/flying_dutchman`). The voidcrew port swapped the area, added the voidcrew docking port, helm, cryopod, and the `ship_combat` device suite, and **removed the original's 3 `/obj/structure/cannon`** (present at lines 13/465/879 of the tg original; zero in this map).
- **Ghost-role spawners**: 3 `/obj/effect/mob_spawn/ghost_role/human/pirate/skeleton` aboard — captain at (11,3), gunner at (11,23), crew at (11,8) — letting dead players join as extra skeleton pirates (`code/modules/antagonists/pirate/pirate_roles.dm:50-67`, `mob_species = /datum/species/skeleton`).
- **Role served**: a combat pirate galleon — broadside gun deck, treasure hold, opulent captain's cabin. The layout serves it honestly: everything is within a few tiles of the single central spine; there is no wasted interior.

## 2. Systems inventory

All 258 ship-area tiles carry a `requires_power = 0` var edit; all floor turfs are `/airless` variants. Verified counts from the TGM expansion:

- **Mobile docking port**: 1 × `/obj/docking_port/mobile/voidcrew/pirate_dutchman` at (11,25) — bow tip. The map key overrides `dir/port_direction/preferred_direction` all to 2 (SOUTH), while the .dm defaults are `port_direction = 4, preferred_direction = 8` (template .dm lines 41-45). Drift between code and map — flag.
- **Spawn points**: 1 × `/obj/machinery/cryopod` at (15,9) + `/obj/machinery/computer/cryopod` (cryo oversight console) wall-mounted at (16,9). One pod for 8 slots is mechanically legal — join code does `pick(joined_ship.shuttle.spawn_points)` and never consumes the point (`voidcrew/edits/mobs/new_player.dm:142`; pods self-register at `voidcrew/modules/cryo/machine.dm:18-21`) — but all 8 crew wake from the same pod, sequentially.
- **Consoles**: helm `/obj/machinery/computer/helm` dir=1 at (11,2); weapons console `/obj/machinery/computer/camera_advanced/ship_combat` dir=4 at (8,3). Both in the bridge, side by side with the captain's chair.
- **Engines**: 2 × `/obj/machinery/power/shuttle_engine/ship/electric` (ion thruster, engine_power 10, 50 MJ per full 1 s burn — `voidcrew/modules/shuttle/engine/electric.dm:5-17`) on external catwalks at (7,15) and (15,15).
- **Power chain**: 2 × `/obj/machinery/power/smes/full` (charge = 50 × STANDARD_BATTERY_CHARGE = 50 MJ each, `code/modules/power/smes.dm:537-538`) at (7,14) and (15,14), also external; 70 `/obj/structure/cable` segments ring the hull, passing through walls at (7,12), (15,12), (7,4), (15,4). **No generators exist**: the 24 `/obj/machinery/power/solar/fake` + 4 `/obj/machinery/power/tracker` on 28 solarpanel tiles are decorative — solar/fake unregisters from the sun and kills its process (`code/modules/power/solar.dm:271-276`); trackers have `use_power = NO_POWER_USE` (`code/modules/power/tracker.dm:15`). Ship range = finite stored SMES charge. No APCs anywhere (lint confirms: apc column all "-").
- **Atmospherics**: none — zero pipes, vents, scrubbers, tanks, or air alarms (lint agrees). Every turf is airless; the interior is hard vacuum. Fine for skeleton NPCs and ghost-role pirates; **a breathing humanoid player crew has no air and no suits aboard** — see §6.
- **External airlocks / fans**: none. The only doors are internal: `/obj/structure/mineral_door/wood` (color #6b6536) at (11,13) and a recolored vault airlock named "Ye Olde Strong Door" with a `cutaiwire` helper at (11,5). Boarding happens over the deck railings; no atmos fans exist (0 `/obj/structure/fans`).
- **Defenses**: 6 × `/obj/machinery/porta_turret/syndicate/energy/pirate` ("pirate laser turret", faction-locked to FACTION_PIRATE, `voidcrew/modules/npc_ships/code/faction_pirates/faction_pirate_equipment.dm:16-19`) — two on the upper deck at (8,18) and (15,17), four in plating nests at (8,10), (16,10), (6,7), (16,7). 2 × `/obj/machinery/ship_combat/shield_generator` at (9,22), (13,22); 1 × `ship_combat/cloak_device` at (13,2); 1 × `ship_combat/interdictor` at (8,5); 2 × `ship_combat/missile_launcher` at (8,20), (14,20); 1 × `/obj/structure/mounted_gun/canister_gatling` (manned 50-round canister gun, `code/game/objects/structures/cannons/mounted_guns/mounted_gun.dm:161-173`) at (11,16) with 4 canister shot at (12,16); 1 × `/obj/machinery/shuttle_scrambler` (Data Siphon credit-stealer, `pirate_shuttle_equipment.dm:3-14`) at (14,5).
- **EVA/emergency gear**: none. No suits, no oxygen, no medbay, no food beyond 3 sugarcane (9,16) and 2 milk (9,14).
- **Armory/loot**: 5 laser guns (2 at (10,8), 2 at (13,10), 1 in locker (9,2)); combat shotgun + lethal shot box (12,9); 3 cutlasses; 2 smokebombs + cannon-instructions paper (11,9); 8 bolas + 5 zipties split between cabinets (9,12) and (9,2); 2 rechargers at (12,8) and (10,2). Treasure: real cabinet (13,12) with doubloon bag (18+1 doubloons, `code/game/objects/items/storage/bags.dm:398-403`) + 3 gold + 8 silver sheets; decoy dense "fool's gold" (13,15) and "fool's silver" (13,14) fluff items.
- **Missing essentials flag**: no air/no suits for carbon-based crew (by ghostship design); only 1 cryopod for 8 slots; cannon ammunition (8 stacks) + 2 gunpowder barrels + instructions with **zero cannons** aboard.

## 3. Layout structure

Annotated map (machine-generated from the TGM; `#` wood wall, `w` window, `D`/`d` vault/wood door, `.` wood, `,` blue carpet, `*` royal-black carpet, `_` plating, `E/M/S/T` engine/SMES/solar/tracker, `~` catwalk, `X` noop-turf edge, `@` docking port):

```
   000000000111111111122
   123456789012345678901
25          .@.
24          ...
23          ...
22         .....
21         ..,..
20        ..,,,..X
19        ..,,,..X
18       ...,#,.#X
17        #.,,,...
16        #.....#X
15   S S E#.....#E S S
14   S~S M#.....#M S~S
13  T~~~~~#w#d#w#~~~~~T
12    S ~##.....##~ S
11       w.......w
10       _...#..._
 9      ##.......##
 8      w.........w
 7      _........._
 6      ####...####
 5 T~~~  #*##D##*#  ~~~T
 4   S~~~#**...**#~~~S
 3  SS~S #**...**# S~SS
 2  S~~S ##*****## S~~S
 1  S~    #######X   ~S
```

| Zone | Bounds | ~Tiles | Function |
|---|---|---|---|
| Bridge / captain's cabin | y1–5, x7–15 | 22 | Helm (11,2), weapons console (8,3), captain chair + captain spawner (11,3), 2nd chair (9,3), cloak (13,2), interdictor (8,5), Data Siphon (14,5), "Davy Jones' Locker" (9,2), rum/cigar table (12,2), recharger (10,2). Royal-black carpet. |
| Gun deck / hold | y6–12, x6–16 | ~50 | Cryopod (15,9) + console (16,9), armory tables (laser guns, shotgun, cutlasses, smokebombs), treasure cabinets y12 x9/x13, gunpowder barrels (10,6)/(12,6), mast wall (12,10). Broadside openings at y7–8/y10 edges with the 4 plating turret nests. |
| Waist / main deck | y13–18, x7–15 | ~28 | Wood door (11,13), gatling gun (11,16) + canister shot (12,16), sugarcane rack (9,16), milk rack (9,14), fermenting barrel (9,15), bone headpike (13,16), mast wall (12,18). Open to vacuum; railed edges. |
| Forecastle / bow | y19–25, x8–15 tapering to x10–12 | ~25 | Gunner chair + spawner (11,23), binoculars/torch table (10,23), beer/cannonball table (12,23), shield gens (9,22)/(13,22), missile launchers (8,20)/(14,20), docking port (11,25). Railed all around. |
| Exterior works | ring + 4 wings | 38 catwalk + 28 solarpanel | SMES (7,14)/(15,14), engines (7,15)/(15,15), 24 fake solars, 4 trackers (2,13)/(20,13)/(1,5)/(20,5), cables. |

- **Topology**: one spinal corridor (x≈11–12) running stern→bow: bridge → vault door (11,5) → hold → wood door (11,13) → waist → forecastle. All decks above y5 are open-air and railed, not walled — the hull "bulge" amidships (hold, y6–12) and the tapering bow read as a galleon silhouette in the minimap.
- **Symmetry**: strongly bilateral about x≈11.5 (engines, SMES, solar wings, turret nests, shield gens, missile launchers all mirrored; the two masts ride the centerline at (12,10) and (12,18)). Asymmetry is reserved for storytelling clutter (cryopod shoved into the hold's NE corner, headpike starboard, sugarcane port).
- **Entry points**: no airlocks — boarders vault the railings anywhere on decks y6–25. Interior access control is exactly one door: the vault airlock to the bridge (with cut AI wire), protecting helm, treasure locker, and the siphon.
- **Flow**: crew wakes at the cryopod (hold NE), arms at the surrounding tables, fights from the waist gun deck or the turret nests, and the captain works the two consoles in the cabin. It is a boarding-action arena first, a workplace second.

## 4. Visual language & vibe

### (a) Inventory

- **Floor palette**: 109 `/turf/open/floor/wood/airless` (every deck), 15 royal-black carpet (bridge only), 12 blue carpet (a cross/plus runner on the open deck, y17–20 x10–13 — renders pale, near-white in the minimap), 4 plating (turret nests), 28 solarpanel (wings). Wood mineral walls (51 incl. cable/mast/console variants), 6 dark `survival_pod` shuttle windows at (9,13), (13,13), (7,11), (15,11), (6,8), (16,8).
- **Decals**: 111 wood-siding turf decals (72 straight, 34 corners, 5 ends) bordering nearly every deck edge — the single most-used object family after railings (21 + 14 corners, all recolored #4C3117 "wooden railing"). Decal rate 6.61/10 tiles, well above typical.
- **Lighting**: 16 fixtures total (8 `/obj/machinery/light/floor` + 8 small directional), 0.83 lights/10 tiles — deliberately dim; floor lights mark the deck promenade (e.g., (9,21), (13,21), (14,19), (14,17)), small bulbs only inside the hold and cabin.
- **Clutter**: 3.87/10 tiles, heavy on the open decks (tables with torch + cannonball stacks recur at (8,11), (14,11), (7,8), (15,8), (12,23)); 1.49 pixel-nudged atoms/10 (beer bottle, binoculars, coins, sheets, ammo). Zero flora, zero signage.
- **Recolor/prop-reuse habits**: festivus pole → "mast" (#825427) embedded in wall turfs; vault airlock → "Ye Olde Strong Door" (#825427); mineral door #6b6536; cabinet → "Davy Jones' Locker"; baseball bat → "knocking stick"; custom "Ghost Pirate Rum" bottle with flavored desc.

### (b) The read

This hull is going for **cursed derelict that never stopped being crewed** — a maritime ghost story told in station-mapped wood. Every zone reads nautical-undead rather than industrial:

- **Bridge/cabin**: opulent-cadaverous. The royal-black carpet against dark wood, the captain's comfy chair parked next to his own *remains* (the spawner icon is a bone pile), the rum-cigar-shotglass still-life at (12,2), and a locker literally named Davy Jones' — this is the pirate lord's quarters, kept ready for a dead man. Symmetric console pair (helm + weapons) sells discipline beneath the rot.
- **Gun deck**: martial store-room. Ranks of identical torch-and-cannonball tables, gunpowder barrels at the stern wall, the mast punching through the deck at (12,10) — an 18th-century gun deck compressed into 50 tiles. The broadside railed openings (y7–8, y10) say "broadside" even with the cannons gone.
- **Waist**: the working deck — galley bones (sugarcane, milk for skeletons, fermenting barrel), the gatling and its 4-shot ammo pile, and a head on a pike at (13,16) as the HR department. The pale blue carpet cross around the mainmast (12,18) is the ship's one moment of ceremony.
- **Forecastle**: the lookout's perch — a chair, binoculars, a beer, and a knocking stick within arm's reach of the bow tip. The color story overall is brown-on-brown warmed by torch-reds and the pale carpet, punctuated by the gold/silver of real and fake treasure; light level is low and warm (floor lights and torches, no tubes), with the void one railing away everywhere.
- **Camera moments**: (1) the waist viewed from the bow — pale carpet cross, mainmast rising out of its wood-framed socket, railings fading into black space; (2) the cabin — black carpet, bone-pile captain in his chair, the glint of the locker, through a door named "Ye Olde Strong Door".
- **Rules a module author MUST follow to feel native**: 1) wood-on-wood only — wood walls, wood siding borders on every exposed deck edge, railed (not walled) outer edges; no metal paneling, no trimline decals, no full-tube lights. 2) Airless or nothing — no vents, scrubbers, fans, or air alarms; any added floor uses `/airless` turfs; dress with tables, barrels, skeletal racks, and bone/loot clutter. 3) Keep the bilateral skeleton and break it only with single storytelling items (one headpike, one bottle), dim warm point lighting (floor lights, torches), and a recolored prop with a pirate name rather than a new sprite.

## 5. Modularization assessment

The hull is small (168 floor tiles) but coherent, and conversion is feasible at a modest 3 slots. Permanent hull: the bridge/cabin block y1–5 (helm, weapons console, cloak, interdictor, siphon, locker, vault door), the bow tip y25 + docking port, the entire exterior power ring (SMES, engines, solar wings, cable), the four turret nests, both mast walls (12,10)/(12,18), and the cryopod corner (15,9)+(16,9) — the sole spawn point. Modules must respect the ghostship constraints: `/area/template_noop` anchoring, airless turfs, no APC/atmos fixtures, `requires_power = 0` behavior.

- **Slot A — Gun deck**, y6–12, x6–16 (11×7). Current content = armory + treasury + powder store. Variants: plunder hold (loot shelves, money bags), boarding bay (2–4 boarding-pod consoles, bolas/ziptie racks), brig + armory (gives the 3 Buccaneers a workplace).
- **Slot B — Waist battery**, y13–18, x7–15 (9×6). Current content = gatling platform + galley scraps. Variants: restored broadside cannon battery (the tg original had 3 `/obj/structure/cannon`; ammo is already aboard), grog hall (fermenting barrels, mess tables), trophy deck (headpikes, skeletal racks).
- **Slot C — Forecastle**, y19–24, x8–14 (7×6, tapering). Current content = gunner nest + shield generators. Variants: Davy Jones shrine (bone pews, idol), mortar/missile deck (relocate the launchers here as the theme), captain's lookout (telescope, chart table).

Honest caveat: this is one of seven sibling pirate hull ports sharing one lineage, and its primary live role is the **NPC ghostship**. Conversion value is real but modest; if the program must triage, harvest first — the waist gun-deck composition (gatling + ammo + rack + headpike) and the treasure-hold cabinet pair (real + fool's decoys) are excellent ready-made module content for larger hulls.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **Zero-maintenance NPC-hull pattern**: `requires_power = 0` area + all-airless turfs + decorative power ring (fake solars, trackers, cabled catwalks) + pre-charged SMES. The ship looks like it has full engineering and needs none of it — ideal for event/NPC hulls (evidence: `solar/fake` kills processing, `code/modules/power/solar.dm:271-276`; 0 APCs/vents/scrubbers in lint).
- **Cheap nautical identity via siding decals**: 111 wood-siding decals tracing every deck edge turn rectangle decks into "planking" (stats file: top stacks are all siding).
- **Recolor-and-rename prop reuse**: festivus pole → mast, vault airlock → "Ye Olde Strong Door", cabinet → "Davy Jones' Locker", bat → "knocking stick" — big flavor, zero new assets (keys `QM`, `sf`, `Yr`, `an`).
- **Fluff-as-tutorial**: the cannon-instructions paper (11,9) teaches a mechanic in-world.
- **Spawn ergonomics**: cryopod + cryo-oversight console adjacent (15,9)/(16,9).
- **Decoy treasure**: dense "fool's gold/silver" fluff tiles ("Ha ha ha, you fool!") beside the real loot cabinet — memorable one-liner design.

**Avoid / fix:**

- **Vacuum hull sold to breathing crews**: the template sells 8 standard `/datum/outfit/job/*/pirate` slots (no species override), yet every tile is airless and no suits exist. Skeleton ghost-roles are fine; a human Captain suffocates in his own cabin. Either gate the ship to skeleton-immune play, add suits, or give the interior cabins air. (Verified: all turfs `/airless`; 0 atmos devices; 0 EVA items.)
- **Dead ammunition**: 8 cannonball stacks + 2 gunpowder barrels + instructions, zero `/obj/structure/cannon` (the tg original had 3; the port removed them). Loot that points at a missing machine reads as a bug to players.
- **Ghost-role spawners on a player-purchasable ship**: 3 skeleton spawners ((11,3), (11,23), (11,8)) let any ghost materialize mid-round as an armed pirate, captain included — inherited event logic, questionable for a bought player ship; confirm intent or strip for the player variant.
- **Unmaintainable exterior systems**: engines (7,15)/(15,15) and SMES (7,14)/(15,14) sit on catwalk clusters with no walkable connection to any deck (nearest deck tiles are walls at x8/x14; no door or airlock leads out). Lint's 15 "unreachable pocket" warnings are mostly these solar-wing tips and are accurate — fine for an indestructible-by-design NPC hull, bad for player repair after combat. The "bare wall run (9,1)–(13,1)" is the unseen stern face; cosmetic, ignorable.
- **Spawn capacity vs roster**: 8 job slots, 1 cryopod. Legal (`pick()` without consumption, `new_player.dm:142`) but every late-joiner crawls out of the same pod in a corner of the hold; 2 pods would match the 8-slot roster's feel.
- **Jobs without facilities**: 3 Buccaneers (security) have no brig/locker room; 3 Deckhands (service) have no service area — acceptable on an NPC-first hull, weak on the player purchase.
- **Template/map drift**: the .dm defines 4 sub-areas (bridge/cargo/commons/engineering) the DMM never uses — only the base area, with a redundant per-tile `requires_power = 0` var edit on all 258 tiles (belongs on the area definition); and the docking port's dirs are overridden in-map (2/2) against code defaults (4/8). Set area vars in code, delete dead sub-areas, and reconcile the port directions.


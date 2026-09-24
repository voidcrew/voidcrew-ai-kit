# Ship Study — Interdyne-class Biocraft (ship_pirate_interdyne.dmm)

Sources: `_maps/voidcrew/ships/ship_pirate_interdyne.dmm` (17×16, 272 tiles, 113 floor / 59 wall / 100 `template_noop`), template `voidcrew/mapping/shuttles/pirate_interdyne.dm`, NPC variant `voidcrew/modules/npc_ships/code/faction_pirates/faction_pirate_ships.dm`, render `data/minimaps/ship_pirate_interdyne-1.png`. All coordinates below were expanded from the TGM grid programmatically; object counts are exact.

## 1. Identity & role

- **Class:** Interdyne-class Biocraft (`/datum/map_template/shuttle/voidcrew/pirate_interdyne`, `voidcrew/mapping/shuttles/pirate_interdyne.dm:5`). File header: *"Former Interdyne Pharmaceutics employees turned pirates. Heavy threat."*
- **Unlock cost:** `part_requirements = list(PART_CLASS_COMBAT = 1, PART_CLASS_SCIENCE = 1)` — purchase list entry renders as "Interdyne-class Biocraft (1 combat, 1 science)" (`voidcrew/mapping/_mapping.dm:216`).
- **Crew (7 slots):** 1× Senior Resident (officer, command, captain/interdyne outfit), 2× Pharmacist (medical), 2× Enforcer (security), 2× Lab Assistant (assistant) — all `/datum/outfit/job/*/interdyne`.
- **NPC double:** yes. `/obj/structure/overmap/ship/npc/pirate/interdyne` (`faction_pirate_ships.dm:226`) reuses this exact template: *"A medical vessel operated by rogue pharmaceutical researchers. They need 'funding'."* NPC crew 3–5 (interdyne pirate troopers), 1–3 boarding pods, negotiation demand 700–12000. The hull is therefore both a player ship and a hostile overmap encounter, which explains its loot-density (advanced surgical tools ×3, rare surgery disks, mineral wealth) — it is stocked to be robbed as much as crewed.
- **Layout serving the role:** a pharma-pirate gunboat: combat bridge (helm + cloak + interdictor + scrambler + turret control) north, production chem lab west, surgery + virology east, pirate pad + MODsuit bay wrapped around the sole docking airlock south. It does crime (pirate pad, loot locator), manufactures crime (full chem/virology suite), and patches up after crime (surgery, cryo, 3 defibs).

## 2. Systems inventory

- **Mobile docking port:** 1× `/obj/docking_port/mobile/voidcrew/pirate_interdyne` at **(9,1)**, south-facing (`port_direction = 2`). Note: template sets `preferred_direction = 4` (east) but the map instance overrides it to `1` (north) — the template default disagrees with the hull geometry.
- **Cryopods (spawn):** **1×** `/obj/machinery/cryopod` at **(16,10)** — the ship's only spawn point (voidcrew cryopods self-register into `docking_port.spawn_points`, `voidcrew/modules/cryo/machine.dm:21`) for **7 job slots**. All seven crew wake from the same pod sequentially. The matching `/obj/machinery/computer/cryopod` oversight console at **(16,11) is embedded in a plastitanium wall** with no adjacent standable tile (neighbors: wall (15,11), dense cryopod (16,10), launcher wall (17,11), space (16,12)) — **unusable as mapped**.
- **Consoles:** helm (9,15); ship-combat camera `/obj/machinery/computer/camera_advanced/ship_combat` (7,13); syndicate crew monitor (11,13); turret control, lethal, unlocked (8,13); pirate pad control (8,2); pandemic (16,8); operating computer (12,11).
- **Engines:** 8× `/obj/machinery/power/shuttle_engine/ship/electric` in four external 2-engine diagonal pods on airless plating with yellow warning trimlines: NW (4,12)+(5,13), NE (13,13)+(14,12), SW (5,5)+(6,4), SE (12,4)+(13,5); dirs mixed 1/4/8 (rear + lateral thrust).
- **Power chain:** 1× `/obj/machinery/power/smes/magical` (8,4) — infinite self-charging (`code/modules/power/smes.dm:547`), i.e. there is deliberately **no generator room**; 4× `/obj/machinery/power/smes/full`, one per engine pod ((5,12), (13,12), (6,5), (12,5)); 1× APC (8,4, bluespace cell, AI wire cut) **stacked on the same tile as the magical SMES**; 5× power terminals ((5,11), (13,11), (6,6), (12,6), (8,3) — the first four under reinforced windows); 38 cable tiles. Caveat: `/area/shuttle` is `requires_power = FALSE` (`code/game/area/areas/shuttles.dm:7`) and every interior tile redundantly re-sets `requires_power = 0`, so area power is decorative; the grid's real job is feeding the engines and combat machines.
- **Atmospherics:** single `/obj/machinery/atmospherics/components/tank/air` at **(13,7)** feeding 22 hidden supply `manifold4w` segments → **6 vents** ((9,13), (11,10), (3,8), (15,8), (10,7), (9,3)). **Zero scrubbers, zero waste loop, no distro refill connector.** 1× air alarm (10,4, all-access). Side system: healium canister + visible portables connector (6,11) on a 2-segment visible dark-pipe stub serving the cryo cell (7,11).
- **External airlocks:** cyclelinked pair of `/obj/machinery/door/airlock/external/glass/ruin` — outer (9,1), inner (9,5) — both with `/obj/structure/fans/tiny`, `id_tag = "pirateportexternal"`, bolt button at (8,6). This is the **only** exterior egress.
- **EVA/emergency:** 3× `/obj/machinery/suit_storage_unit/interdyne` ((10,2), (10,3), (10,4)) = Interdyne MODsuit + syndicate mask + O₂ tank each (`suit_storage_unit.dm:146`) — 3 suits for 7 crew; 3 extinguisher cabinets ((4,9), (11,14), (14,7)); 2 defibs + 1 compact combat defib + 1 charging mount; medbot "Dr. Pax" (3,8).
- **Defenses:** 4× ship laser turrets ((6,15), (7,16), (11,16), (12,15)); 2× missile launchers ((1,11), (17,11)); 2× shield generators ((14,10), (15,10)); cloak device (7,14); interdictor (11,14); shuttle scrambler (8,15); 4× syndicate energy porta-turrets ((1,6), (17,6), (7,1), (11,1)) slaved to the bridge turretid; 14× preopen shutters, all `id = "interdynebridge"`, over every hull-tip window, toggled by one bridge button (10,13).
- **Flags:** only 1 spawn for 7 slots; unusable cryo console; no scrubber network; single finite air tank as sole distro source; only 1 air alarm ship-wide.

## 3. Layout structure

Cross/diamond hull, one interior area (`/area/shuttle/voidcrew/pirate_interdyne`) everywhere. Zones (floor counts approximate, door tiles marked):

| Zone | Function | Bounds | Tiles |
|---|---|---|---|
| Bridge | helm + ship combat CIC | x6–12, y12–16 | ~14 + 1 hatch (9,12) |
| Chem lab (west wing) | production chemistry | x1–5, y6–11 | ~14 |
| Cryo alcove | cryo cell + healium | x6–7, y10–11 | 4 + hatch (7,9) |
| West vestibule | connector + kit tables | x6–7, y6–9 | ~3 + hatch (6,8) |
| Spine | N–S corridor, pipe/cable trunk | x8–10, y6–11 | ~12 |
| Surgery (east) | OR + recovery | x11–12, y6–11 | ~8 + hatches (11,9), (12,8) |
| Viro/cryo bay (east wing) | virology + cryopod + shields | x13–16, y7–11 | ~14 |
| South docking bay | airlock chamber, MODsuits, pirate pad, APC/SMES | x7–11, y1–5 | ~9 + 2 external airlocks |
| Engine pods ×4 | thrusters + SMES (exterior, EVA-only) | diagonal corners | 12 airless plating |

- **Topology:** a single north–south spine (x8–10) with every room hanging off it; one door per room (all 5 interior hatches carry syndicate-general access helpers; bridge hatch and outer airlock have cut AI wires). Surgery additionally opens onto the spine at (11,8)/(10,8) with no door.
- **Adjacency choices:** chem production (west) is mirrored by medbay (east) so Pharmacists bounce across the spine; cryopod/spawn sits deep in the medbay corner; pirate pad and MODsuit SSUs sit inside the airlock chamber itself — raid kit lives at the door.
- **Entry/flow:** south airlock → bay → spine → crossroads (8–10, 7–8) → branch west (lab), east (medbay), north (bridge). Dead-ends at every tip; no loops.

## 4. Visual language & vibe

**(a) Inventory.** One palette ship-wide: `/turf/open/floor/iron/dark` (87 tiles) with dark-blue `turf_decal/tile/dark_blue/*` trim (74 pieces — half/anticorner/opposingcorners/fourcorners), `/turf/closed/wall/mineral/plastitanium/nodiagonal` walls (59), reinforced plasma-plastitanium window arcs (18 spawners, 14 shuttered). Yellow warning trimlines exist only on the engine pods. Lighting is 8 fixtures total (0.71/10 tiles): 1 floor light (bridge), 2 no-nightlight tubes (chem lab, viro bay), 3 **blacklights** (surgery (12,10), cryo alcove (6,10), spine-south (10,6)), 2 small bulbs. Density 3.45 objects/floor tile, clutter 8.85/10 — high, but it's *display* clutter: 10 reinforced plastitaniumglass tables used as gear shrines (surgical sets ×3, bioterror sprayers ×2, chem kits, medbeam/syringe-gun/sleepy-pen table, and the absurd viro stockpile of 17 gold + 16 silver bars + uranium + monkey cubes + milk at (15,7)).

**(b) The read.** The whole ship is a **corporate black-site lab that fell into the hands of its test subjects**: sterile dark-blue-on-gunmetal institutional flooring, armored plastitanium walls, UV blacklights humming over the operating table and cryo cell — then the sterility is betrayed by pirate clutter: handcuffs on the floor (15,9), a "SyndicateDrug Plus" vendor (5,7), chemsprayers and a tuberculosis grenade kit left out like coffee mugs. The **bridge** is the one "officer" space — three comfy chairs, a warm floor light, panoramic shuttered glass; it reads *quiet command yacht*. The **chem lab** reads *back-alley pharmaceutical kitchen* — grinder, dispenser, drug vendor, one office chair, stacks of plasma and beakers. **Surgery/viro** reads *clinical menace* — blacklight over blood freezer and IV, brainwashing/sleeper-protocol disks on the operating computer, L3 biohazard closet. The **viro/cryo bay** is the treasure room — bullion stacked on glass, monkey cubes and milk (virus food) next to the ship's only cryopod, shield generators squatting beside it. **Camera moments:** (1) standing on the bridge at (9,14) facing the three-window north arc with shutters half-open over space; (2) the viro bay bullion table glowing under the bay's single tube, with the cryopod and twin shield generators behind it. Asymmetry is mild (east/west wings differ in depth; the east tip has a walled-off 9th row where the west has glass) and works in the ship's favor.
**Rules for module authors:** (1) stay on the two-note palette — dark iron floor + dark-blue tile decals, plastitanium walls; no wood, carpet, or light-colored turfs anywhere. (2) Light sparsely and deliberately — small bulbs/tubes only, blacklights reserved for "lab" spaces, and accept dark corners; no full-tube grid lighting. (3) Present gear as wall-hugging machinery rows plus glass-table displays with matching dark-blue trim — never scatter items on bare floor (the single handcuffs box is the exception that proves the rule).

## 5. Modularization assessment

Small hull (17×16, 113 floor tiles) but a real, coherent ship — merits conversion with **3 primary slots + 1 micro-slot**; more would fragment it.

- **Slot A — west wing, x1–5 / y6–11 (~5×6, 14 fl):** currently chem lab. Variants: chem lab (stock), armory + 2-cell brig (gives the 2 Enforcers an actual workplace), grow-op/hydroponics, loot vault. Single-door slot (hatch at (6,8)); supply pipe + cable already stub in via (5,8)/(4,8).
- **Slot B — east wing, x13–16 / y7–11 (~4×5, 14 fl):** currently virology + cryopod + shields. Variants: virology (stock), **crew quarters with 4–6 cryopods** (fixes the 1-spawn bottleneck — recommended stock variant), cloning/body bay, holding cells. Must re-home the 2 shield generators and the air tank at (13,7) (or keep the tank in permanent hull by moving the slot boundary to x14).
- **Slot C — surgery, x11–12 / y6–11 (2×6, 8 fl):** currently OR. Variants: surgery (stock), secondary CIC/comms room, telecomms/server nook, advanced-procedures lab. Narrow 2-wide module — good test of the connector pattern on a corridor room.
- **Slot D (micro) — cryo alcove, x6–7 / y10–11 (2×2):** currently cryo cell + healium. Variants: cryo (stock), EVA/utility locker nook, toxins storage.
- **Permanent hull:** bridge block x6–12 / y12–16 (helm, docking linkage, all combat systems, shutter button), the spine x8–10 / y5–11 (distro + cable trunk), the south docking bay x7–11 / y1–5 (contains the only docking port (9,1), the airlock pair, the magical SMES + APC), and all four external engine pods. The sole cryopod is *inside* Slot B today — if B becomes crew quarters the "sole cryopod stays permanent" rule is satisfied by making that variant the stock one; otherwise add 1–2 pods to the permanent bay.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **Cyclelinked double airlock with tiny fans** ((9,1)+(9,5)): a real 2-door pressure chamber as the docking vestibule — the modular program's standard docking module should look exactly like this.
- **One-button ship-wide shutter lockdown:** all 14 hull windows share `id = "interdynebridge"` on preopen shutters, toggled from the bridge (10,13). Cheap, legible, great for "battle stations".
- **External engine pods:** 2 engines + 1 SMES + warning trimline on airless plating per pod, wired through window-terminals; clean topology, EVA-serviceable, zero interior space cost.
- **Magical SMES on small hulls:** infinite power with no generator room (`smes/magical`) — right call at this size; document it as the sanctioned alternative to a gen module.
- **Disciplined two-color decal system** (dark-blue tile trim + yellow hazard only on engines) and **blacklight-as-zoning** (UV = "lab space") — both directly reusable as module style rules.

**Avoid / fix:**
- **Spawn starvation:** 1 cryopod for 7 job slots — every latejoin queues through one pod tile. Minimum sane ratio is ~1 pod per 2–3 slots.
- **Walled-in console:** cryopod oversight console (16,11) sits *inside* a wall tile, ringed by wall/dense/space — completely unusable; the ship's slot-swap UI is dead. The lint pass did **not** catch this; eyeball every wall-adjacent console.
- **Jobs without facilities:** 2 Enforcers get one box of handcuffs (15,9) and no brig/armory; 2 Lab Assistants get nothing; no food, beds, or hygiene anywhere on a 7-crew ship.
- **Atmos dead-ends:** no scrubbers, no waste loop, one finite air tank, one air alarm — a single breach permanently degrades the ship and toxins can never be scrubbed.
- **Dangling/duplicated door ids:** hatches (9,12) and (6,8) carry `id_tag = "piratebridgebolt"` with **no matching button anywhere** (the two real buttons use `interdynebridge` / `pirateportexternal`), and the chem-lab hatch (6,8) is *named* "Bridge" — copy-paste residue from the real bridge hatch.
- **Template/map drift:** `preferred_direction` is east in the template, overridden to north in the map; and the template defines 5 named sub-areas (bridge/medbay/laboratory/commons/engineering) that the dmm never uses — everything is the base area. Modular conversion should adopt the sub-areas (modules need area granularity) and fix the direction at template level.
- **Lint triage note:** all 18 reported lint problems are false positives or by design — 8 exterior engine-pod tiles (EVA-only), 6 shutter-over-window stacks misread as doors ((1,7), (1,8), (9,16), (11,3), (17,7), (17,8)), 1 climbable display table (11,6), 1 window-buried power terminal (13,11) — confirming the heuristic warnings about window/poddoor stacks; the one genuine defect (16,11) was unreported.


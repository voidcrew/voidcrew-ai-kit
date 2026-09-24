# Ship Study — Goon-class Repurposed Emergency Shuttle (ship_goon.dmm)

## 1. Identity & role

- **Class**: "Goon-class Repurposed Emergency Shuttle" (`/datum/map_template/shuttle/voidcrew/goon`, `voidcrew/mapping/shuttles/goon.dm:1-5`). As the name admits, the hull is a homage/recreation of Goonstation's emergency shuttle: four color-coded pods (medbay NW, engineering SW, cryo/lounge SE, cockpit E) bolted onto a central corridor spine. The docking-port code comment "Brewing up something awful here" (`goon.dm:49`) and the captain plushie renamed "The Captain of This God Damn Ship" with desc "A cute toy resembling THE motherfucking captain." (tile (17,6)) confirm the joke-homage intent.
- **Unlock cost**: `part_requirements = list()` — free starter ship, no parts.
- **Crew complement** (job slots, `goon.dm:7-45`, 8 total): Captain ×1 (officer), Shaft Miner ×1, Station Engineer ×1, Atmospheric Technician ×1, Medical Doctor ×1, Assistant ×3.
- **Layout ↔ role fit**: every job gets a real facility despite the 19×11 footprint — bridge with helm for the Captain, a mining bay (ORM + autolathe + gear table + drop pod) for the Miner, a generator/atmos pod for Engineer + Atmos Tech, and a surgical medbay for the Doctor. Assistants get the commons (kitchen, pod beds, holopad). It is a self-sufficient all-rounder starter.
- **NPC ship**: No. Grep of `voidcrew/modules/npc_ships/` finds no reference to this hull; the only "goon" hits there are unrelated goonstation voice-bark sound names (`goon.skelly` etc. in `pirate_hologram.dm`).
- **Modular system**: The template has no `has_upgrade_slots` and the DMM contains zero `/obj/modular_map_root/ship_upgrade` markers — this is a monolithic hull.

## 2. Systems inventory

Map is 19×11 (209 tiles; 129 floor, 47 wall, 33 `/turf/template_noop` border). Coordinates are BYOND (x right, y up, origin 1,1 bottom-left), verified by programmatic expansion of the TGM grid.

| System | Count | Type / locations |
|---|---|---|
| Mobile docking port | 1 | `/obj/docking_port/mobile/voidcrew/goon` at (19,6), dir=8, on the bow tip inside the bridge (key `Jc`) |
| Cryopods (spawn points) | 2 | `/obj/machinery/cryopod` at (14,4) and (14,5); cryo oversight console `/obj/machinery/computer/cryopod` on the (14,4) tile at pixel_y=-32 |
| Helm console | 1 | `/obj/machinery/computer/helm` at (18,6), dir=8, facing 5 comfy chairs at (16,5),(16,7),(17,5),(17,6),(17,7) |
| Thrusters | 4 | 2× `/obj/machinery/power/shuttle_engine/ship/fueled/plasma` at (1,2),(1,10); 2× `/obj/machinery/power/shuttle_engine/ship/electric` at (2,1),(2,11); all dir=4, on plating at the four SW/NW corner nacelles |
| Engine heaters | 2 | `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` at (2,2),(2,10), each adjacent to a plasma thruster (plasma thrusters "burn plasma from an adjacent heater", `voidcrew/modules/shuttle/engine/fuel.dm:96-102`) |
| Generators | 2 | `/obj/machinery/power/port_gen/pacman` at (5,5) (with 5 plasma sheets + box decal) and (6,5) (with terminal + box decal) |
| SMES | 3 | `/obj/machinery/power/smes/engineering` at (3,1), (3,11), (7,5) |
| Terminals | 3 | (3,2), (3,10), (6,5) |
| APCs | 4 | Engineering (7,3) dir east, Medbay (7,7) dir south, Commons (9,6) dir west, Bridge (16,7) dir west — one per area, all `/auto_name/directional` |
| Air alarms | 4 | (4,5) eng, (6,9) medbay, (9,7) commons, (16,5) bridge |
| Fire alarms | 5 | (4,2), (5,7), (9,2), (14,9), (17,5) |
| Vents / scrubbers | 5 + 5 | Vents `/vent_pump/on/layer4` at (3,5),(4,9),(12,5),(12,8),(16,7); scrubbers `/vent_scrubber/on/layer2` at (4,7),(5,3),(9,7),(12,3),(16,5) — every one of the 4 areas has ≥1 of each |
| Atmos tanks | 2 | Plasma tank (2,4) dir=4; air tank (4,2) layer4 — plus O2 tank dispenser (6,3), welding fueltank (3,2) |
| Atmos plumbing | — | Ship-wide supply (layer4) + scrubbers (layer2) smart-manifold loops under nearly every floor tile, plus a third purple network (visible at (4,2),(4,3),(4,4)) routed through all three glass-airlock tiles; 3 volume pumps at (3,2),(3,4),(3,10); exterior waste exhaust `/outlet_injector/on/layer2` on plating at (12,11). Exact flow topology of the purple loop not fully verifiable statically |
| External airlocks | 4 | `/obj/machinery/door/airlock/titanium` "Emergency Shuttle Airlock" at (9,1),(10,1) (south face) and (9,11),(10,11) (north face); **every one has a `/obj/structure/fans/tiny`** |
| Cargo/EVA bay | 1 | Pair of `/obj/machinery/door/poddoor` id="goon" at (12,10),(13,10) on the north face, each with a tiny fan, controlled by `/obj/machinery/button/door` id="goon" at (13,10) (pixel_x=26) — a fan-protected, atmos-safe dock |
| Internal doors | 3 glass airlocks | "Emergency Shuttle Infirmary" (8,8), "Emergency Shuttle Engineering" (8,4), "Emergency Shuttle Cockpit" (15,6); plus survival-pod windoors at (11,3),(11,4),(12,3),(13,3) and a plain windoor (4,10) |
| EVA / emergency gear | thin | 1× `/obj/machinery/suit_storage_unit/standard_unit` (14,9); 1× emergency toolbox (16,8); **zero defibrillators and zero fire extinguishers in the entire DMM** (grep-verified) |
| Defenses | none | No weapons, turrets, or shields anywhere |
| Other notable machines | — | Autolathe (11,8), ore redemption machine (11,9), ore box (14,8), player-piloted orbital drop pod `/obj/structure/closet/supplypod/drop_pod` (10,10), stasis bed (7,9), operating table (2,7) + operating computer (2,8), wallmed (5,10), shower (7,7), microwave (11,5), holopad (13,4), intercom (17,7) |

**Missing essentials**: none strictly — both spawn pods, helm, docking port, power, and full atmos coverage exist. Weakest links: only 1 EVA suit for 8 crew, no defib/extinguisher, and one cryopod is entombed (see §6).

## 3. Layout structure

| Zone (area) | Bounds | Tiles | Function |
|---|---|---|---|
| Medbay pod (`/area/.../goon/medbay`) | x1–8, y7–11 | 36 | Surgery (op table + computer + stasis), medical storage, wallmed, shower — **plus the NW engine nacelle**: both NW thrusters (1,10),(2,11), SMES (3,11), heater (2,10), terminal (3,10) sit in the medbay area |
| Engineering pod (`/area/.../goon/engineering`) | x1–8, y1–6 | 44 | SW engine nacelle, 2 PACMANs, 2 SMES, fuel/plasma tanks, engi closets, tool storage |
| Commons spine + east pods (`/area/.../goon/commons`) | x8–15, y1–11 | 65 | Central 2-wide corridor (x9–10, y2–10) with N/S external airlocks; mining bay (x11–14, y7–9: ORM, autolathe, ore box, gear table, suit storage); kitchen/lounge (x11–13, y4–6: microwave, donk/beer table, holopad); cryo nook (14,4–5); pod-bed row (x11–13, y3, three survival-pod sleeping capsules); poddoor cargo dock (x12–13, y9–10) |
| Bridge pod (`/area/.../goon/bridge`) | x15–19, y3–9 | 31 | Helm, 5 chairs, cryo-adjacent command tables, intercom, radio, captain plushie, emergency toolbox |
| Border (`/area/template_noop`) | perimeter | 33 | Noop void border |

- **Topology**: dumbbell. The x9–10 corridor is the sole north–south artery; medbay and engineering hang off it west through the two named glass airlocks at x8; the bridge hangs off east through the cockpit airlock (15,6); the east-commons rooms are open-plan off the corridor. All rooms are one door deep from the spine — zero redundant internal paths, so a single breached/blocked door isolates a pod.
- **Entry points**: south pair (9,1),(10,1) — main boarding doors; north pair (9,11),(10,11) — but (10,11) opens directly onto the dense drop pod at (10,10) and works only as a pod-boarding vestibule (verified: `/obj/structure/closet/supplypod/drop_pod` is `density = TRUE`, `voidcrew/modules/drop_pod/drop_pod.dm:31`); poddoor bay (12–13,10) — fan-sealed space-side dock. Effectively 3 walkable exterior doors + 1 pod bay + 1 blast-door dock.
- **Adjacency choices**: medbay and engineering mirror each other across the spine (shared wall at y6); cryo nook and pod beds are tucked in the quiet SE corner; mining bay sits next to the poddoor dock so ore can be hauled in from space; the drop pod sits at the north airlocks for surface deployment.

## 4. Visual language

- **Floor palette = zone color-coding** (titanium mineral floors): blue = medbay (21 tiles), yellow = engineering *and* bridge (33), plain grey titanium = spine (26), white = mining/utility (14), purple = cryo/lounge (11), bare plating (24) reserved for window/nacelle tiles and the exterior ledge. You can read the ship's zoning from the floor alone.
- **Walls**: 44 `/turf/closed/wall/mineral/titanium` + 3 `/nodiagonal` — a plain titanium hull, no reinforced differentiation.
- **Windows**: 15 full-tile reinforced shuttle-window spawners (+grille) on plating forming the pod shells and engine nacelles; directional reinforced window spawners used as "rails" on top of tables (medbay supply table (4,10), bridge console tables (16,4),(16,8),(18,5),(18,7)); plasma-glass around both engine heaters (2,2),(2,10); survival-pod windows + windoors give the sleep capsules their capsule-hotel look.
- **Decals**: almost none — exactly 2 `/obj/effect/turf_decal/box` under the two PACMANs (5,5),(6,5) (0.16 decals/10 tiles, stats file).
- **Lighting**: sparse — 9 fixtures total (0.70/10 tiles): full tubes over work areas (corridor (9,5), cryo (14,5), mining table (14,7), medbay shower (7,7), SMES (7,5)), small bulbs elsewhere. The 65-tile commons runs on 3 lights; mood is dim/utilitarian.
- **Signage/greeble**: 4 NT signs on the exterior north/south hull walls (8,1),(8,11),(11,1),(11,11); underfloor cable+pipe stacks on nearly every tile (the top object stacks in the stats file); pixel-nudged hand items (0.70/10) — medkits, toolboxes, intercom, the cryo console.
- **Density character**: 2.38 objects per floor tile, clutter 2.71/10 — every tile earns its keep; the homage look comes from the crowded colored pods against the bare grey spine. The hull's identity is the Goonstation emergency-shuttle silhouette: four bright pods, dark nacelles, grey spine.

## 5. Modularization assessment

**Verdict: do not convert.** The hull is 19×11 with 129 floor tiles, it's a free starter, and its entire identity is the *fixed* four-pod homage layout — there is no slack space anywhere (2.38 objects/tile). Worse, critical systems are deliberately smeared across pod boundaries: the medbay area contains two thrusters, a SMES, a heater and a terminal (x1–3, y10–11), so excising any pod severs power/atmos/engine runs. Any 3–6 slot scheme would cost more systems surgery than the ship is worth.

If the program ever forced slots onto it, the only structurally clean candidates would be:

| Slot | Bounds (interior) | ~Size | Possible variants |
|---|---|---|---|
| Medbay pod | x2–7, y7–10 | 6×4 | surgery suite / chemistry nook / medical storage |
| Mining bay | x11–14, y7–9 | 4×3 | mining gear room / cargo crates / workshop |
| Cryo-lounge pod | x11–14, y3–5 | 4×3 | cryo + capsule bunks / mess hall / dorm |

…with bridge+docking (x15–19), the spine (only exterior doors), the engineering pod (generators, tanks, distro core) and at least the reachable cryopod (14,5) as permanent hull. But the engine/SMES/terminal tiles embedded in the medbay pod make even slot #1 costly.

**Sections worth harvesting as module content for other ships:**
- The capsule-bunk row (x11–13, y3): survival-pod windows + windoor + `/obj/structure/bed/pod` — a 3-tile crew-quarters motif.
- The fan-sealed poddoor dock (12–13,10): poddoor + tiny fan + interior button — a reusable atmos-safe cargo door pattern (but namespace the id, see §6).
- The mining corner kit (ORM + autolathe + ore box + gear table) as a compact "prospector bay" module.
- The cryo nook *concept* (2 pods + oversight console) — only after fixing the entombment in §6.

## 6. Patterns worth copying / anti-patterns

**Copy:**
- **Tiny fans under every exterior closure**: all 4 titanium airlocks *and* both poddoors carry `/obj/structure/fans/tiny` ((9,1),(10,1),(9,11),(10,11),(12,10),(13,10)) — hull entries never vent the ship even when opened. Cheap, foolproof; make it the module-dock standard.
- **Complete per-room life-support coverage**: each of the 4 areas has its own APC, air alarm, ≥1 vent, ≥1 scrubber (coordinates in §2). The lint report confirms APC/vent/scrubber in every room ≥4 tiles.
- **Floor-color zoning** (§4) — instant room readability at zero object cost.
- **Named glass internal airlocks** ("Emergency Shuttle Infirmary/Engineering/Cockpit") — wayfinding plus visibility through the door.
- **Wall-mounted directional variants everywhere** (all 4 APCs, air/fire alarms, intercom at pixel_y=28) keep the tiny floor plan walkable.
- **Two spawn pods** is the right redundancy instinct for an 8-slot ship — execution is the problem (below).

**Avoid:**
- **Entombed spawn point**: cryopod (14,4) is sealed on all four sides — holopad (13,4, dense machinery), nodiagonal wall (14,3), full shuttle window (15,4), and the other cryopod (14,5); diagonals are corner-blocked. Joining picks a random pod (`pick(joined_ship.shuttle.spawn_points)`, `voidcrew/edits/mobs/new_player.dm:142`), and exiting dumps the mob on the pod's own tile (`dump_inventory_contents` → `get_turf(src)`, `_machinery.dm:394-395`), so ~50% of joiners wake up permanently trapped; the cryo oversight console on the same tile is only clickable diagonally from (13,5). **Never place a spawn machine without a standable, path-connected exit tile.**
- **Buried maintainables**: SMES (3,1) is boxed in by engine (2,1), wall (4,1), pump (3,2) and air tank (4,2); SMES (3,11) by engine (2,11), wall (4,11), pump (3,10) and table (4,10). Both work hands-off but can never be reconfigured — with no RCON console aboard, 2/3 of the ship's SMES are UI-dead. Lint's "furniture-locked" flags at (2,4) plasma tank and (3,5) vent are the same pattern but *benign*: anchored atmos hardware needs no player access. (Lint's "machine at (15,4)" does not match the DMM — (15,4) is a window-spawner tile; the genuinely enclosed machine is the cryopod at (14,4), so treat the heuristic coordinates as drifted.)
- **Area boundaries drawn through system groups**: the NW engine cluster (2 thrusters, SMES, heater, terminal at x1–3, y10–11) belongs to the *medbay* area/APC. Engine power draw is billed to sickbay; any area-based power/event logic will misbehave. In modular ships, keep each system cluster inside one area.
- **Generic legacy id**: poddoors and their button share the bare string id `"goon"` ((12,10),(13,10)). Duplicated in a modular context (two bays, or a module instanced twice on one hull), every door with that id fires together. Namespace ids per ship/slot (e.g. `goon_cargo_bay`).
- **Dead-end exterior door**: airlock (10,11) opens onto the dense drop pod (10,10) — fine as an intentional pod-boarding vestibule, but it silently halves the north entrance; lint flagged it as "no clear through-path". If intentional, name the door accordingly.
- **Emergency-gear starvation at 8 crew**: 1 EVA suit (14,9), 1 emergency toolbox, 0 defibrillators (a surgical medbay with stasis but no defib), 0 fire extinguishers. Spawn-capacity math is also flavor-thin: 2 cryopods and 3 pod beds for 8 job slots (mechanically fine — pods are re-picked per join and reused), but modules for larger crews should scale pods/suits to slot count.

## Vibe read (render pass)

From `data/minimaps/ship_goon-1.png` + heuristic lit overlay `ship_goon-1-lit.png` (no wall occlusion).

- **Whole-hull impression** — a toy box. Four saturated titanium floor colors (blue, yellow, purple, white) butted against a plain gray spine, with almost zero decals or grime anywhere (0.16/10 tiles). Where every other hull in the fleet tells its story through clutter and wear, goon tells its story through pure color blocking — it reads cheerful, cartoonish, brand-new, exactly right for a Goonstation homage and a free starter ship.
- **Medbay pod (x1-8, y7-11, blue)** — friendly walk-in clinic: bright blue floor, op table and stasis bed along the wall, shower in the corner. Nothing ominous, no blood, no shadows; it feels like the medbay in a tutorial.
- **Engineering pod (x1-8, y1-6, yellow)** — a busy home garage: two PACMANs on their box decals, closets, tanks and tool clutter packed shoulder to shoulder. Dense but organized; hobbyist energy rather than industrial oppression.
- **Commons spine + lounge (center)** — the gray corridor is deliberately mute so the pods pop. The purple cryo/lounge corner with its capsule-bunk row (x11-13, y3) and green cryopods does a charming capsule-hotel-in-miniature; the white mining bay above it is a tidy utility closet with the drop pod parked at the north door.
- **Bridge pod (x15-19, y3-9, yellow)** — the memorable room: five comfy chairs arced in front of the helm like a family car, with the captain plushie enthroned at (17,6). Going for: clubhouse cockpit — command as a group activity. The window-railed console tables give it a genuine cockpit-canopy feel on the render.

**Camera moments:** (1) the bridge at (16-18,5-7) — plushie, chair arc, helm, docking tip beyond; the ship's whole personality in one frame. (2) the corridor crossing at (9-10,5-7) where blue, yellow, purple and gray floors all meet within a few tiles — the color-zoning diagram made walkable.

**Contradictions with study:** one tonal correction. §4 calls the mood "dim/utilitarian" from the sparse fixture count; on the render (and the mild lit overlay) the dominant impression is bright, clean and playful — the saturated floors carry the mood, and the sparse lighting reads as economy, not atmosphere. The study's structural claims (color zoning, capsule row, density, bare decals) are all confirmed.

**Rules for module authors:**
1. Color is the language: a module must claim exactly one saturated titanium floor color for its function (blue medical, yellow engineering/command, purple crew, white utility) and keep the connective tissue plain gray. Mixed or muted palettes read as foreign here.
2. No grime, no wear, no blood — this hull is showroom-clean by design. Story is told with function props (plushie, capsule bunks, drop pod), not decay.
3. Every exterior closure keeps the tiny-fan seal, every internal door stays named glass, and any new poddoor id must be namespaced (`goon_*`) — the bare `"goon"` id is the documented trap.

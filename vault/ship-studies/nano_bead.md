# Ship Study — Bead-class Corporate Frigate (ship_nano_bead.dmm)

Sources: `_maps/voidcrew/ships/ship_nano_bead.dmm` (full TGM read, 22×19 grid, expanded by hand), `voidcrew/mapping/shuttles/nanotrasen/bead.dm`, `data/minimaps/ship_nano_bead-1.png`, provided stats/lint inputs. Coordinates are BYOND (x right, y up, origin 1,1 bottom-left).

## 1. Identity & role

- **Class:** Bead-class Corporate Frigate (`/datum/map_template/shuttle/voidcrew/bead`, "Bead-Class"), Nanotrasen-aligned (template lives under `voidcrew/mapping/shuttles/nanotrasen/`).
- **Unlock cost:** `part_requirements = list(PART_CLASS_MISC = 1)` — 1 Misc ship part (`voidcrew/mapping/shuttles/nanotrasen/bead.dm:5`). Cheap entry-tier frigate.
- **Crew (6 slots):** 1× Captain (officer), 1× Station Engineer, 1× Atmospheric Technician, 3× Security Officer. No medical, service, or cargo jobs.
- **Role:** NT corporate patrol/security frigate. The layout says it plainly: the two biggest fitted rooms after the engine bay are the **Armory** (x8–11, y12–17) and **Brig** (x8–11, y3–7), flanking the west end of the spine; cargo and engineering are utilitarian side rooms; the bridge is the one "nice" space. Half the crew is security, and the armory holds exactly 3 sets of everything (3 bulletproof vests, 3 riot suits, 3 SWAT helmets, 3 sechailers per rack at (10,13)–(10,14)) — scaled to the 3-officer manifest.
- **NPC ship:** No. Grep for `bead`/`nano_bead` under `voidcrew/modules/npc_ships/` returns nothing, and the only repo-wide hit for the suffix is the template itself. Player-purchased hull only.

## 2. Systems inventory

**Docking port:** `/obj/docking_port/mobile/voidcrew/bead` at **(14,1)** — stacked on the external airlock tile (`vA`), so the south airlock doubles as the dock umbilical. `port_direction = 4`, `preferred_direction = 4` (EAST), matching the ship's bow-east orientation (engines at x=2, windowed bow at x=21–22). `area_type = /area/shuttle/voidcrew/bead`.

**Spawn points:** 1× `/obj/machinery/cryopod` at **(11,17)** with `/obj/machinery/computer/cryopod` pixel-shifted `pixel_y = 32` onto the north wall tile (11,18). Cryopods self-register as spawn points (`voidcrew/modules/cryo/machine.dm:21`); join picks a random registered pod (`voidcrew/edits/mobs/new_player.dm:142`). **One pod for 6 slots** — works (crew wake sequentially from the same pod), but note the pod is inside the *Armory*, a secure room.

**Helm/consoles:** `/obj/machinery/computer/helm` at **(21,10)** (dir 8, facing the captain's comfy chair at (20,10)). Bridge also has `/obj/machinery/computer/crew` (21,11) and `/obj/machinery/computer/records/security` (21,9). Plus fax (17,13), holopad (18,10), recharger (17,7), 2× intercom (17,12), (17,8).

**Engines (6, all dir 4, aft wall x=2):** 4× `/obj/machinery/power/shuttle_engine/ship/electric` (ion, engine_power 10, draw grid power — `voidcrew/modules/shuttle/engine/electric.dm`) at (2,7), (2,9), (2,11), (2,13); 2× `/fueled/plasma` (engine_power 25, burn plasma from an adjacent heater) at (2,8), (2,12). Heaters `/obj/machinery/atmospherics/components/unary/shuttle/heater/tank` at (3,8), (3,12) — the `/tank` subtype spawns with a full plasma internals tank and defaults to tank mode (`shuttle_heater.dm:246-254`), so plasma thrusters work with zero pipe hookups. Total engine_power = 4×10 + 2×25 = **90**.

**Power chain:**
- Generation: `/obj/machinery/power/port_gen/pacman` (15,4) + `/pacman/super` (13,5), with a fuel crate (30 plasma + 5 uranium sheets) at (13,4); 1× `/obj/machinery/power/rtg` at (4,10) in the aft bay.
- Storage: 5× `/obj/machinery/power/smes/engineering` — a 4-unit bank behind directional r-windows at (3,7)/(3,9)/(3,11)/(3,13), plus 1 at (15,7).
- Distribution: 4× `/obj/machinery/power/terminal` (4,7)–(4,13) facing the SMES bank, 1 at (15,6); cable spine runs through the hallway mid-row and through the (6,10) hatch into the aft bay.
- **9× APC** — one per area: hallway (7,9), brig (8,7), armory (10,15), engineering (13,7), bridge (17,11), port maint (18,15), starboard maint (18,5), aft maint (4,10), cargo (15,14). Full coverage, no gaps.

**Atmospherics:** Layer-4 supply + layer-2 scrubbers loops under nearly every room (top stack in stats: 14 tiles with both manifolds). Distro source: `/obj/machinery/atmospherics/components/tank/air` (17,4, layer 4) in starboard maint. 7× `vent_pump/on/layer4`: (15,15) cargo, (18,12) bridge, (10,7) brig, (11,4) brig cell, (14,4) engi, (10,16) armory, (15,11) hallway. 7× `vent_scrubber/on/layer2`: (8,14), (8,6), (8,4), (18,8), (12,13), (13,6), (7,9). 7× air alarms, 5× fire alarms. Waste exhaust: volume pump "Waste To Exhaust" (5,10) → scrubber manifolds embedded in wall tiles (3,10) and (2,10) → `passive_vent/layer2` (1,10) to space. Engine fuel (orange visible pipe): plasma tanks (6,15) and (6,5) → 4 named "engine fuel pump" binary pumps (6,14), (6,6), (4,8), (4,12) → the two heaters.

**External airlocks / hull openings:** Only two.
1. South (starboard) personnel airlock: external airlocks (14,1) and (14,3) with cyclelink helpers, `dp_vent_pump` (14,2) between — a proper 1×1 cycling chamber; also carries the docking port.
2. North cargo loading mouth: 3× `/obj/machinery/door/poddoor` id `"bubbledoors"` "Cargo Bay Blast Door" at (13,19)–(15,19), each stacked with `/obj/structure/fans/tiny`, red/white striped decals, button "Cargo Blast Doors" id `bubbledoors` at (15,18).

**EVA/emergency gear:** 6 suit storage units — 2× `standard_unit` on bridge (19,13), (19,7); `ert/commander` (20,8); 2× `ert/engineer` (4,14), (4,6); 2× `ert/security` (13,18), (13,16). The `/ert/*` units hold responsory MODsuits (`voidcrew/machinery/suit_storage_unit.dm`). Also: full fire closet (17,16) port maint, O₂ tank dispenser (15,18), medkit + surgery duffelbag (15,14), stasis bed (15,13).

**Defenses:** No turrets/mounted weapons. Personnel-scale only: armory racks (3× bulletproof + 3× riot armor, 3× riot shields, 6× SWAT helmets/sechailers at (10,13)–(10,14)), 3× secure closets (8,14)–(8,16), `/obj/machinery/vending/security/marine/solgov` (8,13) (cuffs, flashes, seclites, combat hypospray — `voidcrew/modules/vending/security.dm:33`), captain's mateba + 2× .357 boxes in the captain's closet (20,12).

**Flagged gaps:** no kitchen/food beyond the brig sustenance vendor (11,3) and 14 prison tofu (9,5); no dorms (the single cryopod is it); medical = a 2-tile white nook in cargo. All acceptable for a 6-crew patrol boat, but modules could address them.

## 3. Layout structure

Ship faces **east** (bow windows x=21–22, engines aft at x=2); port = north, starboard = south (confirmed by the port/starboard maintenance area names matching their positions).

| Room | Area path | Bounds (x, y) | Tiles | Function |
|---|---|---|---|---|
| Aft Maintenance (engine bay) | `.../bead/maintenance/aft` | 1–6, 4–16 | ~40 | Engines, SMES bank, fuel system, exhaust |
| Central Hallway | `.../bead/hallway` | 7–15, 9–11 | 27 | Spine; utility trench mid-row |
| Armory | `.../bead/armory` | 8–11, 12–17 | 15 | Sec gear + **cryopod nook** (11,16–17) |
| Brig | `.../bead/brig` | 8–11, 3–7 | 17 | Processing + 3-tile cell (8–10,4) |
| Cargo Bay | `.../bead/cargo` | 12–15, 12–19 | 25 | Cargo, mining kit, med nook, blast mouth |
| Engineering | `.../bead/engineering` | 13–15, 1–8 | 17 | Generators, airlock/dock column |
| Bridge | `.../bead/bridge` | 16–22, 7–14 | 37 | Helm, captain's strip, bow windows |
| Port Maintenance | `.../bead/maintenance/port` | 16–19, 14–17 | 5 | Cargo↔bridge crawl link |
| Starboard Maintenance | `.../bead/maintenance/starboard` | 16–19, 3–6 | 5 | Engineering↔bridge crawl link |

(Per-room tile counts from my grid expansion; the stats file's 189 floor tiles is within ~1 of my 188 total — a boundary-tile counting difference, not a content one.)

**Topology:** a 3-tile-wide east–west hallway spine (y9–11) with every room hung off it. Mirror symmetry about the spine: armory (N) vs brig (S) at the west end, cargo (N) vs engineering (S) amidships-east, port maint (N) vs starboard maint (S) flanking the bridge. Doors off the spine: armory (9,12), brig (9,8), cargo (14,12, mining airlock), engineering (14,8, engi glass), bridge (16,10, command glass), and the lone engine-bay hatch (6,10). The two 5-tile maints link the bridge to cargo (hatch (16,15)) and engineering (hatch (16,5)) respectively, with second hatches into the bridge at (18,14)/(18,6) — the captain can slip fore without crossing the hallway.

**Adjacency choices:** security cluster (armory+brig) is deliberately placed at the far end from the bridge — prisoners and guns stay aft of the spine; the cryopod sits in the armory nook, so every latejoiner wakes up among the weapon racks. The engine bay is a sealed industrial box whose only entrance is one maintenance hatch. The brig cell (y4 row) is separated from processing by a windoor/window wall (brigdoors (8,5) and (10,5), bed+plasma-glass window tile (9,5)) — the prisoner bed is embedded in the cell's glass front wall, on display.

## 4. Visual language & vibe

### (a) Inventory

- **Floor palette by zone:** bridge — `/turf/open/floor/iron/diagonal` with `tile/dark_blue/diagonal_edge` + `tile/dark|neutral/diagonal_centre` decals forming a large diamond motif, captain's strip (x20) in `iron/dark`; hallway — plain `iron` with a center "service trench" row (y10) alternating `catwalk_floor/iron` and `iron/textured_large`, red/dark_red/yellow tile decals marking room thresholds; armory — `iron/dark` with red `trimline` arrows and `bot_red` rack marks; brig — `iron` processing, `iron/dark` cell, `loading_area/red` decals, dust; cargo — `iron/textured` with brown/yellow tile decals, a white-floored med nook (14,13)–(15,14), catwalk strip (14,16–18); engine bay/maints — bare `plating` (airless at the x=1 exhaust strip), zero decals.
- **Walls/windows:** titanium and titanium/nodiagonal throughout; bow is a 7-tile arc of full-tile reinforced shuttle windows (`window/reinforced/shuttle` spawners, (21,8),(21,12),(22,8–12)); heaters and the SMES bank sit behind reinforced plasma-glass/r-window spawners; department airlocks color-coded (security red, command glass, engineering glass, mining brown, maint hatches).
- **Decals:** heavy — 6.51/10 tiles; the most-stacked decal tile is the cargo blast-door row (4 stripe decals each).
- **Lighting:** extremely sparse — **7 tubes total** (0.37/10 tiles): armory rack (10,14), brig (10,7), hallway center (11,11), cargo autolathe (15,16), engineering (13,5), two bridge table lamps (17,12), (17,8). Whole rooms (cell, maints, engine bay, cargo corners) have no fixture at all.
- **Clutter/greebles:** 4.76 clutter items/10 tiles, 2.85 objects/floor-tile overall, only 0.32 pixel-nudged atoms/10 (toolboxes (15,6), medkit (15,14), intern hat + named lizard plushie "Supers-The-Ball" under a cobweb in port maint (18,15), soap on an engine-bay rack (6,13)).

### (b) The read

This is a **dim, martial, corporate gunboat**. Every design choice serves "NT security detail on a budget."

- **Engine bay:** raw industrial. Unlit plating, visible cable and orange fuel pipe, machinery in disciplined rows (engines → SMES behind glass → terminals → pumps), grilles and a passive vent open to hard vacuum on the x=1 strip. It reads as a place you enter with a flashlight and a hard suit — the deliberate dark sells it.
- **Hallway:** working thoroughfare. The catwalk/textured center strip is a visual "utility trench" carrying cable + both pipe layers; red threshold decals at security doors, yellow at cargo, department signs ((13,11) cargo, (13,9) engineering), an NT flag by the bridge door (15,9). Utilitarian but legible.
- **Armory:** paramilitary armory-chic — dark floors, red trimline arrows that literally point you to the cryopod, gear fanned on racks in threes. The mood is "ready room."
- **Brig:** deliberately unpleasant. Dust in the cell, a sustenance vendor, a rack of 8 orange jumpsuits (11,7), 14 slabs of prison tofu stacked on the glass-fronted bed (9,5). Oppressive by clutter, not by architecture.
- **Bridge:** the payoff room. Dark-blue diamond floor, three consoles in a stepped arc facing the full-height bow windows, the captain's comfy chair centered behind the helm, captain's closet with a mateba and a commander MODsuit flanking the strip. Corporate-officer polish against the rest of the ship's grime.
- **Cargo:** the only "civilian" space, and it's still mostly mining gear (ORM (12,12), ore silo (12,14), pickaxes/scanners (13,17), autolathe (15,16)). The blast-door mouth with its striped threshold and tiny fans reads as the ship's jaw.

**Camera moments:** (1) Seated in the captain's chair at (20,10): helm trio ahead, diamond floor, starfield through the 7-window bow arc. (2) Standing in the cargo mouth when the blast doors cycle: striped deck, fans humming, hard vacuum one tile away. (3) The engine bay's west wall — purple SMES and brass heaters behind glass, black space visible through the exhaust grilles.

**Rules for a native-feeling module:**
1. **Stay dark.** No bright floor turfs, no full-room lighting. One tube (or none) per work area; use decals, not lights, to zone floors. Match the 0.37 lights/10 baseline.
2. **Speak the decal language:** `iron/dark` + dark_blue diagonal motifs = command; red trimline/`bot_red`/loading_area = security; brown/yellow tile decals on textured iron = cargo/industry; bare plating + zero decals = maintenance. A module that uses the wrong hue will stick out instantly.
3. **Clutter must be occupational** — racks of identical gear in threes, dust/cobwebs only in maintenance, personal items (plushies, hats) only in hidden corners. No festive, no flora, no cozy wood.

## 5. Modularization assessment

The hull merits conversion: it's a coherent mid-size frigate (22×19, ~188 floor tiles) with cleanly bounded, already area-zoned room blocks and one strong spine. Proposed **4 slots**:

| Slot | Bounds (x, y) | W×H | Default content | Variant ideas |
|---|---|---|---|---|
| `bead_armory` | 8–10, 12–16 (keep cryo nook (11,16–17) permanent) | 3×5 | Armory racks + SolGov vendor | Security office/interrogation; dorms+extra cryopods; evidence/armory-expanded |
| `bead_brig` | 8–11, 3–7 | 4×5 | Brig + cell | Holding+warden office; secure medbay/violent-psych ward; evidence storage; bounty-hunter pen |
| `bead_cargo` | 12–15, 12–19 | 4×8 | Cargo + mining kit + med nook | Refinery (keep ORM/silo); hydroponics/galley (fixes the no-food gap); trade shop; real medbay (upgrade the white nook) |
| `bead_engineering` | 13–15, 4–8 | 3×5 | PACMANs + SMES + fuel | TEG/atmos power room; workshop (autolathe moves here); propulsion lab |

**Must stay permanent hull:**
- **Bridge** (x16–22): helm, consoles, captain's gear, the bow window arc — the ship's face.
- **Engine bay** (x1–6): the entire thrust/fuel/SMES identity of the ship; also the only place the x=1 exhaust strip makes sense.
- **Hallway spine** (y9–11): every slot hangs off it; its mid-row utility trench is the distro/cable backbone.
- **Airlock/dock column** (14,1)–(14,3): the sole personnel airlock and the docking port.
- **Cryo nook** (11,16–17): the *only* cryopod — if the armory becomes a slot, either the nook stays carved out of the slot bounds, or every armory-slot module must be required to place a cryopod (fragile; keep it permanent).
- Both 5-tile maintenance links: too small to slot, and they're the bridge's back doors.

**Slot caveats:** the cargo slot's north edge (y19) is exterior hull — every variant must reproduce the 3-wide poddoor+fans row or substitute a solid titanium wall, or the ship depressurizes. The engineering slot must never contain the ship's only SMES *and* block the (14,1) airlock column; keep slot bounds at y≥4 as proposed. The armory slot's default must keep the 3×3 security-gear parity with the 3-officer job manifest.

## 6. Patterns worth copying / anti-patterns

**Copy:**

- **One APC per area, including maintenance** — 9 APCs for 9 areas; nothing dark, nothing shared. Module authors should inherit this discipline.
- **`heater/tank` engines as zero-pipe defaults** — the `/tank` heater subtype boots with a full plasma tank and `use_tank = TRUE` (`shuttle_heater.dm:246-254`), so thrusters work out of the box and pipes become an optional refill upgrade. Ideal for small hulls and for module defaults.
- **Combined dock/airlock** — docking port stacked on the external airlock (14,1) makes one tile serve as EVA hatch and station umbilical; the 3-tile cyclelinked chamber with `dp_vent_pump` is the compact correct way to do it.
- **Visual utility trench** — the hallway's center row uses catwalk/textured flooring to show where cable + both pipe layers run. Players can read the infrastructure off the floor.
- **Wall-penetrating waste exhaust** — scrubber manifolds placed *on wall tiles* (3,10), (2,10) carry waste through the hull to a single passive vent (1,10). Cheap, compact, works.
- **Spawn machinery self-registers** — cryopod at (11,17) + `pick(spawn_points)` join logic means mappers never place spawn landmarks; a module with a cryopod automatically extends spawn capacity.
- **Cargo mouth kit** — striped decals + `poddoor` id group + `fans/tiny` + one labeled button (15,18): a reusable 4-part pattern for any space-facing cargo slot.

**Avoid / fix:**

- **Spawn inside a secure room** — the ship's only cryopod is in the armory (11,17); all 6 crew, including the captain and engineers, wake up inside a security-locked room. Spawn points belong in neutral territory (or give the module system a "must place spawn outside restricted areas" lint rule).
- **Single 1-wide entrance to the power plant** — the entire SMES bank, RTG, and fuel system sit behind one maintenance hatch (6,10). One blocked doorway and the ship can't be repaired.
- **Power generation split across the map** — generators (13,5)/(15,4) sit in SE Engineering while the SMES bank and engines are at the far west (x2–4), joined only by a cable threaded through the hallway hatch. Works, but unintuitive to service; a modular conversion should co-locate generation and storage.
- **Broken-by-orientation fuel loop (verify in-game)** — the north plasma tank (6,15) has no `dir` (defaults north, node faces into wall tile (6,16)) and its pump (6,14) also pumps north, i.e. *into* the tank tile; the south loop is correct (tank (6,5) dir=1 → pump (6,6) dir=1 → orange line → pump (4,8) → heater (3,8)). The north plasma thruster therefore likely has no pipe-fed fuel path — masked in practice because `heater/tank` defaults to its internal tank. A classic "looks connected, isn't" mapping defect that a directional lint could catch.
- **Overscaled brig content for the manifest** — 8 prisoner jumpsuits, 6 prisoner IDs, 6 orange sneakers, 14 tofu (11,7), (9,5) and a 3-cell-grade brig for a 6-person crew. Flavor is fine, but it ate budget that a galley or second cryopod needed more.
- **Heavy ERT loot on a 1-part ship** — 5 responsory-MODsuit SSUs (commander, 2× security, 2× engineer) plus a mateba. Balance flag for the program: cheap hulls shouldn't stock ERT-tier suits by default; consider moving them into a paid armory module variant.
- **Legacy name leaks** — the fax at (17,13) is still "Box Ship Fax Machine" / `fax_name = "Box Fax"`, copied from another hull. The modular program should lint display names for foreign ship names.
- **Lint verification notes** — the provided lint's "unreachable pockets" at (2,7)/(2,11)/(3,x)/(4,7) and "door (6,10)/(13,19)/(14,1) blocked" are confirmed false positives: engine/SMES rows and the SMES-window stack are legitimately dense; terminals (`code/modules/power/terminal.dm`, no density override → non-dense) and atmos pipe components are walkable, so the engine bay is one contiguous room through (6,10); (13,19) is the poddoor+fan stack and (14,1) carries the docking port; (21,8) "machine with no adjacent tile" is a window spawner. Trust the heuristics only after density checking against the type tree, exactly as the brief warned.


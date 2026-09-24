# Voidcrew ships — router into the ship-studies corpus

Building or editing a voidcrew ship (player hull, hull module, NPC/pirate vessel)?
A dedicated design-study corpus lives OUTSIDE this skill, in the kit's docs vault:

`$env:VOIDCREW_KIT\vault\ship-studies\` — per-hull studies plus synthesis docs
(produced 2026-07-22 for the shuttle-overhaul program; start at its `index.md`).
If `VOIDCREW_KIT` is empty, the kit path is near the top of the checkout's
`AGENTS.md`.

Use it exactly like the station studies in this directory: synthesis docs always,
per-hull studies as exemplars for whatever you're building. Vault docs may lag the
code — verify any specific claim (typepath, coordinate) against the live repo.

## Route by workflow stage (numbers = SKILL.md steps)

| Stage | Read in `ship-studies\` |
|---|---|
| 1. Concept brief | `tone-kit.md` — 10 fleet visual registers (tramp-freighter grime, corporate sterile, dark luxury, raider murk, ...) with exact floor/wall/light/clutter stacks, exemplar hulls, and a "camera" shot per register. Pick ONE register (or a deliberate two-register split) the way you'd pick from `theming-palettes.md` — the two docs share terminology. Then open `index.md` and pick 2-3 comparable hulls by size/role from its class tables. |
| 1-2. Systems plan | `anatomy-checklist.md` — the REQUIRED-parts standard. M1-M9 MUST list (docking port, cryopods, helm, thrust, power, APC-per-area, atmos, pressure boundary, egress), SHOULD list, module rules ("the bare hull must fly"), and size-tier norms (floors→crew→cryo→engines). Treat it as lint: a ship failing a MUST is broken, not unfinished. It also carries the code-verified mechanics (cryopod spawn registration, plasma-engine+adjacent-heater latching, ion-on-cable, `requires_power` areas) — design around these, don't rediscover them. |
| 3. Typepath validation | Per-hull studies' systems inventories list verified object paths with coordinates — copy stacks from a comparable hull's study or its .dmm rather than guessing. |
| 6. Density + exemplars | `systems-matrix.md` — exact per-hull object counts computed from every dmm (the ship-flavored `density-rubric.md`). Compare your counts per size tier. For visual comparison, render a comparable hull (`dmm_tools.py minimap _maps\voidcrew\ships\ship_<suffix>.dmm`) and set it beside your own render, same as the `exemplars/` PNGs. |
| 7-8. Iterate/verify | The per-hull study of your closest comparable: layout structure, patterns/anti-patterns sections, and the D1-D13 defect register in `anatomy-checklist.md` — don't reproduce a catalogued defect. |

`meta.md` is the canonical deep study (coordinate-verified); it plus `goon.md`
(small) and `osprey.md` (huge) bracket the size range.

## Ship registration (repo facts, verified 2026-07-22)

The .dmm alone does nothing — same as ruins. A ship is:

- **Map**: `_maps/voidcrew/ships/ship_<suffix>.dmm`.
- **Code**: one file at `voidcrew/mapping/shuttles/<name>.dm` containing
  `/datum/map_template/shuttle/voidcrew/<name>` (`name`, `suffix` = the dmm filename
  part, `short_name`, `part_requirements`, `job_slots`), exactly one
  `/obj/docking_port/mobile/voidcrew/<name>` (`area_type`, `port_direction` matching
  the hull face, `preferred_direction`), and the ship's `/area/shuttle/voidcrew/<name>/...`
  tree. Example: `voidcrew/mapping/shuttles/boyardee.dm`.
- **Include**: new `.dm` files must be hand-added to `tgstation.dme` or CLI builds break.
- Every job slot in `job_slots` needs its facility on the hull (anatomy SHOULD list),
  and cryopods sized to the slot count (M2) — pods ARE the spawn points.
- **Previews**: after any hull or module edit, regenerate the purchase-screen
  previews (`python tools/ship_previews/generate_ship_previews.py`) and commit them
  with the map.

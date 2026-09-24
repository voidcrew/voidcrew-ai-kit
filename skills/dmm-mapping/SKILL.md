---
name: dmm-mapping
description: Generate, edit, and visually verify SS13 .dmm map files (TGM format) in any tg-derived codebase (tgstation, voidcrew, etc). Use whenever creating or modifying a map, map template, safehouse, shuttle, ruin, or planet stub.
---

# DMM map generation and verification

Works in any tg-derived repo (needs `tools/mapmerge2/` in the repo, which they all
ship). Run every command from the game checkout's root.

**Paths.** This skill ships in the Voidcrew AI kit. The installer sets the
`VOIDCREW_KIT` environment variable to the kit folder, and the kit path is also
written near the top of the checkout's `AGENTS.md`. Commands below use PowerShell
syntax (`$env:VOIDCREW_KIT`); in Git Bash write `"$VOIDCREW_KIT/..."` instead. If the
variable is empty, the terminal was opened before the installer ran: restart it, or
use the path from `AGENTS.md`.

**Python.** 3.11 or newer, with `pip install bidict pillow`.

**SpacemanDMM tools** (`dmm-tools.exe` renders maps, `dreamchecker.exe` type-checks
DM). Always call them through the helper, which finds the binaries:

```
python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\dmm_tools.py" --which
```

It looks at `DMM_TOOLS` (path to `dmm-tools.exe` or its folder), then
`<kit>\tools\bin\` (the installer downloads the tools there), then
`~\code\tg-tools\bin\`, then `PATH`. If `--which` finds nothing, see "Tool setup" at
the bottom.

## Workflow (always follow this loop)

1. **Write a concept brief before any grid.** 5-10 lines, on the page:
   *theme* (pick/riff a register from `references/theming-palettes.md`), *story*
   (who lived here, what happened, what remains — every ruin answers all three),
   *2-3 signature set-pieces* (the rooms someone will screenshot), *palette* (floor/
   wall/light-color/clutter family, all agreeing), and a *bubble diagram* of rooms +
   connections (entrance → public → private gradient; loot deepest, with its
   guardian). For any themed build also skim the 12-technique theming checklist in
   `references/study-meta-service-rooms.md`. **Building a voidcrew ship?** Route
   through `references/study-ships.md` FIRST — it maps the ship-studies corpus in the
   kit vault (`$env:VOIDCREW_KIT\vault\ship-studies\`: fleet tone registers, the M1-M9
   anatomy checklist, per-hull exemplars) onto these workflow steps. The grid
   implements this brief — it should never be where the concept gets invented.
2. **Plan as ASCII first.** Sketch the map as a character grid before touching TGM.
   Decide dimensions, walls, door positions, functional tiles. For decoration ideas and
   verified clutter/spawner/decal paths, read `references/decoration-palette.md`
   (verified against the voidcrew codebase — re-grep paths in other repos). Mark the
   two travel-axis tiles of every door as keep-clear in the plan grid *now* — see
   the "Never block a door" rule under Conventions — and make sure no room is
   reachable only by climbing furniture. Mark the intended facing or axis of every
   directional object and encode it in the legend; never let BYOND's inherited
   `SOUTH` default make that decision.
3. **Validate every typepath.** Before using any `/obj`, `/turf`, or `/area` path, Grep the
   codebase for its definition (e.g. `Grep: ^/obj/structure/chair/wood` in `*.dm`). Never
   guess a path — they drift between forks. Prefer copying object stacks from existing
   maps in `_maps/` that do the same job. For every placed `/obj`, also determine
   whether its selected icon state or behavior is directional. If it is, use an explicit
   `dir` override or a typepath that encodes direction; verify the meaning against its
   definition/DMI or a known-good placement instead of assuming the sprite's axis.
4. **Compile the map with ascii2dmm** (preferred over hand-writing TGM, especially above
   ~10x10 — hand-transposing the column-major grid is the #1 error source). **Plan
   `.toml` files are never committed to the game repo.** Keep them in a folder outside
   the checkout that survives worktree deletion, for example
   `$env:USERPROFILE\voidcrew-map-plans\<name>\`, and compile straight into the repo's
   own `_maps\` for the product. Run from the repo root (the script auto-locates the
   repo's `tools/mapmerge2`):
   ```
   python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\ascii2dmm.py" compile "$env:USERPROFILE\voidcrew-map-plans\<name>\plan.toml" -o _maps\path\to\map.dmm
   ```
   The plan is a TOML file: ASCII grid (first line = top of map, row-major like the
   render) + legend mapping chars to atom stacks, with `[defaults]` for turf/area and
   `{ base = "x", add = [...] }` composition. **Don't re-derive common assemblies**:
   `references/kits/index.md` lists verified paste-ready kits (service counter,
   brig cell, external-airlock chain, dock edge, infrastructure trio, corpse
   vignette, ...) — copy their legend stacks instead of guessing. Full format in the
   script docstring; the kit `.toml` files are working examples.
   To study or edit an existing map, dump it to the same ASCII form:
   ```
   python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\ascii2dmm.py" dump _maps\path\to\map.dmm
   ```
   The plan .toml is a scratch artifact kept outside the repo; the .dmm committed to
   `_maps\` is the product — once a map ships, further edits go through a map editor
   (e.g. StrongDMM) directly against the .dmm, same as any other tg-station map, unless
   you specifically want to keep iterating through this pipeline. For tiny maps or
   single-tile edits, hand-writing TGM (format below) is fine.
5. **Render and look at it** (from the repo root):
   ```
   python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\dmm_tools.py" minimap _maps\path\to\map.dmm
   ```
   Output lands at `data/minimaps/<name>-<z>.png` (32 px per tile). Read the PNG and
   compare against your plan. Expect `bad icon` warnings for smoothing walls/tables/windows
   — they pick junction sprites at runtime and render as plain blocks; this is harmless.
   For big maps, upscale 2x with PIL (nearest neighbor) before reading.
6. **Audit every directional object after each compile or hand edit.** The checker
   resolves mapped `/obj` type inheritance, reads the selected DMI state, and detects
   visually distinct directional frames. It also treats provable geometry conflicts
   (currently straight chain-link fence axes) as hard errors:
   ```
   python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\check_directions.py" _maps\path\to\map.dmm --strict
   ```
   Use `--strict` for new maps. For a surgical edit to a legacy map, omit it; fix every
   hard error and review warnings for keys or placements you touched without expanding
   into unrelated cleanup. Never satisfy the checker with an arbitrary `dir`: compare
   its coordinates to the plan and inspect the render. Dynamic icon states and
   context-only facing remain a mandatory visual/source review.
7. **Score density before calling it done.** Human maps average ~2-3 objects and ~0.5-1
   decals per floor tile; sparse maps read as generated trash. **Look at the pros
   first**: `references/exemplars/index.md` lists ~21 rendered PNGs of excellent
   human-made rooms (with their .dmm source) — Read the 2-3 closest to what you're
   building, then compare your render against them side by side. Run
   ```
   python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\map_stats.py" stats _maps\path\to\map.dmm
   ```
   (from the repo root) and compare against `references/density-rubric.md`. Then run the
   design linter and the lighting overlay:
   ```
   python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\map_stats.py" lint _maps\path\to\map.dmm
   python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\map_stats.py" lightmap _maps\path\to\map.dmm data\minimaps\<name>-1.png
   ```
   `lint` flood-fills reachability twice — once counting climbable furniture as
   passable (walled-off pockets, doors blocked by furniture) and once counting it as
   the blocker it really is (**climb-only pockets**, see below) — flags bare wall runs
   >4 tiles, and prints per-room density + APC/vent coverage.
   `lightmap` writes `<name>-1-lit.png` — READ it; dark corners and mood are invisible
   in the fullbright render (checks are heuristic: no wall occlusion, self-lit `/lit`
   turfs not modeled — outdoor terrain reading "dark" is fine). For dressing
   patterns to close the gap, start at `references/study-index.md` (universal rules +
   pointers to 13 per-department MetaStation cookbooks — read the index always, the
   per-room docs as needed) and `references/decoration-palette.md`. The same script's
   `bbox`/`crop` subcommands cut department-sized regions out of big human maps for
   study (render a crop with `dmm_tools.py minimap --min x,y,1 --max x,y,1 <map>`).
8. **Iterate** until the render matches the intent, the density holds up, and the
   result delivers the concept brief's set-pieces.
9. **Check invisible content in source.** Landmarks, spawners, and effects render as
   nothing or as rainbow markers — verify those by re-reading the TGM (or the dump),
   not the PNG. Known renderer quirk: `/obj/item/kirbyplants/random` logs `error loading
   icon: icons/obj/flora/plants.dmi` and renders invisible (dmm-tools hardcodes the old
   tg icon path); the in-game icons live at `icons/obj/fluff/flora/` and work fine.

`dreamchecker` (run from repo root, uses `SpacemanDMM.toml`) type-checks the whole DM
environment if deeper validation is needed:
`python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\dmm_tools.py" --dreamchecker`.
`tools/maplint` and `tools/mapmerge2` contain tg's map lint/merge tooling.

## Large maps: build in sections (compose)

Single-file plans degrade past ~32x22 or ~85 legend glyphs — the legend is
single-char (~93 usable) and a 31x21 shop already needs ~90, so a big map is
impossible in one legend and error-prone to author as one grid. Split it:
shell + room sections, stitched with the `compose` subcommand. (Verified:
58x38 outpost, 103 tile types, 7 section files, lint-clean first compose.)

1. **Block plan first.** Room rectangles with master coordinates (BYOND
   bottom-left origin), a theme per room, and every boundary door position.
   This lives in the concept brief and never leaves context.
2. **Shell TOML at full footprint.** The shell owns exterior terrain, ALL
   structural walls, boundary doors/windows/shutters, and corridor floors +
   corridor dressing — plus wall-mounted gear on boundary walls (posters,
   signs), since rooms can't reach them. Fill each room pocket with a distinct
   plain-floor placeholder glyph (misplaced sections then show as bare floor).
   Even at 60x40 the shell stays ~20 glyphs because it's mostly repetition.
   Compile and render the shell **alone**; fix the floor plan while it's cheap.
3. **One TOML per room interior**, each with its own private legend budget and
   a header comment noting its paste offset and the shell's door columns. Room
   rects exclude boundary walls; section-internal partitions and their doors
   belong to the section. Keep sections ≤ ~30x20.
4. **Compose manifest** — `[base]` (the shell plan) plus `[[sections]]` with
   `at = [x, y]` SW corners (format in the ascii2dmm docstring):
   ```
   python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\ascii2dmm.py" compose manifest.toml -o out.dmm --layout
   ```
   `--layout` prints an ASCII overview of section placement. Sections
   overwriting the base is normal; sections overwriting each other warns;
   out-of-bounds errors. Run the normal gates (render, stats, lint, lightmap)
   on the composed .dmm — a misaligned door surfaces as an unreachable room in
   lint. Route every fix to the owning section file and recompose; never edit
   the composed .dmm directly.

`dump --min x,y --max x,y` crops a region, so big composed maps can still be
dumped for study (full dumps error above 94 tile types per z).

## TGM format

Files start with this exact header (prevents CI reconversion):

```
//MAP CONVERTED BY dmm2tgm.py THIS HEADER COMMENT PREVENTS RECONVERSION, DO NOT REMOVE
```

### Key dictionary

Each key maps to one tile's contents:

```
"a" = (
/obj/effect/decal/cleanable/dirt/dust,
/obj/structure/chair/wood{
	dir = 1
	},
/turf/open/floor/iron,
/area/virtual_domain/safehouse)
```

- One path per line, comma-terminated except the last.
- Order: all movables (objects/mobs) first, then **exactly one `/turf`**, then
  **exactly one `/area`** last. Every tile must have both.
- Var overrides go in a `{ }` block: one `var = value` per line, `;` after each except the
  last, indented with a tab, closing brace on its own tab-indented line followed
  by a comma (match the style shown above / in existing maps exactly).
- Keys are quoted strings, used in alphabetical order `a-z` then `A-Z` (gaps are fine).
  All keys in a file have the same length (1 char supports 52 tile types; converters use
  longer keys for bigger maps).
- Identical tiles share one key. Reuse keys aggressively.

### Grid section

```
(1,1,1) = {"
i
i
g
"}
```

- One block per **column**: `(x, 1, z)`. A 7-wide map has blocks `(1,1,1)` … `(7,1,1)`.
- Each line inside a block is one tile of that column, listed **top of the map first**
  (highest y) down to y=1 at the bottom. BYOND y points north/up.
- All columns must be the same height — maps are rectangular. Pad with a border key
  (walls or space/planet turf), never leave holes.

### Common var values

- `dir`: 1=NORTH, 2=SOUTH, 4=EAST, 8=WEST; diagonals are sums (5=NE, 6=SE, 9=NW, 10=SW).
- `pixel_x` / `pixel_y`: cosmetic sprite nudges (e.g. items on tables).

## Conventions and gotchas

- **Direction is placement data, not a cosmetic afterthought.** `dir` selects a facing
  frame (`1=NORTH`, `2=SOUTH`, `4=EAST`, `8=WEST`); ordinary objects do not rotate
  themselves to match a row. For straight `/obj/structure/fence` segments,
  `EAST`/`WEST` renders east-west and `NORTH`/`SOUTH` renders north-south. Set direction
  explicitly (or use a verified directional subtype), run `check_directions.py`, and
  inspect the render. Corners, wall mounts, chairs, machinery, signs, and doors may use
  `dir` differently, so do not generalize the fence rule.
- **Directional machinery** (lights, intercoms, APCs, vents): use the
  `/directional/north|south|east|west` subtypes and place them on the *floor* tile
  adjacent to the wall they mount on — not on the wall tile. Posters and wall signs DO
  go on the wall tile itself.
- **Two directional conventions** (`MAPPING_DIRECTIONAL_HELPERS` offset sign): wall gear
  (lights, APCs, intercoms, mirrors, defib mounts, wallmed, cameras, signs) hangs ON the
  X wall — `directional/X` needs a closed turf to the X side. **Sinks, showers, and
  toilets are inverted** (negative offset): `directional/X` FACES X and mounts on the
  wall OPPOSITE X. `map_stats.py lint` checks both; run it after every compile and fix
  every mount flag — a reversed sink renders floating mid-tile.
- **Wallmounts need a FULL-TILE wall face.** Diagonal-capable wall types
  (`SMOOTH_DIAGONAL_CORNERS`: plain titanium, plastitanium, abductor, survival-pod)
  draw a 45° cut whenever they smooth into a corner, and any button/APC/alarm/light
  on that face is left floating in space. Mount only on `/nodiagonal` variants or
  never-diagonal types; when re-theming a hull, repaint walls 1:1 by smoothing class
  (plain stays plain only on exterior corners nothing mounts on). `lint` flags
  directional mounts on diagonal-capable walls — but it cannot see pixel-offset
  mounts like `/obj/machinery/button`, so keep those on nodiagonal walls by
  construction.
- **Never map a visible pipe under a wall.** Only `/hidden` pipe variants may pass
  under closed turfs; a visible pipe inside a wall renders as plumbing punching
  through plating, and the wall usually deserves to be opened up instead. `lint`
  flags it.
- **Dense storage sits side-by-side along a wall, never stacked north/south.** The
  3/4 perspective draws the rear closet/crate half-hidden behind the front one, so a
  vertical pair reads as one confused pile. `lint` notes N/S-adjacent storage pairs.
- **Context for mounts**: place equipment next to what uses it — defib mounts beside
  beds/optables/stasis, light switches beside doors, cryoxadone beakers beside cryo
  cells. A correctly-walled mount in a context-free spot is still wrong.
- **Every interactable needs a free orthogonal floor tile.** Dense machines and
  item-holding furniture (crates, lockers, smartfridges, tank holders, tables with
  loot) must have at least one open cardinal neighbor — climbing over furniture is not
  access. Corners boxed by two dense neighbors are for plants and floor lights only.
  Watch the alternating hard-soft-hard pattern along a wall row: it silently boxes the
  middle tile. `lint` flags furniture-locked tiles and approach-less machines; treat
  those as errors, not notes.
- **Never block a door with a dense object — and blocking is transitive.** Both
  tiles a door opens onto (its travel axis) must be free of dense movables —
  tables, racks, closets/crates, vendors, smartfridges, canisters,
  thermomachines, consoles. But clear door-adjacent tiles are NOT sufficient: a
  dense object one tile deeper can still seal every path from the door into the
  room (shipped example: the delta cryo module's medkit table sat one tile
  behind two clear door tiles and dead-ended both of medbay's side doors into a
  3-tile closet). The real invariant is connectivity: **each room's floor must
  be ONE walkable component** — flood-fill with dense AND climbable movables as
  walls, doors as floor, and treat any 2+-tile pocket that splits off as an
  error. Four traps inside this rule:
  - **Density is a code fact, not a look.** Beds, chairs, sleepers, IV drips, and
    binary/trinary atmos components (pumps, filters, mixers) are `density = FALSE`
    and legal near doors; thermomachines, cryo cells, and canisters are dense.
    When unsure, grep the type's `density` — don't judge by sprite bulk.
  - **A poddoor sharing its tile with a window spawner/grille is a lockdown
    shutter over glass, not a passage.** Furniture and consoles lined up behind
    those (bridge canopy, viewport shutters) are intentional — don't "fix" them,
    and don't count them as doors when checking clearance.
  - **Ship modules can't see their own doors.** Modular-hull fragments
    (`_maps/voidcrew/ship_modules/`) hold only furniture; every door lives in the
    hull, so fragment lint alone will never catch a table dropped on a door tile
    or a crate that splits a hull room. Audit the assembled ship with
    `python "$env:VOIDCREW_KIT\skills\dmm-mapping\scripts\modular_audit.py" [family]`
    from the repo root: it pastes each module onto its hull slot the way the
    loader does and runs the door-access and room-split checks.
  - **A themed hull generated by a script must be fixed in the script.** Some
    hull variants are derived from a base hull by a retheme script (delta's
    `ship_delta_b`/`_c` come from `ship_delta_a`; see
    `$env:VOIDCREW_KIT\vault\ship-studies\delta-conversion.md`). That script is
    not in the game repo, so a hand edit to a generated hull is lost the next time
    it runs. Edit the base hull, or ask the maintainer before touching a variant.
  A table/rack/crate parked one tile off a wall seals the strip behind it: the tiles
  are still "reachable" in the sense that you can climb the table, so the ordinary
  reachability fill stays quiet, but nobody ever goes there and every wall mount in
  the strip (shower, sink, defib mount, APC, light switch) is dead. Two or three such
  pieces in a row make it a certainty. `lint` reports these as **climb-only pocket**,
  naming the barrier tiles and the gear stranded behind them. Fix by pushing the
  furniture flush, or by opening one tile of the run so the strip connects — the
  latter is usually right next to an operating table or any other object people work
  from both sides of. A shop counter with the vendor behind it trips this check too:
  that one is intentional, so read the finding before acting on it.
- **Windows**: use `/obj/effect/spawner/structure/window[/<variant>]` on top of a floor
  turf — the spawner builds grille + window panes at init (its `spawn_list` includes
  `/obj/structure/grille`; see `code/game/objects/effects/spawners/structure.dm`), so
  no manual grille needed.
- **Airlocks exposed to planetary weather/space**: add `/obj/structure/fans/tiny` on the
  airlock tile to block atmos flow when open. Not needed if interior and exterior use
  the same `initial_gas_mix` (e.g. breathable-planet ruins).
- **Smoothing structures** (walls, tables, windows) need no `dir`; they connect to
  neighbors automatically.
- **Sofas/couches are multi-tile builds — never map a lone end piece as a chair.**
  A run is end / (middles) / end, all same `dir`. Ends are named from the SOFA'S OWN
  perspective facing `dir` (verified vs MetaStation): dir=S left@max-x; dir=N
  left@min-x; dir=E left@max-y (right@min-y); dir=W left@min-y. Family quirk: plain
  `/obj/structure/chair/sofa` base is an ERROR icon (use `/middle`), but `/corp`,
  `/bench`, `/bamboo` bare types ARE the middle piece (no `/middle` subtype exists;
  `/bench` and tram also have a single-tile `/solo`). For a one-tile seat use
  `/obj/structure/chair/comfy`. Back-to-back booths (opposite-dir pairs) are fine.
  Validate with `scripts/sofa_scan.py lint <files...>` (same scripts dir as
  ascii2dmm) — it encodes all of the above; upstream station maps lint clean.
- **Areas**: a map template usually uses one area (or a small set); pick an existing
  `/area` subtype appropriate to the context. Mixed `initial_gas_mix` between adjacent
  turfs triggers the round-start "atmos differences" warning. Lights need power: use a
  `requires_power = FALSE` area like `/area/ruin/powered` or map in an APC.
- **No backslash DM macros in plan var overrides**: `{name = "\improper Foo"}` in an
  ascii2dmm TOML loses the backslash on compile (ships as literal "improper Foo").
  Rely on the type's default name, or rename without the macro.
- **Verify gas-mix strings exist.** `initial_gas_mix = "some_id"` must match a
  `/datum/atmosphere` id in *this* codebase — ports from other forks carry dead ids
  (e.g. voidcrew's wasteland ruins reference Shiptest's "ws_atmos", which doesn't exist
  there; those tiles get no atmosphere).
- **Ruins are registered datums**: the .dmm alone does nothing. Add a
  `/datum/map_template/ruin/<type>/<name>` with `id`, `name`, `description`, `suffix`
  (the .dmm filename); the parent datum's `prefix` decides which `_maps/` dir the file
  must live in.

### Voidcrew-repo specifics

- Voidcrew ruins register in `voidcrew/datums/ruins/*.dm`; voidcrew-specific ruin maps
  live in `_maps/voidcrew/RandomRuins/<Type>Ruins/`; lavaland ruins use tg's
  `_maps/RandomRuins/LavaRuins/`.
- **Ships**: hull dmms at `_maps/voidcrew/ships/ship_<suffix>.dmm`, registered in
  `voidcrew/mapping/shuttles/<name>.dm` (template datum + docking port + area tree;
  new .dm files must be added to `tgstation.dme`). Before building one, read
  `references/study-ships.md` — the router into the per-hull design-study corpus
  (tone-kit registers, anatomy checklist, systems matrix) at
  `$env:VOIDCREW_KIT\vault\ship-studies\`. Modular hulls also follow
  `voidcrew/modules/ship_upgrades/MAPPER_GUIDE.md`.
- **Ship previews**: the purchase screen shows pre-rendered PNGs. After editing a hull
  or module, regenerate them with `python tools/ship_previews/generate_ship_previews.py`
  (about 13 minutes) and commit the changed PNGs and `manifest.json` with the map.
- Planet stubs: `_maps/map_files/voidcrew/{lava,ice,jungle,beach,wasteland}.dmm`
  (repo-root `_maps\`, not `voidcrew\_maps\` — terrain comes from biome mapgen at
  roundstart).
- Wasteland outdoor turfs (`/turf/open/misc/dust/lit`, `.../wasteland/lit`) use
  `OPENTURF_DEFAULT_ATMOS` — interiors need no gas override. Outside-the-building tiles
  use `/area/overmap_encounter/planetoid/wasteland`.
- Small examples to copy structure from: `_maps/safehouses/ice.dmm` (tiny), the
  `ruin-*` exemplars in `references/exemplars/`, and the maps in
  `_maps/voidcrew/RandomRuins/WastelandRuins/`.

## Tool setup

The SpacemanDMM binaries are not kept in the game repo. The kit installer
(`install.ps1`) downloads `dmm-tools.exe` and `dreamchecker.exe` into
`<kit>\tools\bin\`, using the `SPACEMAN_DMM_VERSION` from the game checkout's
`dependencies.sh` and checking them against the release's `.sha256` file. Re-running
the installer fixes a missing or outdated copy.

To do it by hand (offline install, or the installer could not reach GitHub):

1. Read `SPACEMAN_DMM_VERSION` from the game checkout's `dependencies.sh`
   (e.g. `suite-1.10`).
2. Download `dmm-tools.exe` and `dreamchecker.exe` from
   `https://github.com/SpaceManiac/SpacemanDMM/releases/tag/<version>` into
   `<kit>\tools\bin\` (`curl.exe -L -o` works where Invoke-WebRequest fails on TLS).
3. Check them against the release's `<version>.sha256` asset before first run.
4. Or keep them anywhere and point `DMM_TOOLS` at `dmm-tools.exe`.

If your agent asks permission for every render, allow the
`python ...\dmm_tools.py minimap` command pattern in its settings.

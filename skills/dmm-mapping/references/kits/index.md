# Prefab kits — verified, compilable TOML fragments

Each `.toml` here is a standalone-compilable ascii2dmm plan demonstrating one
canonical "kit" that human maps are built from (per the study docs). **Use them by
pasting the legend entries into your own plan** (rename chars to avoid collisions,
change `id =` strings so duplicated kits don't share door/button ids) and embedding
the grid pattern into your layout. Every typepath is verified against the voidcrew
codebase (2026-07); re-check paths when porting to another fork.

To preview one (from the game checkout's root, scripts in `../../scripts/`):
`python ascii2dmm.py compile <kit>.toml -o data\kit.dmm`, then
`python dmm_tools.py minimap data\kit.dmm`.

- `infrastructure.toml` — the station trio (cable + supply/scrubbers manifolds),
  vent + scrubber, APC-on-cable, door stack with firedoor + access helper. Station
  and crewed-ship maps only; ruins/shuttles skip all of it.
- `service-counter.toml` — one-tile counter grammar: reinforced table + preopen
  shutter + desk bell + windoor line, queue decals public-side, button staff-side.
- `brig-cell.toml` — id-linked cell: brigdoor windoor on the hall trimline, cell
  timer + flasher outside, camera, bolted bed. Bump the `kit_cell_1` ids per cell.
- `dorm-cabin.toml` — 3x2 cabin with the variety knobs called out (floor material,
  dresser vs desk, poster rotation).
- `bathroom.toml` — wet block: freezer floor register, stall windoor, shower siding.
- `cockpit.toml` — console arc facing a window spawner row, operator chairs,
  captain focus tile. Swap console types for the ship's role.
- `external-airlock.toml` — the full skin-penetration chain: paired external
  airlocks + cyclelink helpers + fans/tiny + caution plating + survival rack.
- `dock-edge.toml` — conveyor line through a poddoor: stripes hugging the belt,
  plasticflaps at the interior boundary, switch + stand-clear on the walkway.
- `corpse-scene.toml` — the five-part ruin vignette: corpse, trail, spent weapon,
  fluff paper ON the body, culprit. Reskin paths to your theme.
- `ship-modular-slot.toml` — the phase-4 modular-ship contract (from the kilo
  conversion): hull slot marker on bare plating, module connector+APC corner,
  boundary stub door (cable+supply L4+scrub L2 across the door tile), under-wall
  umbilical, cryopod+console stack, namespaced shuttered window. The header
  comment carries the full hull↔module rules (enclosed vs open pockets, unary
  dirs, never sever a hull trunk).

When you find yourself building the same 4+ tile arrangement in a second map, add
it here: author the minimal standalone TOML, compile + render + eyeball it, verify
paths, then list it above.

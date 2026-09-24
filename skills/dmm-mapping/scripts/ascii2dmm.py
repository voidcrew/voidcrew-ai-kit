#!/usr/bin/env python3
"""
ascii2dmm - compile an ASCII-art map plan (TOML) into a TGM-format .dmm,
and dump existing .dmm files back to a readable ASCII view.

Built on tools/mapmerge2/dmm.py (the canonical tg map parser/writer), so the
output is byte-compatible with what dmm2tgm.py / mapmerge produce.

Usage:
    python ascii2dmm.py compile plan.toml [-o out.dmm]
    python ascii2dmm.py compose manifest.toml [-o out.dmm] [--layout]
    python ascii2dmm.py dump map.dmm [-o out.txt] [--min x,y --max x,y]

Plan format (TOML):

    name = "my_ruin"                       # optional; seeds key generation

    [defaults]                             # optional
    turf = "/turf/open/floor/plating"      # appended to entries lacking a /turf
    area = "/area/ruin/powered"            # appended to entries lacking an /area

    [grid]
    map = '''
    .....
    .wTw.
    .....
    '''

    [legend]
    # Full stack: movables in draw order, then optionally /turf and /area
    # (defaults fill in whichever of turf/area are missing).
    "." = ["/turf/open/misc/dust/lit", "/area/overmap_encounter/planetoid/wasteland"]
    "w" = ["/turf/closed/wall/mineral/wood"]
    # Var edits use DM syntax inline:
    "T" = ["/obj/structure/table/wood", "/obj/item/flashlight/lantern{pixel_y = 4}"]
    # Composition: start from another entry's stack, add movables, optionally
    # override turf/area:
    "t" = { base = "T", add = ["/obj/effect/decal/cleanable/dirt"], turf = "/turf/open/floor/wood" }

The first grid line is the TOP of the map (matches how the map looks in-game).

Compose manifest (TOML) — stitch section maps into one .dmm, so large maps can
be authored as small per-room plans (each with its own private legend):

    name = "big_outpost"                 # optional; seeds key generation

    [base]                               # full-footprint canvas; one of:
    plan = "shell.toml"                  #   a plan TOML (compiled in-memory),
    # dmm = "shell.dmm"                  #   an existing .dmm,
    # size = [60, 40]                    #   or a blank canvas filled with one
    # fill = ["/turf/open/misc/dust/lit", "/area/overmap_encounter/planetoid/wasteland"]

    [[sections]]                         # pasted in order, last wins
    plan = "medbay.toml"                 # or dmm = "prefab.dmm"
    at = [4, 22]                         # BYOND coords (1-based, y up from the
                                         # bottom) of the section's SW corner
    # name = "medbay"                    # optional label for reports

Section paths are relative to the manifest file. Pasting over the base is
normal (shell-first workflow); a section overwriting an earlier section prints
a warning. --layout prints an ASCII overview of which section claimed each
tile. Run map_stats.py lint on the composed map to catch seam mistakes
(misaligned doors show up as unreachable rooms).
"""

import argparse
import random
import sys
import tomllib
from pathlib import Path


def _find_mapmerge2():
    """Locate the repo's tools/mapmerge2 (every tg-derived codebase ships it).
    Search: cwd and its parents (run from anywhere inside a repo), then this
    script's own repo (when the script lives in <repo>/tools/ascii2dmm/)."""
    candidates = [Path.cwd(), *Path.cwd().parents, Path(__file__).resolve().parents[1].parent]
    for root in candidates:
        if (root / 'tools' / 'mapmerge2' / 'dmm.py').is_file():
            return root / 'tools'
    raise SystemExit(
        "error: couldn't find tools/mapmerge2/ in the current directory, its parents, "
        "or next to this script — run from inside a tg-derived repo")


sys.path.insert(0, str(_find_mapmerge2()))
from mapmerge2 import dmm as dmmlib


def normalize_atom(atom):
    """Canonicalize an atom string to the exact form mapmerge2's parser
    produces, so var-edit formatting round-trips byte-identically."""
    atom = atom.strip()
    path, vars = dmmlib.parse_map_atom(atom)
    if not path.startswith('/'):
        raise SystemExit(f"error: atom does not look like a typepath: {atom!r}")
    if not vars:
        return path
    body = ';'.join(f"{k} = {v}" for k, v in vars.items())
    return path + '{' + body + '}'


def stack_kind(atom):
    if atom.startswith('/turf'):
        return 'turf'
    if atom.startswith('/area'):
        return 'area'
    return 'movable'


def resolve_legend(legend_raw, defaults):
    """Resolve legend entries (including base/add composition) into final
    atom tuples: movables..., turf, area."""
    resolved = {}

    def resolve(char, seen):
        if char in resolved:
            return resolved[char]
        if char in seen:
            raise SystemExit(f"error: legend cycle involving {char!r}")
        seen = seen | {char}
        try:
            entry = legend_raw[char]
        except KeyError:
            raise SystemExit(f"error: legend references undefined entry {char!r}")

        if isinstance(entry, list):
            atoms = [normalize_atom(a) for a in entry]
            movables = [a for a in atoms if stack_kind(a) == 'movable']
            turfs = [a for a in atoms if stack_kind(a) == 'turf']
            areas = [a for a in atoms if stack_kind(a) == 'area']
        elif isinstance(entry, dict):
            base_movables, base_turfs, base_areas = [], [], []
            if 'base' in entry:
                for atom in resolve(entry['base'], seen):
                    kind = stack_kind(atom)
                    if kind == 'movable':
                        base_movables.append(atom)
                    elif kind == 'turf':
                        base_turfs.append(atom)
                    else:
                        base_areas.append(atom)
            add = [normalize_atom(a) for a in entry.get('add', [])]
            if any(stack_kind(a) != 'movable' for a in add):
                raise SystemExit(
                    f"error: legend {char!r}: 'add' must contain only movables; "
                    f"use 'turf'/'area' keys to override those")
            movables = base_movables + add
            turfs = [normalize_atom(entry['turf'])] if 'turf' in entry else base_turfs
            areas = [normalize_atom(entry['area'])] if 'area' in entry else base_areas
        else:
            raise SystemExit(f"error: legend {char!r} must be an array or a table")

        if not turfs and 'turf' in defaults:
            turfs = [defaults['turf']]
        if not areas and 'area' in defaults:
            areas = [defaults['area']]
        if len(turfs) != 1 or len(areas) != 1:
            raise SystemExit(
                f"error: legend {char!r} resolves to {len(turfs)} turf(s) and "
                f"{len(areas)} area(s); every tile needs exactly one of each "
                f"(set [defaults] or fix the entry)")

        result = tuple(movables + turfs + areas)
        resolved[char] = result
        return result

    for char in legend_raw:
        if len(char) != 1:
            raise SystemExit(f"error: legend keys must be single characters, got {char!r}")
        resolve(char, frozenset())
    return resolved


def parse_grid(text):
    lines = [line.rstrip('\r') for line in text.split('\n')]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        raise SystemExit("error: [grid] map is empty")
    width = len(lines[0])
    for i, line in enumerate(lines):
        if len(line) != width:
            raise SystemExit(
                f"error: grid row {i + 1} is {len(line)} chars wide, expected {width} "
                f"(all rows must be the same length): {line!r}")
    return lines


def compile_plan(plan_path):
    """Compile a plan TOML into an in-memory DMM."""
    plan_path = Path(plan_path)
    with open(plan_path, 'rb') as f:
        plan = tomllib.load(f)

    for section in ('grid', 'legend'):
        if section not in plan:
            raise SystemExit(f"error: {plan_path}: plan is missing required [{section}] section")
    if 'map' not in plan['grid']:
        raise SystemExit(f"error: {plan_path}: [grid] section needs a 'map' key")

    defaults = {k: normalize_atom(v) for k, v in plan.get('defaults', {}).items()
                if k in ('turf', 'area')}
    legend = resolve_legend(plan['legend'], defaults)
    rows = parse_grid(plan['grid']['map'])

    height = len(rows)
    width = len(rows[0])

    # deterministic key assignment for stable diffs across rebuilds
    random.seed(plan.get('name', plan_path.stem))

    out = dmmlib.DMM(1, dmmlib.Coordinate(width, height, 1))
    for row_idx, line in enumerate(rows):
        y = height - row_idx  # first line of the plan is the top of the map
        for col_idx, char in enumerate(line):
            if char not in legend:
                raise SystemExit(
                    f"error: {plan_path}: grid uses {char!r} at row {row_idx + 1}, "
                    f"col {col_idx + 1} but it is not in the legend")
            out.set_tile((col_idx + 1, y, 1), legend[char])
    return out


def cmd_compile(args):
    plan_path = Path(args.plan)
    out = compile_plan(plan_path)
    width, height, _ = out.size
    out_path = Path(args.output) if args.output else plan_path.with_suffix('.dmm')
    out.to_file(out_path, tgm=True)
    print(f"wrote {out_path} ({width}x{height}, {len(out.dictionary)} tile types)")


def load_section(spec, manifest_dir, what):
    """Load a [base] or [[sections]] table into an in-memory DMM."""
    if ('plan' in spec) == ('dmm' in spec):
        raise SystemExit(f"error: {what} needs exactly one of 'plan' or 'dmm'")
    if 'plan' in spec:
        path = manifest_dir / spec['plan']
        data = compile_plan(path)
    else:
        path = manifest_dir / spec['dmm']
        data = dmmlib.DMM.from_file(str(path))
    _, _, depth = data.size
    if depth != 1:
        raise SystemExit(
            f"error: {what}: {path} is {depth} z-levels deep; compose only handles single-z maps")
    return data, path


def build_base(base_spec, manifest_dir):
    if 'plan' in base_spec or 'dmm' in base_spec:
        if 'size' in base_spec or 'fill' in base_spec:
            raise SystemExit("error: [base]: use either plan/dmm or size+fill, not both")
        return load_section(base_spec, manifest_dir, '[base]')[0]
    if 'size' not in base_spec or 'fill' not in base_spec:
        raise SystemExit("error: [base] needs plan=/dmm=, or size = [w, h] with fill = [stack]")
    width, height = (int(v) for v in base_spec['size'])
    # route fill through legend resolution for the movables/turf/area validation
    stack = resolve_legend({'.': base_spec['fill']}, {})['.']
    master = dmmlib.DMM(1, dmmlib.Coordinate(width, height, 1))
    for x in range(1, width + 1):
        for y in range(1, height + 1):
            master.set_tile((x, y, 1), stack)
    return master


def cmd_compose(args):
    manifest_path = Path(args.manifest)
    with open(manifest_path, 'rb') as f:
        manifest = tomllib.load(f)
    manifest_dir = manifest_path.parent

    if 'base' not in manifest:
        raise SystemExit("error: manifest needs a [base] table (plan/dmm, or size+fill)")
    if not manifest.get('sections'):
        raise SystemExit("error: manifest has no [[sections]] — nothing to compose")

    master = build_base(manifest['base'], manifest_dir)
    master_w, master_h, _ = master.size

    # load everything before pasting so errors surface early
    loaded = []
    names_seen = set()
    for i, spec in enumerate(manifest['sections']):
        what = f"[[sections]] #{i + 1}"
        at = spec.get('at')
        if not isinstance(at, list) or len(at) != 2:
            raise SystemExit(
                f"error: {what} needs at = [x, y] (BYOND coords of its bottom-left tile)")
        data, path = load_section(spec, manifest_dir, what)
        base_name = spec.get('name', Path(path).stem)
        name, n = base_name, 2
        while name in names_seen:
            name, n = f"{base_name}#{n}", n + 1
        names_seen.add(name)
        loaded.append((name, data, int(at[0]), int(at[1])))

    for name, data, at_x, at_y in loaded:
        sec_w, sec_h, _ = data.size
        if at_x < 1 or at_y < 1 or at_x + sec_w - 1 > master_w or at_y + sec_h - 1 > master_h:
            raise SystemExit(
                f"error: section '{name}' ({sec_w}x{sec_h} at {at_x},{at_y}) spans "
                f"x {at_x}..{at_x + sec_w - 1}, y {at_y}..{at_y + sec_h - 1} — "
                f"outside the {master_w}x{master_h} base")

    # reseed so master key assignment doesn't depend on section compile order
    random.seed(manifest.get('name', manifest_path.stem))

    claimed = {}   # (x, y) -> section name, for overlap reporting and --layout
    overlaps = {}  # (earlier, later) -> tile count
    for name, data, at_x, at_y in loaded:
        sec_w, sec_h, _ = data.size
        for sx in range(1, sec_w + 1):
            for sy in range(1, sec_h + 1):
                coord = (at_x + sx - 1, at_y + sy - 1)
                if coord in claimed:
                    pair = (claimed[coord], name)
                    overlaps[pair] = overlaps.get(pair, 0) + 1
                master.set_tile((coord[0], coord[1], 1),
                                data.dictionary[data.grid[sx, sy, 1]])
                claimed[coord] = name
        print(f"  placed '{name}' ({sec_w}x{sec_h}) at "
              f"x {at_x}..{at_x + sec_w - 1}, y {at_y}..{at_y + sec_h - 1}")

    for (earlier, later), count in sorted(overlaps.items()):
        print(f"  WARNING: '{later}' overwrote {count} tile(s) of '{earlier}'")

    if args.layout:
        tokens = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        token_of = {}
        for name, *_ in loaded:
            token_of[name] = tokens[len(token_of) % len(tokens)]
        print()
        for y in range(master_h, 0, -1):  # top of map first
            print(''.join(token_of.get(claimed.get((x, y)), '.')
                          for x in range(1, master_w + 1)))
        print()
        for name, token in token_of.items():
            print(f"  {token} = {name}")

    out_path = Path(args.output) if args.output else manifest_path.with_suffix('.dmm')
    master.to_file(out_path, tgm=True)
    print(f"wrote {out_path} ({master_w}x{master_h}, {len(master.dictionary)} tile types)")


DUMP_PALETTE = (
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789!#$%&*+-=?@^~:;<>[]()|"
)


def _parse_xy(value, what):
    try:
        x, y = (int(v) for v in value.split(','))
    except ValueError:
        raise SystemExit(f"error: {what} must be 'x,y'")
    return x, y


def cmd_dump(args):
    data = dmmlib.DMM.from_file(args.dmm)
    width, height, depth = data.size

    x0, y0 = _parse_xy(args.min, '--min') if args.min else (1, 1)
    x1, y1 = _parse_xy(args.max, '--max') if args.max else (width, height)
    x0, y0 = max(1, x0), max(1, y0)
    x1, y1 = min(width, x1), min(height, y1)
    if x0 > x1 or y0 > y1:
        raise SystemExit("error: empty crop region")
    cropped = (x0, y0, x1, y1) != (1, 1, width, height)

    out = []
    for z in range(1, depth + 1):
        # assign display chars: reuse single-char keys where possible
        used_keys = sorted({data.grid[x, y, z]
                            for y in range(y0, y1 + 1)
                            for x in range(x0, x1 + 1)})
        chars = {}
        if data.key_length == 1:
            for key in used_keys:
                chars[key] = dmmlib.num_to_key(key, 1)
        else:
            if len(used_keys) > len(DUMP_PALETTE):
                raise SystemExit(
                    f"error: z={z} uses {len(used_keys)} tile types, more than the "
                    f"{len(DUMP_PALETTE)} display characters available")
            for i, key in enumerate(used_keys):
                chars[key] = DUMP_PALETTE[i]

        if depth > 1:
            out.append(f"=== z={z} ===")
        if cropped:
            out.append(f"# {x1 - x0 + 1}x{y1 - y0 + 1} "
                       f"(crop x {x0}..{x1}, y {y0}..{y1} of {width}x{height})")
        else:
            out.append(f"# {width}x{height}")
        for y in range(y1, y0 - 1, -1):  # top of map first
            out.append(''.join(chars[data.grid[x, y, z]] for x in range(x0, x1 + 1)))
        out.append("")
        for key in used_keys:
            atoms = data.dictionary[key]
            out.append(f"{chars[key]} = {', '.join(atoms)}")
        out.append("")

    text = '\n'.join(out)
    if args.output:
        Path(args.output).write_text(text, encoding='utf-8')
        print(f"wrote {args.output}")
    else:
        print(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)

    p_compile = sub.add_parser('compile', help='compile a TOML plan into a TGM .dmm')
    p_compile.add_argument('plan', help='path to the plan .toml')
    p_compile.add_argument('-o', '--output', help='output .dmm path (default: plan name)')
    p_compile.set_defaults(func=cmd_compile)

    p_compose = sub.add_parser(
        'compose', help='stitch section plans/dmms into one .dmm per a manifest TOML')
    p_compose.add_argument('manifest', help='path to the manifest .toml')
    p_compose.add_argument('-o', '--output', help='output .dmm path (default: manifest name)')
    p_compose.add_argument('--layout', action='store_true',
                           help='print an ASCII overview of section placement')
    p_compose.set_defaults(func=cmd_compose)

    p_dump = sub.add_parser('dump', help='dump a .dmm to a readable ASCII view')
    p_dump.add_argument('dmm', help='path to the .dmm')
    p_dump.add_argument('-o', '--output', help='output text path (default: stdout)')
    p_dump.add_argument('--min', help="crop: bottom-left 'x,y' (BYOND coords, 1-based)")
    p_dump.add_argument('--max', help="crop: top-right 'x,y'")
    p_dump.set_defaults(func=cmd_dump)

    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()

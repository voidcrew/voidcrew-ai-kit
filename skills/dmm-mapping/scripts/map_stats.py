"""Study helpers for learning from human-made SS13 maps.

Subcommands:
  bbox <dmm> <area_substring>          bounding box + tile count per matching area (reports z)
  crop <dmm> <out.dmm> x1,y1 x2,y2 [z] write cropped dmm (default z=1)
  stats <dmm> [x1,y1 x2,y2] [z]        density metrics over region (default: whole map, z=1)
  lint <dmm> [z]                       design checks: reachability, blocked doors,
                                       bare wall runs, per-room density/infrastructure
  lightmap <dmm> <render.png> [z]      overlay approximate lighting on a dmm-tools minimap
                                       render; writes <render>-lit.png + coverage summary
"""
import sys, os, re
from collections import Counter

# locate the containing repo's tools/mapmerge2 by walking up from cwd
_d = os.getcwd()
while True:
    _cand = os.path.join(_d, 'tools', 'mapmerge2')
    if os.path.isdir(_cand):
        sys.path.insert(0, _cand)
        break
    _parent = os.path.dirname(_d)
    if _parent == _d:
        sys.exit("run from inside a tg-derived repo (needs tools/mapmerge2)")
    _d = _parent
import dmm as dmmlib


def parse_xy(s):
    x, y = s.split(',')
    return int(x), int(y)


def tile_area(tile):
    for atom in reversed(tile):
        if atom.startswith('/area'):
            return atom.split('{')[0]
    return None


def tile_turf(tile):
    for atom in tile:
        if atom.startswith('/turf'):
            return atom.split('{')[0]
    return None


def cmd_bbox(path, needle):
    m = dmmlib.DMM.from_file(path)
    boxes = {}  # (area, z) -> [minx,miny,maxx,maxy,count]
    for coord, key in m.grid.items():
        area = tile_area(m.dictionary[key])
        if area and needle in area:
            b = boxes.setdefault((area, coord[2]), [10**9, 10**9, 0, 0, 0])
            b[0] = min(b[0], coord[0]); b[1] = min(b[1], coord[1])
            b[2] = max(b[2], coord[0]); b[3] = max(b[3], coord[1])
            b[4] += 1
    for (area, z), b in sorted(boxes.items()):
        print(f"{area}  z={z}  bbox=({b[0]},{b[1]})..({b[2]},{b[3]})  size={b[2]-b[0]+1}x{b[3]-b[1]+1}  tiles={b[4]}")


def cmd_crop(path, out, lo, hi, z=1):
    m = dmmlib.DMM.from_file(path)
    x1, y1 = lo; x2, y2 = hi
    w, h = x2 - x1 + 1, y2 - y1 + 1
    out_m = dmmlib.DMM(m.key_length, dmmlib.Coordinate(w, h, 1))
    out_m.header = m.header
    for coord, key in m.grid.items():
        if coord[2] == z and x1 <= coord[0] <= x2 and y1 <= coord[1] <= y2:
            out_m.set_tile(dmmlib.Coordinate(coord[0] - x1 + 1, coord[1] - y1 + 1, 1),
                           m.dictionary[key])
    out_m.to_file(out)
    print(f"wrote {out} ({w}x{h})")


DECAL = re.compile(r'^/obj/effect/decal|^/obj/effect/turf_decal')
LIGHT = re.compile(r'^/obj/machinery/light(/|\{|$)')
CLUTTER = re.compile(r'^/obj/item|^/obj/effect/spawner/random')
FLORA = re.compile(r'^/obj/item/kirbyplants|^/obj/structure/flora')
SIGNAGE = re.compile(r'^/obj/structure/sign|^/obj/machinery/status_display|^/obj/item/radio/intercom|^/obj/machinery/newscaster|^/obj/machinery/firealarm|^/obj/machinery/airalarm|^/obj/machinery/button|^/obj/machinery/camera')


def cmd_stats(path, lo=None, hi=None, z=1):
    m = dmmlib.DMM.from_file(path)
    floor = walls = 0
    objs = decals = lights = clutter = flora = signage = pixelnudge = 0
    stacks = Counter()
    for coord, key in m.grid.items():
        if coord[2] != z:
            continue
        if lo and not (lo[0] <= coord[0] <= hi[0] and lo[1] <= coord[1] <= hi[1]):
            continue
        tile = m.dictionary[key]
        turf = tile_turf(tile) or ''
        if turf.startswith('/turf/closed'):
            walls += 1
            continue
        if turf.startswith('/turf/open/space') or turf == '/turf/template_noop':
            continue
        floor += 1
        for atom in tile:
            base = atom.split('{')[0]
            if atom.startswith('/obj'):
                objs += 1
                if DECAL.match(base): decals += 1
                if LIGHT.match(base): lights += 1
                if CLUTTER.match(base): clutter += 1
                if FLORA.match(base): flora += 1
                if SIGNAGE.match(base): signage += 1
                if 'pixel_x' in atom or 'pixel_y' in atom: pixelnudge += 1
        if len(tile) > 2:
            stacks[tuple(a.split('{')[0] for a in tile if a.startswith('/obj'))] += 1
    if not floor:
        print("no floor tiles in region"); return
    print(f"floor tiles: {floor}   wall tiles: {walls}")
    print(f"objects/floor-tile:        {objs/floor:.2f}")
    print(f"decals per 10 tiles:       {10*decals/floor:.2f}")
    print(f"lights per 10 tiles:       {10*lights/floor:.2f}")
    print(f"clutter items per 10:      {10*clutter/floor:.2f}")
    print(f"flora per 10 tiles:        {10*flora/floor:.2f}")
    print(f"signage/wall-gear per 10:  {10*signage/floor:.2f}")
    print(f"pixel-nudged atoms per 10: {10*pixelnudge/floor:.2f}")
    print("\ntop 12 object stacks:")
    for stack, n in stacks.most_common(12):
        print(f"  {n:4d}x  " + " + ".join(stack))


# ---------------------------------------------------------------- lint

DOOR = re.compile(r'^/obj/machinery/door/(airlock|poddoor)')
WINDOOR = re.compile(r'^/obj/machinery/door/window')
# impassable heuristics (dmm gives no density var; curated from common map atoms)
HARD_DENSE = re.compile(
    r'^/obj/structure/window/(reinforced/)?(fulltile|plasma/fulltile|shuttle|spawner)'
    r'|^/obj/effect/spawner/structure/window'
    r'|^/obj/structure/grille($|\{|/broken)'  # broken grilles still snag; flag anyway
    r'|^/obj/machinery/vending(?!/wall)|^/obj/machinery/computer(?!/cryopod)|^/obj/machinery/modular_computer'
    r'|^/obj/machinery/power/(smes|emitter|port_gen)|^/obj/machinery/autolathe'
    r'|^/obj/machinery/rnd/|^/obj/structure/filingcabinet|^/obj/structure/reagent_dispensers'
    r'|^/obj/structure/statue|^/obj/structure/bookcase|^/obj/structure/displaycase'
    # binary/trinary atmos (pumps, filters, mixers) and sleepers are density=FALSE
    # in tg — verified 2026-08-11; only the thermomachine among walk-up atmos
    # machinery is dense (voidcrew's computer/cryopod is a density=FALSE wallmount)
    r'|^/obj/machinery/telecomms|^/obj/machinery/atmospherics/components/unary/thermomachine'
    r'|^/obj/machinery/smartfridge|^/obj/structure/tank_holder'
    r'|^/obj/machinery/cryo_cell|^/obj/structure/showcase|^/obj/machinery/medical_kiosk'
    r'|^/obj/machinery/dna_scannernew|^/obj/machinery/suit_storage_unit|^/obj/machinery/porta_turret')
# climbable/enterable: passable for reachability, but bad directly in front of a door
SOFT_DENSE = re.compile(
    r'^/obj/structure/(table|rack|closet|crate)|^/obj/structure/closet|^/obj/machinery/portable_atmospherics')
WALL_GEAR = re.compile(
    r'^/obj/machinery/light(/|\{|$)|^/obj/machinery/power/apc|^/obj/machinery/light_switch'
    r'|^/obj/structure/extinguisher_cabinet|^/obj/machinery/requests_console'
    r'|^/obj/machinery/defibrillator_mount|^/obj/machinery/vending/wall')
APC = re.compile(r'^/obj/machinery/power/apc')
VENT = re.compile(r'^/obj/machinery/atmospherics/components/unary/vent_pump')
SCRUB = re.compile(r'^/obj/machinery/atmospherics/components/unary/vent_scrubber')

# directional/X subtypes: wall gear hangs ON the X wall; a few families invert
# (negative offset in MAPPING_DIRECTIONAL_HELPERS): they FACE X, wall opposite.
DIRECTIONAL_ANY = re.compile(r'^/obj/[\w/]*?/directional/(north|south|east|west)')
# wall types with SMOOTH_DIAGONAL_CORNERS: at a corner they draw a 45-degree
# cut and anything mounted on that face floats in space. Wallmounts belong on
# the /nodiagonal variants (or a type that never smooths diagonally).
DIAGONAL_WALL = re.compile(
    r'^/turf/closed/wall/mineral/(titanium|plastitanium|abductor)'
    r'(/overspace|/survival(/pod)?)?$')
# pipes are fine under walls only when the mapper chose a /hidden variant;
# a visible pipe inside a wall renders as plumbing punching through plating
PIPE = re.compile(r'^/obj/machinery/atmospherics/pipe')
STORAGE = re.compile(r'^/obj/structure/(closet|crate)|^/obj/structure/rack')
# plant/serviced-from-outside gear: its presence in a walled-off pocket is not
# evidence the pocket is a mistake (engines and solars live outside the hull)
INFRASTRUCTURE = re.compile(
    r'^/obj/machinery/atmospherics|^/obj/machinery/power/(shuttle_engine|solar|tracker)'
    r'|^/obj/machinery/door|^/obj/machinery/camera')
MOUNT_SKIP = re.compile(r'^/obj/(structure/window|machinery/door)')  # edge objects, not mounts
MOUNT_INVERTED = re.compile(r'^/obj/(machinery/shower|structure/sink|structure/toilet)')
MOUNT_DELTA = {'north': (0, 1), 'south': (0, -1), 'east': (1, 0), 'west': (-1, 0)}


def _grid_maps(m, z):
    """Return dicts keyed by (x,y): tile list, plus floor/wall/void sets."""
    tiles, floor, walls = {}, set(), set()
    for coord, key in m.grid.items():
        if coord[2] != z:
            continue
        tile = m.dictionary[key]
        xy = (coord[0], coord[1])
        tiles[xy] = tile
        turf = tile_turf(tile) or ''
        if turf.startswith('/turf/closed'):
            walls.add(xy)
        elif turf.startswith('/turf/open/space') or turf == '/turf/template_noop':
            pass
        elif turf.startswith('/turf/open'):
            floor.add(xy)
    return tiles, floor, walls


def _classify(tile):
    door = hard = soft = False
    for atom in tile:
        base = atom.split('{')[0]
        if DOOR.match(base) or WINDOOR.match(base):
            door = True
        elif HARD_DENSE.match(base):
            hard = True
        elif SOFT_DENSE.match(base):
            soft = True
    return door, hard, soft


NEIGH = ((1, 0), (-1, 0), (0, 1), (0, -1))


def cmd_lint(path, z=1):
    m = dmmlib.DMM.from_file(path)
    tiles, floor, walls = _grid_maps(m, z)
    door_t, hard_t, soft_t = set(), set(), set()
    for xy in floor:
        d, h, s = _classify(tiles[xy])
        if d: door_t.add(xy)
        if h: hard_t.add(xy)
        if s: soft_t.add(xy)
    # passable = floor minus hard blockers (doors count as passable links)
    passable = (floor - hard_t) | door_t
    problems = []

    # 1. connectivity: flood fill components over passable tiles
    seen, comps = set(), []
    for start in passable:
        if start in seen:
            continue
        comp, stack = set(), [start]
        seen.add(start)
        while stack:
            x, y = stack.pop()
            comp.add((x, y))
            for dx, dy in NEIGH:
                n = (x + dx, y + dy)
                if n in passable and n not in seen:
                    seen.add(n)
                    stack.append(n)
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    if len(comps) > 1:
        for c in comps[1:]:
            sx, sy = min(c)
            problems.append(f"unreachable pocket: {len(c)} tiles, e.g. ({sx},{sy})")

    # 2. doors with a blocked side (need 2 passable-and-unfurnished opposite neighbors)
    for (x, y) in sorted(door_t):
        if any(WINDOOR.match(a.split('{')[0]) for a in tiles[(x, y)]):
            continue  # windoors sit on tile edges; axis unknowable from here
        def clear(n):
            if n not in tiles:
                return True  # off-template edge: opens into host terrain
            turf = tile_turf(tiles[n]) or ''
            if turf == '/turf/template_noop' or turf.startswith('/turf/open/space'):
                return True  # trimmed apron / space: unknowable, assume fine
            return n in passable and n not in soft_t and n not in hard_t
        ns_ok = clear((x, y + 1)) and clear((x, y - 1))
        ew_ok = clear((x + 1, y)) and clear((x - 1, y))
        if not (ns_ok or ew_ok):
            problems.append(f"door at ({x},{y}) has no clear through-path "
                            f"(both axes blocked by walls/furniture)")

    # 2b. approach checks (main component only — sealed pockets already reported)
    main_comp = comps[0] if comps else set()

    def approachable(n):
        if n not in tiles:
            return True  # off-template edge: opens into host terrain
        turf = tile_turf(tiles[n]) or ''
        if turf == '/turf/template_noop' or turf.startswith('/turf/open/space'):
            return True
        return n in passable and n not in soft_t

    # walkable tiles you can only reach by climbing furniture
    for xy in sorted(main_comp - door_t):
        if not any(approachable((xy[0] + dx, xy[1] + dy)) for dx, dy in NEIGH):
            problems.append(f"furniture-locked tile ({xy[0]},{xy[1]}): every orthogonal "
                            f"neighbor is wall/furniture — reachable only by climbing")
    # 2b-2. climb-only pockets: flood fill again with climbable furniture treated
    # as the blocker it actually is. A run of tables/racks/crates lined up one tile
    # off a wall seals the strip behind it — the loose fill above calls that strip
    # "reachable" (you *can* climb a table), but in play nobody ever goes there and
    # any wall gear mounted in it is dead. This is the check that catches an optable
    # or counter placed one tile off the wall instead of flush against it.
    walk = (main_comp - soft_t - hard_t) | (door_t - hard_t - soft_t)
    seen_w, wcomps = set(), []
    for start in walk:
        if start in seen_w:
            continue
        comp, stack = set(), [start]
        seen_w.add(start)
        while stack:
            x, y = stack.pop()
            comp.add((x, y))
            for dx, dy in NEIGH:
                n = (x + dx, y + dy)
                if n in walk and n not in seen_w:
                    seen_w.add(n)
                    stack.append(n)
        wcomps.append(comp)
    wcomps.sort(key=len, reverse=True)
    main_walk = wcomps[0] if wcomps else set()

    def opens_outward(xy):
        """Tile borders the template edge / space: whatever reaches it is unknowable."""
        for dx, dy in NEIGH:
            n = (xy[0] + dx, xy[1] + dy)
            if n not in tiles:
                return True
            turf = tile_turf(tiles[n]) or ''
            if turf == '/turf/template_noop' or turf.startswith('/turf/open/space'):
                return True
        return False

    for c in wcomps[1:]:
        if any(opens_outward(xy) for xy in c):
            continue  # engine bay / solar array / hull-edge airlock: entered from outside
        # the barrier proper: furniture touching both the pocket and the live floor.
        # No barrier means furniture isn't what cut this off — not this check's business.
        seal = sorted({n for xy in c for dx, dy in NEIGH
                       if (n := (xy[0] + dx, xy[1] + dy)) in (soft_t | hard_t)
                       and any((n[0] + ex, n[1] + ey) in main_walk for ex, ey in NEIGH)})
        if not seal:
            continue
        # what is stranded in there: gear a player is meant to walk up to. Buried
        # infrastructure (pipes, vents, engines) is serviced from outside or never.
        stranded = sorted({a.split('{')[0] for xy in c for a in tiles[xy]
                           if (WALL_GEAR.match(a.split('{')[0])
                               or DIRECTIONAL_ANY.match(a.split('{')[0])
                               or a.split('{')[0].startswith('/obj/machinery'))
                           and not INFRASTRUCTURE.match(a.split('{')[0])})
        if len(c) < 2 and not stranded:
            continue  # single boxed-in corner with nothing in it: plant/floor-light nook
        sx, sy = min(c)
        msg = (f"climb-only pocket: {len(c)} tiles, e.g. ({sx},{sy}) — walled off by "
               f"furniture at {', '.join(f'({a},{b})' for a, b in seal[:6])}")
        if stranded:
            msg += f"; strands {', '.join(stranded[:4])}"
        problems.append(msg)

    # dense machines/furniture nobody can stand next to (skip machines whose
    # neighborhood is a sealed pocket — that pocket is already reported)
    pockets = set().union(*comps[1:]) if len(comps) > 1 else set()
    for xy in sorted(hard_t):
        ns = [(xy[0] + dx, xy[1] + dy) for dx, dy in NEIGH]
        if any(n in pockets for n in ns):
            continue
        if not any(n in main_comp for n in ns) and not any(approachable(n) for n in ns):
            problems.append(f"machine at ({xy[0]},{xy[1]}) has no clear adjacent tile "
                            f"(unusable without climbing)")

    # 2c. directional mounts must have a wall on their mount side
    for xy in sorted(floor):
        for atom in tiles[xy]:
            base = atom.split('{')[0]
            mm = DIRECTIONAL_ANY.match(base)
            if not mm or MOUNT_SKIP.match(base):
                continue
            d = mm.group(1)
            dx, dy = MOUNT_DELTA[d]
            if MOUNT_INVERTED.match(base):
                dx, dy = -dx, -dy
                need = f"opposite its facing ({d})"
            else:
                need = d
            n = (xy[0] + dx, xy[1] + dy)
            if n not in tiles:
                continue  # template edge: unknowable
            nturf = tile_turf(tiles[n]) or ''
            if not nturf.startswith('/turf/closed'):
                short = base.rsplit('/directional/', 1)[0]
                problems.append(f"mount {short} at ({xy[0]},{xy[1]}) has no wall "
                                f"to the {need}")
            elif DIAGONAL_WALL.match(nturf):
                short = base.rsplit('/directional/', 1)[0]
                problems.append(
                    f"mount {short} at ({xy[0]},{xy[1]}) hangs on a diagonal-capable "
                    f"wall ({nturf}) — if it smooths into a corner the mount floats; "
                    f"use the /nodiagonal variant")

    # 2d. visible pipes inside walls (only /hidden pipes may pass under a wall)
    for xy in sorted(walls):
        for atom in tiles[xy]:
            base = atom.split('{')[0]
            if PIPE.match(base) and '/hidden' not in base:
                problems.append(f"visible pipe {base} inside the wall at "
                                f"({xy[0]},{xy[1]}) — bury a /hidden variant or "
                                f"open the tile up")

    # 2e. dense storage stacked north/south: the 3/4 perspective draws the rear
    # one half-hidden behind the front one; put them side-by-side along a wall
    storage_t = {xy for xy in floor
                 if any(STORAGE.match(a.split('{')[0]) for a in tiles[xy])}
    for (x, y) in sorted(storage_t):
        if (x, y + 1) in storage_t:
            problems.append(f"note: storage stacked vertically at ({x},{y})+({x},{y + 1}) "
                            f"— reads as one pile in game; prefer side-by-side against a wall")

    # 3. bare wall runs facing interior floor (>4 tiles with no gear on wall or facing floor)
    def dressed(w):
        if any(a.startswith('/obj') for a in tiles.get(w, [])):
            return True
        return any((w[0] + dx, w[1] + dy) in floor
                   and any(WALL_GEAR.match(a.split('{')[0]) or SIGNAGE.match(a.split('{')[0])
                           for a in tiles[(w[0] + dx, w[1] + dy)])
                   for dx, dy in NEIGH)
    facing = {w for w in walls if any((w[0] + dx, w[1] + dy) in floor for dx, dy in NEIGH)}
    for axis in (0, 1):
        groups = {}
        for w in facing:
            groups.setdefault(w[1 - axis], []).append(w[axis])
        for fixed, cells in groups.items():
            cells.sort()
            run = []
            for c in cells + [None]:
                if run and (c is None or c != run[-1] + 1):
                    coords = [(c2, fixed) if axis == 0 else (fixed, c2) for c2 in run]
                    if len(run) > 4 and not any(dressed(w) for w in coords):
                        a, b = coords[0], coords[-1]
                        problems.append(f"bare wall run {len(run)} tiles: {a}..{b}")
                    run = []
                if c is not None:
                    run = run + [c] if run and c == run[-1] + 1 else [c]

    # 4. per-room breakdown (rooms = passable components cut at door tiles)
    room_pass = passable - door_t
    seen2, rooms = set(), []
    for start in room_pass:
        if start in seen2:
            continue
        comp, stack = set(), [start]
        seen2.add(start)
        while stack:
            x, y = stack.pop()
            comp.add((x, y))
            for dx, dy in NEIGH:
                n = (x + dx, y + dy)
                if n in room_pass and n not in seen2:
                    seen2.add(n)
                    stack.append(n)
        if len(comp) >= 4:
            rooms.append(comp)
    rooms.sort(key=len, reverse=True)
    print(f"=== per-room density ({len(rooms)} rooms >=4 tiles) ===")
    print(f"{'tiles':>5} {'obj/t':>6} {'dec/10':>6} {'lights':>6} {'apc':>3} {'vent':>4} "
          f"{'scrub':>5}  sample")
    for comp in rooms[:40]:
        objs = decals = lights = 0
        apc = vent = scrub = False
        for xy in comp:
            for atom in tiles[xy]:
                base = atom.split('{')[0]
                if not atom.startswith('/obj'):
                    continue
                objs += 1
                if DECAL.match(base): decals += 1
                if LIGHT.match(base): lights += 1
                if APC.match(base): apc = True
                if VENT.match(base): vent = True
                if SCRUB.match(base): scrub = True
        n = len(comp)
        sx, sy = min(comp)
        print(f"{n:>5} {objs/n:>6.2f} {10*decals/n:>6.2f} {lights:>6} "
              f"{'y' if apc else '-':>3} {'y' if vent else '-':>4} {'y' if scrub else '-':>5}"
              f"  ({sx},{sy})")

    print(f"\n=== problems ({len(problems)}) ===")
    for p in problems:
        print("  " + p)
    if not problems:
        print("  none found")
    print("\n(heuristic checks — density/passability guessed from typepaths; "
          "verify flagged tiles by eye)")


# ---------------------------------------------------------------- lightmap

# (path prefix, range in tiles, power, hex color); first match wins, so
# deeper subtypes come first. Values from code/modules/power/lighting/.
LIGHT_DEFS = [
    ('/obj/machinery/light/small/broken', 0, 0, None),
    ('/obj/machinery/light/small/built', 0, 0, None),
    ('/obj/machinery/light/small/dim', 2.4, 1.0, '#FFD6AA'),
    ('/obj/machinery/light/small/red', 4, 0.8, '#FF3232'),
    ('/obj/machinery/light/small/blacklight', 4, 1.0, '#A700FF'),
    ('/obj/machinery/light/small', 4, 1.0, '#FFD6AA'),
    ('/obj/machinery/light/broken', 0, 0, None),
    ('/obj/machinery/light/built', 0, 0, None),
    ('/obj/machinery/light/warm/dim', 8, 0.6, '#fae5c1'),
    ('/obj/machinery/light/warm', 8, 1.0, '#fae5c1'),
    ('/obj/machinery/light/cold/dim', 8, 0.6, '#DEEFFF'),
    ('/obj/machinery/light/cold', 8, 1.0, '#DEEFFF'),
    ('/obj/machinery/light/red/dim', 4, 0.7, '#FF3232'),
    ('/obj/machinery/light/red', 8, 1.0, '#FF3232'),
    ('/obj/machinery/light/blacklight', 8, 1.0, '#A700FF'),
    ('/obj/machinery/light/dim', 8, 0.6, '#FFDDCC'),
    ('/obj/machinery/light/floor/broken', 0, 0, None),
    ('/obj/machinery/light/floor', 8, 1.0, '#f3fffa'),
    ('/obj/machinery/light', 8, 1.0, '#f3fffa'),
    ('/obj/structure/glowshroom', 4, 0.8, '#7DE1AF'),
    ('/obj/structure/marker_beacon', 3, 0.8, '#7DE1E1'),
    ('/obj/machinery/power/floodlight', 10, 1.0, '#f3fffa'),
    ('/obj/item/flashlight/lamp/green', 5, 1.0, '#64C864'),
    ('/obj/item/flashlight/lamp', 5, 1.0, '#FFD6AA'),
    ('/obj/structure/bonfire', 6, 1.0, '#FAA019'),
]
VAR_RE = re.compile(r'(brightness|light_range)\s*=\s*([\d.]+)')
POW_RE = re.compile(r'(bulb_power|light_power)\s*=\s*([\d.]+)')
COL_RE = re.compile(r'(bulb_colour|light_color)\s*=\s*"(#[0-9A-Fa-f]{6})"')


def _hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def cmd_lightmap(dmm_path, png_path, z=1):
    from PIL import Image
    m = dmmlib.DMM.from_file(dmm_path)
    tiles, floor, walls = _grid_maps(m, z)
    lights = []  # (x, y, range, power, rgb)
    broken = []
    for (x, y), tile in tiles.items():
        for atom in tile:
            base = atom.split('{')[0]
            for prefix, rng, pw, col in LIGHT_DEFS:
                if base == prefix or base.startswith(prefix + '/'):
                    if rng == 0:
                        broken.append((x, y))
                        break
                    mv = VAR_RE.search(atom); rng = float(mv.group(2)) if mv else rng
                    mp = POW_RE.search(atom); pw = float(mp.group(2)) * pw if mp else pw
                    mc = COL_RE.search(atom)
                    rgb = _hex_rgb(mc.group(2)) if mc else _hex_rgb(col)
                    lights.append((x, y, rng, pw, rgb))
                    break
            else:
                continue
            break  # one light per tile is enough for the overlay
    W, H = m.size.x, m.size.y
    # per-tile illumination: linear falloff, additive, clipped
    lum = [[0.0] * (W + 1) for _ in range(H + 1)]
    tint = [[(0.0, 0.0, 0.0)] * (W + 1) for _ in range(H + 1)]
    for lx, ly, rng, pw, rgb in lights:
        r_int = int(rng) + 1
        for ty in range(max(1, ly - r_int), min(H, ly + r_int) + 1):
            for tx in range(max(1, lx - r_int), min(W, lx + r_int) + 1):
                d = ((tx - lx) ** 2 + (ty - ly) ** 2) ** 0.5
                c = pw * max(0.0, 1.0 - d / rng)
                if c <= 0:
                    continue
                lum[ty][tx] += c
                t = tint[ty][tx]
                tint[ty][tx] = (t[0] + c * rgb[0], t[1] + c * rgb[1], t[2] + c * rgb[2])
    base = Image.open(png_path).convert('RGB')
    px = base.size[0] // W  # dmm-tools renders 32px/tile
    overlay = Image.new('RGB', (W, H))
    op = overlay.load()
    for ty in range(1, H + 1):
        for tx in range(1, W + 1):
            l = min(1.0, lum[ty][tx])
            t = tint[ty][tx]
            s = lum[ty][tx] or 1.0
            op[tx - 1, H - ty] = (int(t[0] / s * l) if l else 0,
                                  int(t[1] / s * l) if l else 0,
                                  int(t[2] / s * l) if l else 0)
    from PIL import ImageChops
    overlay = overlay.resize(base.size, Image.BILINEAR)
    # ambient floor 0.18 so geometry stays barely readable in the dark
    overlay = overlay.point(lambda v: int(46 + 0.82 * v))
    out = ImageChops.multiply(base, overlay)
    out_path = os.path.splitext(png_path)[0] + '-lit.png'
    out.save(out_path)
    # coverage summary over interior floor tiles
    dark = sum(1 for (x, y) in floor if lum[y][x] < 0.15)
    lit = sum(1 for (x, y) in floor if lum[y][x] >= 0.5)
    print(f"wrote {out_path}")
    print(f"lights: {len(lights)} working, {len(broken)} broken/built (unlit)")
    if floor:
        print(f"floor tiles: {len(floor)}  well-lit(>=0.5): {100*lit//len(floor)}%  "
              f"dark(<0.15): {100*dark//len(floor)}%")
        if dark:
            worst = sorted((xy for xy in floor if lum[xy[1]][xy[0]] < 0.15))[:8]
            print(f"dark tiles e.g.: {worst}")
    print("(approximation: no wall occlusion, linear falloff; turf ambient light, "
          "nightshift and area luminosity not modeled)")


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'bbox':
        cmd_bbox(sys.argv[2], sys.argv[3])
    elif cmd == 'crop':
        z = int(sys.argv[6]) if len(sys.argv) > 6 else 1
        cmd_crop(sys.argv[2], sys.argv[3], parse_xy(sys.argv[4]), parse_xy(sys.argv[5]), z)
    elif cmd == 'stats':
        lo = parse_xy(sys.argv[3]) if len(sys.argv) > 3 else None
        hi = parse_xy(sys.argv[4]) if len(sys.argv) > 4 else None
        z = int(sys.argv[5]) if len(sys.argv) > 5 else 1
        cmd_stats(sys.argv[2], lo, hi, z)
    elif cmd == 'lint':
        cmd_lint(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    elif cmd == 'lightmap':
        cmd_lightmap(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    else:
        sys.exit(__doc__)

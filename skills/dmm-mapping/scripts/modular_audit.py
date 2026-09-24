#!/usr/bin/env python3
"""Audit modular ships for doors blocked by dense objects and furniture-sealed
room pockets — the checks a module fragment can never run on itself, because
its doors live in the hull.

    python modular_audit.py                 # sweep every hull + module family
    python modular_audit.py kilo            # one family
    python modular_audit.py --hulls-only    # hull-side defects only

Run from a tg-voidcrew repo root. For each hull it audits the bare hull, then
each module file pasted alone onto its slot (connector-on-marker, template_noop
pass-through, movables stack — reader.dm semantics). Hull-side findings are
reported once, module findings attributed to the module file.

Checks:
  * door access — both travel-axis tiles of every airlock/poddoor must be free
    of dense movables (poddoor sharing a tile with a window spawner/grille is a
    lockdown shutter over glass, skipped);
  * room splits — each area's open floor must be ONE walkable component
    (dense + climbable movables block, doors are floor). Blocking is
    transitive: a clear door tile whose every onward path is furniture-sealed
    is still a blocked door. A pocket is only flagged when a furniture tile
    BRIDGES it to the same area's main floor (the "table between you and the
    rest of the room" shape); windows/grilles are structure and never count
    as the sealing furniture, and pockets touching space turf are exterior
    catwalks/aprons — design, not defects. These exemptions come from scarab,
    whose multi-room areas and EVA catwalks false-positived a naive check.
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, "tools")
try:
    from mapmerge2.dmm import DMM
except ImportError:
    sys.path.insert(0, "tools/mapmerge2")
    from dmm import DMM  # type: ignore

SHIPS = Path("_maps/voidcrew/ships")
MODULE_ROOT = Path("_maps/voidcrew/ship_modules")

# density = TRUE in the voidcrew codebase, verified against code 2026-08-11.
# Beds, chairs, sleepers, iv drips, binary/trinary atmos components and the
# voidcrew computer/cryopod wallmount are density = FALSE — don't add them.
DENSE_PREFIXES = (
    "/obj/structure/table", "/obj/structure/rack", "/obj/structure/closet",
    "/obj/structure/filingcabinet", "/obj/structure/reagent_dispensers",
    "/obj/structure/statue", "/obj/structure/bookcase", "/obj/structure/displaycase",
    "/obj/structure/showcase", "/obj/structure/tank_holder", "/obj/structure/grille",
    "/obj/effect/spawner/structure/window",
    "/obj/machinery/vending", "/obj/machinery/smartfridge", "/obj/machinery/cryo_cell",
    "/obj/machinery/atmospherics/components/unary/thermomachine",
    "/obj/machinery/portable_atmospherics", "/obj/machinery/dna_scannernew",
    "/obj/machinery/suit_storage_unit", "/obj/machinery/medical_kiosk",
    "/obj/machinery/hydroponics", "/obj/machinery/autolathe", "/obj/machinery/rnd/",
    "/obj/machinery/computer", "/obj/machinery/modular_computer",
    "/obj/machinery/telecomms", "/obj/machinery/power/smes",
    "/obj/machinery/power/emitter", "/obj/machinery/power/port_gen",
    "/obj/machinery/space_heater", "/obj/machinery/chem_master",
    "/obj/machinery/chem_dispenser", "/obj/machinery/chem_heater",
    "/obj/machinery/biogenerator", "/obj/machinery/seed_extractor",
    "/obj/machinery/washing_machine", "/obj/machinery/limbgrower",
    "/obj/machinery/fabricator",
)
NOT_DENSE = ("/obj/machinery/vending/wall", "/obj/machinery/computer/cryopod",
             "/obj/machinery/computer/security/telescreen")


# structure, not furniture: these block the flood fill but never count as the
# thing "sealing" a pocket (a wall of windows is a wall)
STRUCTURAL = ("/obj/effect/spawner/structure/window", "/obj/structure/grille",
              "/obj/structure/window")


def is_dense(p: str) -> bool:
    return p.startswith(DENSE_PREFIXES) and not p.startswith(NOT_DENSE)


def is_furniture(p: str) -> bool:
    return is_dense(p) and not p.startswith(STRUCTURAL)


def path_of(atom) -> str:
    return str(atom).split("{")[0].strip()


class Assembly:
    def __init__(self, hull_path: Path):
        self.d = DMM.from_file(str(hull_path))

    def atoms(self, x, y):
        key = self.d.grid.get((x, y, 1))
        return list(self.d.dictionary[key]) if key is not None else []

    def paths(self, x, y):
        return [path_of(a) for a in self.atoms(x, y)]

    def turf(self, x, y):
        return next((p for p in self.paths(x, y) if p.startswith("/turf")), "")

    def markers(self):
        out = {}
        for (x, y, z), key in self.d.grid.items():
            if z != 1:
                continue
            for a in self.d.dictionary[key]:
                s = str(a)
                if "/obj/modular_map_root" in s:
                    m = re.search(r'key = "([^"]+)"', s)
                    if m:
                        out[m.group(1)] = (x, y)
        return out

    def paste(self, module_path: Path, marker_xy):
        m = DMM.from_file(str(module_path))
        conn = None
        for (x, y, z), key in m.grid.items():
            if z == 1 and any("/obj/modular_map_connector" in str(a)
                              for a in m.dictionary[key]):
                conn = (x, y)
        if conn is None:
            raise ValueError(f"{module_path.name}: no modular_map_connector")
        ox, oy = marker_xy[0] - conn[0], marker_xy[1] - conn[1]
        for (x, y, z), key in m.grid.items():
            if z != 1:
                continue
            mod = list(m.dictionary[key])
            if any(path_of(a) == "/turf/template_noop" for a in mod):
                continue
            hx, hy = x + ox, y + oy
            hull = self.atoms(hx, hy)
            if not hull:
                continue
            hull_mov = [a for a in hull if not str(a).startswith(("/turf", "/area"))]
            hull_area = [a for a in hull if str(a).startswith("/area")]
            mod_mov = [a for a in mod if not str(a).startswith(("/turf", "/area"))]
            mod_turf = [a for a in mod if str(a).startswith("/turf")]
            self.d.set_tile((hx, hy, 1),
                            tuple(hull_mov + mod_mov + mod_turf + hull_area))

    # --- audits ---
    def audit_door_access(self):
        """Airlocks: both travel-axis tiles must be clear, per door. Bay-door
        RUNS (adjacent poddoors along a wall, e.g. cargo loading walls) are
        judged as a unit: furniture along the run is accepted bay clutter as
        long as at least one door in the run is fully clear."""
        doors = {}
        for (x, y, z), key in self.d.grid.items():
            if z != 1:
                continue
            paths = [path_of(a) for a in self.d.dictionary[key]]
            pod = any(p.startswith("/obj/machinery/door/poddoor") for p in paths)
            air = any(p.startswith("/obj/machinery/door/airlock") for p in paths)
            if not (pod or air):
                continue
            if any(p.startswith(("/obj/effect/spawner/structure/window",
                                 "/obj/structure/window",
                                 "/obj/structure/grille")) for p in paths):
                continue  # lockdown shutter over glass, not a passage
            def wall_like(wx, wy):
                # a door mid-wall may be flanked by more doors or by windows
                # instead of closed turf — those continue the wall line
                if self.turf(wx, wy).startswith("/turf/closed"):
                    return True
                return any(p.startswith(("/obj/machinery/door/",
                                         "/obj/effect/spawner/structure/window",
                                         "/obj/structure/window",
                                         "/obj/structure/grille"))
                           for p in self.paths(wx, wy))

            if wall_like(x + 1, y) or wall_like(x - 1, y):
                sides = ((0, 1), (0, -1))
            elif wall_like(x, y + 1) or wall_like(x, y - 1):
                sides = ((1, 0), (-1, 0))
            else:
                sides = ((0, 1), (0, -1), (1, 0), (-1, 0))
            blockers = [((x + dx, y + dy), p)
                        for dx, dy in sides
                        for p in self.paths(x + dx, y + dy) if is_dense(p)]
            doors[(x, y)] = (pod and not air, blockers)
        bad = []
        seen = set()
        for (x, y), (is_pod, blockers) in doors.items():
            if not is_pod:
                for t, p in blockers:
                    bad.append((t, f"blocks door ({x},{y}): {p}"))
                continue
            if (x, y) in seen:
                continue
            # flood the run of adjacent poddoors
            run, stack = set(), [(x, y)]
            while stack:
                t = stack.pop()
                if t in run:
                    continue
                run.add(t)
                seen.add(t)
                for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    n = (t[0] + dx, t[1] + dy)
                    if n in doors and doors[n][0]:
                        stack.append(n)
            if any(not doors[t][1] for t in run):
                continue  # at least one clear door in the run — bay clutter
            for t in sorted(run):
                for bt, p in doors[t][1]:
                    bad.append((bt, f"blocks door {t} (whole {len(run)}-door "
                                    f"run blocked): {p}"))
        return bad

    def audit_room_splits(self):
        open_tiles = {}       # (x,y) -> area, passable open floor
        furniture_tiles = set()  # open floor excluded by a dense NON-structural movable
        space_tiles = set()
        for (x, y, z), key in self.d.grid.items():
            if z != 1:
                continue
            paths = [path_of(a) for a in self.d.dictionary[key]]
            turf = next((p for p in paths if p.startswith("/turf")), "")
            if turf.startswith("/turf/open/space") or turf == "/turf/template_noop":
                space_tiles.add((x, y))
                continue
            area = next((p for p in paths if p.startswith("/area")), "")
            if not area or "space" in area:
                continue
            if not turf.startswith("/turf/open"):
                continue
            if any(is_dense(p) for p in paths):
                if any(is_furniture(p) for p in paths):
                    furniture_tiles.add((x, y))
            else:
                open_tiles[(x, y)] = area
        by_area = {}
        for xy, area in open_tiles.items():
            by_area.setdefault(area, set()).add(xy)
        NEIGH = ((0, 1), (0, -1), (1, 0), (-1, 0))
        bad = []
        for area, tiles in by_area.items():
            seen, comps = set(), []
            for start in tiles:
                if start in seen:
                    continue
                stack, comp = [start], set()
                while stack:
                    t = stack.pop()
                    if t in comp:
                        continue
                    comp.add(t)
                    seen.add(t)
                    for dx, dy in NEIGH:
                        n = (t[0] + dx, t[1] + dy)
                        if n in tiles:
                            stack.append(n)
                comps.append(comp)
            big = sorted((c for c in comps if len(c) >= 2), key=len, reverse=True)
            if not big:
                continue
            main = big[0]
            main_edge = {(t[0] + dx, t[1] + dy) for t in main for dx, dy in NEIGH}
            for comp in big[1:]:
                # exterior catwalk/apron: reachable by EVA, sealed-ness is design
                if any((t[0] + dx, t[1] + dy) in space_tiles
                       for t in comp for dx, dy in NEIGH):
                    continue
                # airless floor = exterior service bay (engine nacelles): only
                # exterior/vacuum spaces are mapped on /airless turf variants
                if any(self.turf(*t).endswith("/airless") for t in comp):
                    continue
                # a component that is mostly a bay-door row (walkable door
                # tiles) is an access lane artifact, not a sealed room pocket
                door_tiles = sum(
                    1 for t in comp
                    if any(p.startswith("/obj/machinery/door/") for p in self.paths(*t)))
                if door_tiles >= len(comp) / 2:
                    continue
                # only a pocket if furniture BRIDGES it to the area's main floor
                bridged = any(
                    (t[0] + dx, t[1] + dy) in furniture_tiles
                    and (t[0] + dx, t[1] + dy) in main_edge
                    for t in comp for dx, dy in NEIGH)
                if bridged:
                    bad.append((area, len(comp), min(comp)))
        return bad


def find_families():
    """hull family stem -> ([hull files], module dir)"""
    fams = {}
    for mod_dir in sorted(MODULE_ROOT.iterdir()):
        if not mod_dir.is_dir():
            continue
        hulls = sorted(SHIPS.glob(f"ship_*{mod_dir.name}*.dmm"))
        hulls = [h for h in hulls
                 if "modular_map_root" in h.read_text(errors="ignore")]
        if hulls:
            fams[mod_dir.name] = (hulls, mod_dir)
    return fams


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    hulls_only = "--hulls-only" in sys.argv
    fams = find_families()
    if args:
        fams = {k: v for k, v in fams.items() if k in args}
    total = 0
    for fam, (hulls, mod_dir) in fams.items():
        base_hull = hulls[0]
        asm = Assembly(base_hull)
        markers = asm.markers()
        # hull-side baseline: every hull letter, bare
        hull_findings = {}
        for hull in hulls:
            a = Assembly(hull)
            found = ([f"door: {t} {msg}" for t, msg in a.audit_door_access()]
                     + [f"split: {area} {n}-tile pocket at {t}"
                        for area, n, t in a.audit_room_splits()])
            hull_findings[hull.name] = set(found)
            for f in sorted(found):
                print(f"HULL   {hull.name}: {f}")
                total += 1
        if hulls_only:
            continue
        for mod in sorted(mod_dir.glob("*.dmm")):
            slot = next((k for k in sorted(markers, key=len, reverse=True)
                         if mod.name.startswith(k + "_")), None)
            if slot is None:
                print(f"SKIP   {mod.name}: no marker matches (markers: {list(markers)})")
                continue
            a = Assembly(base_hull)
            try:
                a.paste(mod, markers[slot])
            except ValueError as e:
                print(f"SKIP   {e}")
                continue
            found = ([f"door: {t} {msg}" for t, msg in a.audit_door_access()]
                     + [f"split: {area} {n}-tile pocket at {t}"
                        for area, n, t in a.audit_room_splits()])
            new = sorted(set(found) - hull_findings[base_hull.name])
            for f in new:
                print(f"MODULE {mod.name} (on {base_hull.name}): {f}")
                total += 1
    print(f"\n{total} findings")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())

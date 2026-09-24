#!/usr/bin/env python3
"""Scan TGM .dmm files for sofa/couch piece placement.

Modes:
  dump  <files...>  - print every sofa cluster with coords/dir/kind (to learn convention)
  lint  <files...>  - validate clusters against the tg ordering convention
"""
import re
import sys
from collections import defaultdict

SOFA_RE = re.compile(r"^/obj/structure/chair/sofa(?:/(\w+))?(?:/(\w+))?$")
# families whose last path element is the piece kind
KINDS = {"left", "right", "corner", "middle", "solo"}
COLORS = {"brown", "maroon"}  # COLORED_SOFA macro suffixes


def parse_tgm(path):
    keys = {}
    grid = {}  # (x,y,z) -> key
    keylen = 1
    cur_key = None
    cur_atoms = []
    cur_atom = None
    col = None  # (x, z, [rows])
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if cur_key is not None:
                if line == ")":
                    if cur_atom is not None:
                        cur_atoms.append(cur_atom)
                    keys[cur_key] = cur_atoms
                    cur_key, cur_atoms, cur_atom = None, [], None
                elif line.startswith("/"):
                    if cur_atom is not None:
                        cur_atoms.append(cur_atom)
                    cur_atom = line
                    if line.endswith(")"):  # last atom shares the close paren
                        body, _, _ = cur_atom.rpartition(")")
                        cur_atoms.append(body)
                        keys[cur_key] = cur_atoms
                        cur_key, cur_atoms, cur_atom = None, [], None
                else:
                    cur_atom = (cur_atom or "") + "\n" + line
                    if line.endswith("})"):
                        cur_atoms.append(cur_atom[:-1])
                        keys[cur_key] = cur_atoms
                        cur_key, cur_atoms, cur_atom = None, [], None
                continue
            if col is not None:
                if line == '"}':
                    x, z, rows = col
                    for i, row in enumerate(rows):
                        y = len(rows) - i
                        for j in range(0, len(row), keylen):
                            grid[(x + j // keylen, y, z)] = row[j:j + keylen]
                    col = None
                else:
                    col[2].append(line)
                continue
            m = re.match(r'^"([^"]+)" = \($', line)
            if m:
                cur_key = m.group(1)
                keylen = len(cur_key)
                continue
            m = re.match(r'^\((\d+),(\d+),(\d+)\) = \{"$', line)
            if m:
                col = (int(m.group(1)), int(m.group(3)), [])
    return keys, grid


def sofa_pieces(keys, grid):
    """yield (x, y, z, family, kind, dir, color)"""
    sofa_keys = {}
    for key, atoms in keys.items():
        for atom in atoms:
            head = atom.split("{")[0].strip().rstrip(",").strip()
            if not head.startswith("/obj/structure/chair/sofa"):
                continue
            parts = head.split("/")[4:]  # after obj/structure/chair/sofa
            color_suffix = ""
            if parts and parts[-1] in COLORS:
                color_suffix = parts[-1]
                parts = parts[:-1]
            kind = "base"
            family = "sofa"
            if parts and parts[-1] in KINDS:
                kind = parts[-1]
                family = "/".join(["sofa"] + parts[:-1]) or "sofa"
            elif parts:
                family = "/".join(["sofa"] + parts)
            family += ("/" + color_suffix) if color_suffix else ""
            # corp/bench/bamboo/tram bare types ARE the middle piece (they
            # override icon_state; no /middle subtype exists). Only the plain
            # /obj/structure/chair/sofa base renders as "error".
            if kind == "base" and family != "sofa":
                kind = "middle"
            d = 2
            dm = re.search(r"\bdir = (\d+)", atom)
            if dm:
                d = int(dm.group(1))
            cm = re.search(r'color = "([^"]+)"', atom)
            color = cm.group(1) if cm else ""
            sofa_keys.setdefault(key, []).append((family, kind, d, color))
    for (x, y, z), key in grid.items():
        for family, kind, d, color in sofa_keys.get(key, ()):
            yield (x, y, z, family, kind, d, color)


def clusters(pieces):
    """group orthogonally-adjacent pieces of same family"""
    by_pos = defaultdict(list)
    for p in pieces:
        by_pos[(p[0], p[1], p[2])].append(p)
    seen = set()
    out = []
    for pos in by_pos:
        if pos in seen:
            continue
        stack = [pos]
        seen.add(pos)
        cl = []
        while stack:
            cur = stack.pop()
            cl.extend(by_pos[cur])
            x, y, z = cur
            for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                np = (nx, ny, z)
                if np in by_pos and np not in seen:
                    seen.add(np)
                    stack.append(np)
        out.append(sorted(cl))
    return out


DIRNAME = {1: "N", 2: "S", 4: "E", 8: "W", 5: "NE", 6: "SE", 9: "NW", 10: "SW"}


def dump(files):
    for f in files:
        keys, grid = parse_tgm(f)
        cls = clusters(list(sofa_pieces(keys, grid)))
        if not cls:
            continue
        print(f"== {f}")
        for cl in cls:
            desc = ", ".join(
                f"({x},{y})z{z} {family}:{kind} dir={DIRNAME.get(d, d)}"
                for x, y, z, family, kind, d, color in cl)
            print(f"  [{len(cl)}] {desc}")


def lint(files):
    bad = 0
    for f in files:
        keys, grid = parse_tgm(f)
        pieces = list(sofa_pieces(keys, grid))
        for cl in clusters(pieces):
            # Back-to-back booths: opposite-facing runs touch but are separate
            # sofas. Split cornerless clusters by dir (corner clusters keep the
            # merged, order-unchecked path).
            if any(p[4] == "corner" for p in cl):
                groups = [cl]
            else:
                groups = []
                for d in {p[5] for p in cl}:
                    groups.extend(clusters([p for p in cl if p[5] == d]))
            for grp in groups:
                for p in check_cluster(grp):
                    bad += 1
                    print(f"{f}: {p}")
    if not bad:
        print("clean")
    return bad


# ---- convention encoding (filled in after studying upstream) ----
# For a run of sofa pieces all facing `dir`:
#   dir S (2): horizontal; LEFT end at min x?  (TBD)
# Encoded as: axis per dir, and which end (min/max coord) is 'left'.
# Verified on MetaStation 2026-07-23: ends are named from the SOFA'S OWN
# perspective facing `dir`. dir=S: left@max-x; dir=N: left@min-x;
# dir=E: left@max-y; dir=W: left@min-y.
CONV = {
    2: ("x", False),  # S: left at max x
    1: ("x", True),   # N: left at min x
    4: ("y", False),  # E: left at max y
    8: ("y", True),   # W: left at min y
}


def check_cluster(cl):
    problems = []
    if len(cl) == 1:
        x, y, z, family, kind, d, color = cl[0]
        if kind in ("left", "right", "middle", "base"):
            problems.append(
                f"LONE {family}:{kind} at ({x},{y}) dir={DIRNAME.get(d,d)}"
                " - end/middle piece with no adjacent partner")
        return problems
    kinds = [p[4] for p in cl]
    if "base" in kinds:
        problems.append(
            f"BASE-TYPE sofa (icon_state=error) in cluster at "
            f"({cl[0][0]},{cl[0][1]})")
    dirs = {p[5] for p in cl}
    if "corner" not in kinds and len(dirs) > 1:
        problems.append(
            f"MIXED dirs {sorted(dirs)} in cornerless cluster at ({cl[0][0]},{cl[0][1]})")
    # straight cornerless run: validate ends/order if convention known
    if "corner" not in kinds and len(dirs) == 1 and CONV:
        d = dirs.pop()
        if d in CONV:
            axis, left_at_min = CONV[d]
            coord = 0 if axis == "x" else 1
            other = 1 - coord
            if len({p[other] for p in cl}) > 1:
                problems.append(
                    f"BENT run without corner at ({cl[0][0]},{cl[0][1]})")
                return problems
            run = sorted(cl, key=lambda p: p[coord])
            expect_first = "left" if left_at_min else "right"
            expect_last = "right" if left_at_min else "left"
            if run[0][4] != expect_first:
                problems.append(
                    f"WRONG END ORDER at ({run[0][0]},{run[0][1]}) dir={DIRNAME.get(d,d)}: "
                    f"{axis}-min end is {run[0][4]}, expected {expect_first}")
            if run[-1][4] != expect_last:
                problems.append(
                    f"WRONG END ORDER at ({run[-1][0]},{run[-1][1]}) dir={DIRNAME.get(d,d)}: "
                    f"{axis}-max end is {run[-1][4]}, expected {expect_last}")
            for p in run[1:-1]:
                if p[4] != "middle":
                    problems.append(
                        f"NON-MIDDLE interior piece {p[4]} at ({p[0]},{p[1]})")
    return problems


if __name__ == "__main__":
    mode = sys.argv[1]
    files = sys.argv[2:]
    if mode == "dump":
        dump(files)
    else:
        sys.exit(1 if lint(files) else 0)

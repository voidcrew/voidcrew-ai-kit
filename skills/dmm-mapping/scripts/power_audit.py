"""Audit SS13 ship .dmm power wiring.

Models tg's current cable rules:
  - cables link to adjacent cables sharing a cable_layer bitflag
  - the SMES <-> its own terminal link is deliberately severed
  - an APC draws from a cable on ITS OWN turf (auto-made terminal)
  - an SMES outputs to the cable on its own turf, and takes input from a
    terminal on an adjacent turf whose dir points back at the SMES
Usage: python power_audit.py <dmm> [<dmm> ...]
"""
import sys, os, re
from collections import defaultdict

_d = os.getcwd()
while True:
    _c = os.path.join(_d, 'tools', 'mapmerge2')
    if os.path.isdir(_c):
        sys.path.insert(0, _c); break
    _p = os.path.dirname(_d)
    if _p == _d: sys.exit("run from inside the repo")
    _d = _p
import dmm as dmmlib

N, S, E, W = 1, 2, 4, 8
DIRS = {N: (0, 1), S: (0, -1), E: (1, 0), W: (-1, 0)}
REV = {N: S, S: N, E: W, W: E}

CABLE = re.compile(r'^/obj/structure/cable(/layer(?P<n>\d))?')
# things that put power INTO a net on their own turf
SOURCE = re.compile(r'^/obj/machinery/power/(port_gen|rtg|generator|supermatter|thermoelectric|'
                    r'solar|energy_accumulator|reactor)')
# power machines that only DRAW from a net
LOAD = re.compile(r'^/obj/machinery/power/(shuttle_engine|emitter|turret|gravity)')

def var_of(atom, name):
    m = re.search(r'\{(.*)\}', atom, re.S)
    if not m: return None
    body = m.group(1)
    mm = re.search(r'\b' + name + r'\s*=\s*([^;\}]+)', body)
    return mm.group(1).strip() if mm else None

def base(atom): return atom.split('{')[0]

def layers_of(atom):
    m = CABLE.match(atom)
    if not m: return 0
    explicit = var_of(atom, 'cable_layer')
    if explicit:
        try: return int(explicit)
        except ValueError:
            return {'"1"': 1, '"2"': 2, '"4"': 4}.get(explicit, 2)
    n = m.group('n')
    return {'1': 1, '3': 4}.get(n, 2)

def dir_of(atom, default=2):
    d = var_of(atom, 'dir')
    try: return int(d)
    except (TypeError, ValueError): return default

def audit(path):
    m = dmmlib.DMM.from_file(path)
    tiles = {}
    for coord, key in m.grid.items():
        tiles[coord] = m.dictionary[key]

    cables = defaultdict(int)      # coord -> layer mask
    apcs = defaultdict(list)       # coord -> [atom]
    smeses = {}                    # coord -> atom
    terminals = defaultdict(list)  # coord -> [dir]
    sources = defaultdict(list)    # coord -> [name]
    loads = defaultdict(list)      # coord -> [name]
    areas = {}                     # coord -> area path
    lights = defaultdict(int)
    machines = defaultdict(int)

    for coord, tile in tiles.items():
        for atom in tile:
            b = base(atom)
            if b.startswith('/area'):
                areas[coord] = b
            elif CABLE.match(b):
                cables[coord] |= layers_of(atom)
            elif b.startswith('/obj/machinery/power/apc'):
                apcs[coord].append(atom)
            elif b.startswith('/obj/machinery/power/smes'):
                smeses[coord] = atom
            elif b == '/obj/machinery/power/terminal':
                terminals[coord].append(dir_of(atom))
            elif SOURCE.match(b):
                sources[coord].append(b)
            elif LOAD.match(b):
                loads[coord].append(b)
            elif b.startswith('/obj/machinery/light'):
                lights[coord] += 1
            elif b.startswith('/obj/machinery'):
                machines[coord] += 1

    # --- powernet union-find over cable turfs ---
    parent = {}
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb

    for c in cables: parent[c] = c
    for c, mask in cables.items():
        x, y, z = c
        for d, (dx, dy) in DIRS.items():
            nb = (x + dx, y + dy, z)
            if nb not in cables or not (cables[nb] & mask):
                continue
            # sever smes <-> its own terminal
            if c in smeses and nb in terminals: continue
            if c in terminals and nb in smeses: continue
            union(c, nb)

    nets = defaultdict(set)
    for c in cables: nets[find(c)].add(c)

    def netid(coord): return find(coord) if coord in cables else None

    net_sources = defaultdict(list)
    for c, snames in sources.items():
        if c in cables: net_sources[find(c)].extend(snames)
    # smes output feeds the net under itself, if its input side is alive
    smes_info = {}
    for c, atom in smeses.items():
        x, y, z = c
        term = None
        for d, (dx, dy) in DIRS.items():
            nb = (x + dx, y + dy, z)
            for td in terminals.get(nb, []):
                if td == REV[d]:
                    term = nb; break
            if term: break
        smes_info[c] = (term, netid(c), netid(term) if term else None)

    print(f"\n{'='*78}\n{os.path.basename(path)}\n{'='*78}")
    print(f"cable turfs {len(cables)}  nets {len(nets)}  apcs {sum(len(v) for v in apcs.values())}  "
          f"smes {len(smeses)}  gens {sum(len(v) for v in sources.values())}")

    # which nets are energised (directly or via an smes fed by an energised net)
    live = set(net_sources)
    changed = True
    while changed:
        changed = False
        for c, (term, onet, inet) in smes_info.items():
            if term and inet in live and onet is not None and onet not in live:
                live.add(onet); changed = True

    names = {}
    for i, r in enumerate(sorted(nets, key=lambda k: -len(nets[k]))):
        names[r] = f"NET{i+1}"
    def nn(coord):
        return names[find(coord)] if coord in cables else "-none-"

    print("\n-- nets --")
    for r in sorted(nets, key=lambda k: -len(nets[k])):
        sm_out = [c for c in smeses if find(c) == r]
        sm_in = [c for c in terminals if c in cables and find(c) == r
                 and any((c[0]+dx, c[1]+dy, c[2]) in smeses for dx, dy in DIRS.values())]
        gen = [g for c in sources if c in cables and find(c) == r for g in sources[c]]
        ap = [c for c in apcs if c in cables and find(c) == r]
        ld = [g for c in loads if c in cables and find(c) == r for g in loads[c]]
        print(f"  {names[r]:5} tiles={len(nets[r]):4}  gens={len(gen):2}  "
              f"smes_out={len(sm_out)}  smes_in_term={len(sm_in)}  apcs={len(ap):2}  loads={len(ld)}")

    print("\n-- SMES --")
    for c in sorted(smeses):
        term, onet, inet = smes_info[c]
        tag = []
        if not term: tag.append("!! NO INPUT TERMINAL -> spawns BROKEN, outputs nothing")
        if onet is None: tag.append("!! no cable under it -> output goes nowhere")
        elif onet not in live and term: tag.append("output net has no upstream source")
        if term and inet is None: tag.append("!! input terminal has no cable")
        elif term and inet not in live: tag.append("input net has no generator")
        innm = names[inet] if inet else '-none-'
        print(f"  ({c[0]},{c[1]},{c[2]}) {areas.get(c,'?')}"
              f"  out={nn(c)} in={innm}  {' | '.join(tag) or 'ok'}")

    print("\n-- generators --")
    for c in sorted(sources):
        for nme in sources[c]:
            print(f"  ({c[0]},{c[1]},{c[2]}) {nme}  net={nn(c)}"
                  f"  {areas.get(c,'?')}")

    print("\n-- APCs --")
    per_area = defaultdict(list)
    for c in sorted(apcs):
        for a in apcs[c]:
            per_area[areas.get(c, '?')].append(c)
            net = netid(c)
            if net is None:
                st = "!! NO CABLE ON APC TURF -> cell never charges"
            elif net not in live:
                st = f"!! {names[net]} is DEAD (no source reaches it)"
            else:
                st = "ok"
            print(f"  ({c[0]},{c[1]},{c[2]}) {areas.get(c,'?'):55} {nn(c):6} {st}")

    print("\n-- areas --")
    all_areas = defaultdict(int)
    for c, a in areas.items(): all_areas[a] += 1
    for a in sorted(all_areas):
        n = len(per_area.get(a, []))
        need = sum(lights[c] + machines[c] for c, ar in areas.items() if ar == a)
        if n == 0 and need:
            print(f"  !! NO APC: {a:55} tiles={all_areas[a]:4} powered-objs={need}")
        elif n > 1:
            print(f"  !! {n} APCs: {a:55} {per_area[a]}")

for p in sys.argv[1:]:
    audit(p)

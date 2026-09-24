"""ASCII dump of power infrastructure over a region of a .dmm."""
import sys, os, re
_d = os.getcwd()
while True:
    _c = os.path.join(_d, 'tools', 'mapmerge2')
    if os.path.isdir(_c):
        sys.path.insert(0, _c); break
    _d = os.path.dirname(_d)
import dmm as dmmlib

path, x1, y1, x2, y2 = sys.argv[1], *map(int, sys.argv[2:6])
m = dmmlib.DMM.from_file(path)
g = {}
for coord, key in m.grid.items():
    if coord[2] != 1: continue
    g[(coord[0], coord[1])] = m.dictionary[key]

def sym(t):
    b = [a.split('{')[0] for a in t]
    has = lambda p: any(x.startswith(p) for x in b)
    cab = has('/obj/structure/cable')
    if has('/obj/machinery/power/smes'):   return 'S' if cab else 's'
    if has('/obj/machinery/power/terminal'): return 'T' if cab else 't'
    if has('/obj/machinery/power/apc'):    return 'A' if cab else 'a'
    if has('/obj/machinery/power/port_gen'): return 'G' if cab else 'g'
    if has('/obj/machinery/power/shuttle_engine'): return 'E' if cab else 'e'
    if cab: return '+'
    if has('/turf/closed'): return '#'
    if has('/turf/open/space') or has('/turf/template_noop'): return ' '
    return '.'

print(f"{os.path.basename(path)}  x{x1}-{x2} y{y1}-{y2}")
print('    ' + ''.join(str(x % 10) for x in range(x1, x2 + 1)))
for y in range(y2, y1 - 1, -1):
    print(f"{y:3} " + ''.join(sym(g.get((x, y), [])) for x in range(x1, x2 + 1)))
print("\nS/s smes  T/t terminal  A/a apc  G/g portgen  E/e engine  + cable  # wall  . floor")
print("lowercase = that machine has NO cable on its turf")

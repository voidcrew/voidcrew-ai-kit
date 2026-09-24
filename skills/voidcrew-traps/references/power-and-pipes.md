# Power and pipe traps

Both systems look correct in a render when they are broken. Audit them in source, and on
modular ships audit the assembled hull plus module, not the fragments.

### Pipes link only on matching layer and matching colour

`is_connectable()` requires both sides to face each other, share a `piping_layer` (or one
has `PIPING_ALL_LAYER`), and share a `pipe_color` unless either side is omni grey
(`ATMOS_COLOR_OMNI`) or has `PIPING_ALL_COLORS`. Components (vents, filters, pumps, mixers)
default to omni, so they join any colour. A cyan pipe next to a green one on the same layer
does not merge, which is how parallel lines share a layer. Two atmos objects on the same tile
never link to each other.

Where: `code/modules/atmospherics/machinery/atmosmachinery.dm` (`is_connectable`).

### Smart pipes connect on all four sides; their `dir` is only an editor hint

Every `/obj/machinery/atmospherics/pipe/smart` subtype (simple, manifold, manifold4w) calls
`set_init_directions(null)` at init and gets `ALL_CARDINALS`. It links to every neighbour that
passes the layer and colour rules, whatever its mapped `dir`. Check every face of every smart
pipe for unintended joins. To cross two lines on one tile, use a `bridge_pipe`, which is binary
along its `dir` axis only, with a smart pipe of a different colour for the other axis.

Where: `code/modules/atmospherics/machinery/pipes/smart.dm`.

### Port directions for binary, trinary and unary devices

Trinary (`get_node_connects`): node1 = `REVERSE_DIR(dir)` (input), node2 =
`turn(dir, -90)` (the clockwise side: filtered output, or mixer input 2), node3 = `dir` (rest
output, or mixer output). `flipped` swaps nodes 1 and 3; node 2 stays. A filter does nothing
unless all three nodes are connected. Binary pumps take in on `REVERSE_DIR(dir)` and output on
`dir`. Unary devices (vents, scrubbers, injectors) connect on their `dir` side.

Where: `code/modules/atmospherics/machinery/components/trinary_devices/trinary_devices.dm`,
`.../trinary_devices/filter.dm`.

### A layer manifold joins every layer it faces

`/obj/machinery/atmospherics/pipe/layer_manifold` has `PIPING_ALL_LAYER` and is omni grey,
so each of its two faces connects to every pipe layer on the neighbouring tile. Facing a tile
that carries both supply and scrubbers merges the two ship networks into one. Face it at a
tile with a single line.

Where: `code/modules/atmospherics/machinery/pipes/layermanifold.dm`.

### A vent on the wrong layer is silently dead

A vent or scrubber connects only to the pipe on its own `piping_layer` at its node tile. A
default layer-3 vent above a layer-4 supply main does nothing, and nothing reports it; one
hull flew for years with most of its vents dead this way. `voidcrew_hull_vent_connectivity`
checks hulls.

Where: `code/modules/unit_tests/voidcrew_ship_assembly.dm`.

### A sealed cryo loop fills with CO2

Cryo cells take breath from their pipe network and exhale into it, and nothing removes the
CO2, so a closed loop needs a filter to waste. A filter is a pump between two pipe segments:
its input and output ports must both sit on the same loop (a return path around the filter),
and its side port needs a path to the waste line, usually through a layer manifold that faces
a waste-only tile.

Where: `code/modules/atmospherics/machinery/components/unary_devices/cryo.dm`
(`handle_internal_lifeform`, `assume_air`).

### A cable with a powernet is trusted as-is

`propagate_if_no_network()` and `setup_template_powernets()` skip any cable that already has a
powernet. A partial or sourceless net therefore never heals by itself, while the cable icons
look perfectly joined. On a modular hull, "wired but dead" is powernet state, not a missing
cable: module cables are created after the template's powernet pass (see
ships-and-docking.md), so the voidcrew `dispatch()` deletes the nets on the ship's cables and
propagates again once every module has loaded. Any new rebuild must delete the old nets
first, the same way.

Where: `code/modules/power/cable.dm`, `voidcrew/mapping/shuttles/_shuttle.dm`
(`rebuild_ship_powernets`).

### Shuttle moves rebuild power only after every cable has moved

A cable's connections are its `linked_dirs` bits. On a rotated move `shuttleRotate()` rotates
those bits, and the powernet is rebuilt in `lateShuttleMove()`, which runs after every moved
atom's `afterShuttleMove()`. Rebuilding earlier stalls at the first cable that has not
relinked yet and leaves the grid in pieces. During a move, cuts pass
`rebuild_neighbor_networks = FALSE` so deferred timers do not pin half-built nets, and moves
that abort after preflight call `repair_networks_after_aborted_move()`. Keep all three if you
touch move callbacks, and give any new directional power or pipe state a `shuttleRotate()`.

Where: `code/modules/shuttle/mobile_port/shuttle_move_callbacks.dm`
(`/obj/structure/cable/shuttleRotate`, `/obj/structure/cable/lateShuttleMove`),
`code/modules/shuttle/mobile_port/shuttle_move.dm`, `code/modules/power/cable.dm`
(`cut_cable_from_powernet`).

### Wiring rules a static trace gets wrong

A cable never links an SMES to its own terminal. An SMES outputs onto the cable on its own
tile and takes input from a terminal on an adjacent tile whose `dir` points back at it. An
APC draws from the cable on its own tile through a terminal it makes, and `make_terminal()`
adopts any terminal already on that tile, so never map an APC on an SMES terminal's tile. A
portable generator must be mapped `anchored = 1` or it never joins the net
(`voidcrew_ship_generators_anchored`). A hull needs at least one SMES outputting onto the APC
bus, not only charging from it.

Where: `code/modules/power/cable.dm`, `code/modules/power/apc/apc_power_proc.dm`
(`make_terminal`), `code/modules/unit_tests/voidcrew_ship_assembly.dm`.

### Audit power with `power_audit.py`, before and after any change

The kit's `skills/dmm-mapping/scripts/power_audit.py <dmm>...` models the rules above, finds
every powernet, and flags dead APC nets, SMES without terminals, unanchored generators and
areas with no APC. `power_map.py <dmm> x1 y1 x2 y2` draws an ASCII overlay of one region.
Run it on the hull before and after touching power gear: a terminal that seems to point into
a wall can be feeding a machine behind glass. On modular hulls, run it on the merged hull and
module, because enclosed slots often get their APC or cable run from the module.
`modular_audit.py` pastes modules onto hulls the way the loader does for door and pocket
checks.

Where: `skills/dmm-mapping/scripts/` in the kit.

### The ion engine gauge shows battery charge, but thrust needs live power on the wire

An electric engine's fuel reading is the SMES charge on its net, while a burn draws
`max(avail(), newavail())` from the wire. An SMES with output switched off (an EMP can do it)
shows a full gauge and gives no thrust; the gauge now reads 0 when the wire is dead. For a
"won't thrust" report, check the SMES output, then the ship's `state`, `zone_transitioning`,
`est_thrust` and nebula concealment, which all stop thrust silently.

Where: `voidcrew/modules/shuttle/engine/electric.dm`,
`voidcrew/modules/overmap/code/modules/overmap/ship.dm` (`warn_no_thrust`).

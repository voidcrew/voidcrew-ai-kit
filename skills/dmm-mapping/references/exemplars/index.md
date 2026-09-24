# Exemplar gallery — renders of excellent human-mapped rooms

Each exemplar is a PNG render (READ it as an image) plus the exact `.dmm` source
(crop or whole map) to copy object stacks from. **Workflow**: before dressing a room,
Read the 2-3 exemplars closest to what you're building; after rendering your own map,
put your render next to the exemplar and ask "does mine look hand-made next to this?"
Station crops come from MetaStation (`meta-*`); origin coords are the crop offsets
listed below (for going back to the full map with `map_stats.py crop`).

## Station departments (meta-*.png / .dmm)

- `meta-bar` (crop 126,118) — counter-line public/staff split: checker public floor vs
  wood backroom, one-tile service counter, table sets with pixel-nudged glasses.
- `meta-medbay-lobby` (crop 95,105) — blue trimline ring + center diamond motif, desk
  funnel, wheelchair/bed staging by the door, dept-color gasket at the hall.
- `meta-sm-chamber` (crop 160,145) — concentric containment: SM crystal → radiation
  shutters → hazard-stripe ring → pipework galleries; canisters staged in bays.
- `meta-brig` (crop 90,159) — full security complex: id-linked cell row, entrance
  interlocks, red-tint floor perimeter, courtroom, staff open-plan office.
- `meta-dorms` (crop 135,153) — repeated 3x2 cabins with authored variety (rotating
  floor/poster/dresser), central commons tables, laundry block, garden edge.
- `meta-cargo-dock` (crop 62,141) — conveyor dock edge with poddoors + arrows +
  stand-clear decals, warehouse of `spawner/random` crates (rainbow tiles), QM office.
- `meta-bridge` (crop 97,126) — console arc facing viewport, dark formal tile with
  blue accents, flanking symmetric door pairs, command luxury objects.
- `meta-xenobio` (crop 166,76) — white clean-room ring around dark pen block, hazard
  stripes on every pen threshold, kill-room chute, camera-console nerve center.
- `meta-chapel` (crop 75,57) — dark-tile nave with red accent diamonds, pew rows,
  coffin storage back-of-house, funeral parlor + office as separate registers.
- `meta-library` (crop 73,114) — wood everywhere, bookcase stacks as walls, private
  study room, newscaster corner; quiet = few machines, many soft objects.
- `meta-hydroponics` (crop 127,108) — tray rows under yellow-line decals on
  grass-inset grid floor, service counter to hall, back corridor kitchen link.
- `meta-kitchen` (crop 134,116) — checker floor, appliance wall run, coldroom with
  freezer floor + livestock, counter window to bar; grime on traffic path only.
- `meta-detective` (crop 116,156) — personality room: dark wood + carpet, filing
  cabinets, corkboard, bottle-and-glass table set, noir posters.
- `meta-captain` (crop 113,126) — luxury-by-objects: wood floor, four-poster area,
  private bathroom block, trophy displays; red/blue formal pipes hall outside.
- `meta-atmos-pumps` (crop 153,121) — color-coded visible pipe galleries, labeled
  canister rows (color groups), wrench/meter clutter, tan-cornered floor grid.
- `meta-maint` (crop 130,76) — the loot economy: rainbow `spawner/random` tiles every
  few steps, exposed red/blue pipes, grime + broken floors, an abandoned lab pocket.

## Whole small maps (ruin-* / shuttle-*)

- `ruin-tradepost` — wasteland retail grammar: fenced compound, corpse-and-blood
  vignette rows, caged shop shelving, generator room, terrain apron all around.
- `ruin-diner` — themed space ruin: checker diner floor + red booth benches + stool
  counter line, restrooms wing, freezer, roadside sign on asteroid apron; theme read
  instantly from silhouette + palette alone.
- `ruin-seed-vault` — lavaland set-piece: central blue-glass vault chamber ringed by
  planters, botany lab wing, greenhouse pockets; loot (seeds) lives at the guarded
  center — loot-with-guardian gradient.
- `ruin-ice-lodge` — dereliction/story masterclass: cozy wood lodge recipe fully
  furnished FIRST, then massacre overlay (blood trails along paths, DEAD markers,
  scattered gifts), outdoor trails + trees as dressed apron. The five-part scene
  formula, everywhere.
- `shuttle-emergency-meta` — seating grid with luggage lockers between chair banks,
  blue accent walkway, cockpit rail split, brig corner + medbay corner as
  self-contained mini-kits.

## Refreshing / adding exemplars

Crop from the source station map, render, eyeball, copy PNG + crop .dmm here:
```
python map_stats.py crop _maps/map_files/MetaStation/MetaStation.dmm out.dmm x1,y1 x2,y2
python dmm_tools.py minimap out.dmm
```
Keep names `<source>-<subject>.png/.dmm` and add a caption line above.

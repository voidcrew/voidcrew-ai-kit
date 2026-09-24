# Map design studies — index and universal rules

Cookbook docs distilled from human-made maps (2026-07): every MetaStation department,
plus tg shuttles, tg space/lavaland/ice ruins, voidcrew wasteland ruins, maintenance
tunnels, and Delta/IceBox layout contrasts. Read only the docs matching what you're
building; read THIS file always. Pair with `density-rubric.md` (numeric targets —
station band AND small-maps bands) and `decoration-palette.md`.

Also in this directory:
- `exemplars/index.md` — ~21 rendered PNGs of the best rooms + their .dmm source;
  READ the relevant images before dressing, compare your render against them after.
- `kits/index.md` — 9 verified paste-ready ascii2dmm kits (counter, cell, airlock
  chain, dock edge, trio, vignette...). Copy stacks, don't re-derive.
- `theming-palettes.md` — 8 pre-built theme registers (floor+wall+light+clutter);
  pick one in the concept brief.
- `study-lighting.md` — fixture vocabulary + rules; pair with `map_stats.py lightmap`.
- `study-themed-setpieces.md` — wizard den, virtual domains, nukie base, away
  missions: how tg's most authored small maps commit to a theme.

## Universal rules (appeared independently in nearly every department)

1. **Infrastructure trio under everything**: cable + `manifold4w/supply/hidden/layer4` +
   `manifold4w/scrubbers/hidden/layer2` on nearly every serviced tile (maint drops
   scrubbers). One vent_pump + one vent_scrubber per room. Doors add firedoor +
   access mapping_helpers. Rooms are literally built from 2-3 canonical stacks.
2. **Wall-gear kit, one per room, one per wall**: APC (tile always has cable), airalarm,
   firealarm, camera (c_tag'd), intercom, light_switch by the door, extinguisher near
   exits — deliberately spread across different walls; no bare wall run >4 tiles.
   Multiple wall items share a tile via pixel offsets (second item at ±32 or -34).
3. **Decals are grammar, not decoration**: `delivery` under bolted machines, `bot` under
   racks/canisters/trays, `stripes/line` facing the walkway around machine rows,
   `caution/stand_clear` under poddoors, dept-color `tile/*/half|anticorner/contrasted`
   under wall furniture, `fourcorners` under doors and "formal" dark-tile rooms,
   trimline rings one tile inside walls, siding sealing every floor-material change,
   dirt only on staff-traffic paths.
4. **Department color bleeds one tile into the public hallway** at its doors; thresholds
   between zones are dark-tile firedoor "gasket" strips with paired stripes.
5. **Lighting encodes mood**: wall tubes = work, floor lamps = lounge, `light/small` =
   closet/cell/grim, cold-temp = medical/server, dim/broken = maint/warehouse.
6. **Floor material is the register**: iron = work, white = clean, dark = formal/staging,
   wood/carpet = domestic/status, freezer = wet, engine floor = containment/holodeck,
   plating = back-of-house. Max 2-3 turf types per room.
7. **Service counter is one tile**: reinforced table + public windoor + staff-access
   door/brigdoor + preopen shutter + desk bell (pixel-nudged), queue decals outside.
8. **Randomness is authored**: loot via `spawner/random/*` (armory racks, warehouse
   crates, maint clutter), never literal items; variety-within-template for repeated
   rooms (dorm cells rotate floor/closet/accent); gag/flavor objects ~1 per room,
   often renamed stock objects.
9. **Containment = layered skin**: window + preopen poddoor same tile (shared id),
   windoor interlocks in series, button kiosk outside, camera per cell. Secure zones
   put ALL security at the entrance; interiors stay free-flowing.
10. **Table items get pixel scatter** (~1 nudged atom per 10 tiles) and come in small
    thematic sets (three meson glasses, folder+pen, rag+bottle).

## Universal rules from the small-map studies (each seen independently in 3+ of the 2026-07 studies)

11. **The infrastructure trio is station-only.** Short-hop shuttles and ruins have NO
    cable/pipe network (unpowered vendors, `/lit` turf variants, no APC); crewed ships
    get a supply-only pipe skeleton + one 6-tile engineering room. Small maps earn
    density through furnishing, decals, and clutter instead.
12. **A ruin's true boundary is its area, not its walls.** Every good ruin embeds a
    2+ tile apron of dressed native terrain/debris inside the template (`template_noop`
    trims the blob): worn-trail turfs, fences with cut segments, lattice-and-shard
    debris, yard junk. Interiors get `/area/ruin/*`; apron tiles keep the planet/space
    area so the biome shows through.
13. **The five-part scene formula**: corpse/remains + directional decal trail leading
    to it + spent tool or weapon (empty gun, casings, shards) + one fluff paper placed
    ON the body or machine + the culprit, dead or alive. ~6 atoms per vignette, items
    pixel-nudged.
14. **Loot sits with its guardian.** Free amenities (O2, GPS) at the skin; mid loot in
    the open inside the danger zone; the signature item shares a tile (or 0-2 tiles)
    with the trap/mob/nest. Signature loot is always literal; bulk loot ~50/50
    spawners. Wasteland loot is almost entirely hand-placed.
15. **Dereliction and habitation are overlays on the same complete recipe.** Furnish
    the room fully first, then swap the register: lived-in = lit fire, food sets,
    ghost-role spawner; derelict = dirt on ~1/3 of tiles, broken/dim/diegetic light
    (glowshrooms, marker beacons), rust wall variants, `broken_floor`/`burnt_floor`
    helpers, apc `no_charge`/`worn_out` helpers.
16. **Every skin penetration is a full chain.** Pressure or weather boundaries get
    paired external airlocks + `cyclelink_helper` (or `cyclelink_helper_multi` with a
    `cycle_id`), on bare plating, with survival gear racked just inside — whether it's
    a space ruin entrance, an ice-planet surface exit, or a virology decon anteroom.

## Small-map & cross-station docs

- `study-shuttles.md` — footprint budgets per size class, cockpit/engine/seating kits, thruster & docking-port grammar, no-infrastructure rule, flavor differentiation
- `study-ruins-tg.md` — space + lavaland/ice ruins: silhouette checklist, vacuum/terrain edge kits, no-NPC storytelling formula, loot-gating ladder, rock-as-wall
- `study-ruins-wasteland.md` — buildings in wasteland terrain: fence/barricade perimeter kits, terrain aprons, worn trails, trader/retail grammar, corpse tableaux, faction-tagged guards
- `study-maintenance.md` — the random-spawner loot economy table, grime/broken-floor language, tunnel topology and dept back doors, minimum-viable-maint recipe
- `study-delta-icebox-deltas.md` — Delta's ring-plan + wide-hall dressing + detached virology outpost template; IceBox's outdoor-cold skin gradient + multi-z service stacking
- `study-ships.md` — voidcrew ships: router into the ship-studies corpus in the kit vault (`$env:VOIDCREW_KIT\vault\ship-studies\` — tone-kit registers, M1-M9 anatomy checklist, systems matrix, per-hull exemplars) + ship registration facts. Read FIRST for any ship build.

## Per-department docs

- `study-meta-bar.md` — counter-line public/staff split, wood-siding grammar, dirt-by-traffic, lounge proportions (public = 2x staff)
- `study-meta-medbay.md` — trimline ring system, lobby-funnel-spine layout, window+shutter walls, dept gaskets
- `study-meta-engineering.md` — infrastructure trio, SM chamber template (concentric), industrial dressing, stripes edging
- `study-meta-atmos.md` — visible pipe color code, monitored gas chamber triplet, filter gallery, minimal 7x5 ship atmos room
- `study-meta-cargo.md` — dock edge (poddoor+conveyor+stripes), crate/warehouse spawner mix, service desk, mulebot lane
- `study-meta-science.md` — purple siding+trimline halls, shuttered counters, server room, ordnance hazard grammar
- `study-meta-xenobio.md` — containment pen kit + minimal 4x3 ship pen, kill room, cytology wet lab
- `study-meta-security.md` — id-linked brig cell kit, entrance interlocks, armory spawner racks, detective-office personality
- `study-meta-prison.md` — sealed living enclave (security at the skin), minimal-viable-enclave checklist — hermit/cult ruin template
- `study-meta-command.md` — bridge console arc (ship cockpit template), luxury-by-objects, HoP one-tile desk
- `study-meta-dorms.md` — 3x2 dorm cabin kit with authored variety, bathroom wet block, locker two-tone
- `study-meta-recreation.md` — gym/rec accent-color zoning, holodeck pattern, sparring ring
- `study-meta-service-rooms.md` — chapel/library/hydro/theater moods + the 12-technique theming checklist (read for ANY themed ruin)

# Kilo conversion — phase-4 modular shakedown notes

First ship converted to the phase-4 modular standard (2026-07-22, uncommitted on
`antag-dispersal`). This doc is the pipeline record for the ladder: what shipped,
the contract decisions that Meta/Osprey/scarab-uplift should inherit, and the traps
found. Companion study: [[kilo]] (pre-conversion state). Binding standard:
[[anatomy-checklist]].

## What shipped

**Code (compiles clean, 0 errors):**
- `job_slots_add` on `/datum/ship_upgrade_module` — a module's job definitions merge
  into the ship's job list at launch. Implemented as *one* assembly pass:
  `setup_from_template` concatenates theme (or template) definitions + effective-module
  definitions, then calls `assemble_job_slots_from_list` once, so the captain stays
  entry #1 and supervisor wiring is untouched. Effective module per slot = player
  selection, else the slot's default (`get_module_job_definitions` in
  `_ship_upgrades.dm` mirrors the loader exactly).
- `create_ship` now stores `upgrade_selections`/`theme` on the ship **before**
  `setup_from_template` (job merge needs them) and falls back to the **default theme**
  when a themed ship is spawned themeless (roundstart list, admin Spawn Specific
  Ship). Side effect: roundstart scarab, previously themeless (= empty job slots and
  failed `_medical.dmm` lookups → empty slots), now genuinely loads as the Hospital
  variant.
- `assemble_job_slots()` on the template falls back to the default theme's jobs, so
  `map_check`/roundstart prefs work for themed ships.

**Ship:** template `suffix = "kilo_a"`, `has_upgrade_slots`, 3 slots, 3 themes.
`ship_kilo.dmm` deleted (replaced by `ship_kilo_a/b/c.dmm`); themes+modules in
`voidcrew/modules/ship_upgrades/ships/kilo.dm` (dme'd).

| Theme (id) | Cost | Hull | Register ([[tone-kit]]) | Crew (base slots) |
|---|---|---|---|---|
| Dust Hauler (`tramp`), default | free | kilo_a | Tramp-freighter grime | 7 (Cpt/Foreman/Eng/2 Miner/2 Deckhand, western) |
| Saloon (`saloon`) | TRADE 1 | kilo_b | Frontier saloon pocket | 7 (adds Barkeep, −1 miner) |
| Scrapheap (`junk`) | MISC 1 | kilo_c | Junk-warren scav | 8 (plain outfits, 2 Eng, Scavengers) |

| Slot | Pocket | Type | Modules (default first) |
|---|---|---|---|
| `kilo_service` | cafe box x9-12 y2-5 (4×4) | enclosed, own area | Galley (free) · Hydroponics **+Botanist** (TRADE 1) · Surgical Suite **+Ship's Doctor** (MISC 1) · Saloon Bar (TRADE 1) |
| `kilo_dock` | mining strip x5-7 y10-11 (3×2) | open, in Mining Dock | Mining Prep (free) · Ore Refinery (TRADE 1) |
| `kilo_hold` | cargo east x12-14 y7-9 (7 tiles) | open, in Cargo | Freight Stowage (free) · Salvage Bay (COMBAT 1) · Secure Stowage (MISC 1) |

11 module dmms: 9 unthemed bases + 2 reskins (`galley_saloon`, `galley_junk` — the
default module is the visible one; everything else falls back). All built via
ascii2dmm; plans in the external `tg-tools` repo (`ascii2dmm/kilo/`). Legend stacks canonized in the
skill kit `references/kits/ship-modular-slot.toml`.

**Hull fixes rolled into the split** (from the [[kilo]] defect list): 3 cryopods
(was 1/9 slots; Bunk B bed + washing machine became pods — console still stacked on
pod (14,6), now a permanent-hull pattern), conveyor switches added for both ramp
lanes (belts had none), `whiteship_*` ids → `kilo_windows`/`kilo_bay`, dead
`whiteship_bridge` button deleted, "Blas Door" typos, both mislabeled "Captain's
Quarters" doors renamed, turret panel no longer defaults to lethal, maurice
relocated out of the dock pocket. Doctors dropped from the base roster — the
Surgical Suite module adds the job WITH its facility (the anatomy SHOULD-rule,
mechanized).

## The contract (Meta and the ladder inherit this)

1. **Bare hull flies.** All M1-M9 systems permanent: helm, docking spine, engine
   column + SMES bay + PACMAN + air source, west airlock, cryopods, and APC/air
   alarm/vent/scrubber for every *permanent* room. Slot pockets are bare plating.
   Verified: empty-slot hulls a/b/c lint with only study-documented false positives.
2. **Enclosed vs open pockets.** An enclosed slot room gets its own `/area`
   (module APC/alarm bind to it); every module for it ships APC + air alarm + vent +
   scrubber. An open pocket inside a hull room keeps the hull's APC/alarm — modules
   there must NOT add an APC (one APC per area). Kilo has one enclosed (service) and
   two open (dock, hold) as the worked examples.
3. **Boundary stubs.** Enclosed-slot doors carry cable + supply(L4) + scrubber(L2)
   on the door tile, assigned to the powered *neighbor* area so doors work with the
   slot empty. Open pockets publish trunk-adjacent stub tiles instead. Service has
   three stubs (bridge W, cargo N, dorms E).
4. **Never let a pocket sever a hull trunk.** The kilo cargo pocket originally cut
   BOTH the west-ship supply line and the west↔engineering cable trunk (west ship
   unpowered + unfed with the slot empty). Fix pattern: reroute on permanent tiles,
   under walls where needed — cable along cargo y10 + a cable/supply/scrub umbilical
   under the (15,10) wall. **Audit pipe/cable continuity on the empty hull, not the
   loaded one** — the loaded composite hides the severance.
5. **Marker/connector convention:** slot marker on the pocket's SW corner tile;
   module connector on the module's SW tile; module dmms use `/area/template_noop`
   everywhere + `/turf/template_noop` for tiles they must not touch (hold uses this
   for the two in-pocket wall tiles).
6. **Module job slots:** `job_slots_add` on the module datum, same list-of-lists
   format as theme `job_slots`; say the job in `desc` (the selector UI shows only
   text). A module that adds a job adds its facility.
7. **Reskin budget:** author unthemed bases; reskin only the default module per
   enclosed slot (it's the one that defines the theme's room). 11 files vs scarab's
   30 for comparable coverage.

## Verification pipeline (all gates run)

- Per-dmm: dmm-tools render + `map_stats.py` stats/lint + lightmap. Loaded tramp
  hull: 100% well-lit (register-correct "painted dinge"); junk hull: 61% lit / 17%
  dark (register-correct shadowed age).
- **Composite lint** — the new gate this conversion added: a script pastes module
  dmms onto the hull at slot offsets (simulating the loader) and lints the loaded
  ship. Caught two real module defects the per-fragment lint missed: hydroponics and
  saloon-bar both blocked the bridge-door lane at (9,3); hydro's aisle was split into
  two disconnected walk-islands. Scripts (local, not in the repo): `kilo_convert.py` (hulls a/b/c
  are *generated* from ship_kilo.dmm by transform — rerunnable) and
  `kilo_composite.py`.
- Theme × module matrix: 3 themes × 9 modules all resolve (2 themed hits, else base
  fallback) — verified by filename convention against `get_themed_filename`.
- Compile ×3 during the build; headless smoke test at the end.

## Traps found (new knowledge)

- **mapmerge2 `remove_unused_keys()` crashes** with no args (py3 `dict_keys.remove`);
  prune manually (`del m.dictionary[k]` for keys not in `set(m.grid.values())`).
- **`/obj/machinery/vending/boozeomat/all_access` does not exist in code** but is
  mapped on 7 fleet hulls (kilo, others) — ships load at runtime, so the vendor
  silently fails to spawn per-tile. Fleet-wide cleanup candidate for phase-5. Use
  plain `/obj/machinery/vending/boozeomat`.
- **APC mounts break when you open walls.** The first cryo-bay design removed the
  (15,5) wall the dorms APC hangs on — lint caught it. Redesign kept original
  doors/walls and put pod #3 in the locker row instead (smaller diff won).
- Unary vents/scrubbers: `dir` points AT the connecting pipe; a supply-net vent and
  scrub-net scrubber can share one tile (different layers) — the cryopod-tile
  pattern, reused for hull coverage drops.
- 4×4 enclosed modules saturate around 7 dense objects; plan the walk lanes (all
  door lanes + one connected aisle) before placing machinery, or the lint will do
  it for you.

## Quality pass (2026-07-22 late night, user-directed)

User verdict on v1: themes too weak (saloon/junk barely changed the hull), module
furniture blocked things, modules too similar. Everything below is the v2 response
and **extends the contract** for Meta and the ladder.

**Fourth theme — "Factory Fresh" (`clean`, kilo_d, TRADE 1).** Full-feel transform,
not a re-dress: every cleanable decal / debris item / maint+trash spawner stripped
(115 atoms), crew floors to `iron/white` + engineering to `iron/dark` (70 tiles),
captain's suite full carpet, broken bridge consoles replaced with working
security(ntms)+crew monitors, collapsed table rebuilt, lore note → refit
certificate, contraband → official posters, cowboy gear → laceups, migos → corgi
"Quarterly" (bridge) + cleanbot "Buffer" (mining dock), kirbyplants. Corporate job
names (Site Overseer / Systems Engineer / Extraction Specialist / Junior
Associate). Galley reskin `kilo_service_galley_clean.dmm`: coffee vendor +
coffeemaker, blue trim, reinforced counters.

**Saloon/junk turned up.** b: piano on a wood stage in the cargo rack corner,
fermenting barrel + keg brewing corner, swinging `mineral_door/wood` on both bunk
rooms (firedoors intact), wood locker row + corridor, whiskey nightcap. c: 8 broken
+ 3 burnt floor helpers, dead `light/broken` fixtures where lights were stripped,
broken grille + rods, oil, mice "Gnaw" and "Sprocket".

**Module layout contract v2** (the accessibility rules v1 lacked):
1. **Perimeter rule (enclosed slots):** dense furniture only on wall-backed tiles;
   the 2x2 centre and every door lane stay open. v1 put tables/tanks/freezers in
   the centre of a 4x4 room.
2. **Dock rule:** (7,11) stays OPEN — v1 modules entombed the hull's emergency
   table at (8,11) (its wrench + oxygen were unreachable with refinery loaded) and
   walled the window row. Only (5,11)+(6,11) take furniture, tall stuff at (5,11).
3. **Hold rule:** the y9 row is a marked corridor (bot/warning decals), kept 100%
   open; furniture only on (13,8)/(14,8)/(12,7) which back onto hull walls. v1
   vault put a secure crate in the cargo→engineering lane.
4. **Grime belongs to the theme, not the kit:** shared dock/hold/hydro modules
   carry zero cleanable decals (v1's blood/dirt rode onto the clean hull). Theme
   grime lives in the hull + the per-theme galley reskins. Refinery keeps ash —
   industrial residue is its identity, not dirt.
5. **Per-module floor identity** so options read at a glance: hydro = grass strip
   under trays; surgery = smooth_large white theatre + blue; saloon bar = all wood
   + 3-tile counter with barkeep pocket; refinery = iron/dark + ash + ore scatter;
   salvage = dark + hazard trim; vault = dark + red delivery markings; freight =
   plating + box decals. Duplicate props removed (suit storage was in prep AND
   refinery AND salvage AND the hull; now only salvage + hull).

**Hull fixes rolled in:** firealarms at (16,8)/(18,5) were `directional/east` with
no east wall (floating over furniture); flipped west onto real walls.

**Pipeline notes:** `kilo_convert.py` (local script) now reads the master blob
(`git show HEAD:_maps/voidcrew/ships/ship_kilo.dmm` — the file was git rm'd in the
rename) and generates all four hulls; regen verified semantically identical for
a/b/c before extending. **DMM typepaths are not compile-checked** — swept all 296
mapped paths against .dm declarations (all misses were macro-generated
directionals/trimlines). Gates run: per-module compile+render, 9 composite lints
(all four themes × module spread) down to the documented false-positive baseline,
dm.exe compile 0 errors, ship previews regenerated (kilo_d + all modules in
manifest). NOT run: headless smoke test, live playtest.

## Theme overhaul v3 (2026-07-23, user-directed)

User verdicts on v2: couch ends kept being mapped as lone chairs (recurring class);
salvage bay duplicated the dock's O2 dispenser; refinery REPLACED the autolathe
("unacceptable — add, don't replace critical machines"); hydro should be all grass;
saloon theme still too weak ("a theme should be a full ship modification"); Scrapheap
killed entirely in favor of a pink/girly theme.

**Module fixes:** galley + galley_clean (+ both theme reskins) now have a real
two-piece couch — west wall, `sofa/left{dir=4}` above the existing `sofa/right`,
fridge moved to (2,4), displaced tabletop contents merged onto the (2,1) counter.
Refinery = ORM + autolathe (ore box dropped; (7,11) stays open). Salvage bay's tank
dispenser → salvage rack (plasma cutter, fulton pack + core, mining GPS). Hydro =
16/16 `/turf/open/floor/grass`, metal-floor decals stripped. Module descs updated.

**Saloon (kilo_b) = full timber refit:** every wall `/turf/closed/wall/mineral/wood/
nonmetal` except the plastitanium engine nacelle (deliberate steamboat read);
`falsewall/wood`; wood/large wheelhouse bridge; three interior airlocks → swinging
`mineral_door/wood` ("Wheelhouse"/"Saloon"/"Bunkhouse" — space/dock/engineering keep
airlocks); barsign, bounty board, instruments; galley reskin gained a poker corner
(east wall — galley (3,1) must stay open: boozeomat lane AND window blast door).

**Scrapheap DELETED → Dollhouse** (`id = "pink"`, kilo_c rebuilt FROM kilo_d with
areas d→c and docking port →/kilo/c): custom pastel turfs in
`voidcrew/turfs/dollhouse.dm` + `voidcrew/icons/turf/{walls,floors}/dollhouse_*.dmi`
— luminance→pink-ramp recolor of shuttle_wall.dmi / white-floor states with the dmi
zTXt chunk reattached verbatim (all 57 smoothing states preserved); falsewall
subtype for the engineering secret. Jobs: Captain / Big Sis / Glitter Engineer /
Gem Hunter ×2 / Bestie ×2. Cat "Princess", butterfly "Sprinkles", 10 plushies,
vanity corner, Princess Suite in pink neon carpet; `kilo_service_galley_pink.dmm`
checkerboard tea room; `galley_junk.dmm` deleted. `available_themes`/`for_theme`
junk→pink in both kilo .dm files; previews regenerated; compile 0 errors.

**Sofa convention (now tooled):** end pieces are named from the sofa's own facing
(dir=S left@max-x, dir=N left@min-x, dir=E left@max-y, dir=W left@min-y); plain
`/obj/structure/chair/sofa` base is an ERROR icon but corp/bench/bamboo bare types
ARE the middle piece (no `/middle` subtype). `sofa_scan.py` lives in the
dmm-mapping skill scripts and the whole fleet + upstream control now lint clean
(six ruins fixed; one sofa was found mapped inside solid rock in
icemoon abandoned_village).

Trap re-hit: a suspended headless DD locked `tgstation.rsc`
mid-build (175 bogus compile errors) — kill PID + delete .rsc + recompile.

## Open questions for Meta (M tier, next)

1. **Slot count/size**: kilo's 4×4 enclosed slot fits 3-4 machines + aisle; Meta (M,
   4-5 slots planned) can afford one 5×5+ enclosed slot — consider making the
   *dorms* modular there (kilo couldn't: APC mount + cryo entanglement).
2. **Envelope-touching modules**: kilo kept the hull envelope 100% permanent
   (scarab's engineering module adds an external airlock — that pattern needs an
   M8 story before Meta copies it).
3. **Default-per-theme**: `is_default` is global per slot, so a theme can't default
   to a different module (Saloon theme defaults to Galley, not Saloon Bar — solved
   via the galley_saloon reskin). If Meta wants theme-specific defaults, that's a
   small loader/datum change: `is_default` per theme-id list.
4. **Duplicate module jobs**: two modules adding the same job title produce two
   separate job datums (harmless but shows twice in cryo console). De-dupe by title
   at merge time if it bothers anyone.
5. **Selector UI** doesn't render `job_slots_add` — jobs are conveyed via `desc`
   text. A "adds job: X" chip in `ship_upgrade_selector.dm` would be a nice phase-5
   polish.
6. Roundstart scarab now spawns themed (see code notes) — worth a live-round check
   that the medical-variant modules all load with players connected.

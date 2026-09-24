# Fleet tone kit — visual registers across the voidcrew hulls

Synthesized 2026-07-22 from the 41 ship studies in this folder (visual-language §4 + "Vibe read" sections) and spot-verified against `data/minimaps/ship_<s>-1.png` renders (meta, high, lamia, honk, hightide, goon, scarab_a viewed directly). Feeds theme design for the modular-ship program: themes + theme-respecting module reskins.

**Terminology** is shared with the external dmm-mapping toolkit's `references/theming-palettes.md` (not in the game checkout): a **register** is a consistent chord of floor + wall + light + clutter family all agreeing; the two **universal knobs** (dereliction overlay, habitation overlay) re-skin any register. Ruin-palette overlaps are flagged per register so ship and ruin theming speak one language. One divergence worth knowing: the ruin "Corporate showroom / luxury suite" palette prescribes bright, even light ("wealth = maintained lighting") — the fleet's luxury hulls ([[high]], [[pirate_silverscale]]) instead do *dark* banker's luxury; the bright variant only shows up in fleet medical spaces ([[box]]). The ruin "Reclaimed greenhouse" palette has no fleet carrier beyond [[syndicate_geneva]]'s grass-floored hydro pocket.

---

## Register catalog

### 1. Tramp-freighter grime
- **Hulls:** [[meta]] (exemplar), [[kilo]], [[pubby]], [[dwayne]], [[midway]], [[mechaton]], [[luxembourg]] (labor belt), [[bogatyr]] (mess/cargo), [[boyardee]] (back-of-house).
- **Stack:** `iron/dark` work floors + `iron/white` circulation + decal-tinted plain iron for social rooms (meta); `/obj/effect/turf_decal/box/corners` crate pads, `arrows` lanes, `bot` under machines, `trimline/neutral/warning` on every threshold (kilo, 17.6 decals/10). Titanium walls, every window a `spawner/structure/window/reinforced/shuttle` + poddoor stack. Sparse `/obj/machinery/light/small` (0.5–1.1/10), **flat** — "the dinge is painted, not shadowed" (kilo, luxembourg, mechaton vibe reads). Age = `cleanable/dirt/dust` on virtually every tile plus oil/blood along traffic paths, `mapping_helpers/broken_floor` (kilo cafe), pixel-nudged table spreads (meta's 7-bottle bar, 6 bean cans).
- **Density:** busy-but-legible, 2.3–4.8 obj/tile; clutter is tools and provisions, never ornament (dwayne: "every object is a tool").
- **Camera:** [[meta]] (11,9) — the arrowed dark lane between white corridors, blood trail underfoot, blast walls both ends.

### 2. Frontier saloon (pocket register)
- **Hulls:** [[dwayne]] (saloon/dorms), [[kilo]] (cafe + western wardrobe). Direct ruin twin: theming-palettes #2 "Frontier saloon / trading post".
- **Stack:** wood floor + white kitchen tile with `/turf_decal/tile/red` corner pairs (kilo); grimy olive-brown floor framed by wood columns (dwayne); curtained bounty bunks, green desk lamp, comfy chair under a "bar TV" viewscreen, cowboy-hat/boot lockers, `broken_floor` board + old blood by the bar (kilo: "saloon gone to seed"). Warm small bulbs only. Always a warm island inside register 1 — "warmth is rationed" (dwayne rule 1).
- **Camera:** [[dwayne]] (23,6) — bar TV, green lamp, curtains and grime in one corner frame.

### 3. Reactor reverence (industrial altar)
- **Hulls:** [[energia]] (exemplar), [[midway]] (atmos gallery), [[honk]] (SM annex, as parody). Ruin twin: #7 "Industrial forge / engine hell".
- **Stack:** black `floor/engine` double-framed in yellow/black hazard stripes; color-coded gas pads (`engine/air`/o2/n2, midway); reinforced **plasma** window galleries; symmetric composition around the machine ("ceremonial, handle-with-reverence" — energia). Lighting: zero or near-zero fixtures — the room is lit by pipework, shard-glow, and plasma glass (midway atmos has no fixtures at all). Decals strictly functional: "yellow/black stripes frame danger, blue tiles sit only under interactive machines… no decorative trim" (energia rule 1).
- **Camera:** [[energia]] (13,4–5) — lying in the wood-floored dorm bunks, looking through reinforced plasma glass at the golden shard in its hazard cell. Domesticity with a reactor nightlight.

### 4. Corporate sterile (NT gunboat grey)
- **Hulls:** [[nano_bead]] (exemplar), [[nano_thunderbird]], [[nano_phalanx]], [[osprey]] (bridge/base register).
- **Stack:** titanium floors and walls; color exists **only as function-coded tile decals** — thunderbird's 17 decals are 100% `/obj/effect/turf_decal/tile/blue`, reserved for command/medical; bead's bridge diamond motif (`iron/diagonal` + `tile/dark_blue/diagonal_edge`), `catwalk_floor/iron` service trench, red trimline = security, brown/yellow = cargo. Extremely sparse plain tubes (bead: 7 fixtures, 0.37/10; whole rooms unlit). Clutter is occupational and counted — gear racked in threes for three officers (bead), rubbershot/sechailer stacks (thunderbird); personal items hidden (plushie under a cobweb in maint). NT flag/signs as brand.
- **Camera:** [[nano_bead]] (20,10) — captain's chair: helm trio, dark-blue diamond floor, starfield through the 7-window bow arc.

### 5. Clinical bright (hospital)
- **Hulls:** [[box]] (exemplar), [[scarab_a]] (medbay), [[spitfire]] (OR jewel box), [[syndicate_geneva]] (medbay/red-cross band), [[nano_phalanx]] (twin glass surgeries). Ruin cousin: the bright half of #4 "Corporate showroom" — care = maintained lighting.
- **Stack:** white tile with blue edging (`titanium/tiled/blue`, blue trimlines), floor kept clear for gurney traffic, machines wall-lined; the single biggest light pool on the hull (box's "operating-theater glow"); a deliberate **dark-iron step-down** for surgery gravity (box); `/light/cold` over the stasis bed (scarab_a (18,7)). Threshold storytelling: hazard-stripe deck to white pod beds in three tiles (box ward). Clutter: medkits, IV drips, bodybags — plus one grim note (dwayne's optable bloodstain) to keep it working-class.
- **Camera:** [[box]] (21,17) — dock throat looking south: hazard stripes, white pod-bed ward, glowing medbay hall in one axial sightline.

### 6. Dark luxury (noir executive)
- **Hulls:** [[high]] (exemplar), [[boyardee_b]], [[pirate_silverscale]], [[syndicate_hyena]] (captain's nook). Ruin cousin: #4 luxury suite, shifted dark.
- **Stack:** neon/royal-black carpet that **renders near-black** (high, silverscale), wood paneling and parquet-adjacent warmth for the inner office, `/obj/machinery/light/floor` lamps and small warm bulbs as intimate pools — "shadow is this hull's dress code" (boyardee_b rule 1). Fireplace + bookcases + red sofas (silverscale (11,16)); white-collar clutter: papers, folders, stamps, wine, cigars, whiskey + shot glass (hyena (23,17)); exactly one vice/menace prop per room — the revolver on the boardroom table (high (6,18)), the secure safe, the black slot-machine pit (boyardee_b). Material hierarchy is status: carpet/wood up top, plain iron below (high's "vertical and non-negotiable" rule).
- **Camera:** [[high]] (4–6,16–19) — the boardroom table run: lamplight, scattered papers, and a revolver. Corporate menace in one frame.

### 7. Martial syndicate (red-on-black war chapel)
- **Hulls:** [[spitfire]], [[syndicate_blackbeard]], [[syndicate_geneva]], [[luxembourg]] (command deck, merchandising flavor).
- **Stack:** plastitanium walls; `iron/dark` base with red prestige floors (`carpet/neon/simple/red` — phosphorescent, lights its own room; `plastitanium/red`); the 9-piece `/obj/effect/turf_decal/syndicateemblem` set into the floor like an altar (geneva (11–13,11–13), spitfire bridge); ≤0.72 lights/10, small bulbs. Blood, red-cracked tile and `broken_floor` **only where combat happens** (blackbeard rule 1). Clutter is branded life: syndie bedsheets, nuke plushies, donk pockets, turtleneck cabinets (geneva dorms); luxembourg swaps menace for merch ("at least two pieces of Donk!/Syndicate merch per module").
- **Camera:** [[spitfire]] (12,16) — standing behind the three chairs, the giant syndicate hawk on blood-red carpet, window nose onto dark space.

### 8. Raider murk (disciplined warship, scavenged life)
- **Hulls:** [[libertatia]] (exemplar), [[pirate_default]], [[irish]], [[syndicate_hyena]] (working decks).
- **Stack:** dark plastitanium shell, coded floors — pale pod for living, dark plastitanium for fighting, bare plating for service (libertatia rule 1); small directional bulbs only, corners genuinely dark (libertatia has the moodiest lit-overlay of the fleet; pirate_default is 17/17 small bulbs, zero tubes). Symmetry is sacred to the hull, interiors happily lopsided. Piracy carried by **clutter, not palette**: six cigarette brands + old vomit at the bar, wooden barricade nailed into a doorway, girders rusting beside live missile launchers (pirate_default); a decommissioned warhead converted to a beer keg, "VICTORY OVER NANOTRASEN" in sloppy paint (hyena (13,12)); irish inverts it — zero turf decals, theme carried entirely by loot on racks behind directional-window corners.
- **Camera:** [[libertatia]] (~9,2) — from the dock mouth, one straight 20-tile catwalk sightline up the keel to the bridge needle.

### 9. Institutional menace (black-site / audit house)
- **Hulls:** [[pirate_interdyne]] (exemplar), [[pirate_irs]].
- **Stack:** one two-note palette ship-wide — `iron/dark` + `turf_decal/tile/dark_blue` trim (interdyne: 74 pieces), plastitanium walls; **blacklights** reserved for lab/surgery/cryo spaces, a **single red fixture marking any room where violence is done** (irs rule 2: dim reds over the treasury tables, one red bulb in the interview chamber). Gear presented as glass-table display shrines, never floor-scattered (interdyne's 10 plastitanium-glass tables of surgical sets and bioterror kits). Storytelling = bureaucracy subverted: stamps, `stamp/denied`, filing cabinets, photocopier on white tile — then shot glasses, cigars, a skull lighter on the same desk; e_chair parked on a red box decal beside a tape recorder (irs).
- **Camera:** [[pirate_irs]] (~20,5) — the Enhanced Auditing Interview Chamber from the hatch: one red bulb, e_chair on its red box, blood already dry.

### 10. Junk-warren scav (greytide squat)
- **Hulls:** [[hightide]] (exemplar), [[pirate_grey]], [[pirate_geode]] (dirt-floored variant with a crystal shrine).
- **Stack:** raw plating default (grey: ~74% bare metal), walls half `wall/rust` (grey: 56% rusted); furnishing **is** the random spawners — 27 maint-loot + 19 trash spawners (grey), 11 loot spawners reading as "trash presents" on hightide's render; `burnt_floor`/`broken_floor` helpers, wooden barricade X-planks, falsewall stashes. Lighting: essentially none — hightide's one fixture is buried inside a crate; rooms lit by machine glow, window spill, and flashlights ("do not add lighting" — hightide rule 2). Geode adds `lunar_sand` + `weather/dirt` layered on every tile and small **blacklight** pools spotlighting bluespace crystals — the only polish the crew owns.
- **Camera:** [[hightide]] (9,23) — the plank: plating gives way to naked lattice over vacuum, no door, EVA suits one room behind you.

### 11. Derelict ghost (past-violence horror)
- **Hulls:** [[delta]] (exemplar), [[metis]], [[bogatyr]] (lab wing); pocket-scale tombs on [[syndicate_geneva]] (paramedic's barricaded room) and [[syndicate_hyena]] (fore-maint remains). Ruin twin: #1 "Derelict lab" + the dereliction overlay.
- **Stack:** furnish fully, then decay; grime is **directional** — blood in trails and pools aligned to one event timeline (metis: "the eye reads an event, not neglect"), rooms decaying along a single axis (delta's cafeteria, intact west to vacuum east). Light with small pooled fixtures, many pre-`built` or `/obj/machinery/light/broken` (delta: 28 pre-built; midway: 10 of 20 broken), leaving real dark stretches — "the gore is discovered, not displayed" (bogatyr). Signature props: gnawed human remains at the edge of a light pool, smashed console frames with shards, wooden barricades, one untouched room as dark comedy (metis's EEPS office).
- **Camera:** [[delta]] (~9,8) — the flashlight moment: gnawed remains and old blood at the edge of a light pool beside the glowing helm console.

### 12. Occult tavern (wizard manor)
- **Hulls:** [[lamia]]. Ruin twin: #3 "Cult shrine" (ritual rooms) + #8 "Cozy lodge" (public rooms).
- **Stack:** zone by floor color only — purple-carpet bar, orange-carpet archive, royal-black game room, cult-pattern floor Study — with **zero** trimline/hazard decals; iron walls render brick-brown, so the green identity is carried entirely by uranium doors, emerald tinted windows, and fancy curtains (accent, never field). Light script: warm sparse fixtures in public rooms, ritual/intimate rooms **unlit** with candle props and webs (the Study is the dimmest room aboard; guests dock into it through a curtained window — "arrival-as-séance"). Flavor by rename: 2–3 stock items with wizard names/descs plus dirt and webs — never new types, never clean. One gore punchline hidden back-of-house (the kitchen).
- **Camera:** [[lamia]] (4,18) — the Study: dark cult floor receding to the curtained docking window.

### 13. Pre-industrial hall (castle / galleon)
- **Hulls:** [[pirate_medieval]] (mead-hall castle), [[pirate_dutchman]] (ghost galleon), [[test_modular_pirate]] (the material story reduced to its minimum).
- **Stack:** non-metal everything — `/turf/open/floor/stone` flagstone or `wood/airless` decks, `wall/mineral/wood`, gold/iron mineral doors, fake-wood stairs as thresholds; **zero electric fixtures** (medieval: 0.00 lights/10) — hand-lit lanterns, torch props, and floor lights as a deck promenade (dutchman); 111 wood-siding turf decals bordering every deck edge + railings recolored `#4C3117` (dutchman — railed, never walled, outer edges). Clutter is trophies and feast remains: three skeleton heads arranged on a table, a feast of gibs, rum-cigar still-lifes, a head on a pike; props renamed/recolored rather than new (festivus pole → mast, vault airlock → "Ye Olde Strong Door", cabinet → Davy Jones' Locker).
- **Camera:** [[pirate_medieval]] (≈9,3) — up the fake stairs through the gold door into the lantern-lit hall, throne dead ahead, skulls on the left table.

### 14. Kitsch showroom (carnival / diner / toy-box)
- **Hulls:** [[honk]] (mono-saturation carnival), [[goon]] (color-block cartoon), [[boyardee]] (diner-festive front-of-house). Ruin cousin: #5 "Retro arcade / eighties strip".
- **Stack:** three color strategies, one law — **showroom-clean, color carries the mood, props tell the jokes**. Honk: edge-to-edge bananium honeycomb, one saturated set-piece accent (`/turf/open/floor/light` disco floor around the SM), and a palette-blackout beat for contrast (the dark hazard-striped prison nook with mime remains). Goon: one saturated titanium floor color per pod (blue/yellow/purple/white) against a mute gray spine, 0.16 decals/10, zero grime — story via function props (captain plushie enthroned at (17,6), capsule bunks). Boyardee: red neon carpet + wood islands that only pop because reception and back-of-house stay gray; every table dressed (salt/pepper pairs, card decks, desk bells). Gags must be playable, not painted (honk rule 3).
- **Camera:** [[honk]] (~14,9) — the SM gallery windows: blue disco floor, circling red conveyors, the shard center-stage behind plasma glass.

**Null/gag footnote:** [[pill]] / [[pill_black]] (glass display-case hulls — one neon or black floor, no decals, the crew's entire inventory heaped on one tile in exact triplicate) and [[test_modular]] (deliberate greybox) are anti-registers: useful as proof that density, palette and one prop can carry a whole identity, but not themes to build modules for.

---

## Numbers baseline (per-10-tile rates from the studies' stats sections)

Calibration targets when re-dressing a hull or authoring a themed module — match the exemplar's row, not a generic average. Lights above ~1.1/10 or decals below ~1/10 are both outliers fleet-wide.

| Register | Exemplar | Lights/10 | Decals/10 | Clutter/10 | Signature number |
|---|---|---|---|---|---|
| Tramp grime | [[kilo]] | 1.12 | 17.58 | 5.06 | 2.25 pixel-nudged/10 |
| Tramp grime | [[meta]] | 1.09 | 13.7 | — | dust on virtually every tile |
| Tramp grime | [[pubby]] | 0.55 | — | 1.61 | ~2 grime cleanables per floor tile |
| Reactor reverence | [[midway]] | 0.62 | 4.59 | 1.91 | 10 of 20 fixtures pre-broken |
| Corporate sterile | [[nano_bead]] | 0.37 | 6.51 | 4.76 | 7 tubes total, whole rooms unlit |
| Corporate sterile | [[nano_phalanx]] | 0.90 | 1.64 | 0.97 | hangars near-empty at 1.1–1.35 obj/tile |
| Clinical bright | [[scarab_a]] | 0.58 | 3.65 | 1.79 | decal-driven: budget on edging, not props |
| Dark luxury | [[pirate_silverscale]] | 0.72 | — | 2.53 | 1.54 pixel-nudged/10 (cigars, bottles) |
| Martial syndicate | [[spitfire]] | 0.74 | 3.8 | 2.36 | 9-piece emblem as the one floor statement |
| Martial syndicate | [[syndicate_blackbeard]] | 0.56 | 0.22 | 1.83 | all 14 damage decals in the cargo bay |
| Raider murk | [[pirate_default]] | 1.31 | 10.31 | 3.38 | 17/17 fixtures are small bulbs |
| Raider murk | [[irish]] | ~1/room | 0.00 | — | zero turf decals; loot on racks is the theme |
| Institutional menace | [[pirate_interdyne]] | 0.71 | — | 8.85 | clutter is display (10 glass-table shrines) |
| Junk-warren | [[pirate_grey]] | 0.39 | 5.41 | 6.31 | 27 maint-loot + 19 trash spawners |
| Junk-warren | [[hightide]] | ~0 | — | — | 1 fixture, inside a crate |
| Pre-industrial | [[pirate_medieval]] | 0.00 | — | 5.44 | zero electric fixtures, 2 lanterns |
| Pre-industrial | [[pirate_dutchman]] | 0.83 | 6.61 | 3.87 | 111 wood-siding decals border the decks |
| Kitsch showroom | [[goon]] | sparse | 0.16 | — | zero grime; color pods do all the work |

---

## Cross-cutting techniques (work in any register)

1. **Window + shutter pairing.** Every exterior window fleet-wide is a `spawner/structure/window/reinforced/shuttle` + poddoor stack on a shared blast id (kilo 21 stacks, meta 22, boyardee 31, osprey 33 under `ospreywindows`). The armored-glass silhouette is the fleet's hull grammar; the recurring trap is un-namespaced legacy ids (`whiteship_windows` on kilo/pubby/delta/midway — flagged as the anti-pattern in four studies).
2. **Floor-color wayfinding / one accent per zone.** Navigation is painted: meta's dark-work/white-circulation/decal-tinted-social code; goon's pod colors; phalanx's "wayfinding is chromatic"; osprey's rule — one accent (floor hue *or* decal family) per module, never two.
3. **Threshold decal mats.** `trimline/neutral/warning` under every door (kilo), 4-direction `tile/neutral` thresholds at every public door (meta), red/yellow threshold decals coding the room beyond (nano_bead). Cheap, universal, and readable at a glance.
4. **Grime-as-history, two schools.** *Painted age*: flat workmanlike lighting + dirt/dust/oil cleanables on most tiles (kilo, meta, pubby, luxembourg, mechaton — "adding dark corners would be off-brand," kilo vibe read). *Shadowed age*: sparse pooled/broken fixtures with real darkness (delta, libertatia, hightide). Pick one; mixing dilutes both.
5. **Directional grime = event.** Trails and pools along a timeline (metis breach), decay along one axis in one room (delta cafeteria), blood strung down the main lane (meta). Uniform dusting reads as neglect; directed grime reads as story.
6. **Pixel-nudged table spreads.** The fleet's densest storytelling per tile: six cigarette brands + lighter (pirate_default bar), 7-bottle bar and 6 bean cans (meta), condiment trios and desk bells (boyardee), cigars fanned by offsets (silverscale). Osprey's rule generalizes it: "dress with tabletops, not piles."
7. **Palette blackout as contrast beat.** One room in the opposing register makes both land: honk's grim prison nook mid-carnival, boyardee's cold gray reception before the red bar, box's bimodal bright-core/dark-extremities lighting, luxembourg's plating belt under the red deck.
8. **Warmth rationing.** Wood/carpet strictly in crew-living pockets, gray/plating everywhere else (dwayne, energia's 5-tile wood dorm, hyena's "red carpet strictly for comfort", high's vertical hierarchy). The smaller the warm island, the harder it hits.
9. **Rename, don't remodel.** Themed identity from recolored/renamed stock props with flavored descs — dutchman's mast and Strong Door, lamia's "flavor by rename" rule, hyena's warhead keg, pill_black's "Alternative Bluespace Jump Device."
10. **Symmetric hull, asymmetric dressing.** Mirror the shell (engines, airlocks, window arcs) and deliberately un-mirror contents (midway, osprey, pubby: "same bones, stuff landed where it landed"). Exception: libertatia-class warships, where interior symmetry *is* the register.

---

## Register × theme mapping (modular ladder)

**[[kilo]] — mining/utility S:**
1. *Tramp-freighter grime* — kilo is the register's small-hull exemplar already (trimline grammar, cleanable-driven dereliction, floor-coded zones); default theme is free.
2. *Frontier saloon* — the hull already ships western wardrobe, saloon cafe, and NTMS branding; a theme pass just turns the volume up.
3. *Junk-warren scav* — the natural budget/salvage trim: same bones, swap finished tile for plating+rust and let spawners furnish (hightide/pirate_grey prove it at S scale).

**[[meta]] — freighter M:**
1. *Tramp-freighter grime* — native; the floor-color wayfinding + universal dust layer is the theme.
2. *Martial syndicate* — luxembourg proves the corporate-red-deck-over-labor-belt conversion on an M working hauler; meta's dark-iron hold takes plastitanium + red prestige floors cleanly.
3. *Derelict ghost* — delta is literally this hull family re-lit as a salvage horror (pooled pre-built lights, remains, one decayed wing); a proven same-scale reskin.

**[[scarab_a]] — frigate L (already has theme datums: medical/syndicate/mining):**
1. *Clinical bright* — scarab_a *is* the default hospital variant; blue medbay pocket + white command against dark plating.
2. *Martial syndicate* — maps to the existing `"syndicate"` → scarab_b theme; spitfire/blackbeard supply the exact stack (plastitanium, red prestige floor, emblem, ≤0.72 lights/10).
3. *Corporate sterile* — for the `"mining"`/patrol scarab_c slot: nano_bead's patrol-frigate grammar (function-coded decals, gear in threes, dim tubes) at the same crew scale.

**[[osprey]] — exploration XL:**
1. *Corporate sterile* — osprey's base register (NT logos, navy command accents, one-accent-per-zone discipline).
2. *Tramp-freighter grime* — the veteran-surveyor trim: osprey already runs grimy dorms, dim maintenance and contraband posters; deepen the dust layer and warm the fixtures.
3. *Derelict ghost* — metis proves the science-hull-post-incident register at comparable scale (directional grime, broken fixtures, one untouched-office joke); the "recovered expedition" theme.

---

## Module-author rules (respecting a host register)

**Must match (the chord that makes it native):**
1. **Floor family + accent discipline.** Use the host's base floor family and claim exactly one accent from its coded set — never import a new hue (phalanx: "a module that introduces a new hue reads as foreign immediately"; luxembourg's caste system; goon's one-color pods).
2. **Light temperature and density.** Match fixture *type* (small bulb vs tube vs none/diegetic) and the host's lights-per-10 within ~±0.2 (bead 0.37, scarab 0.58, meta 1.09). A tube-lit module on a small-bulb hull "will glow like a searchlight" (irish); a dim module on box's bright medbay breaks care-coding the same way.
3. **Grime/clutter budget.** Match cleanables-per-10 (kilo floor: 1–2 minimum; meta: dust on effectively every tile; goon/honk: zero). Pristine-on-grimy and grimy-on-pristine are equally foreign; if a module must be clean on a dirty hull, dirty its doorway (meta rule 2).
4. **Decal trim grammar.** Threshold mats under public doors, the host's siding/edging family at room boundaries (scarab's white siding, dutchman's wood siding), hazard stripes only at real danger (energia: functional, never ornamental).
5. **Hull-envelope grammar.** Any exterior face carries the window+shutter stack on a hull-prefixed id; any space opening gets fans or a cycle-locked chamber; the module ships its own APC + vent/scrubber + air alarm (meta rule 3, phalanx rule 3, scarab's APC note — hull slots provide neither).

**May vary (where the theme lives):**
- Function props and furniture, provided the material story holds (wood furniture on pre-industrial hulls, glass display tables on interdyne, racks on irish).
- The accent hue *within* the host's coded set (blue medical vs brown cargo on the same corporate hull).
- The story beat — but there must be one: every module owes the hull one prop cluster or micro-narrative (geneva rule 3: "a module that ships a bare rectangle will stick out"; hightide demands a spawner, stash, barricade, or gag; metis wants one damage micro-beat on its timeline).
- Clutter *content*, as long as its economy matches the register: occupational (corporate), tools-of-trade (tramp), scrounged/mismatched (raider — "furnish scrounged, not issued", pirate_default), branded merch (syndicate), trophies/feast (pre-industrial).

---
name: Mob catalog
description: Every voidcrew-specific mob type — name, description, icon + icon_state, and where it spawns today. Planet fauna, outpost NPCs, vestige patrons, faction pirates, mission/event mobs. Flags unused types and broken orphan subtypes.
type: audit
related: [modules/mob, modules/mob_spawn, modules/npc_ships, modules/trade, modules/missions, modules/colosseum, modules/overmap, modules/antagonist, Antag-boons, Loot-audit, Progression]
last-touched: 2026-07-22
---

> [!note] Snapshot
> Notes below that call work uncommitted or unbuilt are out of date: it shipped to master in #123 (2026-09-07). Current behaviour: [[modules/mob]].

# Mob catalog

Every `/mob/living` type defined under `voidcrew/`, verified against code 2026-07-22. For each: name + brief description, icon file + icon_state, and where it exists in-game today.

**Reading notes:**
- "(inherited)" means the icon/state comes from the upstream /tg/ parent; the voidcrew subtype doesn't override it.
- Humanoid mobs (traders, pirates, patrons, survivor) mostly have **no icon_state** — they build a dressed-human sprite at `Initialize()` via `apply_dynamic_human_appearance()` from an outfit datum. For those, the outfit is the real "sprite".
- Planet wiring: `/datum/planet/beach` → "Oceanic Planet", `/datum/planet/wasteland` → "Apocalyptic Planet", `/datum/planet/snow` → "Frozen Planet", `/datum/planet/jungle` → "Tropical Planet" (`voidcrew/modules/overmap/code/modules/overmap/behaviour/planets.dm`). Biome spawn lists: `voidcrew/datums/mapgen/biomes/*.dm`; planets pick biomes in `voidcrew/datums/mapgen/planets/*.dm`.

---

## Beach ("Oceanic") planet fauna

Defined in `voidcrew/modules/mob/living/simple_animal/`. Spawn via grass / dense-grass / ocean biomes (`voidcrew/datums/mapgen/biomes/beach_biomes.dm`).

### Friendly / ambient

| Mob | Type | Icon : state | Where |
|---|---|---|---|
| Grey pet slime — pacified baby slime | `/mob/living/basic/slime/pet/beach` | `icons/mob/simple/slimes.dmi` : `grey-baby` (inherited) | grass biome |
| Rabid random slime — random colour, max power, rabid | `/mob/living/basic/slime/random/beach` | `slimes.dmi` : runtime `"[colour]-[life_stage]"` | grass + dense dangerous lists |
| Butterfly | `/mob/living/basic/butterfly/beach` | `icons/mob/simple/animal.dmi` : `butterfly` (inherited) | grass + dense |
| Mouse | `/mob/living/basic/mouse/beach` | `animal.dmi` : random `mouse_brown/gray/white` | grass |
| Rabbit | `/mob/living/basic/rabbit/beach` | `icons/mob/simple/rabbit.dmi` : `rabbit_white` (inherited) | grass |
| Chicken / chick | `/mob/living/basic/chicken/beach`, `/basic/chick/beach` | `animal.dmi` : `chicken_brown` (random variety) / `chick` | grass |
| Cow | `/mob/living/basic/cow/beach` | `icons/mob/simple/cows.dmi` : `cow` (inherited) | grass |
| Doe — gentle deer | `/mob/living/basic/deer/beach` | `animal.dmi` : `deer-doe` (inherited) | grass |
| Snake — hostile-leaning | `/mob/living/basic/snake/beach` | `animal.dmi` : `snake` (inherited) | grass dangerous + dense |

### Aquatic (all custom voidcrew sprites)

| Mob | Type | Icon : state | Where |
|---|---|---|---|
| "judge" — hostile 40 HP fish | `/mob/living/basic/carp/beach` | `voidcrew/icons/mob/beach/aquatic.dmi` : `judge` | ocean + deep |
| "grump" — small 10 HP fish | `/mob/living/basic/carp/beach/small` | `aquatic.dmi` : `grump` | ocean + deep |
| "shark" — 50 HP | `/mob/living/basic/carp/mega/beach` | `aquatic.dmi` : `shark` | deep ocean + both dangerous lists (wired 2026-07-22) |
| Sea crystal — 450 HP immobile hazard | `/mob/living/simple_animal/sea_crystal` | `voidcrew/icons/obj/seacrystal.dmi` : `seacrystal` | deep-ocean feature roll (wired 2026-07-22) |

**Passive swimmer mobs removed 2026-07-22** (`beachcarp` + bass/trout/salmon/perch): tg has no swimming fish mobs and doesn't need them — **tg fishing is already live on these water turfs** (`/turf/open/water/beach` → `/datum/fish_source/ocean/beach` table; deep water now uses the harder open-`ocean` table with swordfish/stingray/mystery box). The swimmers were unfishable Life()-tick scenery. `voidcrew/icons/mob/beach/fish.dmi` (12 fish, swim+dead) kept on disk — candidate art for custom `/obj/item/fish` types someday.

### Caves & pirates

| Mob | Type | Icon : state | Where |
|---|---|---|---|
| Brown bear — 70 HP, dual beach/wasteland faction | `/mob/living/basic/bear/cave` | `animal.dmi` : `brownbear` | beach caves; also the "cave den" spawner mob (`voidcrew/objects/structures/spawner.dm:6`) in wasteland biomes |
| Pirate Swashbuckler / Gunner — e-sword melee / laser burst | `/mob/living/basic/trooper/pirate/{melee,ranged}/beach` | `icons/mob/simple/simple_human.dmi` : none — dynamic appearance from pirate corpse-spawner outfit | "oak barrel" spawner (`spawner.dm:106`) in beach grass/cove biomes |
| Boat pirates — space/atmos-proof | `.../beach/boat` (melee + ranged) | `voidcrew/icons/mob/boat_pirates.dmi` : none — dynamic appearance | ocean dangerous / deep ocean |
| Gorilla | `/mob/living/basic/gorilla/beach` | `icons/mob/simple/gorilla.dmi` : `crawling` (inherited) | **jungle (Tropical) planet**, jungle + dense biomes |

---

## Wasteland ("Apocalyptic") planet fauna

### Hermits — fully custom voidcrew mobs

`voidcrew/modules/mob/living/simple_animal/hostile/wasteland/hermits.dm`. All use `voidcrew/icons/mob/simple_human.dmi` and drop lootable corpses on death (`voidcrew/modules/mob_spawn/corpses/wasteland_corpses.dm`).

| Mob | Type | Icon : state | Where |
|---|---|---|---|
| Hermit Wanderer — radiation-twisted miner, rambles | `/mob/living/simple_animal/hostile/asteroid/hermit/survivor` | `simple_human.dmi` : `survivor_base` | wasteland ruin maps (onlyaspoonful, crash_bar, camp_saloon, camp_drugstore, camp_adobe) |
| Hermit Hunter — rifle, keeps distance | `.../hermit/ranged/hunter` | : `survivor_hunter` | wasteland + nuclear biomes, several ruins |
| Hermit Soldier — fast SMG bursts | `.../hermit/ranged/gunslinger` | : `survivor_gunslinger` | wasteland + nuclear biomes, ruins |

Base types (`hermit`, `hermit/ranged`, `hermit/survivor/random`) are parents/helpers, not spawned directly.

### Mining-style mobs (inherited tg sprites)

| Mob | Type | Icon : state | Where |
|---|---|---|---|
| Goliath | `/mob/living/basic/mining/goliath/wasteland` | `icons/mob/simple/lavaland/lavaland_monsters_wide.dmi` : `goliath` | wasteland caves/rubble; camp_farm + miningexpedition maps |
| Ancient goliath | `.../goliath/ancient/wasteland` | : `ancient_goliath` | wasteland caves/rubble; miningexpedition map |
| Magmawing watcher | `.../watcher/magmawing/wasteland` | : `watcher_magmawing` | mossy-stone caves |
| "forgotten" watcher | `.../watcher/forgotten/wasteland` | : `watcher` | ruins biome. **Half-orphan** — tg parent gone, spawns as plain watcher |
| Legion | `.../legion/wasteland` | `lavaland_monsters.dmi` : `legion` | wasteland, ruins, mossy caves |
| "crystal" legion | `.../legion/crystal/wasteland` | : `legion` | ruins biome + Reebe ruin maps. **Half-orphan**, plain legion |
| Myriad (large legion) | `.../legion/large/wasteland` | `64x64megafauna.dmi` : `legion` | **UNUSED** |
| White wolf | `.../wolf/wasteland` | `icemoon_monsters.dmi` : `whitewolf` | wasteland caves via `/random` roller |
| Alpha wolf — miniboss, guaranteed crusher trophy | `.../wolf/alpha[/wasteland]` | `voidcrew/icons/mob/icemoon/icemoon_monsters.dmi` : `alphawolf` (custom sprite) | 15% roll from wolf/random in wasteland caves |
| Wumborian fugu — inflating, near-invincible inflated | `/mob/living/basic/wumborian_fugu/wasteland` | `64x64megafauna.dmi` : `Fugu0` | wasteland caves |
| Rapid hivebot — buffed melee | `/mob/living/basic/hivebot/rapid/wasteland` | `icons/mob/simple/hivebot.dmi` : `ranged` | nuclear biome + demonic-portal spawner (`voidcrew/objects/structures/icemoon/cave_entrance.dm:7`) |
| Giant spider / tarantula — web action stripped | `/mob/living/basic/spider/giant[/tarantula]/wasteland` | `icons/mob/simple/arachnoid.dmi` : `guard` / `tarantula` | wasteland, nuclear, rubble caves |

---

## Snow ("Frozen") planet — custom `/random` rollers

Voidcrew-created subtypes that reroll themselves at `Initialize()` (`voidcrew/modules/mob/living/simple_animal/hostile/mining_mobs/`).

| Mob | Type | Icon : state | Where |
|---|---|---|---|
| Wolf/random — 15% becomes alpha wolf | `/mob/living/basic/mining/wolf/random` (+ `/wasteland/random`) | `icemoon_monsters.dmi` : `whitewolf` / `alphawolf` | snow/arctic/icey/cave biomes + IcemoonCaves cavegen |
| Ice demon/random | `/mob/living/basic/mining/ice_demon/random` | : `ice_demon` | same snow biomes incl. dangerous lists |
| Polar bear/random — 15% deletes itself (warrior variant commented out) | `/mob/living/simple_animal/hostile/asteroid/polarbear/random` | : `polarbear` | same snow biomes + cavegen |

---

## Outpost NPCs — [[modules/trade]]

All `icons/mob/simple/simple_human.dmi`, **no icon_state** — dynamic human appearance from a shop/outfit datum at init. Placed directly on outpost maps (`voidcrew/_maps/map_files/outposts/`); outposts seeded roundstart per zone by SSovermap.

| Mob | Type | Role | Where |
|---|---|---|---|
| Trader — unkillable shopkeeper, Trade/Talk/Contracts radial | `/mob/living/basic/outpost_trader` (`trader_npc.dm:25`) | base + `dregs_barkeep`, `clinic_doctor`, `potting_shed`, `bait_shop`, `skunkworks` subtypes | trader_outpost_general, _outfitter, _black_market .dmm |
| Loiterer — wandering flavor NPC, barks when hit | `/mob/living/basic/outpost_loiterer` (`outpost_amenities.dm:154`) | `mechanic` (general), `dockhand` (outfitter), `off_duty_pirate` (black market) | same outpost maps |
| (unused) Bartender loiterer | `/mob/living/basic/outpost_loiterer/bartender` | — | **UNUSED** |
| "lanista" — Colosseum gear merchant | `/mob/living/basic/outpost_trader/colosseum` (`modules/colosseum/colosseum_shop.dm:168`) | self-owns armory shop | grand_colosseum_main.dmm — spawned by Grand Colosseum dynamic event / admin verb ([[modules/colosseum]]) |

## Mission mob — [[modules/missions]]

| Mob | Type | Icon : state | Where |
|---|---|---|---|
| Survivor — fragile escort objective, click to toggle follow | `/mob/living/basic/mission_survivor` (`missions/rescue.dm:62`) | `simple_human.dmi` : none — assistant outfit, random name | spawned inside target ruin when a Rescue contract activates |

---

## Vestige patrons — [[Antag-boons]]

`voidcrew/modules/antag_ruins/`. Unkillable remnants of dead antagonists; Speak/Pact radial → one sticky trial per mind → boons. Ruins are `vestige_*.dmm` (`unpickable = TRUE`), surfaced mid-round on a schedule by SSovermap as a "dread signal" (or admin spawn). Humanoid patrons: `simple_human.dmi` + outfit + tint (no icon_state).

| Patron | Theme | Icon : state | Map |
|---|---|---|---|
| Sister Havel | cult | simple_human.dmi : chaplain outfit, `#e8d5d5` | vestige_sepulcher.dmm |
| the Vestige of Hive Wren | changeling | : doctor outfit, `#d8cfe0` | vestige_chrysalis.dmm |
| the Curator | abductor | : abductor scientist outfit, `#a9bdb4` | vestige_menagerie.dmm |
| the Understudy | morph | `icons/mob/simple/animal.dmi` : `morph`, `#b8d49c` | vestige_facsimile.dmm |
| the Scrivener | heretic | simple_human.dmi : curator outfit, `#a06438` | vestige_reliquary.dmm |
| the Unfed | space dragon | `icons/mob/nonhuman-player/spacedragon.dmi` : `spacedragon` | vestige_roost.dmm |
| the Dowager | xeno | `alienqueen.dmi` : `alienq` | vestige_comb.dmm |
| the Stain | slaughter demon | `demon.dmi` : `slaughter_demon` | vestige_shambles.dmm |
| the Magister's Echo | wizard | simple_human.dmi : wizard outfit, `#6a5480` | vestige_athenaeum.dmm |
| the Mourner | revenant | : chaplain outfit, `#8ea3b0` | vestige_wake.dmm |
| the Weaver | spider | `arachnoid.dmi` : `midwife` | vestige_loom.dmm |
| the Hollow Master | ninja | simple_human.dmi : ninja outfit, `#3c3c50` | vestige_silent_dojo.dmm |
| the Watcher Behind Glass | voidwalker | : assistant outfit, `#141428` | vestige_aperture.dmm |
| the Stranger | nightmare | : assistant outfit, `#151515` | vestige_gloaming.dmm |

### Vestige trial support mobs (runtime-spawned only, never mapped)

| Mob | Type | Icon : state | Spawned by |
|---|---|---|---|
| "borrowed shape" / flawless mimic — player shapeshift form, copies a prop | `/mob/living/basic/vestige_mimic[/flawless]` (theme_morph.dm:1039) | `animal.dmi` : `morph` (immediately replaced by copied appearance) | morph patron boon `mimic_form` |
| "silk thief" — void-hardy moth | `/mob/living/basic/vestige_silk_thief` (theme_spider.dm:1291) | `voidcrew/modules/antag_ruins/icons/vestige.dmi` : `silk_thief` | Weaver loom-tremor trial |
| "comb-chewer" hivebot — trivial vs mobs, ruinous vs structures | `/mob/living/basic/hivebot/vestige_comb_chewer` (theme_xeno.dm:726) | `hivebot.dmi` : `basic`, tinted | Dowager warm-season trial |
| "salvage foreman" — heavier late-wave variant | `.../vestige_comb_chewer/foreman` (theme_xeno.dm:747) | `vestige.dmi` : `foreman` | same trial, late waves |
| "brood carp" — spectral siege carp | `/mob/living/basic/carp/vestige_brood` (theme_dragon.dm:488) | `carp.dmi` : `base`, tinted `#dcc98e` | broodwatch nest |
| "dragonet" — pet carp reward | `/mob/living/basic/carp/pet/vestige_hatchling` (theme_dragon.dm:569) | `carp.dmi` : `base`, tinted | defended egg hatches |

---

## Blob wasteland variants — [[modules/antagonist]]

`voidcrew/modules/antagonist/blob/blob_mobs.dm`. No blob event uses these — mapgen/ruins/portals only.

| Mob | Type | Icon : state | Where |
|---|---|---|---|
| Wasteland spore — buffed 70 HP | `/mob/living/basic/blob_minion/spore/wasteland` | `icons/mob/nonhuman-player/blob.dmi` : `blobpod` | demonic-portal spawner placed by wasteland mapgen |
| Wasteland blobbernaut | `/mob/living/basic/blob_minion/blobbernaut/wasteland` | : `blobbernaut` | wasteland biome lists + wasteland_fortress_of_solitide.dmm |

---

## Faction pirates — [[modules/npc_ships]]

`voidcrew/modules/npc_ships/code/faction_pirates/`. Seven families × (melee / ranged / captain) + a boss each. All `/mob/living/basic/trooper/pirate/faction/...` on `simple_human.dmi` with **no icon_state** — species + `/datum/outfit/piratecorpse/faction/...` datums define the look.

Crew the 7 `/obj/structure/overmap/ship/npc/pirate/<faction>` ships (`faction_pirate_ships.dm`); instantiated when a ship interior loads, reused for boarding-pod waves. Ships spawned overmap-wide by SSnpc_ships (~4 concurrent) or admin picker. Boss spawns after 3 defeated boarding waves; killing it disables the ship.

| Family | Crew (melee / ranged / captain) | Boss | Species / outfit flavor |
|---|---|---|---|
| Silverscale | Duelist / Marksman / Noble | Highlord (400 HP) | `/datum/species/lizard/silverscale`; sniper uniform + tophat |
| Skeleton (Flying Dutchman) | Swashbuckler / Gunner / Captain | Davy Jones (regenerates) | skeleton species; pirate costume |
| Grey Tide | Tider / Gunner / Tidemaster | The Robust One | human; ancient grey jumpsuit + chameleon mask |
| Lustrous | Scintillant / Coruscant / Radiant | The Radiant One | `/datum/species/ethereal/lustrous`; tunic + raincoat |
| Interdyne | Enforcer / Pharmacist / Director | Director Prime (syringe gun) | human; coroner scrubs + labcoat |
| IRS | Enforcer / Agent / Head Auditor | Chief Auditor | human; IRS suit/hat. (Boss reuses captain spawner; `/chief` outfit unreferenced) |
| Medieval | Footsoldier / Crossbowman / Warlord | The Black Knight (500 HP, 1.3× scale) | human; gambeson + military helm |

---

## Status & known issues

- Status: audit 2026-07-22 → **fix batch applied same day** (uncommitted, compiles clean). Remaining open items are marked below.
- [x] **Broken orphan subtypes** — FIXED 2026-07-22: all six reparented to `/mob/living/basic/...` (`killer_tomato/beach`, `mushroom/beach`, `mega_arachnid/beach`, `turtle/beach`, `crab/beach`, `pet/cat/cak/beach`); biome lists updated; beach shoreline list re-enabled (crab 7 / turtle 4 at 0.3%).
- [x] **Half-orphans** — FIXED 2026-07-22: `watcher/forgotten` and `legion/crystal` are now real mobs ported from LRP with their original sprites (see addendum).
- [x] **Defined but unused** — mostly wired 2026-07-22: shark → ocean dangerous + deep lists; sea crystal → deep-ocean feature (spawned directly, no spawner struct); crystal hivelord + beach brood → beach caves (brood override via `death_spawn_type`); polarbear warrior ported from LRP ("polar warbear", 400 HP, war_paw trophy) and the 15% roll restored; IRS `/chief` outfit → now dresses the Chief Auditor boss + its corpse. Still unused by choice: myriad (`legion/large/wasteland`, megafauna-adjacent — left out of tables), bartender loiterer (no bar placement yet).
- [x] **Beach fish mobs not fishable** — RESOLVED by removal (2026-07-22, later same day): tg fishing was already live on the water turfs, so the entire passive `beachcarp` line (incl. the 7 variants briefly added that morning) was deleted; hostile judge/grump/shark kept; deep water upgraded to the open-`ocean` fish table. Ocean mob density rebalanced (shallow 1.4→0.4, deep 1.4→0.6) since remaining spawns are all hostile.
- [x] `cat_butcher.dm` + `mob_helpers.dm` (dead proc) — deleted, dme updated 2026-07-22.
- [x] ~~hermit projectiletype~~ — see addendum, FIXED.

### 2026-07-22 audit addendum — ALL FIXED same day (uncommitted batch, compiles clean)

- [x] **Ranged hermits never fired** (`projectiletype`/`casingtype` both null → `Shoot()` no-op; wasteland surface was harmless). FIX: hunter fires `.38` casings (25 dmg singles), soldier fires `4.6x30mm` (20 dmg × 4-burst); soldier's junk `speed = 10` → 1; `survivor/random` roller restructured so replacement rolls actually replace.
- [x] **Boat pirate sprites never rendered** (dynamic human appearance overwrites `icon` at runtime). FIX: added `use_dynamic_appearance` var gate to `code/.../trooper.dm` (VOIDCREW EDIT); boat subtypes set it FALSE + explicit `piratemelee`/`pirateranged` states.
- [x] **Dead mob paths on player ships/ruins** — all remapped to `/mob/living/basic/...`: Runtime (boyardee), original cat + slimes + hivebots ×4 + sentinel (metis), Renault (nano_phalanx), Shamebrero (honk), Paperwork + butterfly (dwayne), ranged pirate (hightide), Wags-His-Tail (osprey), Walter the crab (mechaton), witch's cat (jungle_witch), sentinels (jungle_nest/xeno_nest/infested_frigate), mega arachnid (ninjashrine).
- [x] **Alpha wolf couldn't chase** (`speed = 15` movespeed slowdown; lunge was dead commented vars). FIX: speed 2, real `basic_charge` lunge granted at init, new `wolf/alpha` AI controller with `targeted_mob_ability` subtree; fang trophy sprite ported from LRP (state was missing → error icon).
- [x] **`ice_demon/random` no-op roller** → now 15% spawns the **primordial demon** (`old_demon`), ported from LRP: 300 HP flying wall-smashing elite with `-75°` ice-blast volleys; drops 10 bluespace crystals + 20% bluespace anomaly core. Sprite was already in voidcrew `icemoon_monsters.dmi`.
- [x] Jungle `cave/lush` bare mushroom stub → `/mob/living/basic/mushroom`.
- [x] `ocean/deep` empty-feature-list runtime → list now holds the sea crystal (also un-deads that mob).
- [x] Cave den `qdel(spawner_type)` → `qdel(src)` (+ unclosed span fixed); emptied dens now actually disappear.
- [x] `goliath/ancient/wasteland` duplicate definition removed.
- [x] Crystal hivelord/brood `icon_gib = "syndicate_gib"` (nonexistent) → null; hivelord/beach now spawns beach broods via `death_spawn_type` (was spawning red default broods).
- [x] `mob_helpers.dm` dead proc — file deleted, dme updated.
- [x] **Unused art** — spent most of it: `warbear` = polar warbear elite; `old_demon` = primordial demon; LRP sprites ported into new DMIs `voidcrew/icons/mob/watcher.dmi` (forgotten, 54x32), `voidcrew/icons/mob/lavaland_monsters.dmi` (disfigured legion + head), `voidcrew/icons/obj/elite_trophies.dmi` (fang, armor_paw). Still parked: `demonic_miner(+phase2)` (that's the DFM megafauna sprite — banned), `clockwork_defender_enraged`, `ascended_cultist`, `zombie_leather`, `oldcode_syndicate_*`, `hivelord_inactive`, `aquatic.dmi` `*_dying`.
- [x] **Snow planet monoculture** → six distinct tables: snow forest = wolves/bears (legion 50→20), arctic flats = legion country (45), frozen lakes = ice demons (30) + whelps (25), caves = dens/goldgrubs (25), volcanic = whelps (35)/demons (25), IcemoonCaves legion 50→25.
- [x] Shoreline biome had no mobs → crab/turtle list restored on `/datum/biome/beach`.

**Still open after the batch**: fishing-system integration for the fish mobs; bartender loiterer placement; `legion/large/wasteland` (myriad) deliberately left unspawned; live playtest of hermit damage tuning (25×1 / 20×4 volleys) and new snow-biome weights.

## Related systems

- [[modules/mob]] — the module folder these fauna files live in
- [[modules/mob_spawn]] — corpse spawners the hermits drop
- [[modules/npc_ships]] — faction pirate ships/bosses and the overmap spawner
- [[modules/trade]] — outpost traders/loiterers and the shop datums that dress them
- [[modules/missions]] — rescue-mission survivor
- [[modules/colosseum]] — the lanista and the event that spawns its venue
- [[Antag-boons]] — vestige patron/trial/boon design doc
- [[Loot-audit]] — mob spawners as a loot channel; overlapping findings on unused spawners
- [[Progression]] — planets/zones as the difficulty dial these fauna populate

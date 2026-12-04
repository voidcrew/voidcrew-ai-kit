---
name: Other SS13 codebases
description: Other SS13 codebases' GitHub repos surveyed as sources of art, code and ideas — asset licences, which AI framework their mobs use, where their gun sprites and gun code live, and which mobs have already been scouted
type: reference
related: [Mob-catalog, Loot-audit, Loot-economy, Progression]
last-touched: 2026-11-08
---

# Other SS13 codebases

Other codebases' repos that agents have looked at as sources of sprites, code or ideas. Started on 2026-11-07 from three surveys:

- a gun survey of guns we could port;
- a study of why Shiptest's gunfights feel punchier than ours;
- a mob survey of AI mobs we could port.

Paths and licences were checked on that date. Re-check before porting anything: repos move files and change licences.

## Licence rules for porting

- tg and Voidcrew: code AGPL-3.0, assets CC BY-SA 3.0. Assets under **CC BY-SA** port cleanly. Credit the source repo (and the artist where known) in the commit message and PR.
- **CC BY-NC** or **BY-NC-SA** (non-commercial) is allowed: the owner ruled on 2026-11-07 that Voidcrew will never make money, donations included, so non-commercial terms are met. Mark every NC file as a separate licence in an attribution file next to it (like `voidcrew/modules/gun_feel/sound/attribution.txt`), because the rest of our assets are BY-SA and forks that monetize would have to drop it. Goon is still ideas only (see below). Known NC sources:
  - Goonstation and its forks, such as Coolstation. Goon's README also says its code can't be ported to tg codebases, so treat Goon as ideas only: new code, new art.
  - Mojave Sun `mojave/` icons.
  - TGMC sprites after certain commits.
  - Paradise `icons/goonstation` and `icons/tgmc`.
  - Parts of Persistent SS13.
  - Whitesands `goon/`.
  - UristMcStation `goonanimals.dm`.
- A repo that states no asset licence is **unclear**. Ask its developers first.
- Code from any AGPL repo is compatible with ours. Credit it in a file header comment.
- **Third-party IP.** A free or open-source server is still bound by copyright: a free licence doesn't cover someone else's IP. Risk runs from highest to lowest:
  - Ripped game audio and sprites are the highest risk. A DMCA takedown can disable the whole GitHub repo.
  - Fan-drawn versions of recognisable designs are lower risk, but not zero.
  - Generic creatures that only borrow a name are fine after a rename.

  Check every sprite and sound for someone else's game, film or show before porting it, whatever licence the repo states.

## Mob AI frameworks

Only modern tg forks use `/mob/living/basic` with an `ai_controller`, which ports almost unchanged: Nova, Bubberstation, Monkestation and Doppler Shift. Everywhere else the AI has to be rewritten as basic-mob planning subtrees:

- old tg `simple_animal/hostile`: Shiptest, Yogstation, Skyrat13, Coyote Bayou, Aurora, Paradise
- Polaris `ai_holder`, a stance machine: Polaris, VOREStation, Citadel RP
- Eris `superior_animal`: CEV Eris, Sojourn, Occulus
- Bay `simple_animal`: Baystation12, UristMcStation
- Goon `critter`

## Repos

| Codebase | Repo | Built on | Asset licence | Worth looking at |
|---|---|---|---|---|
| Shiptest | [shiptest-ss13/Shiptest](https://github.com/shiptest-ss13/Shiptest) (`master`) | Older tg fork | CC BY-SA 3.0 | Closest game to ours (ships, outposts, frontier factions). About 200 guns split by maker, and shooting feel. Mobs: walkmine, Sav'cla tripod, antlion. |
| Nova Sector | [NovaSector/NovaSector](https://github.com/NovaSector/NovaSector) (`master`) | Current tg | CC BY-SA 3.0 | Company gun lines on current tg code, so they port almost unchanged. Stillcap mob. Successor to Skyrat-tg. |
| Bubberstation | [Bubberstation/Bubberstation](https://github.com/Bubberstation/Bubberstation) (`master`) | Nova downstream | CC BY-SA 3.0, but accepts declared NC art: check per file | Mostly overlaps Nova. Fleshmind faction mobs, whose art licence is unverified. |
| Monkestation | [Monkestation/Monkestation2.0](https://github.com/Monkestation/Monkestation2.0) (`master`) | tg fork | CC BY-SA 3.0 | Code is AGPL. Modules surveyed 2026-11-07 (see below). Guns surveyed 2026-11-07: mostly ports. `monkestation/code/modules/blueshift/` carries Nova's company gun lines (Carwo, Saibasan, Szot, Trappiste, Xhihao), and `microfusion/` is Skyrat's modular energy rifle (MCR-01: swappable phase emitters that heat up, plus barrel and rail attachments drawn on a 40x32 sprite). The only original guns are four dark Assault Ops rifles (`assault_ops/icons/guns/guns.dmi`: ige_assault, ige_smg, ige_shotgun, ige_sniper). There are also mantis arm blades in `cybernetics/`. Stillcap mob. |
| Yogstation | [yogstation13/Yogstation](https://github.com/yogstation13/Yogstation) | Older tg | CC BY-SA 3.0 | Best jungle-planet set anywhere: Jungleland in `yogstation/code/modules/jungleland/` (~15 mobs with alpha variants, King of Tar and jungle dragon bosses). |
| Skyrat13 (legacy) | [Skyrat-SS13/Skyrat13](https://github.com/Skyrat-SS13/Skyrat13) | tg via Citadel | CC BY-SA 3.0 | ~60 mob types in `modular_skyrat/`: hard megafauna, Rogue Process, Gladiator, minerpriest, drakeling, tiger carp. Its four lavaland elites are already in tg. Lumos, Sandstorm and Coyote copy this set, so look here once. |
| UristMcStation | [UristMcStation/UristMcStation](https://github.com/UristMcStation/UristMcStation) | Baystation | CC BY-SA 3.0, except `goonanimals.dm` (NC) | ~90 types in `code/modules/urist/`: huntable fauna, jungle tribe, stalkers, angels, devourer, human hostiles. Art authors unknown. |
| Occulus | [Occulus-Server/Occulus-Eris](https://github.com/Occulus-Server/Occulus-Eris) | CEV Eris | Not stated (Eris lineage) | ~30 types in `zzzz_modular_occulus/`: Siren robots (Nemesis, Conservator, Oracle, Replicant, Composer), Kaiserin roaches, Stranger. Art authors unknown. |
| Persistent SS13 | [Persistent-SS13/Persistent-SS13](https://github.com/Persistent-SS13/Persistent-SS13) | Paradise | Partly NC per README | Small: space worm, winter mobs, jungle animals. Check each sprite. |
| Coyote Bayou | [ARF-SS13/coyote-bayou](https://github.com/ARF-SS13/coyote-bayou) | tg via Citadel | CC BY-SA 3.0, except one MIT folder | ~210 mob types, mostly tied to its setting. Generic ones: giant ants, rattlesnake, flesh horrors, tunnelers, lizardfolk tribe. |
| Hippie Station | [HippieStation/HippieStationdeprecated2020](https://github.com/HippieStation/HippieStationdeprecated2020) | tg | CC BY-SA 3.0 | Gremlins, sharks. The `HippieStation` repo is a tg mirror. |
| Whitesands | [Whitesands13/Whitesands](https://github.com/Whitesands13/Whitesands) | tg | CC BY-SA; `goon/` NC | Became Shiptest; use Shiptest instead. |
| Mojave Sun | [Mojave-Sun/mojave-sun-13](https://github.com/Mojave-Sun/mojave-sun-13) | tg fork | **`mojave/` icons are CC BY-NC-SA**; the rest is BY-SA | Setting-specific weapons and mobs. |
| Doppler Shift | DopplerShift13 on GitHub | Current tg | CC BY-SA 3.0 | Little custom fauna (synthroach reskins). |
| BeeStation, NSV13 | [BeeStation/BeeStation-Hornet](https://github.com/BeeStation/BeeStation-Hornet), [BeeStation/NSV13](https://github.com/BeeStation/NSV13) | tg | CC BY-SA 3.0 | Mimite and redgrub. NSV13 is ship combat. |
| Paradise | [ParadiseSS13/Paradise](https://github.com/ParadiseSS13/Paradise) (`master`) | Own fork | CC BY-SA 3.0, except `icons/goonstation` and `icons/tgmc` | Few guns. Terror spider hive. |
| Aurora | [Aurorastation/Aurora.3](https://github.com/Aurorastation/Aurora.3) (`master`) | Baystation | CC BY-SA 3.0 | Widest sci-fi gun spread: blasters, tesla, particle and gauss guns, faction arms. Bay code, so take sprites only. Great worm mob. |
| Baystation12 | [Baystation12/Baystation12](https://github.com/Baystation12/Baystation12) (`dev`) | Baystation | CC BY-SA 3.0 | Older Bay gun set, not surveyed in depth. Exoplanet fauna is plain. |
| Polaris | [PolarisSS13/Polaris](https://github.com/PolarisSS13/Polaris) | Baystation | CC BY-SA 3.0 | Sif fauna with the best behaviour design: kururak, grafadreka, sakimm, tunneler spider. The code also lives on in Virgo, Citadel RP and Yawn Wider. |
| TerraGov Marine Corps | [tgstation/TerraGov-Marine-Corps](https://github.com/tgstation/TerraGov-Marine-Corps) (`master`) | tg fork, diverged | **Mixed: sprites after certain commits are CC BY-NC** (see its README table) | Heavy sci-fi: plasma rifles, Caliver and Culverin, TX series, railguns. Needs a per-file licence check. |
| CM-SS13 | [cmss13-devs/cmss13](https://github.com/cmss13-devs/cmss13) (`master`) | Own fork | CC BY-SA 3.0 | Realistic military guns by faction (USCM, UPP, TWE, colony, WY). Many sprites need attachment overlays to look complete. |
| CEV Eris | [discordia-space/CEV-Eris](https://github.com/discordia-space/CEV-Eris) (`master`) | Baystation-derived | **Not stated** (README and COPYING cover code only) | Large gritty retro-sci-fi gun set; several guns are built from frame, grip and stock overlays. Mineral golems, Kaiser roach. |
| Sojourn Station | [sojourn-13/sojourn-station](https://github.com/sojourn-13/sojourn-station) (`master`) | Eris fork | Not stated | Mostly the same art as Eris. Termite colony that besieges drills (sprites credited to Polyushko). |
| Goonstation | [goonstation/goonstation](https://github.com/goonstation/goonstation) | Own | **CC BY-NC-SA, code and art** | Ideas only. Brullbar ice stalker. |
| Azure Peak, Vanderlin, Ratwood | on GitHub | Roguetown forks | CC BY-SA per their READMEs | Medieval and tribal weapons; see Melee weapons. |

## Mobs already scouted

On 2026-11-07, each mob below was written up with:

- extracted sprites;
- what players experience;
- an AI summary;
- a verbatim code excerpt pinned to a commit;
- port difficulty and fit.

Pinned commits:

| Repo | Commit |
|---|---|
| Yogstation | `ae2886be95c2` |
| Skyrat13 | `81069e940fcd` |
| Occulus | `8df727ab4cea` |
| UristMcStation | `5cd8d27c7fde` |
| Persistent SS13 | `6ddb64654bea` |
| Coyote Bayou | `af94b33c76df` |
| Polaris | `6cd19fe0dec6` |
| Aurora | `82a514d97b07` |
| Shiptest | `be67d165a25f` |
| Nova | `5ce2bd2215c0` |
| Bubberstation | `f80b21ec1f35` |
| Monkestation | `9c68083e01d1` |
| CEV Eris | `5f7847f26585` |
| Sojourn | `c4d39bd4efea` |
| Paradise | `d2a2bb03d588` |
| Goonstation | `3e27edf0114d` |

Mobs by codebase:

- **Yogstation:**
  - King of Tar (`megafauna/tar_king`, hard port): learns how each player dodges.
  - Emerald spider.
  - Dryads and Wrath of Gaia.
  - Skin twister: fakes distress calls on the victim's own radio channel. Keep it on that headset's network.
  - Runners-up: tar priest, gelatinous giant, meduracha, yellowjacket, mosquito.
- **Skyrat13:** Rogue Process (easy port), the Gladiator, and the Necropolis Priest (`elite/minerpriest`).
- **Occulus:** Nemesis strider, Conservator (fortifies derelicts), Oracle; Replicant as runner-up.
- **UristMcStation:** panther/cougar, Black Ops stalker.
- **Persistent SS13:** space worm. It's segmented, and tg has no framework for segmented mobs.
- **Coyote Bayou:** giant ant colony, lizardfolk war-band, giant rattlesnake, flesh horrors, tunneler pack.
- **Polaris:** kururak, grafadreka, sakimm, tunneler spider.
- **Aurora:** great worm (sarlacc).
- **Shiptest:** walkmine, Sav'cla tripod, antlion.
- **Nova and Monkestation:** stillcap.
- **Bubberstation:** fleshmind human.
- **CEV Eris:** mineral golems, Kaiser roach.
- **Sojourn:** termite colony.
- **Paradise:** terror spiders.
- **Goonstation:** Brullbar (ideas only).

Before porting a mob, check Voidcrew's own idle stock. On 2026-11-07, 255 AI-driven mob types and 50 player-controlled ones in Voidcrew's build were spawned by no Voidcrew code or map. Putting one of those into a biome list or ruin is cheaper than a port. [[Mob-catalog]] covers Voidcrew's own mobs.

## Melee weapons (surveyed 2026-11-08)

A survey on 2026-11-08 found 1,655 melee weapons from 25 codebases that Voidcrew doesn't have. Weapons were found by parsing each repo's item code, and sprites already in our build were removed by pixel comparison.

- **Take first:** Shiptest (boarding axes, hullsplitter, breaching sledge, sabres, flyssa), Yogstation (tg code, original art), CEV Eris (NeoTheology, One Star and Moebius lines plus junk-built weapons; no art licence stated, so ask first).
- **Medieval and tribal:** Azure Peak, Vanderlin (adds Stonekeep's east-Asian set) and Ratwood are CC BY-SA per their READMEs, with ~750 weapons between them. Sprites only.
- **Special mechanics:** the survey rates 230 weapons that do more than plain damage; 40 fit Voidcrew. Recurring ideas we lack: cleave (Aurora, Polaris), reach-2 polearms and whips (we only use reach on tongs and the extendo-hand), reagent-injecting blades (Monkestation venom knife, Eris, Sojourn, Skyrat13), fuel or cell powered weapons (TGMC rocket sledge, Sojourn Firebrand, Bubber Opôr), breaching sledgehammers (Shiptest, Yogstation), and Paradise's intent-switching breach cleaver. Read from code only; nothing was run.
- **Roster plan (2026-11-08, not approved yet):** the survey's roster plan merges the special weapons into 31 to build (6 green, 20 yellow, 4 red, 1 relic), each with zone, source, gap, gore hook and abuse note. The heavy line (sledgehammer, power sledge, rocket sledge, war pick) hangs on one shared "overhead crush" element copied from tg's kneecapping element, which leaves head crushes to hyperviolence's skull crit and `hv_blow_bursts`. Gore-code gaps found: thrown weapons and punches can't land aimed crits, and burn severs still spray.
- **Licence notes:** TGMC art after commit 92ee94d is CC BY-NC. Civ13, Eris, Sojourn and Occulus state no art licence.

## Where the gun sprites live

- **Shiptest:** `icons/obj/guns/manufacturer/<maker>/48x32.dmi`. Makers: scarborough, hunterspride, solararmories, serene_outdoors, eoehoma, clip_lanchester, inteq, etherbor, frontier_import, cybersun, hermits, warra_sharplite. Also `icons/obj/guns/projectile.dmi`, `energy.dmi` and `48x32guns.dmi`. Projectile, tracer, muzzle and impact sprites are in `icons/obj/projectiles*.dmi`.
- **Nova:** `modular_nova/modules/modular_weapons/icons/obj/company_and_or_faction_based/<company>/`. Companies: carwo_defense_systems, szot_dynamica, trappiste_fabriek, xhihao_light_arms, saibasan, bolt_fabrications, archon_combat_systems, nanotrasen_armories, scarborough_arms, syndicate_armaments, veldjen-kuiper_armories, aethon_arms. Also `modular_nova/modules/tarkon/` and `icons/obj/weapons/guns/lahtil39.dmi`.
- **TGMC:** `icons/obj/items/guns/{pistols,rifles,shotguns,submachineguns,machineguns,marksman,energy,special}{,64}.dmi`, plus `plasma64.dmi`.
- **CM-SS13:** `icons/obj/items/weapons/guns/guns_by_faction/<faction>/<type>.dmi`.
- **Aurora:** `icons/obj/guns/faction/<faction>/<gun>.dmi`, one file per gun.
- **Eris:** `icons/obj/guns/{projectile,energy,launcher}/<gun>.dmi`, one file per gun.
- **Mojave Sun:** `mojave/icons/objects/guns/guns_{inventory,world}.dmi`.

## Artifact systems

Surveyed 2026-11-07.

- **Nova `modular_nova/modules/xenoarchartifacts/`** (`5ce2bd2215c0`): ported from TauCeti, on current tg. Strange-rock boulders, stabilise and dig, about 16 primary and 12 secondary effects, harvester and utilizer. It has no export or research hook. This is the best base.
- **Bay xenoarch lineage** (Bay, Polaris, VORE, Aurora): the same 2012–13 system. VORE (`9335d66b9fdf`) is the best maintained, with an effect component and tgui screens. Polaris has the richest effects and rarity tiers.
- **Bay artifact sprites that match Goon art.** A pixel comparison against Goon's artifact DMI matched Bay `ano00`, `ano20`, `ano30`, `ano40` and `ano50` at 67–96% identical pixels. These are Nova `artifact_1` and `artifact_3` to `artifact_6`, and `artifact_2` is drawn in the same wizard style. Treat all six as Goon NC even though the repos label them BY-SA. The other large artifacts (Bay `ano10` and `ano60`+, Polaris/VORE extras, Aurora crystals) matched nothing in Goon and are clean.
- **BeeStation `code/modules/xenoarchaeology/`** (`42b06255412e`): clean BY-SA, by DrDuckedGoose. Players deduce traits and label them, and label accuracy sets the sale price. It is on a diverged tg, so the port is medium-high. The blob art reads as goo, not relics.
- **Monkestation `code/modules/art_sci/`: do not port.** It uses Goon NC sprites and sounds and Goon's design. tg closed it as PR #79239 for that reason.
- **Others:** Shiptest planet anomalies (10 types, clean). tg gizmos (`code/modules/research/gizmo/`) arrive with the next upstream merge. Nova and Skyrat strange rocks make a cheap dig layer, and Skyrat13 has relic sprites. Eris and Sojourn oddities state no licence, so use them for ideas only. Yogstation has no artifact system.

## Shiptest shooting-feel code

These are the reasons Shiptest gunfights feel punchier. A port of the first four, the `gun_feel` module, was in progress on branch `feature/gun-feel` as of 2026-11-07.

- **Directional camera kick.** `recoil_camera()` in `code/modules/mob/mob_helpers.dm`, called from `simulate_recoil()` in `code/modules/projectiles/gun.dm`. Recoil strength is multiplied by `world.icon_size`, so recoil 1 moves the camera a full tile.
- **Muzzle flash and light.** `handle_muzzle_flash()` in `code/modules/projectiles/gun.dm`. The `/obj/effect/muzzle_flash` effect is in `code/game/objects/effects/temporary_visuals/miscellaneous.dm`.
- **Flying casings.** `code/datums/components/movable_physics.dm` and `code/controllers/subsystem/processing/movable_physics.dm`, called from `on_eject()` in `code/modules/projectiles/ammunition/_ammo_casing.dm`.
- **Shouldering.** `wield_delay`, wielded and unwielded `spread`, and wield slowdown, in `code/modules/projectiles/gun.dm`.
- **Bullet streak sprite.** The base `/obj/projectile/bullet` uses icon_state `gauss` (`code/modules/projectiles/projectile/bullets.dm`).
- **Near-miss whizz and flinch, and ricochets.** `near_miss_sound` and per-material hitsounds in `code/modules/projectiles/projectile.dm`.

Further differences found on 2026-11-07 (Shiptest path, then ours). Not yet ported:

- **Fire-sound pitch.** Shiptest sets `vary_fire_sound = FALSE` on every ballistic base class. Ours is TRUE (`code/modules/projectiles/gun.dm:28`), so each shot plays at a random 0.73x to 1.25x. Our `sound/items/weapons/gun/shotgun/shot_alt.ogg` is 96 kHz and plays at a third to half speed.
- **Gunshot files.** Shiptest's `sound/weapons/gun/**` has 251 files, mostly stereo with 3 to 5 second tails, and none is identical to ours. CC BY-SA by README; the files' original sources aren't traced.
- **Bullet speed.** Shiptest `speed` is deciseconds per tile (tiles/s = 10/speed); ours is tiles per decisecond (tiles/s = 10*speed). Shiptest: pistol 25, rifle 33, sniper 50 tiles/s (`code/__DEFINES/projectiles.dm`). Ours: 12.5 for every normal bullet. Shiptest pairs this with lower damage (9mm 20 against our 30).
- **Hit flinch.** `apply_damage()` calls `shake_animation(damage)` (`code/modules/mob/living/damage_procs.dm`, `code/__HELPERS/matrices.dm`). We have no flinch, and our hit sound volume is `vol_by_damage()`, which gives 30 for a 9mm.
- **NPC blood.** Our `/mob/living/basic/trooper` types, pirates included, have `blood_volume = 0`, so `create_projectile_hit_effects()` makes no splatter.
- **Semi-auto cadence.** Shiptest sets the click cooldown to the gun's `fire_delay` (`gun.dm` `shoot_live_shot`). Ours is always `CLICK_CD_RANGE`, 0.4 s (`code/modules/projectiles/ammunition/_firing.dm`).
- **Handling.** Safeties with a padlock overlay (`icons/obj/guns/safety.dmi`), an ammo-counter HUD (`code/modules/projectiles/guns/gunhud.dm`, `icons/hud/gun_hud.dmi`), Shift+Z aim-down-sights on every wielded gun, the slot-based `attachment_holder` component, single-action revolver hammers, gun wear and jams with a cleaning kit, per-model reload sounds, and loose rounds loading one at a time.
- **Neither has** distant gunshot sounds, hitmarkers, barrel smoke or ragdolls.

## Gore sources (surveyed 2026-11-07)

Voidcrew already has tg's wounds, dismemberment, flying hitsplatter, cranial fissure, and natural decapitation (`voidcrew/edits/surgery/decapitation.dm`). Basic-mob NPCs mostly have `blood_volume = 0`, so they never splatter. Hippie's famous wall/clothes splatter is already in tg.

**Port no gore audio from any of these.** Where their sound files came from is unclear.

| Feature | Source (commit) | Licence | Port |
|---|---|---|---|
| Gun execution: point-blank head shot, head gibs at 80+ dmg | CM-SS13 `code/modules/projectiles/gun.dm` `handle_battlefield_execution` (e9b299d2) | AGPL / CC BY-SA | Medium |
| Headshot (3 sizes) and limb-stump overlays | CM-SS13 `icons/mob/humans/dam_human.dmi`, `update_headshot_overlay` | CC BY-SA | Medium (new overlay layer) |
| One bold combined wound line ("An artery is torn! The arm is severed!") | Septic Shock `COMSIG_CARBON_ADD_TO_WOUND_MESSAGE` (Fennec82/SS13-Septic-Shock-Redux c40759d4) | Code AGPL; art uncredited | Low |
| Brain burst and gut spill | Septic `modular_septic/.../wounds/organic/spilling.dm`; Skyrat13 `disembowel.dm` | Redraw art | Low-medium |
| Gut tether beam after disembowelment | Vanderlin `code/datums/wounds/spill.dm` (1fc0bf8) | CC BY-SA | Medium |
| Aimed crits: eye gouge, tongue, carotid, skull | BLACKSTONE `bodypart_wounds.dm` `try_crit`; Vanderlin `_wound.dm` | Ideas; body art needs redraw | Medium |
| 8-direction spray/squirt decals, drench, wall splatter | Azure Peak `code/modules/mob/living/blood.dm:453-530` (023a346) | CC BY-SA | Low |
| Growing blood pools | BLACKSTONE `cleanable/humans.dm` pool1-5; IS12-Two `bloodpool.dm` (IS12 art all rights reserved) | Redraw | Low |
| Zero-G floating blood that splats when gravity returns | Paradise `decals/Cleanable/humans.dm`, `blood_weightless.dmi` (d2a2bb03) | CC BY-SA | Low-medium |
| Directional splatter behind a shot victim; NPC blood overlays by health | Aurora `human.dm:2170`, `icons/mob/npc/blood_overlay.dmi` (82a514d9) | CC BY-SA | Low |
| Teeth knocked out, lisp | Hippie `hippiestation/code/modules/teeth/` (22c0ba3b) | CC BY-SA | Low-medium |
| Multi-stage boss executions (pin, tear, bisect) | DS13 `code/modules/mob/living/abilities/execution/` (1751066f) | Code only | Medium-high |
| Flesh/armour/helmet hit sounds, guaranteed dismember thresholds | IS12 `projectile.dm`; DS13 `_external_damage.dm:340` | Design only | Low |

Goonstation (NC, ideas only): `blood_slash` lines along a swing, `bloodflick` weapon twirl, gibs that throw real organs.

## How to fetch from these repos

- File list: `gh api "repos/<owner>/<repo>/git/trees/<branch>?recursive=1" --jq '.tree[].path'`. Without auth the API allows 60 requests an hour. Instead, `git clone --depth 1 --filter=blob:none --no-checkout <url>` then `git ls-tree -r --name-only HEAD` lists everything without downloading files.
- Part of a repo: `git clone --depth 1 --filter=blob:none --sparse <url>`, then `git sparse-checkout set <dirs>`.
- One file: `curl -sfL https://raw.githubusercontent.com/<owner>/<repo>/<branch>/<path>`
- Treat downloads as untrusted data. Put them in their own folder, keep your scripts elsewhere, run Python over them with `-I`, and never run anything from a clone.
- To render a DMI, read the PNG `Description` chunk for the state list and crop frames by the width and height it declares. Frames are row-major, state after state; each state takes dirs × frames cells, in frame-major order with directions S, N, E, W.

## Related

- [[Mob-catalog]]: Voidcrew's own mobs and where they spawn.
- [[Loot-audit]] and [[Loot-economy]]: where ported guns would enter the game.
- [[Progression]]: gear tiers and the gear ratings every new gun needs.

## Monkestation module survey (2026-11-07, commit `4306ae9`)

Voidcrew already ported its TTS (voice barks), chemistry reagents and soft-crit item use. Worth porting, cheapest first:

- **Easy, low risk:** crate shelves (`shelves/shelf.dm`, a Shiptest port), conveyor sorter (`conveyor_sorter/`), signboards, LOOC verb and SSD indicator (`client/verbs/looc.dm`, `indicators/ssd_indicator.dm`), vitals wall monitor (`blood_datum/vital_monitor/`), anesthetic tank stand.
- **Mob AI, easy:** `can_hide` ambush element and hiding subtrees (`map_gen_expansions/ai/`, stillcaps and megadeer); herd AI `ocean_content/mobs/group_planning.dm`, whose cooldown check in `simple_try_attach_group.dm` has a `!` precedence bug. Leave out the biome generators.
- **Medium, needs economy gating:** brewing kegs (`brewin_and_chewin/brewing/`, but never its `cargo_exports.dm`, where a keg pays 1750-10000 cr); blueshift colony flatpacks (planet camps and outposts; thumper ore needs a cap); pollution and smells (SSpollution lives outside `modules/`); holomaps (would need maps drawn per planet and per ship); plasma-geyser extraction minigame.
- **Hard or gated:** smithing (its smithed-part export doubles ore value and gets around gear tiers), ammo workbench, microfusion, modular_guns (its host code is outside `modules/`).
- **Already in tg:** flipped tables (`/obj/structure/table/proc/flip_table`, right-click; bounty and prison boss code use it). Only small gaps: glass tables never set `is_transparent`, and there's no flip cooldown or pacifist handling.
- **Don't port:** liquids (memory and CPU, flooding abuse), PTL (unlimited credits from power), trading lootboxes, machining jewelry exports, wiremod_chem synthesizer, virology, store/loadouts/donator/job_xp (would sell things at character setup), NTSL, storytellers, antag modules.

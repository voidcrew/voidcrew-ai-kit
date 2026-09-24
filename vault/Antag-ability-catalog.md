---
name: Antag ability catalog
description: Master list — every TG antagonist, every ability, keep/cut verdict and decoupling notes, for the antag-den acquisition system
type: design
---

# Antag ability catalog

Master worklist for [[Antag-boons|Antag-extraction]]: every antagonist in `code/modules/antagonists/` (45 subdirs + voidcrew's own), their ability kits, and a keep/cut/adapt verdict per ability. Filter applied: **KEEP** offense/defense/mobility/utility; **CUT** impersonation, social subversion, hidden-objective mechanics.

## Summary

**Counts** (verified against code 2026-07-15):
- **45** TG antagonist subdirs enumerated (+ 3 voidcrew antag files, 1 edit)
- **~160** ability/kit rows cataloged in the tables below (some rows group families, e.g. wizard perks, abductor glands)
- Verdicts: **76 KEEP**, **39 ADAPT**, **45 CUT** (+17 skip rows for fauna/event datums). Roughly ⅓ cut, as Antag-extraction predicted.
- 24 of the 45 subdirs have **no usable ability kit** (role/gear/event-only) — enumerated at the bottom.

**The granting primitive** (what we build on):
- All modern abilities are `/datum/action` datums. Spells are `/datum/action/cooldown/spell` (`code/modules/spells/spell.dm`); granting is just `var/datum/action/cooldown/spell/S = new path(user.mind || user); S.Grant(user)`. Target the **mind** to persist across body transfers, the mob to make it body-bound.
- **Existing item precedent:** `/obj/item/book/granter/action/spell` (`code/game/objects/items/granters/magic/_spell_granter.dm`) — a book *anyone* can read to permanently learn a spell. ~13 spells already ship as granter books (fireball, smoke, blind, forcewall, knock, charge, lightning bolt, mindswap, sacred flame, summon item...), plus martial-art granters (CQC, Sleeping Carp, Plasma Fist). This is the consumable "one-use spellbook" delivery format, already built.
- **Gating is flag-based, not role-based:** `spell_requirements` bitflags (`code/__DEFINES/magic.dm`) — `SPELL_REQUIRES_WIZARD_GARB`, `SPELL_REQUIRES_NO_ANTIMAGIC`, `SPELL_REQUIRES_MIND`, `SPELL_REQUIRES_STATION`, `SPELL_REQUIRES_HUMAN`. Wizard spells need only a one-line subtype (`spell_requirements = NONE`) to work for anyone. Several strong spells already ship with `NONE`: shadow walk, bloodcrawl.
- **Organ precedent:** organs grant actions via `organ.actions_types` — xeno glands (`code/modules/mob/living/carbon/alien/organs.dm`), nightmare organs, abductor glands all give a human powers when implanted. This is the dissection/surgery delivery route.

**First implementation wave (best kit × lowest decoupling cost × den theme):**
1. **Wizard** — zero role coupling; granter-book item already exists; ~35 spells. Den: ruined wizard tower.
2. **Nightmare** — 2 organs + 1 blade, all already item-shaped; shadow walk has `spell_requirements = NONE`. Den: lightless derelict.
3. **Xeno glands** — organ implants that already work on humans, untouched code. Den: infested hive ruin (dissection route).
4. **Changeling** — best body-horror kit (~15 keepers); single coupling point (chem pool on antag datum) to swap for a component/organ. Den: flesh pit.
5. **Space ninja** — kit is 100% gear (katana + MOD modules), drop-in loot. Den: Spider Clan dojo.
6. **Heretic** — biggest spell roster after wizard; ~60% of spells have no `IS_HERETIC` check at all. Den: eldritch shrine.
7. **Abductor** — 15 glands + gear, organ-shaped already. Den: crashed saucer.
8. **Cult (blood-magic subset)** — stun/teleport/EMP/blood-rites port well; runes and team stay cut. Den: blood shrine.

---

## Changeling

Shapeshifting parasite — biological powers bought with DNA points, fueled by a chemical pool.

Files: `code/modules/antagonists/changeling/powers/*.dm`, types `/datum/action/changeling/*`.

| Ability                                                         | Effect                                   | Code path                       | Coupling                 | Verdict                                                   |
| --------------------------------------------------------------- | ---------------------------------------- | ------------------------------- | ------------------------ | --------------------------------------------------------- |
| Arm Blade                                                       | Arm becomes 25f cleaving blade           | `powers/mutations.dm`           | base-class               | KEEP                                                      |
| Tentacle                                                        | Ranged grab, yank items/victims          | `powers/mutations.dm`           | base-class               | KEEP                                                      |
| Organic Shield                                                  | Arm becomes bone shield                  | `powers/mutations.dm`           | base-class               | KEEP                                                      |
| Chitinous Armor                                                 | Grow full-body armor                     | `powers/mutations.dm`           | base-class               | KEEP                                                      |
| Hive Head (bees/legion)                                         | Head produces attack swarm               | `powers/mutations.dm`           | base-class               | ADAPT — summon swarm, retune faction                      |
| Fleshmend                                                       | Rapid brute/burn/oxy self-heal           | `powers/fleshmend.dm`           | base-class               | KEEP                                                      |
| Regenerate                                                      | Regrow limbs/organs, restore blood       | `powers/regenerate.dm`          | base-class               | KEEP                                                      |
| Anatomic Panacea                                                | Cure disease/toxins/traumas/radiation    | `powers/panacea.dm`             | base-class               | KEEP                                                      |
| Reviving Stasis                                                 | Fake death, then self-revive             | `powers/fakedeath.dm`           | base-class               | ADAPT — keep as "second life", drop the deception framing |
| Gene Stim (Adrenaline)                                          | Instant stun recovery + stun resist      | `powers/adrenaline.dm`          | base-class               | KEEP                                                      |
| Biodegrade                                                      | Dissolve cuffs/restraints                | `powers/biodegrade.dm`          | base-class               | KEEP                                                      |
| Strained Muscles                                                | Sprint speed at stamina cost             | `powers/strained_muscles.dm`    | base-class               | KEEP                                                      |
| Resonant Shriek                                                 | AoE deafen/confuse humans                | `powers/shriek.dm`              | base-class               | KEEP                                                      |
| Technophagic Shriek                                             | AoE EMP scream (lights, headsets, doors) | `powers/shriek.dm`              | base-class               | KEEP                                                      |
| Void Adaption                                                   | Immunity to space/pressure/cold          | `powers/void_adaption.dm`       | base-class               | KEEP                                                      |
| Darkness Adaptation                                             | Night vision toggle                      | `powers/darkness_adaptation.dm` | base-class               | KEEP                                                      |
| Augmented Eyesight                                              | Vision penetrates walls (thermals)       | `powers/augmented_eyesight.dm`  | base-class               | KEEP                                                      |
| Chameleon Skin                                                  | Fade to near-invisible when still        | `powers/chameleon_skin.dm`      | base-class               | KEEP — stealth utility, not identity theft                |
| Lesser Form                                                     | Turn into a monkey (vents)               | `powers/lesserform.dm`          | base-class               | ADAPT — polymorph-self utility                            |
| Spread Infestation                                              | Spawn a loyal giant spider               | `powers/spiders.dm`             | base-class               | ADAPT — summon, retune faction                            |
| Absorb DNA                                                      | Steal identity by strangling             | `powers/absorb.dm`              | changeling DNA bank      | CUT — impersonation core                                  |
| Transform                                                       | Become stored identity                   | `powers/transform.dm`           | DNA bank                 | CUT                                                       |
| Extract DNA Sting / Transformation Sting / False Armblade Sting | Covert stings on victims                 | `powers/tiny_prick.dm`          | DNA bank                 | CUT — covert-sabotage mechanics                           |
| Mimic Voice                                                     | Copy any voice                           | `powers/mimic_voice.dm`         | base-class               | CUT — social subversion                                   |
| Digital Camouflage                                              | Invisible to station cameras             | `powers/digitalcamo.dm`         | base-class               | CUT — station-security-specific                           |
| Pheromone Receptors                                             | Track other changelings                  | `powers/pheromone_receptors.dm` | changeling-vs-changeling | CUT                                                       |
| Last Resort (headcrab)                                          | Suicide into brain-parasite respawn      | `powers/headcrab.dm`            | changeling respawn loop  | CUT                                                       |
| Defib Grasp                                                     | Shock anyone defibbing you               | `powers/defib_grasp.dm`         | base-class               | CUT — anti-revival niche                                  |

- **One coupling point:** every power extends `/datum/action/changeling`, whose base `Trigger()` calls `IS_CHANGELING(user)` and spends `chem_charges` stored on `/datum/antagonist/changeling` (`changeling_power.dm:49-89`). Swap that for a `chemical pool` component or a "changeling gland" organ and the whole keep-list ports at once.
- Alternative cheap route: convert chem costs to plain cooldowns per power (each power is otherwise self-contained).
- Suggested tier: **T2** for singles (fleshmend, armblade via injector), **T3** for the full "biomass" organ that unlocks the pool.

## Wizard

Classic battlemage — the largest and cleanest spell roster in the game.

Files: `code/modules/antagonists/wizard/equipment/spellbook_entries/*.dm`; spells live in `code/modules/spells/`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Fireball | Explosive projectile | `/datum/action/cooldown/spell/pointed/projectile/fireball` | garb flag only | KEEP (granter book exists) |
| Magic Missile | Homing stun volley | `/spell/aoe/magic_missile` | garb flag | KEEP |
| Lightning Bolt | Chain lightning | `/spell/pointed/projectile/lightningbolt` | garb flag | KEEP (book exists) |
| Tesla Blast | Charged tesla beam | `/spell/charged/beam/tesla` | garb flag | KEEP |
| Spell Cards | Rapid-fire tracking cards | `/spell/pointed/projectile/spell_cards` | garb flag | KEEP |
| Arcane Barrage / Lesser Summon Guns | Infinite conjured weapons | `/spell/conjure_item/infinite_guns/*` | garb flag | KEEP |
| Smite | Explode a target by touch | `/spell/touch/smite` | garb flag | KEEP |
| Flesh to Stone | Petrify target | `/spell/touch/flesh_to_stone` | garb flag | KEEP |
| Blind | Blind a target at range | `/spell/pointed/blind` | none (book exists) | KEEP |
| Mutate | Hulk-out: laser eyes + strength | `/spell/apply_mutations/mutate` | garb flag | KEEP |
| Rod Form | Become an immovable rod | `/spell/rod_form` | garb flag | KEEP (T4 — griefy but glorious) |
| Splattercasting / Exsanguinating Strike | Blood-cost casting, bleed strikes | `/spell/splattercasting`, `/spell/sanguine_strike` | garb flag | KEEP |
| Time Stop | Freeze everyone nearby | `/spell/timestop` | garb flag | KEEP (T4) |
| Force Wall | Impassable wall | `/spell/forcewall` | none (book exists) | KEEP |
| Smoke | Choking smoke cloud | `/spell/smoke` | none (book exists) | KEEP |
| Repulse | AoE throwback | `/spell/aoe/repulse/wizard` | garb flag | KEEP |
| Disable Tech | Targeted EMP | `/spell/emp/disable_tech` | garb flag | KEEP |
| Thrown Lightning | Conjure throwable lightning packets | `/spell/conjure_item/spellpacket` | garb flag | KEEP |
| The Traps! / Lesser Summon Bees / Summon Simians | Conjure hazards/minions | `/spell/conjure/*` | garb flag | KEEP |
| Blink | Short-range random teleport | `/spell/teleport/radius_turf/blink` | garb flag | KEEP |
| Teleport | Area-choice teleport | `/spell/teleport/area_teleport/wizard` | garb flag | KEEP |
| Ethereal Jaunt | Phase through walls | `/spell/jaunt/ethereal_jaunt` | garb flag | KEEP |
| Swap | Trade places with target | `/spell/pointed/swap` | garb flag | KEEP |
| Knock | Open all nearby locks | `/spell/aoe/knock` | none (book exists) | KEEP |
| Summon Item | Bind & recall an item to hand | `/spell/summonitem` | none (book exists) | KEEP |
| Charge | Recharge magic items/cells | `/spell/charge` | none (book exists) | KEEP |
| Wild Shapeshift | Turn into animal forms | `/spell/shapeshift/wizard` | garb flag | KEEP |
| Soul Tap | Sacrifice max health to reset cooldowns | `/spell/tap` | garb flag | KEEP |
| Spacetime Distortion | Scramble terrain visually | `/spell/spacetime_dist` | garb flag | ADAPT |
| Perks: Four Hands, Worm Born, Déjà vu, Transparence, Magnetism, Heart Eater, Slime Friends | Passive traits (extra hands, revive-as-worm, position rewind, translucency...) | `spellbook_entries/perks.dm` | applied via spellbook | ADAPT — re-wrap as trait-granting consumables |
| Mindswap | Steal a body | `/spell/pointed/mind_transfer` | none | CUT — impersonation |
| Bind Soul (lichdom) | Phylactery immortality | `/spell/lichdom` | garb flag | CUT — round-warping |
| Scream For Me / Barnyard / Tie Shoes / Chuuni | Torture/joke curses | various | — | CUT — joke/cruelty |
| Rituals: Summon Guns/Magic/Events, Curse of Madness, Mass Teaching | Round-wide chaos events | `spellbook_entries/summons.dm` | wizard datum | CUT — event-scale |
| Item entries (staffs, wands, Mjolnir, armor...) | ~20 artefact items | `spellbook_entries/{offensive,defensive}.dm` | none — items | out of scope → loot pipeline |

- **Lowest decoupling cost in the game:** no wizard spell checks an antag datum; the only gate is `spell_requirements = SPELL_REQUIRES_WIZARD_GARB|SPELL_REQUIRES_NO_ANTIMAGIC` (default in `spell.dm:73`). One subtype per spell clearing the garb bit, or sell "casting robes" at the den.
- The granter-book item is the ready-made delivery vehicle; `true_random` book proves arbitrary spell → book generation works.
- Tiering by spell power: T1 knock/smoke/blind → T2 fireball/jaunt → T3 mutate/barrage → T4 time stop/rod form.

## Heretic

Eldritch scholar — 8 lore paths of spells plus a knowledge/ritual tree.

Files: `code/modules/antagonists/heretic/magic/*.dm`, knowledge in `heretic/knowledge/*.dm`. 17 of 43 magic files check `IS_HERETIC`; the rest are clean spells.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Mansus Grasp | Signature disabling touch (knockdown+damage) | `magic/mansus_grasp.dm` | `IS_HERETIC` in `can_cast_spell` | ADAPT — strip check |
| Ashen Passage | Short jaunt through walls | `magic/ash_jaunt.dm` | clean | KEEP |
| Volcano Blast | Chain fire beam between targets | `magic/fire_blast.dm` | IS_HERETIC | ADAPT |
| Fire Cascade / Oath of Flame | Expanding fire ring around caster | `magic/ash_ascension.dm` | clean | KEEP |
| Nightwatcher's Rebirth | Drain soot-marked victims to self-heal | `magic/nightwatcher_rebirth.dm` | IS_HERETIC (mark system) | ADAPT — decouple from mark |
| Apetra Vulnera | AoE reopen wounds / mass bleed | `magic/apetravulnera.dm` | IS_HERETIC | ADAPT |
| Blood Siphon | Drain target's health+blood into self | `magic/blood_siphon.dm` | clean | KEEP |
| Cleave | AoE bleeding/burn curse | `magic/blood_cleave.dm` | clean | KEEP |
| Knit Flesh | Remove organs / raise ghouls bloodlessly | `magic/flesh_surgery.dm` | ghoul system | ADAPT — keep surgery, cut ghouls |
| Void Blast | Cone of freezing void | `magic/void_cold_cone.dm` | IS_HERETIC | ADAPT |
| Void Phase | Long-range blink with AoE at both ends | `magic/void_phase.dm` | IS_HERETIC | ADAPT |
| Void Pull | Yank all nearby victims to you | `magic/void_pull.dm` | IS_HERETIC | ADAPT |
| Void Prison | Freeze a target in a void bubble | `magic/void_prison.dm` | clean | KEEP |
| Void Conduit | Portal that leaks pressure-killing void | `magic/void_conduit.dm` | IS_HERETIC | ADAPT |
| Space Phase | Jaunt via space tiles | `magic/space_crawl.dm` | clean | KEEP |
| Rust Formation | Raise rusted wall | `magic/rust_construction.dm` | IS_HERETIC | ADAPT |
| Entropic Plume | Cone that rusts/blinds/poisons | `magic/rust_wave.dm` | IS_HERETIC | ADAPT |
| Rust Charge | Rhino charge, breaks everything crossed | `magic/rust_charge.dm` | clean | KEEP |
| Furious Steel | 3 orbiting throwable blades | `magic/furious_steel.dm` | IS_HERETIC | ADAPT |
| Realignment | Channel: rapid stun/stamina recovery | `magic/realignment.dm` | clean | KEEP |
| Star Blast / Star Touch | Cosmic projectile / tether beam | `magic/star_blast.dm`, `star_touch.dm` | partially clean | KEEP |
| Cosmic Rune | Paired teleport runes | `magic/cosmic_runes.dm` | clean | KEEP |
| Cosmic Expansion | Deploy cosmic damage field | `magic/cosmic_expansion.dm` | clean | ADAPT |
| Cloak of Shadow | Concealing darkness shroud | `magic/shadow_cloak.dm` | clean | KEEP |
| Mirror Walk | Travel between mirrors | `magic/mirror_walk.dm` | clean | KEEP — niche mobility |
| Expand Sight | See further/through obstacles | `magic/expand_sight.dm` | clean | KEEP |
| Eldritch Blind / Energetic Pulse | Blind burst / knockback pulse | `magic/eldritch_blind.dm`, `eldritch_emplosion.dm` | clean | KEEP |
| Caretaker's Last Refuge | Become untouchable ghost-form (can't act) | `magic/caretaker.dm` | clean | ADAPT — escape tool |
| Burglar's Finesse | Pickpocket at range | `magic/burglar_finesse.dm` | clean | CUT — theft/social |
| Moon path (Touch of Madness, Lunar Parade, Ringleaders Rise, Smile of the Moon, Moonlight Echo, Wolves among Sheep) | Mass hallucination/insanity kit | `magic/madness_touch.dm` etc. | mixed | CUT — social subversion path |
| Mind Gate / Manse Link / Eldritch Telepathy | Mind-reading / telepathic network | `magic/mind_gate.dm`, `manse_link.dm` | mixed | CUT |
| Ascension finales (Ascended Shapechange, Shed Form, etc.) | Round-end god forms | `magic/*ascension*.dm` | ritual system | CUT — endgame-scale |
| Knowledge/ritual tree, marks, living heart, sacrifice | Progression + objective scaffolding | `heretic_knowledge.dm` etc. | heretic datum throughout | CUT — this is the role, not the powers |
| Heretic items (blades, armor, madness mask, curios) | Gear | `heretic/items/*.dm` | some IS_HERETIC on-hit checks | → loot pipeline (patch checks) |

- Two spell classes: **clean** (no role check — grantable today) and **IS_HERETIC-gated** (~17 files, usually one `can_cast_spell` line or an on-hit check — trivial per-spell patches).
- The heretic **focus/amulet gate** (`TRAIT_ALLOW_HERETIC_CASTING`) is already item-shaped — a den-sold amulet can be the "license" for the gated spells if we keep it.
- Path structure maps beautifully to dens: an ash shrine, a rust shrine, a void shrine each selling their path's 3-4 spells. Tier within path: T2 entry spell → T3 blade/charge → T4 void prison.

## Cult of Nar'Sie

Blood cultists — team conversion antag with blood-magic spells, runes, and constructs.

Files: `code/modules/antagonists/cult/*.dm`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Stun (aura) | Touch stun + mute | `blood_magic.dm` | `IS_CULTIST` (12 checks in file) | ADAPT |
| Teleport (aura) | Rune-network teleport | `blood_magic.dm` | cult runes | ADAPT — retarget to beacons |
| Electromagnetic Pulse | Touch-range EMP | `blood_magic.dm` | IS_CULTIST | KEEP — trivial strip |
| Shadow Shackles | Cuff victims on touch | `blood_magic.dm` | IS_CULTIST | ADAPT |
| Blood Rites | Absorb spilled blood → heal self/others, blood weapons | `blood_magic.dm` | IS_CULTIST | ADAPT — strong vampiric identity |
| Twisted Construction | Convert steel → runed metal, borgs → constructs | `blood_magic.dm` | cult structures | CUT |
| Summon Equipment / Dagger | Conjure cult gear | `blood_magic.dm` | cult gear | CUT (gear → loot) |
| Hallucinations | Induce visions in target | `blood_magic.dm` | — | CUT — social |
| Conceal Presence | Hide runes/structures | `blood_magic.dm` | cult structures | CUT |
| Runes (9 types incl. Nar'Sie) | Drawn floor magic: convert, revive, barrier... | `runes.dm` | team + IS_CULTIST (14 checks) | CUT — team scaffolding |
| Constructs (juggernaut, wraith, artificer) & Shades | Soul-powered combat shells | `datums/constructs.dm`, soulstones in `wizard/equipment/soulstone.dm` | soulstone item | ADAPT — soulstones are item-shaped; possible T3 "pet" route |

- Blood magic spells are `/datum/action/innate/cult/blood_spell` — parallel action tree to spells; porting means either subclassing with the IS_CULTIST checks removed or re-implementing the 3-4 keepers as normal spells.
- The *team* (conversion, runes, Nar'Sie) is unsalvageable by design — it IS the betrayal mechanic. Harvest only: EMP touch, blood rites, shackles, stun touch, soulstone constructs.
- Tier: T2-T3. Blood rites as a vampire-style den reward is the standout.

## Nightmare

Light-eating shadow predator. **Best decoupling story in the codebase: the kit IS three items.**

Files: `code/modules/antagonists/nightmare/*.dm`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Shadow Walk | Jaunt freely between dark areas | `/datum/action/cooldown/spell/jaunt/shadow_walk` (`code/modules/spells/spell_types/jaunt/shadow_walk.dm`) | **`spell_requirements = NONE`** — checks light level only | KEEP — grantable today |
| Terrorize | Pointed fear attack | `/spell/pointed/terrorize` (granted by nightmare brain) | brain organ | KEEP |
| Tumorous mass (brain) | Grants Shadow Walk + Terrorize + regrows light eater | `/obj/item/organ/brain/shadow/nightmare` (`nightmare_organs.dm`) | organ — implantable | ADAPT — brain swap is drastic; move grants to heart or standalone |
| Heart of darkness | Heal in darkness; **revive from death in darkness** | `/obj/item/organ/heart/nightmare` (`nightmare_organs.dm`) | organ; `get_availability` species check | KEEP — patch availability check |
| Light eater | Blade that permanently devours light sources | `/obj/item/light_eater` | plain item | KEEP — pure loot |
| Nightmare species | NOBLOOD, PIERCEIMMUNE, no-equip, burns in light | `nightmare_species.dm` | species | CUT — keep human, take organs |

- Delivery route is literally surgery: kill nightmare (already spawns via space ruins), dissect, implant heart. Matches the dissection plan in Antag-extraction.
- Shadow Walk is the proof-case that monster kits can be pure spells: zero requirements, works on any mob now.
- Tier: **T3** (heart + shadow walk is a huge stealth/sustain package; light eater alone T2).

## Space Ninja

Cyber-ninja infiltrator. Kit is **entirely gear** — no innate abilities, no antag datum coupling.

Files: `code/modules/antagonists/ninja/*.dm`, `code/modules/antagonists/space_ninja/space_ninja.dm`, modules in `code/modules/mod/modules/modules_ninja.dm`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Energy katana | 30-force blade with 3-charge dash-teleport + recall | `ninja/energy_katana.dm` (`/datum/action/innate/dash/ninja`) | item | KEEP — loot |
| Cloaking module | Near-invisibility | `modules_ninja.dm` | MOD suit | KEEP — loot |
| Energy net | Ranged capture net | `modules_ninja.dm` + `ninja/energy_net_nets.dm` | MOD suit | KEEP |
| EMP pulse module | AoE EMP burst | `modules_ninja.dm` | MOD suit | KEEP |
| Adrenaline boost | Instant stun recovery (charges) | `modules_ninja.dm` | MOD suit | KEEP |
| Ninja stars / dispenser | Throwing weapons | `ninja/ninja_stars.dm` | item | KEEP |
| Hacker module (drain act) | Siphon APCs, hack doors/consoles for objectives | `modules_ninja.dm`, `ninja/ninjaDrainAct.dm` | station systems | ADAPT — keep power-siphon, drop objective hooks |
| Camera vision / weapon recall / DNA lock | Utility modules | `modules_ninja.dm` | MOD suit | KEEP |

- Zero decoupling work: sell/drop the suit and katana. This overlaps the loot workstream — flagged here because the *den theme* (Spider Clan dojo) is top-tier and the katana dash reads as an "ability".
- Tier: T3 for katana + suit as a set; individual modules T2.

## Revenant

Invisible essence-draining ghost.

Files: `code/modules/antagonists/revenant/*.dm`, mob+abilities in `code/modules/mob/living/basic/space_fauna/revenant/`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Harvest | Drain soul essence from the dying | `revenant_harvest.dm` | revenant mob + essence economy | CUT |
| Overload Lights | Lights explode into shocking arcs | `/spell/aoe/revenant/overload` (`revenant_abilities.dm`) | base `aoe/revenant` casts require `/mob/living/basic/revenant` + essence | ADAPT — port as human-castable curse |
| Defile | Corrupt/break area (windows, floors) | `/spell/aoe/revenant/defile` | same | ADAPT |
| Malfunction | AoE emag/EMP machines | `/spell/aoe/revenant/malfunction` | same | ADAPT |
| Blight | Spreading plant/mob disease | `/spell/aoe/revenant/blight` | same | CUT — grief-shaped |
| Haunt Object | Animate items as ghostly attackers | `/spell/aoe/revenant/haunt_object` + `haunted_item.dm` | same | ADAPT — fun T3 "poltergeist" power |
| Incorporeal body | Invisible, phasing, unkillable-until-revealed | `_revenant.dm` | the mob itself | CUT — welded; human port impossible |

- The body is the antag: invisibility/phasing/essence can't lift onto a human without rebuilding the mob. Only the AoE spells port (they subclass `/datum/action/cooldown/spell` already; the mob-type checks live in `New()`/`can_cast_spell` and are removable per-spell).
- Better use: revenant as a **den guardian mob** (it already fights as fauna) whose defeat drops a haunt-object or overload scroll.
- Tier of ported spells: T3.

## Blob

Tile-eating hivemind — overmind eye places structures, spends biomass.

Files: `code/modules/antagonists/blob/*.dm`; powers on `/mob/eye/blob` in `blob/powers.dm`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Expand / attack | Grow blob tiles, directional attacks | `powers.dm` (`expand_blob`, `directional_attack`) | overmind eye-mob + resource economy | CUT — welded |
| Structures (core, node, factory, resource, shield) | Base-building economy | `blob/structures/*.dm` | overmind | CUT |
| Blobbernaut / spores / rally | Minion production & control | `powers.dm`, `blob_minion.dm` | factory + ghost polling | ADAPT — minions reusable as fauna (voidcrew already does: `voidcrew/modules/antagonist/blob/blob_mobs.dm` wasteland spores/blobbernauts) |
| Strains (16: blazing oil, pressurized slime, reactive spines...) | Blob-wide damage/defense chemistry | `blob/blobstrains/*.dm` | blobstrain datum on overmind | ADAPT — flavor for scripted hazards |

- Confirms Antag-extraction bucket 3: blob is a **scripted hazard** ("corrupted planet" event, clear the core for reward), not a player kit. No ability extraction.
- Voidcrew precedent already in-tree for reusing its minions as plain fauna.

## Voidwalker

Void-dwelling kidnapper that hunts through windows.

Files: `code/modules/antagonists/voidwalker/*.dm`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Unsettle | Pointed fear/stagger on stared-at victim | `/spell/pointed/unsettle` (`voidwalker_abilities.dm`) | spell, human-target checks | ADAPT |
| Cosmic Transmit | Telepathic whisper | `/spell/list_target/telepathy/voidwalker` | spell | CUT — social |
| Void charge | Leaping charge attack | `/datum/action/cooldown/mob_cooldown/charge/voidwalker` (`voidwalker_mob.dm`) | generic charge component | KEEP — charge actions are reusable |
| Kidnap through glass | Drag victims through windows into space | `voidwalker_kidnap.dm` | voidwalker mob | CUT — welded + betrayal-shaped |
| Space regeneration / glass-breaking | Heals in void, smashes windows | `voidwalker_mob.dm` | mob | CUT — welded |

- Mostly welded to the mob; treat voidwalker as **den guardian fauna** for a void ruin, drop a charge-granting item.
- Tier: T2 for the charge.

## Morph

Mimic blob — disguises as any object, eats anything.

Files: `code/modules/antagonists/morph/morph_antag.dm`, mob in `code/modules/mob/living/basic/space_fauna/morph.dm`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Assume Form | Perfectly mimic any object/mob | `/datum/action/cooldown/mob_cooldown/assume_form` | morph mob | ADAPT — ambush-stealth novelty, portable action |
| Devour | Eat items/bodies whole | `morph.dm` | mob | CUT — welded |

- Mimicry is ambush utility rather than identity theft, but the payoff needs the eat/vent kit. Low priority; consider as a one-off T2 curio ("mimic potion").

## Space Dragon

Apex space fauna with carp army summons.

Files: `code/modules/antagonists/space_dragon/*.dm`, mob in `code/modules/mob/living/basic/space_fauna/space_dragon/`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Fire breath | Line of fire projectiles | `space_dragon/dragon_breath.dm` | basic-mob AI ability | ADAPT — reimplement as cone spell if wanted |
| Wing gust | AoE knockdown/throwback | `space_dragon/dragon_gust.dm` | mob | ADAPT — repulse-like spell exists already |
| Wall eating / gore | Eats walls, devours corpses | mob | mob | CUT |
| Summon Rift | Carp-army invasion objective | `antagonists/space_dragon/carp_rift.dm` (`/datum/action/innate/summon_rift`) | antag datum + objective | CUT |

- Keep the dragon itself as **T4 apex fauna** (it already works AI-driven); its "ability drops" are better served by existing spell equivalents (repulse, fire cascade). No direct porting needed.

## Spiders (giant spiders)

Files: `code/modules/antagonists/spiders/spiders.dm` (sentience datum), mobs in `code/modules/mob/living/basic/space_fauna/spider/`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Spin Web / Lay Eggs / Hivemind | Web terrain, reproduce, spider comms | `spider/spider_abilities/*.dm` | spider mob | CUT — fauna kit |

- Pure fauna; the antag datum is just sentience bookkeeping. Changeling's Spread Infestation already covers "player summons spider". Skip.

## Xeno (xenomorphs)

Files: `code/modules/antagonists/xeno/xeno.dm` (datum only); powers in `code/modules/mob/living/carbon/alien/adult/alien_powers.dm`, **organs in `code/modules/mob/living/carbon/alien/organs.dm`**.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Plasma vessel (organ) | Plasma pool + Plant Weeds + Transfer Plasma | `/obj/item/organ/alien/plasmavessel` | organ `actions_types` — **implantable in humans today** | KEEP |
| Acid gland | Corrosive acid — melt objects/doors | `/obj/item/organ/alien/acid` | organ | KEEP |
| Neurotoxin gland | Ranged stun spit | `/obj/item/organ/alien/neurotoxin` | organ (needs plasma vessel) | KEEP |
| Resin spinner | Build resin walls/nests | `/obj/item/organ/alien/resinspinner` | organ | KEEP |
| Hive node | Alien telepathy | `/obj/item/organ/alien/hivenode` | organ | CUT — comms/social |
| Eggsac / queen kit | Reproduction, facehuggers | `organs.dm`, `queen.dm` | queen caste | CUT — infestation loop |
| Sneak (hunter), pounce | Stealth/leap | `adult/caste/hunter.dm` | alien caste mob | ADAPT — reimplement leap as action |

- **This is the live proof of the dissection route:** butcher a xeno, implant the gland, get the action. Zero new plumbing for four solid powers.
- Xenos themselves = den guardian fauna for a hive ruin. Tier: T2 organs, hive itself T3.

## Abductor

Grey scientists — gadget kit plus experimental glands.

Files: `code/modules/antagonists/abductor/**`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Glands (15: heal, ventcrawl, electric, chem, quantum, access, blood, egg, mindshock, plasma, slime, spider, transform, trauma, viral) | Implanted organs with periodic/triggered effects | `abductor/equipment/glands/*.dm` | organ-shaped, some fire randomly | ADAPT — curate the good ones (heal, ventcrawl, electric, chem) as organ loot; cut the sabotage ones (viral, trauma, transform) |
| Abductor gear (adv. baton, gizmo, silencer, alien ray gun, MOD) | Science-team equipment | `equipment/gear/abductor_items.dm` | items, some check `SCIENTIST_ROLE` | → loot pipeline (patch role checks) |
| Abduction machinery (pad, console, experiments) | Teleport-kidnap loop | `abductor/machinery/*.dm` | team system | CUT |
| Abductee objectives | Victim gets mad objective | `abductee/*.dm` | — | CUT |

- Glands were *designed* to sit inside ordinary humans — implant surgery already works; decoupling is just choosing which glands are rewards vs pranks.
- Den theme: crashed abductor saucer with the gland dispenser as loot. Tier T2.

## Malf AI

Rogue station AI buying modules with processing time.

Files: `code/modules/antagonists/malf_ai/*.dm`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Modules: Doomsday, Lockdown, Machine Overload/Override, Blackout, Robotic Factory, camera/turret upgrades, Air Alarm Override, Voice Changer... | Station-wide sabotage powers | `malf_ai_modules.dm` | all require `/mob/living/silicon/ai` + malf datum | CUT — silicon-welded and station-shaped |

- Nothing lifts onto a human; nothing fits ruin play. Skip entirely (revisit only if ship-AI ever becomes a feature).

## Traitor / Spy / Nukeops / Clown Ops / Battlecruiser / Pirate / Fugitive

Gear-and-objective antags — **no innate abilities**; their value is already captured by the loot workstream.

- **Traitor** (`traitor/datum_traitor.dm`): uplink + objectives; contractor kit is gear. Voidcrew already patches one objective (`voidcrew/edits/antagonist/_locate_weakpoint.dm`). CUT (abilities: none).
- **Spy** (`spy/spy_uplink.dm`): bounty-theft uplink — hidden-objective mechanic. CUT.
- **Nukeop / clown_ops / battlecruiser** (`nukeop/**`): war gear, nuke, ship. Gear → loot. CUT.
- **Pirate** (`pirate/*.dm`): outfits + ship. CUT.
- **Fugitive** (`fugitive/*.dm`): outfit roles for an event. CUT.

## No-kit / infrastructure antag datums (enumerated, all skip)

| Subdir | What it is | Verdict |
|---|---|---|
| `_common` | Antag datum/team/HUD framework | infrastructure |
| `abductor/abductee` | Victim objective datum | skip |
| `ashwalker` | Lavaland tribe ghost role (spear/tendril lifestyle, no powers) | skip — fauna-culture flavor only |
| `brainwashing` / `hypnotized` | Conversion mechanics | CUT — social subversion |
| `brother` | Blood brothers team, no abilities | skip |
| `ert` | Friendly response teams | skip |
| `evil_clone` | Experimental-cloner objective datum | skip |
| `greentext` | Meme objective ("steal the greentext") | skip |
| `highlander` | Admin event (claymores + immortality) | skip (claymore = joke loot at best) |
| `magic_servant` | Wizard's summoned helper role | skip |
| `obsessed` | Trauma-driven stalker, zero abilities | CUT — pure social |
| `paradox_clone` | Clone-yourself event antag | CUT — impersonation by definition |
| `pyro_slime` | Sentient pyroclastic anomaly slime | skip — fauna |
| `revolution` | Flash-conversion team | CUT — social subversion |
| `santa` / `valentines` | Holiday events | skip |
| `sentient_creature` | Sentience-potion datum | infrastructure |
| `separatist` | Nation-vs-nation event | skip |
| `shade` | Cult soul mob datum | skip (soulstones covered under Cult) |
| `survivalist` | Gun-hoarding objective datum | skip |
| `syndicate_monkey` | Sentient monkey helper | skip |
| `venus_human_trap` | Kudzu plant-monster ghost role (vine lash) | skip — fauna |
| `wishgranter` | Wishgranter-artifact avatar | skip |
| `wizard/imp_antag` + `wizard/slaughter_antag` | Datums for demons — see below | — |

## Slaughter demon (+ imp)

Bloodcrawling melee demon (summoned via wizard/cult items).

Files: antag datums in `code/modules/antagonists/wizard/slaughter_antag.dm`; mob in `code/modules/mob/living/basic/space_fauna/demon/demon_subtypes.dm`.

| Ability | Effect | Code path | Coupling | Verdict |
|---|---|---|---|---|
| Blood Crawl | Jaunt into/out of blood pools, drag victims in | `/datum/action/cooldown/spell/jaunt/bloodcrawl` (`code/modules/spells/spell_types/jaunt/bloodcrawl.dm`) | **`spell_requirements = NONE`**; victim-consume subtype is demon-only | KEEP — base spell grantable today; consume variant CUT |
| Bodyslam / wound-scaling claws | Melee kit | `demon_subtypes.dm` | mob | CUT — welded |
| Laughter demon variant | Joke version | `demon_subtypes.dm` | mob | skip |

- Blood Crawl is the second pre-decoupled monster spell (with Shadow Walk) — a T3 mobility reward with a strong "demon den" theme. The demon itself: guardian fauna.

## Voidcrew-specific antag content (context)

- `voidcrew/modules/antagonist/crewmember/crew.dm` — `/datum/antagonist/crew`: silent faction-HUD datum for ship crews, not a real antag. Untouched by this work.
- `voidcrew/modules/antagonist/blob/blob_mobs.dm` — wasteland-faction blob spores/blobbernauts: existing precedent for monster-kit reuse as fauna.
- `voidcrew/modules/antagonist/cult/cult_bastard_sword.dm` — cult item port; precedent for antag gear → loot.
- `voidcrew/edits/antagonist/_locate_weakpoint.dm` — traitor objective retargeted to voidcrew ships; shows the objective system still partially live — the den system should not depend on it.

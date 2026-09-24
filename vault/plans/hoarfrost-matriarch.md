---
name: Hoarfrost Matriarch
description: Build spec for the first purpose-built elite-tier boss — a 3-ability, 2-phase fight delivered by the Big Game Hunt mission on Frozen planets. Locked design decisions, exact numbers, file layout, and open questions.
type: plan
related: [Mob-catalog, modules/missions, modules/mob, Progression, Loot-economy, modules/loot]
last-touched: 2026-07-24
---

# Hoarfrost Matriarch

> The first entry in a new content tier: **scaled-down megafauna**. Multi-ability,
> multi-phase boss fights with the drake's architecture at a size that fits a planet.
> Elite-tier — never `/megafauna`, never `/mob/living/basic/boss`.

## Why this tier exists

Voidcrew's elite tier is currently **the same four tg mobs** (broodmother, herald,
legionnaire, pandora), pulled out of their tumor arena and reused as expedition
guards. Four memorized kits. Meanwhile difficulty scales only through HP and damage
numbers, which powerful gear inevitably outruns.

The fix is not bigger numbers and not novel AI behavior — it's **more fights with
real movesets**. See the measured megafauna anatomy below.

## The scaled-down recipe

Measured from `code/modules/mob/living/simple_animal/hostile/megafauna/`:

| | Megafauna | This tier |
|---|---|---|
| HP | 2500 | 700–900 |
| Abilities | 4–6 | 3–4 |
| Phases | 2–3 | 2 |
| Sprite | 96×96 | 64×64 |
| `environment_smash` | `RWALLS` | `WALLS` |
| Terrain damage | permanent lava fields | temporary, self-clearing |

Kept wholesale from the megafauna pattern: rising attack frequency as it takes
damage, an HP-threshold phase flip that swaps in upgraded abilities, a weighted
attack rotation that never repeats the last move, chained combos, and an
anti-cheese clause.

### Design principle for abilities

A good boss ability is **a telegraphed spatial demand** — it asks "where are you
standing in the next two seconds?" A kit is good when its abilities ask *different*
questions, and great when two of them compound.

Rejected as gimmicks: abilities that are *rules about the fight* (drain your power
cells, track threat, adapt to damage types). Those get solved once at the loadout
screen and then the fight is a damage race again.

## Architecture

**Base type: `/mob/living/basic/hoarfrost_matriarch`**

Not `/mob/living/basic/boss` — `code/modules/unit_tests/voidcrew_loot.dm:70` bans
both `/megafauna` and the `/boss` tier from every zone and guard table. Subtyping
boss would make her unplaceable. It also drops trait baggage we don't want
(`MOB_SIZE_HUGE`, `wall_tearer`, RWALL smashing, spacewalk).

**File layout** mirrors `/mob/living/basic/boss/thing`, which is the codebase's only
modern-framework multi-ability boss and the direct template:

```
voidcrew/modules/mob/living/basic/hoarfrost/
  hoarfrost_matriarch.dm   — the mob, phase logic, death/loot
  hoarfrost_abilities.dm   — the 3 ability datums
  hoarfrost_ai.dm          — controller + rotation subtrees
  hoarfrost_objects.dm     — the ice chunk structure
```

`thing_ai.dm` already implements the megafauna rotation in the modern framework:
pick a random ability from a pool, **exclude the last one used**, check
availability, roll a follow-up chain. Copy that shape.

## Stats

| Var | Value | Note |
|---|---|---|
| `maxHealth` | 800 | mission overrides via `health_override` — the row must also say 800 |
| `melee_damage` | 25–30 | |
| `armour_penetration` | 20 | |
| `faction` | `FACTION_MINING` | **required** — entourage is wolf/ice_whelp; mismatched factions infight |
| `mob_size` | `MOB_SIZE_LARGE` | not HUGE, that's boss tier |
| `environment_smash` | `ENVIRONMENT_SMASH_WALLS` | no RWALLS |
| `damage_coeff` | `BURN = 1.2` | mild fire weakness — rewards bringing it, doesn't gate |
| sprite | prototype 32×32 | see § Sprite — 64×64 comes after playtest |

Movement speed must let a player create distance. "Soloable with mastery" means
every attack has a clean learnable dodge and failing twice kills you.

## The kit

### 1. Rimebreath — *sidestep the line*

Base class `/datum/action/cooldown/mob_cooldown/fire_breath/ice` already exists;
subtype it.

- **Telegraph 1.2s** — rears back, frost particles, cone overlay on target turfs
- **Effect** — 5-tile cone in her facing, 20 burn, heavy slowdown 4s
- **Residue** — frosted turfs apply mild slow for 8s
- **Cooldown 12s**

The bread-and-butter attack. Punishes standing in front of her. Dodged by stepping
perpendicular.

### 2. Killing Cold — *run toward the thing killing you* ★ signature

New datum on `/datum/action/cooldown/mob_cooldown`. Nothing in the codebase makes
melee range the safe zone, and nothing punishes kiting — which is exactly the habit
powerful ranged gear encourages.

- **Telegraph 2.5s** — she plants and roars. A ring overlay blooms outward marking
  the **safe** zone (2 tiles around her) in a distinct colour; everything beyond is
  marked lethal. Long telegraph because it demands a big reposition.
- **Active 5s** — every turf >2 tiles from her deals 8 cold damage/sec. Inside 2
  tiles: safe.
- **She is inert during the active window** — no melee, no other abilities. This is
  the fix for "the safe zone isn't actually safe." The whole demand is *getting
  there and holding*.
- **Recovery 1.5s** — staggered and vulnerable. A free damage window.
- **Cooldown 35s**

The recovery window is what makes this a *reward* loop rather than a survival check:
committing to melee range pays out in free damage.

**Fairness rule:** Killing Cold cannot fire within 6s of Rimebreath. Otherwise she
chains slow → lethal-floor and a solo player physically cannot cross the gap.

### 3. Avalanche — *reposition, and lose your firing lane*

New datum. Spawns `/obj/structure/hoarfrost_ice_chunk` — destructible ~80 HP,
blocks movement and line of sight, melts after 20s.

- **Telegraph 1.5s** — cracking audio, shadows on target turfs
- **Effect** — 6–10 chunks land in a rough ring at radius 3–4 from her, **with
  gaps**; anyone caught takes 15 brute and is shoved aside
- **Cooldown 20s**

Fragments the arena and cuts sightlines — this is what makes the fight spatial
rather than an open-field duel. Chunks are destructible, so it is never a hard trap.

## Phase 2 — The Calving (≤50% HP)

One-time transition with a real beat: roar, screen shake, frost overlay on her
sprite.

1. **Avalanche and Killing Cold fire together.** Avalanche drops its ring first,
   then Killing Cold telegraphs immediately. The safe zone near her is now partly
   walled off — you must break through or path around the ring on a timer. Two
   simple abilities compounding into a hard question, exactly like the drake's
   swoop → cone → meteors chain.
2. **Rimebreath fires twice**, second cone 0.8s after the first at ~45° offset.
   Punishes lazy sidesteps; you must commit to a direction.
3. **Cooldowns drop ~25%.**

## Anti-cheese

If she loses her target for >10s (LoS broken, or player beyond ~14 tiles) she
regenerates 4% max HP/sec until re-engaged. Kills kite-and-plink and door-cheese
without a hard arena lock. Same spirit as the drake's arena-escape enrage
(`drake.dm:153`), which heals 250 and doubles its speed.

## Loot

**Locked decision (2026-07-24): the jackpot is what the creature itself drops** —
not a blueprint or voucher that's really a ticket for some other system. This is the
tg megafauna model (drake chest → spectral blade / lava staff / dragon's blood), and
the best form of boss loot is *you get the boss's identity*.

1. **Guaranteed material — hoarfrost hide.** Crafts into a **rimeward cloak**: cold
   immunity and immunity to slowdown/frost effects. Directly mirrors ashdrake hide →
   ash cloak. This is what makes the kill always worth something even on a bad roll.
2. **The jackpot — rolled from a small pool.** Both entries hand the player a piece
   of her kit:
   - **the Matriarch's Heart** — deployable that recreates Killing Cold: safe within
     2 tiles, lethal outside, for a few seconds. You own her signature move. Serious
     in red-zone PvP and against mob packs. *This is the memorable one.*
     **Locked 2026-07-24: built alongside her, not deferred.** Share the zone
     implementation with the Killing Cold ability — one code path, two callers, so a
     playtest retune of the ability carries to the item automatically.
   - **rimebreath horn** — cone-cold weapon carrying her slow application. The
     conventional alternative.
3. **Signature — rime fang**, crusher trophy per the existing elite convention
   (`fang`, `war_paw` in `voidcrew/modules/mob/.../mining_mobs/`). Brief slow on mark
   detonation.

**Naming collision to avoid:** the mission trophy the guild pays on must *not* be a
"heart" — that name belongs to the jackpot. Use **hoarfrost crown** for the mission
trophy part.

## Sprites — DONE 2026-07-25, all original art

Prototype-on-borrowed-art was skipped: the whole set was made up front. **14 sprites
across 3 new DMIs**, every state verified present on disk.

| DMI | Size | States |
|---|---|---|
| `voidcrew/icons/mob/icemoon/hoarfrost.dmi` | 64×64 | `hoarfrost_matriarch` (4 dirs), `hoarfrost_matriarch_dead` |
| `voidcrew/icons/obj/hoarfrost.dmi` | 32×32 | `ice_chunk`, `rime`, `matriarchs_heart`, `rime_fang`, `rimebreath_horn`, `hoarfrost_hide` ×3, `rimeward_cloak`, `rimeward_hood` |
| `voidcrew/icons/mob/actions/hoarfrost.dmi` | 32×32 | `killing_cold`, `avalanche`, `rimebreath` |

She is 64×64, so `pixel_x = base_pixel_x = -16`. No `color` tint anywhere — the
palette is painted into the art, unlike the borrowed-and-tinted approach.

### Production recipe (reuse this)

1. **Generate a clean base** with the pixellab provider at native size. Asking for
   the creature *and* its distinguishing feature in one prompt failed three times
   (clean bear with no crystals → dark bipedal yeti at 41 colors → side profile).
2. **Edit the feature on** with the gemini provider using the good base as
   `reference_image` + `edit_mode`. This preserves pose and palette.
3. **Post-process** — gemini renders ~1000px and downscales, leaving ~950 colors and
   an un-keyed near-white background. Flood-fill the background from the edges (so
   cream fur is never touched), then median-cut quantize.
4. **Force every sprite onto the approved sprite's exact palette.** The side views
   drifted much whiter than the front until remapped. Deterministic; beats re-rolling.
5. West is the horizontal mirror of east.

### Traps hit

- A 64×64 state **cannot** live in the 32×32 `icemoon_monsters.dmi` — hence her own file.
- `novariants = FALSE` on the hide stack means `update_icon_state()` swaps to `_2`
  past ⅓ of `max_amount` and `_3` past ⅔. All three states must exist or a big stack
  shows error icons.
- The DMI editor tool's `dmi_info` **read back stale cached state** after an external
  write (reported 3 states / 6 sprites for a file that had 2 / 5). Verify by reading
  the `zTXt` chunk directly, not through that tool.

### Worn overlays — DONE

Cloak and hood worn sprites are ours, 4 dirs each:
`voidcrew/icons/mob/clothing/suits/hoarfrost.dmi` (`rimeward_cloak`) and
`voidcrew/icons/mob/clothing/head/hoarfrost.dmi` (`rimeward_hood`).

**The technique that worked**, after generating capes from scratch failed (wrong
proportions every time — fitting them to the rig left them stunted at the waist):

1. Extract the known-good worn sprite (goliath cloak, `golhood`) and record its
   **exact bbox per direction** — that footprint is the alignment contract.
   Cloak: `(7,9)-(24,28)` N/S, `(10,9)-(21,28)` E, `(11,9)-(22,28)` W.
   Hood: `(10,2)-(21,14)` S, `(11,2)-(20,11)` N, `(11,2)-(21,14)` E/W.
2. Upscale it 16× and `edit_mode` it with gemini — restyle the colours, keep the
   silhouette. This preserves shape, which preserves alignment.
3. Key the background, refit into the recorded bbox. Side views need a
   **non-uniform** stretch — an edge-on cape genuinely is narrow and tall.
4. Palette-remap onto her master palette, **excluding `#bff1d6`** — that is her
   crystal accent (only 100px on her whole sprite) and nearest-colour matching will
   otherwise funnel the entire garment into it and turn the cloak mint green.
5. Verify by compositing over `human_basic` from `icons/mob/human/human.dmi`. Never
   ship a worn sprite you have not seen on a body.

### Deliberately borrowed (not a gap)

Four icons in `hoarfrost_objects.dm` stay on tg art on purpose:

- the killing field itself uses `effects.dmi:nothing` — it is **meant** to be
  invisible, it is the logic object
- `blueshatter` for the chunk shattering — already an ice-shatter effect
- `telegraph.dmi:blank_semi_transparent` and `telegraph_holographic.dmi:target_box`
  for the zone/cone markers — flat tinted tiles are the tg idiom for telegraphs
  because they tile cleanly across a region and read instantly. Custom art here
  would add noise to the one thing that must stay unambiguous.

## Mission integration

Delivered by **Big Game Hunt** (`voidcrew/modules/missions/missions/big_game_hunt.dm`),
which already does: fly to planet → stake the dispensed lure in open ground → kill
what answers → carry the trophy home. Zone-scaled pay (1000–1400 + 2 vouchers), GPS
beacon, quest-atom chain. No new placement system needed.

Edit the `/datum/overmap/planet/ice` row:

- `beast` → `/mob/living/basic/hoarfrost_matriarch`
- `health` → **0** (locked 2026-07-24 — no health override for purpose-built bosses;
  `0` is the var's documented "leave alone" value and the guard is
  `if(health_override > beast.maxHealth)`, so her own tuned `maxHealth` governs.
  **No shared-code change needed.**)
- `trophy` → "hoarfrost crown"
- `names` → keep, they already fit her
- `guards` → unchanged for now (see below)

## Resolved

- **Entourage** — left at the existing 1/2/3 zone scaling for now (user: "whatever
  right now"). Flagged as a **playtest tuning item**: if adds prove to wreck telegraph
  readability against the soloable-with-mastery target, cut her row's guard count or
  have the entourage disengage at the Calving.
- **Jackpot loot** — resolved, see § Loot. The creature's own drops are the prize.
- **`health_override`** — resolved, see above. Row value, not a code change.

## Build order

1. Spec sign-off ← *we are here*
2. Abilities + mob + AI (built against this locked spec) ‖ prototype sprite
3. Hand-add the 4 files to `tgstation.dme`, compile (CLI `dm.exe`, ~40s)
4. Headless smoke test
5. Live playtest → tuning pass (the numbers will be wrong the first time)
6. Commission the 64×64 sprite once the fight is proven
7. Update [[Mob-catalog]]

## Related

- [[Mob-catalog]] — where she gets recorded once built
- [[modules/missions]] — Big Game Hunt, the delivery vehicle
- [[Progression]] — the tier this fills, between ordinary fauna and megafauna
- [[Loot-economy]] — the drop-slot principle

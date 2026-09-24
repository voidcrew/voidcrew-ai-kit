---
name: npc-outfit
description: Assemble a themed /datum/outfit for an SS13 NPC (trader, patron, loiterer, boss) by piecemealing EXISTING clothing items — verified paths, worn-look checks, wire-up. Use when creating any NPC's look or redoing a generic job-outfit NPC.
---

# NPC outfit assembly

Builds a character-driven `/datum/outfit` out of clothing that already exists in
a tg-derived codebase. The failure mode this skill exists to prevent: picking
items by NAME. Names lie — the "surgical apron" is sterile BLUE, every labcoat
body is near-white, and half the cool-sounding masks set HIDEFACE. Every slot
gets verified against its actual worn appearance before it ships.

## Workflow

1. **Find how the outfit is consumed.** Voidcrew trader NPCs:
   `shop.trader_outfit` → `trader_npc.dm` → `apply_dynamic_human_appearance()`
   (`code/__HELPERS/dynamic_human_icon_gen.dm`) → `equipOutfit(visuals_only = TRUE)`.
   That means **purely cosmetic**: armor values, storage, sensors are irrelevant;
   `l_hand`/`r_hand` items DO render in the snapshot. Other consumers of
   `apply_dynamic_human_appearance` (ruin patrons, mission NPCs, loiterer
   corpse-spawn looks, tg mapping helpers) behave the same. If the outfit will be
   worn by a REAL equipped mob instead (job outfit, boss that drops gear), stats
   and storage matter again — check before ignoring them.

2. **Write the brief first.** One line of vibe words ("dark, grungy, surgical,
   street"), the NPC's trade (props should tell it), and the face rule: a talking
   NPC keeps face and eyes readable — no HIDEFACE flags, no full helmets. Every
   slot should land one story beat; if a slot says nothing, leave it empty.

3. **Shop the wardrobe.** Start from `references/verified-wardrobe.md` (pools
   verified in this repo, grouped by vibe, with traps). Then search wider:
   `code/modules/clothing/**` (under/suits/gloves/shoes/head/masks/glasses/neck),
   `code/datums/outfits/**` + `code/modules/jobs/job_types/**` for datum syntax,
   and any fork clothing under `voidcrew/**`.

4. **Verify every candidate — the load-bearing step.** For each path:
   - Definition exists (file:line). Grep, don't trust memory.
   - Worn look: `icon_state`/`worn_icon_state`, `greyscale_colors` (this is where
     "black gloves" turn out white), the desc.
   - Flags: `flags_inv` HIDEFACE/HIDEHAIR/HIDEEYES kill a talking NPC's read.
   - When in doubt, LOOK: this skill's `tools/extract_dmi.py` pulls states out of
     any .dmi (worn sheets live in `icons/mob/clothing/**`) into PNGs you can Read.
     It needs Pillow (`pip install pillow`). Run it from the game checkout's root and
     write into the gitignored `data\` folder:
     `python "$env:VOIDCREW_KIT\skills\npc-outfit\tools\extract_dmi.py" icons\mob\clothing\suits\jacket.dmi --list`,
     then name the states you want with `-o data\dmi_out --scale 4`. The kit path is
     in `VOIDCREW_KIT` (`$VOIDCREW_KIT` in Git Bash) and near the top of the
     checkout's `AGENTS.md`.

5. **Compose 2–3 ensembles, pick one.** Palette rule: one dark base family plus
   at most 1–2 accents; zero bright/clean items unless the brief says clean.
   Justify the pick slot-by-slot against the brief — if a slot doesn't argue for
   itself, cut it.

6. **Emit the datum.** Field names from `code/datums/outfit.dm`: `uniform, suit,
   gloves, shoes, head, mask, glasses, neck, ears, belt, back, l_pocket,
   r_pocket, l_hand, r_hand`. Name it `/datum/outfit/<npc_slug>` with a short
   `name`. Convention: define it inline in the NPC's own catalog/shop file —
   precedent `ripperdoc_catalog.dm` (`/datum/outfit/ripperdoc_splice`) and
   `colosseum_shop.dm` (`/datum/outfit/colosseum_lanista`) — with a 3–5 line
   comment explaining what each layer says about the character.

7. **Wire and compile.** `trader_outfit = /datum/outfit/<npc_slug>` (or the
   consumer's equivalent). Full compile. There is no cheap in-game render check;
   the worn-look verification in step 4 is the QA.

## Redoing existing NPCs

`grep -rn "trader_outfit = " voidcrew/` lists every trader and which outfit each
wears; loiterers use `outfit_path` in `voidcrew/modules/trade/outpost_amenities.dm`.
The custom outfits that already exist, and where they are defined, are listed at the
bottom of `references/verified-wardrobe.md`. Redo = same workflow; the brief comes
from the NPC's shop copy, trader_lines, and location.

## Delegation

The shopping+verification phase (steps 3–4) parallelizes well as ONE read-only
research subagent per NPC: hand it the brief and the deliverable format
("recommended datum + every path verified with file:line + worn look, plus 2
alternates"). Keep composition, the final pick, and the edit in the main
session.

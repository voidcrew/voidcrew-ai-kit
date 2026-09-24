---
name: edits/surgery
description: Surgery overrides. Heads can be cut off by normal damage again, leg organs (leg cyberware) can be operated on, and anyone can operate on themselves at a penalty
type: edits
status: stable
category: edits
related: [modules/surgery, modules/cyberware]
last-touched: 2026-09-07
---

# edits / surgery

> Three changes to upstream surgery and dismemberment, all aimed at small crews that often fly without a doctor.

## Overview

- Upstream PR #80703 replaced natural decapitation with a cranial fissure wound. Voidcrew restores the older behaviour: heads come off like any other limb.
- No upstream organ lives in a leg, so no organ surgery targets legs. Voidcrew leg cyberware does, so it could only be installed at a Chrome Cradle. Leg organ surgeries fix that.
- Upstream only allows surgery on yourself with a black-market skillchip. Voidcrew grants self-surgery to everyone, with a fumble and speed penalty.

## How it works

**`decapitation.dm`**

- `/obj/item/bodypart/head` sets `can_dismember = TRUE`.
- `/obj/item/bodypart/head/can_dismember()` only refuses on `BODYPART_UNREMOVABLE` or `TRAIT_NODISMEMBER`.
- `/datum/wound_pregen_data/cranial_fissure/get_weight()` returns 0, so the fissure wound never rolls.

**`leg_manipulation.dm`**

- Adds `/datum/surgery/organ_manipulation/soft/legs` and `/datum/surgery/organ_manipulation/mechanic/soft/legs` with `possible_locs` of both legs. Step lists are inherited unchanged, so a leg operates like an arm.

**`self_surgery.dm`**

- `/mob/living/carbon/Initialize()` adds `TRAIT_SELF_SURGERY` to every carbon and registers `COMSIG_LIVING_INITIATE_SURGERY_STEP`.
- `apply_self_surgery_penalty()`: when user and target are the same, adds 33% fail chance and multiplies step time by 1.5. Surgeries already flagged `SURGERY_SELF_OPERABLE` (Hardware Manipulation) are exempt.
- The self-surgery skillchip's own penalty handler is emptied, so it does not stack a second penalty. The chip still installs but changes nothing.

## Key files

- `voidcrew/edits/surgery/decapitation.dm` — natural head dismemberment, cranial fissure off
- `voidcrew/edits/surgery/leg_manipulation.dm` — organ and hardware manipulation on legs
- `voidcrew/edits/surgery/self_surgery.dm` — self-surgery for everyone with a penalty

## Related systems

- [[modules/cyberware]] — leg chrome (Shock Coils, Hopper Pistons, Meteor Piledriver) is the reason leg surgery exists. The `voidcrew_cyberware_surgical_reach` test fails if any ware zone has no organ surgery.
- [[modules/surgery]] — the fork's other surgery content.

## Status & known issues

- Status: stable
- [ ] **Merge risk: medium** for `decapitation.dm`. It targets the post-#80703 head and wound datums by name.
- [ ] **Merge risk: medium** for `self_surgery.dm`. It depends on the `COMSIG_LIVING_INITIATE_SURGERY_STEP` modifier list layout (`FAIL_PROB_INDEX`, `SPEED_MOD_INDEX`).
- Tests: `voidcrew_cyberware_surgical_reach` in `code/modules/unit_tests/voidcrew_cyberware.dm` ([[modules/unit_tests]]).
- Last meaningful change: 2026-09-07 (leg manipulation and self-surgery added)

## Ideas / future work

- If the cranial fissure is ever wanted back (for a specific creature, say), gate its weight behind a flag instead of zeroing it.

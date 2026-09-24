# Ship Studies — Index

Per-hull design studies of every voidcrew ship template, produced 2026-07-22 for the
shuttle-overhaul program (see repo `docs/voidcrew_shuttles_plan.md`, phase 3). Each
study: identity/role, systems inventory (verified coordinates), layout structure,
visual language & vibe, modularization assessment, patterns/anti-patterns.

This corpus is wired into the external dmm-mapping toolkit (not in the game checkout):
`references/study-ships.md` routes ship builds through these docs by workflow stage.
Update that router if synthesis docs here are added/renamed.

Provenance: `meta.md` is the canonical study (`meta_kimi_secondopinion.md` is a
second-opinion comparison). All other 41 studies were
written against a shared brief; coordinate claims spot-checked clean on
meta, goon, and osprey. All studies include vibe coverage: 23 in-line (post-amendment
brief), 19 via an appended "Vibe read (render pass)" section (render backfill 2026-07-22).

## Civilian / independent hulls

| Study | Class | Size | Vibe |
|---|---|---|---|
| [[bogatyr]] | Bogatyr-class Explorator | 17x20 (340) | ✅ |
| [[box]] | Box-class Hospital Ship | 30x17 (510) | ✅ |
| [[boyardee]] | Boyardee-Class Entertainment Vessel | 29x19 (551) | ✅ |
| [[boyardee_b]] | Boyardee-Class Type B | 29x19 (551) | ✅ |
| [[delta]] | Delta-class Frigate | 28x17 (476) | ✅ |
| [[dwayne]] | Dwayne-class LR Mining Transport | 28x17 (476) | ✅ |
| [[energia]] | Energia-class Experimental Vessel | 20x20 (400) | ✅ |
| [[goon]] | Goon-class Repurposed Emergency Shuttle | 19x11 (209) | ✅ |
| [[high]] | High-class Corporate Luxury Ship | 24x40 (960) | ✅ |
| [[hightide]] | HighTide-Class Entrepreneur Ship | 18x29 (522) | ✅ |
| [[honk]] | Honk-class Boe Nah Nah | 26x24 (624) | ✅ |
| [[irish]] | Resistance-Class IRA Safehouse | 19x17 (323) | ✅ |
| [[kilo]] | Kilo-class Mining Ship | 24x13 (312) | ✅ |
| [[lamia]] | Lamia-class Magery Ship | 19x31 (589) | ✅ |
| [[libertatia]] | Libertatia-class Hauler | 18x25 (450) | ✅ |
| [[luxembourg]] | Luxembourg-class Delivery Vessel | 19x27 (513) | ✅ |
| [[mechaton]] | Mechaton-class Robotics Production | 25x14 (350) | ✅ |
| [[meta]] | Meta-class Freighter | 26x17 (442) | ✅ |
| [[metis]] | Metis-class Extrasolar Pathfinder | 36x26 (936) | ✅ |
| [[midway]] | Midway-class Atmos Mining Vessel | 32x18 (576) | ✅ |
| [[osprey]] | Osprey-class Exploration Ship | 31x56 (1736) | ✅ |
| [[pill]] | Pill-class Torture Device | 3x1 (3) | ✅ |
| [[pill_black]] | Pill-class-B(lack) Suicide Device | 3x1 (3) | ✅ |
| [[pubby]] | Pubby-class Light Carrier | 25x12 (300) | ✅ |
| [[scarab_a]] | Scarab-class Frigate (Hospital) | 33x20 (660) | ✅ |
| [[spitfire]] | Spitfire-class Search & Rescue | 23x18 (414) | ✅ |

## Faction hulls (Nanotrasen / Syndicate)

| Study | Class | Size | Vibe |
|---|---|---|---|
| [[nano_bead]] | Bead-class Corporate Frigate | 22x19 (418) | ✅ |
| [[nano_phalanx]] | Phalanx-Class Super Battlecruiser | 56x30 (1680) | ✅ |
| [[nano_thunderbird]] | Thunderbird-class Emergency Military | 20x19 (380) | ✅ |
| [[syndicate_blackbeard]] | Blackbeard-class Heavy Boarder | 39x13 (507) | ✅ |
| [[syndicate_geneva]] | Geneva-class Search & Rescue | 23x18 (414) | ✅ |
| [[syndicate_hyena]] | Hyena-class Wrecking Tug | 28x18 (504) | ✅ |

## Pirate hulls (double as NPC fleet)

| Study | Class | Size | Vibe |
|---|---|---|---|
| [[pirate_default]] | Rogue-class Pirate Vessel | 17x16 (272) | ✅ |
| [[pirate_dutchman]] | Dutchman-class Ghostship | 21x25 (525) | ✅ |
| [[pirate_geode]] | Geode-class Crystal Vessel | 21x19 (399) | ✅ |
| [[pirate_grey]] | Toolbox-class Salvage Vessel | 27x17 (459) | ✅ |
| [[pirate_interdyne]] | Interdyne-class Biocraft | 17x16 (272) | ✅ |
| [[pirate_irs]] | Auditor-class Enforcement Vessel | 23x23 (529) | ✅ |
| [[pirate_medieval]] | Siege-class Warship | 15x9 (135) | ✅ |
| [[pirate_silverscale]] | Silverscale-class Noble Vessel | 27x17 (459) | ✅ |

## Dev testbeds

| Study | Class | Size | Vibe |
|---|---|---|---|
| [[test_modular]] | Test Modular Ship | 8x9 (72) | ✅ |
| [[test_modular_pirate]] | Test Modular Ship (Pirate) | 8x9 (72) | ✅ |

## Synthesis docs (phase-3 deliverables)

- [[anatomy-checklist]] — the "required parts" standard for hulls and modules (MUST/
  SHOULD tiers, code-verified mechanics, scarab lessons, size-tier norms, D1-D13
  defect register)
- [[systems-matrix]] — exact per-hull object counts computed from every dmm
- [[tone-kit]] — fleet visual registers + techniques + register-to-theme mapping
- Scarab modularization autopsy — partially covered in [[meta]] and [[scarab_a]];
  full autopsy scheduled with the phase-4 scarab uplift
- ~~Ship-kit TOML~~ — SHIPPED with the kilo conversion: skill kit
  `references/kits/ship-modular-slot.toml` (hull↔module contract stacks, verified in
  use on 11 module dmms)

## Phase-4 conversions

- [[kilo-conversion]] — **Kilo converted 2026-07-22** (first of the ladder): 3 themes
  (Dust Hauler/Saloon/Scrapheap) × 3 slots × 9 modules (+2 reskins), `job_slots_add`
  module-job merge, 3 cryopods, bare-hull-flies verified by composite lint. Carries
  the binding hull↔module contract for Meta/Osprey/scarab-uplift, the traps found
  (trunk-severance audit, boozeomat/all_access ghost type, mapmerge2 key-prune bug),
  and the open questions for Meta.
- [[phalanx-conversion]] — **Phalanx converted 2026-07-29** (capstone combat hull,
  heavily nerfed in the same pass): 4 themes (Fleet Surplus / Hearthship / Verdant /
  The Springs) × 5 slots × 14 modules (+6 bay reskins). Carries the nerf ledger, the
  stub-umbilical pattern for enclosed slots fed through their own pocket, the
  driver-integrated continuity audit, three master ghost types found (altar / bible /
  bedsheet — "an existing map used it" proves nothing), the (17,29) class of module
  furniture entombing hull wallmounts just outside the pocket, and fleet-wide dead-path
  follow-ups (box + pirate_interdyne cryo cells, bogatyr/boyardee bedsheets).

---
name: Vehicles
description: One subtype, a keyless ATV that spawns as a feature on beach planets. All other vehicle code is upstream /tg/.
type: feature
status: stable
category: tech-systems
related:
  - modules/shuttle
  - modules/mining
last-touched: 2023-08-18
---

# Vehicles

> A single keyless ATV, `/obj/vehicle/ridden/atv/beach`, so a player who finds one on a beach planet can ride it without hunting for a key.

## Overview

This module is one type. `/obj/vehicle/ridden/atv/beach` renames the upstream ATV to "unlocked atv", rewrites its description, and sets `key_type = 0` so the riding component skips the key check. Everything else about vehicles is upstream /tg/.

## How it works

- `atv.dm` defines the subtype. There is no other code.
- The only placement is the beach planet cove cave biome (`/datum/biome/cave/beach/cove` in `voidcrew/datums/mapgen/biomes/beach_biomes.dm`). It is one weighted entry in that biome's `feature_spawn_list` (30% feature chance per tile, ATV weight 1 of about 33), alongside a lava boat and a disco jukebox.

## Key files

- `voidcrew/modules/vehicles/atv.dm` — the whole module
- `voidcrew/datums/mapgen/biomes/beach_biomes.dm` — where the ATV can spawn

## Related systems

- [[modules/shuttle]] — ships are the main way to move between sites; the ATV is short-range ground travel once landed
- [[modules/mining]] — TODO: needs human input on whether planetside vehicles (rovers, drills) should live here or under mining

## Status & known issues

- Status: stable
- No FIXME or TODO. Five lines of code, nothing to break.
- Last meaningful change: 2023-08-18

## Ideas / future work

- Planetside vehicle subtypes (cargo rovers, hover bikes).
- Vehicle-mounted weapons for planet encounters.
- Place ATVs in mission or ruin templates as scripted rewards.

---
name: Round metrics
description: SQL event log for balance work - money, trade, cargo, missions, research, NPC ship encounters, combat and deaths, one row per event in the round_metric table
type: feature
status: wip
category: infrastructure
related: [modules/cargo, modules/trade, modules/missions, modules/research, modules/npc_ships, modules/trade_prison, Economy-audit, Progression]
last-touched: 2026-11-14
---

# Round metrics

> Every economy, mission, research, pirate, combat and death event of interest becomes a row in the `round_metric` database table, so balance can be measured instead of guessed from round logs.

## Overview

Built 2026-09-28 on branch `feature/round-metrics` (worktree `tg-voidcrew-metrics`) after a balance audit found that round logs can't answer the owner's questions: mission payouts, trader sales and buybacks write no log lines at all. The owner wants balance tuned against the players who powergame, so the data has to show who earns what, when, and how.

Game code queues rows in memory; a subsystem writes them in batches once a minute on a background query. Nothing on the calling side touches the database, so hooks are safe on hot paths such as `log_combat()`.

## How it works

- **API** (`voidcrew/modules/metrics/metrics_helpers.dm`): `record_metric(category, event, ckey, other_ckey, ship, zone, subject, credits, vouchers, points, quantity, details, actor, location)` with named arguments. `actor` fills ckey, crew ship and location; `location` fills the zone. `tally_metric(...)` sums calls with the same key into one row per minute, for hits and other frequent events.
- **SSmetrics** (`metrics_subsystem.dm`): fires every minute, folds tallies into rows, and writes pending rows with `SSdbcore.MassInsert(async = TRUE)` in batches of 500. Round end flushes; `Shutdown()` does a final blocking flush (it runs before SSdbcore shuts down). Up to 20,000 rows wait in memory while the database is unreachable, oldest dropped first. After 5 failed flushes in a row the held rows are dropped.
- **Switching off**: config `ROUND_METRICS 0` (voidcrew_config.txt), SQL disabled, or a missing table all turn recording off for the round and free the queue. The MC tab entry shows queued/written/dropped counts or the reason it's off.
- **Ship ids** (`metric_ship_id()`): `ship_1`, `ship_2`... handed out on first use and fixed for the ship's life. Unique per round; pair with `round_id`.
- **Zones** are stored as `green`, `yellow`, `red`; a ship interior counts as the ship's overmap tile.

## Table

`round_metric` (schema 5.34, `SQL/migrations/voidcrew_round_metrics.sql`): `id, round_id, round_seconds, datetime, category, event, ckey, other_ckey, ship_id, ship_name, ship_class, zone, subject, credits, vouchers, points, quantity, details`.

- `round_seconds` is exact (seconds since round start); `datetime` is the flush time, up to a minute late.
- `credits` and `vouchers` are signed from the player's side: income positive, spending negative. Exception: `pirate` rows are signed from the NPC's side (positive = players lost money to it).
- `details` is JSON; read it with `JSON_VALUE(details, '$.key')`.

## Categories and main events

The full catalogs, with every column each event fills, are in the header comments of the files named below. Read those before writing a new query.

| Category | File | Main events |
|---|---|---|
| `economy` | `economy_metrics.dm` | `ship_account_change` (the ledger: every change to a player ship's account, subject = reason), `ship_account_drain` (tallied), `cash_deposit`, outpost treasury events, slot machines |
| `cargo` | `economy_metrics.dm` | `cargo_order`, `cargo_market_order`, `cargo_export` (details.kind = stock_block / material / goods), `cargo_loan` |
| `trade` | `economy_metrics.dm` | `shop_purchase`, `shop_buyback`, `mod_bench_upgrade`, `neural_imprint`, `chrome_cradle_service`, colosseum prizes and bets |
| `mission` | `mission_metrics.dm` | `mission_accepted`, `mission_completed` (details.seconds, item_value, total_value), `mission_failed`, `mission_expired`, `mission_dropped`, offer tallies, `board_refreshed`, pirate and player bounties, `zone_work_claimed` (points = reputation gained, one row per settled job, criminal, lair or pirate bounty; details.work_band, capped_gain, reputation_after), `zone_permission_crossed` (a crew reached a reputation step) |
| `research` | `research_metrics.dm` | `node_researched`, `tech_disk_uploaded`, `notes_redeemed`, `experiment_completed`, `destructive_analysis`, `survey_completed`, `dissection`, `scanner_scan` (tallied) |
| `pirate` | `ship_metrics.dm` | `npc_spawned`, `npc_encounter_start`/`npc_encounter_end` (subject = outcome), `npc_negotiation`, `npc_siphoned_player`, `npc_hold_siphoned`, `npc_retreated`, `npc_disabled`, `npc_hull_destroyed`, `npc_crew_wiped`, `npc_boarded`, `npc_claimed`, boarding waves, bounties |
| `player_ship` | `ship_metrics.dm` | `ew_payload_run` (a hacking payload that landed, subject = payload; cartridge purchases are `shop_purchase`), `ship_spawned` (credits = commissioning funds), `ship_purchased`, `crew_joined`, `crew_left`, `command_changed`, `ship_claimed`, `ship_destroyed`, `ship_removed`, weapon-hit tallies `laser_hit_hull` etc. (points = damage) |
| `combat` | `combat_metrics.dm` | tallies `pvp_hit_<class>`, `npc_hit_<class>`, `hit_by_npc_<class>` (class = melee / unarmed / thrown / ranged), `npc_killed` |
| `death` | `combat_metrics.dm` | `player_died` (subject = cause: suicide, pvp, npc, gibbed, vacuum, brain, suffocation, burn, toxin, brute), `revived` (subject = method, points = seconds dead), `respawned` |
| `lockup` | `trade_prison/outpost_prison_metrics.dm` | `lockup_booked` (subject = `<stars>_star`, quantity = sentence seconds), tallies `lockup_served` and `lockup_worked_off` (subject = job kind), `lockup_escape`, `lockup_break_in`, `lockup_riot`, `bounty_claimed_live`, `bounty_claimed_dead` (see [[modules/trade_prison]]) |

**Double counting.** The `ship_account_change` ledger overlaps every event that moves ship money (missions, cargo, shops, bounties) on purpose. Sum credits within one event, or use the ledger alone for totals; never sum credits across all rows. Research points: sum either the points that land in a web (`notes_redeemed`, `experiment_completed`, `destructive_analysis`) or the points produced (`survey_completed`, `dissection`...), never both. Pirate bounties appear as `mission`/`pirate_bounty_*` (player side, with ckey) and `pirate`/`npc_bounty_*` (NPC side).

## Queries

Replace `@r` with a round id (`SET @r = 1234;`). The first 6 hours is `round_seconds < 21600`.

Income per ship at 1, 2, 4 and 6 hours, richest first (the powergamers):
```sql
SELECT ship_id, MAX(ship_name) ship, MAX(ship_class) class,
  SUM(IF(round_seconds < 3600, credits, 0)) h1, SUM(IF(round_seconds < 7200, credits, 0)) h2,
  SUM(IF(round_seconds < 14400, credits, 0)) h4, SUM(IF(round_seconds < 21600, credits, 0)) h6
FROM round_metric WHERE round_id = @r AND event = 'ship_account_change' AND credits > 0
GROUP BY ship_id ORDER BY h6 DESC;
```

Where the money comes from, by reason:
```sql
SELECT subject reason, SUM(credits) credits, COUNT(*) n FROM round_metric
WHERE round_id = @r AND event = 'ship_account_change' AND credits > 0 AND round_seconds < 21600
GROUP BY subject ORDER BY credits DESC;
```

What people buy, and when they first bought it:
```sql
SELECT event, subject, SUM(quantity) qty, -SUM(credits) spent, -SUM(vouchers) vouchers, MIN(round_seconds) DIV 60 first_minute
FROM round_metric WHERE round_id = @r AND event IN ('shop_purchase', 'cargo_order')
GROUP BY event, subject ORDER BY spent DESC LIMIT 40;
```

Materials-market trading loops (buy materials, sell stock blocks):
```sql
SELECT ship_id, MAX(ship_name) ship,
  -SUM(IF(event = 'cargo_market_order', credits, 0)) bought,
  SUM(IF(event = 'cargo_export' AND JSON_VALUE(details, '$.kind') = 'stock_block', credits, 0)) blocks_sold
FROM round_metric WHERE round_id = @r AND category = 'cargo'
GROUP BY ship_id HAVING blocks_sold > 0 ORDER BY blocks_sold DESC;
```

Missions done, pay and time taken:
```sql
SELECT subject mission, zone, COUNT(*) done, SUM(credits) credits, SUM(vouchers) vouchers,
  ROUND(AVG(JSON_VALUE(details, '$.seconds')) / 60) avg_minutes
FROM round_metric WHERE round_id = @r AND event = 'mission_completed'
GROUP BY subject, zone ORDER BY done DESC;
```

Research pace: when each node was first reached, and by how many ships:
```sql
SELECT subject node, MIN(round_seconds) DIV 60 first_minute, COUNT(DISTINCT ship_id) ships
FROM round_metric WHERE round_id = @r AND event = 'node_researched'
GROUP BY subject ORDER BY first_minute;
```

Pirate encounters: how they end, and what happens to the hulls:
```sql
SELECT subject outcome, COUNT(*) n, ROUND(AVG(JSON_VALUE(details, '$.seconds'))) avg_seconds
FROM round_metric WHERE round_id = @r AND event = 'npc_encounter_end' GROUP BY subject ORDER BY n DESC;

SELECT event, COUNT(*) n FROM round_metric WHERE round_id = @r AND category = 'pirate'
  AND event IN ('npc_hull_destroyed', 'npc_claimed', 'npc_retreated', 'npc_disabled', 'npc_crew_wiped', 'npc_hold_siphoned', 'npc_negotiation')
GROUP BY event;
```

Deaths by cause and zone, and what NPCs kill people:
```sql
SELECT subject cause, zone, COUNT(*) deaths FROM round_metric
WHERE round_id = @r AND event = 'player_died' GROUP BY subject, zone ORDER BY deaths DESC;

SELECT JSON_VALUE(details, '$.attacker_type') killer, COUNT(*) deaths FROM round_metric
WHERE round_id = @r AND event = 'player_died' AND subject = 'npc' GROUP BY killer ORDER BY deaths DESC;
```

What people die in (armor at death):
```sql
SELECT JSON_VALUE(details, '$.modsuit') modsuit, JSON_VALUE(details, '$.suit') suit,
  ROUND(AVG(JSON_VALUE(details, '$.armor_bullet'))) avg_bullet_armor, COUNT(*) deaths
FROM round_metric WHERE round_id = @r AND event = 'player_died' GROUP BY modsuit, suit ORDER BY deaths DESC;
```

How much PvP, and guns against melee:
```sql
SELECT SUM(IF(event LIKE 'pvp_hit_%', quantity, 0)) pvp_hits,
  (SELECT COUNT(*) FROM round_metric WHERE round_id = @r AND event = 'player_died' AND subject = 'pvp') pvp_kills
FROM round_metric WHERE round_id = @r;

SELECT SUBSTRING_INDEX(event, '_', -1) class, SUM(quantity) hits FROM round_metric
WHERE round_id = @r AND event LIKE 'npc_hit_%' GROUP BY class;
```

Revival loops:
```sql
SELECT ckey, subject method, SUM(quantity) revives FROM round_metric
WHERE round_id = @r AND event IN ('revived', 'revived_repeat') GROUP BY ckey, subject ORDER BY revives DESC LIMIT 20;
```

## Deploying

The table must exist before the game writes to it. Apply `SQL/migrations/voidcrew_round_metrics.sql` to the game database (it also records schema 5.34). Until then the game logs "Round metrics are off this round" once and records nothing. Bumping `DB_MINOR_VERSION` to 34 shows the usual schema-mismatch admin notice on a database that hasn't been migrated.

## Status & known issues

- Compiles clean; the four metrics unit tests pass; a local end-to-end run wrote rows to MariaDB, including real hook rows (commissioning funds, pirate spawns, bounties, player ship spawn). Nothing else has been playtested.
- Not attributed: NPC ship-weapon and turret kills (no mob shooter in `log_combat`), explosions (`log_bomber`), gunners on ship weapons, pirate crew-wipe killers.
- Revival methods are read from the call stack (`caller`), unverified in a live revival.
- `npc_boarded` relies on area `Entered` firing when a mob leaves an assault pod; unverified.
- BYOND trap hit while building: a positional string equal to a named argument's name mis-binds the call. That is why the ship category is `player_ship`. See `skills/voidcrew-traps/references/dm-language.md`.

## Related systems

- [[Economy-audit]] - the 2026-07-28 audit this replaces measuring by hand
- [[Progression]] - the pacing targets these numbers are checked against (6-hour rounds)
- [[modules/cargo]], [[modules/trade]], [[modules/missions]], [[modules/research]], [[modules/npc_ships]], [[modules/trade_prison]] - the systems hooked

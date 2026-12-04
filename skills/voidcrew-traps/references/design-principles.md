# Design principles

Standing design rules for new content. Each has shipped examples in the code.

### A hazard must be visible before it hurts

Players must be able to see an unsafe area, and which way is out, before it damages them.
Telegraph at three scales: the zone (ground colour; fallout sand lights itself
`LIGHT_COLOR_NUCLEAR` against neutral daylight), the source (the emitter's own glow, with
`light_range` equal to its danger radius) and the moment (a cooldown-limited message when the
hazard actually fires). A HUD alert that appears only after damage is not a telegraph. Reuse
existing light colours in `code/__DEFINES/colors.dm` instead of new sprites or overlays.

Where: `voidcrew/datums/mapgen/biomes/wasteland_biomes.dm` (`/datum/biome/nuclear`),
`voidcrew/objects/structures/radioactive.dm`.

### Give every hazard an exit

Dose rate matters less than whether the player can recover. Irradiation used to outlast a
crewmember's own liver, which made it permanent; washing now cures it outright. When a hazard
feels unfair, check the way out before retuning the damage.

Where: `code/datums/components/irradiated.dm` (`on_clean`).

### Boss abilities are telegraphed questions about where to stand

A good elite or boss ability is a telegraphed spatial demand: it asks where the player will be
standing in the next two seconds. A kit is good when its abilities ask different questions,
and better when two combine. Avoid abilities that are rules about the fight (drain cells, jam
comms, adapt to damage type): they are solved once at the loadout screen and the fight turns
back into a damage race. Write bespoke abilities per creature on `/mob/living/basic`, using
`/mob/living/basic/boss/thing` as the structural template, rather than reworking the shared AI
framework.

Where: `code/modules/mob/living/basic/boss/thing/`,
`voidcrew/modules/missions/missions/big_game_hunt.dm` (planet boss delivery; it overrides
health).

### Zones limit PvP, not power

Green, yellow and red restrict what players may do to other players (weapons only in red,
interdiction outside green). They do not restrict gear or abilities used against mobs or the
environment. Loot is tiered by where it drops, not where it is used.

Where: `voidcrew/_DEFINES/overmap_zones.dm` (`ZONE_WEAPONS_ALLOWED`, `ZONE_INTERDICTION_ALLOWED`).

### Reward follows risk, and must beat the obvious alternative

Deeper bands pay more through amounts and odds, not through content locked to a band: every
loot band can reach every tier, contracts scale by band, and ore amounts scale with the zone
while ore types stay universal. Any reward must beat the easy alternative, or it is dead
content: a contract pays more than selling the asked goods at the same counter.

Where: `voidcrew/_DEFINES/loot.dm`, `voidcrew/modules/missions/_missions.dm`
(`apply_zone_scaling`), `voidcrew/modules/trade/shop.dm` (`roll_contract_reward`).

### Vouchers are the currency that cannot be farmed

Trade vouchers are physical, never sold for credits, and only paid for goods a ship cannot
manufacture (planet minerals, fauna harvests, ruin finds) or for dangerous work. A
lathe-printable voucher buyback breaks the economy in one shift.

Where: `voidcrew/modules/trade/shop_buyback.dm` (header), `voidcrew/modules/trade/voucher.dm`.

### Pay for work a player did, not for an item that exists

Players can build belts, Big Manipulators with mindless monkey workers, circuits that hear speech,
endless plumbing and free vendors from roundstart. Any feature that pays for "an item of type X
arrived" or "this state is good" will be fed by those. Before designing a payout, check each
abuse pattern in the vault's Automation audit: buy-and-resell, laundering through the deep fryer,
pre-staging the answer before the request exists, monkey labour, AFK bodies keeping AI awake,
stockpiles, and filler items. Stamp provenance when a player-driven step creates the item,
count only deliveries that arrive after the request, and pay machine deliveries a lower rate.

Where: `vault/Automation-audit.md` (kit), `code/game/machinery/big_manipulator.dm`,
`code/datums/ai/_ai_controller.dm` (`get_expected_ai_status`), `voidcrew/modules/vending/_vending.dm`.

### Tune at the spawn site, not on the shared type

Mob types, items and turfs are reused across zones and systems. Scale difficulty or value
where the thing is placed (a spawn-site multiplier, a band table), so one change does not
leak into every other use.

Where: `voidcrew/modules/npc_ships/code/npc_ship.dm` (`scale_npc_ship_pirate_health`).

### Sensors buy reach and identity, not sight

What a crew can see around its ship is fixed and free; research extends how far a scan reaches
and what it can identify, and charts are the only way to learn hazards at a distance. Moving
things are never remembered. Keep new sensor features inside that split.

Where: `voidcrew/modules/overmap/code/modules/overmap/ship_sensors.dm` (header).

### Never act permanently on one bad reading

Anything that runs every tick or every UI refresh must log a surprising state and judge again
next time, not unbind, delete or disable on the first odd frame. One transient failure should
cost one tick, not the rest of the round.

Where: `voidcrew/modules/overmap/code/modules/overmap/ship.dm` (`refresh_engines`).

# Economy, timers, ownership and lifecycle

What players do with money, clocks and time away, and what happens to a feature when its owner,
its host or the round changes. Paths are repo-relative. **VC** marks Voidcrew code.

## Economy and timers

### Anything profitable once will be done a hundred times
Buy and cancel, buy and resell, kill and replace, trigger and reset: players loop whatever pays.
Money leaves the loop only where the feature charges more than it gives back.
Ask: for every payment in and out, what does doing it a hundred times in a row earn? What is the
cheapest input that still triggers the payout?
Safe pattern: refund exactly what was paid (the outpost upgrade cancel does), charge before any
yield, and see "Pay for work a player did" in the traps skill's `design-principles.md` and the
vault's Automation audit for payouts on items and states.
Where: `voidcrew/modules/player_outposts/outpost_upgrades.dm:230-266`.

### A toggle that restarts a countdown is a reset button
If switching a feature off and on sets its timer to the short first-time value, players toggle to
skip the long wait. The same goes for re-placing, re-linking or re-opening anything with a
cooldown.
Ask: which timers does each toggle, rebuild or re-open touch?
Safe pattern: store the earliest allowed time ("ready at") on the thing the cooldown protects, and
never shorten it from a toggle.

### A fresh replacement makes killing a reset
When a dead NPC is replaced by a new one that arrives fed, clean, healthy and calm, killing a
neglected or angry NPC is cheaper than caring for it, and killing a whole group ends whatever
trouble they were in. Gibbing skips any body-pickup delay (see the destroy file).
Ask: what does a death cost the owner, compared with looking after the NPC? Is killing meant to be
the answer to trouble?
Safe pattern: a real cost for deaths in custody (a fine, a longer refill), decided with the owner.

### Fines capped at the balance are optional
A fine written as "take up to N from the account" costs nothing when the account is empty, and
the people who can spend from an outpost treasury can withdraw it to their own accounts at any
time. So an owner who keeps the treasury near zero never pays a fine.
Ask: can the payer empty the account before the fine lands?
Safe pattern: record what could not be taken as debt, pay the debt first out of the feature's
future income, and suspend the feature's benefits while debt is owed.
Where: `voidcrew/modules/player_outposts/outpost_services.dm:60-99` (`can_spend`, `withdraw_to`).

### Payouts for kills go to whatever does the killing
A bonus paid "when the creature dies" is also paid when turrets, a trap, an explosion or another
NPC kill it. Players build turret nests to farm such bonuses safely. `relay_attackers` reports
projectile and thrown hits as attacks by their firer, so turret and trap hits look like player
attacks to anything that listens.
Ask: should the bonus depend on who or what did the work?
Safe pattern: track damage by source and pay in proportion to damage dealt by player-controlled
mobs, or pay nothing for automated kills.
Where: `code/datums/elements/relay_attackers.dm`.

### AI sleeps when nobody is on the level; subsystems do not
A basic mob's AI is off whenever no living mob with a client stands on its z-level, and idle when
no client is near. Only mobs with a client register on a level, so SSD and disconnected bodies do
not keep AI awake, but a connected AFK player does. Player outposts own a whole z-level; the ship
bay is a turf reservation on a shared level. Timers on SSprocessing or SSobj keep running either
way. So a feature driven by a subsystem advances while its NPCs stand frozen.
Ask: what should still happen while nobody is there: income, needs, decay, trouble, fines? What
does the owner find when they come back?
Safe pattern: give the feature an abstract "nobody watching" mode for what must continue (the
outpost prison's prisoners help themselves to food in reach), and decide whether bad outcomes may
progress unwatched. Say so in the design.
Where: `code/datums/ai/_ai_controller.dm:202-208,251-276`, `code/modules/mob/living/living.dm:1916-1944`,
`code/modules/mob/living/logout.dm:2`.

### Disconnecting and cryo
Disconnecting drops a player from the level's client count. Cryo deletes what a player carries
after 15 seconds, including items the feature handed out and mobs without a client. Anything a
feature gives a player (a key, a serum, a quest item) can leave the round with them.
Ask: what if the player holding the feature's item disconnects, cryos or dies somewhere else?
Where: `voidcrew/modules/cryo/despawn.dm:75-78,238-254`.

## Ownership and lifecycle

### Ownership is a ckey, with stewards, treasurers and residents
**VC** A player outpost belongs to `founder_ckey`; ownership survives death and respawn, and only the
owner's current mind may manage. Stewards manage, treasurers spend, residents live there. The
owner's ship is looked up through the owner's mind; if that ship dies, ownership is unaffected.
Where: `voidcrew/modules/player_outposts/player_outpost.dm:28-33,177-223`,
`voidcrew/modules/player_outposts/outpost_services.dm:52-74`,
`voidcrew/modules/player_outposts/outpost_residents.dm:2-10`.

### Abandoning and transferring keep the money and the upgrades
**VC** `abandon()` clears stewards, treasurers, clearances, builders and the advert, closes residency,
opens docking and cancels pending freight. It leaves the treasury balance, the residents list and
every bought upgrade in place, so whatever a feature keeps doing afterwards pays into an account
nobody owns, and the next claimant inherits it. Claiming needs a vacant outpost and the claimant
standing on it. Transfer strips the old owner's roles, makes the new owner a resident and swaps
the ckey and mind.
Ask: what should the feature do on abandonment (stop, wind down, keep running)? On transfer, does
anything store the old owner?
Where: `voidcrew/modules/player_outposts/player_outpost.dm:747-766,771-803`.

### Deleting the host
**VC** Deleting a player outpost deletes its upgrades, berths, freight, cart and treasury and removes
its docks. The admin delete button refuses while a load is running, a ship is docked or approaching,
or any living mob stands on the claim, and every basic mob counts. A feature that keeps NPCs on the
claim therefore blocks admin deletion until someone removes them, and if the feature spawns
replacements, they come back.
Ask: does the feature's own population block its host's deletion?
Safe pattern: have the deletion check skip mobs the feature deletes itself, or give the admin panel
a way to shut the feature down first.
Where: `voidcrew/modules/player_outposts/player_outpost.dm:90-132`,
`voidcrew/modules/player_outposts/outpost_admin.dm:307-332`.

### Admin deletes of parts, hard deletes and dangling refs
Admins delete single objects with VV: the feature's controller datum, a door, a console, one mob. A
datum that is deleted while its owner still holds a plain ref leaves a harddel and a stale state
("already installed"), and a guard like `if(thing)` treats a deleted datum as present.
Ask: for each ref the feature keeps, what if the target is deleted out from under it?
Safe pattern: weakrefs for world objects; `Destroy()` clears the owner's ref to it, and the owner's
list entry; guards use `QDELETED()`. See the traps skill's `tg-apis.md` on qdel and Destroy.

### Round end
Nothing in player outposts persists across rounds.
Where: `voidcrew/modules/player_outposts/player_outpost.dm:15`.

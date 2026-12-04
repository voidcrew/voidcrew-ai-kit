# Brief: rate gear with every peer in view

Read-only on the game. Don't change game code, don't commit. Use absolute paths in shell commands. Don't compile or run a world. Read the code when a rating depends on it. Live round logs may help if you have
access and a specific question is worth it; never touch server config.

## What this is

We keep a catalog of the game's gear so tiers, price bands and restrictions come from one structure instead of someone's head. You rate the categories your prompt names. **Agents rating alone get this wrong:** they see that mesons show
structures through walls and call them superb, missing that they're cheap, common and small in the grand scheme. Never rate an item alone.

## Input

Under `data/gear_catalog/` in the checkout your prompt names:
- `sheets/<category>.txt`: every obtainable item in the category, one row each, similar items together: stats, how players get it, and a clipped note. Read the whole sheet first. The header explains its codes.
- `items/<category>.json`: the full facts and sources, under `items[path]`, if a row isn't enough. It's large, so look up specific paths with a script rather than opening it.
- `notes/*.jsonl`: full notes on behaviour numbers can't show, keyed by item path or owner type. Notes come from reading code; check the code if a note decides a rating.
- `tools/gear_catalog/ratings/<category>.json`: existing ratings, if any. Read them first and keep to them unless the item changed or you have a real reason, which you state. **Never change a `locked` item.** If you think an owner's call is wrong, say so in your findings.

Spot-check a sample of stats against the code before trusting a whole group.

## Standing owner rules

- Rounds last six hours. Balance against players who know the game and powergame, not the median crew. Progression that makes sense, not grind.
- Green-zone players must be able to get every kind of resource.
- **Crew reputation gates what crews buy, research and get offered. Exploration and looting may bypass it on purpose.** A gated item found in the field isn't a hole. Peddlers count as exploration. Shops, cargo, printing and crafting are what reputation and tiers govern.
- Player ships start with their master guns and ammo. That's settled.
- Reputation steps: 4 (yellow), 11 (advanced), 22 (elite). A strong crew reaches them at about 1, 2 and 3 hours.
- Current tiers in the wiki and shops are a reference, **not** the answer. Saying they're wrong is a useful result.

## What the tiers mean

Tiers have to line up across categories, so a red helmet and a red gun feel like the same stage of a round.

- **green:** what a crew can reasonably have from the start in the green zone. A disabler, a surplus rifle, a basic armor vest. Mesons.
- **yellow:** a clear step up that a crew should earn, about the first hour. A laser gun, a C-20r, thermals.
- **red:** what strong crews fight with at about two hours and later. An L6 SAW, an anti-materiel rifle.
- **above:** uniques and round-warpers that shouldn't be on any shelf.
- **none:** harmless gear with no bearing on power or progress, which a crew doesn't need to earn: plain tools, boxes, cosmetics that slipped through.

Guns already rated are your calibration: `tools/gear_catalog/ratings/guns.json` and `eyewear.json`. Disabler 32, laser gun 44, C-20r 79, L6 117 on the gun score, where green is under 40 and red is 110 up. Don't copy the number; ask what a player would give up to hold this instead.

Worth settling for specific kinds of gear:
- **Kits and parts** rate as what they make or unlock. A kit that turns a gun into a tesla cannon is rated like a tesla cannon.
- **Ammo** follows its gun's tier unless the round itself is the power (armor piercing, incendiary). Plain ammo for an old gun can be `none` if the gun is green and the ammo is common.
- **Containers** rate as what's inside when they come filled with gear; an empty or generic one is `none`.
- **Armor:** coverage, slowdown, what it blocks and how much of it is on the body count as much as the numbers. A heavy suit that can't fit a helmet isn't its sum.
- **MODsuits:** a control unit is rated with what it ships with, a module for what it adds per complexity point and per unit of power.
- **Implants and cyberware:** rate the power, and note how hard it is to fit. Surgery access isn't fully traced, so say when that decides a rating.
- **Tools and medical:** most are `none` or `green`. Rate them higher only if they change what a crew can do or survive.

## Method

1. **Obtainable first.** The sheet is already limited to what players can get. Anything on it that really is a toy, an admin item, a leftover or needs a system nobody has goes to `unrated` with that word, and one reason in your report if it surprised you.
2. **Group peers.** Split each category into groups of things a player would actually choose between. Rate each item against its group, then against the whole category, then against other categories' anchors.
3. **Separate power from availability.**
   - **Power:** what it does in a player's hands, from stats and notes. Give drawbacks full weight.
   - **Availability:** how easily it's had. **Availability doesn't set the tier, but it decides how much an item matters** and feeds the findings. A strong thing everyone can print at round start is a real finding, as is something fine that's needlessly scarce.
4. **Tier.** Give each item: `group`, `tier`, `rank` in its group, `reason` (one plain line that stands alone: a reader sees it without the sheet), `confidence` (`high`, `medium`, `low`). A row of near-identical items can share a reason.

   Where a formula would help, use one and state it in `method`. Where it wouldn't, don't force a number. Don't overwrite a gun's `score` by hand: use `score_inputs` only where the score misleads, with the reason.
5. **Findings.** The real payoff. Rank them by how much they matter:
   - shop, cargo, printing or crafting routes that reach something above what that route should (a red item with no reputation gate). Don't list loot, exploration or starting gear;
   - items whose current tier disagrees with your rating;
   - strong items with very wide access at round start;
   - things with no sensible route that a green-only crew should have;
   - prices far out of line with power, among items sold.
6. **Questions.** **At most three** that only the owner can answer, each with your recommendation. The owner doesn't review ratings line by line, so never ask them to check a rating. Most of what you decide, decide.

## Output

Write the files your prompt names, under `data/gear_catalog/rating-out/`:

- `<name>.json`, one per category: `{"category": "...", "method": "one or two sentences", "groups": [...], "items": {path: {"name", "group", "tier", "rank", "reason", "confidence"}}, "unrated": {path: word}}`. Every row of the sheet appears exactly once, in `items` or `unrated`. **Keys are full type paths** (`/obj/item/clothing/suit/armor/vest`): the sheet shortens them, so restore them. `unrated` values are a single word: `toy`, `admin`, `leftover` or `needs another system`. Put any longer reason in your findings.
- Tracked files get your `method` and `reason` text, so never mention AI, models or the people working on this.
- Keep helper scripts in a private scratch folder named for your categories. Other readers may be working at the same time.
- `<name>.findings.json`: `{"findings": [{"path", "name", "kind", "severity": "high|medium|low", "what", "suggestion"}], "questions": [{"question", "recommendation"}], "anchors": [{"item", "tier", "why"}]}`.

Write for a tired owner who plays the game: plain words, no code names in prose, no shorthand. Check that the files parse and that every row is covered with a short script before finishing.

## Report

Return: counts per tier per category, how many are low confidence, your anchors, the top five findings in a sentence each, your questions, and anything you couldn't judge from the data.

# Brief: plain notes on what gear actually does

Read-only on the game. Use absolute paths in shell commands. Don't run the game or compile. Change nothing except your output file.

We keep a catalog of the game's gear. Stats and sources come from a script. For items whose behaviour numbers can't capture, you write a short note saying what they
actually do. A later reader uses your notes, with the stats of every peer, to rate gear.

**You give facts, not ratings.** No "strong", "good", "weak", "useful", "balanced", tiers, value judgments or advice. Don't compare it with other items. The rater does that.

## Input

Your batch file lists owner types: the type that defines behaviour. Each entry has `path`, `category`, `name`, `desc`, the `procs` and `parts` (components and elements) the script found, and up to five example `items`
that inherit it. Stats and sources for any item, if you need context, are in `data/gear_catalog/items/<category>.json` under `items[path]`. Don't repeat those numbers in the note.

## For each owner

Read the code for that type and its parents (`Grep` the type path and proc names; `code/` is upstream, `voidcrew/` is ours). Write down what a player would actually experience that the stats don't show:
- what the special behaviour does, in plain words, with its real numbers: "Every third shot in a burst sets the target on fire for 5 seconds";
- conditions and limits: needs a pin, only works for a job, drains something, breaks, jams, blinds on EMP;
- side effects on the user;
- what it stops or counters, if the code says so directly.

If a proc is plumbing with no effect a player would notice (icon updates, sounds, inventory bookkeeping), say `no player-visible effect` and mark it `plumbing`. That's a useful answer, so don't pad it. If you can't work out what something does, say so and mark it `unknown`. Don't guess.

Keep each note to one or two short plain sentences. Follow the proc: the name or a comment can be wrong.

## Output

Write the file your prompt names, one JSON object per line, every owner in your batch exactly once:

`{"path": "...", "note": "...", "effect": "special | plumbing | unknown", "refs": ["voidcrew/modules/foo.dm:123"]}`

`path` is the owner's path, exactly as the batch gives it. Check the file parses and the count matches the batch before finishing. Return only: owner count, how many were `special`, `plumbing` and `unknown`, and any you're unsure of.

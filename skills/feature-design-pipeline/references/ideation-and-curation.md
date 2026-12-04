# Grounded creativity and curation

## When

After the core of the feature works and a human has playtested it, or when the owner asks for
enhancements. Idea agents need real code to ground against; before that they produce wish lists.

Build the chosen ideas on their own branch and worktree, cut from the latest integrated commit of
the feature branch. Never pile them onto the feature branch while it is still being fixed.

## Lenses

Run three idea agents in parallel, read-only, each with one lens. Each writes one document.
Overlap between lenses is expected; curation merges it.

| Lens | Questions | What it produced for the prison |
|---|---|---|
| Inhabitant life | What do the NPCs do, remember and feel about each other and the crew? What gives a well-run feature drama that is not punishment? | birthdays and a cake party, cards and dice with the crew dealt in, friends and rivals, staff reputation, graffiti |
| The wider game loop | How does the feature connect to missions, pirates, bounties, exploration, other crews, late joiners, the kitchen, the round's arc and the money elsewhere? | stun turrets, NPC guards, interrogation leads to ruins, pirate capture, jailbreak raids |
| Interaction and feel | What is using it like from one moment to the next: direct interaction, feedback, sound, state you can read without a UI, onboarding? | a talk menu, moods readable on examine, a riot you hear coming, a meal bell, a whistle |

Other lenses when they fit: threat and pacing; set pieces and spectacle; the operator's tools and
admin controls; scale (twenty players, five outposts); newcomers.

Three sections at the top of each lens document made the ideas better:

- **What exists now**, verified in code, so ideas build on it instead of repeating it. The prison's
  life lens noticed that a deck of cards and dice already sat on the mess tables and no prisoner
  used them.
- **A design thesis**: three to five principles for this lens. The life lens wrote "the prisoner
  is short-lived; the wing is long-lived", so memory goes on the wing, not the prisoner, because
  sentences last 8-15 minutes.
- **Ground rules**: the owner decisions and standing rules the document keeps.

## The idea entry

- **Pitch.** One or two sentences.
- **What players do.** Concrete actions.
- **Why it is fun.**
- **Liveliness.** What a player watching sees and hears.
- **Balance.** What it moves: money, mood, time, risk. Which part of the balance model it touches.
  Most good extras move mood, speech or trouble and leave pay alone.
- **Abuse.** The `player-abuse-review` categories that apply, and the decision for each.
- **Feasibility.** The types, procs, signals and map objects it uses, each with file:line at a
  named commit, and what does not exist yet.
- **Size.** S: about a day of agent work, under about 300 lines. M: 300-900 lines plus tests.
  L: a new mob, AI or system, 900-2,000 lines. XL: several systems or a new player role.
- **Performance.** Added cost per tick and in memory, and the worst case players can force.
- **Depends on.** Other ideas and owner decisions.

Each document ends with a performance table covering every idea, the owner questions it raises, a
top N (six worked) by fun-to-effort with an execution sketch for each (files, procs, tests, one
playtest question), and a "next in line" list.

## Grounding findings

The point of these agents, compared with brainstorming, is that they read the code. Ask each one
to report where its brief was wrong and what it found on the way that is true whatever gets built.
The prison's lens agents found:

- every prisoner in the same outfit looked identical, because the appearance was cached on one
  fixed dummy body;
- a player-built cleanbot already automated most of the cleaning chore that the balance model
  treated as work;
- tg handcuffs refuse anything that is not a carbon mob;
- a ship turret mounted on an outpost wall could be switched off by any visitor;
- the camera screen the brief pointed at did not exist in the outpost code.

Route defects to the "fix on the main branch" list, facts that change the numbers to the balance
model, and brief errors to the orchestrator so later briefs stop repeating them.

## Curation

One agent, after the lens agents finish. Its document replaces theirs for building and says so.

1. **Merge duplicates** into one table: idea, sources (lens and number), disposition.
2. **Dispositions:**
   - *Build*: this round's set.
   - *Stretch*: build if time allows.
   - *Next*: fits the code and needs no owner decision.
   - *Grand*: needs its own design round with the owner.
   - *Needs the owner*: would change a decision or a standing rule; never planned (see
     `discovery.md`).
   - *Fix on the main branch*: a defect found on the way.
3. **Fix on the main branch.** Small separate fixes on the feature branch, each with a test and
   its own commit. Land the ones the new work depends on before cutting the enhancement branch.
4. **Choose the build set by value**: the owner's wow factor, what the owner asked for by name,
   size against the time available. Say why in a paragraph.
5. **Refine each kept idea into a spec**: behaviour, numbers and why, economy, liveliness,
   telegraph (how players see it coming), abuse findings and decisions, performance, tests.
6. **Check balance.** Extend the consolidated simulation (import it and subclass the model) with
   the new pieces, and show that honest play still wins in every column and that no extra lifts
   an exploit near honest play. The prison's extras sim added guards, turrets and a cleanbot on
   top of the consolidated model.
7. **Plan the build**: work packages, API table and data contracts (see `build-planning.md`).
8. **Owner questions**, each with the default the build will follow, and a "next and grand" list.

Then the owner picks. Expect changes. The prison's owner dropped two items from the build set,
added one from "next", and approved two "needs the owner" items, one of them as an explicit
exception to a standing rule. Build what the owner picked, and move the rest to "next".

# Discovery with the owner

The owner is whoever decides what the game should be: the project lead, or the developer who
asked for the feature. Discovery ends when the decisions log answers every question that changes
what gets built, and everything else has a default.

## The decisions log

Put it at the top of `design.md`. Example entries from the prison:

```
## Decisions log (owner, 2026-09-24)

4. Medical care: brute kits (bruise packs, sutures) work. No chemicals.
5. Untreated injuries never kill. They lower pay and overall health. No natural regen.
9. No lockdown. No sleep gas.
10. Unresolved riots break out and trash the outpost with the pirate boarder AI.
    "Loose too long = escaped + fine" stays; the owner sees it as the answer to players walling
    off the wing (assumed: an unresolved riot counts as escapes after the timer even if walls
    kept the prisoners in).
14. Placement moves to the management console (owner, after trying the drone flow: the room was
    far bigger than the drone's view). Replaces decision 1's placement.
```

Rules for the log:

- Number the entries and never renumber. A changed decision is a new entry that names the one it
  replaces.
- Record the owner's reason when they give one. Agents use reasons to judge cases the decision did
  not foresee: decision 10's reason told later agents what to do about walled-off wings.
- Write down your own reading of an unclear decision, marked "assumed", and confirm it at the
  next chance.
- Negative decisions matter ("No lockdown. No sleep gas."). They stop agents from adding the
  obvious feature the owner already rejected.
- Standing project rules (the rules file, `voidcrew-traps` `design-principles.md`, the owner's
  known preferences) apply without being restated. Restate the ones this feature is likely to
  brush against, such as "hazards are visible before they hurt" for anything with a timer.
- Every later document copies the decisions it depends on into its opening section. The prison's
  balance consolidation opened with a paragraph of "owner decisions this spec builds on (not up
  for change)".

## What to ask

Ask what changes the build:

- **Outputs and money.** What the feature produces, who pays for it, where the money goes, and
  roughly how it should compare with other income ("passive income, but less than flying").
- **Who may use it.** Owner, crew, residents, visitors. Who pays when a visitor misuses it.
- **Nobody home.** What happens while no player is on the level. NPC AI sleeps then; subsystem
  timers do not.
- **Failure.** What neglect costs, whether anything can kill, what must never happen.
- **Scale.** Capacity, duration, how often things happen.
- **What excites them.** The "wow factor". Put it at the top of every brief after this.

Do not ask about what you can decide and the owner can cheaply change after a playtest: exact
numbers (make them defines), text, sprites, room layout details. Decide them, mark them as
defaults, and list them in the next summary.

How to ask:

- About five questions at a time, each with a proposed default and one line on why it matters.
- Show a mockup for anything visual before building it. The prison's hand-drawn status icons were
  rejected on sight; tg's thought bubble with the real item sprite inside was accepted.
- When the owner says "continue" or "just build it", adopt the defaults, write them into the spec
  marked as defaults, and list them in the next summary. Work never waits on an unanswered
  question that has a default.

## Needs the owner

Keep a separate table of ideas and findings that would change a settled decision or a standing
rule. None of them is built until the owner rules.

| Idea | What it would change | Default until answered |
|---|---|---|
| Tunnel escapes | A new way out; the decision on escapes covers riots and breakouts only | Not built |
| Commissary and cigarettes | A new income stream and smoking in the wing | Not built |
| Lying interrogation leads | A standing rule: deception is atmosphere, never a mechanic | Not built |
| Prisoners mop the floor | Automates the cleanliness chore the pay rewards | Not built |

The owner may approve an exception. Record it as a decision that names the rule it overrides and
its scope. The prison's owner later approved lying interrogation leads "for this feature" only.

## Backlog

Things the owner wants later, in their words, with any "do not drop this" notes. When a backlog
item touches current work, give it an interim rule in the spec. The prison's guards and turrets
were backlogged, so the trouble step used an interim rule: turrets ignore prisoners inside the
wing and fire on escapees.

## Build order and step specs

Split the build into steps that each end with a human playtest. Make the first step small and
make it prove the frame. The prison's step 1 was the upgrades shop, placement and an empty room;
prisoners came in step 2, trouble in step 3, experiments in step 4.

A step spec has:

- **Player flow.** One paragraph from the player's side, start to finish.
- **Numbers.** Each a define, with the arithmetic that sets it (pay ceiling per hour, payback
  time). Later, the balance consolidation replaces these.
- **Pieces.** Types, files, map changes, sprites.
- **Data contract** for every UI: `ui_data()` keys with types, actions with params.
- **Admin tooling** that reaches every state quickly in a playtest: spawn, fill, fast-forward,
  trigger each event, reset. The prison's owner asked for this after the first playtest; plan it
  from the start.
- **Tests.**
- **Technical anchors.** The code the step builds on, file:line, "verified <date> at <commit>".
  A read-only survey agent can produce these before the spec is written (prompt template 2).

## Playtest feedback

Record it as a dated revision: "Step 2 revision (owner playtest feedback)". Quote the owner where
the wording carries intent. The prison's owner said the prisoners "don't move naturally, they
need to do things", which turned idle wandering into a routine AI with real objects and became
the feature's main selling point.

Feedback that depends on an unsettled model waits and says so ("deferred to step 3: needs the riot
model the owner has not confirmed").

Try user interfaces in a playtest before building more on them. The prison's first placement
flow used the construction drone's camera; one try showed the room was bigger than the view, and
placement moved to a schematic map in the console.

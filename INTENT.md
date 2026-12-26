# Who is this for, and why will they stay?

A reader might come to a coastal mystery for the pleasure of noticing what the authorities missed. A chapter spent mending a boat can still belong in that book. If the last two runs of chapters have offered no evidence worth noticing, ask whether the work has changed direction.

Story Ledger separates three questions.

| Question | Where to look |
| --- | --- |
| What experience did the author promise the intended reader? | `x-intent` and the direction review |
| Who knows what inside the story? | Character state, facts, and scene evidence |
| What has an audience actually been shown in a particular adaptation? | Events and [release history](SERIES.md) |

## Start with the reader

Fill in the optional `extensions.x-intent` section of [the template](template.json). Delete it if you do not need it. [Low Water](examples/low-water.json) has a completed review.

- **audience** identifies the readers by their tastes, expectations and, where useful, age range. A rating alone is rarely enough.
- **promise** is a short description of the experience across the work. Include this and the audience in every writer brief. Keep both free of spoilers.
- **goals** maps permanent IDs to editorial questions or aims. Identify what a reader would experience, not how many times a plot device appears.
- **interval** is the number of chapters in each review period, an integer of at least two. Choose one at the outset. Changing it requires reviewing prior groupings.
- **protect** is a short list of fact keys that must survive changes of focus. Once a fact enters the story its latest value is included, even without recall. Keep distinct accounts under separate keys. A reminder is never a request to dramatize it.
- **reviews** starts as an empty object. Each completed review is keyed by the permanent ID of the last chapter of the period.

## Two independent workflows

For a chapter, read the ordinary brief. Keep detailed goals and prior editorial ratings out of the drafting instructions. Decide what the present scene needs.

```sh
python3 ledger.py brief examples/low-water.json --through 1
```

For planning, or after a complete period, read the direction report. In the offline reader expand **Editorial direction** on the Novel tab. Review the original high-level promise before weighing recent summaries. Look across periods, including the last time each goal was clearly present.

```sh
python3 ledger.py direction examples/low-water.json
python3 ledger.py direction examples/low-water.json --require-reviewed
```

For each goal, record a reading, a note explaining its effect on the reader and event IDs from this period. Use **present** for a clear example, **resting** for an intentional absence, or **watch** for a possible drift. A watch note belongs in planning. Never insert a scene merely to change the label. Reconsider repeated rests as carefully as repeated warnings. A deliberate change in the promise is an author decision.

```json
"reviews": {
  "signal": {
    "doubt": {
      "reading": "present",
      "events": ["returning", "register"],
      "note": "The reader can see a conflict that Sol cannot."
    },
    "kinship": {
      "reading": "resting",
      "events": [],
      "note": "The siblings are apart. The effect on their relationship can wait."
    }
  }
}
```

The CLI checks references and complete coverage of declared goals. It requires evidence for present, allows an empty list for resting or watch, and keeps missing reviews visible beyond their due chapter. Strict review mode also fails if a completed interval has no review. No editorial rating fails a build. Earlier cutoffs hide later reviews. The statements of intent are standing material.

A human or agent must read the work to judge its effect. The software cannot measure atmosphere or detect an author silently changing a goal. Keep the ledger in version control, review intent changes separately, and never send the private review as an audience handoff.

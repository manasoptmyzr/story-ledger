# Plan a stretch of chapters

Before drafting, write down what a reader might think they are reading today. Then decide what you want them to think at the next natural pause. A perfectly good aim is to sustain a convincing false impression. A revelation can wait for another volume.

In [Low Water](examples/low-water.json) the first two chapters put a ship’s return in doubt. Over the next three the author wants readers to worry that the siblings might prefer different answers. The author can move scenes, spend time at sea, or change the length of the stretch without promising a solution.

```sh
python3 ledger.py effect examples/low-water.json
python3 ledger.py effect examples/low-water.json --through 1
```

## Optional format

In the ledger’s extensions object, add an `x-reader-effect` object. Both members are optional.

- `stretches` is an array. Give each plan four text fields. Use `entry` for the starting impression, `aim` for what readers should experience by the end, `open` for what may remain unclear and `approach` for possible ways to get there.
- Set `after` to the preceding chapter ID or omit it to begin at the opening. Use a positive integer `span` for a rough number of chapters. When ready to review, replace span with `through`, the actual last chapter ID. Preserve the original aim. Explain changes in the review.
- A completed stretch may include a `reading` object with three text fields. Identify the `source`, summarize the `impression` and give the editor’s `decision`. Label a retrospective reconstruction or an AI reading honestly.
- `deltas` maps chapter IDs to objects with a short `shift` and an `events` array of supporting IDs from that chapter. These are editorial interpretations. A shift can be reassurance, a deepened doubt or deliberate rest. Skip chapters where a note adds little.

## Get a reading

Give a fresh reader only the released prose through the chosen point. Ask what kind of story this seems to be, what they want next, what they fear, and what feels confusing. Ask which moments led them there. Save the answer before showing any aims. For a later checkpoint, collect another answer before revealing your plan.

Compare the response with the aim at that point. If readers wonder who rang the bell, the mystery may be working. If they missed that a bell rang, inspect the scene. Keep the comparison distinct from a [whole-series review](INTENT.md).

The full report is for authors. A numeric CLI cutoff hides open plans, later checkpoints and later deltas. It cannot redact spoilers inside free text. Keep all reports and briefs away from blind readers. Validation checks references and structure. Only a reader can tell you how the writing landed.

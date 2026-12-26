![Story Ledger — Who knows what, and when? A lighthouse beams across the water toward a ship.](docs/banner.svg)

# Story Ledger

**Keep a long-running story consistent across chapters, collaborators, and adaptations.** Story Ledger is an open JSON format with an offline reader and Python tools for tracking story facts, character knowledge, and audience reveals.

[Download the kit](https://github.com/manasoptmyzr/story-ledger/archive/refs/heads/main.zip) · [Writer’s guide](GUIDE.md) · [AI agent guide](AGENTS.md) · [Continuity tests](TESTING.md) · [Example story](examples/low-water.json) · [Format specification](SPEC.md) · [MIT license](LICENSE)

> Mara spots a familiar blue splice in the rigging. The *Kestrel* is afloat. Downstairs, her brother Sol signs the register declaring it lost.
>
> **If Sol tells someone the ship sank, is that a continuity error?**

It depends on who saw the ship. And if you’re adapting *Low Water*, it also depends on which version your audience has seen.

| At the end of the first installment | What’s established |
| --- | --- |
| Author | The ship is afloat. The bell rope was cut. |
| Mara | She recognizes the ship. She hasn’t told anyone. |
| Sol | He believes the wreck report. |
| [Comic reader](examples/exports/issue_1.audience.md) | Saw Mara recognize the ship before Sol signed. |
| [Video viewer](examples/exports/episode_1.audience.md) | Saw Mara on watch and Sol sign. The sighting comes in [episode two](examples/exports/episode_2.audience.md). |

## Try it in a minute

**Writing a novel with an agent?** [Start with the portable workflow](PROJECT.md) to build a handoff, retrieve original passages, verify the manuscript and generate a reading copy from plain files. Your agent supplies creative judgment.

1. [Download the ZIP](https://github.com/manasoptmyzr/story-ledger/archive/refs/heads/main.zip) and extract it.
2. Open **index.html** in your browser. The *Low Water* example is built in.
3. Compare the first comic and video releases. Look for what each audience knows at the end.

The reader works offline. No account, API key, build step, or model required.

## Start your own story

Copy [the blank template](template.json) or adapt [the two-chapter example](examples/low-water.json). Keep your manuscript in the editor you already use. After each chapter, record what changed.

| Put this in… | When you want to remember… |
| --- | --- |
| `facts` | What actually happened, including unresolved questions |
| `state` | What each character believes, suspects, or has misunderstood |
| `events` | Which scene first revealed something to a reader |
| `focus` | The few details the next writer needs at hand |
| `ideas` | Possibilities you haven’t committed to yet |

For a handoff to a co-writer or AI assistant, send the brief and selected passages that establish voice. The brief can contain author secrets even when you select a single character.

## Does the series still feel like the same story?

Describe your intended readers and the experience they come back for. [Direction reviews](INTENT.md) look across several chapters at a time, so a quiet chapter can stay quiet. Protect easily confused facts separately from recent scene notes.

```sh
python3 ledger.py direction examples/low-water.json
```

## What kind of story does the reader think this is?

[Plan a stretch of chapters](EFFECT.md), leave questions open and compare a fresh reading with the impression you intended at that point. Record which scenes changed the reader’s expectations.

```sh
python3 ledger.py effect examples/low-water.json
```

## Make a writing brief

Run from the extracted folder using Python 3.9+ and the standard library.

```sh
python3 ledger.py check examples/low-water.json
python3 ledger.py brief examples/low-water.json --through 1 --with-recall
```

The brief includes current beliefs, recent summaries, and active facts. With [scene recall](RECALL.md), it also points back to the evidence.

> **evidence**
>
> 1.1 [returning] Mara recognizes the splice. Sol cannot see it.
>
> 1.2 [register] Sol has a report, not a sighting.

The numbers locate the scenes. The event IDs stay the same when you move them. Use the same approach for a recurring prop, a promise someone broke, or a private gesture that changes meaning.

## Test continuity after a rewrite

Ask your writing agent to read [AGENTS.md](AGENTS.md) and run the [continuity checks](TESTING.md). Move a reveal too early, put a prop in the wrong hands, or change a scene’s viewpoint and an explicit test can flag the affected scene.

```sh
python3 storytest.py examples/low-water.json examples/low-water.checks.json --json
```

The example checks the ledger alone. Add numbered chapters and text assertions to check actual passages. The report shows how many scenes have prose coverage. An editor still needs to judge what characters imply or leave unsaid.

## Adapt the story

The optional [series profile](SERIES.md) tracks release order, page limits, timing, and reveals across comics, video, and shorts. Compare the [six-release example](examples/low-water.series.json) with its [exported drafts](examples/exports/).

```sh
python3 ledger.py find examples/low-water.json bell
python3 ledger.py audience examples/low-water.series.json episode_1
python3 series.py examples/low-water.series.json drafts
```

Use a fresh output folder for each export. The exporter produces SKEL drafts, production notes, and timed jobs for downstream tools. Inkroom and media renderers are separate. Review actual images, dialogue, and captions for missing beats or unintended spoilers. The checker can only verify what you record.

## Build on the format

[Specification](SPEC.md) · [JSON Schema](schema.json) · [Migration from 0.1](MIGRATION.md) · [Contributing](CONTRIBUTING.md)

Story Ledger **0.2** is a draft. Run `python3 -m unittest discover` to run the tests. The browser is a reader. Use the CLI to validate files.

For static hosting, serve the reader and public example assets together. Keep manuscripts, ledgers, and generated author notes outside the served directory. Git ignore rules don’t prevent a web server from serving local files.

The [MIT license](LICENSE) covers the kit and included examples. You retain the rights to your own stories.

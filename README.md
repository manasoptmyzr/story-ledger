# Story Ledger 0.2

An open, portable format for story continuity across prose, comics, video and short-form adaptations. Draft release · MIT.

**Open [index.html](index.html) in a browser** to explore *Low Water*. In the comic Mara recognizes the ship in issue one. The video waits until episode two. The two vertical shorts show the mystery without giving away the ship. Select a release to see which events a returning audience knows. Save the handoff as text. Local files stay in the tab.

[Scene recall](RECALL.md) · [Format](SPEC.md) · [Writing guide](GUIDE.md) · [Production](SERIES.md) · [Upgrade](MIGRATION.md) · [Schema](schema.json) · [Contribute](CONTRIBUTING.md)

## Start a project

Copy [template.json](template.json) or [the prose example](examples/low-water.json). Keep the manuscript in your editor. Use the ledger to record stable profiles, changing beliefs, author facts and the events the reader learns. Add production plans only when needed. [The full example](examples/low-water.series.json) contains six releases.

Run these commands from this folder with Python 3.9+ and the standard library. The browser is a reader, not a validator.

```sh
python3 ledger.py check examples/low-water.series.json
python3 ledger.py brief examples/low-water.series.json --through 1 --cast sol
python3 ledger.py find examples/low-water.series.json bell
python3 ledger.py recall examples/low-water.json evidence --through 1
python3 ledger.py audience examples/low-water.series.json episode_1
python3 series.py examples/low-water.series.json drafts
```

The checker reads the full ledger. A brief limits the output handed to a writer. The audience command lists only recorded disclosures for the chosen release. Use a new empty folder for every export. The [prebuilt examples](examples/exports/) include production drafts and audience notes. Run the exporter to generate the corresponding author notes locally.

## Deploy

Serve this directory directly or open index.html locally. The page embeds the example for offline use. Keep examples/exports alongside it for downloads. No build, keys, analytics or network services are required. Keep unpublished work outside the directory you serve. Git ignores generated author notes, but a static server may still serve them from disk.

The package contains original fictional examples and tooling. Inkroom and renderers are separate dependencies. Editorial classification, shot descriptions and spoiler annotations are human inputs. Check each release against the actual art, speech and captions before sharing.

## What changed from 0.1

Permanent event IDs replace numbered scene links in the shot library. Character identities now live in the core ledger. Profiles control release grouping, layout or timing and distribution rules. Audience replay follows actual disclosure order across each profile. See MIGRATION.md for the conversion assumptions.

The MIT licence applies to this package, including the example. Your own stories retain their rights.

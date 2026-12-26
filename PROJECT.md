# Continue a novel from portable sources

Keep the public kit and the author's folder separate. Python 3.9+ reads plain files locally. Bring your own agent or work by hand. No model, API key, database or installed dependency is required.

[New project? Start here](START.md) · [Complete sample project](examples/low-water/)

From the kit folder, replace BOOK with the path to the author's folder.

```sh
python3 project.py status BOOK
python3 project.py build BOOK
python3 project.py plan BOOK
python3 project.py packet BOOK
python3 project.py retrieve BOOK wood --through 3 --limit 3
python3 project.py search BOOK "one tree"
python3 project.py scene BOOK 3.2
python3 project.py verify BOOK
python3 project.py bundle BOOK
```

Start with build. Read build/Next.md and the last scene. At outline time read build/Effects.md and build/Direction.md when available. Open reference/Review.md and the latest numbered review. Ask what the viewpoint character wants, what they know, what others have told them and what the intended reader should still be unsure about. Read the underlying passages for each disputed detail. Choose a scene and explain the evidence for it. The agent handles interpretation, voice, reading tests, planning and authorship.

**Retrieval.** Search returns all whole-word or exact phrase hits. Retrieve ranks scenes using explicit event links, phrases and word overlap. It returns one excerpt per scene, plus separately labelled editorial notes for linked events. A linked scene may only supply its opening. Read the full scene before relying on a quotation. The cutoff limits source chapters. Editorial notes can contain later author knowledge. Use prose alone for a blind reading. No automatic synonym inference is promised. Try alternate terms and record useful connections under related. Avoid linking every possible noun.

## One chapter by hand

Start with project.json and one matching pair in chapters/001.md and records/001.json. These are example contents in that order.

```json
{
  "title":"The Yard", "premise":"A damaged boat must sail.", "style":"Close third person.",
  "cast":{"lin":"A boatbuilder."}, "leads":["lin"],
  "related":{"repair":["wood","oak","plank"]}
}
```

```md
## The repair

Lin fitted the oak plank.
```

```json
{
  "chapter_id":"opening", "summary":"Lin patches the hull.", "time":"Daybreak",
  "scenes":["Lin | Boatyard | Fit the plank"],
  "events":[{"repair":"Lin fits one plank. No launch yet."}],
  "state":{"lin":"Waiting to test the repair."}, "facts":{"hull":"One plank fitted."},
  "focus":["hull"], "review":"The boat has not been tested."
}
```

Separate prose scenes with a line containing `* * *`. Use one scene string and event map per scene in order. The first field is a cast ID or External. Keep IDs stable. Write draft files outside the numbered folders until ready for review. Add the next numbered pair and update affected references and checks together. Build again before treating the new version as current.

Optional reference files under reference/ are Bible.md, Style.md, Review.md, Review-NNN.md, Identities.json, Intent.json, Effects.json, Recall.json and Continuity.checks.json. Use exact Markdown headings including hashes for premise_heading and style_heading instead of inline text. rules_heading selects standing instructions. profiles maps cast IDs to headings in Bible.md. ideas_heading selects an optional bank of proposals with bold titles on separate lines followed by their descriptions, separated by blank lines. Titles containing “superseded” are skipped. These proposals are never events. Related terms map onto permanent event IDs and export as x-related.

**Verification.** Build derives a fresh ledger from source, checks structure and due intent reviews, and runs strict prose checks if supplied. Verify always requires [a suite](TESTING.md). Build writes build/story.json, build/Next.md, a prose-only build/Read.html and available planning reports. Treat outputs as disposable and private. After a failed build older files may remain. Bundle produces build/author-data.zip from the recognized sources above. It contains author secrets. Custom files, scripts, adaptations and drafts are excluded. Unpack beside a fresh kit and run build again.

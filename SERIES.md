# Production profile x-series 0.2

The optional extensions.x-series object contains version "0.2", a stable series id, visual style, profiles, props, shots and cuts. Use [the full example](examples/low-water.series.json) for field spellings. The schema specifies required fields. SKEL terminology below refers to OpenSkeleton 2.10.

## Profiles and releases

A profile key identifies an independent audience track. Each entry sets medium (comic, video or short), aspect (width:height), rating, distribution, direction and blocked_tags. Use max_pages for comics and max_ms for timed media. These budgets and blocked tags are enforced by the CLI. Aspect, rating and distribution are editorial instructions, not verification of external service policies. The example ratios and durations are creative choices.

Each cut has a unique id, profile key, positive season and episode numbers, title, ordered distinct shot IDs and an allow list of event IDs. Season and episode must be unique together within a profile. Use separate profile keys for different audiences even when their aspect and medium match. Cuts are processed in array order, not sorted by number. Optional standalone defaults to false. A standalone starts with an empty audience and does not update its track. Events from one track never flow to another.

Each shot has a stable id and one event as its source. Production fields include where, when, size, action, positive integer ms, cast and props ID arrays. Each cast ID needs an identity. Use a unique id and name for every prop. Optional looks maps visible cast IDs to identity look IDs for this shot. Optional motion, ambience, caption and dialogue carry staging. A single dialogue object requires text and character_ref in the shot’s cast. Use a separate shot for each additional line. Use alternate shots for alternate staging. Approved reference assets and look descriptions are guidance for downstream adapters.

## Disclosure algorithm

1. Start with the prior exit for this profile unless standalone. Keep an ordered set of known event IDs.
2. Before each shot, reject an intersection between its optional tags and blocked_tags. Require each optional requires ID to be known already, including from earlier shots in the same cut.
3. Apply the shot’s required reveals array in order. Every previously unknown reveal must be listed in the cut’s allow array. A permission by itself discloses nothing. A source event can remain hidden. Repeat revelations are harmless.
4. Record entry, newly disclosed IDs and exit. Check the page or runtime budget. Save exit only for a serial cut.

Tag sensitive visuals even when they disclose no event. A caption, a voice, an asset locator or even a descriptive filename can leak information. The checker enforces declarations and cannot discover omissions in them. The full ledger, draft metadata and scene descriptions are for creators. Share audience handoffs selectively.

## Production output

Run `python3 series.py examples/low-water.series.json drafts`. Relative to the earliest and latest anchored source chapters used, private.md shows the prior and ending author brief. These are whole-chapter bounds even for excerpts and flashbacks. audience.md follows only disclosure order. Keep private notes separate from audience handoffs.

**Comic.** One shot per panel, one to four stacked panels per page via panels_per_page (default three). Use dialogue for speech balloons. SKEL metadata.extensions.x-comic remains at Inkroom version 0.1. Artwork is initially absent. Copy the draft to the updated Inkroom kit, then run the following there with its dependencies installed.

```sh
python3 inkroom.py validate issue_1.skel.json
python3 inkroom.py build issue_1.skel.json issue_1.html --draft
python3 inkroom.py prompts issue_1.skel.json > art-jobs.jsonl
```

Edit lettering, layout and artwork in Inkroom. Apply look notes to the art brief when a tool ignores custom metadata. Re-exporting does not merge edited layouts.

**Video and short.** Each JSON Lines job carries the source, event, cast, selected looks, props, delivery profile, action, motion, dialogue when present, caption and ambience. Consecutive shots use integer start_ms inclusive and end_ms exclusive, beginning at zero. The accompanying SKEL stores duration in seconds and an x-video timeline in milliseconds. Captions are optional editorial text, not transcribed speech. Rendering, reframing, sound and subtitles require production tools.

**Identity and provenance.** metadata.series groups the source series and profile. A project UUID comes from the series and cut IDs. x-story-ledger carries the profile, current source addresses, stable event mappings, approved asset locators and per-shot looks. Each contiguous scene group has a common location and time. x-story-ledger and x-video are conventions of this package. The adapter checks the plan, not the full SKEL schema or rendered output.

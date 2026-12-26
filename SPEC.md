# Story Ledger 0.2 · draft specification

One UTF-8 JSON object, preferably named with the .ledger.json suffix. All object keys must be unique. Text means a nonempty JSON string. IDs match `^[a-z][a-z0-9_-]*$`. Core field names and types are defined by [schema.json](schema.json), JSON Schema 2020-12. The cross-reference and replay rules below are also required. Reject unknown versions. Preserve unfamiliar extension data on rewrite. Never execute locators or retrieve them implicitly.

## Standing material

| Field | Meaning |
|---|---|
| version | Exact string "0.2" |
| title, premise, style | Text. Shared title, enduring situation and prose guidance |
| cast | Map of character ID to stable text profile |
| identities | Map of cast ID to production identity, possibly empty |
| events | Map of stable event ID to a disclosure suitable for a reader who has reached that event |
| chapters | Ordered array. Empty for a new work |
| ideas | Optional array of proposals excluded from replay |
| extensions | Optional namespaced data. x-series is defined in [SERIES.md](SERIES.md). Optional x-recall links facts to scenes as described in [RECALL.md](RECALL.md). Optional [x-intent](INTENT.md) records readership and multi-chapter goals |

An identity requires name. Optional fields include identity_lock, default_wardrobe, voice.description, mannerisms, looks (look ID to complete description), and assets (kind, locator, status). Status is candidate, approved or retired. Locators are inert text. Only approved references enter production handoffs. The exporter neither embeds nor authorizes assets. Other identity fields are preserved in the source for interoperability. Keep future identities, secrets and private references out of standing text supplied to collaborators.

## Chapter and scene

A chapter has unique id, title, time, summary, scenes, state, facts and focus. Review text is optional. Time is a label, never the sorting key. Each scene has pov (cast ID or null), place and beat. It may include a source locator and ordered events array. Each event ID must be anchored in exactly one scene across the ledger. Repeat mentions do not require a fresh anchor. Keep the ID when a scene moves. If a retelling adds knowledge, create a new event for the discovery.

Anchor an event at the point the **novel reader learns it**, even if the incident happened earlier. The event text contains only what is revealed there. Keep unrevealed causes in author facts. A scene can anchor several events. Numbered addresses such as arrival/1 are derived navigation aids. Chapter, cast, fact, shot and event IDs have separate namespaces.

## Replay for writers

Start with empty facts and state. Apply chapters in array order through the requested endpoint. Each chapter updates whole text values in these maps. Unmentioned keys retain their last value and provenance. Empty maps change nothing. No deletion or null marker. Mark resolved questions explicitly. Each state key must exist in cast. Every distinct focus ID must exist in accumulated facts after the chapter. Replace the entire focus list each time.

Facts describe the author’s understanding, including uncertainty. State describes what one person knows, suspects or feels. A false report belongs in the listener’s state. Record that the report occurred in facts. The reference brief uses the premise, style, selected cast and last states, up to three recent summaries by default, time and focus facts. Standing material is visible even in an early brief.

## Replay for audiences

Novel readers accumulate scene event IDs in reading order. For adaptations, use the release profile algorithm in SERIES.md. An adaptation can delay, omit or reorder disclosures. Only use events explicitly revealed to that audience. Never fill gaps from the author ledger. A release’s title and each disclosure must themselves be reviewed for spoilers. These records describe what has been shown, not what every viewer understood.

## Editorial changes

Correct errors at the original entry and check later dependent entries. For a subsequent discovery, write a new update. Keep event IDs stable, never recycle one for a different incident, and split a disclosure if an adaptation should show only part of it. Use independent ledger copies when two adaptations contradict each other about actual events.

## Worked example

After arrival, Sol believes the Kestrel sank and the author knows the rope was cut. Neither the novel nor the first comic issue has shown the severed rope yet. After signal, Sol’s note changes, Mara’s note carries forward, and bell replaces the previous focus. Episode one of the video withholds returning even though it uses the same source chapter as issue one.

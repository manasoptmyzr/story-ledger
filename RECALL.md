# Scene recall · optional extension for 0.2

A writer can know what happened without knowing which character saw it. Use a short topic to put a few easy-to-confuse facts beside the scenes that changed them.

Use `python3 ledger.py brief examples/low-water.json --through 1 --with-recall` for a single handoff with the current facts and their scene references. This is an author view and may include secrets unknown to the selected cast.

Run these commands from the kit directory.

```sh
python3 ledger.py recall examples/low-water.json
python3 ledger.py recall examples/low-water.json evidence --through 1
python3 ledger.py recall examples/low-water.json conceal
```

The first follows the last chapter’s focus keys. The second asks for one topic as it stood after chapter one. The third locates an event by its permanent ID and prints its description. A location such as 1.2 means chapter 1, scene 2. The original prose stays in the manuscript.

## Writing a topic

Inside `extensions`, add a table like this one. The [example](examples/low-water.json) includes the surrounding file.

```json
{
  "x-recall": {
    "evidence": {
      "facts": ["ship", "bell"],
      "notes": {
        "returning": "Mara recognizes the splice. Sol cannot see it.",
        "register": "Sol has a report, not a sighting."
      }
    }
  }
}
```

Use an existing fact key as the stable ID for a changing detail. Each note is keyed by an existing event. Write only what is established at that event. Add a later note when the situation changes. Enter a character’s belief explicitly when it differs from the underlying fact. Give each topic a lowercase ID beginning with a letter, followed by letters, digits, underscores or hyphens. Prefer distinct names for topics, events and facts. An exact event ID takes precedence on the command line.

The CLI checks references on `check`. It uses the selected chapter prefix for both notes and current facts. This cannot prevent a human putting a future spoiler in an earlier note. Audience permissions for an adaptation are a separate concern.

Automatic recall follows one link from active facts, in topic order, and lists the names of visible topics that would exceed the 480-word content budget. Use neutral topic names and keep the most important topics first. Explicit topic lookup has no word cap. The automatic mode assumes a brief already shows the active facts. Old ledgers work without changes. This feature is available in the Python tools. No external database or change to the core format is required.

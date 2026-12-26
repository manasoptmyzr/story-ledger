# Continuity tests

A continuity test records a claim that should survive revision. For example, Sol should hear the bell while he still believes the ship was lost. If a rewrite gives him certainty first, the expected belief no longer matches.

For a project with prose, try `python3 project.py verify examples/low-water`. This checks three scenes against the actual manuscript. A [short exercise](START.md#catch-a-continuity-error) shows how to catch a broken fact.

For the ledger alone, run the bundled [Low Water checks](examples/low-water.checks.json) from the repository root.

```sh
python3 storytest.py examples/low-water.json examples/low-water.checks.json --json
```

For your own story, keep your checks file beside your ledger. To test manuscript text, place one UTF-8 Markdown file per chapter in a directory, starting at `001.md`. Separate scenes with a line containing `* * *`. The command reads the directory you specify and never follows source locators in the ledger.

```sh
python3 storytest.py book.ledger.json checks.json --chapters chapters --strict --json
```

## Write a check before editing

This small example uses the event IDs in *Low Water*. Each property is optional. Include at least one event or watched field.

```json
{
  "events": {
    "register": {
      "pov": "sol",
      "record": {"state.sol": "believes the Kestrel sank"},
      "set": {"sol.ship": "lost"}
    },
    "stroke": {
      "expect": {"sol.ship": "lost"},
      "set": {"sol.ship": "uncertain"}
    }
  },
  "watch": {"state.sol": ["register", "stroke"]},
  "final": {"sol.ship": "uncertain"}
}
```

| Rule | What fails |
| --- | --- |
| `pov` | The scene’s declared viewpoint differs. Use JSON null for an external view. |
| `text` | A required phrase is absent from this scene. Supply an array of strings. |
| `first` | A phrase is missing here or occurs in an earlier scene. Supply an array of strings. |
| `record` | The chapter’s own fact or character update lacks a required phrase. |
| `expect` | A test value differs just before the event, including if no value exists. |
| `set` | Assign test values after checking expectations. Use strings and stable names. |
| `watch` | A watched field gets a chapter update without one of its listed events in that chapter. |
| `final` | A test value differs after the last event. |

Tests follow chapter, scene and event array order. Test values are author-written labels, independent of the ledger’s prose. Use a text or record assertion alongside a transition so a rewrite has something concrete to break. Matching ignores case, whitespace runs and straight versus curly apostrophes. `first` compares scenes, not line order inside one scene. A changed phrase may be an intentional edit. A paraphrase can escape detection.

Example for an event with manuscript evidence, if your own scene contains these words:

```json
{"events":{"stroke":{"first":["the bell rang once"],"text":["Sol listened"]}}}
```

## Read the result

Exit 0 means the specified assertions passed. Exit 1 means mismatches. Exit 2 means the inputs could not be checked. JSON output includes counts and failures or an error. In strict mode every scene needs at least one text or first-use rule. Without manuscript files only declared metadata is checked. A new scene can pass metadata checks while contradicting an earlier line.

An [AI agent](AGENTS.md) or editor should still inspect motivation, implicit knowledge, physical plausibility and voice. Use a temporary copy with an intentional contradiction to verify the check you just added. Never put private examples or manuscript excerpts into a public test fixture.

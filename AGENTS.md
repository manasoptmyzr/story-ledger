# Working with Story Ledger

Use this as a handoff when an author asks you to continue or audit a story. In the examples below, substitute the author’s ledger, checks file and manuscript folder. The runnable example is examples/low-water. Its prose and records are fictional. Never copy sample decisions into a new story.

## First session

- Locate the author’s working folder. Keep it outside the kit and outside public repositories. Never publish private sources or generated notes. Follow the author’s request about whether to plan, draft or revise.
- **Existing project** · If project.json exists, run `python3 project.py status PATH` and build. Resume unfinished drafts. Never initialize over existing work.
- **New idea** · Use `python3 project.py init PATH "Title"` in a fresh private location. Read the generated AGENTS.md. Fill in only what the author has decided. Ask about the intended reader and what should remain open if these are unclear. Suggest a flexible stretch of chapters. Keep unapproved possibilities out of the records.
- **Existing manuscript** · Preserve the originals. Use a new folder as above and copy the prose in reading order. Reconcile the first chapter and its record before scaling up. Keep characters’ mistaken accounts separate from events and later corrections. Cite source scenes for ambiguities. Add a few high-value checks and verify. Flag import gaps explicitly.
- **Single ledger JSON** · Use ledger.py check and brief directly. A project folder is optional. Do not recreate missing prose from summaries.

For a project, follow [START.md](START.md) and [PROJECT.md](PROJECT.md). Show the author the reading copy, what remains uncertain and the next useful creative choice. Report actual coverage and any failures. A generated file may predate a failed build.

## Enter a story

If the author folder contains project.json, start with [the portable project workflow](PROJECT.md). Run project.py build on that folder, check the coverage, read the handoff and use retrieve followed by scene for disputed details. Separate private plans from scene evidence.

1. Read the author’s instructions and the latest brief. Run `python3 ledger.py brief examples/low-water.json --with-recall`. For earlier points use `--through N`. The output is private author knowledge. A cast filter does not hide author facts.
2. Read the final scene and the exact passages for any object, promise or disputed conversation you intend to reuse. Find a scene with `python3 ledger.py recall examples/low-water.json returning`.
3. Identify the viewpoint character’s immediate want. Separate what happened, what they witnessed, what someone claimed and what the audience knows. Mark an inference as uncertain. Keep unused ideas out of the event log.

## Test a draft

Run `python3 storytest.py examples/low-water.json examples/low-water.checks.json --json`. With numbered Markdown sources add `--chapters PATH --strict` once the project has text checks. See [TESTING.md](TESTING.md) for the input contract.

- Check the chapters, scenes and prose coverage counts. Zero failures with zero prose anchors says nothing about manuscript wording.
- Read each new scene against the previous exit and the referenced earlier passages. Track possessions, physical condition, time, travel and who could see or hear the action. Look for implied knowledge, paraphrased spoilers and changes in voice. The command cannot judge these.
- When evidence conflicts, give the author the two scene addresses and the smallest repair. Preserve deliberate lies, flashbacks and uncertainty. Fix the source of the error. Never remove a check just to turn a failure green.
- After an accepted change, add an event for a new disclosure. Update affected facts, complete character states, and the few focus keys needed next. Add an independent check before rerunning. Report any remaining risks and the difference between automated checks and editorial findings.

Keep private sources and reports outside the public kit. Never publish a real project as a demonstration without authorization.

## Review direction separately

At planning time run `python3 ledger.py direction examples/low-water.json` for a ledger with x-intent. See [INTENT.md](INTENT.md). Read the intended audience and goals, then compare the latest complete interval with earlier ones. Read relevant passages before writing a review. Record each goal, including deliberate absences. Ask whether a reader still gets the experience promised across the work. Do not convert a watch note into a demand on the next chapter. Do not alter the author's promise to fit a draft. Run with `--require-reviewed` after filing. Protect fragile knowledge distinctions independently of optional recall.

## Plan ahead

When x-reader-effect is present, run `python3 ledger.py effect examples/low-water.json` with the project ledger at outline time. Read the active stretch as a flexible proposal. Preserve open questions. Record significant changes after drafting. At a natural pause compare an independent prose-only reading to the intended impression for that stage. See [EFFECT.md](EFFECT.md). Keep future plans out of factual records and blind reading packets.

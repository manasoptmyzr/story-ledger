# Your first chapter

If you have a writing agent, [give it the starter prompt](README.md#start-with-an-ai-writing-agent). The steps below show what the agent does, or how to do it by hand.

Run commands from the kit folder using Python 3.9 or later. On Windows, replace `python3` with `py -3` if needed. You can keep your current editor.

## See the result first

```sh
python3 project.py build examples/low-water
python3 project.py retrieve examples/low-water rigging --limit 1
python3 project.py scene examples/low-water 1.1
```

Open `examples/low-water/build/Read.html`. Read both chapters, then open `Next.md` beside it. Compare what Sol heard with what Mara saw. The second command finds the blue splice using a related term. The third opens the actual scene.

### Catch a continuity error

In a disposable copy of the example, change “The Kestrel was afloat” to “The Kestrel had sunk” in `chapters/001.md`. Run `python3 project.py build` followed by the copy’s folder path. The failure names scene 1.1 and event `returning`. Restore the original line and rebuild. This works because [a test](examples/low-water/reference/Continuity.checks.json) explicitly protects that passage. A reader or editor must still catch subtler changes of meaning.

## Start your story

```sh
python3 project.py init ../my-story "My Story"
```

Use an unused folder name. If you already have a Story Ledger project with project.json, skip init and run status on that folder. Keep unpublished files outside the public kit.

1. **Describe your story.** Edit `../my-story/project.json`. Replace the undecided premise and style. Add a cast entry such as `"lin": "A boatbuilder"` inside the empty cast braces. [Example](examples/low-water/project.json).
2. **Write or import.** Open `drafts/001.md` inside your story. Keep a heading beginning with `## ` and write below it. For an existing book, copy in the first chapter without altering the original. Use a separate line containing `* * *` between scenes.
3. **Keep a short record.** Fill in `drafts/001.json`. Give each scene a matching event map. A character can be mistaken. Record that belief separately from the fact. [Minimal chapter and record](PROJECT.md#one-chapter-by-hand) · [Two-scene example](examples/low-water/records/001.json).
4. **Accept the chapter.** Move `drafts/001.md` to `chapters/001.md` and `drafts/001.json` to `records/001.json`. Keep the numbers paired. Run the commands below.

```sh
python3 project.py build ../my-story
python3 project.py draft ../my-story "The next morning"
```

The first command produces a reading copy and a brief under `../my-story/build/`. The second creates the next draft pair. Repeat from step 2. When importing a manuscript, work in reading order. Never let a later revelation slip into an earlier character’s knowledge.

## Come back later

Run `python3 project.py status ../my-story`. Give your agent the working folder, the kit, and a simple request such as “Prepare the next chapter. Check the last scene and tell me which earlier passages matter.” Keep the whole working folder backed up privately. The optional bundle command leaves out drafts.

| If you see… | Try this |
| --- | --- |
| Cannot open project.py | Open a terminal in the extracted kit folder. |
| No project.json | Pass the folder containing project.json. A single ledger file uses [ledger.py](SPEC.md). |
| Pair chapters with records | Check for a missing matching number. Keep unfinished pairs in drafts. |
| No prose checks configured | The structure was checked. Add [specific checks](TESTING.md) when you have facts to protect. |
| A direction review is due | Read the chapters together and [record the review](INTENT.md). Run build again. |
| An old reading copy after an error | Fix the source error and rerun build. Only trust outputs from a successful build. |

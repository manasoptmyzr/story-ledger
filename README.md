![Story Ledger — Who knows what, and when?](docs/banner.svg)

# Story Ledger

Keep a long story consistent across writing sessions. Story Ledger gives you and your writing agent a short brief for the next chapter, links back to the scenes that matter, and a way to check what each character knows.

> Mara sees the *Kestrel* afloat. Downstairs, Sol signs the register declaring it lost.
>
> If Sol tells someone the ship sank, has the writer made a mistake?

[Read the scene](examples/low-water/chapters/001.md) · [See what each sibling knows](examples/low-water/records/001.json)

## Start with an AI writing agent

Copy this into an agent that can read and write local files and run Python. Add a story idea or tell it where your existing manuscript lives.

```text
Use https://github.com/manasoptmyzr/story-ledger to help me write.
Read the kit’s AGENTS.md. Keep my story in a separate private folder.
Handle the files and checks for me. Start from what I give you and ask
only what you need. Show me what’s established, what’s uncertain, and
a possible direction for the next few chapters before writing new prose.
```

Already have the kit? Point the agent to the extracted folder instead of the URL. For an existing book, give it a copy of your manuscript. Keep your originals. The kit runs locally. Your agent’s own data settings still apply.

**What you’ll get** · A readable manuscript, a private handoff for the next session and a record of decisions you can inspect. Your agent does the reading and writing. You decide what becomes part of the story.

## Try it yourself

[Download the ZIP](https://github.com/manasoptmyzr/story-ledger/archive/refs/heads/main.zip) and extract it.

**Just looking around?** Open `index.html` in a browser. Choose Novel, Comic or Video to see when each audience learns the ship is afloat. This offline viewer needs no setup.

**Want to run the full example?** From the extracted folder, run this with Python 3.9 or newer. No packages or API key needed.

```sh
python3 project.py build examples/low-water
```

You should see **2 chapters, 3 scenes, 21 checks and zero failures**. In `examples/low-water/build/`, open **Read.html** to read the story and **Next.md** to see the writer’s handoff. Try [changing one line](START.md#catch-a-continuity-error) to see a check fail.

**Ready for your own book?** Choose a new folder outside the kit.

```sh
python3 project.py init ../my-story "My Story"
```

Open `../my-story/AGENTS.md` or follow the [first chapter walkthrough](START.md). Run `python3 project.py status ../my-story` whenever you come back.

## Go further

| I want to… | Open |
| --- | --- |
| Bring in a manuscript or finish my first chapter | [Getting started](START.md) |
| Continue a project in another session | [Writer’s guide](GUIDE.md) · [Agent instructions](AGENTS.md) |
| Find a passage or check who knew what | [Scene recall](RECALL.md) · [Continuity checks](TESTING.md) |
| Keep the tone over a long run without rushing a reveal | [Whole-story direction](INTENT.md) · [Planning several chapters](EFFECT.md) |
| Adapt a story into comics, video or shorts | [Series guide](SERIES.md) · [Sample exports](examples/exports/) |
| Build a tool or work directly in JSON | [Project files](PROJECT.md) · [Specification](SPEC.md) · [Schema](schema.json) · [Blank ledger](template.json) |

Story Ledger 0.2 is an open draft. [MIT license](LICENSE) for the kit and examples. Your stories remain yours. [Contribute](CONTRIBUTING.md) · [Migrate from 0.1](MIGRATION.md)

Keep author files outside any public repository or web server. The browser is a viewer. Use the Python tools to validate your files.

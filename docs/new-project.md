# Start here

This folder holds your story. Keep it separate from the public Story Ledger kit. The writing agent should read the kit’s AGENTS.md and PROJECT.md. Never publish the author's work without permission.

## Your first session

Tell the agent what you already have. A premise, a scene or several finished chapters will work. Ask it to handle the files. Begin with the intended reader, the experience they should have, and anything that should remain uncertain. Record only decisions the author has made. Leave other possibilities open.

## For the writing agent

1. Fill in project.json with the title, premise, style and cast. Use stable lowercase IDs for characters. Look at the kit’s examples/low-water folder for complete examples. Keep ideas out of established events.
2. Start in drafts/001.md and drafts/001.json. For an existing manuscript, copy the prose into the draft without rewriting it. Keep the Markdown chapter heading. Separate scenes with a line containing three spaced asterisks.
3. Complete the record. Give each scene a viewpoint ID or external, a place and a beat, with a matching event map. Distinguish facts, character beliefs and reader knowledge. Preserve unresolved questions. See the kit’s PROJECT.md.
4. When the chapter is accepted, move the Markdown into chapters/ and the matching JSON into records/. Keep the same numbers. Run the kit’s project.py build on this folder. Read build/Next.md and open build/Read.html. Keep the originals and a private backup, including unaccepted drafts.
5. Use project.py status to see what comes next. Prepare another draft with project.py draft. Before continuing, read the previous ending and retrieve the passages needed to support the next scene. Add checks and a stretch plan as the story grows.

The author-data bundle excludes drafts. This folder is the working copy.

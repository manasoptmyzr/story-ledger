# Contributing

Open a discussion or send a patch with a small fictional example, the problem it illustrates and the expected handoff. Include reading order, character knowledge and the chapter at which the answer changes. Keep unpublished work and personal details out of examples.

Propose additions first under extensions. A change to core meaning needs a new version, a migration note and updated schema, example and reader behaviour. Editorial corrections can keep the same version. Aim for one file a writer can edit by hand.

The static page embeds the sample for offline use. When changing the example, update that embedded copy too. Keep rendering local and use text nodes for imported material.

Run `python3 -m unittest discover` from the kit root. Tests live under tests/. Keep the source example under examples/low-water in sync with examples/low-water.json. Generated build folders stay local.

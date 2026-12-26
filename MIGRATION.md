# From 0.1 to 0.2

Keep the old ledger. Run the converter on a copy using Python 3.9 or newer.

```sh
python3 migrate.py old.json upgraded.json
python3 ledger.py check upgraded.json
```

The converter creates a new file and refuses to overwrite one. It targets the published 0.1 core and stock comic/video profile. Custom fields inside the reserved x-series object may need manual translation. Other extensions are carried through.

1. Each old scene becomes one provisional event named from its chapter ID and original position. Keep that ID when reordering. Edit the beat text for audience use, remove spoilers, split discoveries and update shots before distribution.
2. Series characters become identities. Numbered source locators become event IDs. Chapter bounds are now derived from shots. Check cuts that formerly included whole chapters without shots.
3. The converter assumes that each shot reveals its source event and permits those events. This deliberately broad starting assumption needs manual review. Set reveals to an empty array where appropriate. Assign prerequisites, blocks, approved references and budgets.
4. Initial profiles use internal distribution and an unrated label. Choose audience tracks and release order explicitly. Older project IDs should be preserved by keeping the series ID and cut ID unchanged.
5. Compare the first and last audience handoff of each track before use. The unchanged 0.1 reader does not read 0.2 files.

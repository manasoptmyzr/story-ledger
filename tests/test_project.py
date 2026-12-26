import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import project


class Portable(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("reference", "chapters", "records"):
            (self.root/name).mkdir()
        blocks = (Path(__file__).resolve().parents[1].joinpath("PROJECT.md").read_text()).split("```")
        for path, pos in zip(("project.json","chapters/001.md","records/001.json"), (3,5,7)):
            (self.root/path).write_text(blocks[pos].split("\n",1)[1], encoding="utf8")
        self.doc, self.prose = project.compile_project(self.root)

    def test_terms(self):
        hit = project.retrieve(self.doc, self.prose, "wood")[0]
        self.assertIn("1.1 [related via repair]", hit)
        self.assertIn("oak plank", hit)
        self.assertIn("Editorial note", hit)
        self.assertFalse(project.retrieve(self.doc, self.prose, "wood", 0))
        self.assertFalse(list(project.search(["soak and cloak"], "oak")))
        self.assertEqual(len(list(project.search(self.prose, "OAK"))), 1)

    def test_clean_bundle(self):
        (self.root/"private.py").write_text("unused")
        target = project.bundle(self.root)
        with ZipFile(target) as z:
            self.assertEqual(set(z.namelist()), {"project.json","chapters/001.md","records/001.json"})
            z.extractall(self.root/"copy")
        self.assertEqual(project.compile_project(self.root/"copy"), (self.doc,self.prose))

    def test_reader(self):
        out = project.build(self.root,self.doc,self.prose)
        page = (out/"Read.html").read_text(encoding="utf8")
        self.assertNotIn("No launch yet", page)
        self.assertIn("oak plank", page)
        self.assertIn("&lt;script&gt;", project.reader(self.doc, ["## A\n<script>"]))

    def test_unknown_link(self):
        self.doc["extensions"]["x-related"]["absent"] = ["plank"]
        with self.assertRaisesRegex(ValueError, "x-related"):
            project.ledger.check(self.doc)

    def test_gap(self):
        (self.root/"chapters/001.md").rename(self.root/"chapters/002.md")
        with self.assertRaisesRegex(ValueError, "gaps"):
            project.compile_project(self.root)

    def test_empty_scene(self):
        (self.root/"chapters/001.md").write_text("## Empty\n\n* * *\n\nText")
        with self.assertRaisesRegex(ValueError, "Check"):
            project.compile_project(self.root)

    def test_profile(self):
        p = self.root/"project.json"
        config = json.loads(p.read_text())
        config["profiles"] = {"lin":"### Lin"}
        p.write_text(json.dumps(config))
        (self.root/"reference/Bible.md").write_text("### Lin\nBoatbuilder\n### Other\nSecret")
        self.assertEqual(project.compile_project(self.root)[0]["cast"]["lin"], "Boatbuilder")

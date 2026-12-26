import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import project


KIT = Path(__file__).resolve().parents[1]


class Startup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "My First Story"

    def cli(self, command, *args, success=True):
        result = subprocess.run([sys.executable, "-B", str(KIT/"project.py"), command,
                                 str(self.folder), *args], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        return result.stdout + result.stderr

    def test_first_session(self):
        self.cli("init", "The Yard")
        self.assertIn("0 chapters", self.cli("status"))
        self.cli("build")
        self.assertIn("No accepted chapters", (self.folder/"build/Next.md").read_text(encoding="utf8"))
        self.assertIn("No accepted chapters", self.cli("bundle", success=False))
        self.assertIn("already exists", self.cli("init", success=False))
        self.assertIn("Resume", self.cli("draft", success=False))
        sample = KIT/"examples/low-water"
        config = json.loads((sample/"project.json").read_text(encoding="utf8"))
        config.pop("related")
        (self.folder/"project.json").write_text(json.dumps(config))
        for name in ("chapters/001.md","records/001.json"):
            shutil.copyfile(sample/name, self.folder/name)
        self.cli("build")
        self.assertIn("The Kestrel was afloat", (self.folder/"build/Read.html").read_text(encoding="utf8"))
        self.cli("draft", "My second chapter")
        self.assertIn("My second chapter", (self.folder/"drafts/002.md").read_text())
        self.assertIn("Resume drafts/002", self.cli("status"))
        self.assertIn("No prose checks", self.cli("status"))

    def test_demo_and_failure(self):
        shutil.copytree(KIT/"examples/low-water", self.folder, ignore=shutil.ignore_patterns("build"))
        self.assertIn("21 checks", self.cli("build"))
        self.assertIn("1.1 [related via returning]", self.cli("retrieve", "rigging"))
        self.assertIn("Proposed stretch 3", self.cli("status"))
        source = self.folder/"chapters/001.md"
        source.write_text(source.read_text(encoding="utf8").replace("was afloat","had sunk"),encoding="utf8")
        self.assertIn("1.1 [returning]", self.cli("build", success=False))

    def test_help_for_wrong_folder(self):
        self.assertIn("project.py init", self.cli("build", success=False))

    def test_example_stays_in_sync(self):
        doc, _ = project.compile_project(KIT/"examples/low-water")
        ledger = project.load(KIT/"examples/low-water.json")
        for key in ("cast", "events", "ideas", "identities"):
            self.assertEqual(doc[key], ledger[key])
        for key, value in ledger["extensions"].items():
            self.assertEqual(doc["extensions"][key], value)
        self.assertEqual(len(doc["chapters"]), len(ledger["chapters"]))
        for actual, expected in zip(doc["chapters"], ledger["chapters"]):
            for key in ("id","title","facts","state","focus","time","summary"):
                self.assertEqual(actual[key], expected[key])

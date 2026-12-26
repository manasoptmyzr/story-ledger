import json
from pathlib import Path
import unittest

import effect
import ledger


class Effect(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(Path(__file__).resolve().parents[1].joinpath("examples").joinpath("low-water.json").read_text())
        self.data = self.doc["extensions"]["x-reader-effect"]

    def test_optional(self):
        del self.doc["extensions"]["x-reader-effect"]
        ledger.check(self.doc)

    def test_prefix(self):
        ledger.check(self.doc)
        first = effect.report(self.doc, 1)
        self.assertIn("Recognition becomes", first)
        self.assertNotIn("supernatural", first)
        self.assertNotIn("severed", first)
        self.assertNotIn("Proposed", effect.report(self.doc, 2))
        self.assertIn("Proposed", effect.report(self.doc))
        self.assertNotIn("supernatural", ledger.brief(self.doc, self.doc["chapters"], None, 2))

    def test_future_evidence(self):
        self.data["deltas"]["arrival"]["events"] = ["stroke"]
        with self.assertRaisesRegex(ValueError, "evidence"):
            ledger.check(self.doc)

    def test_no_reading_in_forecast(self):
        self.data["stretches"][1]["reading"] = {}
        with self.assertRaisesRegex(ValueError, "cannot claim"):
            ledger.check(self.doc)

    def test_order(self):
        self.data["stretches"][0]["after"] = "signal"
        with self.assertRaisesRegex(ValueError, "stretch end"):
            ledger.check(self.doc)

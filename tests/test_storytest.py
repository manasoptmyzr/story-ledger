from pathlib import Path
import unittest
import storytest as st


class Continuity(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1] / "examples"
        self.doc = st.load(root / "low-water.json")
        self.rules = st.load(root / "low-water.checks.json")
        self.prose = ["a blue splice\n\n* * *\n\nsigned report", "the rope was cut"]

    def issues(self, **kwargs):
        return st.run(self.doc, self.rules, self.prose, **kwargs)["failures"]

    def test_sample(self):
        self.assertFalse(self.issues())

    def test_early_disclosure(self):
        self.rules["events"]["stroke"]["first"] = ["rope was cut"]
        self.assertFalse(self.issues())
        self.prose[0] += " The rope was CUT."
        self.assertIn("already appears in scene 1.2", self.issues()[0])

    def test_knowledge(self):
        self.rules["events"]["register"]["set"]["sol.ship"] = "certain"
        self.assertIn("expected lost", self.issues()[0])

    def test_handoff(self):
        self.rules["events"]["severed"]["set"]["rope"] = "boat"
        self.assertIn("expected floor", self.issues()[0])

    def test_unexplained_change(self):
        self.rules["watch"]["state.sol"] = ["register"]
        self.assertIn("without a listed event", self.issues()[0])

    def test_viewpoint(self):
        self.doc["chapters"][0]["scenes"][1]["pov"] = "mara"
        self.assertIn("viewpoint sol", self.issues()[0])

    def test_coverage(self):
        self.assertEqual(len(self.issues(strict=True)), 3)
        self.rules["events"]["returning"]["text"] = ["blue splice"]
        self.rules["events"]["register"]["text"] = ["signed report"]
        self.rules["events"]["stroke"]["text"] = ["the rope"]
        self.assertFalse(self.issues(strict=True))
        self.prose[0] = "lost scene"
        self.assertIn("scene count", self.issues()[0])

    def test_bad_rule(self):
        self.rules["events"]["unanchored"] = {"text":["lost"]}
        with self.assertRaisesRegex(ValueError, "Unknown events"):
            self.issues()

    def test_no_prose(self):
        self.rules["events"]["stroke"]["first"] = ["the rope"]
        with self.assertRaisesRegex(ValueError, "needs --chapters"):
            st.run(self.doc, self.rules)


if __name__ == "__main__":
    unittest.main()

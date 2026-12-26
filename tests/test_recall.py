import copy
import json
from pathlib import Path
import unittest

import ledger
import recall


class RecallTest(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(Path(__file__).resolve().parents[1].joinpath('examples').joinpath('low-water.json').read_text())
        self.cards = self.doc['extensions']['x-recall']

    def view(self, through, **kw):
        chapters = self.doc['chapters'][:through]
        return recall.render(self.cards, recall.locations(chapters),
                             ledger.replay(chapters)[1], chapters[-1]['focus'], **kw)

    def test_cutoff(self):
        early = self.view(1)
        self.assertIn('1.1 [returning]', early)
        self.assertNotIn('conceal', early)
        self.assertNotIn('hides the rope', early)
        self.assertIn('conceal', self.view(2))

    def test_explicit(self):
        first = self.doc['chapters'][:1]
        result = recall.render(self.cards,recall.locations(first),ledger.replay(first)[1],['evidence'],explicit=True)
        self.assertIn('before dusk',result)
        self.assertNotIn('both ends',result)

    def test_invalid(self):
        for key, bad in [('facts',['unknown']),('notes',{'ghost':'No scene'})]:
            doc = copy.deepcopy(self.doc)
            doc['extensions']['x-recall']['evidence'][key] = bad
            with self.assertRaises(ValueError):
                ledger.check(doc)

    def test_writer_brief(self):
        early = self.doc["chapters"][:1]
        default = ledger.brief(self.doc, early, ["sol"], 1)
        self.assertNotIn("Related scenes", default)
        result = ledger.brief(self.doc, early, ["sol"], 1, with_recall=True)
        self.assertTrue(result.startswith(default))
        self.assertIn("1.1 [returning]", result)
        self.assertNotIn("conceal", result)
        self.assertNotIn("Related scenes", ledger.brief(self.doc, [], None, 1, True))

    def test_no_extension(self):
        del self.doc["extensions"]["x-recall"]
        chapters = self.doc["chapters"]
        self.assertEqual(ledger.brief(self.doc, chapters, None, 1),
                         ledger.brief(self.doc, chapters, None, 1, True))

    def test_over_budget(self):
        del self.doc['extensions']['x-recall']
        ledger.check(self.doc)
        result = self.view(1,budget=1)
        self.assertIn("evidence", result)
        self.assertIn("ledger.py recall", result)
        self.assertNotIn("splice", result)


if __name__ == '__main__':
    unittest.main()

import copy
import json
from pathlib import Path
import unittest

import ledger
import recall


class RecallTest(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(Path(__file__).with_name('examples').joinpath('low-water.json').read_text())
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

    def test_optional(self):
        del self.doc['extensions']['x-recall']
        ledger.check(self.doc)
        self.assertEqual(self.view(1,budget=1),'')


if __name__ == '__main__':
    unittest.main()

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import intent
import ledger


class Direction(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.doc = json.loads((self.root/'examples/low-water.json').read_text())
        self.data = self.doc['extensions']['x-intent']
        self.ch = self.doc['chapters']

    def test_old_document(self):
        del self.doc['extensions']['x-intent']
        ledger.check(self.doc)
        self.assertNotIn("Across the whole work", ledger.brief(self.doc, self.ch, None, 2))

    def test_no_scene_quota(self):
        ledger.check(self.doc)
        self.assertFalse(intent.due(self.data, self.ch[:1]))
        self.assertFalse(intent.due(self.data, self.ch))
        brief = ledger.brief(self.doc, self.ch, None, 1)
        self.assertIn(self.data['promise'],brief)
        self.assertNotIn(self.data['reviews']['signal']['kinship']['note'], brief)

    def test_offstage(self):
        self.ch[-1]['focus'] = []
        self.doc['extensions'].pop('x-recall')
        brief = ledger.brief(self.doc, self.ch, None, 1)
        self.assertIn('ship — The Kestrel is afloat', brief)
        self.assertNotIn('ship —', ledger.brief(self.doc, [], None, 1))

    def test_no_future_review(self):
        early = intent.review(self.doc,self.ch[:1])
        self.assertNotIn('conceal',early)
        self.assertNotIn('Sol hiding',early)

    def test_missing_goal(self):
        del self.data['reviews']['signal']['doubt']
        with self.assertRaisesRegex(ValueError, 'every goal'):
            ledger.check(self.doc)

    def test_old_evidence(self):
        for key in ('later','last'):
            self.ch.append(dict(id=key, title=key, summary='quiet', time='later',
                scenes=[dict(pov=None, place='ship',beat='sunrise')],facts={},state={},focus=[]))
        self.data['reviews']['last']=copy.deepcopy(self.data['reviews']['signal'])
        with self.assertRaisesRegex(ValueError,'interval'):
            ledger.check(self.doc)

    def test_gap_preserved(self):
        self.data['reviews'].clear()
        self.ch.append(dict(id='later',title='Later',time='Morning',summary='Quiet.',
            scenes=[dict(pov=None,place='Town',beat='Sunrise')],state={},facts={},focus=[]))
        self.assertEqual(intent.due(self.data,self.ch), ['signal'])
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'example.json'
            p.write_text(json.dumps(self.doc))
            run=subprocess.run([sys.executable,'-B',str(self.root/'ledger.py'),'direction',str(p),'--require-reviewed'],capture_output=True,text=True)
            self.assertEqual(run.returncode,2)
            self.assertIn('review missing',run.stderr)

    def test_no_scoring(self):
        row = self.data['reviews']['signal']['doubt']
        row.update(reading='watch',events=[],note='Read again at outline time.')
        ledger.check(self.doc)
        self.assertIn('watch',intent.review(self.doc,self.ch))

    def test_bad_fact(self):
        self.data['protect'].append('missing')
        with self.assertRaisesRegex(ValueError,'protected fact'):
            ledger.check(self.doc)


if __name__ == '__main__':
    unittest.main()

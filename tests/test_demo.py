import json
import unittest
from pathlib import Path
from scripts.demo import status, summarize

class DemoTests(unittest.TestCase):
    def test_abstains(self):
        self.assertEqual(status({"text":"示例", "answer":None, "evidence":None,"semantic_ok":False}), "abstain")

    def test_missing_quote_cannot_score(self):
        self.assertEqual(status({"text":"没有数字","answer":"2","evidence":"2","semantic_ok":True}), "unsupported")

    def test_present_but_irrelevant_quote_cannot_score(self):
        self.assertEqual(status({"text":"温度 2 度","answer":"2 件","evidence":"温度 2 度","semantic_ok":False}), "unsupported")

    def test_pairs(self):
        p = Path(__file__).resolve().parents[1] / "examples" / "synthetic.json"
        r = summarize(json.loads(p.read_text(encoding="utf-8")))
        self.assertEqual(r["documents"], 3)
        self.assertEqual(r["paired"], {"direct_only":0, "targeted_only":1, "tied":2})

    def test_rejects_missing_arm(self):
        with self.assertRaises(ValueError):
            summarize({"kind":"synthetic-scripted","cases":[{"id":"X","arms":{}}]})

    def test_rejects_duplicate_documents(self):
        with self.assertRaises(ValueError):
            summarize({"kind":"synthetic-scripted","cases":[{"id":"X"},{"id":"X"}]})


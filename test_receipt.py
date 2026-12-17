import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from receipt import evaluate

ROOT = Path(__file__).resolve().parent


class TestReceipt(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((ROOT / "example.json").read_text())

    def test_demo(self):
        p = subprocess.run([sys.executable, "receipt.py", "example.json"],
                           cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(json.loads(p.stdout)["issues"], [
            {"day": 2, "kind": "carry_forward_mismatch"}, {"kind": "profit_mismatch"}])

    def test_clean(self):
        self.doc["rows"][1].update(opening=5, sold=4)
        self.doc["reported_profit_cents"] = 800
        self.assertEqual(evaluate(self.doc)["status"], "PASS")

    def test_overdraw(self):
        self.doc["rows"][0]["sold"] = 99
        self.assertIn({"day": 1, "kind": "overdrawn_stock"}, evaluate(self.doc)["issues"])

    def test_closing(self):
        self.doc["rows"][0]["closing"] = 13
        self.assertIn({"day": 1, "kind": "closing_mismatch"}, evaluate(self.doc)["issues"])

    def test_negative_profit(self):
        self.doc["rows"][0]["expense_cents"] = 9999
        self.assertEqual(evaluate(self.doc)["ledger_profit_cents"], -8799)

    def test_strict_numbers(self):
        for val in (True, 1.0, -1, "3", None):
            with self.subTest(val=val):
                data = copy.deepcopy(self.doc)
                data["rows"][0]["opening"] = val
                with self.assertRaises(ValueError):
                    evaluate(data)

    def test_gap(self):
        self.doc["rows"][1]["day"] = 8
        with self.assertRaises(ValueError):
            evaluate(self.doc)

    def test_invalid_cli(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "bad.json"
            for data in ('{"rows":[],"rows":[]}', '[' * 1500 + ']' * 1500, ''):
                path.write_text(data)
                p = subprocess.run([sys.executable, "receipt.py", str(path)],
                                   cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(p.returncode, 2)
                self.assertNotIn("Traceback", p.stderr)

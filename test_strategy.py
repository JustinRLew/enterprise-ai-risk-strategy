import json
import unittest
from pathlib import Path
from strategy import decide, evaluate


class Review(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("case.json").read_text())
        self.pilot = self.case["pilots"][1]
        self.metrics = self.pilot["observed"]

    def plan(self, budget=200000, rate=100):
        return decide(self.case, budget, rate)

    def issues(self):
        return evaluate(self.pilot, 100, 60)["issues"]

    def test_base(self):
        plan = self.plan()
        self.assertEqual((plan["spend"], plan["net"]), (200000, 88000))
        self.assertEqual(plan["ids"], ["evidence", "policy"])

    def test_tight_budget(self):
        self.assertEqual(self.plan(80000)["ids"], ["policy"])
        self.assertEqual(self.plan(120000)["ids"], ["evidence"])

    def test_downside(self):
        self.assertEqual(self.plan(rate=75)["net"], 6000)
        self.assertEqual(self.plan(rate=50)["ids"], [])

    def test_risk_veto(self):
        self.assertNotIn("disputes", self.plan(300000)["ids"])

    def test_independent_gates(self):
        self.assertEqual(self.plan()["scores"]["evidence"]["issues"], ["Accuracy below 98%"])
        self.assertEqual(self.issues(), [])

    def test_thresholds(self):
        self.metrics.update(correct=196, adoption=70, spend=80000)
        self.assertEqual(self.issues(), [])

    def test_each_hold(self):
        for name, value in dict(correct=195, adoption=69, spend=80001, incidents=1,
                                independent=False, reviewed=199).items():
            with self.subTest(name=name):
                old = self.metrics[name]
                self.metrics[name] = value
                self.assertTrue(self.issues())
                self.metrics[name] = old

    def test_bad_sample(self):
        self.metrics["correct"] = 201
        with self.assertRaises(ValueError):
            self.issues()

    def test_missing_evidence(self):
        self.pilot["observed"] = None
        self.assertTrue(self.issues())

    def test_all_scenarios(self):
        for budget in self.case["budgets"]:
            for rate in self.case["realization"]:
                plan = self.plan(budget, rate)
                self.assertLessEqual(plan["spend"], budget)
                self.assertLessEqual(len(plan["ids"]), 2)
                self.assertGreaterEqual(plan["net"], 0)

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
sys.path.insert(0, str(ROOT / "datasets"))
import analyse  # noqa: E402
from generate import build  # noqa: E402
from stats import mcnemar, rates, verified_accuracy, wilson  # noqa: E402


class Oversight(unittest.TestCase):
    def test_identity_matches_counts(self):
        before, after = [True, True, True, False, False], [True, False, True, True, False]
        g = rates(before, after)
        self.assertAlmostEqual(verified_accuracy(g["p"], g["r"], g["f"]), sum(after) / len(after))

    def test_intervals_and_paired_test(self):
        lo, hi = wilson(0, 72)
        self.assertEqual(lo, 0)
        self.assertLess(hi, 0.06)
        self.assertEqual(mcnemar([True, False], [True, False]), 1.0)

    def test_saved_dataset_is_the_frozen_one(self):
        saved = json.loads((ROOT / "datasets" / "heldout.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, build(2, 12, "heldout"))

    def test_escalation_never_adds_a_decision(self):
        row = {"strict": "ELIGIBLE", "code": "UNDETERMINED", "review": "ELIGIBLE"}
        for name in ("B5 escalate if code disagrees", "B5b check approvals only", "B5c escalate on any disagreement"):
            self.assertEqual(analyse.METHODS[name][0](row), "UNDETERMINED")


if __name__ == "__main__":
    unittest.main()

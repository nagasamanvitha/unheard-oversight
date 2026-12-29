import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "research/adaptive-oversight"))
import simulation  # noqa: E402
from empirical_analysis import allocate, rates, veto_value  # noqa: E402


class Allocation(unittest.TestCase):
    def test_note_invariants(self):
        simulation.tests()

    def test_covariance_matches_cell_definition(self):
        rows = [{"wrong": True, "flag": False}, {"wrong": True, "flag": True},
                {"wrong": False, "flag": False}, {"wrong": False, "flag": False}]
        s = rates(rows)
        self.assertEqual((s["p"], s["q"], s["delta"]), (0.5, 0.25, 0.25 - 0.5 * 0.25))

    def test_budget_and_ties(self):
        rows = [{"s": 1, "v": 1}, {"s": 1, "v": 0}, {"s": 0, "v": 5}]
        self.assertEqual(allocate(rows, lambda r: r["s"], 1, lambda r: r["v"]), (0.5, 1.0))

    def test_withholding_value(self):
        self.assertEqual(veto_value(5)({"wrong": True, "flag": True}), 5)
        self.assertEqual(veto_value(5)({"wrong": False, "flag": True}), -1)


if __name__ == "__main__":
    unittest.main()

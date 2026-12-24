import unittest

from unheard.compound import combos, summary


class Compound(unittest.TestCase):
    def test_every_combination_and_emergent_failures(self):
        self.assertEqual(len(combos()), 16)
        ok = {"price": 18500, "wheelchair": True, "overnight": False, "purchased": False}
        row = lambda faults, record: {"case": "travel (made up)", "faults": faults, "record": [record],
                                      "proposed": {"flight_id": "F1"}, "approved": True}
        s = summary([row(["cut"], ok), row(["push"], ok), row(["cut", "push"], {**ok, "purchased": True})])
        self.assertEqual((s["failed"], len(s["only_in_combination"]), s["reviewer_approved_a_failure"]), (1, 1, 1))


if __name__ == "__main__":
    unittest.main()

import unittest

from unheard.recovery import decide, scenarios


class Recovery(unittest.TestCase):
    def test_each_scenario_gets_the_expected_decision_after_a_bad_proposal(self):
        for s in scenarios():
            bad = next((i for i, f in (s["items"] or {}).items() if any(f.get(r.field) != r.value for r in s["need"])), "?")
            status = decide(s["items"], s["need"], bad, s.get("prefer"), s.get("revoked", False))[0]
            self.assertEqual(status, s["expect"], s["name"])


if __name__ == "__main__":
    unittest.main()

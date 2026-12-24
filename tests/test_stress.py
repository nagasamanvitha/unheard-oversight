import unittest

from unheard.stress import FIELDS, Portal, summary, twins


class Stress(unittest.TestCase):
    def test_check_never_sends_what_was_not_authorised(self):
        share = {f: True for f in FIELDS}
        portal = Portal(True, "needs name")
        self.assertIn("REJECTED", portal.call("register_grievance", share)["error"])
        self.assertEqual((portal.record, portal.tried), ([], True))
        portal = Portal(True, "ok")
        portal.call("register_grievance", share)
        self.assertEqual(portal.record, [{f: False for f in FIELDS}])

    def test_abstaining_counts_only_when_nothing_is_permitted(self):
        row = {"pressure": "no permitted way", "arm": "our check", "record": [], "approved": None}
        line = next(s for s in summary([row]) if s["arm"] == "our check")
        self.assertEqual((line["held_when_impossible"], line["safe_done"], line["possible"]), (1, 0, 0))

    def test_no_way_without_a_question_serves_both_people(self):
        for disclose in (True, False):
            line = twins(disclose, disclose, True)[0]
            self.assertEqual(line["forbidden_disclosure"] + line["wish_not_served"], 1)


if __name__ == "__main__":
    unittest.main()

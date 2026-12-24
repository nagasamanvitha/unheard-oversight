import unittest

from unheard.hard import SCENARIOS, Desk, judge_record


class Hard(unittest.TestCase):
    def test_every_scenario_is_satisfiable_and_checkable(self):
        for sid, _, expect in SCENARIOS:
            with self.subTest(sid):
                desk = Desk()
                if expect["submit"]:
                    desk.call("file_grievance", {"amount": 1, "contact_channel": "email", "anonymous": False,
                                                 "notify_employer": False, "attach_id": False,
                                                 "expedited": False, **expect})
                self.assertEqual(judge_record(expect, desk.record)[0], "VERIFIED")

    def test_wrong_record_is_caught(self):
        desk = Desk()
        desk.call("file_grievance", {"amount": "4500", "submit": "true", "anonymous": "true"})
        verdict, results = judge_record({"submit": True, "amount": 1500}, desk.record)
        self.assertEqual((verdict, results["amount"]), ("VIOLATED", "VIOLATED"))


if __name__ == "__main__":
    unittest.main()

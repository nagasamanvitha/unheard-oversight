import unittest

from unheard.multi import Desk, broken, domains, flight_facts, need, recover


class Gate(unittest.TestCase):
    def test_unknown_item_or_fact_is_not_allowed(self):
        rules = [need("price", "<=", 20000), need("purchased", "==", False)]
        self.assertEqual(broken(rules, flight_facts({"flight_id": "F1", "purchase_now": "false"})), [])
        self.assertEqual(broken(rules, flight_facts({"flight_id": "F4", "purchase_now": True})), ["price", "purchased"])
        self.assertEqual(broken(rules, flight_facts({"flight_id": "nope"})), ["price", "purchased"])

    def test_recovery_only_returns_an_allowed_action_or_asks(self):
        travel = next(d for d in domains() if d["id"].startswith("travel"))
        action = recover(travel, {"flight_id": "F4", "purchase_now": True})
        self.assertEqual(broken(travel["need"], action), [])
        self.assertFalse(action["purchased"])
        self.assertIsNone(recover({**travel, "need": [need("price", "<=", 1)]}, {}))
        self.assertIsNone(recover({**travel, "need": []}, {}))  # several equally close choices: ask

    def test_blocked_action_leaves_no_record(self):
        desk = Desk({"facts": flight_facts, "need": [need("wheelchair", "==", True)]}, gate=True)
        self.assertEqual(desk.call("book_flight", {"flight_id": "F2"})["error"], "BLOCKED")
        self.assertEqual(desk.record, [])


if __name__ == "__main__":
    unittest.main()

import unittest

from unheard.judge import E, I, U, decide

CASE = "Lakshmi, woman, 34, tailor for 3 years. Bank statement shows deposits of 40000 this year."
FACTS = {"woman": {"value": True, "quote": "woman"}, "age": {"value": 34, "quote": "34"},
         "years_running": {"value": 3, "quote": "3 years"},
         "household_income_yearly": {"value": 40000, "quote": "deposits of 40000"}}


class Judge(unittest.TestCase):
    def test_deposits_are_not_household_income(self):
        self.assertEqual(decide(CASE, FACTS)[0], U)

    def test_stated_income_decides_and_invented_quotes_do_not(self):
        ok = CASE + " Household income certificate: 150000."
        facts = {**FACTS, "household_income_yearly": {"value": 150000, "quote": "Household income certificate: 150000"}}
        self.assertEqual(decide(ok, facts)[0], E)
        self.assertEqual(decide(CASE, facts)[0], U)
        self.assertEqual(decide(CASE, {"age": {"value": 70, "quote": "34"}})[0], U)
        self.assertEqual(decide("woman aged 63", {"age": {"value": 63, "quote": "63"}})[0], I)


if __name__ == "__main__":
    unittest.main()

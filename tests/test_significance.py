import unittest

from analysis.significance import gain_interval, holm, mcnemar, power


class Significance(unittest.TestCase):
    def test_mcnemar(self):
        self.assertEqual(mcnemar(0, 0), 1.0)
        self.assertAlmostEqual(mcnemar(0, 7), 2 / 2 ** 7)

    def test_holm(self):
        for got, want in zip(holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06]):
            self.assertAlmostEqual(got, want)

    def test_interval_contains_zero_without_discordant_cases(self):
        low, high = gain_interval(0, 0, 72)
        self.assertTrue(low < 0 < high)

    def test_power_grows_with_cases(self):
        self.assertLess(power(60, .15, .05), power(200, .15, .05))


if __name__ == "__main__":
    unittest.main()

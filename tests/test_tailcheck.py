import unittest

import numpy as np

from unheard.tailcheck import echo_error, pieces


class Tail(unittest.TestCase):
    def test_echo(self):
        full = "నాకు జీతం రాలేదు నా పేరు చెప్పకండి"
        self.assertLess(echo_error(full, "నా పేరు చెప్పకండి"), 0.2)
        self.assertGreater(echo_error("నాకు జీతం రాలేదు", "నా పేరు చెప్పకండి"), 0.6)

    def test_pieces_keep_every_sample(self):
        x = np.random.default_rng(0).standard_normal(16000 * 20)
        parts = pieces(x, 16000)
        self.assertTrue(np.array_equal(np.concatenate(parts), x))
        self.assertLessEqual(max(map(len, parts)), 16000 * 6)


if __name__ == "__main__":
    unittest.main()

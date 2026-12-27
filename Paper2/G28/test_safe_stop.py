"""Deterministic synthetic unit tests. Uses no data from the project."""
import unittest
from unittest.mock import patch

import numpy as np

if __package__:
    from .safe_stop import _terminal_bound, early_stop, repeats_for, safe_stop
else:
    from safe_stop import _terminal_bound, early_stop, repeats_for, safe_stop


class SafeStopTests(unittest.TestCase):
    def test_rank_bound_enumerating_all_left_out_users(self):
        rng = np.random.default_rng(164)
        for n in [8, 9, 18, 19, 20, 39]:
            for sigma in [0., .5]:
                q = (n + 1) // (20 if sigma else 10)
                for _ in range(12):
                    hit = rng.random((n + 1, 6)) < .65
                    scores = rng.integers(-4, 5, hit.shape)
                    failures = 0
                    for i in range(n + 1):
                        a = np.roll(hit, -(i+1), axis=0)
                        s = np.roll(scores, -(i+1), axis=0)
                        t, fallback, threshold = early_stop(a, s, sigma, n=n)
                        crossing = next((j+1 for j, r in enumerate(s[-1]) if r < threshold), None)
                        self.assertEqual(fallback[0], crossing is None)
                        self.assertEqual(t[0], crossing or 6)
                        failures += int(crossing is not None and not hit[i, t[0]-1])
                    self.assertLessEqual(failures, q)

    def test_strict_ties_and_noiseless_completion(self):
        hit = np.zeros((20, 6), dtype=bool)
        s = np.ones_like(hit, dtype=float)
        out = safe_stop(hit, s, np.zeros((20, 256)), 0., 4, batch=4)
        self.assertTrue(out.fallback[0])
        self.assertFalse(out.miss[0])
        self.assertEqual((out.reads[0], out.rounds[0]), (256, 7))
        self.assertEqual(out.bound, .1)

    def test_risk_budget(self):
        for sigma, m in [(.5, 7), (1., 26)]:
            self.assertEqual(repeats_for(sigma), m)
            self.assertGreater(_terminal_bound(m-1, sigma, 256), .05)
            self.assertLessEqual(_terminal_bound(m, sigma, 256), .05)

    def test_actual_terminal_failure_is_counted(self):
        # A very unlikely fresh error, prescribed so the terminal choice fails.
        hits = np.zeros((20, 2), dtype=bool)
        truth = np.tile([0., -1.1], (20, 1))
        with patch("numpy.random.default_rng") as rng:
            rng.return_value.normal.return_value = np.array([[0., 1.2]])
            out = safe_stop(hits, np.ones_like(truth), truth, .5, 42)
        self.assertTrue(out.fallback[0] and out.miss[0])
        self.assertEqual(out.reads[0], 2 + 2*out.repeats)
        self.assertEqual(out.rounds[0], 3)
        self.assertLessEqual(out.bound, .1)

    def test_matched_randomness_and_true_endpoint(self):
        hits = np.zeros((1019, 2), dtype=bool)
        scores = np.ones(hits.shape)
        truth = np.tile([0., -1.01], (1019, 1))
        all_users = safe_stop(hits, scores, truth, 1., 819)
        scores[19::2, 0] = 0.
        part = safe_stop(hits, scores, truth, 1., 819)
        self.assertTrue(part.fallback[1::2].all())
        self.assertFalse(part.fallback[::2].any())
        np.testing.assert_array_equal(all_users.miss[1::2], part.miss[1::2])
        self.assertTrue(all_users.miss[1::2].any())
        truth[:, 1] = -1.
        tied = safe_stop(hits, scores, truth, 1., 819)
        self.assertFalse(tied.miss[1::2].any())

    def test_nonmonotone_and_no_leakage(self):
        hit = np.tile([True, False, True], (20, 1))
        s = np.tile([4., -1., 3.], (20, 1))
        s[-1] = [2., -1., -2.]
        t, fb, threshold = early_stop(hit, s, .5)
        self.assertEqual(threshold, -1.)
        self.assertEqual(t[0], 3)
        self.assertFalse(fb[0])
        hit[-1] = ~hit[-1]
        t2, fb2, threshold2 = early_stop(hit, s, .5)
        self.assertEqual((t2[0], fb2[0], threshold2), (t[0], fb[0], threshold))

    def test_reject_invalid_inputs(self):
        a = np.ones((20, 2), bool)
        with self.assertRaises(ValueError):
            early_stop(a, np.full(a.shape, np.nan), .5)
        with self.assertRaises(ValueError):
            safe_stop(a, a, a, .5, 1, batch=2)
        with self.assertRaises(ValueError):
            repeats_for(-1.)


if __name__ == "__main__":
    unittest.main()

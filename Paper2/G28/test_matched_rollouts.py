"""Synthetic counterfactual tests for frozen G28 policies. No cities touched."""
import json
import unittest
import numpy as np

from matched_rollouts import H, bc, evaluate, inputs, torch


class PairedObservationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Same positions, same context and no initial observations. Give each
        # user one different very strong beam to expose anticipatory access.
        cls.cx = np.arange(25)
        cls.q = np.arange(25, 25 + 256)
        n = len(cls.cx) + len(cls.q)
        truth = np.full((n, 256), -9., np.float32)
        truth[cls.cx, 120] = 0.
        truth[cls.q, np.arange(256)] = 0.
        cls.t = dict(dB=truth, P=10**(truth/10), pk=np.full(n, 10., np.float32),
                     vis=np.zeros(n), r=np.full(n, 42.), ul=np.zeros(n))
        cls.v = 10 + truth[cls.q]
        cls.net = evaluate.nets("v1")
        cls.setting = json.loads((H / "tuned_count.json").read_text())

    def trajectories(self, t, v, batch):
        with torch.inference_mode():
            a, p, full = evaluate.play(self.net, t, [(self.cx, self.q)], T=4,
                                       batch=batch, observations=v[None])
            b, _, features, full2 = bc.run(self.setting, t, self.cx, self.q,
                                            T=4, batch=batch, observations=v)
        np.testing.assert_array_equal(full[0], full2)
        return a[0], b, p[0], features

    def test_precommit_and_masking(self):
        for batch in (1, 4):
            neural, count, scores, tree = self.trajectories(self.t, self.v, batch)
            for ok in (neural, count):
                self.assertEqual(ok.shape, (256, 4 // batch))
                # Only users whose assigned beam is in this precommitted set can hit.
                self.assertEqual(ok[:, 0].sum(), batch)
            # Counterfactually change truths with the same visible observations.
            # Policy outputs must remain identical, despite changed evaluation labels.
            other = {k: v.copy() for k, v in self.t.items()}
            for key in ("P", "dB"):
                other[key][self.q] = np.roll(other[key][self.q], 1, axis=-1)
            _, _, scores2, tree2 = self.trajectories(other, self.v, batch)
            np.testing.assert_array_equal(scores, scores2)
            np.testing.assert_array_equal(tree, tree2)

    def test_input_limits(self):
        with self.assertRaises(ValueError):
            inputs("non-development", 0, .5)
        with self.assertRaises(ValueError):
            evaluate.play(self.net, self.t, [(self.cx, self.q)], noise=.5, observations=self.v[None])
        with self.assertRaises(ValueError):
            bc.run(self.setting, self.t, self.cx, self.q, noise=.5, observations=self.v)


if __name__ == "__main__":
    unittest.main()

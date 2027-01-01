"""Standalone synthetic checks for the post-hoc mixture and legacy edge cases."""
import unittest
from replay import historical_score
from safe_stop import mixture
import numpy as np


class AuditTests(unittest.TestCase):
    def test_old_zero_rank_completes_scan(self):
        ok=np.ones((9,4),bool)
        miss,reads,threshold=historical_score.stop(ok,np.ones_like(ok,float),n=8)
        self.assertFalse(miss[0])
        self.assertEqual(reads[0],256)
        self.assertEqual(threshold,-np.inf)

    def test_rank_coin_bound_and_cost(self):
        for sigma,m in ((.5,14),(1.,52)):
            ok=np.zeros((20,18),bool)
            truth=np.zeros((20,256))
            scores=np.ones((20,18))
            scores[0,:]=0
            scores[-1,:]=.5
            branches=mixture(ok,scores,truth,sigma,123,batch=4)
            (p,strict),(q,loose)=branches
            self.assertAlmostEqual(p+q,1.)
            self.assertAlmostEqual(p*strict.bound+q*loose.bound,.1)
            self.assertGreater(loose.bound,.1)
            self.assertEqual(strict.reads[0],72+256*m)
            self.assertEqual(strict.rounds[0],19)
            self.assertEqual(loose.reads[0],4)
            self.assertTrue(loose.miss[0])

    def test_legacy_terminal_misses_recorded(self):
        ok=np.zeros((20,4),bool)
        miss,reads,_=historical_score.stop(ok,np.ones_like(ok,float),full=np.zeros(20,bool))
        self.assertTrue(miss[0])
        self.assertEqual(reads[0],256)

    def test_coin_law_all_leave_one_out(self):
        rng=np.random.default_rng(916)
        for _ in range(40):
            ok=rng.random((20,5))<.5
            scores=rng.integers(-4,4,(20,5))
            risk=0
            for i in range(20):
                states=mixture(np.roll(ok,i,axis=0),np.roll(scores,i,axis=0),
                               np.zeros((20,256)),.5,5)
                risk+=sum(p*int(o.miss[0] and not o.fallback[0]) for p,o in states)
            self.assertLessEqual(risk/20,.1-states[0][0]*.05+1e-12)

if __name__=='__main__': unittest.main()

"""The GP may only see beams it has read: replacing unread readings and all true powers must change nothing but the success marks."""
import sys
import numpy as np
import g35
sys.path[1:1] = [str(g35.P2 / d) for d in ("G30", "G28", "G29", "G31")]
import run as g30
import pub, fit, pickle
prior = fit.world(256)[0]
h, m = pickle.load(open("gp256.pkl", "rb"))
t, cx, q, db, V = g30.inputs(0, 0, 1.)
Z, ep, x = prior(t, cx[0], q[0])
seen = []
W = V[0].copy()
class Spy(np.ndarray):
    def __getitem__(self, k):
        if isinstance(k, tuple) and len(k) == 2 and isinstance(k[1], np.ndarray):
            seen.append(np.array(k[1]))
        return np.asarray(self)[k]
ok, F = pub.gp(h, Z, ep, W.view(Spy), db[0] >= -1, 1., 72, 4, x)
mask = np.zeros(W.shape, bool)
for b in seen:
    mask[np.arange(len(W)), b] = True
U = np.where(mask, W, 99.)
ok2, F2 = pub.gp(h, Z, ep, U, np.zeros_like(ok, shape=W.shape), 1., 72, 4, x)
assert len(seen) == 72 and (mask.sum(1) == 72).all() and np.array_equal(F, F2)
t2 = dict(t, dB=t["dB"].copy(), pk=t["pk"].copy())
t2["dB"][q[0]], t2["pk"][q[0]] = 0, 0
Z2, ep2, x2 = prior(t2, cx[0], q[0])
assert np.array_equal(Z, Z2) and np.array_equal(ep, ep2)
print("no leak: 72 beams read per user, unread beams and the users' true powers do not matter; new users only:", not set(cx[0]) & set(q[0]))

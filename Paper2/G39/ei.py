"""PROTOCOL.md. ../G35/pub.py gp() with expected improvement as the pick rule. h["kap"] is the margin in dB."""
import sys
from pathlib import Path

import numpy as np
from scipy.special import ndtr

H = Path(__file__).resolve().parent
P2 = H.parent
sys.path[1:1] = [str(P2 / "G35")]
import pub  # noqa: E402

G0 = dict(pub.G0, kap=.3)


def logei(mu, var, read, xi):
    """Log expected improvement over the best mean among the beams read (before the first reading: over the best prior mean)."""
    inc = np.where(read, mu, -np.inf).max(1)
    inc = np.where(np.isfinite(inc), inc, mu.max(1))
    sd = np.sqrt(var).astype(float)
    z = (mu - inc[:, None] - xi) / sd
    far = np.minimum(z, -6.)
    near = np.maximum(z, -6.)
    a = np.log(np.exp(-near ** 2 / 2) / np.sqrt(2 * np.pi) + near * ndtr(near))
    b = -far ** 2 / 2 - .5 * np.log(2 * np.pi) - np.log(far ** 2 + 3)
    return np.log(sd) + np.where(z > -6, a, b)


def draw(g):
    return dict(pub.draw(g), kap=float(np.exp(g.uniform(np.log(.01), np.log(4)))))


_src = (P2 / "G35/pub.py").read_text()
_old = 'm0 + h["kap"] * np.sqrt(var)'
assert _src.count(_old) == 1
_ns = {"__name__": "gp_ei", "logei": logei}
exec(compile(_src.replace(_old, 'logei(m0, var, read, h["kap"])'), "gp_ei", "exec"), _ns)
gp = _ns["gp"]


if __name__ == "__main__":  # test: closed form against drawing, tail continuous, and the search finds a clear peak
    g = np.random.default_rng(0)
    mu, var, rd = g.normal(0, 3, (4, 9)), g.uniform(1, 9, (4, 9)), g.random((4, 9)) < .4
    rd[0] = False
    inc = np.array([mu[u][rd[u]].max() if rd[u].any() else mu[u].max() for u in range(4)])
    mc = np.maximum(mu + np.sqrt(var) * g.standard_normal((400000, 4, 9)) - inc[:, None] - .5, 0).mean(0)
    e = np.exp(logei(mu, var, rd, .5))
    assert np.abs(e - mc).max() < .02, np.abs(e - mc).max()
    o, r2 = np.ones((1, 2)), np.array([[True, False]])
    a = [logei(np.array([[0., m]]), o, r2, 0.)[0, 1] for m in (-5.999, -6.001, -7., -40.)]
    assert abs(a[0] - a[1]) < .03 and a[1] > a[2] > a[3] > -1e4, a
    K, n = 64, 50
    pk = g.integers(5, 59, n)
    D = -((np.arange(K)[None] - pk[:, None]) / 2.) ** 2
    ok, F = gp(G0, np.ones((n, K)), np.full(n, 20.), np.maximum(D + 20, 0).astype(np.float32), D >= -1, 0., 48, 4)
    assert ok[:, -1].mean() > .9 and F.shape == (n, 12, 8), ok.mean(0)
    print("ok", ok.mean(0).round(2))

"""SIMULATED. Can the search see a reading it has not taken? Junk in every beam not read in the first 12 steps must change nothing up to then."""
import sys

import numpy as np
import torch

import run
import net

G, out = run.nets([sys.argv[1]]), []
for ci in range(5):
    t, cx, q, db, V = run.inputs(ci, 0, 1.)
    seen = []
    old = net.Search.forward
    net.Search.forward = lambda self, b: (seen.append(b["obs"].cpu().numpy() > 0), old(self, b))[1]
    ok, p = run.play(G, t, cx[:1], q[:1, :60], db[:1, :60], V[:1, :60], 1., 1, T=12)
    net.Search.forward = old
    W = np.where(seen[12], V[:1, :60], np.random.default_rng(ci).uniform(0, 60, V[:1, :60].shape)).astype(np.float32)
    ok2, p2 = run.play(G, t, cx[:1], q[:1, :60], np.random.default_rng(9).uniform(-40, 0, db[:1, :60].shape), W, 1., 1, T=12)
    out.append(abs(p - p2).max())
print("largest change of the miss chance, five cities:", max(out), "| beams read:", int(seen[12].sum(-1).min()), int(seen[12].sum(-1).max()))

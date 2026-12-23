"""SIMULATED. New York at 28 and 3.5 GHz: same users, same towers, same 64-element array in wavelengths. Do the beams agree?"""
from pathlib import Path

import numpy as np

O = Path(__file__).resolve().parents[2] / "Sim/out/deepmimo"
for i in range(3):
    a, b = (np.load(O / f"city_0_newyork_{f}/g1_bs{i}_beams.npz") for f in ("28", "3p5"))
    assert np.allclose(a["xy"], b["xy"], atol=1e-2)
    P, Q, l = a["power"].astype(float), b["power"].astype(float), a["los"] == 1
    k = P.max(1) > np.median(P.max(1)) * 10 ** -2.5
    r = np.arange(len(P))
    t = Q.argmax(1)
    good = P[r, t] >= P.max(1) * 10 ** -.1
    near = np.abs(t - P.argmax(1)) <= 4
    c = 10 * np.log10(Q.max(1) / P.max(1))
    for n, s in (("LoS", k & l), ("NLoS", k & ~l)):
        print(f"tower {i} {n:4s} users {s.sum():5d}: the 3.5 GHz best beam is within 1 dB at 28 GHz {good[s].mean():.3f}, within 2 degrees {near[s].mean():.3f}; power gap {np.median(c[s]):.1f} dB (10-90%: {np.percentile(c[s], 10):.1f} to {np.percentile(c[s], 90):.1f})")

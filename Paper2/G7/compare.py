"""SIMULATED. Measures and pass marks of PROTOCOL.md. python3 compare.py <A|B> [_test]"""
import sys
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "G0"))
import headroom as hr  # noqa: E402

BEAM = np.sin(np.deg2rad(np.linspace(-60, 60, 256)))
MARK = {"A": (.95, .80, .90, .50), "B": (.90, .75, .85, .40), "C": (.90, .75, .85, .40)}  # C is B2 in the protocol


def db(x):
    return 10 * np.log10(np.maximum(x, 1e-30))


def tower(f):
    z = np.load(f)
    D, P, S, l, m, xy = (z[k] for k in ("D", "P", "S", "los", "dlos", "xy"))
    pk = [db(x.max(1)) for x in (D, P)]
    on = [k > np.median(k[k > -290]) - 25 for k in pk]
    r = np.arange(len(D))
    hit = lambda s, j: D[j, s.argmax(1)] >= D[j].max(1) * 10 ** -.1  # noqa: E731
    both = on[0] & on[1]
    L, N = np.flatnonzero(both & m), np.flatnonzero(both & ~m)
    q = xy.astype(float)
    ul = q[:, 1] / np.hypot(np.hypot(q[:, 0], q[:, 1]), z["tx"][2] - 2)
    point = -np.abs(BEAM[None] - ul[:, None])
    c = np.random.default_rng(0)
    pool = np.flatnonzero(on[0])
    look = []
    for _ in range(20):  # 25 local sweeps, as in G4
        s = c.permutation(pool)[:25]
        n = np.setdiff1d(N, s)
        look.append(hit(hr.lookup(q[s], D[s].astype(float), q[n]), n).mean() if len(n) else np.nan)
    out = ~z["inside"]
    g = pk[1][both] - pk[0][both]
    v = [(l == m).mean(), (on[0] == on[1]).mean(), hit(P[L], L).mean(), hit(P[N], N).mean()]
    extra = dict(outside_reach=(on[0] == on[1])[out].mean(), reach_D=on[0].mean(), reach_S=on[1].mean(), n_vis=len(L), n_blk=len(N), blk_point=hit(point[N], N).mean(), blk_lookup=np.mean(look),
                 blk_noscatter=hit(S[N], N).mean(), blk_2deg=(np.abs(P[N].argmax(1) - D[N].argmax(1)) <= 4).mean(), gap_med=np.median(g), gap_sd=(np.percentile(g, 84) - np.percentile(g, 16)) / 2)
    return v, extra


if __name__ == "__main__":
    part, tag = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
    R, T = [], [f"Part {part}{tag}. SIMULATED against SIMULATED"]
    for f in sorted((H.parents[1] / "Sim/out/g7").glob(f"{part}[0-2]{tag}.npz")):
        v, e = tower(f)
        R.append(v + [e["blk_point"], e["blk_lookup"]])
        T.append(f"{f.stem}: LoS {v[0]:.3f}  reach {v[1]:.3f}  visible {v[2]:.3f}  blocked {v[3]:.3f} | " + " ".join(f"{k} {x:.2f}" if isinstance(x, float) else f"{k} {x}" for k, x in e.items()))
    m = np.mean(R, 0)
    ok = [a >= b for a, b in zip(m, MARK[part])]
    ok[3] = ok[3] and m[3] > max(m[4:])
    T.append("mean: " + "  ".join(f"{n} {a:.3f} (mark {b}) {'pass' if o else 'FAIL'}" for n, a, b, o in zip(("LoS", "reach", "visible", "blocked"), m, MARK[part], ok)) + f"; Point {m[4]:.3f}, Lookup {m[5]:.3f}")
    print("\n".join(T))
    if not tag:
        (H / f"part{part}.txt").write_text("\n".join(T) + "\n")

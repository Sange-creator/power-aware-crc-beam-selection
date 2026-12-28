"""PROTOCOL.md. python3 g45.py sets | train <variant> <seed> [steps] | play <variant> | score. Training is ../G33, testing and scoring ../G38, both unchanged."""
import sys, time
from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent; P2 = H.parent
sys.path[1:1] = [str(P2 / "G38"), str(P2 / "G33")]
ALL = ("c3", "c8", "c23", "c23one")  # none of them has Tempe, the city of the measured sites
SHOWN = [v for v in ALL if len(list(H.glob(f"trace_64_{v}_C2.npz")))]


def towers(v, seed):
    """Nested by seed: the 3 cities are among the 8."""
    import data64 as D
    N = [n for n in D.names(False) if n[:-2] != "g9_tempe"]; C = sorted({n[:-2] for n in N}); g = np.random.default_rng([45, seed])
    if v == "c23one":
        return [str(g.choice([n for n in N if n[:-2] == c])) for c in C]
    keep = set(g.permutation(C)[:int(v[1:])])
    return [n for n in N if n[:-2] in keep]


def variants():
    import variants as V
    V.CK = V.CK.parent / "g45"
    V.EDIT.update({v: () for v in ALL}); V.OF[64] = tuple(SHOWN)
    return V


def compare(g38):
    """Marks of PROTOCOL.md: every variant against c23, and c23 against the stored network with Tempe."""
    import g37  # on the path since score64
    X, L, S = np.load(H / "table64.npz"), [], {}
    for v in X.files:
        z = np.load(P2 / "G37/trace_net4_sim.npz" if v == "full" else H / f"trace_64_{v}_sim.npz"); n = len(z.files) // 2
        S[v] = np.array([np.mean([g37.D.stop(z[f"ok{i}"][r], z[f"p{i}"][r], .05, 4)[1].mean() for i in range(n)]) for r in range(3)])
    ix = np.random.default_rng(0).integers(0, 6, (4000, 6))
    for v, o in (("c3", "c23"), ("c8", "c23"), ("c23one", "c23"), ("c8", "c23one"), ("c23", "full")):
        a, b = X[o][:, :, 0, 1], X[v][:, :, 0, 1]; m = b.mean(1), a.mean(1)
        d, ci = m[0].mean() / m[1].mean() - 1, np.percentile(m[0][ix].mean(1) / m[1][ix].mean(1) - 1, [2.5, 97.5])
        w = b.mean(0).min() > a.mean(0).max(); y = b.mean(0).max() < a.mean(0).min()
        L.append(f"{v} against {o}: MEASURED {d:+.1%} [{ci[0]:+.1%}, {ci[1]:+.1%}] readings, more at {(m[0] > m[1]).sum()} of 6; every run worse {w}, better {y} -> {'MORE CITIES MATTER / WORSE' if d >= .1 and w else 'BETTER' if d <= -.1 and y else 'no clear effect'}"
                 f" | SIMULATED {S[v].mean() / S[o].mean() - 1:+.1%}, every run worse {S[v].min() > S[o].max()} | site C alone {b[5].mean():.2f} against {a[5].mean():.2f}")
    (H / "marks.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    w, t0 = sys.argv[1], time.time()
    if w == "sets":
        import data64 as D
        print(len(D.names(False)), "towers,", len({n[:-2] for n in D.names(False)}), "cities")
        for v in ALL:
            for s in range(3):
                T = towers(v, s); assert not {n[:-2] for n in T} & {*D.DEVC, "g9_tempe"}
                print(v, s, len(T), "towers", "" if v[:3] == "c23" else sorted({n[:-2] for n in T}))
    if w == "train":
        v, s, n = sys.argv[2], int(sys.argv[3]), int((sys.argv + [14000])[4])
        V = variants()
        import train64 as t
        T = towers(v, s); t.D.names = lambda dev: T
        t.CK, t.Search = V.CK / v, V.network(64, v)[0]
        t.CK.mkdir(parents=True, exist_ok=True)
        t.main(s, n)
    if w in ("play", "score"):
        variants()
        import g38
        g38.H = H
        if w == "play":
            g38.play64(sys.argv[2])
        else:
            g38.score64(); compare(g38)
    print(w, round(time.time() - t0), "s", file=sys.stderr)

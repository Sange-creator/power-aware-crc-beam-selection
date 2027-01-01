"""G2-c section 7: product certificate (PC) vs local split conformal (M1) on MEASURED DeepSense dev towers.

Rules in PROTOCOL_G2c.md (committed 7162b6f before this code) and theory_pc.md. DESCRIPTIVE ONLY:
three towers cannot estimate V across sites, so no validity claim is made from this run.

MEASURED data, development groups A={1,2}, B={3,4}, E={7}; each group is one tower (scenarios of a group
share a base station, so they are pooled). Locked scenarios 5, 6, 8, 9 and College Ave are never loaded.
Loading, calibrated GPS (unit2_loc_cal for 3, 4), lookup ranker (1/(1+d^2) vote) and power-aware score
(rank of the first beam within 1 dB of the best, raw power) are the Week3/Week6 functions used by
Letter/l2_runs.py (main run, data as published).

Area analogue: a sequence (drive) plays the role of a tile.
  frame F_j  = all samples of tower j minus its 6 fit samples (6 distinct sequences, one sample each)
  W_j(l)     = mean over sequences with frame samples of the within-sequence fraction S > l
  source q_j = min{l : W_j(l) <= beta}
  target     = n = 9 i.i.d. sweeps from the frame (uniform frame sequence, then uniform frame sample in it)
  m_t        = area miss over frame samples minus all sweep samples
PC (K = 2, n = 9, default table): eps 0.1 -> (r,k) = (1,1); eps 0.05 -> (2,1). lambda = max(q_(r), X_(n-k+1)).
M1: ceil((1-alpha)(n+1))-th smallest of the 9 sweep scores.
Run: python3 Paper2/G2/g2c_real.py
"""
import resource
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "history/Week6"))
sys.path.insert(0, str(ROOT / "history/Week3"))
import calibrate  # noqa: E402
import difficulty as w6  # noqa: E402

GROUPS, LOCKED = calibrate.GROUPS, calibrate.LOCKED
ALPHA, DELTA, N_CAL, F, SPLITS, M = 0.1, 0.1, 9, 6, 200, 64
EPS = (0.1, 0.05)
# Default table (PROTOCOL_G2c.md section 4 / theory_pc.md section 2), K = 2, n = 9: pair set and bound.
PC_TABLE = {0.1: ([(1, 1)], 0.089), 0.05: ([(2, 1)], 0.077)}
K_SRC = 2
LOG = HERE / "g2c_real_run.log"


def log(msg):
    print(msg, flush=True)
    with open(LOG, "a") as fh:
        fh.write(msg + "\n")


def load_group(g):
    xs, ps, ss = [], [], []
    for i in GROUPS[g]:
        assert i not in LOCKED
        xy, power, seq = calibrate.load(i)
        xs.append(xy)
        ps.append(power)
        ss.append(i * 100_000 + seq.astype(np.int64))  # sequence ids unique across scenarios of the group
    return np.vstack(xs), np.vstack(ps), np.concatenate(ss)


def fit_scores(tower, rng):
    """6 fit samples from distinct sequences, lookup ranker, power-aware scores of all samples."""
    xy, power, seq = tower
    fit = w6.one_per_sequence(seq, rng)[:F]
    pred = w6.profile("lookup", None, xy, power, fit, np.arange(len(seq)), 0)
    S, _ = w6.labels(power, pred)
    frame = np.ones(len(seq), bool)
    frame[fit] = False
    return S, frame


def area_miss_curve(S, seq, mask):
    """W(l) for l = 0..64 (index l): mean over sequences with masked samples of within-sequence frac S > l."""
    u, inv = np.unique(seq[mask], return_inverse=True)
    s = S[mask]
    cnt = np.bincount(inv, minlength=len(u)).astype(float)
    # per-sequence fraction S > l for each l
    hist = np.zeros((len(u), M + 1))
    np.add.at(hist, (inv, s), 1.0)
    le = np.cumsum(hist, axis=1)  # count S <= l
    frac_gt = 1 - le / cnt[:, None]
    return frac_gt.mean(0), len(u)


def area_miss_at(S, seq, mask, lam):
    u, inv = np.unique(seq[mask], return_inverse=True)
    miss = np.bincount(inv, weights=(S[mask] > lam).astype(float), minlength=len(u))
    cnt = np.bincount(inv, minlength=len(u))
    return float((miss / cnt).mean()), len(u)


def q_source(S, seq, frame, beta):
    W, _ = area_miss_curve(S, seq, frame)
    return int(np.flatnonzero(W <= beta + 1e-12)[0])  # W(64) = 0 so always found; l >= 1 since S >= 1


def iid_sweeps(seq, frame, n, rng):
    idx = np.flatnonzero(frame)
    u, inv = np.unique(seq[idx], return_inverse=True)
    members = [idx[inv == k] for k in range(len(u))]
    picks = rng.integers(0, len(u), n)
    return np.array([rng.choice(members[k]) for k in picks])


def pc_list(q, X, pairs):
    """Staircase / pair-set PC: min over pairs of max(q_(r), X_(n-k+1)); q_(0) = X_(0) = 1 (no term)."""
    qs, xs = np.sort(q), np.sort(X)
    n = len(xs)
    out = M
    for r, k in pairs:
        qr = 1 if r == 0 else int(qs[r - 1])
        xk = 1 if k is None else int(xs[n - k])  # X_(n-k+1), 1-based
        out = min(out, max(qr, xk))
    return out


def m1_list(X):
    n = len(X)
    j = int(np.ceil((1 - ALPHA) * (n + 1)))
    return M if j > n else int(np.sort(X)[j - 1])


def self_check():
    # area curve: two sequences, fractions averaged with equal weight
    S = np.array([1, 5, 5, 5, 2])
    seq = np.array([0, 0, 0, 0, 1])
    W, T = area_miss_curve(S, seq, np.ones(5, bool))
    assert T == 2 and abs(W[1] - (0.75 + 1) / 2) < 1e-12 and abs(W[2] - 0.375) < 1e-12 and W[5] == 0
    assert abs(area_miss_at(S, seq, np.ones(5, bool), 4)[0] - 0.375) < 1e-12
    assert q_source(S, seq, np.ones(5, bool), 0.4) == 2
    assert pc_list(np.array([7, 3]), np.array([1, 2, 5]), [(1, 1)]) == 5
    assert pc_list(np.array([7, 3]), np.array([1, 2, 5]), [(2, 1)]) == 7
    assert pc_list(np.array([7, 3]), np.array([1, 2, 5]), [(0, 2), (2, 3)]) == 2
    assert m1_list(np.arange(1, 10)) == 9 and m1_list(np.arange(1, 6)) == M


def main():
    self_check()
    LOG.write_text("")
    t0 = time.time()
    log("G2-c section 7 | MEASURED DeepSense dev towers A={1,2}, B={3,4}, E={7} | DESCRIPTIVE ONLY")
    towers = {g: load_group(g) for g in GROUPS}
    for g, (xy, p, s) in towers.items():
        log(f"tower {g}: scenarios {GROUPS[g]}, {len(s)} samples, {len(np.unique(s))} sequences")
    rows = []
    for gi, tgt in enumerate(GROUPS):
        srcs = [g for g in GROUPS if g != tgt]
        assert len(srcs) == K_SRC
        for split in range(SPLITS):
            rng = np.random.default_rng(20_261_222 + 1000 * gi + split)
            # sources: own fit draw, same pipeline, no calibration sweeps
            src_fit = {g: fit_scores(towers[g], rng) for g in srcs}
            # target
            xy, power, seq = towers[tgt]
            S, frame = fit_scores(towers[tgt], rng)
            cal = iid_sweeps(seq, frame, N_CAL, rng)
            X = S[cal]
            test = frame.copy()
            test[cal] = False
            W_t, T_test = area_miss_curve(S, seq, test)
            for eps in EPS:
                beta = ALPHA + eps
                q = np.array([q_source(src_fit[g][0], towers[g][2], src_fit[g][1], beta) for g in srcs])
                pairs, bound = PC_TABLE[eps]
                q_t = int(np.flatnonzero(W_t <= beta + 1e-12)[0])  # target's own (oracle) beta-quantile
                for meth, lam in (("PC", pc_list(q, X, pairs)), ("M1", m1_list(X))):
                    rows.append(dict(
                        data="MEASURED", target=tgt, sources="+".join(srcs), split=split, eps=eps, beta=beta,
                        method=meth, list=lam, miss=float(W_t[lam]),
                        user_miss=float((S[test] > lam).mean()), fail=bool(W_t[lam] > beta + 1e-12),
                        trivial=lam >= M, q_src=",".join(map(str, q)), x_max=int(X.max()),
                        q_target=q_t, n_test_seq=T_test, n_test=int(test.sum()), bound=bound if meth == "PC" else np.nan))
        log(f"target {tgt} done ({time.time() - t0:.0f} s)")
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "g2c_real_results.csv.gz", index=False)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30  # bytes on macOS
    text = summarize(df) + f"\nRuntime {time.time() - t0:.0f} s; peak RSS {peak:.2f} GB\n"
    (HERE / "g2c_real_summary.txt").write_text(text)
    log(text)


def summarize(df):
    out = ["G2-c section 7: MEASURED DeepSense development towers (A={1,2}, B={3,4}, E={7}).",
           "DESCRIPTIVE ONLY: 3 towers cannot estimate V across sites; no validity claim.",
           f"K = 2 sources (the other two groups), n = {N_CAL} i.i.d. area-design sweeps (sequence = tile), "
           f"alpha = {ALPHA}, delta = {DELTA}, {SPLITS} splits per target.",
           "Area miss = mean over target test sequences of within-sequence miss (sweep and fit samples excluded).",
           "PC default (K=2, n=9): eps 0.1 -> (1,1), bound .089; eps 0.05 -> (2,1), bound .077. "
           "M1 = 9th smallest of 9 = max sweep score.",
           "frac>beta = fraction of splits with area miss > beta (MC SE in brackets). "
           "miss quantiles over splits: q05/q25/q50/q75/q95.", ""]
    hdr = (f"{'eps':>5} {'tgt':>3} {'meth':>4} | {'list':>6} {'triv':>5} | {'mean miss':>9} | "
           f"{'q05':>5} {'q25':>5} {'q50':>5} {'q75':>5} {'q95':>5} {'max':>5} | {'frac>beta':>14} | {'user miss':>9}")
    for eps in EPS:
        out.append(f"eps = {eps} (beta = {ALPHA + eps:.2f})")
        out.append(hdr)
        for tgt in GROUPS:
            for meth in ("PC", "M1"):
                x = df[(df.eps == eps) & (df.target == tgt) & (df.method == meth)]
                qs = np.quantile(x.miss, [0.05, 0.25, 0.5, 0.75, 0.95])
                f = x.fail.mean()
                se = np.sqrt(f * (1 - f) / len(x))
                out.append(f"{eps:>5} {tgt:>3} {meth:>4} | {x.list.mean():6.2f} {x.trivial.mean():5.2f} | "
                           f"{x.miss.mean():9.3f} | " + " ".join(f"{v:5.3f}" for v in qs) + f" {x.miss.max():5.3f} | "
                           f"{f:6.3f} [{se:.3f}] | {x.user_miss.mean():9.3f}")
            xp = df[(df.eps == eps) & (df.target == tgt) & (df.method == "PC")]
            xm = df[(df.eps == eps) & (df.target == tgt) & (df.method == "M1")]
            out.append(f"{'':>5} {tgt:>3} diff | PC - M1 list {xp.list.mean() - xm.list.mean():+.2f}; "
                       f"PC list > M1 in {(xp.list.to_numpy() > xm.list.to_numpy()).mean():.2f} of splits; "
                       f"source q (mean) {np.mean([[int(v) for v in s.split(',')] for s in xp.q_src], 0).round(1).tolist()}; "
                       f"target own beta-quantile (mean) {xp.q_target.mean():.1f}")
        out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    main()

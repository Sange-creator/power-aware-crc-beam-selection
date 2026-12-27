"""E1: conformal top-K beam prediction from a measured subset (3GPP BM-Case1 style) vs coarse search.

Binding protocol: BM/E1/PROTOCOL.md (commit 9f9d69c), written before this code.
MEASURED DeepSense development scenarios 1, 2, 3, 4, 7 only (towers A={1,2}, B={3,4}, E={7}).
Development evidence only. Locked scenarios 5, 6, 8, 9 and College Ave are guarded and never loaded.

Per request: read Set-B (B8 / B16), rank Set-A \\ Set-B with a ranker, read top K, serve the best read beam.
Score S = 0 if a Set-B beam is within x dB of the best, else rank (1-based, ranker order over non-B beams) of
the first beam within x dB. K = ceil((1-alpha)(n+1))-th smallest calibration score (all remaining if too few).
Miss at y dB <=> served power < max * 10^(-y/10).

Run: python3 BM/E1/e1.py            (full run; writes results.csv.gz, summary.txt, run.log in BM/E1/)
     python3 BM/E1/e1.py --smoke    (tiny run; writes nothing in BM/E1/)
"""
import math
import os
import resource
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "Week3"))
sys.path.insert(0, str(ROOT / "Week6"))
sys.path.insert(0, str(ROOT / "Week10"))
sys.path.insert(0, str(ROOT / "Week12"))
import calibrate  # noqa: E402  (Week3: loader, GROUPS, LOCKED, bearing features)
import baselines as w12  # noqa: E402  (Week12: coarse())

# ------------------------------------------------------------------ guard: development scenarios only
ALLOWED = (1, 2, 3, 4, 7)
FORBIDDEN = (5, 6, 8, 9)
if set(calibrate.LOCKED) != set(FORBIDDEN):
    raise RuntimeError("E1 guard: calibrate.LOCKED changed")
_orig_load = calibrate.load


def guarded_load(i):
    if i not in ALLOWED or i in FORBIDDEN or not isinstance(i, (int, np.integer)):
        raise RuntimeError(f"E1 guard: scenario {i} is not a development scenario (locked or College Ave)")
    if "college" in str(calibrate.ROOT).lower() or calibrate.ROOT.name != "Gathered_data_DEV":
        raise RuntimeError("E1 guard: data root is not the development folder")
    return _orig_load(i)


calibrate.load = guarded_load
w12.load = guarded_load

SMOKE = "--smoke" in sys.argv
GROUPS = calibrate.GROUPS
if GROUPS != {"A": (1, 2), "B": (3, 4), "E": (7,)}:
    raise RuntimeError("unexpected GROUPS")
TOWERS = tuple(GROUPS)
SEED_BASE = 88_000
F = 6
NS = (19, 49)
ALPHAS = (0.10, 0.05, 0.02)
XS = (1, 2, 3)
FIXKS = (1, 2, 4, 8, 12)
TAUS = (0.002, 0.005, 0.01)
ARMS = ("R", "T")
SETB = {"B8": np.arange(0, 64, 8), "B16": np.arange(0, 64, 4)}
RANKERS = ("GEO", "MLP-B", "MLP-BG")
COARSE = {"C4": (4, 2, "B16"), "C8": (8, 4, "B8"), "C8-3": (8, 3, "B8")}
NOMINAL_READS = {"C4": 20, "C8": 16, "C8-3": 14}
MODEL_SEEDS = (0, 1, 2)
SPLITS = int(os.environ.get("E1_SPLITS", 6 if SMOKE else 1000))
BOOT = 50 if SMOKE else 1000
PRE_STEPS, PRE_LR, PRE_BATCH = (300 if SMOKE else 4000), 1e-3, 256
FT_STEPS, FT_LR = 600, 1e-2  # project precedent: Week 6 last-layer fine-tune (600 steps, lr 1e-2)
CHUNK = 25
LOSS_CAP = 40.0  # floor-subtracted loss when served power equals the floor (log of 0)
PRIMARY = dict(setB="B8", ranker="MLP-B", n=49, alpha=0.02, x=1, arm="R")
# metric columns (sums per split x scenario)
COLS = (["n", "reads", "m1", "m2", "m3", "loss_raw", "loss_sub"] + [f"rate{t}" for t in TAUS]
        + [f"m{x}_b{b}" for x in XS for b in range(3)] + ["n_b0", "n_b1", "n_b2", "capped"])
CI = {c: j for j, c in enumerate(COLS)}
BINS = ("<3dB", "3-6dB", ">=6dB")


def tower_of(t):
    return next(g for g, s in GROUPS.items() if t in s)


# ------------------------------------------------------------------ fixed pieces
def conf_K(s_cal, alpha, M):
    """ceil((1-alpha)(n+1))-th smallest calibration score; all remaining beams (M) if n is too small."""
    n = len(s_cal)
    j = int(math.ceil((1 - alpha) * (n + 1) - 1e-9))
    if j > n:
        return M
    return int(np.sort(s_cal)[j - 1])


def geo_order(power, B, nonB):
    """Model-free order of non-B beams: distance in index to the best Set-B beam; ties to the side of the
    second-best Set-B beam, then lower index. Returns positions into nonB, shape (N, M)."""
    PB = power[:, B]
    o = np.argsort(-PB, axis=1, kind="stable")
    b1, b2 = B[o[:, 0]], B[o[:, 1]]
    j = nonB[None, :]
    dist = np.abs(j - b1[:, None])
    side = np.where(np.sign(j - b1[:, None]) == np.sign(b2 - b1)[:, None], 0, 1)
    key = dist * 128 + side * 64 + j
    return np.argsort(key, axis=1, kind="stable")


def served_curve(power, B, nonB, order):
    """cm[:, k] = best power read after Set-B plus the top-k non-B beams in `order`, k = 0..M."""
    maxB = power[:, B].max(1)
    srt = np.take_along_axis(power[:, nonB], order, 1)
    cm = np.maximum.accumulate(np.maximum(srt, maxB[:, None]), axis=1)
    return np.concatenate([maxB[:, None], cm], 1)


def scores(cm, thr):
    """S = number of k with cm[k] < thr = 0 if a Set-B beam is good, else rank of the first good non-B beam."""
    return (cm < thr[:, None]).sum(1)


def coarse_served(P, stride, half):
    """Same logic as Week12 baselines.coarse(), also returning the served power."""
    idx = np.arange(0, 64, stride)
    served, reads = np.empty(len(P)), np.empty(len(P), int)
    for r, p in enumerate(P):
        b = idx[np.argmax(p[idx])]
        ref = [j for j in range(b - half, b + half + 1) if 0 <= j < 64 and j not in set(idx)]
        meas = np.r_[idx, ref].astype(int)
        served[r] = p[meas[np.argmax(p[meas])]]
        reads[r] = len(meas)
    return served, reads


def snr_bins(power):
    pof = 10 * np.log10(power.max(1) / power.min(1))
    return pof, np.digitize(pof, [3.0, 6.0])


def net(d_in):
    nn = torch.nn
    return nn.Sequential(nn.Linear(d_in, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(), nn.Linear(128, 64))


def inputs(power, xy, B, gps):
    PB = power[:, B]
    x = 10 * np.log10(PB / PB.max(1, keepdims=True))
    if gps:
        x = np.concatenate([x, calibrate.bearing(xy, calibrate.CANDS[calibrate.NOCAL])], 1)
    return x.astype(np.float32)


def pretrain(X, y, seed, steps=None):
    torch.manual_seed(seed)
    model = net(X.shape[1])
    opt = torch.optim.Adam(model.parameters(), lr=PRE_LR)
    Xt, yt = torch.tensor(X), torch.tensor(y, dtype=torch.long)
    for _ in range(steps or PRE_STEPS):
        idx = torch.randint(len(Xt), (min(PRE_BATCH, len(Xt)),))
        opt.zero_grad()
        torch.nn.functional.cross_entropy(model(Xt[idx]), yt[idx]).backward()
        opt.step()
    return model


def finetune_batched(H, y, W0, b0, steps=FT_STEPS, lr=FT_LR):
    """Last layer fine-tuned independently per split (batched; Adam is elementwise, losses are summed over
    splits, so this equals separate runs). H: (S, 6, 128), y: (S, 6). Returns W (S,128,64), b (S,64)."""
    S = H.shape[0]
    W = W0.detach().clone()[None].repeat(S, 1, 1).requires_grad_(True)
    b = b0.detach().clone()[None].repeat(S, 1).requires_grad_(True)
    opt = torch.optim.Adam([W, b], lr=lr)
    Ht, yt = torch.tensor(H), torch.tensor(y, dtype=torch.long)
    for _ in range(steps):
        opt.zero_grad()
        logits = torch.bmm(Ht, W) + b[:, None]
        loss = torch.nn.functional.cross_entropy(logits.reshape(-1, 64), yt.reshape(-1), reduction="none")
        loss.reshape(S, -1).mean(1).sum().backward()
        opt.step()
    return W.detach().numpy(), b.detach().numpy()


def self_check():
    w12.self_check()
    # guard raises (not assert)
    for i in FORBIDDEN + (32, 33, 34):
        try:
            calibrate.load(i)
        except RuntimeError:
            pass
        else:
            raise RuntimeError("guard failed")
    # conformal K
    assert conf_K(np.arange(1, 20), 0.1, 56) == 18 and conf_K(np.arange(1, 20), 0.02, 56) == 56
    assert conf_K(np.arange(1, 50), 0.02, 56) == 49 and conf_K(np.arange(1, 50), 0.05, 56) == 48
    assert conf_K(np.zeros(49, int), 0.02, 56) == 0
    # Set-B score-zero logic and K semantics
    B, nonB = SETB["B8"], np.setdiff1d(np.arange(64), SETB["B8"])
    P = np.full((3, 64), 0.1)
    P[0, 16] = 1.0  # best beam is a Set-B beam -> S = 0
    P[1, 16], P[1, 20] = 0.5, 1.0  # best non-B beam 20
    P[2, 16], P[2, 30], P[2, 21] = 0.6, 1.0, 0.95  # 21 within 1 dB (0.22 dB), 30 the best
    order = np.tile(np.arange(len(nonB)), (3, 1))  # ascending index order
    cm = served_curve(P, B, nonB, order)
    thr = P.max(1) * 10 ** -0.1
    S = scores(cm, thr)
    pos20 = int(np.flatnonzero(nonB == 20)[0]) + 1
    pos21 = int(np.flatnonzero(nonB == 21)[0]) + 1
    assert S.tolist() == [0, pos20, pos21], S
    for K in range(len(nonB) + 1):
        assert np.array_equal(cm[:, K] < thr, S > K)
    # GEO: best B beam 16, second-best 24 -> ties go to the right; distance 1 beams 15/17 -> 17 first
    P = np.full((1, 64), 0.1)
    P[0, 16], P[0, 24] = 1.0, 0.8
    o = geo_order(P, B, nonB)
    first = nonB[o[0, :4]].tolist()
    assert first == [17, 15, 18, 14], first
    P[0, 24], P[0, 8] = 0.1, 0.8  # second-best on the left
    assert nonB[geo_order(P, B, nonB)[0, :2]].tolist() == [15, 17]
    # coarse_served matches Week12 coarse() on random profiles; nominal reads away from the edges
    rng = np.random.default_rng(0)
    P = rng.random((300, 64))
    for name, (s, h, _) in COARSE.items():
        sv, rd = coarse_served(P, s, h)
        m, r = w12.coarse(P, s, h)
        assert np.array_equal(sv < P.max(1) * 10 ** -0.1, m) and np.array_equal(rd, r), name
        P2 = np.full((1, 64), 0.1)
        P2[0, 32] = 1.0
        assert coarse_served(P2, s, h)[1][0] == NOMINAL_READS[name], name
    # batched fine-tune equals a single-split run
    torch.manual_seed(0)
    W0, b0 = torch.randn(128, 64) * 0.1, torch.zeros(64)
    H = np.random.default_rng(1).normal(size=(3, 6, 128)).astype(np.float32)
    y = np.random.default_rng(2).integers(0, 64, (3, 6))
    Wb, bb = finetune_batched(H, y, W0, b0, steps=50)
    W1, b1 = finetune_batched(H[1:2], y[1:2], W0, b0, steps=50)
    assert np.allclose(Wb[1], W1[0], atol=1e-5) and np.allclose(bb[1], b1[0], atol=1e-5)
    # bootstrap toy
    M = np.zeros((40, 10))
    M[:, 0] = 1
    pt, lo, hi = boot(M, np.ones_like(M), *boot_draws(40, 10, np.random.default_rng(0), 200))
    assert abs(pt - 0.1) < 1e-12 and lo <= 0.1 <= hi


# ------------------------------------------------------------------ statistics
def boot_draws(Sp, Nq, rng, draws=BOOT):
    C = np.stack([np.bincount(rng.integers(0, Sp, Sp), minlength=Sp) for _ in range(draws)]).astype(np.float64)
    W = np.stack([np.bincount(rng.integers(0, Nq, Nq), minlength=Nq) for _ in range(draws)]).astype(np.float64)
    return C, W


def boot(M, N, C, W):
    """Two-level bootstrap (as E0 F4): resample splits, then sequences (crossed). M: miss counts, N: test
    counts, both splits x sequences. Returns point estimate and 95% percentile interval."""
    num = ((C @ M) * W).sum(1)
    den = ((C @ N) * W).sum(1)
    ok = den > 0
    est = num[ok] / den[ok]
    return M.sum() / N.sum(), *np.percentile(est, [2.5, 97.5])


def ratio_mcse(a, b):
    """MC SE across splits of sum(a)/sum(b) by linearisation (a, b per split)."""
    R = a.sum() / b.sum()
    return float(np.sqrt(len(a) * np.var(a - R * b, ddof=1)) / b.sum())


# ------------------------------------------------------------------ tower worker
def designs(seq_key, scen_of, seq_list, early, rng, arm):
    """Fit (6 samples, distinct sequences), calibration per n (up to 3 samples from each of ceil(n/3)
    sequences, trimmed at random to n), test per n (all samples of remaining sequences)."""
    pool = np.array(seq_list if arm == "R" else [s for s in seq_list if s in early])
    perm = rng.permutation(pool)
    fit_seqs = perm[:F]
    fit = np.array([rng.choice(np.flatnonzero(seq_key == s)) for s in fit_seqs])
    ncs = max(math.ceil(n / 3) for n in NS)
    cal_seqs = perm[F:F + ncs]
    picks = [rng.choice(np.flatnonzero(seq_key == s), min(3, int((seq_key == s).sum())), replace=False)
             for s in cal_seqs]
    out = {}
    for n in NS:
        c = math.ceil(n / 3)
        cand = np.concatenate(picks[:c])
        if len(cand) < n:
            raise RuntimeError(f"calibration pool too small: {len(cand)} < {n}")
        cal = rng.choice(cand, n, replace=False)
        if arm == "R":
            test_seqs = perm[F + c:]
        else:
            test_seqs = np.array([s for s in seq_list if s not in early])
        test = np.flatnonzero(np.isin(seq_key, test_seqs))
        assert not set(seq_key[cal]) & set(test_seqs) and not set(fit_seqs) & set(test_seqs)
        assert not set(fit_seqs) & set(seq_key[cal])
        out[n] = (cal, test)
    return fit, out


def run_tower(g):
    torch.set_num_threads(1)
    calibrate.load = guarded_load
    t0 = time.time()
    msgs = []

    def log(s):
        msgs.append(f"[tower {g} {time.time() - t0:6.0f} s] {s}")
        print(msgs[-1], flush=True)

    scen = GROUPS[g]
    parts = [calibrate.load(i) for i in scen]
    xy = np.concatenate([p[0] for p in parts])
    power = np.concatenate([p[1] for p in parts]).astype(np.float64)
    scen_of = np.concatenate([np.full(len(p[1]), i) for p, i in zip(parts, scen)])
    sl = np.concatenate([np.full(len(p[1]), j) for j, p in enumerate(parts)])
    raw_seq = np.concatenate([p[2] for p in parts])
    seq_key = scen_of * 10_000 + raw_seq  # tower-level sequence identifier
    seq_list = np.unique(seq_key)
    seq_col = np.searchsorted(seq_list, seq_key)
    Nq = len(seq_list)
    early = set()
    for i in scen:
        s_i = np.unique(seq_key[scen_of == i])  # seq_index order (no time stamps in dev files; see E0)
        early |= set(s_i[: int(math.ceil(len(s_i) / 2))].tolist())
    N = len(power)
    pmax, floor = power.max(1), power.min(1)
    thr = {x: pmax * 10 ** (-x / 10) for x in XS}
    _, binrow = snr_bins(power)
    log(f"loaded scenarios {scen}: {N} samples, {Nq} sequences, early half {len(early)} sequences")

    # source side: other two towers, all samples (cross-tower; target never used in pretraining)
    src = [i for h, s in GROUPS.items() if h != g for i in s]
    assert not set(src) & set(scen)
    sdata = [calibrate.load(i) for i in src]
    sxy = np.concatenate([d[0] for d in sdata])
    spow = np.concatenate([d[1] for d in sdata])
    sy = spow.argmax(1)
    feats, W0b0 = {}, {}
    for bname, B in SETB.items():
        for r in ("MLP-B", "MLP-BG"):
            gps = r == "MLP-BG"
            Xs = inputs(spow, sxy, B, gps)
            Xt = torch.tensor(inputs(power, xy, B, gps))
            for sd in MODEL_SEEDS:
                m = pretrain(Xs, sy, sd)
                with torch.no_grad():
                    feats[bname, r, sd] = m[:-1](Xt).numpy()
                    acc = float((m(torch.tensor(Xs)).argmax(1).numpy() == sy).mean())
                    tacc = float((m(Xt).argmax(1).numpy() == power.argmax(1)).mean())
                W0b0[bname, r, sd] = (m[-1].weight.detach().T.clone(), m[-1].bias.detach().clone())
                log(f"pretrained {bname} {r} seed {sd} on {src} ({len(sy)} samples): source top-1 {acc:.3f}, "
                    f"target top-1 before fine-tune {tacc:.3f}")

    # model-free pieces
    cm_geo = {b: served_curve(power, B, np.setdiff1d(np.arange(64), B),
                              geo_order(power, B, np.setdiff1d(np.arange(64), B))) for b, B in SETB.items()}
    coarse = {name: coarse_served(power, s, h) for name, (s, h, _) in COARSE.items()}
    for name, (sv, rd) in coarse.items():
        m_, r_ = w12.coarse(power, *COARSE[name][:2])
        assert np.array_equal(sv < thr[1], m_) and np.array_equal(rd, r_)
        log(f"coarse {name}: readings mean {rd.mean():.2f}, mode {np.bincount(rd).argmax()} (nominal "
            f"{NOMINAL_READS[name]}), share nominal {(rd == NOMINAL_READS[name]).mean():.3f}, min {rd.min()}")

    # configurations
    cfgs = []
    for arm in ARMS:
        for n in NS:
            for b in SETB:
                for r in RANKERS:
                    for a in ALPHAS:
                        for x in XS:
                            cfgs.append((arm, n, b, r, "CONF", a, x, -1))
                    for k in FIXKS:
                        cfgs.append((arm, n, b, r, "FIXK", -1.0, 1, k))
            for name, (_, _, b) in COARSE.items():
                cfgs.append((arm, n, b, "none", name, -1.0, 1, -1))
    cidx = {c: j for j, c in enumerate(cfgs)}
    nsc = len(scen)
    sums = np.zeros((len(cfgs), SPLITS, nsc, len(COLS)))
    Kval = np.full((len(cfgs), SPLITS), -1, np.int16)
    missq = np.zeros((len(cfgs), SPLITS, Nq), np.int16)  # own-x miss counts per sequence
    cntq = {(arm, n): np.zeros((SPLITS, Nq), np.int16) for arm in ARMS for n in NS}

    # split designs
    des = {}
    for arm in ARMS:
        for s in range(SPLITS):
            rng = np.random.default_rng([SEED_BASE + s, TOWERS.index(g), ARMS.index(arm)])
            des[arm, s] = designs(seq_key, scen_of, seq_list, early, rng, arm)
    onehot = np.eye(nsc)[sl]
    log(f"designs ready; configs {len(cfgs)}")

    def metric_block(test, served, reads):
        sv = served
        m = [sv < thr[x][test] for x in XS]
        lr = 10 * np.log10(pmax[test] / sv)
        den = sv - floor[test]
        capped = den <= 0
        ls = np.where(capped, LOSS_CAP, 10 * np.log10((pmax[test] - floor[test]) / np.where(capped, 1, den)))
        r = np.log2(1 + sv / floor[test])
        reads = np.broadcast_to(reads, sv.shape).astype(float)
        bb = [binrow[test] == b for b in range(3)]
        cols = [np.ones_like(sv), reads, *m, lr, ls] + [(1 - reads * t) * r for t in TAUS]
        cols += [m[xi] & bb[b] for xi in range(3) for b in range(3)] + bb + [capped]
        V = np.column_stack(cols).astype(float)
        return V, m

    def record(cfg, s, test, V, own_miss, K):
        j = cidx[cfg]
        sums[j, s] = onehot[test].T @ V
        Kval[j, s] = K
        missq[j, s] = np.bincount(seq_col[test], weights=own_miss, minlength=Nq).astype(np.int16)

    # coarse baselines
    for arm in ARMS:
        for s in range(SPLITS):
            for n in NS:
                cal, test = des[arm, s][1][n]
                cntq[arm, n][s] = np.bincount(seq_col[test], minlength=Nq)
                for name in COARSE:
                    sv, rd = coarse[name]
                    V, m = metric_block(test, sv[test], rd[test])
                    record((arm, n, COARSE[name][2], "none", name, -1.0, 1, -1), s, test, V, m[0], -1)
    log("coarse baselines recorded")

    sanity = {"geo_S0_share": {}, "conf_S_eq": 0}
    for arm in ARMS:
        for bname, B in SETB.items():
            nonB = np.setdiff1d(np.arange(64), B)
            M = len(nonB)
            for r in RANKERS:
                tr = time.time()
                if r != "GEO":
                    fits = np.stack([des[arm, s][0] for s in range(SPLITS)])  # (S, 6)
                    seeds = np.array([MODEL_SEEDS[s % 3] for s in range(SPLITS)])
                    Wf = np.zeros((SPLITS, 128, 64), np.float32)
                    bf = np.zeros((SPLITS, 64), np.float32)
                    for sd in MODEL_SEEDS:
                        sel = np.flatnonzero(seeds == sd)
                        H = feats[bname, r, sd][fits[sel]]
                        y = power[fits[sel]].argmax(-1)
                        Wf[sel], bf[sel] = finetune_batched(H, y, *W0b0[bname, r, sd])
                for c0 in range(0, SPLITS, CHUNK):
                    ss = range(c0, min(SPLITS, c0 + CHUNK))
                    for s in ss:
                        if r == "GEO":
                            cm = cm_geo[bname]
                        else:
                            lg = feats[bname, r, MODEL_SEEDS[s % 3]] @ Wf[s] + bf[s]
                            order = np.argsort(-lg[:, nonB], axis=1, kind="stable")
                            cm = served_curve(power, B, nonB, order)
                        Sx = {x: scores(cm, thr[x]) for x in XS}
                        for n in NS:
                            cal, test = des[arm, s][1][n]
                            cmt = cm[test]
                            cache = {}

                            def get(K):
                                if K not in cache:
                                    cache[K] = metric_block(test, cmt[:, K], len(B) + K)
                                return cache[K]

                            for a in ALPHAS:
                                for x in XS:
                                    K = conf_K(Sx[x][cal], a, M)
                                    V, m = get(K)
                                    own = m[XS.index(x)]
                                    if s < 3 and not np.array_equal(own, Sx[x][test] > K):
                                        sanity["conf_S_eq"] += 1
                                    record((arm, n, bname, r, "CONF", a, x, -1), s, test, V, own, K)
                            for k in FIXKS:
                                V, m = get(k)
                                record((arm, n, bname, r, "FIXK", -1.0, 1, k), s, test, V, m[0], k)
                log(f"arm {arm} {bname} {r} done ({time.time() - tr:.0f} s)")
            sanity["geo_S0_share"][arm, bname] = float((scores(cm_geo[bname], thr[1]) == 0).mean())

    # bootstrap and MC SE per scenario (and tower) for every configuration, own-x miss
    stats = {}
    brng = np.random.default_rng([SEED_BASE, TOWERS.index(g), 7])
    for (arm, n), Cn in cntq.items():
        for level in list(scen) + ["tower:" + g]:
            cols = np.flatnonzero(seq_list // 10_000 == level) if not isinstance(level, str) else np.arange(Nq)
            cols = cols[Cn[:, cols].sum(0) > 0]
            Nmat = Cn[:, cols].astype(np.float64)
            C, W = boot_draws(SPLITS, len(cols), brng)
            for cfg in cfgs:
                if cfg[0] != arm or cfg[1] != n:
                    continue
                j = cidx[cfg]
                Mm = missq[j][:, cols].astype(np.float64)
                pt, lo, hi = boot(Mm, Nmat, C, W)
                a_ = Mm.sum(1)
                b_ = Nmat.sum(1)
                stats[level, cfg] = dict(miss=pt, lo=lo, hi=hi, se=ratio_mcse(a_, b_),
                                         p_over=float(np.mean(a_ / b_ > (cfg[5] if cfg[4] == "CONF" else 1) + 0.02))
                                         if cfg[4] == "CONF" else np.nan)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    log(f"bootstrap done; peak RSS {peak:.2f} GB; sanity {sanity}")
    return dict(g=g, scen=scen, cfgs=cfgs, sums=sums, K=Kval, stats=stats, msgs=msgs, sanity=sanity,
                runtime=time.time() - t0, peak=peak, nseq=Nq, nsamp=N)


# ------------------------------------------------------------------ main
def main():
    t_start = time.time()
    log_lines = []

    def log(s):
        line = f"[{time.time() - t_start:7.0f} s] {s}"
        print(line, flush=True)
        log_lines.append(line)

    self_check()
    log("self-checks passed (guard raises for 5,6,8,9,32-34; conformal K; Set-B score-zero logic and S>K <=> "
        "served<thr; GEO tie rule; coarse_served == Week12 coarse() and nominal readings 20/16/14; batched "
        "fine-tune == single; bootstrap toy)")
    log(f"SMOKE={SMOKE}; splits {SPLITS}; bootstrap {BOOT}; pretrain {PRE_STEPS} steps lr {PRE_LR} batch "
        f"{PRE_BATCH}; fine-tune {FT_STEPS} steps lr {FT_LR} full batch")
    ctx = get_context("spawn")
    res = {}
    with ProcessPoolExecutor(max_workers=3, mp_context=ctx) as ex:
        futs = {g: ex.submit(run_tower, g) for g in TOWERS}
        for g, f in futs.items():
            res[g] = f.result()
            for m in res[g]["msgs"]:
                log_lines.append("   " + m)
            log(f"tower {g} done in {res[g]['runtime']:.0f} s, worker peak RSS {res[g]['peak']:.2f} GB")

    # per-split rows
    frames = []
    for g, R in res.items():
        cf = pd.DataFrame(R["cfgs"], columns=["arm", "n", "setB", "ranker", "method", "alpha", "x", "Kfix"])
        S = R["sums"]
        nc, ns, nsc, _ = S.shape
        for j, t in enumerate(R["scen"]):
            A = S[:, :, j, :]
            nn = A[..., CI["n"]]
            d = {"tower": g, "scenario": t}
            df = cf.loc[np.repeat(np.arange(nc), ns)].reset_index(drop=True)
            df.insert(0, "scenario", t)
            df.insert(0, "tower", g)
            df["split"] = np.tile(np.arange(ns), nc)
            df["K"] = R["K"].reshape(-1)
            df["n_test"] = nn.reshape(-1).astype(int)
            for c in COLS[1:]:
                if c.startswith("n_b") or c == "capped":
                    df[c] = A[..., CI[c]].reshape(-1).astype(int)
                else:
                    df[c] = (A[..., CI[c]] / np.maximum(nn, 1)).reshape(-1)
            del d
            frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    # own-x miss column
    df["miss_own"] = np.select([df.x == 1, df.x == 2, df.x == 3], [df.m1, df.m2, df.m3])
    for b in range(3):  # own-x miss per SNR bin (rate among test requests of the bin); keeps the file small
        num = np.select([df.x == x for x in XS], [df[f"m{x}_b{b}"] for x in XS])
        df[f"miss_own_b{b}"] = np.where(df[f"n_b{b}"] > 0, num / np.maximum(df[f"n_b{b}"], 1) * df.n_test, np.nan)
    df = df.drop(columns=[f"m{x}_b{b}" for x in XS for b in range(3)])
    log(f"per-split rows {len(df)}")
    if SMOKE and os.environ.get("E1_SMOKE_CSV"):
        df.to_csv(os.environ["E1_SMOKE_CSV"], index=False, float_format="%.4g")
    if not SMOKE:
        df.to_csv(HERE / "results.csv.gz", index=False, float_format="%.4g")
        mb = (HERE / "results.csv.gz").stat().st_size / 1e6
        log(f"results.csv.gz {mb:.1f} MB")

    text = summarize(df, res)
    peak_parent = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    wsum = sum(r["peak"] for r in res.values())
    runtime = time.time() - t_start
    text += (f"\nRuntime {runtime:.0f} s ({runtime / 60:.1f} min). Peak RSS parent {peak_parent:.2f} GB; worker peaks "
             f"{', '.join(f'{g} {r['peak']:.2f}' for g, r in res.items())} GB (concurrent upper bound "
             f"{peak_parent + wsum:.2f} GB).\n")
    log(f"runtime {runtime:.0f} s; peak parent {peak_parent:.2f} GB; worker peaks sum {wsum:.2f} GB")
    print(text)
    if not SMOKE:
        (HERE / "summary.txt").write_text(text)
        (HERE / "run.log").write_text("\n".join(log_lines) + "\n")


KEYS = ["scenario", "arm", "n", "setB", "ranker", "method", "alpha", "x", "Kfix"]
MEANS = ["reads", "m1", "m2", "m3", "miss_own", "loss_raw", "loss_sub"] + [f"rate{t}" for t in TAUS]


def pooled_table(df):
    """Pooled (over splits, weighted by test requests) means per configuration and scenario."""
    w = df.n_test.to_numpy(float)
    tmp = df[KEYS].copy()
    for c in MEANS:
        tmp[c] = df[c].to_numpy() * w
    for b in range(3):
        tmp[f"n_b{b}"] = df[f"n_b{b}"]
        tmp[f"o_b{b}"] = (df[f"miss_own_b{b}"] * df[f"n_b{b}"]).fillna(0)
    tmp["w"] = w
    tmp["K"] = df.K
    g = tmp.groupby(KEYS, sort=False)
    sm = g.sum()
    kmean = g.K.mean()
    out = {}
    for idx, row in sm.iterrows():
        d = {c: row[c] / row.w for c in MEANS}
        for b in range(3):
            nb = row[f"n_b{b}"]
            d[f"own_b{b}"] = row[f"o_b{b}"] / nb if nb else np.nan
            d[f"share_b{b}"] = nb / row.w
        d["K_mean"] = kmean[idx]
        out[idx] = d
    return out


def summarize(df, res):
    stats = {}
    for R in res.values():
        stats.update(R["stats"])
    scen_all = [t for R in res.values() for t in R["scen"]]
    P = PRIMARY

    def key(arm, n, b, r, m, a, x, k):
        return (arm, n, b, r, m, a, x, k)

    def conf(arm=P["arm"], n=P["n"], b=P["setB"], r=P["ranker"], a=P["alpha"], x=P["x"]):
        return key(arm, n, b, r, "CONF", a, x, -1)

    PT = pooled_table(df)

    def st(t, cfg):
        return stats[t, cfg]

    def pdf(t, cfg):
        return PT[(t,) + tuple(cfg)]

    def line(t, cfg, label):
        s, p = st(t, cfg), pdf(t, cfg)
        return (f"  {label:28s} s{t}: miss {s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] se{s['se']:.4f} | reads "
                f"{p['reads']:5.2f} | m1/m2/m3 {p['m1']:.4f}/{p['m2']:.4f}/{p['m3']:.4f} | loss raw {p['loss_raw']:.3f} "
                f"sub {p['loss_sub']:.3f} dB | rate(.002/.005/.01) {p['rate0.002']:.3f}/{p['rate0.005']:.3f}/"
                f"{p['rate0.01']:.3f}")

    out = ["E1 conformal BM-Case1 top-K vs coarse search. MEASURED development data (scenarios 1,2,3,4,7;",
           "towers A={1,2}, B={3,4}, E={7}). DEVELOPMENT EVIDENCE ONLY. Locked 5,6,8,9 and College Ave not loaded.",
           f"Splits {SPLITS} per (tower, arm) (all configs); two-level bootstrap {BOOT} draws; fit {F}; n in {NS}; "
           f"alpha in {ALPHAS}; x in {XS}; FIXK K in {FIXKS}; tau {TAUS} (0.005 primary).",
           f"Primary config: {P}. Calibration at tower level; results per scenario.",
           "Miss = served beam more than x dB below the best of 64 (raw power). Readings = |Set-B| + K (coarse: as"
           " searched).", ""]
    out.append("Self-check / data notes:")
    for g, R in res.items():
        out.append(f"  tower {g}: {R['nsamp']} samples, {R['nseq']} sequences; sanity {R['sanity']}")
        out += ["    " + m.split("] ", 1)[1] for m in R["msgs"] if "coarse " in m or "pretrained" in m]

    out.append("\n=== Key per-scenario table (miss at own x with two-level 95% CI and MC SE; other metrics pooled) ===")
    for t in scen_all:
        out.append(f"scenario {t} (tower {tower_of(t)})")
        out.append(line(t, conf(), "PRIMARY B8 MLP-B a.02 R"))
        out.append(line(t, conf(arm="T"), "PRIMARY arm T"))
        out.append(line(t, conf(r="GEO"), "B8 GEO a.02 R"))
        out.append(line(t, conf(r="MLP-BG"), "B8 MLP-BG a.02 R"))
        out.append(line(t, conf(b="B16"), "B16 MLP-B a.02 R"))
        out.append(line(t, conf(b="B16", r="GEO"), "B16 GEO a.02 R"))
        out.append(line(t, key("R", 49, "B8", "MLP-B", "FIXK", -1.0, 1, 8), "FIXK B8 MLP-B K=8 R"))
        for name, (_, _, b) in COARSE.items():
            out.append(line(t, key("R", 49, b, "none", name, -1.0, 1, -1), f"{name} R (n49 test sets)"))
    e0 = (ROOT / "BM/E0/summary.txt")
    if e0.exists():
        ln = [x for x in e0.read_text().splitlines() if x.strip().startswith("lookup   LOC")][:1]
        out.append("LIST baseline (quoted from BM/E0/summary.txt, arm R n=9, alpha 0.1, one sample per sequence; "
                   "different design, tower level): " + (ln[0].strip() if ln else "n/a"))

    # hypotheses
    out.append("\n=== Hypotheses (development evidence; pass rules exactly as PROTOCOL.md section 6) ===")
    h1, det = 0, []
    for t in scen_all:
        p = pdf(t, conf())
        c4 = st(t, key("R", 49, "B16", "none", "C4", -1.0, 1, -1))
        s = st(t, conf())
        ok = p["reads"] < 20 and s["miss"] <= c4["miss"] + 0.02
        h1 += ok
        det.append(f"s{t}: reads {p['reads']:.2f}, miss {s['miss']:.4f} vs C4 {c4['miss']:.4f}+0.02 -> {'ok' if ok else 'no'}")
    out.append(f"E1-H1 (K1) conformal BM-Case1 beats coarse4 at matched KPI: {'PASS' if h1 >= 3 else 'FAIL'} "
               f"({h1}/5) -> {'K1 does not trigger (E2 next)' if h1 >= 3 else 'K1 TRIGGERS (reliability-only letter)'}")
    out += ["    " + x for x in det]
    h2, det = 0, []
    for t in scen_all:
        pm, pg = pdf(t, conf()), pdf(t, conf(r="GEO"))
        sm, sg = st(t, conf()), st(t, conf(r="GEO"))
        ok = pm["reads"] < pg["reads"] and abs(sm["miss"] - sg["miss"]) <= 0.01
        h2 += ok
        det.append(f"s{t}: reads MLP-B {pm['reads']:.2f} vs GEO {pg['reads']:.2f}; miss {sm['miss']:.4f} vs "
                   f"{sg['miss']:.4f} -> {'ok' if ok else 'no'}")
    out.append(f"E1-H2 ML predictor adds value over geometry: {'PASS' if h2 >= 3 else 'FAIL'} ({h2}/5)")
    out += ["    " + x for x in det]
    h3, det = 0, []
    for t in scen_all:
        f8 = st(t, key("R", 49, "B8", "MLP-B", "FIXK", -1.0, 1, 8))
        c8 = st(t, key("R", 49, "B8", "none", "C8", -1.0, 1, -1))
        ok = f8["miss"] < c8["miss"]
        h3 += ok
        det.append(f"s{t}: FIXK8 {f8['miss']:.4f} [{f8['lo']:.4f},{f8['hi']:.4f}] vs C8 {c8['miss']:.4f} "
                   f"[{c8['lo']:.4f},{c8['hi']:.4f}] -> {'ok' if ok else 'no'}")
    out.append(f"E1-H3 model ordering beats coarse refinement at 16 readings (arm R, n=49 test sets): "
               f"{'PASS' if h3 >= 3 else 'FAIL'} ({h3}/5)")
    out += ["    " + x for x in det]
    h4, det = 0, []
    for t in scen_all:
        s = st(t, conf(arm="T"))
        ok = s["miss"] <= 0.02 + 0.02
        h4 += ok
        det.append(f"s{t}: arm T miss {s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] reads {pdf(t, conf(arm='T'))['reads']:.2f}"
                   f" -> {'ok' if ok else 'no'}")
    out.append(f"E1-H4 calibration survives order shift: {'PASS' if h4 >= 4 else 'FAIL'} ({h4}/5)")
    out += ["    " + x for x in det]
    bad, det = [], []
    for t in scen_all:
        s = st(t, conf())
        b_ = P["alpha"] + 2 * s["se"]
        det.append(f"s{t}: {s['miss']:.4f} vs bound {b_:.4f}")
        if s["miss"] > b_:
            bad.append(f"s{t}")
    out.append(f"E1-H5 marginal validity, primary arm R: {'PASS' if not bad else 'FAIL at ' + ', '.join(bad)}")
    out += ["    " + x for x in det]
    out.append("  Tower-level (calibration level) primary miss arm R / T: " + "; ".join(
        f"{g}: {stats[('tower:' + g, conf())]['miss']:.4f} / {stats[('tower:' + g, conf(arm='T'))]['miss']:.4f}"
        for g in res))

    # self-check: conformal validity at tower level in arm R
    viol = []
    for g, R in res.items():
        for (lv, c), v in R["stats"].items():
            if isinstance(lv, str) and c[0] == "R" and c[4] == "CONF" and v["miss"] > c[5] + 3 * v["se"] + 0.005:
                viol.append(f"{g} {c[1:7]} {v['miss']:.4f}")
    out.append(f"\nSelf-check: arm-R conformal cells at tower level with miss > alpha + 3 SE + 0.005: "
               f"{len(viol)}" + (" -> " + "; ".join(viol[:30]) if viol else ""))

    # descriptive grid
    out.append("\n=== Descriptive grid: conformal configs, miss at own x / mean readings, per scenario ===")
    for arm in ARMS:
        for n in NS:
            for b in SETB:
                for r in RANKERS:
                    for a in ALPHAS:
                        for x in XS:
                            cfg = key(arm, n, b, r, "CONF", a, x, -1)
                            out.append(f"  {arm} n{n} {b:3s} {r:6s} a{a:.2f} x{x} | " + " | ".join(
                                f"s{t} {st(t, cfg)['miss']:.3f}/{pdf(t, cfg)['reads']:5.1f}" for t in scen_all))
    out.append("\n=== FIXK frontier (no calibration): miss at 1 dB / readings, per scenario ===")
    for arm in ARMS:
        for n in NS:
            for b in SETB:
                for r in RANKERS:
                    for k in FIXKS:
                        cfg = key(arm, n, b, r, "FIXK", -1.0, 1, k)
                        out.append(f"  {arm} n{n} {b:3s} {r:6s} K{k:2d} | " + " | ".join(
                            f"s{t} {st(t, cfg)['miss']:.3f}/{pdf(t, cfg)['reads']:5.1f}" for t in scen_all))
            for name, (_, _, b) in COARSE.items():
                cfg = key(arm, n, b, "none", name, -1.0, 1, -1)
                out.append(f"  {arm} n{n} {name:5s} coarse      | " + " | ".join(
                    f"s{t} {st(t, cfg)['miss']:.3f}/{pdf(t, cfg)['reads']:5.1f}" for t in scen_all))
    out.append("\n=== SNR strata (peak-over-floor bins <3 / 3-6 / >=6 dB): own-x miss per bin, test share per bin ===")
    for t in scen_all:
        for cfg, lab in ((conf(), "PRIMARY R"), (conf(arm="T"), "PRIMARY T"), (conf(r="GEO"), "GEO R"),
                         (key("R", 49, "B16", "none", "C4", -1.0, 1, -1), "C4 R"),
                         (key("R", 49, "B8", "none", "C8", -1.0, 1, -1), "C8 R")):
            p = pdf(t, cfg)
            out.append(f"  s{t} {lab:10s} | " + " | ".join(
                f"{BINS[b]}: {p[f'own_b{b}']:.4f} (share {p[f'share_b{b}']:.3f})" for b in range(3)))
    out.append("\n=== Effective rate (1 - reads*tau) log2(1 + P_served/P_floor), tau .002/.005/.01, arm R n49 ===")
    for t in scen_all:
        items = [(conf(), "PRIMARY"), (conf(r="GEO"), "GEO a.02"), (conf(a=0.1), "MLP-B a.10"),
                 (conf(b="B16"), "B16 MLP-B a.02")]
        items += [(key("R", 49, "B8", "MLP-B", "FIXK", -1.0, 1, k), f"FIXK B8 K{k}") for k in FIXKS]
        items += [(key("R", 49, b, "none", nm, -1.0, 1, -1), nm) for nm, (_, _, b) in COARSE.items()]
        out.append(f"  s{t}: " + "; ".join(
            f"{lab} {pdf(t, c)['rate0.002']:.3f}/{pdf(t, c)['rate0.005']:.3f}/{pdf(t, c)['rate0.01']:.3f}"
            for c, lab in items))
    capped = int(df.capped.sum())
    out.append(f"\nFloor-subtracted loss capped at {LOSS_CAP} dB (served == floor) in {capped} request-evaluations "
               f"of {int(df.n_test.sum())}.")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

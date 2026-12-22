"""E6: reviewer asks on measured data -- borrowed K in BM-Case1 (A), per-draw risk and one-sample-per-drive
calibration (B), non-oversampled 16-beam codebook (C).

Binding protocol: BM/E6/PROTOCOL.md (commit 169f7dd), written before this code.
MEASURED DeepSense development scenarios 1, 2, 3, 4, 7 only (towers A={1,2}, B={3,4}, E={7}).
Development evidence only. Locked scenarios 5, 6, 8, 9 and College Ave are guarded (BM/E1/e1.py guard, raises).

Method = E1 primary, frozen, reused by import from BM/E1/e1.py (not edited): loader + guard, MLP-B (2x128, E1
pretrain/fine-tune settings), designs()/splits, conf_K, served_curve, scores, coarse logic, two-level bootstrap.
B8 Set-B, alpha = 0.02, x = 1 dB, n = 49, 6 fit sweeps, 1000 splits, arms R and T, seed base 144_000.

Run: python3 BM/E6/e6.py            (full run; writes results.csv.gz, summary.txt, run.log in BM/E6/)
     python3 BM/E6/e6.py --smoke    (tiny run; writes nothing in BM/E6/)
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
sys.path.insert(0, str(ROOT / "BM" / "E1"))
import e1  # noqa: E402  (installs the development-only guard on calibrate.load at import)

calibrate = e1.calibrate
if calibrate.load is not e1.guarded_load:
    raise RuntimeError("E6 guard: e1 guard not installed")

SMOKE = e1.SMOKE
GROUPS = e1.GROUPS
TOWERS = e1.TOWERS
SEED_BASE = 144_000
F = e1.F  # 6 fit sweeps
ALPHA, N_CAL, X = 0.02, 49, 1
PAC_BETA, PAC_DELTA = 0.04, 0.10
ARMS = ("R", "T")
SPLITS = int(os.environ.get("E6_SPLITS", 6 if SMOKE else 1000))
MODEL_SEEDS = e1.MODEL_SEEDS
B8 = e1.SETB["B8"]
NONB8 = np.setdiff1d(np.arange(64), B8)
M8 = len(NONB8)  # 56
C16 = np.arange(0, 64, 4)  # beams {1, 5, ..., 61} in 1-based numbering
B4 = np.arange(0, 16, 4)  # Set-B for P-C16: every 4th C16 beam (positions into C16)
NONB4 = np.setdiff1d(np.arange(16), B4)
M4 = len(NONB4)  # 12
THR = 10 ** (-X / 10)
METHODS = ("STD", "PAC-STD", "ONE", "PAC-ONE", "BOR", "EX16", "H-C16", "P-C16")
PART = {"STD": "B", "PAC-STD": "B", "ONE": "B", "PAC-ONE": "B", "BOR": "A", "EX16": "C", "H-C16": "C", "P-C16": "C"}
DESIGN = {m: ("one" if m in ("ONE", "PAC-ONE") else "std") for m in METHODS}
COLS = ["n_test", "reads", "m1", "msub", "m16"]


def tower_of(t):
    return next(g for g, s in GROUPS.items() if t in s)


# ------------------------------------------------------------------ fixed pieces specific to E6
def binom_cdf(m, n, p):
    return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(m + 1)) if m >= 0 else 0.0


def pac_K(s_cal, M, beta=PAC_BETA, delta=PAC_DELTA):
    """Smallest K in 0..M with P(Bin(n, beta) <= #{S_i > K}) <= delta; all remaining beams (M) if none."""
    n = len(s_cal)
    s = np.asarray(s_cal)
    for K in range(M + 1):
        if binom_cdf(int((s > K).sum()), n, beta) <= delta:
            return K
    return M


def coarse_L(P, stride, half):
    """e1.coarse_served (Week12 coarse) on an L-beam codebook: every `stride`-th beam, then +-half around the
    best of them. Returns served power and readings."""
    L = P.shape[1]
    idx = np.arange(0, L, stride)
    served, reads = np.empty(len(P)), np.empty(len(P), int)
    sidx = set(idx.tolist())
    for r, p in enumerate(P):
        b = idx[np.argmax(p[idx])]
        ref = [j for j in range(b - half, b + half + 1) if 0 <= j < L and j not in sidx]
        meas = np.r_[idx, ref].astype(int)
        served[r] = p[meas[np.argmax(p[meas])]]
        reads[r] = len(meas)
    return served, reads


def net_out(d_in, d_out):
    """e1.net with a d_out-logit head (E1: 2 x 128 ReLU)."""
    nn = torch.nn
    return nn.Sequential(nn.Linear(d_in, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(), nn.Linear(128, d_out))


def pretrain_out(X, y, seed, d_out):
    """e1.pretrain with a d_out head (same seed handling, Adam lr, batch, steps)."""
    if d_out == 64:
        return e1.pretrain(X, y, seed)
    torch.manual_seed(seed)
    model = net_out(X.shape[1], d_out)
    opt = torch.optim.Adam(model.parameters(), lr=e1.PRE_LR)
    Xt, yt = torch.tensor(X), torch.tensor(y, dtype=torch.long)
    for _ in range(e1.PRE_STEPS):
        idx = torch.randint(len(Xt), (min(e1.PRE_BATCH, len(Xt)),))
        opt.zero_grad()
        torch.nn.functional.cross_entropy(model(Xt[idx]), yt[idx]).backward()
        opt.step()
    return model


def finetune_out(H, y, W0, b0, d_out, steps=None, lr=None):
    """e1.finetune_batched with a d_out head (identical loop)."""
    steps = e1.FT_STEPS if steps is None else steps
    lr = e1.FT_LR if lr is None else lr
    if d_out == 64:
        return e1.finetune_batched(H, y, W0, b0, steps, lr)
    S = H.shape[0]
    W = W0.detach().clone()[None].repeat(S, 1, 1).requires_grad_(True)
    b = b0.detach().clone()[None].repeat(S, 1).requires_grad_(True)
    opt = torch.optim.Adam([W, b], lr=lr)
    Ht, yt = torch.tensor(H), torch.tensor(y, dtype=torch.long)
    for _ in range(steps):
        opt.zero_grad()
        logits = torch.bmm(Ht, W) + b[:, None]
        loss = torch.nn.functional.cross_entropy(logits.reshape(-1, d_out), yt.reshape(-1), reduction="none")
        loss.reshape(S, -1).mean(1).sum().backward()
        opt.step()
    return W.detach().numpy(), b.detach().numpy()


def self_check():
    e1.self_check()  # guard raises for 5,6,8,9 and 32-34, conf_K, scores, coarse, batched fine-tune, bootstrap
    for i in (5, 6, 8, 9):
        try:
            calibrate.load(i)
        except RuntimeError:
            pass
        else:
            raise RuntimeError("E6 guard failed")
    # PAC rule: brute force equals the E0 closed form (largest admissible miss count m, (n-m)-th smallest score)
    rng = np.random.default_rng(3)
    for n in (19, 49, 98, 200, 400):
        cdf, m = 0.0, -1
        for k in range(n + 1):
            cdf += math.comb(n, k) * PAC_BETA ** k * (1 - PAC_BETA) ** (n - k)
            if cdf <= PAC_DELTA:
                m = k
            else:
                break
        for _ in range(20):
            s = rng.integers(0, 57, n)
            ref = M8 if m < 0 else int(np.sort(s)[n - m - 1])
            assert pac_K(s, M8) == ref, (n, m)
    assert pac_K(np.zeros(49, int), M8) == M8  # 0.96^49 = 0.135 > 0.1: no admissible K at n = 49
    # coarse_L equals e1.coarse_served on 64 beams; H-C16 nominal 10 readings, 9 at the left edge
    P = rng.random((200, 64))
    for s_, h_ in ((4, 2), (8, 4), (8, 3)):
        a, b = coarse_L(P, s_, h_), e1.coarse_served(P, s_, h_)
        assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])
    P16 = np.full((2, 16), 0.1)
    P16[0, 6], P16[1, 0] = 1.0, 1.0
    assert coarse_L(P16, 2, 1)[1].tolist() == [10, 9]
    assert (C16 + 1).tolist()[:3] == [1, 5, 9] and (C16 + 1)[-1] == 61 and len(C16) == 16
    assert C16[B4].tolist() == [0, 16, 32, 48]
    # 16-head fine-tune reduces to the 64-head code path when d_out = 64 (same loop)
    torch.manual_seed(0)
    W0, b0 = torch.randn(128, 16) * 0.1, torch.zeros(16)
    H = np.random.default_rng(1).normal(size=(3, 6, 128)).astype(np.float32)
    y = np.random.default_rng(2).integers(0, 16, (3, 6))
    Wb, bb = finetune_out(H, y, W0, b0, 16, steps=50)
    W1, b1 = finetune_out(H[1:2], y[1:2], W0, b0, 16, steps=50)
    assert np.allclose(Wb[1], W1[0], atol=1e-5) and np.allclose(bb[1], b1[0], atol=1e-5)
    # floor-subtracted miss: served at floor is a miss, served at max is not
    p = np.array([[1.0, 0.5, 0.1]])
    fl, mx = p.min(1), p.max(1)
    sub = lambda sv: (sv - fl) < (mx - fl) * THR  # noqa: E731
    assert sub(np.array([1.0]))[0] == False and sub(np.array([0.1]))[0] == True  # noqa: E712


# ------------------------------------------------------------------ data
def load_tower(g):
    scen = GROUPS[g]
    parts = [calibrate.load(i) for i in scen]
    d = dict(scen=scen, xy=np.concatenate([p[0] for p in parts]),
             power=np.concatenate([p[1] for p in parts]).astype(np.float64))
    d["scen_of"] = np.concatenate([np.full(len(p[1]), i) for p, i in zip(parts, scen)])
    d["seq_key"] = d["scen_of"] * 10_000 + np.concatenate([p[2] for p in parts])
    d["seq_list"] = np.unique(d["seq_key"])
    d["seq_col"] = np.searchsorted(d["seq_list"], d["seq_key"])
    early = set()
    for i in scen:
        s_i = np.unique(d["seq_key"][d["scen_of"] == i])
        early |= set(s_i[: int(math.ceil(len(s_i) / 2))].tolist())
    d["early"] = early
    return d


def one_design(fit, seq_key, seq_list, early, rng, arm):
    """Variant ONE: same fit sweeps as the standard design of this split; one random sample from each of
    n = min(49, available) calibration sequences. Arm R: available = all non-fit sequences, test = the rest.
    Arm T: available = early-half non-fit sequences, test = the late half (as E1)."""
    fit_seqs = set(seq_key[fit].tolist())
    pool = [s for s in seq_list if s not in fit_seqs and (arm == "R" or s in early)]
    perm = rng.permutation(np.array(pool))
    n = min(N_CAL, len(perm))
    cal_seqs = perm[:n]
    cal = np.array([rng.choice(np.flatnonzero(seq_key == s)) for s in cal_seqs], int)
    test_seqs = perm[n:] if arm == "R" else np.array([s for s in seq_list if s not in early])
    test = np.flatnonzero(np.isin(seq_key, test_seqs))
    assert not set(cal_seqs.tolist()) & set(test_seqs.tolist()) and not fit_seqs & set(test_seqs.tolist())
    assert not fit_seqs & set(cal_seqs.tolist()) and len(test) > 0
    return cal, test


def finetune_splits(feats, W0b0, fits, y_of, d_out):
    """Per split last-layer fine-tune (E1), model seed MODEL_SEEDS[s % 3]. fits: (S, 6) sample indices."""
    S = len(fits)
    Wf = np.zeros((S, 128, d_out), np.float32)
    bf = np.zeros((S, d_out), np.float32)
    seeds = np.array([MODEL_SEEDS[s % 3] for s in range(S)])
    for sd in MODEL_SEEDS:
        sel = np.flatnonzero(seeds == sd)
        if len(sel) == 0:
            continue
        Wf[sel], bf[sel] = finetune_out(feats[sd][fits[sel]], y_of[fits[sel]], *W0b0[sd], d_out)
    return Wf, bf


def pretrain_feats(Xs, ys, Xt, d_out, log, label):
    feats, W0b0 = {}, {}
    for sd in MODEL_SEEDS:
        m = pretrain_out(Xs, ys, sd, d_out)
        with torch.no_grad():
            feats[sd] = m[:-1](torch.tensor(Xt)).numpy()
            acc = float((m(torch.tensor(Xs)).argmax(1).numpy() == ys).mean())
        W0b0[sd] = (m[-1].weight.detach().T.clone(), m[-1].bias.detach().clone())
        log(f"pretrained {label} seed {sd} ({len(ys)} samples): source top-1 {acc:.3f}")
    return feats, W0b0


# ------------------------------------------------------------------ tower worker
def run_tower(g):
    torch.set_num_threads(1)
    calibrate.load = e1.guarded_load
    t0 = time.time()
    msgs = []

    def log(s):
        msgs.append(f"[tower {g} {time.time() - t0:6.0f} s] {s}")
        print(msgs[-1], flush=True)

    ti = TOWERS.index(g)
    D = {h: load_tower(h) for h in TOWERS}  # all development towers (sources are needed for Parts A and pretrain)
    T = D[g]
    scen, power, seq_key, seq_list, seq_col, early = (T[k] for k in ("scen", "power", "seq_key", "seq_list",
                                                                      "seq_col", "early"))
    N, Nq, nsc = len(power), len(seq_list), len(scen)
    pmax, floor = power.max(1), power.min(1)
    thr = pmax * THR
    P16 = power[:, C16]
    pmax16 = P16.max(1)
    thr16 = pmax16 * THR
    log(f"loaded target {scen}: {N} samples, {Nq} sequences, early half {len(early)}")
    others = [h for h in TOWERS if h != g]

    # ---- E1 primary model (MLP-B, B8): pretrained on the other two towers, fine-tuned on target fit sweeps
    spow = np.concatenate([D[h]["power"] for h in others])
    feats8, W8 = pretrain_feats(e1.inputs(spow, None, B8, False), spow.argmax(1), e1.inputs(power, None, B8, False),
                                64, log, f"B8 MLP-B on towers {others}")
    # ---- P-C16 model: same recipe on C16 inputs (B4 of C16) and C16 outputs (16 logits, best-of-16 label)
    sp16 = spow[:, C16]
    feats16, W16 = pretrain_feats(e1.inputs(sp16, None, B4, False), sp16.argmax(1), e1.inputs(P16, None, B4, False),
                                  16, log, f"C16 MLP-B on towers {others}")

    # ---- designs (standard = E1 designs(); ONE shares the fit sweeps)
    des, des1 = {}, {}
    for arm in ARMS:
        ai = ARMS.index(arm)
        for s in range(SPLITS):
            rng = np.random.default_rng([SEED_BASE + s, ti, ai])
            fit, out = e1.designs(seq_key, T["scen_of"], seq_list, early, rng, arm)
            des[arm, s] = (fit, *out[N_CAL])
            des1[arm, s] = one_design(fit, seq_key, seq_list, early, np.random.default_rng([SEED_BASE + s, ti, ai, 1]),
                                      arm)
    n_one = {arm: sorted({len(des1[arm, s][0]) for s in range(SPLITS)}) for arm in ARMS}
    log(f"designs ready; ONE calibration n per arm {n_one}")

    # ---- Part A: borrowed K. Source tower s scored by a model pretrained on the third tower u (neither source
    # nor target) and fine-tuned on 6 fit sweeps of s; up to 49 scores per source per split (E1 design, arm R).
    bor_scores = np.zeros((SPLITS, 0), int)
    src_info = []
    for s_t in others:
        u = next(h for h in others if h != s_t)
        S_ = D[s_t]
        U_ = D[u]
        sp, upow = S_["power"], U_["power"]
        assert not set(S_["scen"]) & set(scen) and not set(U_["scen"]) & set(scen) and s_t != u
        fs, Ws = pretrain_feats(e1.inputs(upow, None, B8, False), upow.argmax(1), e1.inputs(sp, None, B8, False),
                                64, log, f"source-scoring B8 MLP-B on tower {u} (for source {s_t})")
        si = TOWERS.index(s_t)
        fits, cals = [], []
        for s in range(SPLITS):
            rng = np.random.default_rng([SEED_BASE + s, ti, 2, si])
            fit, out = e1.designs(S_["seq_key"], S_["scen_of"], S_["seq_list"], S_["early"], rng, "R")
            cal = out[N_CAL][0]
            assert not set(S_["seq_key"][fit]) & set(S_["seq_key"][cal])
            fits.append(fit)
            cals.append(cal[:N_CAL])
        fits = np.stack(fits)
        Wf, bf = finetune_splits(fs, Ws, fits, sp.argmax(1), 64)
        thr_s = sp.max(1) * THR
        sc = np.zeros((SPLITS, N_CAL), int)
        for s in range(SPLITS):
            c = cals[s]
            lg = fs[MODEL_SEEDS[s % 3]][c] @ Wf[s] + bf[s]
            order = np.argsort(-lg[:, NONB8], axis=1, kind="stable")
            cm = e1.served_curve(sp[c], B8, NONB8, order)
            sc[s] = e1.scores(cm, thr_s[c])
        bor_scores = np.concatenate([bor_scores, sc], 1)
        src_info.append(f"source {s_t} (scored by model pretrained on {u}): score mean {sc.mean():.2f}, "
                        f"P(S=0) {(sc == 0).mean():.3f}, per-split conformal K (n=49 alone) mean "
                        f"{np.mean([e1.conf_K(r, ALPHA, M8) for r in sc]):.2f}")
        log(src_info[-1])
    K_bor = np.array([e1.conf_K(bor_scores[s], ALPHA, M8) for s in range(SPLITS)])
    log(f"borrowed K (n = {bor_scores.shape[1]} pooled): mean {K_bor.mean():.2f}, min {K_bor.min()}, max {K_bor.max()}")

    # ---- model-free Part C pieces
    hc_sv, hc_rd = coarse_L(P16, 2, 1)
    log(f"H-C16 readings mean {hc_rd.mean():.3f}, share 10 {(hc_rd == 10).mean():.3f}, min {hc_rd.min()}")

    # ---- accumulators
    onehot = np.eye(nsc)[np.searchsorted(np.array(scen), T["scen_of"])]
    sums = np.zeros((len(METHODS), len(ARMS), SPLITS, nsc, len(COLS)))
    Kval = np.full((len(METHODS), len(ARMS), SPLITS), -1, np.int16)
    ncal = np.zeros((len(METHODS), len(ARMS), SPLITS), np.int16)
    missq = np.zeros((len(METHODS), len(ARMS), SPLITS, Nq), np.int16)  # own-metric miss counts per sequence
    cntq = {(d, a): np.zeros((SPLITS, Nq), np.int16) for d in ("std", "one") for a in ARMS}
    sanity = dict(ex16_m16=0, one_small_n_not_all=0, conf_eq=0)

    def record(meth, ai, s, test, served, reads, K, nc, served16=None):
        j = METHODS.index(meth)
        m1 = served < thr[test]
        msub = (served - floor[test]) < (pmax[test] - floor[test]) * THR
        if served16 is not None:
            m16 = served16 < thr16[test]
        else:
            m16 = np.zeros(len(test), bool)
        V = np.column_stack([np.ones(len(test)), np.broadcast_to(reads, served.shape).astype(float), m1, msub, m16])
        sums[j, ai, s] = onehot[test].T @ V
        Kval[j, ai, s] = K
        ncal[j, ai, s] = nc
        own = m16 if PART[meth] == "C" else m1
        missq[j, ai, s] = np.bincount(seq_col[test], weights=own, minlength=Nq).astype(np.int16)
        return m1, m16

    for arm in ARMS:
        ai = ARMS.index(arm)
        tr = time.time()
        fits = np.stack([des[arm, s][0] for s in range(SPLITS)])
        Wf, bf = finetune_splits(feats8, W8, fits, power.argmax(1), 64)
        W6, b6 = finetune_splits(feats16, W16, fits, P16.argmax(1), 16)
        for s in range(SPLITS):
            fit, cal, test = des[arm, s]
            cal1, test1 = des1[arm, s]
            cntq["std", arm][s] = np.bincount(seq_col[test], minlength=Nq)
            cntq["one", arm][s] = np.bincount(seq_col[test1], minlength=Nq)
            # E1 primary ranker
            lg = feats8[MODEL_SEEDS[s % 3]] @ Wf[s] + bf[s]
            order = np.argsort(-lg[:, NONB8], axis=1, kind="stable")
            cm = e1.served_curve(power, B8, NONB8, order)
            S = e1.scores(cm, thr)
            K = e1.conf_K(S[cal], ALPHA, M8)
            m1, _ = record("STD", ai, s, test, cm[test, K], len(B8) + K, K, len(cal))
            if s < 3 and not np.array_equal(m1, S[test] > K):
                sanity["conf_eq"] += 1
            K = pac_K(S[cal], M8)
            record("PAC-STD", ai, s, test, cm[test, K], len(B8) + K, K, len(cal))
            n1 = len(cal1)
            K = e1.conf_K(S[cal1], ALPHA, M8) if n1 >= math.ceil(1 / ALPHA) - 1 else M8
            if n1 < math.ceil(1 / ALPHA) - 1 and e1.conf_K(S[cal1], ALPHA, M8) != M8:
                sanity["one_small_n_not_all"] += 1
            record("ONE", ai, s, test1, cm[test1, K], len(B8) + K, K, n1)
            K = pac_K(S[cal1], M8)
            record("PAC-ONE", ai, s, test1, cm[test1, K], len(B8) + K, K, n1)
            K = int(K_bor[s])
            record("BOR", ai, s, test, cm[test, K], len(B8) + K, K, bor_scores.shape[1])
            # Part C
            _, m16 = record("EX16", ai, s, test, pmax16[test], 16, -1, 0, served16=pmax16[test])
            sanity["ex16_m16"] += int(m16.sum())
            record("H-C16", ai, s, test, hc_sv[test], hc_rd[test], -1, 0, served16=hc_sv[test])
            lg = feats16[MODEL_SEEDS[s % 3]] @ W6[s] + b6[s]
            order = np.argsort(-lg[:, NONB4], axis=1, kind="stable")
            cm16 = e1.served_curve(P16, B4, NONB4, order)
            S16 = e1.scores(cm16, thr16)
            K = e1.conf_K(S16[cal], ALPHA, M4)
            record("P-C16", ai, s, test, cm16[test, K], len(B4) + K, K, len(cal), served16=cm16[test, K])
        log(f"arm {arm} done ({time.time() - tr:.0f} s)")

    # ---- statistics: tower and scenario level, two-level bootstrap (E1/E0), MC SE, per-split tower miss
    stats = {}
    brng = np.random.default_rng([SEED_BASE, ti, 7])
    for arm in ARMS:
        ai = ARMS.index(arm)
        for dname in ("std", "one"):
            Cn = cntq[dname, arm]
            for level in list(scen) + ["tower:" + g]:
                cols = np.flatnonzero(seq_list // 10_000 == level) if not isinstance(level, str) else np.arange(Nq)
                cols = cols[Cn[:, cols].sum(0) > 0]
                Nmat = Cn[:, cols].astype(np.float64)
                C, W = e1.boot_draws(SPLITS, len(cols), brng)
                for meth in METHODS:
                    if DESIGN[meth] != dname:
                        continue
                    Mm = missq[METHODS.index(meth), ai][:, cols].astype(np.float64)
                    pt, lo, hi = e1.boot(Mm, Nmat, C, W)
                    a_, b_ = Mm.sum(1), Nmat.sum(1)
                    ok = b_ > 0
                    per = a_[ok] / b_[ok]
                    stats[level, arm, meth] = dict(miss=pt, lo=lo, hi=hi, se=e1.ratio_mcse(a_, b_),
                                                   p2a=float(np.mean(per > 2 * ALPHA)),
                                                   pa01=float(np.mean(per > ALPHA + 0.01)),
                                                   q90=float(np.quantile(per, 0.9)), nsplit=int(ok.sum()))
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    log(f"bootstrap done; peak RSS {peak:.2f} GB; sanity {sanity}")
    return dict(g=g, scen=scen, sums=sums, K=Kval, ncal=ncal, stats=stats, msgs=msgs, sanity=sanity,
                src_info=src_info, n_one=n_one, runtime=time.time() - t0, peak=peak, nseq=Nq, nsamp=N,
                K_bor=K_bor)


# ------------------------------------------------------------------ main
def main():
    t_start = time.time()
    log_lines = []

    def log(s):
        line = f"[{time.time() - t_start:7.0f} s] {s}"
        print(line, flush=True)
        log_lines.append(line)

    self_check()
    log("self-checks passed (E1 checks incl. guard raises for 5,6,8,9,32-34; PAC brute force == E0 closed form "
        "and K = all at n = 49; coarse_L == e1.coarse_served; H-C16 readings 10/9; C16 indices; 16-head batched "
        "fine-tune == single; floor-subtracted miss)")
    log(f"SMOKE={SMOKE}; splits {SPLITS}; bootstrap {e1.BOOT}; pretrain {e1.PRE_STEPS} steps lr {e1.PRE_LR} batch "
        f"{e1.PRE_BATCH}; fine-tune {e1.FT_STEPS} steps lr {e1.FT_LR}; seed base {SEED_BASE}")
    ctx = get_context("spawn")
    res = {}
    with ProcessPoolExecutor(max_workers=3, mp_context=ctx) as ex:
        futs = {g: ex.submit(run_tower, g) for g in TOWERS}
        for g, f in futs.items():
            res[g] = f.result()
            for m in res[g]["msgs"]:
                log_lines.append("   " + m)
            log(f"tower {g} done in {res[g]['runtime']:.0f} s, worker peak RSS {res[g]['peak']:.2f} GB")

    frames = []
    for g, R in res.items():
        S = R["sums"]
        nm, na, ns, nsc, _ = S.shape
        for j, t in enumerate(R["scen"]):
            A = S[:, :, :, j, :]
            nn = A[..., 0]
            df = pd.DataFrame({
                "tower": g, "scenario": t,
                "method": np.repeat(np.array(METHODS), na * ns),
                "arm": np.tile(np.repeat(np.array(ARMS), ns), nm),
                "split": np.tile(np.arange(ns), nm * na)})
            df["part"] = df.method.map(PART)
            df["n_cal"] = R["ncal"].reshape(-1)
            df["K"] = R["K"].reshape(-1)
            df["n_test"] = nn.reshape(-1).astype(int)
            for c in COLS[1:]:
                df[c] = (A[..., COLS.index(c)] / np.maximum(nn, 1)).reshape(-1)
            df.loc[df.part != "C", "m16"] = np.nan
            frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    log(f"per-split rows {len(df)}")
    if SMOKE and os.environ.get("E6_SMOKE_CSV"):
        df.to_csv(os.environ["E6_SMOKE_CSV"], index=False, float_format="%.5g")
    if not SMOKE:
        df.to_csv(HERE / "results.csv.gz", index=False, float_format="%.5g")
        log(f"results.csv.gz {(HERE / 'results.csv.gz').stat().st_size / 1e6:.2f} MB")
    text = summarize(df, res)
    peak_parent = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    wsum = sum(r["peak"] for r in res.values())
    runtime = time.time() - t_start
    text += (f"\nRuntime {runtime:.0f} s ({runtime / 60:.1f} min). Peak RSS parent {peak_parent:.2f} GB; worker peaks "
             f"{', '.join(f'{g} {r['peak']:.2f}' for g, r in res.items())} GB (concurrent upper bound "
             f"{peak_parent + wsum:.2f} GB).\n")
    log(f"runtime {runtime:.0f} s; peak parent {peak_parent:.2f} GB; worker peaks sum {wsum:.2f} GB; "
        f"concurrent upper bound {peak_parent + wsum:.2f} GB")
    print(text)
    if not SMOKE:
        (HERE / "summary.txt").write_text(text)
        (HERE / "run.log").write_text("\n".join(log_lines) + "\n")


def summarize(df, res):
    stats = {}
    for R in res.values():
        stats.update(R["stats"])
    scen_all = [t for R in res.values() for t in R["scen"]]
    w = df.n_test.to_numpy(float)
    tmp = df[["tower", "scenario", "arm", "method"]].copy()
    for c in COLS[1:]:
        tmp[c] = df[c].to_numpy() * w
    tmp["w"] = w
    tmp["K"] = df.K
    tmp["n_cal"] = df.n_cal
    gs = tmp.groupby(["scenario", "arm", "method"]).sum(numeric_only=True)
    gt = tmp.groupby(["tower", "arm", "method"]).sum(numeric_only=True)
    km = df.groupby(["tower", "arm", "method"]).K.mean()
    nm = df.groupby(["tower", "arm", "method"]).n_cal.mean()

    def P(level, arm, meth):
        r = gs.loc[(level, arm, meth)] if not isinstance(level, str) else gt.loc[(level[6:], arm, meth)]
        return {c: r[c] / r.w for c in COLS[1:]}

    def st(level, arm, meth):
        return stats[level, arm, meth]

    def line(level, arm, meth, own="m1"):
        s, p = st(level, arm, meth), P(level, arm, meth)
        lab = level if isinstance(level, str) else f"s{level}"
        txt = (f"  {meth:7s} {arm} {lab:8s}: miss {s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] se{s['se']:.4f} | "
               f"reads {p['reads']:5.2f} | m1(64) {p['m1']:.4f} | floor-sub {p['msub']:.4f}")
        if PART[meth] == "C":
            txt += f" | m16 {p['m16']:.4f}"
        return txt

    out = ["E6 reviewer asks (borrowed K in BM-Case1; per-draw risk and ONE/PAC; C16 codebook). MEASURED development",
           "data (scenarios 1,2,3,4,7; towers A={1,2}, B={3,4}, E={7}). DEVELOPMENT EVIDENCE ONLY. Locked 5,6,8,9 and",
           "College Ave not loaded (E1 guard).",
           f"Method: E1 primary frozen (B8, MLP-B, alpha {ALPHA}, x {X} dB, n {N_CAL}, fit {F}). Splits {SPLITS} per (tower,"
           f" arm); bootstrap {e1.BOOT} draws (two-level, E1/E0); seed base {SEED_BASE}. Calibration at tower level.",
           "Miss = served beam more than 1 dB below the best of 64 (raw power) unless stated; Part C own miss = vs best "
           "of the 16 C16 beams.", ""]
    out.append("Data / sanity notes:")
    for g, R in res.items():
        out.append(f"  tower {g}: {R['nsamp']} samples, {R['nseq']} sequences; ONE n per arm {R['n_one']}; "
                   f"sanity {R['sanity']}")
        out += ["    " + x for x in R["src_info"]]
        out += ["    " + m.split("] ", 1)[1] for m in R["msgs"] if ("pretrained" in m and "] source " not in m) or "borrowed K" in m or "H-C16" in m]
        out.append(f"    mean K / mean n_cal arm R: " + "; ".join(
            f"{m} {km[(g, 'R', m)]:.2f}/{nm[(g, 'R', m)]:.1f}" for m in METHODS if km[(g, 'R', m)] >= 0))

    # ---- Part A
    out.append("\n=== Part A: borrowed K (98 pooled source scores, leakage-free source scoring) vs local E1 primary ===")
    for arm in ARMS:
        for g in TOWERS:
            lv = "tower:" + g
            out.append(line(lv, arm, "BOR") + f" | mean K {km[(g, arm, 'BOR')]:.2f}")
            out.append(line(lv, arm, "STD") + f" | mean K {km[(g, arm, 'STD')]:.2f}")
    for arm in ARMS:
        for t in scen_all:
            out.append(line(t, arm, "BOR"))
    det, fails = [], 0
    for g in TOWERS:
        s = st("tower:" + g, "R", "BOR")
        outside = not (0.01 <= s["miss"] <= 0.03)
        excl = not (s["lo"] <= 0.02 <= s["hi"])
        fails += outside and excl
        det.append(f"tower {g}: borrowed miss {s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] outside [0.01,0.03]: "
                   f"{outside}; CI excludes 0.02: {excl} -> {'borrowed fails here' if outside and excl else 'no'}")
    out.append(f"A-H1 (K2 analogue, arm R): {'PASS' if fails >= 1 else 'FAIL'} ({fails}/3 towers) -> " +
               ("'borrowed K fails' supported for BM-Case1 too" if fails >= 1 else
                "'borrowed fails' claimed ONLY for E0's GPS lists, not for BM-Case1"))
    out += ["    " + x for x in det]

    # ---- Part B
    out.append("\n=== Part B1: per-draw violation, tower level (P over splits of per-split tower miss) ===")
    for arm in ARMS:
        for meth in ("STD", "ONE", "PAC-STD", "PAC-ONE", "BOR"):
            out.append(f"  {meth:7s} {arm}: " + " | ".join(
                f"{g}: miss {st('tower:' + g, arm, meth)['miss']:.4f}, P(>2a=.04) {st('tower:' + g, arm, meth)['p2a']:.3f},"
                f" P(>a+.01=.03) {st('tower:' + g, arm, meth)['pa01']:.3f}, q90 {st('tower:' + g, arm, meth)['q90']:.4f}"
                for g in TOWERS))
    out.append("\n=== Part B: ONE and PAC variants, tower level and per scenario (readings cost, floor-subtracted miss) ===")
    for arm in ARMS:
        for g in TOWERS:
            for meth in ("STD", "ONE", "PAC-STD", "PAC-ONE"):
                out.append(line("tower:" + g, arm, meth) + f" | mean K {km[(g, arm, meth)]:.2f} | mean n_cal "
                           f"{nm[(g, arm, meth)]:.1f}")
    for arm in ARMS:
        for t in scen_all:
            for meth in ("STD", "ONE", "PAC-STD", "PAC-ONE"):
                out.append(line(t, arm, meth))
    bad, det = [], []
    for g in TOWERS:
        s = st("tower:" + g, "R", "ONE")
        b_ = 0.02 + 2 * s["se"]
        det.append(f"tower {g}: ONE miss {s['miss']:.4f} vs bound {b_:.4f} (reads {P('tower:' + g, 'R', 'ONE')['reads']:.2f})")
        if s["miss"] > b_:
            bad.append(g)
    out.append(f"B-H1 ONE tower miss <= 0.02 + 2 SE at every tower (arm R): {'PASS' if not bad else 'FAIL at ' + ', '.join(bad)}")
    out += ["    " + x for x in det]
    bad, det = [], []
    for g in TOWERS:
        s = st("tower:" + g, "R", "PAC-STD")
        det.append(f"tower {g}: PAC-STD P_split(miss > 0.04) {s['p2a']:.3f} (miss {s['miss']:.4f}, reads "
                   f"{P('tower:' + g, 'R', 'PAC-STD')['reads']:.2f}, mean K {km[(g, 'R', 'PAC-STD')]:.2f})")
        if s["p2a"] > 0.10:
            bad.append(g)
    out.append(f"B-H2 PAC on standard design P_split(miss > 0.04) <= 0.10 at every tower (arm R): "
               f"{'PASS' if not bad else 'FAIL at ' + ', '.join(bad)}")
    out += ["    " + x for x in det]
    out.append("  (arm T, descriptive) PAC-STD P_split(miss > 0.04): " + "; ".join(
        f"{g} {st('tower:' + g, 'T', 'PAC-STD')['p2a']:.3f}" for g in TOWERS))

    # ---- Part C
    out.append("\n=== Part C: C16 codebook (own miss vs best of C16; m1(64) = vs best of all 64, descriptive) ===")
    for arm in ARMS:
        for t in scen_all:
            for meth in ("EX16", "H-C16", "P-C16"):
                out.append(line(t, arm, meth))
    h, det = 0, []
    for t in scen_all:
        p, s, c = P(t, "R", "P-C16"), st(t, "R", "P-C16"), st(t, "R", "H-C16")
        ok = p["reads"] < 10 and s["miss"] <= c["miss"] + 0.02
        h += ok
        det.append(f"s{t}: P-C16 reads {p['reads']:.2f}, miss16 {s['miss']:.4f} vs H-C16 {c['miss']:.4f}+0.02 "
                   f"(H-C16 reads {P(t, 'R', 'H-C16')['reads']:.2f}) -> {'ok' if ok else 'no'}")
    out.append(f"C-H1 P-C16 reads < 10 and miss <= miss(H-C16) + 0.02 in >= 3 of 5 scenarios (arm R): "
               f"{'PASS' if h >= 3 else 'FAIL'} ({h}/5)")
    out += ["    " + x for x in det]
    out.append("  Descriptive C16 miss vs best of 64 (arm R): " + " | ".join(
        f"s{t} EX16 {P(t, 'R', 'EX16')['m1']:.4f} H-C16 {P(t, 'R', 'H-C16')['m1']:.4f} P-C16 {P(t, 'R', 'P-C16')['m1']:.4f}"
        for t in scen_all))
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

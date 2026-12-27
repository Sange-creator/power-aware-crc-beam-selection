"""E5: SNR-Mondrian calibration of BM-Case1 top-K (kill rule K3).

Binding protocol: BM/E5/PROTOCOL.md (commit 3df084d), written before this code.
MEASURED DeepSense development scenarios 1, 2, 3, 4, 7 only (towers A={1,2}, B={3,4}, E={7}).
Development evidence only. Locked scenarios 5, 6, 8, 9 and College Ave are guarded (raise) via BM/E1/e1.py.

Base method = frozen E1 pipeline, reused by import (e1.py is not edited): B8 Set-B, MLP-B ranker pretrained
cross-tower (seeds 0,1,2) with last layer fine-tuned on 6 fit sweeps, conformal K, x = 1 dB, E1 design/splits
(e1.designs), two-level bootstrap (e1.boot_draws / e1.boot), conf_K.

Observable bin per request: o = 10 log10(max Set-B power / min Set-B power); O1 o<6, O2 6<=o<12, O3 o>=12 dB.
Mondrian: K_b = conf_K(cal scores in bin b, alpha, M); if the bin has fewer than ceil(1/alpha)-1 calibration
sweeps, K_b = M (all 56 remaining beams). Comparator MARG = E1 marginal conformal K on the same splits.
True-SNR bins (E0/E1 definition, evaluation only): peak over the sample's weakest of 64 beams, <3, 3-6, >=6 dB.

Run: python3 BM/E5/e5.py            (full run; writes results.csv.gz, summary.txt, run.log in BM/E5/)
     python3 BM/E5/e5.py --smoke    (tiny run; writes nothing in BM/E5/)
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
import e1  # noqa: E402  (frozen E1 pipeline; importing installs the locked-scenario guard)

calibrate = e1.calibrate
SMOKE = e1.SMOKE
GROUPS = e1.GROUPS
TOWERS = e1.TOWERS
ARMS = e1.ARMS
SEED_BASE = 122_000
SPLITS = int(os.environ.get("E5_SPLITS", 6 if SMOKE else 1000))
BOOT = 50 if SMOKE else 1000
B = e1.SETB["B8"]
NONB = np.setdiff1d(np.arange(64), B)
M = len(NONB)  # 56
X = 1  # dB
OEDGES = (6.0, 12.0)
OBINS = ("O1<6", "O2 6-12", "O3>=12")
TBINS = e1.BINS  # ("<3dB", "3-6dB", ">=6dB")
SETTINGS = ((0.10, 19), (0.10, 49), (0.05, 49))  # first = primary
PRIMARY = SETTINGS[0]
METHODS = ("MOND", "MARG")
MODEL_SEEDS = e1.MODEL_SEEDS
SHARE_MIN = 0.05
if e1.NS != (19, 49):
    raise RuntimeError("e1.NS changed; E5 relies on e1.designs drawing n in (19, 49)")


def tower_of(t):
    return next(g for g, s in GROUPS.items() if t in s)


def obs_bins(power):
    """Observable SNR proxy from the 8 Set-B readings: max/min in dB, binned O1 <6, O2 6-12, O3 >=12."""
    PB = power[:, B]
    if not (PB > 0).all():
        raise RuntimeError("non-positive Set-B power")
    o = 10 * np.log10(PB.max(1) / PB.min(1))
    return o, np.digitize(o, OEDGES)


def fallback_n(alpha):
    return math.ceil(1 / alpha - 1e-9) - 1


def mondrian_K(s_cal, ob_cal, alpha):
    """Per-bin K and fallback flags. K_b = M if the bin has fewer than ceil(1/alpha)-1 calibration sweeps."""
    K = np.empty(3, int)
    fb = np.zeros(3, bool)
    ncal = np.bincount(ob_cal, minlength=3)
    for b in range(3):
        if ncal[b] < fallback_n(alpha):
            K[b], fb[b] = M, True
        else:
            K[b] = e1.conf_K(s_cal[ob_cal == b], alpha, M)
    return K, fb, ncal


def self_check():
    e1.self_check()  # includes: guard raises for 5,6,8,9 and 32-34; conf_K; score-zero logic; bootstrap toy
    for i in (5, 6, 8, 9):
        try:
            calibrate.load(i)
        except RuntimeError:
            pass
        else:
            raise RuntimeError("E5 guard failed")
    # observable bins
    P = np.full((4, 64), 1.0)
    P[1, 0] = 10 ** 0.599
    P[2, 0] = 10 ** 0.6
    P[3, 0] = 10 ** 1.2
    o, ob = obs_bins(P)
    assert ob.tolist() == [0, 0, 1, 2], (o, ob)
    # fallback threshold agrees with conf_K's own "too few" rule (conf_K returns M exactly below it)
    for a in (0.10, 0.05):
        nf = fallback_n(a)
        assert nf == {0.10: 9, 0.05: 19}[a]
        assert e1.conf_K(np.zeros(nf - 1, int), a, M) == M and e1.conf_K(np.zeros(nf, int), a, M) == 0
    K, fb, nc = mondrian_K(np.r_[np.arange(1, 10), np.zeros(3, int)], np.r_[np.zeros(9, int), np.full(3, 2)], 0.10)
    assert K.tolist() == [9, M, M] and fb.tolist() == [False, True, True] and nc.tolist() == [9, 0, 3]


# ------------------------------------------------------------------ tower worker
def run_tower(g):
    torch.set_num_threads(1)
    calibrate.load = e1.guarded_load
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
    raw_seq = np.concatenate([p[2] for p in parts])
    seq_key = scen_of * 10_000 + raw_seq
    seq_list = np.unique(seq_key)
    seq_col = np.searchsorted(seq_list, seq_key)
    Nq = len(seq_list)
    early = set()
    for i in scen:
        s_i = np.unique(seq_key[scen_of == i])
        early |= set(s_i[: int(math.ceil(len(s_i) / 2))].tolist())
    N = len(power)
    thr = power.max(1) * 10 ** (-X / 10)
    _, tbin = e1.snr_bins(power)
    o, obin = obs_bins(power)
    log(f"loaded scenarios {scen}: {N} samples, {Nq} sequences, early half {len(early)}; observable-bin share "
        f"(all samples) {np.bincount(obin, minlength=3) / N}; true-bin share {np.bincount(tbin, minlength=3) / N}")

    # MLP-B B8: pretrain cross-tower (E1 settings), seeds 0,1,2
    src = [i for h, s in GROUPS.items() if h != g for i in s]
    assert not set(src) & set(scen)
    sdata = [calibrate.load(i) for i in src]
    sxy = np.concatenate([d[0] for d in sdata])
    spow = np.concatenate([d[1] for d in sdata])
    sy = spow.argmax(1)
    Xs = e1.inputs(spow, sxy, B, False)
    Xt = torch.tensor(e1.inputs(power, xy, B, False))
    feats, W0b0 = {}, {}
    for sd in MODEL_SEEDS:
        m = e1.pretrain(Xs, sy, sd)
        with torch.no_grad():
            feats[sd] = m[:-1](Xt).numpy()
            tacc = float((m(Xt).argmax(1).numpy() == power.argmax(1)).mean())
        W0b0[sd] = (m[-1].weight.detach().T.clone(), m[-1].bias.detach().clone())
        log(f"pretrained B8 MLP-B seed {sd} on {src} ({len(sy)} samples); target top-1 before fine-tune {tacc:.3f}")

    nsc = len(scen)
    sidx = np.searchsorted(np.array(scen), scen_of)
    # per-split sums, per (arm, setting, method): [split, scenario, col]
    COLS = (["n", "reads", "miss"] + [f"n_O{b + 1}" for b in range(3)] + [f"miss_O{b + 1}" for b in range(3)]
            + [f"reads_O{b + 1}" for b in range(3)] + [f"n_T{b}" for b in range(3)] + [f"miss_T{b}" for b in range(3)])
    CI = {c: j for j, c in enumerate(COLS)}
    keys = [(arm, a, n, meth) for arm in ARMS for (a, n) in SETTINGS for meth in METHODS]
    sums = {k: np.zeros((SPLITS, nsc, len(COLS))) for k in keys}
    Kb = {k: np.zeros((SPLITS, 3), np.int16) for k in keys}  # per-bin K used (MARG: same K in every bin)
    fbk = {(arm, a, n): np.zeros((SPLITS, 3), bool) for arm in ARMS for (a, n) in SETTINGS}
    ncal = {(arm, a, n): np.zeros((SPLITS, 3), np.int16) for arm in ARMS for (a, n) in SETTINGS}
    # sequence-level counts for the two-level bootstrap: level 0 overall, 1-3 obins, 4-6 tbins
    cnt = {(arm, n): np.zeros((SPLITS, Nq, 7), np.int16) for arm in ARMS for n in (19, 49)}
    mq = {k: np.zeros((SPLITS, Nq, 7), np.int16) for k in keys}
    checks = {"S_gt_K_eq_served_below_thr_mismatch": 0, "checked": 0}

    des = {}
    for arm in ARMS:
        for s in range(SPLITS):
            rng = np.random.default_rng([SEED_BASE + s, TOWERS.index(g), ARMS.index(arm)])
            des[arm, s] = e1.designs(seq_key, scen_of, seq_list, early, rng, arm)
    log("designs ready (e1.designs, seed base 122000)")

    for arm in ARMS:
        tr = time.time()
        fits = np.stack([des[arm, s][0] for s in range(SPLITS)])
        seeds = np.array([MODEL_SEEDS[s % 3] for s in range(SPLITS)])
        Wf = np.zeros((SPLITS, 128, 64), np.float32)
        bf = np.zeros((SPLITS, 64), np.float32)
        for sd in MODEL_SEEDS:
            sel = np.flatnonzero(seeds == sd)
            Wf[sel], bf[sel] = e1.finetune_batched(feats[sd][fits[sel]], power[fits[sel]].argmax(-1), *W0b0[sd])
        for s in range(SPLITS):
            lg = feats[MODEL_SEEDS[s % 3]] @ Wf[s] + bf[s]
            order = np.argsort(-lg[:, NONB], axis=1, kind="stable")
            cm = e1.served_curve(power, B, NONB, order)
            S = e1.scores(cm, thr)
            for n in (19, 49):
                cal, test = des[arm, s][1][n]
                c = cnt[arm, n][s]
                np.add.at(c, (seq_col[test], 0), 1)
                np.add.at(c, (seq_col[test], 1 + obin[test]), 1)
                np.add.at(c, (seq_col[test], 4 + tbin[test]), 1)
            for (a, n) in SETTINGS:
                cal, test = des[arm, s][1][n]
                Kmarg = e1.conf_K(S[cal], a, M)
                Km, fb, nc = mondrian_K(S[cal], obin[cal], a)
                fbk[arm, a, n][s], ncal[arm, a, n][s] = fb, nc
                for meth in METHODS:
                    Kt = Km[obin[test]] if meth == "MOND" else np.full(len(test), Kmarg)
                    miss = S[test] > Kt
                    if s < 3:
                        served = cm[test, Kt]
                        checks["checked"] += len(test)
                        checks["S_gt_K_eq_served_below_thr_mismatch"] += int((miss != (served < thr[test])).sum())
                    reads = len(B) + Kt
                    ob, tb = obin[test], tbin[test]
                    V = [np.ones(len(test)), reads, miss]
                    V += [ob == b for b in range(3)] + [miss & (ob == b) for b in range(3)]
                    V += [reads * (ob == b) for b in range(3)]
                    V += [tb == b for b in range(3)] + [miss & (tb == b) for b in range(3)]
                    V = np.column_stack(V).astype(float)
                    k = (arm, a, n, meth)
                    sums[k][s] = np.eye(nsc)[sidx[test]].T @ V
                    Kb[k][s] = Km if meth == "MOND" else Kmarg
                    q = mq[k][s]
                    mi = miss.astype(np.int16)
                    np.add.at(q, (seq_col[test], 0), mi)
                    np.add.at(q, (seq_col[test], 1 + ob), mi)
                    np.add.at(q, (seq_col[test], 4 + tb), mi)
        log(f"arm {arm} done ({time.time() - tr:.0f} s)")
    if checks["S_gt_K_eq_served_below_thr_mismatch"]:
        raise RuntimeError(f"miss definition mismatch {checks}")

    # two-level bootstrap per scenario and tower, overall / observable bins / true bins
    stats = {}
    brng = np.random.default_rng([SEED_BASE, TOWERS.index(g), 7])
    for arm in ARMS:
        for n in (19, 49):
            Cn = cnt[arm, n]
            for level in list(scen) + ["tower:" + g]:
                cols = np.flatnonzero(seq_list // 10_000 == level) if not isinstance(level, str) else np.arange(Nq)
                cols = cols[Cn[:, cols, 0].sum(0) > 0]
                C, W = e1.boot_draws(SPLITS, len(cols), brng, BOOT)
                for (a, nn) in SETTINGS:
                    if nn != n:
                        continue
                    for meth in METHODS:
                        k = (arm, a, n, meth)
                        for lv in range(7):
                            Nmat = Cn[:, cols, lv].astype(np.float64)
                            if Nmat.sum() == 0:
                                stats[level, k, lv] = dict(miss=np.nan, lo=np.nan, hi=np.nan, se=np.nan, n=0)
                                continue
                            Mm = mq[k][:, cols, lv].astype(np.float64)
                            pt, lo, hi = e1.boot(Mm, Nmat, C, W)
                            a_, b_ = Mm.sum(1), Nmat.sum(1)
                            okk = b_ > 0
                            se = e1.ratio_mcse(a_[okk], b_[okk]) if okk.sum() > 2 else np.nan
                            stats[level, k, lv] = dict(miss=pt, lo=lo, hi=hi, se=se, n=float(Nmat.sum()))
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9  # macOS: bytes
    log(f"bootstrap done; peak RSS {peak:.2f} GB; checks {checks}")
    return dict(g=g, scen=scen, sums=sums, COLS=COLS, Kb=Kb, fb=fbk, ncal=ncal, stats=stats, msgs=msgs,
                runtime=time.time() - t0, peak=peak, nseq=Nq, nsamp=N, checks=checks)


# ------------------------------------------------------------------ main
def main():
    t_start = time.time()
    log_lines = []

    def log(s):
        line = f"[{time.time() - t_start:7.0f} s] {s}"
        print(line, flush=True)
        log_lines.append(line)

    self_check()
    log("self-checks passed (E1 self_check incl. guard raises for 5,6,8,9,32-34 and conf_K; E5 guard; observable-"
        "bin edges; fallback threshold == conf_K too-few rule; Mondrian toy)")
    log(f"SMOKE={SMOKE}; splits {SPLITS}; bootstrap {BOOT}; seed base {SEED_BASE}; settings {SETTINGS}; "
        f"pretrain {e1.PRE_STEPS} steps; fine-tune {e1.FT_STEPS} steps lr {e1.FT_LR}")
    ctx = get_context("spawn")
    res = {}
    with ProcessPoolExecutor(max_workers=3, mp_context=ctx) as ex:
        futs = {g: ex.submit(run_tower, g) for g in TOWERS}
        for g, f in futs.items():
            res[g] = f.result()
            log_lines.extend("   " + m for m in res[g]["msgs"])
            log(f"tower {g} done in {res[g]['runtime']:.0f} s, worker peak RSS {res[g]['peak']:.2f} GB")

    frames = []
    for g, R in res.items():
        for k, A in R["sums"].items():
            arm, a, n, meth = k
            for j, t in enumerate(R["scen"]):
                d = pd.DataFrame(A[:, j, :].round().astype(np.int64), columns=R["COLS"])
                d.insert(0, "split", np.arange(SPLITS))
                for c, v in (("method", meth), ("n_cal", n), ("alpha", a), ("arm", arm), ("scenario", t),
                             ("tower", g)):
                    d.insert(0, c, v)
                for b in range(3):
                    d[f"K_O{b + 1}"] = R["Kb"][k][:, b]
                    d[f"ncal_O{b + 1}"] = R["ncal"][arm, a, n][:, b]
                    d[f"fallback_O{b + 1}"] = R["fb"][arm, a, n][:, b].astype(int) if meth == "MOND" else 0
                frames.append(d)
    df = pd.concat(frames, ignore_index=True)
    log(f"per-split rows {len(df)} (counts per split x scenario x arm x setting x method)")
    if not SMOKE:
        df.to_csv(HERE / "results.csv.gz", index=False)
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


def pooled(df, level, arm, a, n, meth):
    """Pooled over splits (weighted by test requests). level: scenario int or tower letter."""
    sel = df[(df.arm == arm) & (df.alpha == a) & (df.n_cal == n) & (df.method == meth)]
    sel = sel[sel.scenario == level] if not isinstance(level, str) else sel[sel.tower == level]
    s = sel.drop(columns=["tower", "arm", "method"]).sum(numeric_only=True)
    out = dict(n=s.n, reads=s.reads / s.n, miss=s.miss / s.n)
    for b in range(3):
        nb = s[f"n_O{b + 1}"]
        out[f"share_O{b + 1}"] = nb / s.n
        out[f"miss_O{b + 1}"] = s[f"miss_O{b + 1}"] / nb if nb else np.nan
        out[f"reads_O{b + 1}"] = s[f"reads_O{b + 1}"] / nb if nb else np.nan
        nt = s[f"n_T{b}"]
        out[f"share_T{b}"] = nt / s.n
        out[f"miss_T{b}"] = s[f"miss_T{b}"] / nt if nt else np.nan
    # split-level (tower-level calibration) K and fallback: one value per split
    one = sel[sel.scenario == sel.scenario.iloc[0]]
    for b in range(3):
        out[f"K_O{b + 1}"] = one[f"K_O{b + 1}"].mean()
        out[f"fb_O{b + 1}"] = one[f"fallback_O{b + 1}"].mean()
        out[f"ncal_O{b + 1}"] = one[f"ncal_O{b + 1}"].mean()
        kk = one[f"K_O{b + 1}"][one[f"fallback_O{b + 1}"] == 0]
        out[f"Knofb_O{b + 1}"] = kk.mean() if len(kk) else np.nan
    return out


def summarize(df, res):
    stats = {}
    for R in res.values():
        stats.update(R["stats"])
    scen_all = [t for R in res.values() for t in R["scen"]]
    a0, n0 = PRIMARY

    def st(level, arm, a, n, meth, lv):
        lk = level if not isinstance(level, str) else "tower:" + level
        return stats[lk, (arm, a, n, meth), lv]

    def ci(d):
        return "n/a" if d["n"] == 0 else f"{d['miss']:.4f} [{d['lo']:.4f},{d['hi']:.4f}]"

    out = ["E5 SNR-Mondrian calibration of BM-Case1 top-K (kill rule K3). MEASURED development data (scenarios",
           "1,2,3,4,7; towers A={1,2}, B={3,4}, E={7}). DEVELOPMENT EVIDENCE ONLY. Locked 5,6,8,9 and College Ave",
           "not loaded (guard raises). Base: frozen E1 pipeline (B8, MLP-B, 6 fit sweeps, conformal K, x = 1 dB).",
           f"Splits {SPLITS} per (tower, arm); seed base {SEED_BASE}; two-level bootstrap {BOOT} draws.",
           f"Settings (alpha, n): {SETTINGS}; primary {PRIMARY}. Observable bins on o = max/min of the 8 Set-B "
           f"powers: {OBINS}. Mondrian fallback: K_b = {M} (all remaining) if bin has < ceil(1/alpha)-1 cal sweeps.",
           f"True-SNR bins (E0 definition, evaluation only): {TBINS}. MOND = Mondrian, MARG = marginal (E1) K.",
           "Miss = served beam more than 1 dB below best of 64 (raw power). Readings = 8 + K (K of the request's bin "
           "for MOND).", ""]
    out.append("Data / checks:")
    for g, R in res.items():
        out.append(f"  tower {g}: {R['nsamp']} samples, {R['nseq']} sequences; checks {R['checks']}")
        out += ["    " + m.split("] ", 1)[1] for m in R["msgs"] if "pretrained" in m or "loaded" in m]

    def block(level, arm, a, n):
        lines = []
        for meth in METHODS:
            p = pooled(df, level, arm, a, n, meth)
            ov = st(level, arm, a, n, meth, 0)
            lines.append(f"    {meth}: miss {ci(ov)} se {ov['se']:.4f} | reads {p['reads']:.2f}")
            lines.append("      obs bins: " + " | ".join(
                f"{OBINS[b]}: miss {ci(st(level, arm, a, n, meth, 1 + b))} share {p[f'share_O{b + 1}']:.3f} "
                f"reads {p[f'reads_O{b + 1}']:.1f}" for b in range(3)))
            if meth == "MOND" and isinstance(level, str):
                lines.append("      per-bin K (mean over splits) / K excl. fallback / fallback freq / mean n_cal: " +
                             " | ".join(f"{OBINS[b]}: {p[f'K_O{b + 1}']:.1f} / {p[f'Knofb_O{b + 1}']:.1f} / "
                                        f"{p[f'fb_O{b + 1}']:.3f} / {p[f'ncal_O{b + 1}']:.1f}" for b in range(3)))
            if meth == "MARG" and isinstance(level, str):
                lines.append(f"      marginal K mean {p['K_O1']:.2f}")
            lines.append("      true bins: " + " | ".join(
                f"{TBINS[b]}: miss {ci(st(level, arm, a, n, meth, 4 + b))} share {p[f'share_T{b}']:.3f}"
                for b in range(3)))
        return lines

    for (a, n) in SETTINGS:
        tag = "PRIMARY" if (a, n) == PRIMARY else "DESCRIPTIVE"
        for arm in ARMS:
            out.append(f"\n=== {tag}: alpha {a}, n {n}, arm {arm} ===")
            for g in res:
                out.append(f"  TOWER {g}")
                out += block(g, arm, a, n)
            for t in scen_all:
                out.append(f"  scenario {t} (tower {tower_of(t)})")
                out += block(t, arm, a, n)

    # hypotheses
    out.append("\n=== Hypotheses (development evidence; pass rules exactly as PROTOCOL.md section 2; point estimates "
               "pooled over splits, tower level unless stated) ===")
    lim = a0 + 0.03
    fails, det = [], []
    for g in res:
        p = pooled(df, g, "R", a0, n0, "MOND")
        for b in range(3):
            sh = p[f"share_O{b + 1}"]
            mm = p[f"miss_O{b + 1}"]
            s_ = st(g, "R", a0, n0, "MOND", 1 + b)
            if sh >= SHARE_MIN:
                ok = mm <= lim
                if not ok:
                    fails.append(f"{g} {OBINS[b]}")
                det.append(f"{g} {OBINS[b]}: share {sh:.3f}, miss {ci(s_)} vs {lim:.2f} -> {'ok' if ok else 'FAIL'}")
            else:
                det.append(f"{g} {OBINS[b]}: share {sh:.3f} < 0.05, not judged (miss {mm:.4f})")
    h1 = not fails
    out.append(f"E5-H1 (K3) Mondrian controls miss within observable bins (arm R, a .10, n 19): "
               f"{'PASS' if h1 else 'FAIL at ' + ', '.join(fails)} -> "
               f"{'K3 does not trigger' if h1 else 'K3 TRIGGERS: no conditional-control claim; report as limitation'}")
    out += ["    " + x for x in det]

    h2, det = 0, []
    for g in res:
        w = {}
        for meth in METHODS:
            p = pooled(df, g, "R", a0, n0, meth)
            judged = [b for b in range(3) if p[f"share_T{b}"] >= SHARE_MIN]
            w[meth] = max((p[f"miss_T{b}"], TBINS[b]) for b in judged)
        ok = w["MOND"][0] < w["MARG"][0]
        h2 += ok
        det.append(f"{g}: worst true-bin miss MOND {w['MOND'][0]:.4f} ({w['MOND'][1]}) vs MARG {w['MARG'][0]:.4f} "
                   f"({w['MARG'][1]}) -> {'ok' if ok else 'no'}")
    out.append(f"E5-H2 Mondrian reduces worst true-SNR-bin miss: {'PASS' if h2 >= 2 else 'FAIL'} ({h2}/3 towers)")
    out += ["    " + x for x in det]

    h3, det = 0, []
    for t in scen_all:
        pm, pg = pooled(df, t, "R", a0, n0, "MOND"), pooled(df, t, "R", a0, n0, "MARG")
        d = pm["reads"] - pg["reads"]
        ok = d <= 3
        h3 += ok
        det.append(f"s{t}: MOND {pm['reads']:.2f} - MARG {pg['reads']:.2f} = {d:+.2f} -> {'ok' if ok else 'no'}")
    out.append(f"E5-H3 cost of conditioning modest (<= 3 readings): {'PASS' if h3 >= 3 else 'FAIL'} ({h3}/5 scenarios)")
    out += ["    " + x for x in det]

    lim4 = a0 + 0.05
    fails, det = [], []
    for g in res:
        p = pooled(df, g, "T", a0, n0, "MOND")
        for b in range(3):
            sh, mm = p[f"share_O{b + 1}"], p[f"miss_O{b + 1}"]
            s_ = st(g, "T", a0, n0, "MOND", 1 + b)
            if sh >= SHARE_MIN:
                ok = mm <= lim4
                if not ok:
                    fails.append(f"{g} {OBINS[b]}")
                det.append(f"{g} {OBINS[b]}: share {sh:.3f}, miss {ci(s_)} vs {lim4:.2f} -> {'ok' if ok else 'FAIL'}")
            else:
                det.append(f"{g} {OBINS[b]}: share {sh:.3f} < 0.05, not judged (miss {mm:.4f})")
    out.append(f"E5-H4 holds under order shift (arm T, a .10, n 19, limit alpha+0.05): "
               f"{'PASS' if not fails else 'FAIL at ' + ', '.join(fails)}")
    out += ["    " + x for x in det]

    # compact descriptive grid
    out.append("\n=== Compact grid: tower-level miss / mean readings, MOND vs MARG, with per-obs-bin miss (MOND) ===")
    for (a, n) in SETTINGS:
        for arm in ARMS:
            for g in res:
                pm, pg = pooled(df, g, arm, a, n, "MOND"), pooled(df, g, arm, a, n, "MARG")
                out.append(f"  a{a:.2f} n{n} {arm} {g}: MOND {pm['miss']:.4f}/{pm['reads']:5.2f}  MARG "
                           f"{pg['miss']:.4f}/{pg['reads']:5.2f} | MOND bins " + " ".join(
                               f"{pm[f'miss_O{b + 1}']:.3f}" for b in range(3)) + " | MARG bins " + " ".join(
                               f"{pg[f'miss_O{b + 1}']:.3f}" for b in range(3)) + " | fallback " + " ".join(
                               f"{pm[f'fb_O{b + 1}']:.3f}" for b in range(3)))
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()

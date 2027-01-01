"""E4: one-shot confirmation of the frozen BM-Case1 methods on College Ave (MEASURED, DeepSense 32-34).

Binding protocol: BM/E4/PROTOCOL.md (commit fcf2863), written before this code.
Method code is imported from E1 (ranker, conformal K, coarse search, designs, bootstrap), E2 (censored reports)
and E5 (observable bins, Mondrian K); none of those files is edited.

python3 BM/E4/e4.py --dry      dev towers as stand-in targets + synthetic College Ave loader test; output -> BM/E4/dry/
python3 BM/E4/e4.py --check    College Ave data checks only (protocol section 2)
python3 BM/E4/e4.py --final    the one-shot run; refuses if code/protocol are uncommitted or results exist
"""
import math
import re
import resource
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for d in ("E1", "E2", "E5"):
    sys.path.insert(0, str(ROOT / "BM" / d))
import e1  # noqa: E402  (installs the development-only guard)
import e2  # noqa: E402
import e5  # noqa: E402

EX = ROOT / "data/deepsense/extract"
CA_CSV = {32: "32/scenario32_dev.csv", 33: "33/scenario33_dev.csv", 34: "34/scenario34/scenario34.csv"}
CA_ROWS = {32: 3235, 33: 3981, 34: 4439}
CA_DRIVES = {32: 15, 33: 18, 34: 31}
CA_TOWERS = {"CA1": (32, 33), "CA2": (34,)}
DEV = e1.TOWERS
SEED_BASE = 133_000
N_EARLY = 23
SPLITS = {"T": 200, "R": 1000}  # frozen
ARMS = ("T", "R")
BOOT = 10_000
B, NONB, M = e5.B, e5.NONB, e5.M
ALPHA, N_CAL, ALPHA_M, N_M = 0.02, 49, 0.10, 19
CENS = "N4q1"
METHODS = ("P", "F8", "C4", "C8", "CR", "BOR", "M", "MARG")
DESIGN = {m: (N_M if m in ("M", "MARG") else N_CAL) for m in METHODS}
COLS = (["n", "reads", "m1", "m2", "m3", "msub", "loss"] + [f"n_T{b}" for b in range(3)]
        + [f"m1_T{b}" for b in range(3)] + [f"n_O{b + 1}" for b in range(3)] + [f"m1_O{b + 1}" for b in range(3)])
CI = {c: j for j, c in enumerate(COLS)}


# ------------------------------------------------------------------ data
def dev_tower(g):
    parts = [e1.guarded_load(i) for i in e1.GROUPS[g]]
    return pack(np.concatenate([p[1] for p in parts]).astype(float),
                np.concatenate([np.full(len(p[1]), i) for p, i in zip(parts, e1.GROUPS[g])]),
                np.concatenate([p[2] for p in parts]))


def pack(power, scen_of, raw_seq):
    """Rows are in time order, so drives ordered by first row = ordered by scenario, then time."""
    key = scen_of * 10_000 + raw_seq
    drives = np.unique(key)
    first = np.array([np.flatnonzero(key == d)[0] for d in drives])
    if not np.all(np.diff(first) > 0):
        raise RuntimeError("drive ids are not in time order")
    return dict(power=power, scen_of=scen_of, seq_key=key, drives=drives)


def tsec(s):
    h, m, rest = s.split(":")
    sec, us = rest.split("-")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(us) / 1e6


def clean(power):
    """Protocol section 2.2: non-positive / non-finite beams -> smallest positive power of the same sample."""
    ok = np.isfinite(power) & (power > 0)
    fill = np.where(ok, power, np.inf).min(1)
    return np.where(ok, power, fill[:, None]), ~ok.all(1), ok.sum(1) >= 32


def ca_scenario(s, base=EX, expect=True):
    f = base / CA_CSV[s]
    d = pd.read_csv(f, usecols=["unit1_pwr_60ghz", "unit1_beam", "time_stamp", "seq_index"])
    rows = []
    for v in d.unit1_pwr_60ghz:
        x = [float(t) for t in re.split(r"[\s,]+", (f.parent / v.lstrip("./")).read_text().strip())]
        if len(x) != 64:
            raise RuntimeError(f"{v}: {len(x)} values")
        rows.append(x)
    power, bad, keep = clean(np.array(rows))
    seq = d.seq_index.to_numpy().astype(int)
    t = d.time_stamp.map(tsec).to_numpy()
    ids = np.unique(seq)
    starts = np.array([t[seq == i][0] for i in ids])
    if not np.all(np.diff(starts) > 0):
        raise RuntimeError(f"scenario {s}: seq_index order is not time order")
    if expect and (len(d) != CA_ROWS[s] or len(ids) != CA_DRIVES[s]):
        raise RuntimeError(f"scenario {s}: {len(d)} rows, {len(ids)} drives")
    lab = d.unit1_beam.to_numpy()
    am = power.argmax(1)
    info = dict(rows=len(d), drives=len(ids), filled=float(bad.mean()), dropped=int((~keep).sum()),
                beam1=float((lab[keep] == am[keep] + 1).mean()), beam0=float((lab[keep] == am[keep]).mean()),
                t0=float(starts[0]))
    return power[keep], seq[keep], bad, info


def ca_tower(g, base=EX, expect=True):
    P, sc, sq, bad, infos = [], [], [], [], {}
    for s in CA_TOWERS[g]:
        p, q, b, infos[s] = ca_scenario(s, base, expect)
        P.append(p), sq.append(q), sc.append(np.full(len(p), s)), bad.append(b)
    share = float(np.concatenate(bad).mean())
    if share > 0.02:
        raise RuntimeError(f"ABORT: {g} has {share:.3%} samples with missing values (limit 2%)")
    for s, i in infos.items():
        if max(i["beam1"], i["beam0"]) < 0.95:
            raise RuntimeError(f"ABORT: scenario {s} beam index mismatch {i}")
    if len(infos) > 1 and not infos[32]["t0"] < infos[33]["t0"]:
        raise RuntimeError("scenario 32 is not before 33")
    D = pack(np.concatenate(P), np.concatenate(sc), np.concatenate(sq))
    D["info"] = infos
    return D


def describe(g, D):
    P = D["power"]
    pof, tb = e1.snr_bins(P)
    _, ob = e5.obs_bins(P)
    return (f"{g}: {len(P)} samples, {len(D['drives'])} drives; power {P.min():.4g}..{P.max():.4g}; median peak/floor "
            f"{np.median(pof):.2f} dB; true-SNR bin share {np.round(np.bincount(tb, minlength=3) / len(P), 3).tolist()}; "
            f"observable-bin share {np.round(np.bincount(ob, minlength=3) / len(P), 3).tolist()}; best beam in Set-B "
            f"{np.isin(P.argmax(1), B).mean():.3f}; {D.get('info', '')}")


# ------------------------------------------------------------------ ranker (E1 code)
def pretrain_feats(src, target):
    """E1 MLP-B on the source powers. Returns last-hidden features of the target and head weights per seed."""
    X, y = e1.inputs(src, None, B, False), src.argmax(1)
    Xt = torch.tensor(e1.inputs(target, None, B, False))
    feats, heads, acc = {}, {}, []
    for sd in e1.MODEL_SEEDS:
        m = e1.pretrain(X, y, sd)
        with torch.no_grad():
            feats[sd] = m[:-1](Xt).numpy()
            acc.append(float((m(Xt).argmax(1).numpy() == target.argmax(1)).mean()))
        heads[sd] = (m[-1].weight.detach().T.clone(), m[-1].bias.detach().clone())
    return feats, heads, acc


def finetune(feats, heads, fits, label):
    n = len(fits)
    W, b = np.zeros((n, 128, 64), np.float32), np.zeros((n, 64), np.float32)
    seeds = np.array([e1.MODEL_SEEDS[s % 3] for s in range(n)])
    for sd in e1.MODEL_SEEDS:
        sel = np.flatnonzero(seeds == sd)
        W[sel], b[sel] = e1.finetune_batched(feats[sd][fits[sel]], label[fits[sel]], *heads[sd])
    return W, b


def order_of(feats, W, b, s, rows=slice(None)):
    lg = feats[e1.MODEL_SEEDS[s % 3]][rows] @ W[s] + b[s]
    return np.argsort(-lg[:, NONB], axis=1, kind="stable")


def borrowed_K(target):
    """Pooled source scores: each dev tower (not the target) is scored by a model pretrained on the dev towers that
    are neither it nor the target, fine-tuned on 6 of its sweeps; 49 scores per tower per draw (arm R design)."""
    D = {g: dev_tower(g) for g in DEV if g != target}
    n = max(SPLITS.values())
    out = []
    for g, T in D.items():
        P = T["power"]
        feats, heads, _ = pretrain_feats(np.concatenate([D[h]["power"] for h in D if h != g]), P)
        des = [e1.designs(T["seq_key"], None, T["drives"], None,
                          np.random.default_rng([SEED_BASE + s, 9, DEV.index(g)]), "R") for s in range(n)]
        W, b = finetune(feats, heads, np.stack([d[0] for d in des]), P.argmax(1))
        thr = P.max(1) * 10 ** -0.1
        sc = np.zeros((n, N_CAL), int)
        for s in range(n):
            c = des[s][1][N_CAL][0]
            sc[s] = e1.scores(e1.served_curve(P[c], B, NONB, order_of(feats, W, b, s, c)), thr[c])
        out.append(sc)
    allsc = np.concatenate(out, 1)
    return np.array([e1.conf_K(r, ALPHA, M) for r in allsc])


# ------------------------------------------------------------------ one target tower
def run_target(g, mode):
    torch.set_num_threads(1)
    t0 = time.time()
    if mode == "final":
        T, ti = ca_tower(g), list(CA_TOWERS).index(g)
        src = np.concatenate([dev_tower(h)["power"] for h in DEV])
        K_bor = borrowed_K(None)
    else:
        T, ti = dev_tower(g), 20 + DEV.index(g)
        src = np.concatenate([dev_tower(h)["power"] for h in DEV if h != g])
        K_bor = borrowed_K(g)
    P, key, drives = T["power"], T["seq_key"], T["drives"]
    N, Nd = len(P), len(drives)
    dcol = np.searchsorted(drives, key)
    early = set(drives[:N_EARLY].tolist())
    pmax, floor = P.max(1), P.min(1)
    thr = {x: pmax * 10 ** (-x / 10) for x in (1, 2, 3)}
    _, tb = e1.snr_bins(P)
    _, ob = e5.obs_bins(P)
    TB, OB = np.eye(3)[tb], np.eye(3)[ob]
    top, dtop = e2.report_parts(P)
    cert = e2.certified(dtop, *e2.parse(CENS), 1)
    feats, heads, acc = pretrain_feats(src, P)
    coarse = {m: e1.coarse_served(P, *e1.COARSE[m][:2]) for m in ("C4", "C8")}
    msgs = [describe(g, T), f"{g}: source samples {len(src)}; target top-1 before fine-tuning {np.round(acc, 3).tolist()}; "
            f"borrowed K mean {K_bor.mean():.2f} (min {K_bor.min()}, max {K_bor.max()})"]

    A = {(arm, m): np.zeros((SPLITS[arm], Nd, len(COLS))) for arm in ARMS for m in METHODS}
    Ks = {(arm, m): np.full((SPLITS[arm], 3), -1) for arm in ARMS for m in METHODS}
    viol = 0

    def record(arm, m, s, test, served, reads, K):
        m1 = served < thr[1][test]
        sub = (served - floor[test]) < (pmax[test] - floor[test]) * 10 ** -0.1
        V = np.column_stack([np.ones(len(test)), np.broadcast_to(reads, served.shape), m1, served < thr[2][test],
                             served < thr[3][test], sub, 10 * np.log10(pmax[test] / served), TB[test],
                             m1[:, None] * TB[test], OB[test], m1[:, None] * OB[test]]).astype(float)
        np.add.at(A[arm, m][s], dcol[test], V)
        Ks[arm, m][s] = K

    for arm in ARMS:
        n = SPLITS[arm]
        des = [e1.designs(key, None, drives, early, np.random.default_rng([SEED_BASE + s, ti, ARMS.index(arm)]), arm)
               for s in range(n)]
        W, b = finetune(feats, heads, np.stack([d[0] for d in des]), P.argmax(1))
        for s in range(n):
            order = order_of(feats, W, b, s)
            cm = e1.served_curve(P, B, NONB, order)
            S = e1.scores(cm, thr[1])
            cal, test = des[s][1][N_CAL]
            K = e1.conf_K(S[cal], ALPHA, M)
            Sc = e2.censored_score(e2.pos64(order[cal]), top[cal], cert[cal])
            viol += int((Sc < S[cal]).sum())
            Kc = e1.conf_K(Sc, ALPHA, M)
            for m, k in (("P", K), ("F8", 8), ("CR", Kc), ("BOR", int(K_bor[s]))):
                record(arm, m, s, test, cm[test, k], len(B) + k, k)
            for m, (sv, rd) in coarse.items():
                record(arm, m, s, test, sv[test], rd[test], -1)
            cal, test = des[s][1][N_M]
            Km, _, _ = e5.mondrian_K(S[cal], ob[cal], ALPHA_M)
            kt = Km[ob[test]]
            record(arm, "M", s, test, cm[test, kt], len(B) + kt, Km)
            K = e1.conf_K(S[cal], ALPHA_M, M)
            record(arm, "MARG", s, test, cm[test, K], len(B) + K, K)
    msgs.append(f"{g}: censored score below full score in {viol} calibration sweeps (must be 0); "
                f"{time.time() - t0:.0f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9:.2f} GB")
    if viol:
        raise RuntimeError("censored-score lemma violated")
    return dict(g=g, drives=drives, A=A, Ks=Ks, msgs=msgs)


# ------------------------------------------------------------------ statistics
def ratio(a, b):
    return np.divide(a, b, out=np.full(np.shape(b), np.nan), where=b > 0)


def analyse(R, ti):
    """Point estimates, MC SE, paired two-level bootstrap (same draws and drives for all methods of a design)."""
    out, boots = {}, {}
    for arm in ARMS:
        for nd in (N_CAL, N_M):
            ms = [m for m in METHODS if DESIGN[m] == nd]
            cnt = R["A"][arm, ms[0]][:, :, 0]
            cols = np.flatnonzero(cnt.sum(0) > 0)
            C, W = e1.boot_draws(len(cnt), len(cols), np.random.default_rng([SEED_BASE, ti, ARMS.index(arm), nd]), BOOT)
            for m in ms:
                X = R["A"][arm, m][:, cols]
                n = X[:, :, 0]
                den = ((C @ n) * W).sum(1)
                bs = {c: ratio(((C @ X[:, :, CI[c]]) * W).sum(1), den) for c in ("m1", "reads", "msub")}
                boots[arm, m] = bs
                tot = X.sum((0, 1))
                per = X[:, :, CI["m1"]].sum(1) / n.sum(1)
                dm = ratio(X[:, :, CI["m1"]].sum(0), n.sum(0))
                r = {c: tot[CI[c]] / tot[0] for c in COLS[1:7]}
                r.update(n=tot[0], drives=len(cols), se=e1.ratio_mcse(X[:, :, CI["m1"]].sum(1), n.sum(1)),
                         pdraw=float((per > 0.04).mean()), perdrive=float(dm.mean()), dm=dm)
                for c in ("m1", "reads", "msub"):
                    r[c + "_lo"], r[c + "_hi"] = np.nanpercentile(bs[c], [2.5, 97.5])
                for k in ("T0", "T1", "T2", "O1", "O2", "O3"):
                    r["share_" + k] = tot[CI["n_" + k]] / tot[0]
                    r["m1_" + k] = float(ratio(tot[CI["m1_" + k]], tot[CI["n_" + k]]))
                out[arm, m] = r
    return out, boots


def pval(null):
    null = null[np.isfinite(null)] if null.dtype.kind == "f" else null
    return (1 + int(null.sum())) / (1 + len(null))


def report(RS, mode):
    towers = [R["g"] for R in RS]
    an = {R["g"]: analyse(R, i) for i, R in enumerate(RS)}
    S = {g: a[0] for g, a in an.items()}
    Bt = {g: a[1] for g, a in an.items()}
    L = [("E4 ONE-SHOT CONFIRMATION, College Ave (MEASURED, DeepSense 32-34)" if mode == "final" else
          "E4 DRY RUN on development towers (MEASURED dev; NOT a result, code check only)"),
         f"Draws {SPLITS}; bootstrap {BOOT}; alpha {ALPHA}, n {N_CAL}; M/MARG alpha {ALPHA_M}, n {N_M}; early drives {N_EARLY}", ""]
    for R in RS:
        L += R["msgs"]
    for arm in ARMS:
        L += ["", f"=== Arm {arm} ({'time order, primary' if arm == 'T' else 'random drives, secondary'}) ==="]
        for g in towers:
            for m in METHODS:
                r = S[g][arm, m]
                L.append(f"{g} {m:4s} drives {r['drives']:2d} | miss {r['m1']:.4f} [{r['m1_lo']:.4f},{r['m1_hi']:.4f}] se {r['se']:.4f}"
                         f" | reads {r['reads']:.2f} [{r['reads_lo']:.2f},{r['reads_hi']:.2f}] | 2dB {r['m2']:.4f} 3dB {r['m3']:.4f}"
                         f" | loss {r['loss']:.3f} dB | floor-sub {r['msub']:.4f} [{r['msub_lo']:.4f},{r['msub_hi']:.4f}]"
                         f" | P(draw>.04) {r['pdraw']:.3f} | per-drive {r['perdrive']:.4f}")
                L.append("          true-SNR bins (<3, 3-6, >=6 dB) miss/share " + ", ".join(
                    f"{r['m1_' + k]:.4f}/{r['share_' + k]:.3f}" for k in ("T0", "T1", "T2")) + " | observable bins miss/share "
                    + ", ".join(f"{r['m1_' + k]:.4f}/{r['share_' + k]:.3f}" for k in ("O1", "O2", "O3")))
    L += ["", "Arm T, miss per test drive (P / F8 / C8 / C4):"]
    for R in RS:
        g = R["g"]
        cols = np.flatnonzero(R["A"]["T", "P"][:, :, 0].sum(0) > 0)
        for j, c in enumerate(cols):
            L.append(f"  {g} drive {R['drives'][c]} n {int(R['A']['T', 'P'][0, c, 0])}: " + " / ".join(
                f"{S[g]['T', m]['dm'][j]:.4f}" for m in ("P", "F8", "C8", "C4")))
    if mode == "final" or any(len(np.unique(R["drives"] // 10_000)) > 1 for R in RS):
        L += ["", "Per scenario, arm R (miss / reads):"]
        for R in RS:
            for s in np.unique(R["drives"] // 10_000):
                c = R["drives"] // 10_000 == s
                L.append(f"  {R['g']} s{s}: " + ", ".join(
                    f"{m} {X[1] / X[0]:.4f}/{X[2] / X[0]:.2f}" for m in METHODS
                    for X in [[R["A"]["R", m][:, c, CI[k]].sum() for k in ("n", "m1", "reads")]]))

    def hyp(name, det):
        ok = all(d[0] for d in det.values())
        L.append(f"{name}: {'PASS' if ok else 'FAIL'}")
        L.extend(f"    {g}: {d[1]} -> {'ok' if d[0] else 'no'}" for g, d in det.items())
        return ok

    L += ["", "=== Hypotheses (protocol section 5; must hold at every tower) ==="]
    T = {g: {m: S[g]["T", m] for m in METHODS} for g in towers}
    ok = {}
    ok["C-H1"] = hyp("C-H1 validity, arm T", {g: (t["P"]["m1"] <= ALPHA + 2 * t["P"]["se"],
                     f"P miss {t['P']['m1']:.4f} vs {ALPHA + 2 * t['P']['se']:.4f}") for g, t in T.items()})
    ok["C-H2"] = hyp("C-H2 model ordering beats coarse at equal readings", {g: (t["F8"]["m1"] < t["C8"]["m1"],
                     f"F8 {t['F8']['m1']:.4f} vs C8 {t['C8']['m1']:.4f} ({t['F8']['reads']:.2f} vs {t['C8']['reads']:.2f} readings)")
                     for g, t in T.items()})
    ok["C-H3"] = hyp("C-H3 efficiency trade-off", {g: (t["P"]["reads"] < 20 and t["P"]["m1"] <= t["C4"]["m1"] + 0.02,
                     f"P readings {t['P']['reads']:.2f} < 20; miss {t['P']['m1']:.4f} vs C4 {t['C4']['m1']:.4f} + 0.02") for g, t in T.items()})
    hyp("C-H4 (secondary) censored calibration", {g: (e2.amort(t["CR"]["reads"], 2000) < 20 and t["CR"]["m1"] <= 0.03,
        f"amortised {e2.amort(t['CR']['reads'], 2000):.2f} < 20; miss {t['CR']['m1']:.4f} <= 0.03 (P amortised "
        f"{e2.amort(t['P']['reads'], 2000):.2f})") for g, t in T.items()})
    hyp("C-H5 (secondary) validity, arm R", {g: (S[g]["R", "P"]["m1"] <= ALPHA + 2 * S[g]["R", "P"]["se"],
        f"P miss {S[g]['R', 'P']['m1']:.4f} vs {ALPHA + 2 * S[g]['R', 'P']['se']:.4f}") for g in towers})
    det = {}
    for g, t in T.items():
        r = t["M"]
        j = [k for k in ("O1", "O2", "O3") if r["share_" + k] >= 0.05]
        det[g] = (all(r["m1_" + k] <= 0.13 for k in j), f"judged bins " + ", ".join(
            f"{k} {r['m1_' + k]:.4f}" for k in j) + f"; readings {r['reads']:.2f} (MARG {t['MARG']['reads']:.2f})")
    hyp("C-H6 (secondary) per-observable-bin control", det)

    p = {k: 0.0 for k in ok}
    L += ["", "One-sided bootstrap p-values (arm T), larger over towers, Holm over the three:"]
    for g in towers:
        b = Bt[g]
        pp = {"C-H1": pval(b["T", "P"]["m1"] >= 0.04), "C-H2": pval(b["T", "F8"]["m1"] >= b["T", "C8"]["m1"]),
              "C-H3": max(pval(b["T", "P"]["reads"] >= 20), pval(b["T", "P"]["m1"] >= b["T", "C4"]["m1"] + 0.02))}
        L.append(f"  {g}: " + ", ".join(f"{k} {v:.4f}" for k, v in pp.items()))
        p = {k: max(p[k], pp[k]) for k in p}
    run = 0.0
    for i, k in enumerate(sorted(p, key=p.get)):
        run = max(run, min(1.0, (3 - i) * p[k]))
        verdict = ("CONFIRMED" if run <= 0.05 else "PASSED, NOT STATISTICALLY ESTABLISHED") if ok[k] else "FAILED"
        L.append(f"  {k}: raw p {p[k]:.4f}, Holm p {run:.4f} -> {verdict if mode == 'final' else 'dry run'}")
    return "\n".join(L) + "\n"


def frame(RS):
    fr = []
    for R in RS:
        for (arm, m), X in R["A"].items():
            s, d = np.nonzero(X[:, :, 0])
            f = pd.DataFrame(X[s, d], columns=COLS)
            for j, k in enumerate(("K_O3", "K_O2", "K_O1")):
                f.insert(0, k, R["Ks"][arm, m][s, 2 - j])
            for k, v in (("drive", R["drives"][d]), ("draw", s), ("method", m), ("arm", arm), ("tower", R["g"])):
                f.insert(0, k, v)
            fr.append(f)
    return pd.concat(fr, ignore_index=True)


# ------------------------------------------------------------------ checks
def self_check():
    e1.self_check()
    e2.self_check()
    e5.self_check()
    P, bad, keep = clean(np.array([[1.0, np.nan, 0.0, 3.0] * 16, [2.0, 1, 1, 1] * 16, [np.nan] * 60 + [1.0] * 4]))
    assert P[0, :4].tolist() == [1, 1, 1, 3] and bad.tolist() == [True, False, True] and keep.tolist() == [True, True, False]
    assert tsec("01:02:03-500000") == 3723.5
    # synthetic College Ave folder: values, order, label and the filled value survive the loader
    rng = np.random.default_rng(0)
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / CA_CSV[32]
        (f.parent / "unit1/mmWave_data").mkdir(parents=True)
        Q = rng.random((200, 64)) + 0.1
        lines = []
        for i, q in enumerate(Q):
            name = f"./unit1/mmWave_data/p_{i}.txt"
            (f.parent / name).write_text("\n".join("nan" if (i, j) == (5, 3) else repr(float(v)) for j, v in enumerate(q)))
            lines.append((name, int(np.argmax(q)) + 1, f"01:{i // 60:02d}:{i % 60:02d}-000", 1 + i // 50))
        pd.DataFrame(lines, columns=["unit1_pwr_60ghz", "unit1_beam", "time_stamp", "seq_index"]).to_csv(f, index=False)
        p, seq, bad, info = ca_scenario(32, Path(td), expect=False)
        Q[5, 3] = np.delete(Q[5], 3).min()
        assert np.array_equal(p, Q) and info["beam1"] >= 0.99 and info["drives"] == 4 and bad.sum() == 1


def frozen():
    """The one-shot run needs committed code and protocol, and no earlier results."""
    files = ["BM/E4/e4.py", "BM/E4/PROTOCOL.md", "BM/E1/e1.py", "BM/E2/e2.py", "BM/E5/e5.py", "Week3/calibrate.py",
             "Week12/baselines.py", "Week10/strata.py", "Week6/difficulty.py"]
    for f in files:
        subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=ROOT, check=True, capture_output=True)
    if subprocess.run(["git", "status", "--porcelain", "--"] + files, cwd=ROOT, check=True, capture_output=True, text=True).stdout:
        raise RuntimeError("code or protocol differs from the commit")
    if (HERE / "summary.txt").exists() or (HERE / "results.csv.gz").exists():
        raise RuntimeError("E4 results already exist: the run is one-shot")
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def main():
    modes = [m for m in ("dry", "check", "final") if f"--{m}" in sys.argv]
    if len(modes) != 1 or e1.SMOKE:
        raise SystemExit("use exactly one of --dry, --check, --final")
    mode, t0 = modes[0], time.time()
    commit = "dry" if mode == "dry" else frozen()
    self_check()
    if mode != "dry":  # protocol section 2: all data checks finish before any method runs
        for g in CA_TOWERS:
            print("CHECK", describe(g, ca_tower(g)), flush=True)
        if mode == "check":
            return
    targets = tuple(CA_TOWERS) if mode == "final" else DEV
    with ProcessPoolExecutor(max_workers=3, mp_context=get_context("spawn")) as ex:
        RS = list(ex.map(run_target, targets, [mode] * len(targets)))
    out = HERE if mode == "final" else HERE / "dry"
    out.mkdir(exist_ok=True)
    frame(RS).to_csv(out / "results.csv.gz", index=False)
    text = report(RS, mode) + f"\nCode commit {commit}. Runtime {time.time() - t0:.0f} s.\n"
    (out / "summary.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()

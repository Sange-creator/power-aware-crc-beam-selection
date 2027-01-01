"""Review 4, S8: borrowed fixed K against locally calibrated K over E9's 60 learners. EXPLORATORY.
Run: python3 BM/REVIEW4/calib.py"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
d = pd.read_csv(HERE.parent / "E9" / "results.csv.gz")
L = ["Review 4 S8. EXPLORATORY, MEASURED dev data. Medians over learners; K limited to 1-12."]
for arm in ("R", "T"):
    x = d[(d.arm == arm) & ~d.learner.str.startswith("LOCAL")]
    M = x[x.rule == "fixed"].pivot_table(index=["learner", "k"], columns="tower", values="miss")
    base = x[x.rule == "fixed"].drop_duplicates(["learner", "k"]).set_index(["learner", "k"]).reads
    C = x[x.rule == "calibrated"].pivot_table(index="learner", columns="tower", values=["miss", "reads"])
    for aug in ("all", "no augmentation", "augmented"):
        for g in "ABE":
            o, bm, br, cm, cr, none = [h for h in "ABE" if h != g], [], [], [], [], 0
            for n in C.index:
                isaug = "aug" in n or n.startswith(("PEAK", "SIM"))
                if (aug == "augmented") != isaug and aug != "all":
                    continue
                ok = M.loc[n][(M.loc[n][o] <= 0.02).all(axis=1)]
                cm.append(C.loc[n, ("miss", g)]), cr.append(C.loc[n, ("reads", g)])
                if ok.empty:
                    none += 1
                    continue
                k = ok.index.min()
                bm.append(M.loc[(n, k), g]), br.append(base[(n, k)])
            bm, cm = np.array(bm), np.array(cm)
            L.append(f"arm {arm} {g} {aug}: borrowed K miss > 0.02 for {(bm > .02).sum()} of {len(bm)} learners, > 0.04 for {(bm > .04).sum()} "
                     f"(median {np.median(bm):.4f}, worst {bm.max():.4f}, readings {np.median(br):.1f}; {none} had no K up to 12) | calibrated: miss > 0.02 for {(cm > .02).sum()} of {len(cm)}, "
                     f"> 0.025 for {(cm > .025).sum()} (median {np.median(cm):.4f}, worst {cm.max():.4f}, readings {np.median(cr):.1f})")
(HERE / "calib.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))

"""MEASURED. PROTOCOL.md part d. python3 alllags.py"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import lag as K

K.FIX.clear()
K.FIX.update({2: -4, 3: -6, 4: 1, 7: -1, 5: -5, 8: -4, 9: -2, 32: 1, 34: 3})  # audit.txt; also set in every worker


def job(a):
    assert len(K.FIX) == 9
    return K.job(a)


if __name__ == "__main__":
    L = ["MEASURED, sensitivity: best lag removed in all scenarios"]
    with ProcessPoolExecutor(4) as ex:
        for kind, look, riv, names in (("split", 6, list(K.Q.RIVALS), K.Q.N), ("roll1", 0, [2, 3], K.W.N), ("roll0", 0, [2, 3], K.W.N)):
            safe = short = 0
            for s, v in K.SITE.items():
                D = [np.array(list(ex.map(job, [(kind, t, i) for i in range(30 if kind != "split" and t == "H" else 100)], chunksize=5))) for t in v]
                if kind == "split":
                    z = np.mean(D, 0)
                    mi, rd, se = z[..., 0].mean(0), z[..., 1].mean(0), z[..., 0].std(0) / 10
                else:
                    mi, rd = (np.mean([x[..., j].mean((0, 1)) for x in D], 0) for j in (0, 1))
                    se = np.sqrt(np.sum([x[..., 0].mean(0).var(0, ddof=1) / x.shape[1] for x in D], 0)) / len(v)
                ok = mi <= K.A + 2 * se
                j = min([i for i in riv if ok[i]], key=lambda i: rd[i])
                sv = 1 - rd[look] / rd[j]
                safe, short = safe + ok[look], short + (ok[look] and sv >= .1)
                L.append(f"   {s}: Lookup {rd[look]:.1f} ({mi[look]:.3f}{'' if ok[look] else ' OVER'}), {names[j]} {rd[j]:.1f}, saving {sv:+.1%}")
            L.append(f"{kind}: Lookup within the limit at {safe} of 6, and at least 10% shorter at {short} of 6")
    (K.H / "rerun_alllags.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

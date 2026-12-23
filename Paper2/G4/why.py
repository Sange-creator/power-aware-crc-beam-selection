"""SIMULATED, exploratory. Does RayNet fit its training cities, and does it use the local sweeps?"""
import numpy as np
import torch
import s1
import models as M

if __name__ == "__main__":
    nets = {}
    for n in ("RayNet", "RayNet-nomap"):
        nets[n] = s1.make(n)
        nets[n].load_state_dict(torch.load(s1.CK / f"s1_{n}.pt", weights_only=True))
        nets[n].to(M.DEV).eval()
    for part, cs in (("train", s1.TRAIN[::2]), ("dev", s1.DEVC)):
        R = {}
        for t in [M.load(c, i) for c in cs for i in range(3)]:
            for c, ca, te in s1.splits(t, 9, 2):
                q = np.r_[ca, te]
                Y, P, l = t["Y"][q], t["P"][q], t["los"][q]
                ent = -(Y * np.log(Y + 1e-9)).sum(1)
                for nc in (0, 25):
                    lk = s1.hr.lookup(t["xy"][c], t["P"][c], t["xy"][q])
                    Z = {n: M.predict(m, t, q, c[:nc]) for n, m in nets.items()}
                    Z["lookup"] = 5 * np.log10(np.maximum(lk, 1e-3))
                    for n, z in Z.items():
                        z = z - z.max(1, keepdims=True)
                        lp = z - np.log(np.exp(z).sum(1, keepdims=True))
                        good = P[np.arange(len(q)), z.argmax(1)] >= P.max(1) * 10 ** -.1
                        kl = -(Y * lp).sum(1) - ent
                        R.setdefault((n, nc), []).append([kl[l].mean() if l.any() else np.nan, kl[~l].mean(), good[l].mean() if l.any() else np.nan, good[~l].mean()])
        for k, v in R.items():
            print(part, k, "KL LoS %.2f NLoS %.2f | first pick within 1 dB LoS %.2f NLoS %.2f" % tuple(np.nanmean(v, 0)))

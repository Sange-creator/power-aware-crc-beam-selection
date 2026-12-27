"""Part B for the networks in one batched pass: same inputs as stress.play, but the served beam is kept, so labels need no second search. python3 fast_b.py <model> [check]"""
import sys
import time

import numpy as np
import torch

import stress
from stress import CITIES, H, g30, noisy_context, read  # noqa: F401
from net import DEV, K, NC

T, B = 72, 4


def play(net, t, U, cx, q, V, s):
    f = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32, device=DEV)  # noqa: E731
    n, m = q.shape
    a = np.arcsin(np.clip(t["ul"], -1, 1))
    b = dict(r=f(t["r"][q]), ang=f(a[q]), cr=f(t["r"][cx]), cang=f(a[cx]), cd=f(np.stack([u["dB"][c] for u, c in zip(U, cx)])), cpk=f(np.stack([u["pk"][c] for u, c in zip(U, cx)])),
             m=torch.ones(n, NC, device=DEV), noise=torch.full((n,), float(s), device=DEV))
    V, seen, P, S = f(V), torch.zeros((n, m, K), dtype=torch.bool, device=DEV), [], []
    with torch.no_grad():
        for i in range(0, T + 1, B):
            b["obs"], b["val"] = seen.float(), V * seen
            z, e, y = net(b)
            if i:
                P.append(torch.softmax(y, -1).argmax(-1)), S.append(torch.sigmoid(e))
            y = torch.softmax(torch.where(seen, -1e9, z), -1)
            seen.scatter_(2, torch.where(seen, -1., y).topk(B, -1)[1], True)
    return torch.stack(P, -1).cpu().numpy(), torch.stack(S, -1).cpu().numpy()


if __name__ == "__main__":
    m, t0 = sys.argv[1], time.time()
    net, = g30.nets([m])
    for s in (.5, 1.):
        for ci in range(5):
            for tw in range(3):
                t, cx, q, db, V = g30.inputs(ci, tw, s)
                pk = t["pk"][q].astype(float)
                U = [noisy_context(t, cx[j], s, np.random.default_rng([52, ci, tw, j])) for j in range(8)]
                R = [read(db[j].astype(float), pk[j], s, np.random.default_rng([53, ci, tw, j])) for j in range(8)]
                R = np.stack([(r - r.max(1, keepdims=True)).astype(np.float32) for r in R])
                pick, p = [np.concatenate(x) for x in zip(*[play(net, t, U[j:j + 4], cx[j:j + 4], q[j:j + 4], V[j:j + 4], s) for j in (0, 4)])]
                ok, lab = [np.take_along_axis(x, pick, 2) >= -1 for x in (db, R)]
                f = H / f"trace_B_{m}_{ci}_{tw}_{s}.npz"
                if "check" in sys.argv:
                    z = np.load(f)
                    print(ci, tw, "outcome equal", (z["ok"] == ok).mean(), "label equal", (z["label"] == lab).mean(), "chance differs by", np.abs(z["p"] - p).max(), f"{time.time() - t0:.0f} s", flush=True)
                    if tw == 1:
                        sys.exit()
                else:
                    np.savez(f, ok=ok, p=p, label=lab)
        print("B", m, s, s, f"{time.time() - t0:.0f} s", flush=True)

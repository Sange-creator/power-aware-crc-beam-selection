"""The network of ../G30/net.py for 64 beams over 90 degrees: only the sizes change."""
import types
from pathlib import Path

s = (Path(__file__).resolve().parents[1] / "G30/net.py").read_text()
for a, b in (("K, NC = 256, 25", "K, NC = 64, 25"), ("120 / (K - 1)", "90 / (K - 1)"), ("torch.linspace(-60, 60, K)", "torch.linspace(-45, 45, K)"), ("L=32", "L=8")):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
m = types.ModuleType("g30net64")
exec(compile(s, "net64", "exec"), m.__dict__)
Search, DEV = m.Search, m.DEV


def play(N, t, batch=1, T=48, nc=25):
    """Average of the networks N on one task: success and miss chance after each round (user x round)."""
    import numpy as np
    import torch
    f = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32, device=DEV)  # noqa: E731
    n, c = len(t["r"]), len(t["cr"])
    pad = lambda x: np.concatenate([x, np.zeros((25 - c, *x.shape[1:]), np.float32)])  # noqa: E731
    pk = t["cV"].max(1) if c else np.zeros(0)
    b = dict(r=f(t["r"])[None], ang=f(np.radians(t["a"]))[None], cr=f(pad(t["cr"]))[None], cang=f(np.radians(pad(t["ca"])))[None], cd=f(pad(t["cV"] - pk[:, None]))[None],
             cpk=f(pad(pk))[None], m=(torch.arange(25, device=DEV) < c).float()[None], noise=torch.zeros(1, device=DEV))
    D, V, read, ok, sc = f(t["dB"])[None], f(t["V"])[None], torch.zeros((1, n, 64), dtype=torch.bool, device=DEV), [], []
    with torch.no_grad():
        for i in range(0, T + 1, batch):
            b["obs"], b["val"] = read.float(), V * read
            o = [g(b) for g in N]
            if i:
                y = torch.stack([torch.softmax(x[2], -1) for x in o]).mean(0)
                ok.append(D.gather(2, y.argmax(-1, keepdim=True))[0, :, 0] >= -1)
                sc.append(torch.stack([torch.sigmoid(x[1]) for x in o]).mean(0)[0])
            y = torch.stack([torch.softmax(torch.where(read, -1e9, x[0]), -1) for x in o]).mean(0)
            read.scatter_(2, torch.where(read, -1., y).topk(batch, -1)[1], True)
    return torch.stack(ok, -1).cpu().numpy(), torch.stack(sc, -1).cpu().numpy()


def nets(names):
    import torch
    o = []
    for n in names:
        o.append(Search())
        o[-1].load_state_dict(torch.load(Path(__file__).resolve().parents[2] / f"Sim/out/g28_models/{n}.pt", weights_only=True))
        o[-1].to(DEV).eval()
    return o

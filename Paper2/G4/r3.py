"""SIMULATED. Round 3: averages of three seeds, dev cities. python3 r3.py"""
import torch
import s1
import models as M


class Mean(torch.nn.Module):
    def __init__(self, nets):
        super().__init__()
        self.nets = torch.nn.ModuleList(nets)

    def forward(self, b):
        return sum(torch.log_softmax(n(b), -1) for n in self.nets) / len(self.nets)


if __name__ == "__main__":
    N = {}
    for m in ("Ray2", "Ray2-climb", "Ray2-nomap"):
        for s in (0, 1, 2):
            f = "Ray2" if (m, s) == ("Ray2", 0) else f"{m}@{s}"
            N[f"{m}@{s}"] = s1.make(m)
            N[f"{m}@{s}"].load_state_dict(torch.load(s1.CK / f"s1_{f}.pt", weights_only=True))
            N[f"{m}@{s}"].to(M.DEV).eval()
    g = lambda *k: Mean([v for n, v in N.items() if n.split("@")[0] in k]).eval()  # noqa: E731
    N |= {"Ray E-ce": g("Ray2"), "Ray E-climb": g("Ray2-climb"), "Ray E-nomap": g("Ray2-nomap"), "Ray E-six": g("Ray2", "Ray2-climb")}
    r, cap = s1.evaluate(s1.DEVC, N, n=20)
    L = ["Round 3, dev cities. SIMULATED."] + s1.show(r, s1.DEVC)
    (s1.H / "r3.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))

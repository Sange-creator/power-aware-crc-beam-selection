"""SIMULATED. Descriptive: S2 readings per tower, 25 and 6 sweeps (same splits as the gate)."""
import s1
import s2

if __name__ == "__main__":
    r, _ = s1.evaluate(s1.VAL, {"Ray2 average": s2.group("Ray2", 15)}, n=100, cap=s2.CAP, seed=2)
    for nc in (6, 25):
        for c in s1.VAL:
            for i in range(3):
                print(nc, c, i, *(f"{k} {r[(c, i), k, nc][:, 1].mean():.1f} ({r[(c, i), k, nc][:, 0].mean():.3f})" for k in ("Hybrid", "Ray2 average")), f"free {r[(c, i), 'Free search', -1][:, 1].mean():.1f}")

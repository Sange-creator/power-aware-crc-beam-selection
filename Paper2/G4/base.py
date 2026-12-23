"""SIMULATED. Rules without training, dev cities."""
import s1

if __name__ == "__main__":
    r, cap = s1.evaluate(s1.DEVC, {}, n=20)
    print("cap", cap)
    print("\n".join(s1.show(r, s1.DEVC)))

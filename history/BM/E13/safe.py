"""Pickle loader for untrusted files: plain containers and numpy arrays only, everything else raises."""
import pickle
from pathlib import Path

RAW = Path(__file__).resolve().parents[2] / "data/northeastern5g/raw"
OK = {(m, n) for m in ("numpy.core.multiarray", "numpy._core.multiarray") for n in ("scalar", "_reconstruct")} | {
    ("numpy", "dtype"), ("numpy", "ndarray"), ("collections", "defaultdict"), ("collections", "OrderedDict"), ("builtins", "list"), ("builtins", "dict"), ("builtins", "set"), ("builtins", "int")}


class Safe(pickle.Unpickler):
    def find_class(self, m, n):
        if (m, n) not in OK:
            raise pickle.UnpicklingError(f"blocked: {m}.{n}")
        return super().find_class(m, n)


def load(name):
    with open(RAW / name, "rb") as f:
        return Safe(f).load()

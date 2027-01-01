"""Packs everything the main simulated result needs but git does not hold. Unzip it over a fresh clone. python3 reviewer/unseen/pack.py"""
import hashlib
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/unseen_city_artifacts.zip"  # data/ is not in git


def main():
    F = [ROOT / x.split()[1] for x in (ROOT / "Paper2/G31/FROZEN").read_text().splitlines()]
    F += [f.with_name(f.name.replace("gps3", "")) for f in F if f.name.endswith("gps3.npz")]  # the tower list reads these
    F += sorted((ROOT / "Paper2/G31").glob("trace_*.npz"))
    git = set(subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines())
    dirty = set(subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines())
    N = [str(f.relative_to(ROOT)) for f in F]
    N = [n for n in N if n not in git or n in dirty]
    OUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED) as z:
        for n in N:
            z.write(ROOT / n, n)
        z.writestr("ARTIFACTS.sha256", "".join(f"{hashlib.sha256((ROOT / n).read_bytes()).hexdigest()}  {n}\n" for n in N))
    print(len(N), "files", f"{OUT.stat().st_size / 1e6:.0f} MB", OUT, hashlib.sha256(OUT.read_bytes()).hexdigest())
    print("not in git, or changed since the last commit, and small enough for git:", *[n for n in N if "trace_" not in n and "deepmimo" not in n], sep="\n  ")


if __name__ == "__main__":
    main()

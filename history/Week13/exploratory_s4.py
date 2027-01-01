"""EXPLORATORY (written after Week 13 H2 failed). Not pre-registered; development sites only.
Hypothesised cause: with n = 9 calibration sweeps, any calibration request whose search fails even with all
K coarse beams gives an infinite cutoff -> full 64-beam sweep. Structures chosen on source (huge n) ignore this.
Here the structure grid is restricted to s = 4 (K-failure 0-1.5%), everything else unchanged.
Run: python3 Week13/exploratory_s4.py
"""
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cs", HERE / "conf_search.py")
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
cs.STRUCTS = [(4, 1), (4, 2)]
cs.HERE = HERE / "exploratory_s4"
cs.main()

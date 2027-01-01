"""Re-evaluate from the archived SIMULATED feature files in a clean scratch tree."""
from pathlib import Path
import tempfile,shutil,sys,hashlib,subprocess
import pandas as pd
D=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Run without -O')
root=D.parent
for line in (root/'SHA256SUMS').read_text().splitlines():
    h,path=line.split('  ',1)
    if hashlib.sha256((root/path).read_bytes()).hexdigest()!=h:raise ValueError(path)
with tempfile.TemporaryDirectory() as td:
    copy=Path(td)/'replay'
    shutil.copytree(root,copy,ignore=shutil.ignore_patterns('INPUTS','results.csv.gz','account.csv'))
    for script in ['Week16/test_search.py','Week18/confirm.py','Week18/account.py']:
        subprocess.run([sys.executable,script],cwd=copy,check=True)
    for f in ['results.csv.gz','account.csv']:
        pd.testing.assert_frame_equal(pd.read_csv(D/f),pd.read_csv(copy/'Week18'/f),rtol=1e-10,atol=1e-12)
    if (D/'INPUTS').read_bytes()!=(copy/'Week18/INPUTS').read_bytes():raise ValueError('feature hash mismatch')
    print('PASS: all 1200 split-method rows, accounting and input hashes')

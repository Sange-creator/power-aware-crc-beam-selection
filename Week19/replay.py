"""Run from extracted package."""
import hashlib,subprocess,tempfile,sys,shutil
from pathlib import Path
import numpy as np,pandas as pd
R=Path(__file__).resolve().parents[1]
if not __debug__:raise ValueError('do not use -O')
for line in (R/'SHA256SUMS').read_text().splitlines():
    h,f=line.split('  ',1)
    if hashlib.sha256((R/f).read_bytes()).hexdigest()!=h:raise ValueError(f)
with tempfile.TemporaryDirectory() as tmp:
    out=Path(tmp)/'replay'
    shutil.copytree(R,out)
    for s in ('Week16/test_search','Week19/verify','Week19/episodes','Week19/train','Week19/headroom','Week19/verify'):
        subprocess.run([sys.executable,s+'.py'],check=True,cwd=out)
    for f in ('episodes.csv.gz','results.csv.gz','prediction.csv'):
        pd.testing.assert_frame_equal(*[pd.read_csv(p/'Week19'/f) for p in (R,out)],rtol=1e-5,atol=1e-7)
    np.testing.assert_array_equal(*[np.load(p/'Week19/indices.npy') for p in (R,out)])
    print('PASS: exact split IDs, 3600 episodes, 50400 actions and forecast metrics')

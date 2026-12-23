"""Verify release, run in private scratch space, compare against original rows."""
import sys, tempfile,subprocess,hashlib,shutil
from pathlib import Path
import pandas as pd
D=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Use standard Python without -O')
for line in (D/'SHA256SUMS').read_text().splitlines():
    h,name=line.split('  ',1)
    if hashlib.sha256((D/name).read_bytes()).hexdigest()!=h:raise ValueError(name)
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)/'audit'
    shutil.copytree(D,root)
    if len(sys.argv)>1:
        dest=root/'Week1/data/Gathered_data_DEV'
        dest.parent.mkdir(parents=True)
        dest.symlink_to(Path(sys.argv[1]).resolve())
    def run(script):
        subprocess.run([sys.executable,str(root/script)],cwd=root,check=True)
    for week,script in [('Week15','adjust'),('Week16','run'),('Week17','refit')]:
        run(f'{week}/summary.py')
        if week=='Week17' and len(sys.argv)==1:
            print('Measured refit skipped. Pass the Gathered_data_DEV path.')
            continue
        if week=='Week16':run('Week16/test_search.py')
        run(f'{week}/{script}.py')
        a,b=[pd.read_csv(r/week/'results.csv.gz') for r in [D,root]]
        pd.testing.assert_frame_equal(a,b,check_exact=False,rtol=1e-6,atol=1e-7)
        print(week,'PASS',len(a),'rows')

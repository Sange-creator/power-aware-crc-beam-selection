"""Rebuild both analyses in a temporary directory; compare rows and input digests."""
from pathlib import Path
import numpy as np,pandas as pd, tempfile,sys,subprocess,shutil,hashlib,re
D=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else D.parents[1]/'history/Week1/data/Gathered_data_DEV'
if not __debug__:raise RuntimeError('Use Python without -O')
for line in (D/'INPUTS').read_text().splitlines():
    key,name=line.split('  ',1)
    assert hashlib.sha256((src/name).read_bytes()).hexdigest()==key,name
with tempfile.TemporaryDirectory() as tmp:
    for script in ['analyse.py','sensitivity.py','plot.py']:
        shutil.copy(D/script,tmp)
        subprocess.run([sys.executable,script,str(src)],cwd=tmp,check=True,stdout=subprocess.DEVNULL)
    for name in ['results.csv.gz','pairs.csv','sensitivity.csv.gz','influence.csv','paired.csv']:
        data=pd.read_csv(D/name)
        pd.testing.assert_frame_equal(data,pd.read_csv(Path(tmp)/name),atol=1e-10,rtol=1e-10)
        print('reproduced',name,len(data))
p=pd.read_csv(D/'pairs.csv').query('radius==0.25')
q=pd.read_csv(D/'influence.csv')
r=pd.read_csv(D/'results.csv.gz')
d=pd.read_csv(D/'paired.csv')
tex=(D/'main.tex').read_text()
abstract=tex.split(r'\begin{abstract}')[1].split(r'\end{abstract}')[0]
assert 75<=len(abstract.split())<=100
print('abstract words',len(abstract.split()))
for v in p.itertuples():
    i=v.site
    move=100*q[q.site==i].gap
    line=f'{i}&{v.drives}&{v.matched}/{v.total}&{100*v.agree:.1f}&{100*v.near:.1f}&{move.min():.1f}--{move.max():.1f}'
    assert line in tex,line
    a=r[(r.site==i)&(r.M==64)]
    t=a[a.tol==1]
    b=d[(d.site==i)&(d.M==64)].iloc[0]
    line=f"{i}&{a[a.tol==0].K.mean():.2f}&{t.K.mean():.2f}&{b['0.5']:.0f}&{100*b.ties:.1f}&{t.loss.mean():.2f}"
    assert line in tex,line
print('Both manuscript tables match.')

"""Postprocessing of the registered comparisons only. No model or search selection."""
from pathlib import Path
import numpy as np,pandas as pd
D=Path(__file__).resolve().parent
df=pd.read_csv(D/'results.csv.gz')
assert len(df)==1200 and not df.duplicated(['city','tower','split','width']).any()
assert set(df.city)=={'bharatpur','butwal'} and set(df.width)=={64,256}
assert df.reads.between(1,256).all() and df.miss.between(0,1).all()
assert np.all(df.fallback==np.isinf(df.q)) and (df.loc[df.fallback,'reads']==256).all()
assert not df.loc[df.width==256,'fallback'].any()
rows=[]
for city,d in df.groupby('city'):
    assert (d.groupby(['tower','width']).size()==100).all()
    p=d.pivot(index=['tower','split'],columns='width',values='reads')
    flags=d[d.width==64].set_index(['tower','split']).fallback
    print(city, 'coarse fallback stratification (count, reads)')
    print(p.groupby(flags).agg(['count','mean']))
    for tower in ['all',0,1,2]:
        part=d if tower=='all' else d[d.tower==tower]
        m=part.groupby('width')[['reads','miss']].mean()
        a,b=m.reads[64],m.reads[256]
        result=dict(city=city,tower=tower,coarse=a,nested=b,saving=1-b/a,miss64=m.miss[64],miss256=m.miss[256],fallbacks=part.fallback.sum())
        for h in [10,100,1000]:
            result[f'coarse_{h}']=44*256+h*a
            result[f'nested_{h}']=44*256+h*b
        rows.append(result)
out=pd.DataFrame(rows)
out.to_csv(D/'account.csv',index=False)
print(out.round(5).to_string(index=False))

"""Exploratory after results. Impossible hindsight selection, never a deployable policy."""
from pathlib import Path
import pandas as pd
D=Path(__file__).resolve().parent
x=pd.read_csv(D/'episodes.csv.gz')
x['best']=x[['r64','r256']].min(axis=1)
x['perfect_event']=x.r64.where(x.fallback==0,x.r256)
print(x.groupby('fallback')[['r64','r256','best']].mean())
for k in ['best','perfect_event']:
    print(k,x[k].mean(),1-x[k].mean()/x.r256.mean())
print('number benefiting coarse',sum(x.r64<x.r256),'nested',sum(x.r64>x.r256))
d=pd.read_csv(D/'results.csv.gz')
d=d[(d.policy=='MLP')&(d.threshold==.0035)]
print(pd.crosstab(d.fallback,d.nested))
print(d.groupby(['fallback','nested']).cost.mean())

from pathlib import Path
import pandas as pd,numpy as np,re
D=Path(__file__).resolve().parent
d=pd.read_csv(D/'results.csv.gz')
assert len(d)==900 and not d.duplicated(['area','tower','split']).any()
t=d.groupby(['area','tower'],sort=False).mean()
e=t.extra.to_numpy()
print(t.to_string())
print('Infinite',d.infinite.sum(),'extra',e.mean(),'miss reduction',t['drop'].mean())
raw=(D/'original/result_gps3.txt').read_text().split('25 sweeps: Free ')[1].splitlines()
values=np.array(list(map(float,re.findall(r'\d+\.\d+',raw[0]))))
print('Free Point Lookup Hybrid Ray2 no-map US',values+e.mean())
for v in [values[0],values[3]]:
 print('savings rounding bounds',*[1-(values[4]+e.mean()+x)/(v+e.mean()-x) for x in [.05,-.05]])
a,b=[np.array(s.split(),float)+e for s in raw[3].strip()[5:].split('| Hybrid ')]
assert len(a)==len(b)==9
print('wins',sum(a<b),'corrected miss estimate',float(raw[1].split('miss ')[1][:5])-t['drop'].mean())
idx=np.random.default_rng(0).integers(0,9,(10000,9))
print('tower bootstrap descriptive',np.percentile(1-a[idx].sum(1)/b[idx].sum(1),[2.5,97.5]))
for area in t.index.levels[0]:
 k=t.index.get_level_values(0)!=area
 print('omit',area,1-a[k].sum()/b[k].sum())

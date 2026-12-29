"""Read only saved summaries and rows. Additional contrasts are post hoc."""
from pathlib import Path
import numpy as np
import pandas as pd
H=Path(__file__).resolve().parent
x=pd.read_csv(H/'results.csv.gz')
t=np.load(H.parent/'G48/table.npz')
pairs=[]
for i,g in enumerate('ABE'):
    a=np.load(H/f'{g}.npz')
    z=x.query('site==@g').groupby('split')[['length','miss_fraction','mean_loss']].mean()
    assert np.allclose(z.to_numpy()*[1,100,1],a['tuned'][:,[0,2,3]])
    for k in ('net4','oneround'):
        assert np.allclose(a[k].mean(0)[:4],t['loss_'+k][i,[5,6,3,0]]*[1,1,100,1],atol=.001)
    gap=a['net4'].reshape(100,3,-1).mean(1)-a['tuned']
    pairs.append(gap[:,7:].reshape(100,12,3)[:,:,1].mean(0))
    print(g,'network minus tuned cost at 14, mean and split 10th/90th percentiles',gap[:,5].mean(),np.quantile(gap[:,5],[.1,.9]))
print('network higher rate at 14, cases per site',(np.array(pairs)>0).sum(1))
print('rate case winners after dropping one site',[int((np.delete(pairs,i,0).mean(0)>0).sum()) for i in range(3)])
y=pd.read_csv(H.parent/'G52/results.csv.gz')
assert len(y)==1800 and not y['diff'].any()
m=y.groupby(['site','split','position','method']).median().reset_index()
v=m.pivot(index=['site','split','position'],columns='method',values='total_ms')
assert len(v)==300 and v.notna().all().all()
print('network faster in software',sum(v.neural<v.static),'of',len(v))
for method,d in m.groupby('method'):
    print(method,'software median/p95',d.total_ms.quantile([.5,.95]).values,'mean with readings',(d.total_ms+d.readings/112).mean())

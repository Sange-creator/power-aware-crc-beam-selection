from pathlib import Path
import numpy as np,pandas as pd
root=Path('data/Gathered_data_DEV')
audit=[];rows=[];splits=[]
for i in range(1,10):
 def get(k):return np.load(next(root.glob(f'scenario{i}_{k}_1-*.npy')))
 p=get('unit1_pwr_60ghz');s=get('seq_index').ravel();x=get('unit2_loc_cal' if i in (3,4,8,9) else 'unit2_loc')[:,:2];bs=get('unit1_loc')[0]
 assert p.shape==(len(s),64) and x.shape==(len(s),2) and np.isfinite(x).all() and np.isfinite(p).all() and p.min()>0
 audit.append([i,len(s),len(np.unique(s)),*bs])
 if i not in (3,7):continue
 x=(x-bs)*[111320,111320*np.cos(np.deg2rad(bs[0]))]
 for fold,test in enumerate(np.array_split(np.unique(s),5)):
  t=np.isin(s,test);a=x[~t];b=x[t];P=p[~t];Q=p[t]
  splits.extend([[i,fold,j] for j in test])
  axis=np.linalg.svd(a-a.mean(0),full_matrices=False)[2][0]
  z=a@axis
  for seed in range(30):
   rng=np.random.default_rng(seed)
   random=rng.permutation(len(a))[:25]
   start=random[0];cluster=np.argsort(abs(z-z[start]))[:25]
   far=[start];d=abs(z-z[start])
   for _ in range(24):
    j=d.argmax();far.append(j);d=np.minimum(d,abs(z-z[j]))
    d[far]=-1
   resc=list(cluster[:10]);dist=abs(z[:,None]-z[resc]).min(1)
   for _ in range(15):
    k=dist.argmax();resc.append(k);dist=np.minimum(dist,abs(z-z[k]));dist[resc]=-1
   fill=list(cluster[:10])+[k for k in rng.permutation(len(a)) if k not in cluster[:10]][:15]
   even=list(cluster[:10])
   for v in np.linspace(z.min(),z.max(),15):
    delta=abs(z-v);delta[even]=np.inf;even.append(delta.argmin())
   for n in (25,):
    for policy,idx in [('even',even),('rescue',resc),('fill',fill),('local',cluster)]:
     assert len(set(idx))==n
     D=np.linalg.norm(b[:,None]-a[idx],axis=2)
     local=P[idx]/P[idx].max(1,keepdims=True)
     nn=local[D.argmin(1)]
     for method,score in [('nearest',nn),('center',-abs(np.arange(64)-nn.argmax(1)[:,None])),('weighted',(1/(1+D**2))@local)]:
      ids=np.argsort(-score,axis=1)[:,:8]
      best=np.take_along_axis(Q,ids,1).max(1)
      loss=10*np.log10(Q.max(1)/best)
      for seq in test:
       mask=s[t]==seq
       rows.append([i,fold,seq,seed,n,policy,method,loss[mask].mean(),(loss[mask]>1).mean(),(loss[mask]==0).mean()])
pd.DataFrame(audit,columns='scenario samples sequences latitude longitude'.split()).to_csv('audit.csv',index=False)
pd.DataFrame(splits,columns=['scenario','fold','test_sequence']).to_csv('splits.csv',index=False)
df=pd.DataFrame(rows,columns='site fold seq seed n policy model db over1 hit'.split())
df.to_csv('rescue.csv.gz',index=False)
print(df.groupby(['site','n','policy','model'])[['db','over1','hit']].mean().round(3).to_string())

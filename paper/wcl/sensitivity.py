from pathlib import Path
import numpy as np,pandas as pd,hashlib,sys
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent
root=Path(sys.argv[1]) if len(sys.argv)>1 else D.parents[1]/'history/Week1/data/Gathered_data_DEV'
influence=[];rows=[];pairs=[]; hashes=[]
for i in (1,2,3,4,7):
 def get(k):
    f=next(root.glob(f'scenario{i}_{k}_1-*.npy'))
    hashes.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name)
    return np.load(f)
 p=get('unit1_pwr_60ghz')
 x=(get('unit2_loc_cal' if i in (3,4) else 'unit2_loc')[:,:2]-get('unit1_loc')[0,:2])*[111320,111320*np.cos(np.deg2rad(get('unit1_loc')[0,0]))]
 seq=get('seq_index').ravel()
 assert len(seq)==len(p)==len(x) and p.min()>0
 ids=np.unique(seq);groups=[np.flatnonzero(seq==v) for v in ids]
 for radius in [.1,.25,.5]:
    if radius!=.25:continue
    mat=np.full((len(x),len(ids)),np.nan)
    a=[]
    for j,nb in enumerate(cKDTree(x).query_ball_point(x,radius)):
        k=np.array(nb);k=k[seq[k]!=seq[j]]
        if not len(k):continue
        u,c,n=np.unique(seq[k],return_inverse=True,return_counts=True)
        w=1/(len(u)*n[c])
        b=p[k].argmax(1)
        mat[j,np.searchsorted(ids,u)]=np.bincount(c,weights=(p[j,b]>=p[j].max()*10**(-.1)).astype(float)-(b==p[j].argmax()))/n
        a.append([w@(b==p[j].argmax()),w@(p[j,b]>=p[j].max()*10**(-.1))])
    for drop in ids:
        z=mat[seq!=drop][:,ids!=drop]; z=z[np.isfinite(z).any(1)]
        influence.append([i,drop,np.nanmean(z,axis=1).mean()])
    pairs.append([i,len(ids),radius,len(x),len(a),*np.mean(a,0)])
 for r in range(500):
    g=np.random.default_rng([24,i,r]);perm=g.permutation(len(ids))
    tr=np.concatenate([groups[j] for j in perm[:len(ids)//2]])
    ev=np.array([g.choice(groups[j]) for j in perm[len(ids)//2:]])
    dist,j=cKDTree(x[tr]).query(x[ev],60);w=np.exp(-dist/1.5)
    for step in [1,4]:
        P=p[:,::step];y=P.argmax(1)
        vote=np.zeros((len(ev),P.shape[1]))
        np.add.at(vote,(np.arange(len(ev))[:,None],y[tr[j]]),w)
        if step==4:continue
        power=np.einsum('nk,nkb->nb',w,(P/P.max(1,keepdims=True))[tr[j]])
        for name,o in [('votes',np.argsort(-vote,axis=1,kind='stable')),('ties',np.lexsort((-power,-vote),axis=1)),('power',np.argsort(-power,axis=1))]:
            gap=10*np.log10(P[ev].max(1)[:,None]/np.take_along_axis(P[ev],o,1))
            for t in [0,1]:
                hit=(o==y[ev,None]) if t==0 else gap<=1
                k=hit[:9].argmax(1).max()+1
                rows.append([i,r,name,t,k,(gap[9:,:k].min(1)>1).mean()])
df=pd.DataFrame(rows,columns='site rep rank tol K miss1'.split())
df.to_csv(D/'sensitivity.csv.gz',index=False,compression={'method':'gzip','mtime':0})
print(df.groupby(['site','rank','tol'])[['K','miss1']].mean().round(4))
v=pd.DataFrame(influence,columns=['site','drive','gap'])
v.to_csv(D/'influence.csv',index=False)
print(v.groupby('site').gap.agg(['min','max']))

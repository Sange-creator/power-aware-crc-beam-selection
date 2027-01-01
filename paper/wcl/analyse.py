from pathlib import Path
import numpy as np,pandas as pd,hashlib,sys
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent
root=Path(sys.argv[1]) if len(sys.argv)>1 else D.parents[1]/'history/Week1/data/Gathered_data_DEV'
rows=[];pairs=[]; hashes=[]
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
    a=[]
    for j,nb in enumerate(cKDTree(x).query_ball_point(x,radius)):
        k=np.array(nb);k=k[seq[k]!=seq[j]]
        if not len(k):continue
        u,c,n=np.unique(seq[k],return_inverse=True,return_counts=True)
        w=1/(len(u)*n[c])
        b=p[k].argmax(1)
        a.append([w@(b==p[j].argmax()),w@(p[j,b]>=p[j].max()*10**(-.1))])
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
        o=np.argsort(-vote,axis=1,kind='stable')
        gap=10*np.log10(P[ev].max(1)[:,None]/np.take_along_axis(P[ev],o,1))
        prev=P.shape[1]
        for t in [0,.5,1,2]:
            hit=(o==y[ev,None]) if t==0 else gap<=t
            k=hit[:9].argmax(1).max()+1
            assert k<=prev and hit[:9,:k].any(1).all()
            prev=k
            rows.append([i,r,P.shape[1],t,k,len(ev)-9,1-hit[9:,:k].any(1).mean(),gap[9:,:k].min(1).mean()])
df=pd.DataFrame(rows,columns='site rep M tol K n miss loss'.split())
df.to_csv(D/'results.csv.gz',index=False,compression={'method':'gzip','mtime':0})
pd.DataFrame(pairs,columns='site drives radius total matched agree near'.split()).to_csv(D/'pairs.csv',index=False)
(D/'INPUTS').write_text('\n'.join(dict.fromkeys(hashes))+'\n')
print(df.groupby(['M','site','tol'])[['K','miss','loss']].mean().round(4))

"""SIMULATED, build paired outcomes. Predictor features never see calibration or test rows."""
from pathlib import Path
import numpy as np, pandas as pd, hashlib, sys, time
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D.parent/'Week16'),str(D.parent/'Paper2/G4')]
from s1 import splits,simple
from search import climb,order,outcomes,evaluate
groups=['kathmandu lalitpur bhaktapur dhaka','shimla rome prague paris','singapore tokyo nairobi tempe']
fold={name:i for i,g in enumerate(groups) for name in g.split()}

def features(P,xy,vis,ul):
    assert P.shape==(25,256)
    i=np.arange(25)
    best=P.max(1)
    grid=P[:,::4].argmax(1)*4
    terminal=climb(P)[i,grid]
    loss=10*np.log10(best/P[i,terminal])
    bs=P.argmax(1)
    d=np.linalg.norm(xy[:,None]-xy[None],axis=2)
    d[i,i]=np.inf
    ratios=P/best[:,None]
    out={'x_fail':(loss>1).mean(),'x_block':(vis>0).mean(),'x_angle_std':ul.std()}
    for name,a in dict(loss=loss,gap=10*np.log10(best/P[i,grid]),good=(ratios>=10**-.1).sum(1),
                       spread=(ratios>=.5).sum(1),contrast=10*np.log10(best/np.median(P,1)),
                       delta=abs(ul-np.sin(np.deg2rad(np.linspace(-60,60,256)[bs]))),
                       separation=d.min(1),distance=np.linalg.norm(xy,axis=1)).items():
        for label,v in [('mean',a.mean()),('sd',a.std()),('max',a.max())]:out['x_'+name+'_'+label]=float(v)
    return out

def generate():
    rows=[];indices=[];manifest=[]
    for city,f in fold.items():
        for i in range(3):
            path=D.parent/f'Sim/out/deepmimo/g9_{city}/g4_bs{i}gps2.npz'
            manifest.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+str(path.relative_to(D.parent)))
            with np.load(path) as z:t={k:z[k] for k in ['P','xy','vis','tile','ul']}
            for j,(c,a,b) in enumerate(splits(t,19,100)):
                q=np.r_[a,b[:94]]
                idx=np.r_[c,q]
                if len(np.unique(t['tile'][idx]))!=138:raise ValueError((city,i,j))
                indices.append(idx)
                x=features(t['P'][c].astype(float),t['xy'][c],t['vis'][c],t['ul'][c])
                P=t['P'][q].astype(float)
                rank=order(simple(t,c,q)['Hybrid'])
                tab=outcomes(P,rank,climb(P))
                row=dict(city=city,fold=f,tower=i,split=j,**x)
                for width in [64,256]:
                    cutoff,r,l=evaluate(P,rank,tab,width)
                    row.update({f'q{width}':cutoff,f'r{width}':r.mean(),f'm{width}':(l>1).mean()})
                row['fallback']=int(np.isinf(row['q64']))
                assert row['fallback']==int((~tab[2][:19,63]).sum()>=2)
                assert np.isfinite(row['q256'])
                rows.append(row)
        print(city,len(rows),flush=True)
    pd.DataFrame(rows).to_csv(D/'episodes.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    np.save(D/'indices.npy',np.array(indices,dtype=np.int32))
    (D/'INPUTS').write_text('\n'.join(manifest)+'\n')
if __name__=='__main__':
    start=time.time();generate();print('seconds',time.time()-start)

from adjust import *
from time import time
start=time()
out=[]
for name,seed in [(f'g8_newyork_{k}',3) for k in ('S','D','DO')]+[('city_9_sanfrancisco_28',2),('city_13_columbus_28',2),('g9_biratnagar',5)]:
    for i in range(3):
        f=root/f'Sim/out/deepmimo/{name}/g4_bs{i}'
        with np.load(str(f)+'gps3.npz') as z:
            p,t=z['P'].astype(float),z['tile']
        with np.load(str(f)+'.npz') as z:
            np.testing.assert_array_equal(z['tile'],t)
            np.testing.assert_array_equal(z['P'],p)
        ends=s.climb_ends(p)
        c=p[:,::4]
        ties=(c==c.max(1,keepdims=True)).sum(1)>1
        b=c.argmax(1)*4
        e=ends[np.arange(len(p)),b]
        fail=p[np.arange(len(p)),e]<p.max(1)*10**-.1
        lo=np.maximum(0,np.minimum(b,e)-1)
        hi=np.minimum(255,np.maximum(b,e)+1)
        r=64+hi-lo+1-(hi//4-(lo-1)//4)
        for j,(_,ca,te) in enumerate(s.splits({'tile':t},seed,100)):
            assert len(ca)==19 and len(te)>0 and not ties[np.r_[ca,te]].any()
            bad=fail[ca].sum()>=2
            out.append([name,i,j,int(bad),256-r[te].mean() if bad else 0,fail[te].mean() if bad else 0])
df=pd.DataFrame(out,columns='scene tower split infinite extra drop'.split())
df.to_csv(D/'history.csv.gz',index=False,compression={'method':'gzip','mtime':0})
print(df.groupby('scene')[['infinite','extra','drop']].mean())
print('seconds',time()-start)

import numpy as np
import pandas as pd
B=np.arange(64)
def center(x): return 31.5+17*x+2*np.sin(3*x)
def steer(x):
    d=x[:,None]-B
    return np.sinc(d)/np.sinc(d/64)*np.exp(1j*np.pi*63*d/64)
def scores(x,e,q,P):
    b=np.polyfit(x,e,1)
    m=e.mean()
    for _ in range(10):
        l,r=e[e<=m],e[e>m]
        if not len(l)*len(r): break
        m=(l.mean()+r.mean())/2
    a,h=(l.mean(),r.mean()) if len(l)*len(r) else (m,m)
    d=B-center(q)[:,None]
    def loss(v):
        return np.take_along_axis(P,np.argsort(v,axis=1)[:,:8],axis=1).min(1).mean()
    return np.array([loss(abs(d-np.polyval(b,q)[:,None])),loss(np.minimum(abs(d-a),abs(d-h)))])
rows=[]
for seed in range(2400,2500):
    rng=np.random.default_rng(seed)
    X=rng.uniform(-1,1,625)
    jitter=rng.normal(0,.025,625)
    phase=np.exp(2j*np.pi*rng.random(625))
    p=rng.random(625)
    noise=rng.normal(0,3,(25,64))
    for case in ['rare','noisy','curve','combined','cluster','slope','switch']:
        x=X.copy()
        if case=='cluster': x[:25]=x[:25]*.15-.8
        u=x+jitter
        sign=np.where(p<(.05 if case=='rare' else .5),-1,1)
        shift=dict(curve=8*np.sin(4*u),cluster=8*np.sin(4*u),combined=5*sign+6*u,slope=7*u).get(case,5*sign)
        power=abs(steer(center(u)+shift)+.55*phase[:,None]*steer(37-13*u))**2+1e-5
        db=10*np.log10(power)
        if case=='noisy': db[:25]+=noise
        P=(db.max(1)[:,None]-db).clip(0,20)
        for n in (10,25):
            e=db[:n].argmax(1)-center(x[:n])
            cv=[]
            for i in range(n):
                keep=np.arange(n)!=i
                cv.append(scores(x[:n][keep],e[keep],x[i:i+1],P[i:i+1]))
            a,b=np.mean(cv,0)
            L,S=scores(x[:n],e,x[25:],P[25:])
            frozen=np.take_along_axis(P[25:],np.argsort(abs(B-center(x[25:])[:,None]),axis=1)[:,:8],1).min(1).mean()
            rows.append([seed,case,n,a,b,frozen,L,S,S if b<a else L])
df=pd.DataFrame(rows,columns='seed case n cvL cvS frozen linear split chosen'.split())
df['ok']=df.chosen<=1
df.to_csv('runs.csv',index=False)
print(df.groupby(['case','n'])[['frozen','linear','split','chosen','ok']].mean().round(3))

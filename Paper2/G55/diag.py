"""Development sites only: where do the learned order and the G51 order fail? python3 diag.py"""
import json, sys
import numpy as np
import g55, g51, g37
from concurrent.futures import ProcessPoolExecutor
picks=json.load(open(g55.P2/'G51/picks.json'))
def one(g):
    m=g55.pickle.load(open(g55.H/f'm_V2_{g}.pkl','rb')); h=json.load(open(g55.H/f'h_V2_{g}.json'))['setting']
    t0=g51.G.site(g); src=g37.src(g); out=[]
    for j in range(40):
        t,w=g55.D.measured(g,src,j)
        F,u,p=g55.prepare(m,t); o=g55.greedy(p,h['c'],h['w'])
        c,ca,te,_=g37.M.split6(g,1301,j); q=np.r_[ca,te]
        ok=g51.order(t0,picks[g]['kernel'],src,c,q)
        r=np.arange(len(q))[:,None]
        f=lambda x:(t['dB'][r,x]>=-1).argmax(1)+1
        out.append(np.stack([f(o),f(ok),(t['dB']>=-1).sum(1),u[:,1],np.log(t['r']),abs(t['dB'].argmax(1)-p.argmax(1)),(t['cV'].max(1).mean())*np.ones(len(q)),np.r_[np.zeros(19),w],t0['d'][q],q]))
    return np.concatenate(out,1)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex: R=dict(zip('ABE',ex.map(one,'ABE')))
    for g,x in R.items():
        a,b=x[0],x[1]
        print(g,'first hit quantiles 50 80 90 95 99: learned',np.percentile(a,[50,80,90,95,99]),'kernel',np.percentile(b,[50,80,90,95,99]),'corr',np.corrcoef(a,b)[0,1].round(2),'mean good beams',x[2].mean().round(1))
        bad=a>12
        print('   share learned>12',bad.mean().round(3),'their kernel hit median',np.median(b[bad]),'good beams',x[2][bad].mean().round(1),'near ctx m',x[3][bad].mean().round(1),x[3][~bad].mean().round(1),'range',np.exp(x[4][bad]).mean().round(1),np.exp(x[4][~bad]).mean().round(1),'peak err beams',np.median(x[5][bad]))
        d,n=np.unique(x[8][bad],return_counts=True);k=n.argsort()[::-1][:6];print('   drives',d[k].astype(int),n[k],'of',bad.sum())
        for s in (1,2,3): # merge: learned s, kernel 1
            pass
    np.savez(g55.H/'train_diag.npz',**R)

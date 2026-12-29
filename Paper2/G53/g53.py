"""Run the G52 harness with a cached context implementation of G12 kernel."""
import sys
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'G52'))
import g52
from g52 import G,np

def cache(t,c,h,src):
    slope=G.slope(src)
    offset=np.median(t['y'][c]-slope*t['a'][c])
    theta=t['a'][c]
    radius=t['r'][c]
    b=offset+slope*theta
    prior=G.prior(src)
    y=10**(np.maximum(t['dB'][c],-30)/10*h['gam'])
    if h['sm']:
        x=np.arange(-3*h['sm'],3*h['sm']+1)
        weights=np.exp(-.5*(x/h['sm'])**2)
        y=np.stack([np.convolve(np.pad(v,3*h['sm'],mode='edge'),weights/weights.sum(),'valid') for v in y])
    ix=np.arange(64)
    cases=np.arange(len(c))[:,None]
    def predict(r,a):
        beam=offset+slope*a
        angle=(a-theta)*np.pi/180*np.minimum(r,radius)
        d=((r-radius)/h['lr'])**2+(angle/h['lt'])**2
        w=(1+d)**-h['tail'] if h['tail'] else np.exp(-d/2)
        m=prior[ix-int(np.clip(np.rint(beam),0,63))+63]**h['gam']
        score=w@y
        if h['turn']:
            o=np.clip(ix-np.round(beam-b).astype(int)[:,None],0,63)
            score+=h['turn']*(np.einsum('c,cb->b',w,y[cases,o])-score)
        return G.ranking(((score+h['n0']*m)/(w.sum()+h['n0']))[None],h['stride'])[0]
    return predict

if __name__=='__main__':
    g52.run(H,cache)

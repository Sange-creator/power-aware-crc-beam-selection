"""Create a development-only calibration cache for timing without full G37 traces."""
from pathlib import Path
import sys
import numpy as np
H=Path(__file__).resolve().parent
sys.path[:0]=[str(H.parent/d) for d in ('G36','G37')]
import g37
import g36

if __name__=='__main__':
    models,pack,D=g36.world(64)
    for g in 'ABE':
        out={}
        for j in range(10):
            t=D.measured(g,g37.src(g),j)[0]
            b,d,v=pack(t)
            b={k:(val[:,:19] if k in ('r','ang') else val) for k,val in b.items()}
            ok,p=g36.search(models[0],b,d[:,:19],v[:,:19],4,48,g36.rule(64))
            out[f'ok{j}']=ok
            out[f'p{j}']=p
        path=H.parent/f'G37/trace_net4_{g}.npz'
        if path.exists():
            with np.load(path) as original:
                for key,a in out.items():
                    assert np.allclose(a,original[key][:1,:19],atol=1e-5),key
            print(g,'matched original calibration')
        np.savez_compressed(H/f'cal_{g}.npz',**out)

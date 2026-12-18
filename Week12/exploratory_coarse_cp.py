# EXPLORATORY (dev sites only): conformal list over the 16 coarse beams, then refine +-2 around best listed one.
# Score = rank of the true coarse-argmax beam in the ranker's coarse ordering (monotone); readings = k + 4.
import sys; R="/Users/saangetamang/Documents/ChatGPT/Paper Dec 25"
sys.path.insert(0,R+"/Week6"); sys.path.insert(0,R+"/Week3")
import numpy as np, difficulty as w6
from calibrate import GROUPS, load
C=np.arange(0,64,4)
for g,ts in GROUPS.items():
  for f,c in ((6,9),(16,9)):
    miss=[];reads=[]
    for t in ts:
      xy,P,seq=load(t)
      for split in range(100):
        pool=w6.one_per_sequence(seq,np.random.default_rng(1000*t+split))
        pred=w6.profile("lookup",None,xy,P,pool[:f],pool,0)
        Pp=P[pool]; q=pred[:,C]; order=np.argsort(-q,1,kind="stable")
        ca=np.argmax(Pp[:,C],1)  # true coarse argmax index (0..15)
        S=(order==ca[:,None]).argmax(1)+1
        cal=np.arange(f,f+c); test=np.arange(f+c,len(pool))
        k=w6.quantile(S[cal],c); k=16 if np.isinf(k) else int(k)
        for i in test:
          lst=C[order[i,:k]]; b=lst[np.argmax(Pp[i,lst])]
          ref=[j for j in range(b-2,b+3) if 0<=j<64 and j%4]
          m=np.r_[lst,ref].astype(int); best=m[np.argmax(Pp[i,m])]
          miss.append(Pp[i,best]<Pp[i].max()*10**-0.1); reads.append(len(m))
    print(f"group {g} {f}+{c} lookup: coarse-conformal miss {np.mean(miss):.3f}, readings {np.mean(reads):.1f}  (coarse4: 20 readings)")

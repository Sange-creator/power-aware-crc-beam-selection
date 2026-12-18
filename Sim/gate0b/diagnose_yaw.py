# EXPLORATORY (after Gate 0b FAIL): ray-traced vs geometric best beam on scenario 2 at a good yaw (2 deg) and the rt-fitted yaw (49 deg).
import importlib.util, numpy as np
from pathlib import Path
ROOT=Path("/Users/saangetamang/Documents/ChatGPT/Paper Dec 25")
spec=importlib.util.spec_from_file_location("gate0b",ROOT/"Sim/gate0b/gate0b.py"); b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b); g=b.g
H,S=8.0,45.0
power,seq,pos,bs=g.load(2)
take=np.unique(np.linspace(0,len(power)-1,400).astype(int)); xy=g.enu(pos[take],bs)
xml,_=g.build_scene("tempe_bs12",bs,xy); p=g.trace(xml,xy,H)
for yd in (2,49):
    y=np.deg2rad(yd)
    rb=g.best_of(g.beams(p,y,S),p["valid"].any(1)); gb=g.geom_best(xy,H,y,S)
    print("yaw",yd,"agree within2",np.mean(np.abs(rb-gb)<=2).round(3),"rt -100",np.mean(rb<0).round(3),"geo -100",np.mean(gb<0).round(3))
    k=np.flatnonzero(np.abs(rb-gb)>2)[:5]
    for j in k:
        v=p["valid"][j]; print("  rx",j,"rt",rb[j],"geo",gb[j],"theta_t deg",np.rad2deg(p["theta"][j][v]).round(1),"phi",np.rad2deg(p["phi"][j][v]).round(1),"|a|dB",(20*np.log10(np.abs(p["a"][j][v])+1e-30)).round(1),"az",np.rad2deg(np.arctan2(xy[j,1],xy[j,0])).round(1))

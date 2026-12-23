"""From root run Sim/.venv/bin/python figures/geography/geometry.py. Geometry only."""
import sys,json
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'Paper2/G9'))
import build9 as b
C=b.C
C.TILES['pokhara_4']=dict(lat=28.215,lon=83.97,use='test')
data=[]
for name in ['kathmandu','pokhara_4']:
    B,z,T=b.plan(name)
    o=T[0]; x,y=o['tx'][:2]
    r=C.TILES[name];lat=float(r['lat']);lon=float(r['lon'])
    geo=[lat+y/110900,lon+x/(111320*np.cos(np.deg2rad(lat)))]
    a=o['yaw']
    c=[x+77*np.cos(a),y+77*np.sin(a)]
    region=b.shapely.box(c[0]-265,c[1]-200,c[0]+265,c[1]+200)
    shapes=[list(p.exterior.coords) for p,h in B if p.intersects(region)]
    roads=[(list(l.coords),k) for l,k in C.load(name)[1] if l.intersects(region)]
    print(name,geo,a,len(o['users']),len(shapes))
    data.append(dict(geo=geo,tx=[x,y],angle=a,center=c,users=o['users'].tolist(),buildings=shapes,roads=roads))
(D/'scene.json').write_text(json.dumps(data))

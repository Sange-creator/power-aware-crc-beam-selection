"""SIMULATED site planning only. Requires previously acquired snapshots."""
from maps import sites,verify,root,D,sys,hashlib,json
import numpy as np,shapely
sys.path.insert(0,str(root/'Paper2/G9'))
import build9 as b
original=b.heights
def heights(city,B,g):
    if sum(h is not None for _,h in B)<30:
        return [g.uniform(6,15) if h is None else h for _,h in B]
    return original(city,B,g)
b.heights=heights
def scene(city):
    verify()
    lat,lon=sites[city]
    path=root/'Sim/osm/g9'/f'{city}.json'
    if hashlib.sha256(path.read_bytes()).hexdigest()!=json.loads((D/f'{city}.json').read_text())['sha256']:
        raise ValueError(city)
    b.C.TILES[city]=dict(lat=lat,lon=lon,use='test')
    B,z,T=b.plan(city)
    disc=shapely.Point(0,0).buffer(400)
    cover=shapely.union_all([p for p,h in B if p.intersects(disc)]).intersection(disc).area/disc.area
    row=dict(city=city,buildings=len(B),heights=sum(h is not None for _,h in B),coverage=cover,users=[len(o['users']) for o in T],eligible=bool(cover>=.15 and len(T)==3))
    print(json.dumps(row),flush=True)
    return row,B,z,T
if __name__=='__main__':
    for city in sys.argv[1:] or sites:scene(city)

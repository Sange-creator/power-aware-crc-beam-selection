"""Simulated only. Plan all scenes, hash inputs and verify gates before use."""
from eligibility import scene,b,sites,root,D,sys,hashlib,json,np,shapely
import time
sys.path.insert(0,str(root/'Paper2/G4'))
import feats
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
if __name__=='__main__':
    scenes={c:scene(c) for c in sites}
    if not all(z[0]['eligible'] for z in scenes.values()):raise SystemExit('incomplete: map rule')
    jobs=[]
    for c,(_,B,z,T) in scenes.items():
        city='g18_'+c
        dest=b.OUT/city
        dest.mkdir(exist_ok=True)
        feats.CITIES[city]=city
        for i,o in enumerate(T):
            a=root/'Sim/out/g18'/f'{c}{i}'
            near=[(p,h) for (p,_),h in zip(B,z) if p.distance(shapely.Point(*o['tx'][:2]))<300]
            b.g7.scene_of(near,a)
            meta=dict(city=city,tower=i,kind='SIMULATED',tx=o['tx'].tolist(),yaw=o['yaw'],rx_height=2,positions=hashlib.sha256(o['users'].tobytes()).hexdigest(),files={f.name:digest(f) for f in sorted(a.glob('*')) if f.is_file()})
            jobs.append((meta,near,a,o,dest,B))
    with (D/'scenes.json').open('x') as f:json.dump([j[0] for j in jobs],f,indent=2)
    eligible=True
    for meta,near,a,o,d,B in jobs:
        i=meta['tower'];c=meta['city']
        print('Tracing',c,i,flush=True)
        sc=b.g7.scene_of(near,a)
        if not all(digest(a/k)==v for k,v in meta['files'].items()):raise RuntimeError('scene changed')
        P,_,los=b.g7.trace(sc,o['tx'],o['users'],o['yaw'],log=False)
        k=P.max(1)>0
        xy=(o['users']-o['tx'][:2])@b.build.rot(o['yaw'])
        np.savez(d/f'g1_bs{i}_beams.npz',power=P[k],xy=xy.astype(np.float32)[k],los=los[k].astype(int),tx_height=b.HT)
        np.save(d/f'g4_bs{i}_map.npy',b.patch(B,[h if h is not None else 9. for _,h in B],o['tx'],o['yaw']))
        print(feats.tower((c,i,'gps2')),flush=True)
        with np.load(d/f'g4_bs{i}gps2.npz') as z:
            nt=len(np.unique(z['tile'])); reachable=int((P.max(1)>np.median(P[k].max(1))*10**-2.5).sum())
            eligible &= nt>=144 and reachable>=200
            print('total, zero path, reachable, tiles, LOS, adjacent correlation, median peak/median dB',len(k),int((~k).sum()),reachable,nt,los.mean(),np.corrcoef(P[k,:-1].ravel(),P[k,1:].ravel())[0,1],np.median(10*np.log10(P[k].max(1)/np.maximum(np.median(P[k],1),1e-35))),flush=True)
    if not eligible:raise SystemExit('incomplete: tower rule')
    print('All eligible',flush=True)

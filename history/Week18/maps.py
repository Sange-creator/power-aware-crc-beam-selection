from confirm import D,root,verify
import urllib.request, urllib.parse, time, json, hashlib,sys
sites={'bharatpur':(27.683,84.433),'butwal':(27.700,83.465)}
def acquire(name,lat,lon):
    path=root/'Sim/osm/g9'/f'{name}.json'
    b=tuple(round(v,6) for v in (lat-.006,lon-.008,lat+.006,lon+.008))
    q=f'[out:json][timeout:120];(way[building]{b};relation[building]{b};way[highway]{b};);out body;>;out skel qt;'
    receipt=D/f'{name}.json'
    if path.exists():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=json.loads(receipt.read_text())['sha256']:raise ValueError('snapshot mismatch')
        return
    for host in ['overpass-api.de','overpass.kumi.systems','overpass-api.de']:
        url=f'https://{host}/api/interpreter'
        payload=urllib.parse.urlencode({'data':q}).encode()
        try:
            req=urllib.request.Request(url,data=payload,headers={'User-Agent':'university-beam-research/1.0'})
            x=urllib.request.urlopen(req,timeout=150).read()
            j=json.loads(x)
            if 'remark' in j or not j['elements']:raise ValueError(j.get('remark','empty'))
        except Exception as exc:
            print(name,host,repr(exc),flush=True);time.sleep(4);continue
        with path.open('xb') as out:out.write(x)
        meta=dict(city=name,osm='© OpenStreetMap contributors, ODbL',url=url+'?'+payload.decode(),timestamp=j['osm3s']['timestamp_osm_base'],sha256=hashlib.sha256(x).hexdigest())
        receipt.write_text(json.dumps(meta,indent=2))
        print(meta,flush=True)
        return
    raise RuntimeError('No snapshot')
if __name__=='__main__':
    verify()
    for name,coords in sites.items():acquire(name,*coords)

"""Download only FLASH RF, GPS and synchronization metadata."""
from pathlib import Path
import zipfile,requests,threading,concurrent.futures,csv,time
D=Path(__file__).resolve().parents[2]/'data/flash_boston'
import sys
raw='--raw' in sys.argv
if raw:D=D/'raw'
D.mkdir(exist_ok=True,parents=True)
url='https://repository.library.northeastern.edu/downloads/neu:bz61jz35p?datastream_id=content'
size=21709926927
if raw:
    url=url.replace('bz61jz35p','bz61jz38h')
    size=21475262311
local=threading.local()
def get(a,b):
    if not hasattr(local,'session'):local.session=requests.Session()
    for i in range(4):
        try:
            with local.session.get(url,headers={'Range':f'bytes={a}-{b}','Accept-Encoding':'identity'},timeout=35,stream=True) as r:
                if r.status_code!=206 or r.headers.get('Content-Range')!=f'bytes {a}-{b}/{size}':raise ValueError((r.status_code,r.headers.get('Content-Range')))
                data=r.content
                if len(data)!=b-a+1:raise ValueError('length')
                return data
        except Exception:
            if i==3:raise
            time.sleep(2**i)
p=D/'dir.sparse'
if not p.exists():
    data=get(21475072344 if raw else 21709699038,size-1)
    with p.open('wb') as f:f.seek(size-len(data));f.write(data)
with zipfile.ZipFile(p) as z:
    entries=z.infolist()
    groups={}
    for i,f in enumerate(entries):
        if f.filename.endswith(('/RF_data.csv',) if raw else ('/rf.npz','/gps.npz','.xlsx')):
            groups.setdefault(f.filename.rsplit('/',1)[0],[]).append(i)
    jobs=[]
    for k,ids in groups.items():
        a=entries[min(ids)].header_offset
        b=entries[max(ids)+1].header_offset-1 if max(ids)+1<len(entries) else z.start_dir-1
        assert b-a<15000000 and len(ids)==max(ids)-min(ids)+1
        jobs.append((a,b,ids))
    def fetch(job):
        a,b,ids=job
        dest=D/str(a)
        paths=[dest/Path(entries[i].filename).name for i in ids]
        import zlib
        if all(q.exists() and zlib.crc32(q.read_bytes())==entries[i].CRC for q,i in zip(paths,ids)):return
        data=get(a,b)
        with p.open('r+b') as f:f.seek(a);f.write(data)
        dest.mkdir(exist_ok=True)
        with zipfile.ZipFile(p) as reader:
            for q,i in zip(paths,ids):q.write_bytes(reader.read(entries[i].filename))
    print(len(jobs),sum(b-a+1 for a,b,_ in jobs),flush=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for n,_ in enumerate(pool.map(fetch,jobs)):
            if n%30==0:print(n,flush=True)
    with (D/'manifest.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['folder','member','crc32'])
        for a,b,ids in jobs:
            for i in ids:w.writerow([a,entries[i].filename,entries[i].CRC])

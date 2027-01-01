from pathlib import Path
import csv,zlib,numpy as np,collections,zipfile,xml.etree.ElementTree as ET
D=Path(__file__).resolve().parents[2]/'data/flash_boston'
files=collections.defaultdict(dict)
for r in csv.DictReader((D/'manifest.csv').open()):
    f=D/r['folder']/Path(r['member']).name
    assert zlib.crc32(f.read_bytes())==int(r['crc32'])
    if f.suffix=='.npz':files[r['member'].rsplit('/',1)[0]][f.stem]=f
    else:
        with zipfile.ZipFile(f) as sheet:
            t=ET.fromstring(sheet.read('xl/worksheets/sheet1.xml'))
            print('spreadsheet',r['member'],len(t.findall('.//{*}row')))
print('episodes',len(files))
counts=collections.Counter()
arr=[]; gps=[]; repeats=0
for k,paths in sorted(files.items()):
    with np.load(paths['rf'],allow_pickle=False) as a,np.load(paths['gps'],allow_pickle=False) as b:
        x=a['rf']; y=b['gps']
    assert x.shape==(len(y),64) and y.shape[1]==2
    counts[k.split('/')[1]]+=len(x)
    arr.append(x);gps.append(y);repeats+=(np.diff(y,axis=0)==0).all(axis=1).sum()
x=np.vstack(arr);y=np.vstack(gps)
print('category rows',counts,'shapes',x.shape,y.shape,'finite',np.isfinite(x).all(),np.isfinite(y).all())
print('RF range',x.min(),x.max(),'GPS range',y.min(0),y.max(0),'GPS repeated consecutive',repeats,'of',len(y)-len(files))
print('nonzero counts by sector',np.count_nonzero(x,axis=0))
n=np.count_nonzero(x,axis=1)
print('nonzero per row min/median/max',n.min(),np.median(n),n.max(),'all 34',sum(n==34),'empty',sum(n==0))
print('episodes per category',collections.Counter(k.split('/')[1] for k in files))
nominal=list(range(1,32))+[61,62,63]
print('nonzero at all nominal IDs',np.count_nonzero((x[:,nominal]!=0).all(1)))
print('rows with nonzero outside nominal IDs',np.count_nonzero((x[:,sorted(set(range(64))-set(nominal))]!=0).any(1)))
import ast,datetime
stats=collections.Counter()
days=set()
with zipfile.ZipFile(D/'raw/dir.sparse') as z:
    print('raw RF error placeholders',sum(n.endswith('/RF_data.csv_Error.txt') for n in z.namelist()))
for r in csv.DictReader((D/'raw/manifest.csv').open()):
    f=D/'raw'/r['folder']/'RF_data.csv'
    assert zlib.crc32(f.read_bytes())==int(r['crc32'])
    stats['logs']+=1
    with f.open(encoding='utf-8-sig') as stream:
        for row in csv.DictReader(stream):
            ids=ast.literal_eval(row['all_sector']);rss=ast.literal_eval(row['all_rssi'])
            assert len(ids)==len(rss)
            stats['sweeps']+=1
            stats['duplicates']+=len(ids)!=len(set(ids))
            stats['zero_present']+=0 in rss
            stats['all_nominal']+=set(nominal)<=set(ids)
            stats['all_64']+=set(range(64))<=set(ids)
            stats['outside_nominal']+=bool(set(ids)-set(nominal))
            days.add(datetime.datetime.fromtimestamp(float(row['sweep_time_stamp']),datetime.timezone.utc).date().isoformat())
print('raw RF',stats,'UTC days',sorted(days))
print('identical adjacent RF vectors',sum(int((np.diff(a,axis=0)==0).all(1).sum()) for a in arr),'of',len(x)-len(files))
print('rows with both nominal completeness and no extra IDs',sum((n==34)&(x[:,nominal]!=0).all(1)))

"""Structural audit only. Does not apply the search policy to Boston."""
from pathlib import Path
import ast,csv,zlib,datetime
from collections import defaultdict
from beam_list import order,calibrate,serve


def rejects(fn):
    try: fn()
    except ValueError: return
    raise AssertionError('Invalid input accepted')


def toy(k):
    ids = tuple(range(1,32))+(61,62,63) if k==34 else tuple(3*i+1 for i in range(k))
    a = dict.fromkeys(ids,-5.)
    a[ids[-1]]=0.
    b = dict.fromkeys(ids,-5.)
    b[ids[-2 if k>1 else 0]]=0.
    seq=order(ids,[a,b,a])
    assert seq[0]==ids[-1]
    assert order(ids,[dict.fromkeys(ids,0)])==ids
    assert order(ids,[{i:3*v+2 for i,v in row.items()} for row in [a,b,a]])==seq
    assert calibrate(seq,[a]*18+[{}],units='dB')==seq[:1]
    assert calibrate(seq,[a]*17+[{}]*2,units='dB')==seq
    assert calibrate(seq,[],units='dB')==seq
    assert calibrate(seq,[b]*19,units='ordinal',tolerance=0)==seq[:min(k,2)]
    rejects(lambda:calibrate(seq,[a],units='ordinal'))
    rejects(lambda:order(ids,[{}]))
    rejects(lambda:serve(seq,lambda i:None))
    calls=[]
    prefix=calibrate(seq,[b]*19,units='dB')
    assert serve(prefix,lambda i:calls.append(i) or b[i])==max(ids,key=b.get)
    assert tuple(calls)==prefix
    if k>1:
        b[seq[0]]=-1.
        assert calibrate(seq,[b]*19,units='dB')==seq[:1]
    print('Synthetic API checks passed, K =',k)


def inspect_logs():
    d=Path(__file__).resolve().parents[2]/'data/flash_boston/raw'
    required=set(range(1,32))|{61,62,63}
    stats=defaultdict(list)
    with (d/'manifest.csv').open() as f:
        entries=list(csv.DictReader(f))
    assert len(entries)==len({r['member'] for r in entries})==179
    for ent in entries:
        file=d/ent['folder']/'RF_data.csv'
        assert zlib.crc32(file.read_bytes())==int(ent['crc32'])
        with file.open(encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                ids=ast.literal_eval(row['all_sector'])
                values=ast.literal_eval(row['all_rssi'])
                assert len(ids)==len(values)
                day=datetime.datetime.fromtimestamp(float(row['sweep_time_stamp']),datetime.timezone.utc).date()
                key=(ent['member'],day)
                stats['all'].append(key)
                if not required.issubset(ids):continue
                stats['coverage'].append(key)
                if required.issubset({i for i,v in zip(ids,values) if v>0}):
                    stats['positive_permissive'].append(key)
                if set(ids)!=required:continue
                stats['exact_set'].append(key)
                if len(ids)!=len(required):continue
                stats['unique_exact'].append(key)
                if min(values)>0:stats['strict'].append(key)
    assert len(stats['all'])==4511
    print('Boston raw structural counts | sweeps | episode files | UTC dates')
    for label in ['all','coverage','exact_set','unique_exact','strict','positive_permissive']:
        s=stats[label]
        print(label,len(s),len({x for x,_ in s}),len({y for _,y in s}))


    from collections import Counter
    counts=Counter(x for x,_ in stats['positive_permissive'])
    print('Most permissive positive sweeps in any six episode files',sum(sorted(counts.values(),reverse=True)[:6]))


if __name__=='__main__':
    if not __debug__: raise SystemExit('Disable Python optimization')
    for k in [1,7,34,64]:toy(k)
    inspect_logs()

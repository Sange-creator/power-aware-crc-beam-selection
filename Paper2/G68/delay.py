import csv
import gzip
import json
from pathlib import Path
import sys
import time
import numpy as np

H = Path(__file__).resolve().parent
sys.path.insert(1, str(H.parent/'G67'))
import select_level as S


def choose(model):
    best = np.inf
    pick = None
    base = S.boundaries(model.cuts, (2,2))
    for offset in (0,.05,.1,.25,.5,.75,1,1.5,2,3,4,8):
        for m in range(12,0,-1):
            limits = base.copy()
            limits[:,m:] += offset
            stats = S.measure(model.tasks, limits).mean(1)
            cost = stats[:,1].mean()
            if stats[:,0].max() <= .075 and cost < best:
                pick = (2,m,offset,limits)
                best = cost
    if pick is None:
        level = 1 if model.stats((1,1))[:,0].max() <= .075 else 0
        return level,12,0,S.boundaries(model.cuts,(level,level))
    return pick


def evaluate(tasks):
    model = S.Selection(tasks)
    for name, pair in dict(S.CONTROL,legacy=model.legacy()).items():
        yield name,pair[0],12,0,S.boundaries(model.cuts,pair)
    yield 'delay',*choose(model)


def main():
    start = time.monotonic()
    tasks = S.archive()
    results = {}
    picks = {}
    for i,city in enumerate(S.CITIES):
        a,b = i*36,(i+1)*36
        picks[city] = {}
        for name,l,m,d,limits in evaluate(tasks[:a]+tasks[b:]):
            results.setdefault(name,[]).append(S.measure(tasks[a:b],limits))
            picks[city][name] = [l,m,d]
    with gzip.open(H/'results.csv.gz','wt') as f:
        writer = csv.writer(f)
        writer.writerow(['rule','city','tower','draw','run','miss','readings','fallback'])
        for name,parts in results.items():
            values = np.concatenate(parts)
            S.record(writer,name,values)
            if name == 'fixed2':
                base = values[:,:,1].mean(1).reshape(5,-1).mean(1)
            passed = S.describe(name,values,base)
    print(picks)
    if passed:
        frozen = {name:dict(level=l, rounds=m, offset=d, thresholds=t.tolist())
                  for name,l,m,d,t in evaluate(tasks)}
        print('Development PASS', frozen['delay'])
        (H/'frozen.json').write_text(json.dumps(frozen,indent=2,allow_nan=False)+'\n')
    else:
        print('Development FAIL')
    print(time.monotonic()-start,'seconds')


if __name__ == '__main__':
    main()

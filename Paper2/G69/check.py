import csv
import gzip
import json
from pathlib import Path
import sys
import time
import torch
import numpy as np

H = Path(__file__).resolve().parent
sys.path[1:1] = [str(H.parent/d) for d in ('G36','G67')]
import select_level as S
import g36


def simulate():
    torch.set_num_threads(4)
    models,pack,D = g36.world(64)
    rule = g36.rule(64)
    print(next(models[0].parameters()).device,rule)
    for i,city in enumerate(S.CITIES):
        for tower in range(3):
            raw = D.raw(f'{city}_{tower}')
            tasks = [D.task(raw,[69,3*i+tower,j]) for j in range(12)]
            size = max(len(t['r']) for t in tasks)
            batch = []
            for t in tasks:
                ix = np.arange(size)%len(t['r'])
                batch.append(pack(t | {k:t[k][ix] for k in ('r','a','V','dB')}))
            x = {k:torch.cat([a[0][k] for a in batch]) for k in batch[0][0]}
            d,v = [torch.cat([a[j] for a in batch]) for j in (1,2)]
            ok,prob = map(np.stack,zip(*(g36.search(m,x,d,v,4,48,rule) for m in models)))
            assert np.isfinite(prob).all()
            for j,t in enumerate(tasks):
                n = len(t['r'])
                yield ok[:,j,:n],S.diagnose.scores(prob[:,j,:n])
            print(city,tower,flush=True)


def main():
    start = time.monotonic()
    frozen = json.loads((H.parent/'G68/frozen.json').read_text())
    tasks = list(simulate())
    assert len(tasks)==180
    np.savez_compressed(H/'traces.npz', **{f'{k}{i}':a for i,p in enumerate(tasks)
                                         for k,a in zip(('ok','score'),p)})
    with gzip.open(H/'results.csv.gz','wt') as f:
        writer = csv.writer(f)
        writer.writerow(['rule','city','tower','draw','run','miss','readings','fallback'])
        for name,spec in frozen.items():
            values = S.measure(tasks,np.array(spec['thresholds']))
            S.record(writer,name,values)
            city = values.mean(1).reshape(5,36,3).mean(1)
            if name=='fixed2':
                base = city[:,1]
            passed = S.describe(name,values,base)
            for c,row in zip(S.CITIES,city):
                print(name,c,*row)
            if name=='delay':
                print('PASS' if passed else 'FAIL')
    print(time.monotonic()-start,'seconds')


if __name__=='__main__':
    main()

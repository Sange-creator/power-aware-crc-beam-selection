"""Audit scale and selection, 15 G28 simulated development towers only."""
from replay import CITIES,H,digest
import data
import pandas as pd
import numpy as np

def audit():
    rows=[]
    for city in CITIES:
        for tower in range(3):
            path=data.path(city,tower,'gps3')
            orig=path.with_name(f'g1_bs{tower}_beams.npz')
            with np.load(orig) as g1:
                peak=g1['power'].astype('float64').max(1)
            with np.load(path) as g4:
                actual=float(g4['P'].min())
            floor=np.float32(np.median(peak)*10**-2.5)
            assert actual>=floor>0
            rows.append(dict(city=city,tower=tower,eligible=np.mean(peak>float(floor)),
                             difference_db=10*np.log10(actual/float(floor)),
                             floor=float(floor),minimum=actual,g1_sha256=digest(orig)))
    return pd.DataFrame(rows)

if __name__=='__main__':
    a=audit()
    a.to_csv(H/'floors.csv',index=False)
    print(a[['eligible','difference_db']].agg(['min','max']))
    print('Exact floor matches:',int((a.difference_db==0).sum()))

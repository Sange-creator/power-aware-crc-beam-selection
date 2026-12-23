import shutil,hashlib,tempfile
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)/'BeamReview'
    def copy(f,dest=None):
        p=d/(dest or f)
        p.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(R/f,p)
    for pat in ('Week15/*','Week15/original/*','Week16/*','Week17/*','Paper2/G0/*.py','Paper2/G4/*.py','Paper2/G8/*.py','Week3/calibrate.py','Week6/difficulty.py','Week10/strata.py','Week12/baselines.py','BM/E1/e1.py','BM/E8/e8.py','BM/E11/*.py','BM/E16/{e16.py,frozen.json}','BM/E17/e17.py'):
        for p in R.glob(pat):
            if p.is_file():copy(p.relative_to(R))
    for f in ['e16.py','frozen.json']:copy('BM/E16/'+f)
    for f in ('replay.py','README.md','requirements.txt'):copy('reviewer/'+f,f)
    for name in 'kathmandu lalitpur bhaktapur dhaka shimla paris rome prague singapore tokyo nairobi tempe pokhara_4 pokhara_5 pokhara_8'.split():
        target=name.startswith('pokhara')
        for i in range(3):
            rel=Path('Sim/out/deepmimo')/(('g10_' if target else 'g9_')+name)/f'g4_bs{i}gps{3 if target else 2}.npz'
            (d/rel).parent.mkdir(parents=True,exist_ok=True)
            with np.load(R/rel) as z:
                keys=['P','tile'] if target else ['P','tile','xy','vis','ul']
                np.savez_compressed(d/rel,**{k:z[k] for k in keys})
    (d/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(d))+'\n' for p in sorted(d.rglob('*')) if p.is_file()))
    shutil.make_archive(str(R/'BeamReview'),'zip',tmp,'BeamReview')

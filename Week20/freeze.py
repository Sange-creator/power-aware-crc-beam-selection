"""Private rollout inputs. Run from the original workspace. No raw measured data."""
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from importlib.metadata import version

H=Path(__file__).resolve().parent
ROOT=H.parent
G=ROOT/'Paper2/G28'
sys.path.insert(0,str(G))
import matched_audit as audit
import data

def freeze():
    sources={Path(m.__file__).resolve() for m in list(sys.modules.values())
             if getattr(m,'__file__',None) and Path(m.__file__).resolve().is_relative_to(ROOT)
             and Path(m.__file__).is_file() and Path(m.__file__).suffix=='.py'}
    sources.update(G/name for name in ('test_matched_rollouts.py','safe_stop.py','test_safe_stop.py',
            'SAFE_STOP.md','matched/PROTOCOL.md','matched/batch4/PROTOCOL.md','res_dev_v1b.npz'))
    sources.update([ROOT/'Paper2/G9/tiles.csv',H/'README.md',H/'PROTOCOL.md',H/'EXPLORATORY.md',H/'run.sh'])
    sources.update(H.glob('*.py'))
    entries=audit.audit(True)['inputs']
    for name,sha in entries.items():
        p=ROOT/name
        assert audit.hash_file(p)==sha
        sources.add(p)
    for city in data.DEV_CITIES:
        sources.add(G/f'res_count_{city}_25_0.0.npy')
        for i in range(3):
            gps=data.path(city,i,'gps3')
            sources.add(gps.with_name(f'g4_bs{i}.npz'))
            sources.add(gps.with_name(f'g1_bs{i}_beams.npz'))
    if (G/'matched/trace_audit.json').exists():
        sources.add(G/'matched/trace_audit.json')
    deps=['numpy','pandas','torch','scikit-learn','scipy','matplotlib','threadpoolctl','joblib']
    requirements=''.join(f'{n}=={version(n)}\n' for n in deps)
    with ZipFile(ROOT/'Week20-frozen.zip','w',ZIP_DEFLATED,compresslevel=2) as z:
        hashes=[]
        for p in sorted(sources):
            rel=p.relative_to(ROOT).as_posix()
            z.write(p,rel)
            hashes.append(audit.hash_file(p)+'  '+rel)
        z.writestr('rollout-requirements.txt',requirements)
        z.writestr('SHA256SUMS','\n'.join(hashes)+'\n')
    print('Frozen simulation inputs',len(sources),'files. Private use only.')

if __name__=='__main__': freeze()

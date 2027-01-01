"""Create the private scoring kit from verified cached development runs."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
import sys

H=Path(__file__).resolve().parent
ROOT=H.parent
G=ROOT/'Paper2/G28'
def kit():
    files=[p for p in H.rglob('*') if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith('.')]
    files += [G/s for s in ('safe_stop.py','test_safe_stop.py','SAFE_STOP.md','historical_score.py')]
    files += [p for p in (G/'matched').rglob('*') if p.suffix in ('.json','.npz','.md','.log')]
    assert sum(p.suffix=='.npz' for p in files)==60
    assert (G/'matched/trace_audit.json') in files
    with ZipFile(ROOT/'Week20-replay.zip','w',ZIP_DEFLATED,compresslevel=3) as z:
        hashes=[]
        for p in sorted(files):
            rel=p.relative_to(ROOT).as_posix()
            z.write(p,rel)
            hashes.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+rel)
        z.writestr('SHA256SUMS','\n'.join(hashes)+'\n')
    print('Private trace bundle',len(files),'files')
if __name__=='__main__': kit()

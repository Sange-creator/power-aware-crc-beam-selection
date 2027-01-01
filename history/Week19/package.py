from pathlib import Path
import tempfile,shutil,hashlib,numpy as np
D=Path(__file__).resolve().parent
R=D.parent
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)/'FallbackReview'
    for p in [f for f in D.iterdir() if f.is_file()]+[R/f for f in ['Week16/search.py','Week16/test_search.py','Paper2/G4/s1.py','Paper2/G4/feats.py','Paper2/G0/headroom.py','Paper2/G0/d4_check.py']]:
        dest=root/p.relative_to(R);dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(p,dest)
    for line in (D/'INPUTS').read_text().splitlines():
        digest,name=line.split('  ',1)
        if hashlib.sha256((R/name).read_bytes()).hexdigest()!=digest:raise ValueError(name)
        dest=root/name;dest.parent.mkdir(exist_ok=True,parents=True)
        with np.load(R/name) as z:np.savez_compressed(dest,**{k:z[k] for k in ['xy','P','tile','ul','vis']})
    shutil.copyfile(D/'requirements.txt',root/'requirements.txt')
    (root/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(root))+'\n' for p in sorted(root.rglob('*')) if p.is_file()))
    shutil.make_archive(str(R/'FallbackReview'),'zip',tmp,'FallbackReview')

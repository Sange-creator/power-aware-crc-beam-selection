"""Run python3 review/check.py from the checkout. Does not read site data."""
from pathlib import Path
import hashlib, os, subprocess, sys
import numpy as np
root=Path(__file__).resolve().parents[1]
os.chdir(root)
if not __debug__: raise RuntimeError("Run without -O")
def git(*args):
    return subprocess.check_output(['git',*args],text=True).strip()
files=git('ls-tree','-r','--name-only','8e0a32f').splitlines()
py=[p for p in files if p.endswith('.py')]
for p in py: compile(Path(p).read_bytes(),p,'exec')
print('compiled',len(py),'Python files from snapshot path list',sys.version.split()[0],np.__version__)
for path in ['Paper2/G9/FROZEN','Paper2/G10/APPROVED']:
    for line in Path(path).read_text().splitlines()[1:]:
        key,f=line.split()
        if not Path(f).exists():
            print('MISSING',f)
            continue
        assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==key,f
        print('verified',f)
sys.path[:0]=[str(root/'Paper2'/d) for d in ('G9','G8','G4')]
import fixed
s=fixed.s1
for a,b,c in s.splits({'tile':np.repeat(np.arange(100),3)},10,100):
    idx=np.r_[a,b,c]
    assert len(set(idx//3))==len(idx)==100
rng=np.random.default_rng(42)
ok=rng.random((100,64))>.1
expected=[next((i+1 for i in range(64) if row[i:].all()),np.inf) for row in ok]
np.testing.assert_array_equal(s.hr.kstar(ok),expected)
print('tile partitions and suffix checks passed')
P=np.ones((20,256)); P[:,2]=10
pred=np.tile(fixed.SPREAD,(20,1))
def run(P):
    return fixed.knob(P,pred,s.climb_ends(P))
miss,reads,bad=run(P)
print('isolated peak, infinite threshold:',bad,'miss:',miss.tolist(),'readings:',reads.tolist())
assert bad and miss.all() and (reads<256).all()
P[:,2]=1
miss,reads,bad=run(P)
assert not bad and not miss.any()
print('flat control passed. Regression REPRODUCED: infinite cutoff fails to ensure success.')
from reference import knob
P[:,2]=10
m,r,b=knob(P,pred,s.climb_ends(P))
assert b and not m.any() and r.tolist()==[256]
for nbad in (0,1,2,19):
    P[:]=1
    P[:nbad,2]=10
    P[-1,2]=10
    original=run(P)
    m,r,b=knob(P,pred,s.climb_ends(P))
    assert b==(nbad>=2)
    if b:
        assert not m.any() and r.tolist()==[256]
    else:
        assert np.array_equal(original[0],m) and np.array_equal(original[1],r)
print('Reference fix passed 0, 1, 2 and 19 unreachable calibration cases.')

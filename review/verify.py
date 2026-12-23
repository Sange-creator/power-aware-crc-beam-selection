"""Verify saved review artifacts and recompute Week14 totals without site access."""
import csv,gzip,hashlib,math,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for line in (root/'review/SHA256SUMS').read_text().splitlines():
    expected,path=line.split('  ',1)
    if hashlib.sha256((root/path).read_bytes()).hexdigest()!=expected:
        sys.exit('Digest mismatch: '+path)
with gzip.open(root/'Week14/results.csv.gz','rt') as f:
    rows=list(csv.DictReader(f))
if len(rows)!=300 or {(int(r['tower']),int(r['split'])) for r in rows}!={(i,j) for i in range(3) for j in range(100)}:
    sys.exit('Unexpected split keys')
if any(int(r['ties']) or int(r['test_count'])!=300 for r in rows):sys.exit('Check pairing')
extra=math.fsum(float(r['extra']) for r in rows)/300
print('verified; infinite cutoffs:',sum(r['infinite']=='True' for r in rows),'extra:',extra)
for v in (36.6,53.4):
    print('saving from rounded inputs:',format(1-(31.8+extra)/(v+extra),'.2%'))

from pathlib import Path
import shutil,hashlib,tempfile
D=Path(__file__).resolve().parent
R=D.parent
with tempfile.TemporaryDirectory() as t:
    root=Path(t)/'NepalConfirmation'
    names=[p.relative_to(R) for p in D.iterdir() if p.is_file()]
    names += [Path(line.split('  ')[1]) for line in (D/'FROZEN').read_text().splitlines()]
    names += [Path('Week16/test_search.py'),Path('reviewer/requirements.txt')]
    for c in ['bharatpur','butwal']:
        names.append(Path('Sim/osm/g9')/(c+'.json'))
        for i in range(3):names.append(Path('Sim/out/deepmimo')/('g18_'+c)/f'g4_bs{i}gps2.npz')
        for i in range(3):names.append(Path('Sim/out/deepmimo')/('g18_'+c)/f'g1_bs{i}_beams.npz')
    for name in names:
        (root/name).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(R/name,root/name)
    (root/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(root))+'\n' for p in sorted(root.rglob('*')) if p.is_file()))
    shutil.make_archive(str(R/'NepalConfirmation'),'zip',t,'NepalConfirmation')

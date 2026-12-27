from pathlib import Path
import shutil
for i in range(3):
    ref=Path(f'runs/study12/ref/m{i}')
    ref.mkdir(parents=True,exist_ok=True)
    for name in ['final.png','depth.npy']:shutil.copy2(Path(f'runs/study11/m{i}/map')/name,ref/name)
    m=Path(f'runs/study11/aligned/m{i}')
    for f in sorted(m.glob('v*')):
        out=Path('runs/study12/input')/f'm{i}_{f.name}'
        out.mkdir(exist_ok=True,parents=True)
        for name in ['final.png','depth.npy']:shutil.copy2(f/name,out/name)

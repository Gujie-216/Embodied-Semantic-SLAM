"""Use identical saved maps and learned points in the paired rerun."""
from pathlib import Path
import shutil,sys
root=Path(sys.argv[1])
for i in range(3):
    src=root/f'm{i}'
    dst=root/'aligned'/f'm{i}'
    (dst/'map').mkdir(parents=True)
    for name in ['atlas.osa','map/result.json']:
        shutil.copy2(src/name,dst/name)

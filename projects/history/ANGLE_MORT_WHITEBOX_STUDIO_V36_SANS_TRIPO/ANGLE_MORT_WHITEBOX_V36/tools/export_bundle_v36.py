from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
import json
R=Path(__file__).resolve().parents[1]
entries=[]
for f in sorted(R.rglob('*')):
 if not f.is_file():continue
 if '.git' in f.parts or '__pycache__' in f.parts or 'node_modules' in f.parts:continue
 if f.suffix=='.pyc':continue
 if f.name in ['SHA256SUMS.txt']:continue
 if 'output' in f.parts and (f.suffix=='.mp4' or f.name.startswith('V35_')):continue
 entries.append(f)
sums='\n'.join(f'{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(R).as_posix()}' for p in entries)+'\n'
(R/'SHA256SUMS.txt').write_text(sums)
entries.append(R/'SHA256SUMS.txt')
out=R.parent/'ANGLE_MORT_WHITEBOX_STUDIO_V36_SANS_TRIPO.zip'
with ZipFile(out,'w',ZIP_DEFLATED,compresslevel=7) as z:
 for p in entries:z.write(p,(Path(R.name)/p.relative_to(R)).as_posix())
print('ARCHIVE',out,'FILES',len(entries),'SIZE_MIB',round(out.stat().st_size/1048576,2))
with ZipFile(out) as z:
 assert z.testzip() is None
 names=z.namelist()
 for q in ['assets/rigs/MARVIN_PHOTO_PROXY_FACIAL_RIG_V36.glb','assets/rigs/CARLA_PHOTO_PROXY_FACIAL_RIG_V36.glb','tools/blender_import_photo_proxies_v36.py','README.md','assets-private/masters/MARVIN_MASTER_REFERENCE_V36.png']:
  assert any(x.endswith(q) for x in names),q
 print('ZIP_OK')

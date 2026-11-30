#!/usr/bin/env python3
"""Static structure audit only — not face similarity or lip sync QA."""
from pathlib import Path
import json,struct
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'assets'/'heads'/'manifest_v34.json').read_text(encoding='utf8'))
for actor,entry in DATA['actors'].items():
    src_tri=entry['sourceTriangles'];clean_tri=entry['cleanTriangles']
    assert 0<clean_tri<src_tri,actor
    print(f'{actor}: original {src_tri} triangles -> ROI {clean_tri} ({100*clean_tri/src_tri:.1f} % retained)')
    path=ROOT/'assets'/'heads'/entry['cleanFile']
    if not path.exists():print('  NOT CACHED: direct Higgsfield HTTPS reference available');continue
    with open(path,'rb') as f:
        magic,ver,size,jlen,jtype=struct.unpack('<IIIII',f.read(20))
        assert magic==0x46546c67 and ver==2 and size==path.stat().st_size and jtype==0x4e4f534a
        doc=json.loads(f.read(jlen).strip())
    tris=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives'])
    morphs=sum(len(p.get('targets',[])) for m in doc['meshes'] for p in m['primitives'])
    print('  ACTUAL triangles:',tris,'morphs:',morphs,'skins:',len(doc.get('skins',[])))
    assert tris==clean_tri,(actor,tris,clean_tri)
    assert morphs==0 and len(doc.get('skins',[]))==0
print('PASS: physical head extraction manifests remain non-rigged prototypes.')

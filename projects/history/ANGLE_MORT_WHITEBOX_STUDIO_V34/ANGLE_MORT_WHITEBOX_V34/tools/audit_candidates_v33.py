#!/usr/bin/env python3
"""Non-generative glTF 2.0 structure audit. Doesn't certify face likeness."""
import json,struct,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
manifest=json.loads((root/'assets/candidates/manifest_v33.json').read_text(encoding='utf-8'))
for actor,item in manifest['candidates'].items():
    p=root/'assets/candidates'/('MARVIN_TRIPO_CANDIDATE_V33.glb' if actor=='PERS-001' else 'CARLA_TRIPO_CANDIDATE_V33.glb')
    if not p.exists():print(actor,'NO_OFFLINE_COPY — remote CDN only');continue
    with p.open('rb') as f:
        v=f.read(20);magic,version,length,jlen,jtype=struct.unpack('<IIIII',v)
        assert magic==0x46546c67 and version==2 and length==p.stat().st_size and jtype==0x4e4f534a
        doc=json.loads(f.read(jlen).strip())
    morphs=sum(len(prim.get('targets',[])) for mesh in doc.get('meshes',[]) for prim in mesh.get('primitives',[]))
    print(actor,'MESH',len(doc.get('meshes',[])),'MORPH',morphs,'SKIN',len(doc.get('skins',[])),'TEXTURES',len(doc.get('textures',[])))
    assert morphs==0,'Unexpected candidate has face morphs: re-review needed'

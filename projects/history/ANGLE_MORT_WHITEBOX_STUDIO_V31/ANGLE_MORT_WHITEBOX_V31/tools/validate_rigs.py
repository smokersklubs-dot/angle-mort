#!/usr/bin/env python3
"""Static validation of glTF 2.0 assets shipped with the whitebox studio."""
import pathlib,json,struct,sys
import trimesh
root=pathlib.Path(__file__).resolve().parents[1]
failed=False
for name in ['MARVIN_CLAY_TECH_RIG_V31.glb','CARLA_CLAY_TECH_RIG_V31.glb']:
 p=root/'assets'/'rigs'/name
 b=p.read_bytes();magic,version,total=struct.unpack('<4sII',b[:12])
 assert magic==b'glTF' and version==2 and total==len(b)
 length,typ=struct.unpack('<I4s',b[12:20]);obj=json.loads(b[20:20+length])
 t=[x for m in obj['meshes'] for x in m.get('extras',{}).get('targetNames',[])]
 assert {'jawOpen','mouthFunnel','mouthPucker','mouthSmile','mouthClose','mouthStretch'}<=set(t)
 names={n.get('name') for n in obj['nodes']}
 assert 'Jaw' in names
 if name.startswith('MARVIN'):
  assert 'grillz_upper' in names and 'grillz_lower' in names
  jaw_idx=next(i for i,x in enumerate(obj['nodes']) if x.get('name')=='Jaw')
  lower_idx=next(i for i,x in enumerate(obj['nodes']) if x.get('name')=='grillz_lower')
  assert lower_idx in obj['nodes'][jaw_idx].get('children',[])
 scene=trimesh.load(p,force='scene')
 print(name,'VALID','meshes=',len(scene.geometry),'morph_channels=',len(t),'nodes=',len(names))

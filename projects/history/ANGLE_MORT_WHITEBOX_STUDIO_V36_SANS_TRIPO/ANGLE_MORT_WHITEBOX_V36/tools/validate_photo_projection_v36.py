#!/usr/bin/env python3
"""Audit of embedded MASTER pixels, glTF morph targets, grillz parenting and provenance."""
from __future__ import annotations
import json,pathlib,struct,hashlib,io,sys
import numpy as np
from PIL import Image
ROOT=pathlib.Path(__file__).resolve().parents[1]
MASTER={'MARVIN':('PERS-001','MARVIN_MASTER_REFERENCE_V36.png'),'CARLA':('PERS-004','CARLA_MASTER_REFERENCE_V36.png')}

def parse(p):
 raw=p.read_bytes();assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,4)[0]==2
 assert struct.unpack_from('<I',raw,8)[0]==len(raw)
 jlen=struct.unpack_from('<I',raw,12)[0];assert raw[16:20]==b'JSON'
 doc=json.loads(raw[20:20+jlen].decode().strip()); bstart=20+jlen
 assert raw[bstart+4:bstart+8]==b'BIN\x00'
 binary=raw[bstart+8:];return doc,binary

def validate(name):
 person,filename=MASTER[name]
 fn=ROOT/'assets'/'rigs'/f'{name}_PHOTO_PROXY_FACIAL_RIG_V36.glb'
 src=ROOT/'assets-private'/'masters'/filename
 assert src.is_file() and fn.is_file()
 doc,binbytes=parse(fn)
 assert doc['asset']['extras']['personId']==person
 ex=doc['asset']['extras']['masterProjectionV36']
 assert ex['id']==person and ex['singleView'] and ex['notFull3D'] and ex['notApprovedForFinalFilm']
 assert ex['sourceSHA256']==hashlib.sha256(src.read_bytes()).hexdigest()
 assert 'Tripo' not in doc['asset']['generator'] and 'local photo-projection' in doc['asset']['generator']
 assert 'KHR_materials_unlit' in doc.get('extensionsUsed',[])
 mesh=[m for m in doc['meshes'] if '_MASTER_FACE_PHOTOGRAMMETRY_PROXY_V36' in m['name']]
 assert len(mesh)==1
 m=mesh[0];assert len(m['primitives'])==1
 targets=m['primitives'][0]['targets']; names=m['extras']['targetNames']
 expected={'jawOpen','mouthFunnel','mouthPucker','mouthSmile','mouthClose','mouthStretch','mouthPress','mouthFrown'}
 assert set(names)==expected and len(targets)==8
 assert all('POSITION' in x for x in targets)
 tex=[x for x in doc['textures'] if x['name']==name+'_MASTER_IMAGE']
 assert len(tex)==1
 png=doc['images'][tex[0]['source']]['bufferView'];v=doc['bufferViews'][png]
 raw=binbytes[v['byteOffset']:v['byteOffset']+v['byteLength']]
 im=Image.open(io.BytesIO(raw)); assert im.mode=='RGBA' and im.size==(560,672)
 amin,amax=im.getchannel('A').getextrema();assert amin==0 and amax==255
 head_idx=next(i for i,n in enumerate(doc['nodes']) if n.get('name')=='Head')
 jaw_idx=next(i for i,n in enumerate(doc['nodes']) if n.get('name')=='Jaw')
 assert doc['nodes'][head_idx].get('children') and jaw_idx in doc['nodes'][head_idx]['children']
 photo_idx=next(i for i,n in enumerate(doc['nodes']) if n.get('name')=='PhotoMasterFaceShell')
 assert photo_idx in doc['nodes'][head_idx]['children']
 assert not any(doc['nodes'][x].get('name','').startswith('Locks_') for x in doc['nodes'][head_idx]['children'])
 if name=='MARVIN':
  up=next(i for i,n in enumerate(doc['nodes']) if n.get('name')=='grillz_upper')
  lo=next(i for i,n in enumerate(doc['nodes']) if n.get('name')=='grillz_lower')
  assert up in doc['nodes'][head_idx]['children']
  assert lo in doc['nodes'][jaw_idx]['children']
 else:
  assert not any(n.get('name','').startswith('grillz') for n in doc['nodes'])
 assert not any('uri' in x for x in doc.get('images',[])), 'No external textures'
 assert not any('uri' in x for x in doc.get('buffers',[])), 'No external binary buffers'
 print(f'{name}: GLB {fn.stat().st_size//1024}KB; approved source verified; 8 morphs; embedded 560x672 RGBA; jaw linked; view limited')
 return dict(name=name,bytes=fn.stat().st_size,source_sha256=ex['sourceSHA256'],channels=names,geometry='view_constrained_photo_shell',readyForCinema=False)

if __name__=='__main__':
 try:
  result=[validate(name) for name in ('MARVIN','CARLA')]
  path=ROOT/'output'/'V36_PHOTO_MASTER_QA.json';path.parent.mkdir(exist_ok=True)
  path.write_text(json.dumps({'version':'V36','status':'PASS_TECH_ONLY','independent3DLikenessValidated':False,'screenValidatedLipSync':False,'models':result},indent=2))
 except Exception as ex:
  print('VALIDATION FAILED',repr(ex));raise

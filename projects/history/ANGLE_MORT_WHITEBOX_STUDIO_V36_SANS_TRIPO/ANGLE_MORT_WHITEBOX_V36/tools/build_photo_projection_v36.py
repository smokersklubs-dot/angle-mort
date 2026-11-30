#!/usr/bin/env python3
"""Non-generative, single-view photographic likeness proxies for the approved ANGLE MORT stills.

Builds GLB 2.0 with *embedded approved portrait crops* (not image-to-3D inference), a
slightly curved depth-mesh, eight photo-mesh morph targets, and the verified V35 jaw
and Marvin grillz. Never claims a full 3D scan, rear geometry, or canonical likeness.
"""
from __future__ import annotations
import io, json, math, struct, pathlib, hashlib
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT/'assets'/'rigs'
OUT.mkdir(exist_ok=True)
SPEC = {
 'MARVIN': {'actor':'PERS-001','source':'MARVIN_MASTER_REFERENCE_V36.png',
            'base':'MARVIN_PROCEDURAL_FACIAL_RIG_V35.glb',
            'output':'MARVIN_PHOTO_PROXY_FACIAL_RIG_V36.glb',
            'crop':(190,17,371,231),'mouth':(286,155),'width':.65,'height':.75,
            'silhouette':[(193,25),(210,20),(240,17),(285,18),(316,26),(343,47),(358,85),(357,131),(340,160),(322,184),(299,209),(277,226),(250,216),(221,201),(196,186),(190,140),(191,99)]},
 'CARLA': {'actor':'PERS-004','source':'CARLA_MASTER_REFERENCE_V36.png',
           'base':'CARLA_PROCEDURAL_FACIAL_RIG_V35.glb',
           'output':'CARLA_PHOTO_PROXY_FACIAL_RIG_V36.glb',
           'crop':(77,12,310,321),'mouth':(214,210),'width':.65,'height':.82,
           'silhouette':[(82,17),(107,15),(147,17),(193,24),(224,28),(260,52),(286,79),(300,116),(307,161),(296,204),(271,236),(248,251),(236,274),(211,290),(181,286),(151,264),(120,233),(94,204),(82,157)]},
}

def parse_glb(path):
 data=path.read_bytes()
 assert data[:4]==b'glTF', path
 _,ver,size=struct.unpack_from('<4sII',data,0)
 assert ver==2 and size==len(data)
 offset=12;blocks=[]
 while offset<size:
  length,kind=struct.unpack_from('<I4s',data,offset);offset+=8
  blocks.append((kind,data[offset:offset+length]));offset+=length
 j=next(b for kind,b in blocks if kind==b'JSON')
 binbytes=next(b for kind,b in blocks if kind==b'BIN\x00')
 return json.loads(j.rstrip(b' ').decode('utf8')),bytearray(binbytes)

def gen_portrait(spec):
 im=Image.open(ROOT/'assets-private'/'masters'/spec['source']).convert('RGB')
 x0,y0,x1,y1=spec['crop']
 crop=im.crop((x0,y0,x1,y1)).resize((560,672),Image.Resampling.LANCZOS)
 # Preserve the exact photographed facial features. Alpha only fades the outer crop;
 # do NOT use colorization, face-swap, reconstruction, or other generation tools.
 w,h=crop.size
 # Hand-authored silhouette based solely on the approved original photo. It removes
 # the café sign/background and keeps the natural eyebrow/lip/skin pixels untouched.
 silhouette=Image.new('L', im.size, 0)
 ImageDraw.Draw(silhouette).polygon(spec['silhouette'],fill=255)
 silhouette=silhouette.crop((x0,y0,x1,y1)).resize((w,h),Image.Resampling.LANCZOS)
 silhouette=silhouette.filter(ImageFilter.GaussianBlur(7))
 yy,xx=np.mgrid[:h,:w]
 rr=((xx-(w*.50))/(w*.60))**2+((yy-(h*.52))/(h*.69))**2
 soft=np.clip((1.1-rr)/.25,0,1)
 alpha=np.uint8(np.asarray(silhouette,dtype=np.float32)*soft)
 # Keep approved face pixels. 3D morphs only bend them, and do NOT reconstruct teeth.
 # For GLB viewers that ignore PNG alpha, replace *only background pixels*
 # with the neutral clay backdrop instead of leaking the café/sign into the rig.
 rgb=np.array(crop,dtype=np.float32)
 blend=(alpha.astype(np.float32)/255.0)[:,:,None]
 rgb=(rgb*blend+np.array([44,48,54],dtype=np.float32)*(1-blend)).clip(0,255).astype(np.uint8)
 rgba=Image.fromarray(rgb,'RGB').convert('RGBA');rgba.putalpha(Image.fromarray(alpha,'L'))
 out_img=OUT/(spec['output'].replace('.glb','_TEXTURE.png'))
 rgba.save(out_img,optimize=True)
 b=io.BytesIO();rgba.save(b,format='PNG',optimize=True)
 return b.getvalue(),out_img

def make_mesh(spec):
 w,h=spec['width'],spec['height'];nx,ny=42,52
 ux=(spec['mouth'][0]-spec['crop'][0])/(spec['crop'][2]-spec['crop'][0])
 uy=(spec['mouth'][1]-spec['crop'][1])/(spec['crop'][3]-spec['crop'][1])
 # Put mouth at rig (0,-.15), preserving the image's asymmetry/three-quarter pose.
 offx=-(ux-.5)*w
 offy=-.15-((.5-uy)*h)
 positions=[];uvs=[];base_unit=[]
 for iy in range(ny+1):
  v=iy/ny
  for ix in range(nx+1):
   u=ix/nx
   x=(u-.5)*w+offx
   y=(.5-v)*h+offy
   dome=.055*math.exp(-((u-.51)/.37)**2-((v-.44)/.45)**2)
   z=.26+dome
   positions.append((x,y,z));uvs.append((u,v));base_unit.append((u,v))
 indices=[]
 for j in range(ny):
  for i in range(nx):
   a=j*(nx+1)+i;b=a+1;c=a+nx+1;d=c+1
   indices += [(a,c,b),(b,c,d)]
 pos=np.asarray(positions,dtype=np.float32)
 uv=np.asarray(uvs,dtype=np.float32)
 ind=np.asarray(indices,dtype=np.uint16).ravel()
 morphs={k:np.zeros_like(pos) for k in ['jawOpen','mouthFunnel','mouthPucker','mouthSmile','mouthClose','mouthStretch','mouthPress','mouthFrown']}
 # A physical mesh warp around the approved lips, not invented phonetic geometry.
 # The bend is only a proxy: teeth/gums and rear-face geometry are not inferred.
 for i,(u,v) in enumerate(base_unit):
  dx=(u-ux)/.18;dy=(v-uy)/.17
  region=math.exp(-2*(dx*dx+dy*dy))
  if region<.002:continue
  x,y,z=pos[i]
  upper=max(0,uy-v)/.17;lower=max(0,v-uy)/.17
  morphs['jawOpen'][i]=[0,region*(.014*min(upper,1)-.065*min(lower,1)),region*.018]
  morphs['mouthFunnel'][i]=[-(u-ux)*.06*region,region*.005,region*.032]
  morphs['mouthPucker'][i]=[-(u-ux)*.095*region,region*.003,region*.038]
  morphs['mouthSmile'][i]=[(u-ux)*.11*region,region*.025*(abs(dx)**.7),region*.004]
  morphs['mouthClose'][i]=[0,region*(-.009*upper+.009*lower),0]
  morphs['mouthStretch'][i]=[(u-ux)*.13*region,0,region*.004]
  morphs['mouthPress'][i]=[0,region*(-.004*upper+.004*lower),0]
  morphs['mouthFrown'][i]=[0,-region*.022*(abs(dx)**.6),0]
 return pos,uv,ind,morphs,ux,uy

def write_glb(doc,binary,path):
 doc['buffers'][0]['byteLength']=len(binary)
 j=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode('utf8')
 j+=b' '*((-len(j))%4)
 binary+=b'\x00'*(-len(binary)%4)
 doc['buffers'][0]['byteLength']=len(binary)
 j=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode('utf8')
 j+=b' '*((-len(j))%4)
 total=12+8+len(j)+8+len(binary)
 out=struct.pack('<4sII',b'glTF',2,total)+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(binary),b'BIN\x00')+binary
 path.write_bytes(out)


def generate(name,s):
 doc,buf=parse_glb(OUT/s['base']); png,texture_path=gen_portrait(s)
 def push(blob,target=None):
  while len(buf)%4:buf.append(0)
  off=len(buf);buf.extend(blob)
  v={'buffer':0,'byteOffset':off,'byteLength':len(blob)}
  if target:v['target']=target
  doc['bufferViews'].append(v)
  return len(doc['bufferViews'])-1
 def accessor(array,type_,component=5126,target=None,limits=False):
  array=np.ascontiguousarray(array)
  idx=push(array.tobytes(),target)
  ac={'bufferView':idx,'componentType':component,'count':len(array),'type':type_}
  if limits:
   ac['min']=[float(z) for z in array.min(axis=0)];ac['max']=[float(z) for z in array.max(axis=0)]
  doc['accessors'].append(ac)
  return len(doc['accessors'])-1
 pos,uv,ind,morphs,mx,my=make_mesh(s)
 png_view=push(png)
 doc.setdefault('images',[]).append({'name':name+'_MASTER_APPROVED_CROP','mimeType':'image/png','bufferView':png_view})
 im_idx=len(doc['images'])-1
 doc.setdefault('samplers',[]).append({'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071})
 doc.setdefault('textures',[]).append({'name':name+'_MASTER_IMAGE','sampler':len(doc['samplers'])-1,'source':im_idx})
 tex_idx=len(doc['textures'])-1
 doc.setdefault('extensionsUsed',[])
 if 'KHR_materials_unlit' not in doc['extensionsUsed']:doc['extensionsUsed'].append('KHR_materials_unlit')
 doc['materials'].append({'name':name+'_MASTER_PHOTO_UNLIT','doubleSided':True,'alphaMode':'BLEND','extensions':{'KHR_materials_unlit':{}},'pbrMetallicRoughness':{'baseColorTexture':{'index':tex_idx},'metallicFactor':0,'roughnessFactor':1}})
 mat_id=len(doc['materials'])-1
 target_list=[]
 for key,vals in morphs.items():target_list.append({'POSITION':accessor(vals,'VEC3',5126,34962)})
 primitive={'attributes':{'POSITION':accessor(pos,'VEC3',5126,34962,True),'TEXCOORD_0':accessor(uv,'VEC2',5126,34962)},
            'indices':accessor(ind,'SCALAR',5123,34963),'material':mat_id,'mode':4,'targets':target_list}
 mesh={'name':name+'_MASTER_FACE_PHOTOGRAMMETRY_PROXY_V36','primitives':[primitive],
       'weights':[0]*len(target_list),'extras':{'targetNames':list(morphs)}}
 doc['meshes'].append(mesh)
 parent=next(i for i,n in enumerate(doc['nodes']) if n.get('name')=='Head')
 doc['nodes'].append({'name':'PhotoMasterFaceShell','mesh':len(doc['meshes'])-1,
                      'extras':{'masterPhotoProjection':True,'limitedYawDegrees':15,'not3dScan':True}})
 node_idx=len(doc['nodes'])-1
 # Never render duplicate clay eyes/nose over the approved photograph. Keep a
 # volumetric supporting rig, upper/lower jaw and original hair/neck behind.
 hidden={'FaceSkin clay','Nose','Eye-1','Eye1','MouthCavity','FaceMouthMorph'}
 original_children=doc['nodes'][parent].get('children',[])
 doc['nodes'][parent]['children']=[i for i in original_children if doc['nodes'][i].get('name') not in hidden and not doc['nodes'][i].get('name','').startswith(('Locks_','HairGoldCuff_'))]
 doc['nodes'][parent]['children'].append(node_idx)
 # Remove visible clay jaw parts from PHOTO mode, retaining the genuine jaw
 # transform node for lower grillz and geometry controls.
 jaw_id=next(i for i,n in enumerate(doc['nodes']) if n.get('name')=='Jaw')
 clay_jaw={'LowerJawClay','LowerLipAttachedToJaw','TongueAttachedToJaw'}
 doc['nodes'][jaw_id]['children']=[i for i in doc['nodes'][jaw_id].get('children',[]) if doc['nodes'][i].get('name') not in clay_jaw]
 # Move Marvin gold covers in FRONT of the photographic face so no white teeth
 # are presented when Marvin opens his mouth. They remain visible only while
 # speaking; visibility is animated in Three.js existing logic.
 if name=='MARVIN':
  for n in doc['nodes']:
   if n.get('name')=='grillz_upper':n['translation']=[0,0,.105]
   if n.get('name')=='grillz_lower':n['translation']=[0,0,.16]
 doc['asset']['generator']='ANGLE MORT local photo-projection facial proxy V36 (no external 3D generator)'
 doc['asset'].setdefault('extras',{})['masterProjectionV36']={'id':s['actor'], 'imageFilename':s['source'],
  'sourceSHA256':hashlib.sha256((ROOT/'assets-private'/'masters'/s['source']).read_bytes()).hexdigest(),
  'singleView':True,'notFull3D':True,'notApprovedForFinalFilm':True,
  'mouthReferenceUV':[round(mx,5),round(my,5)],'rigMorphs':list(morphs),
  'jawRig':'PROCEDURAL_V35_PRESERVED','grillz':'both_arches' if name=='MARVIN' else 'none'}
 result=OUT/s['output'];write_glb(doc,buf,result)
 print(json.dumps({'person':name,'glb':result.name,'bytes':result.stat().st_size,
                   'photo':texture_path.name,'meshVertices':len(pos),'meshMorphs':len(morphs),
                   'sourceCrop':s['crop'],'masterMouthUV':[round(mx,4),round(my,4)]},ensure_ascii=False))

if __name__=='__main__':
 for name,spec in SPEC.items():generate(name,spec)

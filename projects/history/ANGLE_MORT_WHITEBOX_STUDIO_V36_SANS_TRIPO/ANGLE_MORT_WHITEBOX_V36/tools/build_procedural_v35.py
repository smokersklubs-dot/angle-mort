#!/usr/bin/env python3
"""Build original, NON-CANONICAL technical clay GLB rig fixtures for facial pipeline QA.

These neutral figures are intentionally NOT the likenesses of Marvin or Carla.
The GLB includes real glTF 2.0 morph targets, an articulated Jaw node, and
upper/lower tooth groups in gold for the Marvin diagnostic figure.
No Blender or API key is needed; requires numpy and trimesh.
"""
from __future__ import annotations
import json, struct, pathlib, math
import numpy as np
import trimesh

ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'/'rigs'; OUT.mkdir(parents=True,exist_ok=True)


def make_rig(actor):
    is_marvin=actor=='PERS-001'
    height=1.94 if is_marvin else 1.70
    data=bytearray()
    views=[];accessors=[];meshes=[];nodes=[]
    materials=[]
    def material(name,rgb,metal=0,rough=0.82):
        materials.append({'name':name,'doubleSided':True,'pbrMetallicRoughness':{
            'baseColorFactor':[float(v) for v in rgb]+[1.0],
            'metallicFactor':metal,'roughnessFactor':rough}})
        return len(materials)-1
    clay=material('Clay / neutral identity-safe',(0.71,0.75,0.79))
    coat=material('Clay / garment',(0.77,0.79,0.81))
    dark=material('Clay / trousers',(0.45,0.49,0.54))
    hair=material('Clay / locks',(0.27,0.30,0.34))
    lip=material('Lips / procedural face rig V35',(0.27,0.19,0.20))
    eyes=material('Eyes / neutral',(0.26,0.29,0.32))
    oral=material('Oral cavity / technical',(0.15,0.10,0.12))
    gold=material('Gold / grillz diagnostic',(0.90,0.61,0.19),0.95,0.16)
    def pack(array,target=None,kind='ARRAY_BUFFER'):
        arr=np.ascontiguousarray(array)
        while len(data)%4:data.append(0)
        off=len(data);data.extend(arr.tobytes());v={'buffer':0,'byteOffset':off,'byteLength':arr.nbytes}
        if target:v['target']=target
        views.append(v);return len(views)-1
    def acc(arr,type_name,comp_type=5126,target=None,minmax=False):
        v=pack(arr,target)
        a={'bufferView':v,'componentType':comp_type,'count':len(arr),'type':type_name}
        if minmax:
            a['min']=[float(z) for z in arr.min(axis=0)]
            a['max']=[float(z) for z in arr.max(axis=0)]
        accessors.append(a);return len(accessors)-1
    def node(name,mesh=None,translation=None):
        n={'name':name}
        if mesh is not None:n['mesh']=mesh
        if translation is not None:n['translation']=[float(q) for q in translation]
        nodes.append(n)
        return len(nodes)-1
    def primitive_mesh(name,vertices,faces,mat_id,morphs=None):
        verts=np.array(vertices,dtype='<f4').reshape((-1,3))
        faces=np.array(faces,dtype='<u2').reshape((-1,3))
        pos=acc(verts,'VEC3',5126,34962,True)
        idx=acc(faces.ravel(),'SCALAR',5123,34963)
        p={'attributes':{'POSITION':pos},'indices':idx,'material':mat_id,'mode':4}
        m={'name':name,'primitives':[p]}
        if morphs:
            targets=[]
            for name_m,delta in morphs.items():
                delta=np.array(delta,dtype='<f4').reshape((-1,3))
                targets.append({'POSITION':acc(delta,'VEC3',5126,34962)})
            p['targets']=targets
            m['weights']=[0.0]*len(targets)
            m['extras']={'targetNames':list(morphs.keys())}
        meshes.append(m);return len(meshes)-1
    def add(name,tri,material,parent):
        mi=primitive_mesh(name,tri.vertices,tri.faces,material)
        ni=node(name,mi);nodes[parent].setdefault('children',[]).append(ni)
        return ni
    def box(name,center,size,mat,parent):
        g=trimesh.creation.box(extents=size);g.apply_translation(center)
        return add(name,g,mat,parent)
    def ball(name,center,size,mat,parent,subdiv=1):
        g=trimesh.creation.icosphere(subdivisions=subdiv)
        g.apply_scale(size);g.apply_translation(center)
        return add(name,g,mat,parent)
    def strand(name,loc,length,rad,material,parent):
        g=trimesh.creation.cylinder(radius=rad,height=length,sections=7)
        g.apply_translation(loc)
        return add(name,g,material,parent)

    root=node('ActorRoot')
    body=node('Body');nodes[root].setdefault('children',[]).append(body)
    box('Torso',(0,height*.57,0),(.76 if is_marvin else .56,.68 if is_marvin else .63,.36),coat if not is_marvin else dark,body)
    box('Waist',(0,height*.36,0),(.60 if is_marvin else .51,.18,.33),dark,body)
    for direction in [-1,1]:
        x=direction*(.17 if is_marvin else .13)
        strand('Arm_'+str(direction),(direction*(.43 if is_marvin else .34),height*.57,0),.56,.106,coat if not is_marvin else dark,body)
        box('Leg_'+str(direction),(x,.44,0),(.22,.78,.24),dark,body)
        box('Foot_'+str(direction),(x,.08,.18),(.26,.16,.43),coat,body)
    if is_marvin:
        tor=trimesh.creation.torus(major_radius=.24,minor_radius=.017,major_sections=18,minor_sections=6)
        tor.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0]))
        tor.apply_translation([0,height*.74,.23]);add('Chain gold diagnostic',tor,gold,body)

    head=node('Head',translation=(0,height-.29,0));nodes[root].setdefault('children',[]).append(head)
    ball('FaceSkin clay',(0,0,0),(.26 if is_marvin else .23,.32,.245),clay,head,subdiv=2)
    ball('Nose',(0,-.05,.248),(.045,.066,.055),clay,head,subdiv=1)
    for sx in (-1,1):
        ball('Eye'+str(sx),(sx*.104,.06,.23),(.038,.025,.016),eyes,head)
    for i in range(12):
        th=2*math.pi*i/12
        x=math.cos(th)*(.23 if is_marvin else .205)
        z=math.sin(th)*(.195 if is_marvin else .18)
        strand('Locks_%02d'%i,(x,-.09-.025*(i%4),z),.43 if is_marvin else .50,.026,hair,head)
        if not is_marvin and i%3==0:
            box('HairGoldCuff_%02d'%i,(x,-.28,z),(.048,.018,.048),gold,head)

    # Dark oral cavity behind deformable lips. A visible cavity, lower lip and tongue
    # are geometry primitives; never photo projections. Teeth have their own anchors.
    ball('MouthCavity',(0,-.145,.25),(.136,.054,.016),oral,head,subdiv=2)
    # Real mesh-based morph targets (target POSITION deltas relative to neutral).
    # Mouth ring is a diagnostic lips silhouette, not a realistic skin deformation.
    seg=32;radial=4;vertex=[];faces=[]
    def ring_positions(w,h,smile=0):
        p=[]
        for j in range(radial):
            r=(j-(radial-1)/2)*0.007
            for i in range(seg):
                a=2*math.pi*i/seg
                xx=(w+r)*math.cos(a)
                yy=-.142+(h+r)*math.sin(a)+smile*abs(math.cos(a))
                zz=.255 + .004*math.cos(a)
                p.append((xx,yy,zz))
        return np.asarray(p,dtype=np.float32)
    base=ring_positions(.137,.018)
    for j in range(radial-1):
        for i in range(seg):
            k=j*seg+i;v=j*seg+(i+1)%seg
            faces.extend([(k,v,k+seg),(v,v+seg,k+seg)])
    morph_shapes={
        'jawOpen':ring_positions(.14,.105),
        'mouthFunnel':ring_positions(.101,.089),
        'mouthPucker':ring_positions(.083,.076),
        'mouthSmile':ring_positions(.164,.040,.017),
        'mouthClose':ring_positions(.133,.008),
        'mouthStretch':ring_positions(.181,.037),
        'mouthPress':ring_positions(.139,.004),
        'mouthFrown':ring_positions(.140,.024,-.018),
    }
    mi=primitive_mesh('FaceMouthMorph',base,faces,lip, {k:v-base for k,v in morph_shapes.items()})
    lipnode=node('FaceMouthMorph',mi);nodes[head].setdefault('children',[]).append(lipnode)
    jaw=node('Jaw',translation=(0,-.17,.08));nodes[head].setdefault('children',[]).append(jaw)
    ball('LowerJawClay',(0,-.079,.095),(.145,.072,.134),clay,jaw,subdiv=2)
    ball('LowerLipAttachedToJaw',(0,.026,.181),(.139,.019,.024),lip,jaw,subdiv=2)
    ball('TongueAttachedToJaw',(0,-.015,.184),(.080,.021,.022),lip,jaw,subdiv=1)
    if is_marvin:
        upper=node('grillz_upper');nodes[head].setdefault('children',[]).append(upper)
        lower=node('grillz_lower');nodes[jaw].setdefault('children',[]).append(lower)
        for i in range(-3,4):
            box('UpperGoldTooth_%d'%i,(i*.037,-.115,.278),(.034,.044,.023),gold,upper)
            box('LowerGoldTooth_%d'%i,(i*.037,.032,.205),(.034,.043,.024),gold,lower)
    # show colorless gold proxy to Carla: NO teeth, no grillz on Carla.
    extras={'purpose':'PROCEDURAL_TECHNICAL_FACE_RIG_V35_NOT_ACTOR_LIKENESS','personId':actor,
            'masterReference': 'eb326baa-0c1d-48ea-9cea-56237c2fa82d' if is_marvin else 'd804b586-db15-4767-b2a0-22c0bb7a97c8',
            'notCanonicalFace':True,'jawNode':'Jaw','morphTargets':list(morph_shapes.keys()),
            'grillzGroupNames':['grillz_upper','grillz_lower'] if is_marvin else [],
            'modelOrigin':'HAND_CODED_TRIMESH_PROCEDURAL_NO_3D_GENERATOR',
            'jawGeometry':['LowerJawClay','LowerLipAttachedToJaw','TongueAttachedToJaw']}
    gltf={'asset':{'version':'2.0','generator':'Angle Mort local procedural rig builder v35','extras':extras},
          'scene':0,'scenes':[{'nodes':[root]}], 'nodes':nodes,'meshes':meshes,
          'buffers':[{'byteLength':len(data)}],'bufferViews':views,'accessors':accessors,'materials':materials}
    js=json.dumps(gltf,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    js+=b' '*((-len(js))%4)
    while len(data)%4:data.append(0)
    total=12+8+len(js)+8+len(data)
    result=struct.pack('<4sII',b'glTF',2,total)+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data
    out=OUT/('MARVIN_PROCEDURAL_FACIAL_RIG_V35.glb' if is_marvin else 'CARLA_PROCEDURAL_FACIAL_RIG_V35.glb')
    out.write_bytes(result)
    print(out.relative_to(ROOT),len(result),'bytes','meshes',len(meshes),'morphs',len(morph_shapes),'nodes',len(nodes))
    return out

if __name__=='__main__':
    for person in ['PERS-001','PERS-004']:make_rig(person)

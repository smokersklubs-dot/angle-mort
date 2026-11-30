"""ANGLE MORT V53 — reproducible whitebox studio, Blender 4.3+.

Authoring coordinates are Three.js Y-up metres. Blender receives (x,-z,y).
This is an editable technical previs, not a MASTER likeness or final film.
Run: blender -b --python scripts/build_studio.py -- --out /path/to/blender
Then: blender -b --python scripts/build_studio.py -- --out ... --update-only
      --project /path/to/project.json --render
"""
import bpy, math, json, sys, os, argparse, hashlib
from pathlib import Path
from mathutils import Vector

FPS = 24
SETS = ['station_service','ti_marche','petites_rues','utilitaire','carrefour_bloque','route_port','port_controle']
CHARACTERS = {'PERS-001':'Marvin','PERS-004':'Carla','PERS-003':'Dylan','PERS-002':'Ji'}
SET_OFFSETS = {name:(i*90.0,0,0) for i,name in enumerate(SETS)}
MATS = {}
PREVIEWS = {}
ASSET_OBJECTS = {}

def B(v):
    return Vector((float(v[0]),-float(v[2]),float(v[1])))

def material(name, rgb, metallic=0, roughness=.72):
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Roughness'].default_value=roughness
    bs.inputs['Metallic'].default_value=metallic
    MATS[name]=m
    return m

def collection(name):
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c

def link(obj, coll):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    coll.objects.link(obj)

def empty(name, pos=(0,0,0), parent=None, coll=None):
    obj=bpy.data.objects.new(name,None)
    (coll or bpy.context.scene.collection).objects.link(obj)
    obj.empty_display_type='PLAIN_AXES'; obj.empty_display_size=.12
    if parent: obj.parent=parent
    obj.location=B(pos)
    return obj

def finish(obj,name,pos,mat,parent,coll,smooth=False):
    obj.name=name
    if parent: obj.parent=parent
    obj.location=B(pos)
    if coll: link(obj,coll)
    if mat: obj.data.materials.append(MATS[mat] if isinstance(mat,str) else mat)
    if smooth:
        for p in obj.data.polygons: p.use_smooth=True
    return obj

def box(name,pos,size,mat='white',parent=None,coll=None,bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=finish(bpy.context.object,name,pos,mat,parent,coll)
    o.scale=(size[0],size[2],size[1]); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        mod=o.modifiers.new('Soft manufactured edges','BEVEL'); mod.width=bevel; mod.segments=2
        mod=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return o

def ball(name,pos,size,mat='white',parent=None,coll=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=1)
    o=finish(bpy.context.object,name,pos,mat,parent,coll,True)
    o.scale=(size[0],size[2],size[1])
    return o

def cylinder(name,pos,radius,depth,mat='white',parent=None,coll=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=radius,depth=depth)
    return finish(bpy.context.object,name,pos,mat,parent,coll,True)

def pole(name,a,b,radius,mat='white',parent=None,coll=None):
    pa,pb=B(a),B(b); d=pb-pa
    o=cylinder(name,(0,0,0),radius,d.length,mat,parent,coll)
    o.location=(pa+pb)/2; o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return o

def torus(name,pos,major=.31,minor=.1,mat='rubber',parent=None,coll=None,wheel=False):
    bpy.ops.mesh.primitive_torus_add(major_segments=20,minor_segments=8,major_radius=major,minor_radius=minor)
    o=finish(bpy.context.object,name,pos,mat,parent,coll,True)
    if wheel: o.rotation_euler.y=math.pi/2
    return o

def label(name,text,pos,size=.3,parent=None,coll=None,flat=False,mat='ink'):
    cv=bpy.data.curves.new(name,'FONT'); cv.body=text; cv.align_x='CENTER'; cv.size=size
    cv.extrude=.001; cv.resolution_u=2
    obj=bpy.data.objects.new(name,cv); (coll or bpy.context.scene.collection).objects.link(obj)
    if parent: obj.parent=parent
    obj.location=B(pos); obj.rotation_euler.x=0 if flat else math.pi/2
    obj.data.materials.append(MATS[mat]); obj['source_text']=text
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active=obj
    bpy.ops.object.convert(target='MESH')
    return bpy.context.object

def area(name,loc,target,power,size,coll=None):
    data=bpy.data.lights.new(name,'AREA'); data.energy=power; data.shape='DISK'; data.size=size
    obj=bpy.data.objects.new(name,data); (coll or bpy.context.scene.collection).objects.link(obj)
    obj.location=B(loc); obj.rotation_euler=(B(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj

def camera(name,pos,target,focal=40,parent=None,coll=None,orthographic=None):
    data=bpy.data.cameras.new(name); data.lens=float(focal); data.sensor_fit='VERTICAL'; data.sensor_height=20.25
    data.clip_start=.05; data.clip_end=250
    if orthographic: data.type='ORTHO'; data.ortho_scale=orthographic
    obj=bpy.data.objects.new(name,data); (coll or bpy.context.scene.collection).objects.link(obj)
    if parent: obj.parent=parent
    obj.location=B(pos); obj.rotation_euler=(B(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    obj['positionThree']=list(pos); obj['targetThree']=list(target)
    obj['purpose']='TECHNICAL_PREVIS_NOT_APPROVED_CINEMA'
    return obj

def car(name,root,coll,pos=(0,0,0),yaw=0,van=False):
    group=empty(name,pos,root,coll); group.rotation_euler.z=yaw
    if van:
        box(name+'_Floor',(0,.46,0),(1.9,.18,4.5),'white',group,coll,.06)
        box(name+'_CargoLeft',(-.91,1.22,-.75),(.12,1.52,2.9),'white',group,coll,.035)
        box(name+'_CargoRight',(.91,1.22,-.75),(.12,1.52,2.9),'white',group,coll,.035)
        box(name+'_RearDoors',(0,1.22,-2.18),(1.85,1.52,.12),'white',group,coll,.025)
        box(name+'_Roof',(0,2.04,-.40),(1.93,.13,3.65),'white',group,coll,.05)
        box(name+'_Hood',(0,.93,1.73),(1.87,.42,.9),'white',group,coll,.10)
        box(name+'_Dashboard',(0,1.0,1.10),(1.65,.20,.44),'mid',group,coll,.06)
        for x in [-.89,.89]:
            box(name+'_DoorPanel', (x,.83,.65),(.10,.62,1.2),'white',group,coll,.03)
            pole(name+'_WindscreenPillar',(x,1.12,1.35),(x,2.02,1.12),.055,'white',group,coll)
            pole(name+'_CabinRearPillar',(x,.75,.03),(x,2.03,.03),.05,'white',group,coll)
            box(name+'_Mirror',(x*1.18,1.46,1.04),(.18,.23,.12),'mid',group,coll,.04)
        box(name+'_WindscreenTop',(0,2.02,1.12),(1.8,.12,.13),'white',group,coll,.02)
        for x in [-.43,.43]:
            for z in [.55,-.75]:
                box(name+'_SeatBase',(x,.65,z),(.59,.19,.58),'mid',group,coll,.07)
                box(name+'_SeatBack',(x,1.07,z-.23),(.59,.70,.13),'mid',group,coll,.07)
                box(name+'_Headrest',(x,1.51,z-.23),(.30,.25,.12),'mid',group,coll,.06)
        torus(name+'_Steering',(-.43,1.20,1.06),.17,.025,'ink',group,coll).rotation_euler.x=math.radians(65)
        for z in [-1.50,1.48]:
            for x in [-.94,.94]: torus(name+'_Wheel',(x,.40,z),.29,.11,'rubber',group,coll,True)
        for x in [-.67,.67]:box(name+'_Headlight',(x,1.0,2.21),(.34,.18,.04),'glass',group,coll,.03)
    else:
        box(name+'_Body',(0,.64,0),(1.72,.64,3.8),'white',group,coll,.14)
        box(name+'_Cabin',(0,1.15,-.20),(1.48,.54,1.8),'glass',group,coll,.16)
        box(name+'_Roof',(0,1.46,-.20),(1.40,.07,1.58),'white',group,coll,.04)
        for z in [-1.19,1.18]:
            for x in [-.85,.85]: torus(name+'_Wheel',(x,.37,z),.25,.10,'rubber',group,coll,True)
    return group

def building(name,root,coll,pos,size,shop=False):
    x,y,z=pos; sx,sy,sz=size
    box(name+'_Mass',(x,y+sy/2,z),(sx,sy,sz),'white',root,coll,.05)
    box(name+'_Roof',(x,y+sy+.10,z),(sx+.28,.20,sz+.28),'paper',root,coll,.025)
    front=z+sz/2+.035
    for wx in [-.28*sx,.28*sx]:
        box(name+'_Window',(x+wx,y+sy*.58,front),(sx*.28,sy*.27,.045),'glass',root,coll,.02)
    if shop:
        box(name+'_Door',(x+sx*.29,y+1.28,front+.015),(1.3,2.56,.05),'glass',root,coll,.015)
        box(name+'_Awning',(x,y+2.8,front+.65),(sx+.35,.14,1.35),'paper',root,coll,.025)

def palm(name,pos,root,coll):
    x,y,z=pos
    pole(name+'_Trunk',(x,y,z),(x+.25,y+4.5,z),.14,'mid',root,coll)
    for i in range(7):
        a=i*2*math.pi/7
        end=(x+.25+math.cos(a)*1.8,y+4.15,z+math.sin(a)*1.8)
        pole(name+'_Frond',(x+.25,y+4.5,z),end,.065,'paper',root,coll)
        ball(name+'_Leaf',end,(.30,.07,.40),'paper',root,coll)

def barrier(name,pos,root,coll,yaw=0):
    g=empty(name,pos,root,coll); g.rotation_euler.z=yaw
    box(name+'_Rail',(0,.84,0),(2.7,.24,.13),'mid',g,coll,.02)
    for x in [-1.05,1.05]:
        pole(name+'_Leg',(x,.02,-.35),(x,.95,0),.055,'mid',g,coll)
        pole(name+'_Leg',(x,.02,.35),(x,.95,0),.055,'mid',g,coll)
    return g

def set_base(name,extent=(40,40)):
    coll=collection('SET__'+name)
    root=empty('SET_'+name,(0,0,0),None,coll)
    root['asset_id']=name; root['status']='WHITEBOX_DIMENSIONS_PROPOSED_NOT_MEASURED'
    root['coordinates']='Three Y-up metres; Blender (x,-z,y)'
    box(name+'_Platform',(0,-.22,0),(extent[0],.32,extent[1]),'paper',root,coll,.15)
    ASSET_OBJECTS[name]=(root,coll)
    return root,coll

def construct_sets():
    r,c=set_base('ti_marche',(32,34))
    # V46 facade mass retained as technical layout; V50 actor positions govern blocking.
    building('TiMarche',r,c,(0,0,-6.1),(10,4.5,4),True)
    box('TiMarche_Sign',(0,3.78,-4.025),(6.3,.78,.10),'paper',r,c,.025)
    label('TiMarche_SignText','LE TI MARCHÉ',(0,3.54,-3.96),.49,r,c)
    box('TiMarche_Sidewalk',(0,.01,-3.2),(20,.18,3.9),'paper',r,c,.02)
    box('TiMarche_MainRoad',(0,-.03,6),(14,.03,20),'road',r,c,0)
    box('TiMarche_SideRoad',(9,-.025,-4),(5,.03,20),'road',r,c,0)
    for z in [0,3,6,9,12]:box('TiMarche_LaneMark',(0,0,z),(.12,.006,1.3),'white',r,c,0)
    # Preserve the road blockage beyond the dialogue cameras, clearing the actors' silhouettes.
    for x,z in [(-4.2,7.8),(-.95,7.8),(2.3,7.8)]:barrier('TiMarche_Barricade',(x,0,z),r,c)
    for x,z in [(-2.2,9.0),(-1.3,8.2),(-.6,8.8)]:torus('TiMarche_Tire',(x,.23,z),.32,.12,'rubber',r,c)
    r['dialogueClearanceRevision']='barriers_beyond_cameras_z7_8'
    building('TiMarche_Neighbour',r,c,(-10,0,-6),(5.5,3.6,6))
    for p in [(-12,0,-10),(12,0,-12)]:palm('TiMarche_Palm',p,r,c)
    PREVIEWS['ti_marche']={'position':[15,12,20],'target':[0,1,-2],'focalMm':30}
    
    r,c=set_base('station_service',(42,38))
    box('Station_Road',(0,-.02,10),(40,.03,9),'road',r,c,0)
    box('Station_Canopy',(0,4.0,-1),(17,.35,9),'white',r,c,.07)
    box('Station_Fascia',(0,3.83,3.50),(17,.6,.13),'paper',r,c,.03)
    label('Station_Text','STATION',(0,3.63,3.59),.43,r,c)
    for x in [-6,6]:
        for z in [-4,2]:cylinder('Station_Column',(x,1.9,z),.15,3.8,'mid',r,c)
    for x in [-3.6,3.6]:
        box('Station_Island',(x,.13,-1.2),(1.5,.30,6),'paper',r,c,.18)
        for z in [-2.6,.3]:
            box('Station_Pump',(x,.95,z),(.75,1.5,.55),'white',r,c,.08)
            box('Station_Display',(x,1.36,z+.30),(.50,.27,.035),'glass',r,c,.02)
            pole('Station_Hose',(x+.47,.28,z),(x+.47,1.55,z),.026,'rubber',r,c)
            label('Station_Empty','À SEC',(x,.90,z+.3),.14,r,c)
    building('Station_Boutique',r,c,(0,0,-10),(11,3.7,5),True)
    for i,z in enumerate([10,14,18]):car('Station_Queue_%d'%i,r,c,(-6,0,z),math.pi)
    for p in [(-16,0,-12),(15,0,-12)]:palm('Station_Palm',p,r,c)
    PREVIEWS['station_service']={'position':[23,15,25],'target':[0,1,-1],'focalMm':30}

    r,c=set_base('petites_rues',(28,44))
    box('Rues_Road',(0,-.02,0),(5.5,.03,42),'road',r,c,0)
    for side in [-1,1]:
        box('Rues_Sidewalk',(side*3.30,.02,0),(1.0,.16,42),'paper',r,c,.02)
        for i,z in enumerate([-16,-6,5,16]):
            height=3.5+(i%3)*1.15
            building('Rues_House_%s_%s'%(side,i),r,c,(side*7.3,0,z),(6.5,height,8.2))
            for polez in [z-2,z+2]:pole('Rues_VerandaPost',(side*4.2,.15,polez),(side*4.2,2.7,polez),.06,'mid',r,c)
            box('Rues_Veranda',(side*4.15,2.7,z),(1.4,.14,5.5),'paper',r,c,.02)
    for z in [-18,18]:palm('Rues_Palm',(9,0,z),r,c)
    PREVIEWS['petites_rues']={'position':[14,17,23],'target':[0,1,0],'focalMm':30}

    r,c=set_base('utilitaire',(13,17))
    van=car('VAN_MAIN',r,c,(0,0,0),0,True)
    van['seat_map']='Ji driver left front; Carla right front; Marvin left rear; Dylan right rear'
    label('Van_Plate','UTILITAIRE • 4 PLACES',(0,.01,4.5),.28,r,c,True)
    PREVIEWS['utilitaire']={'position':[6.8,4.8,8],'target':[0,.9,0],'focalMm':40}

    r,c=set_base('carrefour_bloque',(48,44))
    box('Cross_MainRoad',(0,-.02,0),(12,.03,42),'road',r,c,0)
    box('Cross_SideRoad',(0,-.01,-1),(46,.03,9),'road',r,c,0)
    for x in [-13,13]:
        for z in [-13,12]:building('Cross_Block',r,c,(x,0,z),(10,4.3,12))
    for x in [-4,0,4]:barrier('Cross_Barricade',(x,0,-5.3),r,c)
    for x,z in [(-2,-6),(1,-7),(3.4,-6)]:torus('Cross_Tire',(x,.2,z),.31,.11,'rubber',r,c)
    car('Cross_StoppedCar',r,c,(-3,0,3.8),0)
    car('Cross_ControlCar',r,c,(7,0,-.8),math.pi/2)
    box('Cross_GenericSignal',(7,1.53,-.8),(.7,.13,.21),'mid',r,c,.04)
    PREVIEWS['carrefour_bloque']={'position':[24,20,27],'target':[0,1,0],'focalMm':30}

    r,c=set_base('route_port',(38,56))
    box('PortRoad_Road',(0,-.02,0),(8,.03,54),'road',r,c,0)
    for z in range(-24,26,4):box('PortRoad_Marking',(0,.005,z),(.12,.008,1.7),'white',r,c,0)
    for x in [-4.8,4.8]:
        pole('PortRoad_GuardRail',(x,.7,-25),(x,.7,25),.07,'mid',r,c)
        for z in range(-24,26,4):pole('PortRoad_RailPost',(x,0,z),(x,.7,z),.04,'mid',r,c)
    for z in [-20,-9,8,20]:palm('PortRoad_Palm',(-12,0,z),r,c)
    for z in [-17,-8,1]:box('PortRoad_Container',(11,1.25,z),(2.6,2.5,6.1),'paper',r,c,.035)
    PREVIEWS['route_port']={'position':[20,18,29],'target':[0,1,0],'focalMm':30}

    r,c=set_base('port_controle',(52,48))
    box('Port_Road',(0,-.02,4),(12,.03,38),'road',r,c,0)
    for x in [-7,7]:
        pole('Port_GatePost',(x,0,-4),(x,4,-4),.13,'mid',r,c)
        for gx in range(1,16):pole('Port_FenceBar',(x+math.copysign(gx*.55,x),0,-4),(x+math.copysign(gx*.55,x),2.8,-4),.025,'mid',r,c)
        pole('Port_FenceTop',(x,2.8,-4),(x+math.copysign(8.25,x),2.8,-4),.04,'mid',r,c)
    box('Port_GateHeader',(0,4,-4),(14.3,.35,.32),'paper',r,c,.02)
    label('Port_Label','ACCÈS PORTUAIRE',(0,3.86,-3.81),.40,r,c)
    building('Port_Checkpoint',r,c,(8.8,0,-.8),(3.6,2.8,4))
    pole('Port_Barrier',(5.8,1.15,-1.5),(-5.5,1.15,-1.5),.045,'mid',r,c)
    for side in [-1,1]:
        for i,z in enumerate([-13,-20]):
            for level in range(2):
                box('Port_Container',(side*12,1.3+level*2.6,z),(6.1,2.6,2.6),'paper' if level else 'white',r,c,.025)
                for rib in range(-5,6):box('Port_ContainerRib',(side*12+rib*.50,1.3+level*2.6,z+1.32),(.04,2.45,.04),'mid',r,c,.005)
    for x in [-12,12]:pole('Port_CraneLeg',(x,0,-22),(x,10,-22),.22,'paper',r,c)
    pole('Port_CraneBeam',(-12,10,-22),(12,10,-22),.28,'paper',r,c)
    pole('Port_CraneHoist',(0,10,-22),(0,5,-22),.045,'mid',r,c)
    for z in [5,11,17]:car('Port_Queue',r,c,(-2.7,0,z),math.pi)
    PREVIEWS['port_controle']={'position':[25,20,31],'target':[0,2,-4],'focalMm':30}

    # Add reusable native cameras for each set. These remain local in its GLB.
    for name,(root,coll) in ASSET_OBJECTS.items():
        ov=PREVIEWS[name]
        camera('CAM_'+name+'_OVERVIEW',ov['position'],ov['target'],ov['focalMm'],root,coll)
        camera('CAM_'+name+'_MAP',[0,35,.01],[0,0,0],35,root,coll,orthographic=48)
        if name=='ti_marche':
            for key,pos,target,mm in [('A',[0,1.55,4.8],[0,1.15,-1.35],50),('M',[1.15,1.65,1.7],[-.66,1.5,-1.35],65),('C',[-1.15,1.65,1.7],[.66,1.5,-1.35],65)]:
                camera('CAM_ti_marche_'+key,pos,target,mm,root,coll)
        else:camera('CAM_'+name+'_A',[7,2.7,9],[0,1,0],40,root,coll)

def ensure_vehicles(out):
    """The seated road/port shots reuse the exact four-seat hero van geometry."""
    for name in ['carrefour_bloque','route_port','port_controle']:
        root,coll=ASSET_OBJECTS[name]
        if not bpy.data.objects.get('VAN_'+name):car('VAN_'+name,root,coll,(0,0,0),0,True)
        if name=='carrefour_bloque':
            bpy.data.objects['VAN_'+name].location=B((0,0,-3))
            bpy.data.objects['VAN_'+name]['dialogueClearance']='Behind standing actors; cameras and actor coordinates preserved.'
        saved=root.location.copy();root.location=(0,0,0)
        export_glb(out/'assets'/'sets'/f'{name}.glb',root);root.location=saved
    vehicle=bpy.data.objects['VAN_MAIN'];saved_parent=vehicle.parent;vehicle.parent=None
    (out/'assets'/'props').mkdir(exist_ok=True)
    export_glb(out/'assets'/'props'/'utilitaire_vehicle.glb',vehicle);vehicle.parent=saved_parent

def actor(name,id):
    coll=collection('CHAR__'+name)
    root=empty(name+'_Root',(0,0,0),None,coll)
    root['character_id']=id; root['rig_type']='ARTICULATED_RIGID_PROXY_NOT_MASTER'
    root['height_m']=1.78; root['height_status']='CANONICAL_V48_CARLA' if name=='Carla' else 'PROXY_DEFAULT_NOT_CANONICAL_MEASUREMENT'
    root['forward_axis']='+Z in Three.js; -Y in Blender'
    body=empty(name+'_Body',(0,0,0),root,coll)
    ball(name+'_Pelvis',(0,.93,0),(.16,.13,.105),'white',body,coll)
    ball(name+'_Torso',(0,1.22,0),(.205,.27,.115),'white',body,coll)
    pole(name+'_Neck',(0,1.42,0),(0,1.53,0),.065,'white',body,coll)
    for side,sign in [('L',-1),('R',1)]:
        arm=empty(name+'_Shoulder_'+side,(sign*.21,1.41,0),body,coll)
        ball(name+'_ShoulderJoint_'+side,(0,0,0),(.075,.075,.075),'paper',arm,coll)
        ball(name+'_UpperArm_'+side,(sign*.035,-.15,0),(.066,.16,.065),'white',arm,coll)
        fore=empty(name+'_Elbow_'+side,(sign*.055,-.29,0),arm,coll)
        ball(name+'_ElbowJoint_'+side,(0,0,0),(.053,.053,.053),'paper',fore,coll)
        ball(name+'_Forearm_'+side,(0,-.14,.01),(.05,.15,.05),'white',fore,coll)
        ball(name+'_Hand_'+side,(0,-.31,.012),(.05,.07,.036),'white',fore,coll)
        hip=empty(name+'_Hip_'+side,(sign*.095,.91,0),body,coll)
        ball(name+'_HipJoint_'+side,(0,0,0),(.075,.075,.075),'paper',hip,coll)
        ball(name+'_Thigh_'+side,(0,-.20,0),(.079,.22,.079),'white',hip,coll)
        knee=empty(name+'_Knee_'+side,(0,-.41,0),hip,coll)
        ball(name+'_KneeJoint_'+side,(0,0,0),(.057,.057,.057),'paper',knee,coll)
        ball(name+'_Calf_'+side,(0,-.19,0),(.055,.20,.055),'white',knee,coll)
        ball(name+'_Foot_'+side,(0,-.43,.055),(.065,.055,.13),'white',knee,coll)
    head=empty(name+'_Head',(0,1.59,0),body,coll)
    head['rig_role']='head / skull; upper grillz fixed here'
    jaw=empty(name+'_Jaw',(0,-.018*.52,-.045*.52),head,coll)
    jaw['rig_role']='mandibular hinge; lower grillz fixed here'
    jaw['anatomy_status']='TECHNICAL_PIVOT_NOT_MEASURED_FROM_MASTER'
    q=.52
    def faceball(suffix,p,s,m='white',parent=None):return ball(name+'_'+suffix,[v*q for v in p],[v*q for v in s],m,parent or head,coll)
    faceball('NeutralSkull',[0,.06,-.025],[.235,.29,.17])
    faceball('LowerFace',[0,-.205,.007],[.17,.125,.12],parent=jaw)
    faceball('UpperMouthSupport',[0,-.062,.12],[.125,.035,.115])
    faceball('LowerMouthSupport',[0,-.122,.165],[.125,.035,.11],parent=jaw)
    faceball('Nose',[0,.025,.15],[.032,.049,.045])
    faceball('Eye_L',[-.079,.112,.126],[.03,.012,.009],'ink')
    faceball('Eye_R',[.079,.112,.126],[.03,.012,.009],'ink')
    faceball('MouthCavity',[0,-.106,.17],[.086,.005,.012],'cavity')
    faceball('UpperLip',[0,-.096,.204],[.098,.012,.020],'lip')
    faceball('LowerLip',[0,-.095,.249],[.098,.012,.017],'lip',jaw)
    faceball('ClosedLipSeal',[0,-.105,.195],[.115,.022,.065],'lip')
    if name=='Marvin':
        upper=empty(name+'_UpperGrillz',(0,0,0),head,coll)
        lower=empty(name+'_LowerGrillz',(0,0,0),jaw,coll)
        upper['tooth_count_status']='8 CAPS ARE TECHNICAL SAMPLE ONLY; CANON COUNT UNSPECIFIED'
        lower['tooth_count_status']=upper['tooth_count_status']
        for i in range(8):
            x=(i-3.5)*.0185; z=.19-.012*(abs(x)/.065)**2
            a=box(name+'_UpperGoldCap_%02d'%i,(x*q,-.113*q,z*q),(.0155*q,.024*q,.008*q),'gold',upper,coll,.001)
            b=box(name+'_LowerGoldCap_%02d'%i,(x*q,-.087*q,(z+.045)*q),(.0155*q,.020*q,.008*q),'gold',lower,coll,.001)
            a.rotation_euler.z=b.rotation_euler.z=-x*2.1
    return root,coll

def descendants(root):
    return [root]+list(root.children_recursive)

def set_mouth(name,amount,frame=None,pucker=0):
    a=max(0,min(1,amount)); q=.52
    jaw=bpy.data.objects[name+'_Jaw']; jaw.rotation_euler.x=math.radians(22)*a
    upper=bpy.data.objects[name+'_UpperLip']; lower=bpy.data.objects[name+'_LowerLip']
    upper.scale.x=lower.scale.x=.098*q*(1-.12*pucker)
    upper.location=B((0,(-.096+.002*a)*q,(.204+.012*pucker)*q))
    lower.location=B((0,-.095*q,(.249+.012*pucker)*q))
    seal=bpy.data.objects[name+'_ClosedLipSeal']
    closing=max(.001,1-min(1,a/.07))
    seal.scale=(.115*q*(1-.12*pucker)*closing,.065*q*closing,.022*q*closing)
    seal.location=B((0,-.105*q,(.195+.012*pucker)*q))
    cavity=bpy.data.objects[name+'_MouthCavity']
    angle=math.radians(22)*a
    ly=-.095*q; lz=(.249+.012*pucker)*q
    lower_y=ly*math.cos(angle)-lz*math.sin(angle)-.018*q
    lower_z=ly*math.sin(angle)+lz*math.cos(angle)-.045*q
    cavity.location=B((0,(-.105*q+lower_y)/2,min(.158*q,lower_z-.025*q)))
    cavity.scale.z=max(.004*q,abs(lower_y+.105*q)*.52+.006*q)
    if frame is not None:
        jaw.keyframe_insert('rotation_euler',frame=frame)
        for o in [upper,lower,seal,cavity]:
            o.keyframe_insert('scale',frame=frame);o.keyframe_insert('location',frame=frame)

def pose(name,frame,walking=0,seated=False,gesture=0):
    for side,sign in [('L',-1),('R',1)]:
        shoulder=bpy.data.objects[name+'_Shoulder_'+side];hip=bpy.data.objects[name+'_Hip_'+side]
        elbow=bpy.data.objects[name+'_Elbow_'+side];knee=bpy.data.objects[name+'_Knee_'+side]
        shoulder.rotation_euler.x=-walking*sign*.42+gesture*(.2 if sign<0 else -.45)
        elbow.rotation_euler.x=-.10-abs(walking)*.18-gesture*.3
        hip.rotation_euler.x=-math.pi/2 if seated else walking*sign*.45
        knee.rotation_euler.x=math.pi/2 if seated else -max(0,-walking*sign)*.45
        for o in [shoulder,hip,elbow,knee]:o.keyframe_insert('rotation_euler',frame=frame)
    body=bpy.data.objects[name+'_Body'];body.location.z=(-.18 if seated else abs(walking)*.015)
    body.keyframe_insert('location',frame=frame)

def reset_character_animation():
    for name in CHARACTERS.values():
        for obj in descendants(bpy.data.objects[name+'_Root']):
            obj.animation_data_clear(); obj.hide_render=False; obj.hide_viewport=False
        for joint in ['Shoulder_L','Shoulder_R','Elbow_L','Elbow_R','Hip_L','Hip_R','Knee_L','Knee_R','Head','Jaw']:
            bpy.data.objects[name+'_'+joint].rotation_euler=(0,0,0)
        bpy.data.objects[name+'_Body'].location=(0,0,0)
        set_mouth(name,0)

def key_interpolation():
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for k in curve.keyframe_points:
                k.interpolation='CONSTANT' if curve.data_path in ['hide_render','hide_viewport'] else 'LINEAR'

def actor_name(value):
    if value in CHARACTERS:return CHARACTERS[value]
    return next((name for name in CHARACTERS.values() if name.lower()==str(value).lower()),None)

def default_project():
    shots=[]
    for i,s in enumerate(SETS):
        v=PREVIEWS[s]
        shots.append({'id':'TECH_'+s,'setId':s,'startFrame':i*192,'endFrame':(i+1)*192,'durationFrames':192,'camera':{'id':'overview',**v,'sensorHeightMm':20.25},'actors':[]})
    return {'durationFrames':7*192,'fps':24,'shots':shots,'status':'TECHNICAL_ASSET_TOUR'}

def integrate_timeline(project):
    scene=bpy.context.scene
    reset_character_animation()
    for obj in list(bpy.data.objects):
        if obj.name.startswith('SHOTCAM_'):bpy.data.objects.remove(obj,do_unlink=True)
    scene.timeline_markers.clear()
    shots=project.get('shots',[])
    if not shots and project.get('timeline'):shots=project['timeline'].get('shots',[])
    if not shots:raise ValueError('project.json requires non-empty shots')
    duration=max(int(s['endFrame']) for s in shots)
    scene.frame_start=1;scene.frame_end=duration;scene.render.fps=int(project.get('fps',FPS))
    scene['project_status']=project.get('status','DRAFT_PREVIS')
    scene['source_timeline_frames']='JSON [startFrame,endFrame), Blender frames [start+1,end]'
    scene['cinema_qa_status']='NOT_REPLACED_NOT_RENDERED_AS_FINAL'
    scene['mouthSealV53Revision']='volume'
    out=[]
    for s in shots:
        sid=s['id'];set_id=s.get('setId','ti_marche')
        if set_id not in SET_OFFSETS:raise ValueError('Unknown setId '+set_id)
        offset=Vector(SET_OFFSETS[set_id]); start=int(s['startFrame'])+1;end=int(s['endFrame']);dur=end-start+1
        cd=s['camera'];pos=Vector(cd['position'])+offset;target=Vector(cd['target'])+offset
        cam=camera('SHOTCAM_'+sid,pos,target,cd.get('focalMm',40))
        cam.data.sensor_height=cd.get('sensorHeightMm',20.25)
        marker=scene.timeline_markers.new(sid,frame=start);marker.camera=cam
        cam['shot_id']=sid;cam['set_id']=set_id;cam['shot_start_exclusive_json']=s['startFrame'];cam['shot_end_exclusive_json']=s['endFrame']
        for ck in cd.get('keyframes',[]):
            f=start+int(ck['frame']);p=Vector(ck.get('position',cd['position']))+offset;t=Vector(ck.get('target',cd['target']))+offset
            cam.location=B(p);cam.rotation_euler=(B(t)-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
        acts={actor_name(a['id']):a for a in s.get('actors',[]) if actor_name(a['id'])}
        for name in CHARACTERS.values():
            root=bpy.data.objects[name+'_Root']; a=acts.get(name)
            for obj in descendants(root):
                obj.hide_render=a is None;obj.hide_viewport=a is None
                for path in ['hide_render','hide_viewport']:
                    obj.keyframe_insert(path,frame=start);obj.keyframe_insert(path,frame=end)
            if a is None:continue
            for local in [0,dur-1]:
                root.location=B(Vector(a.get('position',[0,0,0]))+offset);root.rotation_euler.z=float(a.get('yaw',0))
                root.keyframe_insert('location',frame=start+local);root.keyframe_insert('rotation_euler',frame=start+local)
            for k in a.get('keyframes',[]):
                root.location=B(Vector(k.get('position',a.get('position',[0,0,0])))+offset);root.rotation_euler.z=float(k.get('yaw',a.get('yaw',0)))
                root.keyframe_insert('location',frame=start+min(dur-1,int(k['frame'])));root.keyframe_insert('rotation_euler',frame=start+min(dur-1,int(k['frame'])))
            gaze=a.get('gaze',{});target_name=actor_name(gaze.get('targetActorId',''));target_point=gaze.get('targetPoint')
            if target_name in acts:target_point=acts[target_name]['position']
            head=bpy.data.objects[name+'_Head'];head.rotation_euler.z=0
            if target_point:
                p=a.get('position',[0,0,0]);dx=target_point[0]-p[0];dz=target_point[2]-p[2]
                yaw=math.atan2(dx,dz)-float(a.get('yaw',0));yaw=(yaw+math.pi)%(2*math.pi)-math.pi
                head.rotation_euler.z=max(-.65,min(.65,yaw))
            head.keyframe_insert('rotation_euler',frame=start);head.keyframe_insert('rotation_euler',frame=end)
            walking=a.get('motion')=='walk';seated=a.get('pose')=='seated' or set_id=='utilitaire';talking=a.get('motion')=='talk'
            for local in sorted(set([0,dur-1]+list(range(0,dur,6)))):
                phase=math.sin(local/FPS*2*math.pi*1.35) if walking else 0
                gesture=(.25+.10*math.sin(local/FPS*1.4)) if talking else 0
                pose(name,start+local,phase,seated,gesture)
                set_mouth(name,0,start+local)
            # Draft timing makes a visible technical jaw test; never claims approved phoneme alignment.
            dialogues=s.get('dialogue',[]) or s.get('dialogues',[])
            if isinstance(dialogues,dict):dialogues=[dialogues]
            for d in dialogues:
                speaker=actor_name(d.get('speakerId',d.get('characterId',d.get('actorId',d.get('speaker','')))))
                if speaker!=name:continue
                ds=int(d.get('startFrame',d.get('localStartFrame',0)));de=int(d.get('endFrame',d.get('localEndFrame',dur)))
                ds=max(0,min(dur-1,ds));de=max(ds+1,min(dur,de))
                set_mouth(name,0,start+ds)
                for local in range(ds+2,de-1,3):
                    amount=.18+.55*abs(math.sin((local-ds)*.39))
                    if (local-ds)%23<4:amount=0
                    set_mouth(name,amount,start+local,pucker=.4*abs(math.sin(local*.13)))
                set_mouth(name,0,start+de-1)
        out.append({'id':sid,'setId':set_id,'frameStart':start,'frameEnd':end,'camera':cam.name,'actors':list(acts)})
    apply_vehicle_cutaway(shots)
    key_interpolation()
    scene.camera=bpy.data.objects[out[0]['camera']];scene.frame_set(1)
    return out

def apply_vehicle_cutaway(shots):
    """Explicit cutaway: only front headrests intersecting the rear-seat cameras."""
    root=bpy.data.objects.get('VAN_MAIN')
    if not root:return
    headrests=[o for o in descendants(root) if 'Headrest' in o.name and -o.location.y>0]
    for obj in headrests:
        obj.animation_data_clear()
        for shot in shots:
            cut=shot['setId']=='utilitaire' and shot['camera']['id'] in ['utilitaire_M','utilitaire_D']
            obj.hide_render=cut;obj.hide_viewport=cut
            for path in ['hide_render','hide_viewport']:
                obj.keyframe_insert(path,frame=int(shot['startFrame'])+1);obj.keyframe_insert(path,frame=int(shot['endFrame']))
        obj['previsCutaway']='Front headrest hidden only for rear-seat camera; four-seat layout retained.'

def export_glb(path,root):
    bpy.ops.object.select_all(action='DESELECT')
    for o in descendants(root):o.hide_set(False);o.hide_viewport=False;o.select_set(True)
    bpy.context.view_layer.objects.active=root
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,use_active_scene=True,export_yup=True,export_apply=True,export_cameras=True,export_animations=False,export_extras=True)

def refresh_character_glbs(out):
    reset_character_animation()
    for name in CHARACTERS.values():
        root=bpy.data.objects[name+'_Root'];pos=root.location.copy();rot=root.rotation_euler.copy()
        root.location=(0,0,0);root.rotation_euler=(0,0,0)
        export_glb(out/'assets'/'characters'/f'{name.lower()}_proxy.glb',root)
        root.location=pos;root.rotation_euler=rot

def render_overview(out,name,actors=None):
    # A separate scene avoids production camera markers overriding the requested overview.
    production=bpy.context.scene
    old=bpy.data.scenes.get('SETVIEW_'+name)
    if old:bpy.data.scenes.remove(old)
    scene=bpy.data.scenes.new('SETVIEW_'+name);scene.world=production.world
    scene.collection.children.link(ASSET_OBJECTS[name][1])
    for light in ['SUN_Morning','SOFTBOX_'+name]:scene.collection.objects.link(bpy.data.objects[light])
    scene.render.engine='BLENDER_EEVEE_NEXT';scene.eevee.taa_render_samples=24
    scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.fps=FPS;scene.view_settings.view_transform='AgX'
    scene.camera=bpy.data.objects['CAM_'+name+'_OVERVIEW'];scene.render.filepath=str(out/'renders'/f'{name}_overview.png')
    scene['status']='TECHNICAL_WHITEBOX_SET_OVERVIEW';bpy.context.window.scene=scene
    bpy.ops.render.render(write_still=True)
    bpy.context.window.scene=production

def save_manifest(out,timeline,project_path):
    files=[]
    for path in sorted((out/'assets').rglob('*.glb')):
        data=path.read_bytes();files.append({'path':str(path.relative_to(out)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    m={'version':'V53','purpose':'WHITEBOX_PREVIS_NOT_FINAL_CINEMA','blenderVersion':bpy.app.version_string,'units':'metres','fps':FPS,'coordinateConvention':{'source':'Three.js Y-up; +Z actor forward','blender':'Z-up; -Y actor forward','sourceToBlender':'(x,y,z) -> (x,-z,y)','yaw':'source rotation Y -> Blender rotation Z','glbExport':'Y-up, already converted by Blender exporter'},'cameraConvention':{'sensorFit':'VERTICAL','sensorHeightMm':20.25,'fovYFormula':'2 * atan(20.25 / (2 * focalMm))','aspect16_9':[16,9],'portrait':'Same vertical fov, narrower horizontal field'},'sourceProject':str(project_path) if project_path else None,'setIds':SETS,'setSpatialOffsetsThree':SET_OFFSETS,'files':files,'timeline':timeline,'mouthRig':{'identity':'NEUTRAL_PROXY_NOT_MASTER','upperParent':'Marvin_Head','lowerParent':'Marvin_Jaw','jawAngleMaxDeg':22,'toothCount':'8 technical sample caps per arch; NOT CANON','audioAlignment':'NOT_APPROVED_PHONEME_ALIGNMENT','rest':'Opaque lip seal occludes grillz; lower row remains attached to Jaw'},'characterHierarchy':{id:{'name':name,'root':name+'_Root','head':name+'_Head','jaw':name+'_Jaw','body':name+'_Body','joints':[name+'_'+j for j in ['Shoulder_L','Elbow_L','Shoulder_R','Elbow_R','Hip_L','Knee_L','Hip_R','Knee_R']]} for id,name in CHARACTERS.items()},'notValidated':['MASTER likeness','final lip synchronization','final film continuity','final sound','YouTube/TikTok final renders']}
    m['sets']={}
    bpy.context.view_layer.update()
    for set_id,(root,coll) in ASSET_OBJECTS.items():
        inv=root.matrix_world.inverted()
        corners=[inv @ obj.matrix_world @ Vector(p) for obj in descendants(root) if obj.type=='MESH' for p in obj.bound_box]
        pts=[(p.x,p.z,-p.y) for p in corners]
        m['sets'][set_id]={'root':root.name,'path':f'assets/sets/{set_id}.glb','boundingBoxThree':{'min':[min(p[i] for p in pts) for i in range(3)],'max':[max(p[i] for p in pts) for i in range(3)]},'overviewCamera':PREVIEWS[set_id]}
    m['characterFiles']={name.lower():{'id':id,'path':f'assets/characters/{name.lower()}_proxy.glb',**m['characterHierarchy'][id]} for id,name in CHARACTERS.items()}
    (out/'reports'/'asset_manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2))
    (out/'assets'/'set_camera_presets.json').write_text(json.dumps(PREVIEWS,ensure_ascii=False,indent=2))

def setup_scene():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.name!='Collection':bpy.data.collections.remove(c)
    scene=bpy.context.scene;scene.name='ANGLE_MORT_S01_PREVIS'
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    scene.render.engine='BLENDER_EEVEE_NEXT';scene.eevee.taa_render_samples=16
    scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.fps=FPS
    scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.80,.83,.86,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.55
    scene.view_settings.view_transform='AgX';scene.render.film_transparent=False
    material('white',(.82,.84,.85));material('paper',(.67,.71,.73));material('road',(.47,.52,.55));material('mid',(.34,.39,.41));material('ink',(.055,.075,.09));material('glass',(.23,.30,.34),.08,.35);material('rubber',(.12,.15,.17));material('lip',(.48,.52,.54));material('cavity',(.008,.012,.015));material('gold',(.83,.55,.15),.92,.20)
    light=bpy.data.lights.new('SUN_Morning','SUN');light.energy=2.2;light.angle=math.radians(18)
    ob=bpy.data.objects.new('SUN_Morning',light);scene.collection.objects.link(ob);ob.rotation_euler=(math.radians(27),math.radians(-20),math.radians(-35))
    for name,offset in SET_OFFSETS.items():
        o=Vector(offset);area('SOFTBOX_'+name,Vector((-8,12,8))+o,Vector((0,0,0))+o,1800,10)

def args():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--project');p.add_argument('--render',action='store_true');p.add_argument('--update-only',action='store_true');p.add_argument('--render-sets',default='ti_marche,station_service,petites_rues,utilitaire,carrefour_bloque,route_port,port_controle')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])

def main():
    a=args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    for d in ['assets/sets','assets/characters','renders','reports']:(out/d).mkdir(parents=True,exist_ok=True)
    project=json.loads(Path(a.project).read_text()) if a.project else None
    if a.update_only:
        bpy.ops.wm.open_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'))
        for name in SETS:
            root=bpy.data.objects['SET_'+name];ASSET_OBJECTS[name]=(root,root.users_collection[0])
        for name in SETS:
            cam=bpy.data.objects['CAM_'+name+'_OVERVIEW'];PREVIEWS[name]={'position':list(cam['positionThree']),'target':list(cam['targetThree']),'focalMm':cam.data.lens}
        for id,name in CHARACTERS.items():
            bpy.data.objects[name+'_Root']['character_id']=id
        MATS.update({m.name:m for m in bpy.data.materials})
    else:
        setup_scene();construct_sets()
        for name,(root,coll) in ASSET_OBJECTS.items():
            export_glb(out/'assets'/'sets'/f'{name}.glb',root)
            root.location=B(SET_OFFSETS[name])
        for id,name in CHARACTERS.items():
            root,coll=actor(name,id)
            export_glb(out/'assets'/'characters'/f'{name.lower()}_proxy.glb',root)
            root.location=B((0,0,60))
    ensure_vehicles(out)
    refresh_character_glbs(out)
    timeline=integrate_timeline(project or default_project())
    if a.project:
        raw=Path(a.project).read_bytes()
        embedded=bpy.data.texts.get('ANGLE_MORT_PROJECT_JSON') or bpy.data.texts.new('ANGLE_MORT_PROJECT_JSON')
        embedded.clear();embedded.write(raw.decode('utf-8'))
        bpy.context.scene['sourceProjectSha256']=hashlib.sha256(raw).hexdigest()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'),compress=True)
    save_manifest(out,timeline,a.project)
    if a.render:
        for name in a.render_sets.split(','):
            render_overview(out,name.strip())
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'),compress=True)
    print('ANGLE_MORT_BUILD_COMPLETE',json.dumps({'sets':len(SETS),'characters':4,'shots':len(timeline),'frames':bpy.context.scene.frame_end,'blend':str(out/'ANGLE_MORT_STUDIO_V53.blend')}))

if __name__=='__main__':main()

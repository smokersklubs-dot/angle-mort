
import bpy, math, json, os
from mathutils import Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
GLB=os.path.join(ROOT,"SET004_Maquette_Geometrique_V2_Enrichie.glb")
CAMS=os.path.join(ROOT,"SET004_Cameras_C1-C8_Cadrages_V3.json")
OUT=os.path.join(ROOT,"SET004_Blender_Rendus_V3")
os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=GLB)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=48
scene.render.resolution_x=1280
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.world.color=(0.28,0.28,0.28)
# Materials are assigned by existing mesh names; no geometry is changed.
def material(name,hexcode,rough=.65,metal=0.0):
    h=hexcode.lstrip('#')
    rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    m=bpy.data.materials.new(name)
    m.diffuse_color=tuple(linear(x) for x in rgb)+(1,)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=m.diffuse_color
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metal
    return m
wood=material("Bois foncé SET004","#63422e",.72)
floor=material("Carrelage grès","#b7a18c",.85)
steel=material("Inox cuisine","#aab4b9",.28,.75)
cream=material("Enduit intérieur","#e2d5bd",.9)
door=material("Bois porte","#744c31",.58)
glass=material("Vitrage bleu doux","#8ac1c9",.2)
shelf=material("Rayonnages","#727b7e",.45,.65)
for obj in bpy.context.scene.objects:
    if obj.type!='MESH':continue
    n=obj.name.lower()
    mat= (glass if "glass" in n else steel if any(w in n for w in ["kitchen_","sink_","fridge","hood","cooktop"]) else
          shelf if any(w in n for w in ["reserve_shelf"]) else door if "leaf" in n else
          floor if "floor" in n else wood if any(w in n for w in ["counter","wood","table"]) else cream)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
# No architectural geometry additions. Ceiling exists in V2.
def area_light(name,location,power,size):
    bpy.ops.object.light_add(type='AREA',location=location)
    o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size
    o.rotation_euler=(Vector((location[0],location[1],0))-o.location).to_track_quat('-Z','Y').to_euler()
for i,(x,y) in enumerate([(2,2),(5,2),(2,6),(5,6),(10.7,4.2),(11,6.7),(14.5,5),(10.5,1.5),(14,1.5)]):
    area_light("Softbox intérieure %02d"%i,(x,y,2.75),140,1.4)
# Exterior fill without altering walls/windows
area_light("Lumière extérieure sud",(8,-3,4.2),900,7)
area_light("Lumière extérieure nord",(8,11,4.2),700,7)
data=json.load(open(CAMS,encoding="utf8"))
for name,config in data["cameras"].items():
    bpy.ops.object.camera_add(location=config["position"])
    cam=bpy.context.object;cam.name="SET004_"+name
    target=Vector(config["target"])
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type="PERSP";cam.data.lens=22 if name in ("C5","C6","C7") else 28
    cam.data.clip_start=.03;cam.data.clip_end=100
    scene.camera=cam
    scene.render.filepath=os.path.join(OUT,name+".png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"SET004_Blender_Scene_V3.blend"))
print("Rendus enregistrés:",OUT)

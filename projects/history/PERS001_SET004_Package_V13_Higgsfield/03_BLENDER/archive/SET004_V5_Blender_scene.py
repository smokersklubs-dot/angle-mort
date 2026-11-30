"""SET-004 V5 — run via Blender: blender -b -P SET004_V5_Blender_scene.py
Imports the V5 GLB, assigns indicative PBR materials and six cameras, adds practical lighting,
saves a .blend, renders one technical preview. Character assets intentionally excluded.
"""
import bpy, math, os
from mathutils import Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
GLB=os.path.join(ROOT,'SET004_V5_geometrie_corrigee.glb')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=GLB)
# imported glTF names preserve prefix when possible
for obj in bpy.context.scene.objects:
 if obj.type!='MESH':continue
 n=obj.name.lower()
 palette={'wall':(.70,.41,.15,.88,.0),'sill':(.70,.41,.15,.88,.0),'lintel':(.70,.41,.15,.88,.0),'roof':(.45,.055,.063,.47,.42),'post':(.01,.49,.50,.44,.0),'frame':(.32,.038,.065,.46,.2),'glass':(.40,.72,.74,.08,.0),'floor':(.60,.43,.25,.70,.0),'counter':(.31,.115,.052,.58,.0),'chair':(.11,.39,.40,.51,.0),'table':(.27,.12,.052,.56,.0),'stool':(.27,.12,.052,.56,.0),'kitchen':(.43,.49,.53,.23,.82),'storage':(.27,.12,.052,.60,.0)}
 key=next((k for k in palette if k in n),None)
 if key:
  r,g,b,rough,metal=palette[key]
  mat=bpy.data.materials.new('V5-PBR-'+key)
  mat.use_nodes=True
  bs=mat.node_tree.nodes.get('Principled BSDF')
  bs.inputs['Base Color'].default_value=(r,g,b,1)
  bs.inputs['Roughness'].default_value=rough
  bs.inputs['Metallic'].default_value=metal
  if key=='glass':
   if 'Transmission Weight' in bs.inputs:bs.inputs['Transmission Weight'].default_value=.88
   elif 'Transmission' in bs.inputs:bs.inputs['Transmission'].default_value=.88
   bs.inputs['Roughness'].default_value=.09
  obj.data.materials.clear();obj.data.materials.append(mat)
# Light + optional visible guide asset separate from geometry
def aim(obj,target):obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def area(name,xyz,target,power=400,size=2.2,temp=3200):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
 if hasattr(data,'use_nodes') and data.use_nodes:
  pass
 ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);ob.location=xyz;aim(ob,target)
for i,(xyz,target,energy) in enumerate([((3,9.5,3.05),(3,9.5,1),350),((9,9.5,3.05),(9,9.5,1),350),((4.2,4.3,2.95),(4.2,4.3,.7),400),((8.2,4.3,2.95),(8.2,4.3,.7),400)]):area('SET004-lumiere-%02d'%(i+1),xyz,target,energy)
sun=bpy.data.lights.new('SOLEIL-Caribbean-day','SUN');sun.energy=2.5
obj=bpy.data.objects.new('SOLEIL-Caribbean-day',sun);bpy.context.collection.objects.link(obj);obj.rotation_euler=(math.radians(35),math.radians(-22),math.radians(40))
CAM=[('CAM-A',6,13.5,1.6,6,5,1.5,28),('CAM-B',4.6,6.6,1.5,5.2,5.5,1.4,50),('CAM-C',7.1,6.6,1.5,5.2,5.5,1.4,50),('CAM-D',3.3,3.2,1.6,1.5,2.4,1.2,35),('CAM-E',13.8,9.5,1.7,6,9.5,1.3,35),('CAM-F',5.5,4.3,1.6,7.1,4.8,1.5,24)]
for name,x,y,z,tx,ty,tz,lens in CAM:
 data=bpy.data.cameras.new(name);data.lens=lens;ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);ob.location=(x,y,z);aim(ob,(tx,ty,tz))
# Important: roof is separate to allow hide for interior shots without moving it.
roof=[o for o in bpy.context.scene.objects if 'ROOF' in o.name.upper()]
# Put roof in separate collection for easy toggling
coll=bpy.data.collections.new('TOITURES_MASQUER_POUR_DIALOGUES');bpy.context.scene.collection.children.link(coll)
for obj in roof:
 for c in list(obj.users_collection):c.objects.unlink(obj)
 coll.objects.link(obj)
# World and render settings
world=bpy.context.scene.world or bpy.data.worlds.new('World');bpy.context.scene.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.28,.40,.53,1);bg.inputs['Strength'].default_value=.6
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=32
sc.render.resolution_x=1600;sc.render.resolution_y=900;sc.render.resolution_percentage=100
if hasattr(sc,'view_settings'):
 try:sc.view_settings.view_transform='AgX'
 except:pass
# overview camera outside, avoid character portrait until MASTER validation
sc.camera=bpy.data.objects['CAM-A']
sc.render.filepath=os.path.join(ROOT,'SET004_V5_apercu_Blender.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'SET004_V5_scene_complete.blend'))
# render disabled by default; run with -- --render to opt in
import sys
if '--render' in sys.argv:bpy.ops.render.render(write_still=True)
print('SET004 V5 saved. Six real Blender cameras, 5 lights, no characters. GLB geometry imported.')

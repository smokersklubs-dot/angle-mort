"""SET-004 V6 cinema lighting and shot deck.
Usage in Blender 4.x: blender -b -P SET004_V6_Cinema_Blender.py -- --render
Without --render: builds scene and saves BLEND, no renders. Never substitutes PERS-001.
"""
import bpy, math, os, sys, json
from mathutils import Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
SOURCE=os.path.join(ROOT,'SET004_V5_geometrie_corrigee.glb')
OUT=os.path.join(ROOT,'SET004_V6_renders')
os.makedirs(OUT,exist_ok=True)
if not os.path.isfile(SOURCE): raise FileNotFoundError(SOURCE)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=SOURCE)
scene=bpy.context.scene
# Single materials shared across corresponding geometry; procedural texture in place of missing licensed maps.
MATERIALS={
 'stucco':((.67,.35,.11,1),.9,0,.25), 'roof':((.49,.045,.047,1),.47,.30,.18),
 'turquoise':((.025,.36,.37,1),.53,0,.12), 'burgundy':((.30,.025,.046,1),.45,0,.12),
 'wood':((.23,.09,.035,1),.62,0,.27),'floor':((.45,.32,.23,1),.82,0,.13),
 'glass':((.73,.88,.91,1),.10,0,.0),'steel':((.47,.53,.56,1),.23,.82,.08),
 'leaves':((.07,.26,.06,1),.68,0,.22),'neutral':((.45,.39,.30,1),.7,0,.12)
}
MATS={}
for name,(rgba,rough,metal,bump) in MATERIALS.items():
 mat=bpy.data.materials.new('SET004-V6-'+name);mat.use_nodes=True
 nodes=mat.node_tree.nodes;bs=nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=rgba
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if name=='glass':
  if 'Transmission Weight' in bs.inputs:bs.inputs['Transmission Weight'].default_value=.91
  elif 'Transmission' in bs.inputs:bs.inputs['Transmission'].default_value=.91
 if bump:
  noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=130 if name=='stucco' else 45
  noise.inputs['Detail'].default_value=3
  b=nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.12 if name=='stucco' else .065
  b.inputs['Distance'].default_value=bump*.025
  mat.node_tree.links.new(noise.outputs['Fac'],b.inputs['Height']);mat.node_tree.links.new(b.outputs['Normal'],bs.inputs['Normal'])
 MATS[name]=mat
for obj in list(scene.objects):
 if obj.type!='MESH':continue
 n=obj.name.lower()
 if 'glass' in n:nm='glass'
 elif 'roof' in n:nm='roof'
 elif any(t in n for t in ['wall','sill','lintel']):nm='stucco'
 elif any(t in n for t in ['window-frame','post','rail']):nm='turquoise'
 elif any(t in n for t in ['door','shutter']):nm='burgundy'
 elif any(t in n for t in ['kitchen','fridge','metal','hood']):nm='steel'
 elif any(t in n for t in ['table','chair','counter','stool','storage','shelf']):nm='wood'
 elif 'floor' in n:nm='floor'
 else:nm='neutral'
 obj.data.materials.clear();obj.data.materials.append(MATS[nm])
# Roof collection toggle means interiors can be reviewed without roof blocking light.
roof_coll=bpy.data.collections.new('SET004_TOIT_VISIBLE_EXTERIEURS');scene.collection.children.link(roof_coll)
for obj in list(scene.objects):
 if obj.type=='MESH' and 'roof' in obj.name.lower():
  for c in list(obj.users_collection):c.objects.unlink(obj)
  roof_coll.objects.link(obj)

def look(obj,target):obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def area(name,xyz,target,power,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=xyz;look(o,target);return o
# Practical lighting positioned to preserve kitchen-service/salle sightlines.
PRACTICALS=[
 area('PRATIQUE_TERRASSE_1',(3,9.7,3),(3,9.5,1),260,2,(1,.77,.50)),
 area('PRATIQUE_TERRASSE_2',(9,9.7,3),(9,9.5,1),260,2,(1,.77,.50)),
 area('PRATIQUE_SALLE_1',(5.3,4.5,3),(5.3,4.5,.8),270,2,(1,.81,.64)),
 area('PRATIQUE_SALLE_2',(9,4.5,3),(9,4.5,.8),270,2,(1,.81,.64)),
 area('PRATIQUE_COMPTOIR',(2,3.7,2.7),(2,3,1.0),180,1.6,(1,.82,.69))]
sun_data=bpy.data.lights.new('SOLEIL_EXTERIEUR','SUN');sun=bpy.data.objects.new('SOLEIL_EXTERIEUR',sun_data)
scene.collection.objects.link(sun);sun.rotation_euler=(math.radians(34),math.radians(-24),math.radians(32))
world=bpy.data.worlds.new('SET004_CIEL');scene.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
# Position B/C opposite each other for shot-reverse shot; stand-ins deliberately not rendered.
SHOTS=[
 ('CAM-A_FACADE', (6,15.0,2.05),(6,6.4,1.75),28,'EXTERIEUR'),
 ('CAM-B_PERS001', (6.28,4.46,1.55),(4.67,5.62,1.45),65,'DIALOGUE'),
 ('CAM-C_CONTRECHAMP', (4.0,6.63,1.55),(5.79,5.4,1.45),65,'DIALOGUE'),
 ('CAM-D_COMPTOIR',(3.6,3.4,1.65),(1.7,3,1.3),40,'SERVICE'),
 ('CAM-E_TERRASSE',(13.7,9.5,1.8),(6,9.5,1.5),35,'EXTERIEUR'),
 ('CAM-F_SALLE_LARGE',(6,7.1,1.8),(7,3.65,1.45),28,'SALLE')]
for name,xyz,target,lens,kind in SHOTS:
 d=bpy.data.cameras.new(name);d.lens=lens;d.sensor_width=36
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=xyz;look(o,target)
 o['shot_type']=kind;o['target_xyz']=str(target)
scene.render.engine='CYCLES';scene.cycles.samples=64
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
try:scene.view_settings.view_transform='AgX'
except:pass
STATES={'JOUR':{'sun':2.4,'ambient':.7,'practical':.45,'sky':(.43,.62,.83,1)},
        'SOIR':{'sun':.38,'ambient':.3,'practical':1.20,'sky':(.45,.28,.22,1)},
        'NUIT':{'sun':0,'ambient':.10,'practical':1.55,'sky':(.075,.13,.22,1)}}
def apply_state(state):
 v=STATES[state];sun_data.energy=v['sun'];bg.inputs['Color'].default_value=v['sky'];bg.inputs['Strength'].default_value=v['ambient']
 for i,p in enumerate(PRACTICALS):p.data.energy=[260,260,270,270,180][i]*v['practical']
# Default working shot and lighting
apply_state('JOUR');scene.camera=bpy.data.objects['CAM-A_FACADE']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'SET004_V6_Cinema.blend'))
if '--render' in sys.argv:
 # Only render the selected technical shots; no actors, no generated faces.
 for state in STATES:
  apply_state(state)
  for shot in ['CAM-A_FACADE','CAM-B_PERS001','CAM-C_CONTRECHAMP','CAM-F_SALLE_LARGE']:
   scene.camera=bpy.data.objects[shot]
   # Hide roof for indoor shots without modifying persistent geometry.
   roof_coll.hide_render=shot not in ['CAM-A_FACADE']
   scene.render.filepath=os.path.join(OUT,'SET004_V6_'+state+'_'+shot+'.png')
   bpy.ops.render.render(write_still=True)
  roof_coll.hide_render=False
 print('12 renders produced',OUT)
print('V6 scene saved, objects:',len(scene.objects),'cameras: 6, practicals: 5, sun: 1. Render flag:', '--render' in sys.argv)

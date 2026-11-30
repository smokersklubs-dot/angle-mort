#!/usr/bin/env python3
"""Blender 5.x: import locally generated portrait-projection rigs for manual sculpting.

Run with `blender --background --python tools/blender_import_photo_proxies_v36.py`.
This is a VIEW-LIMITED PHOTO-BASED PROXY, not a reconstructed 360° likeness.
Blender preserves the user's control over the mesh and shape keys.
"""
import pathlib
try:
 import bpy
except ImportError:
 raise SystemExit('Run this script inside Blender 5.x (bpy is not installed in plain Python).')

ROOT=pathlib.Path(__file__).resolve().parents[1]
DEST=ROOT/'output'/'ANGLE_MORT_V36_PHOTO_PROXY_EDITABLE.blend'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
if bpy.context.scene.world:
 bpy.context.scene.world.color=(.055,.063,.075)

for x,(name,filename) in enumerate([
 ('MARVIN','MARVIN_PHOTO_PROXY_FACIAL_RIG_V36.glb'),
 ('CARLA','CARLA_PHOTO_PROXY_FACIAL_RIG_V36.glb')
]):
 before=set(bpy.data.objects)
 bpy.ops.import_scene.gltf(filepath=str(ROOT/'assets'/'rigs'/filename))
 new_objects=[o for o in bpy.data.objects if o not in before]
 for obj in new_objects:
  # Offset only imported top-level objects to keep parented jaw/grillz hierarchy.
  if obj.parent is None: obj.location.x+=(-1.1 if x==0 else 1.1)
  obj['angle_mort_person']=name
  obj['isCanonicalMasterFace']=False
 photo_mesh=[o for o in new_objects if o.type=='MESH' and ('PhotoMaster' in o.name or 'FACE_PHOTOGRAMMETRY' in o.name)]
 print(name,'objects',len(new_objects),'photographic meshes',len(photo_mesh))
 for obj in photo_mesh:
  if obj.data.shape_keys:
   print(name,'SHAPE KEYS',[key.name for key in obj.data.shape_keys.key_blocks])
  else:print('WARNING no shape keys found in',obj.name)

# Empty marker for sculpt workflow; does not fabricate missing facial geometry.
bpy.ops.object.empty_add(type='PLAIN_AXES',location=(0,1.5,0))
marker=bpy.context.object;marker.name='V36_VIEW_CONSTRAINED_PROXIES_NOT_FINAL_HEADS'

# Neutral studio illumination.
for name,location,power in [('KEY',(-2,3,4),700),('FILL',(2,2,4),350)]:
 bpy.ops.object.light_add(type='AREA',location=location)
 light=bpy.context.object;light.name='V36_'+name;light.data.energy=power;light.data.shape='DISK';light.data.size=4

bpy.ops.object.camera_add(location=(0,2,6.5))
cam=bpy.context.object;cam.name='V36_CAMERA_PREVIEW';cam.rotation_euler=(0,0,0)
from mathutils import Vector
cam.rotation_euler=(Vector((0,1.35,0))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
bpy.context.scene.render.resolution_x=1400
bpy.context.scene.render.resolution_y=700
bpy.context.scene.render.resolution_percentage=100
bpy.context.scene.render.engine='BLENDER_EEVEE_NEXT'
DEST.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(DEST))
print('Saved',DEST,'— Blender sculpt/edit starting point, NOT a true 360-degree facial scan')

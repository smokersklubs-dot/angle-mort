# ANGLE MORT / PERS-003 DYLAN - IMPORT INTO BLENDER 4.2+
# Open Blender > Scripting > Open this file > Run Script.
# Run with this script inside the extracted project's blender/ folder.
import bpy, os, math
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AS=os.path.join(ROOT,'assets_glb')
items=[('DYLAN_CORPS','DYLAN_01_CORPS_TETE_CORNROWS.glb',(0,0,0)),('DYLAN_VETEMENTS','DYLAN_02_VETEMENTS_MODULAIRES.glb',(0,0,0)),('DYLAN_BIJOUX','DYLAN_03_BIJOUX_SEPARES.glb',(0,0,0)),('DYLAN_TMAX','DYLAN_04_TMAX_BLOCAGE_3D.glb',(2.8,0,0))]
# Non-destructive import: creates a new scene rather than clearing your existing work
scene=bpy.data.scenes.new('ANGLE_MORT_PERS003_DYLAN_BLOCKOUT')
bpy.context.window.scene=scene
for collection_name,filename,position in items:
    coll=bpy.data.collections.new(collection_name)
    scene.collection.children.link(coll)
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(AS,filename))
    added=set(bpy.data.objects)-before
    for obj in added:
        for c in list(obj.users_collection):c.objects.unlink(obj)
        coll.objects.link(obj)
        obj.location += Vector(position)
# Floor
bpy.ops.mesh.primitive_plane_add(size=9,location=(1.0,0,-0.015))
floor=bpy.context.object;floor.name='ENV_floor'
# Studio camera
bpy.ops.object.camera_add(location=(4.8,-7.4,3.1))
cam=bpy.context.object;cam.name='CAM_overview'
direction=Vector((1.1,0,1.0))-cam.location
cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler();scene.camera=cam
for name,loc,power,size in [('KEY',(0,-3,5),1300,4),('FILL',(4,2,3),850,3)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    lamp=bpy.context.object;lamp.name='LGT_'+name;lamp.data.energy=power;lamp.data.shape='DISK';lamp.data.size=size
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.world.color=(.16,.16,.16)
# Save without overwriting existing scene
out=os.path.join(ROOT,'ANGLE_MORT_DYLAN_BLOCKOUT.blend')
if os.path.exists(out):
    base,ext=os.path.splitext(out);n=2
    while os.path.exists(f'{base}_v{n}{ext}'):n+=1
    out=f'{base}_v{n}{ext}'
bpy.ops.wm.save_as_mainfile(filepath=out)
print('CREATED:',out)
print('NOTE: geometry is concept blockout only; NOT rigged, NOT likeness verified.')

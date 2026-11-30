"""Export the existing native jaw demonstration as one playable GLB clip."""
import bpy, sys, argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--out',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.out)
bpy.ops.wm.open_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'))
bpy.context.window.scene=bpy.data.scenes['MARVIN_JAW_TECHNICAL_60F']
bpy.context.scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
root=bpy.data.objects['QA_Marvin_Root']
for obj in [root]+list(root.children_recursive):obj.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(out/'assets'/'characters'/'marvin_jaw_test_animated.glb'),export_format='GLB',use_selection=True,use_active_scene=True,export_yup=True,export_apply=True,export_animations=True,export_animation_mode='SCENE',export_anim_scene_split_object=False,export_nla_strips_merged_animation_name='Marvin_Jaw_Technical_60F',export_frame_range=True,export_extras=True)

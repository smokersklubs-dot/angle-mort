"""Clear standing actors' sight lines without changing the conductor cameras."""
import bpy, sys, json, argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_studio as studio
p=argparse.ArgumentParser();p.add_argument('--out',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.out)
bpy.ops.wm.open_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'))
prod=bpy.data.scenes['ANGLE_MORT_S01_PREVIS'];bpy.context.window.scene=prod
van=bpy.data.objects['VAN_carrefour_bloque'];van.location=studio.B((0,0,-3))
van['dialogueClearance']='Behind standing actors; cameras and actor coordinates preserved.'
root=bpy.data.objects['SET_carrefour_bloque'];saved=root.location.copy();root.location=(0,0,0)
studio.export_glb(out/'assets'/'sets'/'carrefour_bloque.glb',root);root.location=saved
studio.ASSET_OBJECTS['carrefour_bloque']=(root,root.users_collection[0])
studio.render_overview(out,'carrefour_bloque')
prod.frame_set(3601);bpy.ops.wm.save_as_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'),compress=True)
report={'scope':'WHITEBOX_PROPOSED_GEOMETRY_ONLY','object':'VAN_carrefour_bloque','beforeThree':[0,0,0],'afterThree':[0,0,-3],'reason':'Van body blocked opposite-side close cameras on standing Marvin/Dylan. Van remains adjacent, behind their conversation line.','projectJsonChanged':False,'actorPositionsChanged':False,'cameraPositionsChanged':False}
(out/'reports'/'crossroad_clearance_adjustment.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('CROSSROAD_CLEARANCE_COMPLETE')

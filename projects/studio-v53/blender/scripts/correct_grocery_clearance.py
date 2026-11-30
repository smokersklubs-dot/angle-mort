"""Move only the proposed grocery barricade band beyond dialogue cameras."""
import bpy, sys, json, argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_studio as studio
p=argparse.ArgumentParser();p.add_argument('--out',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.out)
bpy.ops.wm.open_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'))
prod=bpy.data.scenes['ANGLE_MORT_S01_PREVIS'];bpy.context.window.scene=prod
root=bpy.data.objects['SET_ti_marche'];changes=[]
if root.get('dialogueClearanceRevision')!='barriers_beyond_cameras_z7_8':
    for obj in root.children:
        if obj.name.startswith('TiMarche_Barricade') or obj.name.startswith('TiMarche_Tire'):
            before=[obj.location.x,obj.location.z,-obj.location.y]
            obj.location.y-=6.2
            after=[obj.location.x,obj.location.z,-obj.location.y]
            changes.append({'object':obj.name,'beforeThree':before,'afterThree':after})
    root['dialogueClearanceRevision']='barriers_beyond_cameras_z7_8'
saved=root.location.copy();root.location=(0,0,0)
studio.export_glb(out/'assets'/'sets'/'ti_marche.glb',root);root.location=saved
studio.ASSET_OBJECTS['ti_marche']=(root,root.users_collection[0])
studio.render_overview(out,'ti_marche')
prod.frame_set(3601)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'),compress=True)
report={'reason':'Technical barrier positions masked the lower actor silhouettes in P02_S01. Road blockage retained beyond the dialogue cameras.','scope':'WHITEBOX_PROPOSED_GEOMETRY_ONLY','projectJsonChanged':False,'actorPositionsChanged':False,'cameraPositionsChanged':False,'changes':changes}
(out/'reports'/'grocery_clearance_adjustment.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('GROCERY_CLEARANCE_COMPLETE',len(changes))

"""Apply the documented front-headrest cutaway to existing native timeline."""
import bpy, sys, json, argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_studio as studio
p=argparse.ArgumentParser();p.add_argument('--out',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.out)
project=json.loads((out.parent/'content'/'project.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'))
prod=bpy.data.scenes['ANGLE_MORT_S01_PREVIS'];bpy.context.window.scene=prod
studio.apply_vehicle_cutaway(project['shots']);studio.key_interpolation();prod.frame_set(3601)
prod['vehicleCutaway']='Hide only two front headrests for utilitaire_M/utilitaire_D rear-seat cameras; no camera or actor displacement.'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'),compress=True)
report={'scope':'WHITEBOX_TECHNICAL_CUTAWAY','objects':['VAN_MAIN_Headrest','VAN_MAIN_Headrest.002'],'cameraIds':['utilitaire_M','utilitaire_D'],'shots':[s['id']for s in project['shots']if s['setId']=='utilitaire' and s['camera']['id']in ['utilitaire_M','utilitaire_D']],'projectJsonChanged':False,'actorPositionsChanged':False,'cameraPositionsChanged':False,'fourSeatsRetained':True}
(out/'reports'/'vehicle_cutaway.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('VEHICLE_CUTAWAY_COMPLETE',report['shots'])

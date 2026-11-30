"""Apply the two authorized 28 mm rear-pair framing adjustments only."""
import bpy,sys,json,hashlib,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--out',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.out)
project_path=out.parent/'content'/'project.json';raw=project_path.read_bytes();project=json.loads(raw)
bpy.ops.wm.open_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'))
for shot in project['shots']:
    if shot['id'] in ['P04_S04','P04_S12']:
        camera=bpy.data.objects['SHOTCAM_'+shot['id']]
        camera.data.lens=shot['camera']['focalMm']
        camera['previsFramingRevision']='Rear pair 28 mm; both outer facial silhouettes cleared; geometry retained.'
text=bpy.data.texts.get('ANGLE_MORT_PROJECT_JSON') or bpy.data.texts.new('ANGLE_MORT_PROJECT_JSON')
text.clear();text.write(raw.decode('utf-8'))
scene=bpy.data.scenes['ANGLE_MORT_S01_PREVIS'];bpy.context.window.scene=scene
scene['sourceProjectSha256']=hashlib.sha256(raw).hexdigest();scene.frame_set(3601)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'),compress=True)
print('REAR_FOCALS_PATCHED',28,hashlib.sha256(raw).hexdigest())

"""Render exact production cameras as small native Blender shot thumbnails."""
import bpy, json, sys, argparse, time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--shots',default='all');p.add_argument('--sets');p.add_argument('--samples',type=int,default=8)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.out)
project=json.loads((out.parent/'content'/'project.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'))
scene=bpy.data.scenes['ANGLE_MORT_S01_PREVIS'];bpy.context.window.scene=scene
scene.render.engine='BLENDER_EEVEE_NEXT';scene.eevee.taa_render_samples=a.samples
scene.render.resolution_x=640;scene.render.resolution_y=360;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
dest=out/'renders'/'shots';dest.mkdir(parents=True,exist_ok=True)
requested=set(a.shots.split(','));sets=set(a.sets.split(',')) if a.sets else None
shots=[s for s in project['shots'] if (a.shots=='all' or s['id'] in requested) and (sets is None or s['setId'] in sets)]
report=[];begin=time.monotonic()
for shot in shots:
    frame=int(shot['startFrame'])+max(1,int(shot['durationFrames'])//2)
    scene.frame_set(frame)
    scene.camera=bpy.data.objects['SHOTCAM_'+shot['id']]
    scene.render.filepath=str(dest/(shot['id']+'.png'))
    start=time.monotonic();bpy.ops.render.render(write_still=True)
    report.append({'id':shot['id'],'frame':frame,'camera':scene.camera.name,'setId':shot['setId'],'file':str(Path('renders')/'shots'/(shot['id']+'.png')),'seconds':round(time.monotonic()-start,3)})
    print('THUMBNAIL',json.dumps(report[-1]),flush=True)
result={'purpose':'ACTUAL_BLENDER_PREVIS_CAMERA_THUMBNAILS_NOT_CINEMA_FRAMES','resolution':[640,360],'samples':a.samples,'renderSeconds':round(time.monotonic()-begin,3),'shots':report}
tag='sets_'+a.sets if a.sets else ('all' if a.shots=='all' else 'review')
(out/'reports'/('shot_thumbnails_'+tag+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2))
print('THUMBNAIL_COMPLETE',len(report),result['renderSeconds'],flush=True)

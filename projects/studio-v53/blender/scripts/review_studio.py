"""Add an isolated 2.5 s technical jaw-control scene; verify native asset structure.

This silent mannequin exercise is NOT the corrected cinema shot or approved voice.
Usage: blender -b --python scripts/review_studio.py -- --out /path/to/blender
Optional --render-animation produces 60 PNG frames (24 fps), for a silent control MP4.
"""
import bpy, json, sys, math, argparse
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_studio as studio

def clone_character(name,scene):
    source=bpy.data.objects[name+'_Root']; clones={}
    for obj in studio.descendants(source):
        new=obj.copy(); new.animation_data_clear(); new.name='QA_'+obj.name
        scene.collection.objects.link(new); new.hide_render=False; new.hide_viewport=False
        clones[obj]=new
    for obj,new in clones.items():
        new.parent=clones.get(obj.parent)
    return clones[source]

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--render-animation',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.out)
    bpy.ops.wm.open_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'))
    prod=bpy.context.scene
    if prod.get('mouthSealV53Revision')!='volume':
        for name in studio.CHARACTERS.values():
            seal=bpy.data.objects[name+'_ClosedLipSeal']
            action=seal.animation_data.action if seal.animation_data else None
            if action:
                fx=action.fcurves.find('scale',index=0);fy=action.fcurves.find('scale',index=1);fz=action.fcurves.find('scale',index=2)
                if fx and fy and fz:
                    for x,y,z in zip(fx.keyframe_points,fy.keyframe_points,fz.keyframe_points):
                        closing=z.co.y/(.022*.52);x.co.y*=closing;y.co.y=.065*.52*closing
        prod['mouthSealV53Revision']='volume'
    # Keep editing viewport presence identical to rendered actor presence.
    for name in studio.CHARACTERS.values():
        for obj in studio.descendants(bpy.data.objects[name+'_Root']):
            action=obj.animation_data.action if obj.animation_data else None
            source=action.fcurves.find('hide_render') if action else None
            if source and not action.fcurves.find('hide_viewport'):
                target=action.fcurves.new('hide_viewport');target.keyframe_points.add(len(source.keyframe_points))
                for origin,key in zip(source.keyframe_points,target.keyframe_points):key.co=origin.co;key.interpolation='CONSTANT'
    report={'blendVersion':bpy.app.version_string,'productionScene':prod.name,'frameStart':prod.frame_start,'frameEnd':prod.frame_end,'fps':prod.render.fps,'durationSeconds':prod.frame_end/prod.render.fps,'cameraMarkers':len(prod.timeline_markers),'setCollections':len([c for c in bpy.data.collections if c.name.startswith('SET__')]),'checks':[]}
    def check(name,ok,evidence):report['checks'].append({'name':name,'pass':bool(ok),'evidence':evidence})
    check('600_second_timeline',prod.frame_end==14400 and prod.render.fps==24,prod.frame_end)
    check('60_camera_segments',len(prod.timeline_markers)==60,len(prod.timeline_markers))
    check('upper_grillz_skull_parent',bpy.data.objects['Marvin_UpperGrillz'].parent.name=='Marvin_Head',bpy.data.objects['Marvin_UpperGrillz'].parent.name)
    check('lower_grillz_jaw_parent',bpy.data.objects['Marvin_LowerGrillz'].parent.name=='Marvin_Jaw',bpy.data.objects['Marvin_LowerGrillz'].parent.name)
    check('jaw_parent_head',bpy.data.objects['Marvin_Jaw'].parent.name=='Marvin_Head',bpy.data.objects['Marvin_Jaw'].parent.name)
    for id,name in studio.CHARACTERS.items():
        obj=bpy.data.objects[name+'_Root'];check(name+'_identity_metadata',obj.get('character_id')==id,obj.get('character_id'))
    # Source [0, end) frames map to native [1, end] without missing frames.
    project=json.loads(Path(studio.__file__).resolve().parents[2].joinpath('content','project.json').read_text())
    for s in project['shots']:
        cam=bpy.data.objects.get('SHOTCAM_'+s['id'])
        prod.frame_set(int(s['startFrame'])+1)
        start_camera=next((k for k in s['camera'].get('keyframes',[]) if k['frame']==0),s['camera'])
        off=Vector(studio.SET_OFFSETS[s['setId']]); expected=studio.B(Vector(start_camera['position'])+off)
        check(s['id']+'_camera_translation',cam is not None and (cam.location-expected).length<1e-4,round((cam.location-expected).length,7) if cam else None)
    report['status']='TECHNICAL_PASS' if all(x['pass'] for x in report['checks']) else 'TECHNICAL_FAIL'
    report['limitations']=['Whitebox metric dimensions are proposals, not measured canon.','No MASTER 3D likeness.','No approved audio in the jaw-control scene.','No acoustic phoneme alignment.','No corrected cinema delivered by this Blender project.']

    for old_obj in list(bpy.data.objects):
        if old_obj.name.startswith('QA_'):bpy.data.objects.remove(old_obj,do_unlink=True)
    for old in list(bpy.data.scenes):
        if old.name=='MARVIN_JAW_TECHNICAL_60F':bpy.data.scenes.remove(old)
    qa=bpy.data.scenes.new('MARVIN_JAW_TECHNICAL_60F');qa.world=prod.world
    qa.render.engine='BLENDER_EEVEE_NEXT';qa.eevee.taa_render_samples=16
    qa.render.resolution_x=960;qa.render.resolution_y=720;qa.render.resolution_percentage=100
    qa.render.image_settings.file_format='PNG';qa.render.fps=24;qa.frame_start=1;qa.frame_end=60
    qa.view_settings.view_transform='AgX';qa['status']='SILENT_TECHNICAL_MANNEQUIN_TEST_NOT_CINEMA_LIPSYNC';qa['usefulDurationSeconds']=2.5
    bpy.context.window.scene=qa
    studio.MATS={m.name:m for m in bpy.data.materials}
    marvin=clone_character('Marvin',qa);carla=clone_character('Carla',qa)
    marvin.location=studio.B((-1,0,-1.35));marvin.rotation_euler=(0,0,math.pi/2)
    carla.location=studio.B((1,0,-1.35));carla.rotation_euler=(0,0,-math.pi/2)
    # Reset body pose, keep both heads directed along their conversational axis.
    for n in ['QA_Marvin','QA_Carla']:
        bpy.data.objects[n+'_Head'].rotation_euler=(0,0,0)
        studio.pose(n,1);studio.pose(n,60);studio.set_mouth(n,0,1);studio.set_mouth(n,0,60)
    for frame,amount,pucker in [(1,0,0),(8,0,0),(11,.35,0),(16,.68,.25),(20,0,0),(24,.48,.1),(29,.82,.5),(34,.3,.8),(39,.62,.3),(44,.4,0),(48,.14,0),(52,0,0),(60,0,0)]:
        studio.set_mouth('QA_Marvin',amount,frame,pucker)
    studio.box('QA_Ground',(0,-.10,0),(10,.20,8),'paper')
    studio.area('QA_KEY',(1.5,3.6,1.2),(-1,1.55,-1.35),600,3)
    studio.area('QA_FILL',(-2,2,-.2),(-1,1.55,-1.35),200,2)
    qa.camera=studio.camera('QA_MARVIN_CLOSE',(0.17,1.63,-.52),(-1,1.54,-1.35),65)
    studio.camera('QA_CONVERSATION',(0,1.65,3.9),(0,1.2,-1.35),50)
    studio.key_interpolation()
    qa.frame_set(1)
    # Numerical deformation check: upper row remains fixed; lower row changes with jaw.
    qa.frame_set(1);bpy.context.view_layer.update()
    lo=bpy.data.objects['QA_Marvin_LowerGoldCap_03'];up=bpy.data.objects['QA_Marvin_UpperGoldCap_03']
    p0lo=lo.matrix_world.translation.copy();p0up=up.matrix_world.translation.copy()
    qa.frame_set(29);bpy.context.view_layer.update()
    check('qa_lower_cap_moves', (lo.matrix_world.translation-p0lo).length>.01,round((lo.matrix_world.translation-p0lo).length,6))
    check('qa_upper_cap_stays_on_skull', (up.matrix_world.translation-p0up).length<1e-6,round((up.matrix_world.translation-p0up).length,7))
    qa.frame_set(60)
    check('qa_rest_after_test',abs(bpy.data.objects['QA_Marvin_Jaw'].rotation_euler.x)<1e-7,bpy.data.objects['QA_Marvin_Jaw'].rotation_euler.x)
    qa.frame_set(1)
    check('qa_rest_before_test',abs(bpy.data.objects['QA_Marvin_Jaw'].rotation_euler.x)<1e-7,bpy.data.objects['QA_Marvin_Jaw'].rotation_euler.x)
    report['status']='TECHNICAL_PASS' if all(x['pass'] for x in report['checks']) else 'TECHNICAL_FAIL'
    for f,tag in [(1,'rest_before'),(29,'open'),(60,'rest_after')]:
        qa.frame_set(f);qa.render.filepath=str(out/'renders'/f'marvin_jaw_{tag}.png');bpy.ops.render.render(write_still=True)
    qa.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in studio.descendants(marvin):obj.select_set(True)
    bpy.context.view_layer.objects.active=marvin
    bpy.ops.export_scene.gltf(filepath=str(out/'assets'/'characters'/'marvin_jaw_test_animated.glb'),export_format='GLB',use_selection=True,use_active_scene=True,export_yup=True,export_apply=True,export_animations=True,export_animation_mode='SCENE',export_anim_scene_split_object=False,export_nla_strips_merged_animation_name='Marvin_Jaw_Technical_60F',export_frame_range=True,export_extras=True)
    if a.render_animation:
        (out/'renders'/'jaw_frames').mkdir(exist_ok=True)
        qa.render.resolution_x=640;qa.render.resolution_y=480;qa.eevee.taa_render_samples=8
        qa.render.filepath=str(out/'renders'/'jaw_frames'/'jaw_')
        bpy.ops.render.render(animation=True)
    qa.frame_set(1)
    bpy.context.window.scene=prod;prod.frame_set(3601)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'ANGLE_MORT_STUDIO_V53.blend'),compress=True)
    (out/'reports'/'blender_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('ANGLE_MORT_TECHNICAL_VALIDATION',report['status'],len(report['checks']))

if __name__=='__main__':main()

"""Record the actual exported binaries and verify the GLB transport boundary."""
import json, struct, hashlib, argparse
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args();out=Path(a.out)
    path=out/'reports'/'asset_manifest.json';manifest=json.loads(path.read_text());files=[];checks=[]
    for f in sorted((out/'assets').rglob('*.glb')):
        raw=f.read_bytes();magic,version,total=struct.unpack_from('<4sII',raw,0)
        n,kind=struct.unpack_from('<I4s',raw,12);doc=json.loads(raw[20:20+n])
        roots=[doc['nodes'][i] for s in doc.get('scenes',[]) for i in s.get('nodes',[])]
        root_names=[n.get('name') for n in roots]
        animations=[]
        for clip in doc.get('animations',[]):
            ends=[doc['accessors'][s['input']].get('max',[0])[0] for s in clip.get('samplers',[])]
            animations.append({'name':clip.get('name'),'durationLastKeySeconds':max(ends,default=0),'channels':len(clip.get('channels',[]))})
        fdata={'path':str(f.relative_to(out)),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'scenes':len(doc.get('scenes',[])),'nodes':len(doc.get('nodes',[])),'meshes':len(doc.get('meshes',[])),'roots':root_names,'animations':animations}
        files.append(fdata)
        checks.append({'path':fdata['path'],'validHeader':magic==b'glTF' and version==2 and total==len(raw) and kind==b'JSON','oneScene':len(doc.get('scenes',[]))==1,'oneRoot':len(roots)==1})
    manifest['files']=files
    source=out.parent/'content'/'project.json'
    if source.exists():
        manifest['sourceProject']='../content/project.json'
        manifest['sourceProjectSha256']=hashlib.sha256(source.read_bytes()).hexdigest()
    blend=out/'ANGLE_MORT_STUDIO_V53.blend';data=blend.read_bytes()
    manifest['nativeBlend']={'path':blend.name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'scenes':['ANGLE_MORT_S01_PREVIS']+['SETVIEW_'+n for n in manifest['setIds']]+['MARVIN_JAW_TECHNICAL_60F'],'durationSeconds':600,'frames':14400,'markers':60}
    manifest['actualRenders']=[str(f.relative_to(out)) for f in sorted((out/'renders').rglob('*.png')) if f.name!='engine_probe.png']
    if (out/'reports'/'shot_thumbnails_all.json').exists():manifest['shotThumbnailManifest']='reports/shot_thumbnails_all.json'
    manifest['reviewContactSheets']=[str(f.relative_to(out)) for f in sorted((out/'renders').glob('*_contact_review.jpg'))]
    if (out/'reports'/'camera_art_review.json').exists():manifest['cameraArtReview']='reports/camera_art_review.json'
    manifest['mouthRig']['occlusion']='Physical lip seal, including oblique rest angles; cavity follows lower-lip depth behind lower gold caps.'
    manifest['mouthRig']['sharedThreeController']='assets/characters/mouth_controller.js'
    manifest['mouthRig']['sampleAnimation']='assets/characters/marvin_jaw_test_animated.glb'
    path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    result={'status':'PASS' if all(all(c[k] for k in ['validHeader','oneScene','oneRoot']) for c in checks) else 'FAIL','files':checks,'glbBytes':sum(f['bytes'] for f in files),'nativeBlendBytes':len(data)}
    (out/'reports'/'glb_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()

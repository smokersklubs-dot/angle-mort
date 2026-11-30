#!/usr/bin/env python3
"""Download user-owned candidate GLBs for OFFLINE local review; no reuploads.
Do not call this script from the browser. Keep manifest/Cdn URLs private.
"""
import json,os,pathlib,struct,tempfile,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
DIR=ROOT/'assets'/'candidates'
manifest=json.loads((DIR/'manifest_v33.json').read_text(encoding='utf-8'))
for actor,entry in manifest['candidates'].items():
    filename='MARVIN_TRIPO_CANDIDATE_V33.glb' if actor=='PERS-001' else 'CARLA_TRIPO_CANDIDATE_V33.glb'
    target=DIR/filename
    if target.exists() and target.read_bytes()[:4]==b'glTF':
        print('CACHED:',filename,target.stat().st_size,'bytes');continue
    print('Downloading',entry['displayName'], '...')
    request=urllib.request.Request(entry['cdnUrl'],headers={'User-Agent':'ANGLE-MORT-Whitebox-V33/1.0'})
    with urllib.request.urlopen(request,timeout=90) as response:
        with tempfile.NamedTemporaryFile(dir=DIR,delete=False) as dest:
            path=pathlib.Path(dest.name)
            while True:
                chunk=response.read(512*1024)
                if not chunk:break
                dest.write(chunk)
    try:
        with path.open('rb') as f:
            hdr=f.read(20)
            if len(hdr)!=20 or hdr[:4]!=b'glTF':raise ValueError('Not a valid GLB')
            magic,ver,total,json_len,kind=struct.unpack('<IIIII',hdr)
            if ver!=2 or total!=path.stat().st_size or kind!=0x4e4f534a:raise ValueError('Malformed GLB')
            doc=json.loads(f.read(json_len).strip())
            if len(doc.get('meshes',[]))<1:raise ValueError('Empty mesh')
            if any(isinstance(o.get('uri'),str) and not o['uri'].startswith('data:') for o in doc.get('images',[])+doc.get('buffers',[])):raise ValueError('External textures rejected')
        os.replace(path,target)
        print('OK:',filename,target.stat().st_size,'bytes — unrigged 3D candidate only')
    except Exception:
        path.unlink(missing_ok=True);raise
print('All downloaded candidates remain LOCAL. No approved MASTER state has changed.')

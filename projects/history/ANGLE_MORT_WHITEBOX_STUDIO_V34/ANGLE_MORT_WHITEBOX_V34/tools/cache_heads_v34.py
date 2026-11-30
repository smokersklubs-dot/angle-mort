#!/usr/bin/env python3
"""Fetch the user's own, authorized Higgsfield V34 ROI GLBs into a private local cache.
Do not publish this manifest or downloaded meshes in public repositories.
"""
from pathlib import Path
import json,struct,os,urllib.request,tempfile
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'assets'/'heads'
DATA=json.loads((FOLDER/'manifest_v34.json').read_text(encoding='utf-8'))

def audit(path):
    with open(path,'rb') as f:
        h=f.read(20)
        if len(h)!=20:raise ValueError('Incomplete GLB')
        magic,v,total,jlen,jtype=struct.unpack('<IIIII',h)
        if magic!=0x46546c67 or v!=2 or total!=path.stat().st_size or jtype!=0x4e4f534a:
            raise ValueError('Not embedded GLB glTF 2.0')
        doc=json.loads(f.read(jlen).strip())
        if len(doc.get('meshes',[]))==0:raise ValueError('Mesh missing')
        if any(isinstance(it.get('uri'),str) and not it['uri'].startswith('data:') for it in doc.get('images',[])+doc.get('buffers',[])):
            raise ValueError('External dependencies prohibited')
        return doc

for actor,entry in DATA['actors'].items():
    path=FOLDER/entry['cleanFile']
    if path.exists():
        try:audit(path);print('LOCAL:',actor,path.name,path.stat().st_size);continue
        except ValueError:path.unlink()
    url=entry['cleanUrl']
    if not url.startswith('https://'):raise ValueError('HTTPS asset required')
    req=urllib.request.Request(url,headers={'User-Agent':'ANGLE-MORT-HeadLab-V34/1.0'})
    with urllib.request.urlopen(req,timeout=100) as response, tempfile.NamedTemporaryFile(dir=FOLDER,delete=False) as f:
        tmp=Path(f.name)
        while part:=response.read(512*1024):f.write(part)
    try:
        audit(tmp);os.replace(tmp,path)
        print('DOWNLOADED:',actor,path.name,path.stat().st_size)
    finally:tmp.unlink(missing_ok=True)
print('Cached privately. No audio, portraits, or meshes were sent to other services.')

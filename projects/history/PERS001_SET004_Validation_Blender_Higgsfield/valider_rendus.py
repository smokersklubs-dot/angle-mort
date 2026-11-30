from pathlib import Path
from PIL import Image
import json,sys
root=Path(__file__).resolve().parent
renders=root/'SET004_V6_renders'
shots=['CAM-A_FACADE','CAM-B_PERS001','CAM-C_CONTRECHAMP','CAM-F_SALLE_LARGE']
states=['JOUR','SOIR','NUIT']
results=[]
for state in states:
 for shot in shots:
  p=renders/f'SET004_V6_{state}_{shot}.png'
  entry={'file':str(p.name),'exists':p.is_file(),'valid':False,'dimensions':None,'bytes':p.stat().st_size if p.is_file() else 0}
  if p.is_file():
   try:
    with Image.open(p) as im:
     im.verify()
    with Image.open(p) as im: entry['dimensions']=list(im.size);entry['valid']=(im.size==(1920,1080))
   except Exception as e: entry['error']=str(e)
  results.append(entry)
blend=root/'SET004_V6_Cinema.blend'
report={'source_glb':(root/'SET004_V5_geometrie_corrigee.glb').is_file(),'blend_exists':blend.is_file(),'blend_bytes':blend.stat().st_size if blend.is_file() else 0,'renders_expected':12,'renders_verified':sum(x['valid'] for x in results),'renders':results,'cinematic_qa':'REQUIRES_HUMAN_VISUAL_REVIEW','master_character_imported':False}
(root/'SET004_resultats_validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({'blend_exists':report['blend_exists'],'renders_verified':report['renders_verified'],'renders_expected':12,'visual_review':'PENDING'},ensure_ascii=False))
sys.exit(0 if report['blend_exists'] and report['renders_verified']==12 else 1)

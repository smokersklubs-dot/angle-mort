"""Assemble the actual rendered shot thumbnails for visual editorial review."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math,argparse
p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--chapters',default='P01,P02,P03,P04');a=p.parse_args();out=Path(a.out)
project=json.loads((out.parent/'content'/'project.json').read_text())
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
for chapter in a.chapters.split(','):
    shots=[s for s in project['shots'] if s['chapterId']==chapter]
    w,h=320,180;sheet=Image.new('RGB',(w*3,(h+28)*math.ceil(len(shots)/3)),'#20262c');draw=ImageDraw.Draw(sheet)
    for i,shot in enumerate(shots):
        frame=Image.open(out/'renders'/'shots'/(shot['id']+'.png')).convert('RGB').resize((w,h))
        x=(i%3)*w;y=(i//3)*(h+28);sheet.paste(frame,(x,y))
        draw.text((x+8,y+h+5),shot['id']+' / '+shot['setId'],font=font,fill='white')
    sheet.save(out/'renders'/(chapter+'_contact_review.jpg'),quality=90)
print('CONTACT_SHEETS_COMPLETE',len(a.chapters.split(',')))

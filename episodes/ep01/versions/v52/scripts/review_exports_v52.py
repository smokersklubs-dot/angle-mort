#!/usr/bin/env python3
"""Create reproducible contact sheets from the actual V52 exports."""
import argparse
import io
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parents[2]
dest=root/'v52/qa_exports'
dest.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--format',choices=['youtube','tiktok','both'],default='both')
args=parser.parse_args()

def sheet(path,times,out,cell,columns):
    w,h=cell;canvas=Image.new('RGB',(w*columns,(h+30)*((len(times)+columns-1)//columns)),(16,20,24))
    d=ImageDraw.Draw(canvas)
    for i,t in enumerate(times):
        n=min(3599,round(t*24));t=n/24
        data=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(t),'-i',str(path),
             '-frames:v','1','-vf',f'scale={w}:{h}:flags=lanczos','-f','image2pipe','-vcodec','png','-threads','1','-'])
        im=Image.open(io.BytesIO(data));x=(i%columns)*w;y=(i//columns)*(h+30)
        d.text((x+6,y+5),f'{t:07.3f} s  |  image {n}',font=font,fill='white')
        canvas.paste(im,(x,y+30))
    canvas.save(dest/out,quality=92)
    return {'file':str(dest/out),'source':str(path),'frame_indices':[min(3599,round(t*24)) for t in times]}

manifest=[]
yt=root/'v52/outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4'
tt=root/'v52/outputs/ANGLE_MORT_EP01_TIKTOK_9x16_V52.mp4'
if yt.exists() and args.format in ['youtube','both']:
    times=[0,4,8,12,17,22,27,32,37,42,44.3,49,50.6,54,57,61.7,63.5,70,75,77.5,82.9,88,95,98.2,101.8,106.8,111.2,113.6,119.1,123.7,127.7,130.7,137,139.9,145,149.9]
    manifest.append(sheet(yt,times,'YOUTUBE_V52_FULL_FILM_CONTACT.jpg',(320,180),6))
    cuts=[1029,1188,1245,1345,1753,1993,2352,2643,2703,2814,2913,3034,3101,3282]
    manifest.append(sheet(yt,[(n+offset)/24 for n in cuts for offset in [-1,0]],'YOUTUBE_V52_CUT_PAIRS.jpg',(320,180),4))
if tt.exists() and args.format in ['tiktok','both']:
    times=[44.3,50.6,61.7,75,101.8,106.8,111.2,113.6,119.1,123.7,127.7,130.7,139.9,145,149.9]
    manifest.append(sheet(tt,times,'TIKTOK_V52_NEW_SHOTS_CONTACT.jpg',(216,384),5))
    cuts=[2532,3408]
    manifest.append(sheet(tt,[(n+offset)/24 for n in cuts for offset in [-1,0]],'TIKTOK_V52_TWO_SHOT_CROP_CUTS.jpg',(270,480),4))
report=dest/f'contact_sources_{args.format}.json'
report.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(manifest))

from pathlib import Path
import subprocess,json,math
from PIL import Image,ImageDraw,ImageFont
import numpy as np
P=Path('/workspace/scratch/4919db443c25/angle_mort/v52');Q=P/'qa_aligned'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
CONFIG={'P01':{'M':(305,145,140,150),'C':(920,205,150,155)},'P03':{'C':(830,210,180,135)},'P05':{'C':(830,210,180,135)},'P07':{'C':(830,210,180,135)},'P08':{'M':(305,145,140,150),'C':(920,205,150,155)}}

def contact(s,fps,crop,name):
 f=P/'synced'/f'{s}_ALIGNED_SYNC_V52.mp4'; x,y,w,h=crop; w-=w%2; h-=h%2
 cmd=['ffmpeg','-v','error','-i',str(f),'-an','-vf',f'fps={fps},crop={w}:{h}:{x}:{y}','-pix_fmt','rgb24','-f','rawvideo','-']
 r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
 a=np.frombuffer(r.stdout,dtype=np.uint8).reshape(-1,h,w,3)
 cols=8;page_count=64
 for page in range(math.ceil(len(a)/page_count)):
  seg=a[page*page_count:(page+1)*page_count];out=Image.new('RGB',(cols*w,math.ceil(len(seg)/cols)*(h+24)),(18,18,18));d=ImageDraw.Draw(out)
  for k,frame in enumerate(seg):
   xx=k%cols*w;yy=k//cols*(h+24);t=(page*page_count+k)/fps
   out.paste(Image.fromarray(frame),(xx,yy+24));d.text((xx+3,yy+3),f'{s} {t:.3f}s',fill='white',font=font)
  out.save(Q/f'{s}_{name}_{fps}fps_{page+1}.jpg',quality=94)
 return {'fps':fps,'samples':len(a),'decode_stderr':r.stderr.decode()}

def full(s):
 f=P/'synced'/f'{s}_ALIGNED_SYNC_V52.mp4';r=subprocess.run(['ffmpeg','-v','error','-i',str(f),'-an','-vf','fps=1,scale=320:180','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True);a=np.frombuffer(r.stdout,dtype=np.uint8).reshape(-1,180,320,3)
 out=Image.new('RGB',(960,math.ceil(len(a)/3)*204),(18,18,18));d=ImageDraw.Draw(out)
 for k,im in enumerate(a):
  xx=k%3*320;yy=k//3*204;out.paste(Image.fromarray(im),(xx,yy+24));d.text((xx+5,yy+3),f'{s} {k}s',font=font,fill='white')
 out.save(Q/f'{s}_full_1fps.jpg',quality=94)
 return {'fps':1,'samples':len(a),'decode_stderr':r.stderr.decode()}
if __name__=='__main__':
 import sys
 for s in sys.argv[1:] or ['P03']:
  f=P/'synced'/f'{s}_ALIGNED_SYNC_V52.mp4'
  if not f.exists():continue
  probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]));v=next(x for x in probe['streams'] if x['codec_type']=='video')
  report={'source':str(f),'duration':float(v['duration']),'fps':v['r_frame_rate'],'nb_frames':v.get('nb_frames'),'full':full(s),'mouth':{}}
  for who,crop in CONFIG[s].items():report['mouth'][who]=contact(s,12,crop,who)
  (Q/f'{s}_EXTRACTION.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)

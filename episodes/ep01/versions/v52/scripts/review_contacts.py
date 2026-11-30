import argparse,subprocess,json,io,os,math
from PIL import Image,ImageDraw
p=argparse.ArgumentParser();p.add_argument('video');p.add_argument('out');p.add_argument('--fps',type=float,default=2);p.add_argument('--crop',default='');p.add_argument('--tile',default='320,180');a=p.parse_args()
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',a.video])); dur=float(meta['format']['duration'])
times=[i/a.fps for i in range(math.floor(dur*a.fps))]
crop=tuple(map(int,a.crop.split(','))) if a.crop else None
w,h=map(int,a.tile.split(',')); cols=6; rows=math.ceil(len(times)/cols)
out=Image.new('RGB',(w*cols,(h+25)*rows),(14,17,22)); d=ImageDraw.Draw(out)
for i,t in enumerate(times):
 data=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',a.video,'-frames:v','1','-f','image2pipe','-vcodec','png','-threads','1','-']);im=Image.open(io.BytesIO(data)).convert('RGB')
 if crop:im=im.crop(crop)
 im=im.resize((w,h),Image.Resampling.LANCZOS);x=(i%cols)*w;y=(i//cols)*(h+25);out.paste(im,(x,y+25));d.text((x+5,y+5),f'{t:0.3f}s',fill='white')
out.save(a.out,quality=91)
print(json.dumps({'video':a.video,'duration':dur,'frames_sampled':len(times),'contact':a.out}))

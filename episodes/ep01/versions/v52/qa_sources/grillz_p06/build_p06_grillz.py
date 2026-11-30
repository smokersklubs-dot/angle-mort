#!/usr/bin/env python3
"""One deterministic selective-chroma prototype; no synthesis, geometry or luma lift."""
from pathlib import Path
import json, subprocess, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=Path('/workspace/scratch/4919db443c25/angle_mort')
DIR=ROOT/'qa_v52/grillz_p06'
SRC=ROOT/'v52/synced/P06_SYNC_V52.mp4'
OUT=DIR/'P06_GRILLZ_V52.mp4'
FPS=24; N=96; WEIGHTS=np.array([.2126,.7152,.0722])
VOICE=(.745,2.155)
for sub in ['graded','mask']:(DIR/sub).mkdir(exist_ok=True)
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def polygon_mask(poly):
 ss=4; im=Image.new('L',(1280*ss,720*ss)); ImageDraw.Draw(im).polygon([(round(x*ss),round(y*ss)) for x,y in poly],fill=255)
 return np.asarray(im.resize((1280,720),Image.Resampling.LANCZOS)).astype(np.float32)/255
# Tight intraoral upper-tooth envelopes. Darkness/chroma excludes occlusion; no dilation.
first=polygon_mask([(408,229),(410,226),(414,224),(422,222.5),(426,224),(426,228),(422,229.5),(412,230.5)])
last=polygon_mask([(414,216.5),(417,214),(424,211.5),(430,210.5),(432,212),(433,215.5),(428,217),(418,218)])
rows=[]; sample={0,16,17,18,20,24,26,27,36,47,48,50,51,52,95}
for n in range(N):
 rgb=np.asarray(Image.open(DIR/f'src_{n+1:03d}.png')).astype(np.float32)
 Y=rgb@WEIGHTS; maxc=rgb.max(2); sat=(maxc-rgb.min(2))/np.maximum(maxc,1)
 gate=VOICE[0] <= n/FPS <= VOICE[1]
 envelope=first if 18<=n<=26 else last if 48<=n<=51 else np.zeros(Y.shape,dtype=np.float32)
 # Bright, comparatively neutral upper tooth pixels only. Smooth fall-off follows source blur.
 alpha=envelope*smooth(52,74,Y)*(1-smooth(.30,.43,sat))*0.88*gate
 # Shadow gold chroma approaches the pale V51 gold reference as luminance rises.
 # Keep original luma and retain 15% of local chroma differences. No teeth/lines painted.
 pale=smooth(65,155,Y)
 dark=np.array([1.20,.995,.46]); light=np.array([1.16,.98,.76])
 ratio=dark[None,None,:]*(1-pale[:,:,None])+light[None,None,:]*pale[:,:,None]
 ratio/=np.sum(ratio*WEIGHTS,axis=2)[:,:,None]
 target=Y[:,:,None]*ratio
 target=.85*target+.15*rgb
 # Preserve bright neutral speculars; zero influence by Y'=210.
 alpha*=1-smooth(150,210,Y)
 result=np.clip(np.rint(rgb+(target-rgb)*alpha[:,:,None]),0,255).astype(np.uint8)
 original=rgb.astype(np.uint8); diff=result.astype(int)-original.astype(int)
 changed=np.any(diff!=0,axis=2); yy,xx=np.where(changed)
 row={'frame':n,'seconds':n/FPS,'in_voice_gate':bool(gate),'changed_pixels':int(changed.sum()),'mask_pixels_gt_0p05':int((alpha>.05).sum()),'max_alpha':float(alpha.max()),'bbox_xyxy':None if not len(xx) else [int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)],'max_abs_rgb_change':int(np.abs(diff).max()),'max_abs_luma_change_before_encoding':float(np.abs(diff@WEIGHTS).max())}
 if len(xx):row.update({'mean_rgb_before':rgb[changed].mean(0).tolist(),'mean_rgb_after':result[changed].mean(0).tolist()})
 rows.append(row)
 Image.fromarray(result).save(DIR/'graded'/f'frame_{n:03d}.png')
 Image.fromarray(np.rint(alpha*255).astype(np.uint8)).save(DIR/'mask'/f'mask_{n:03d}.png')
# This prototype includes one copy of source audio trimmed to 4 s, re-encoded AAC without filters.
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','24','-i',str(DIR/'graded/frame_%03d.png'),'-i',str(SRC),'-map','0:v:0','-map','1:a:0','-frames:v','96','-t','4','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',str(OUT)]
subprocess.run(cmd,check=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
sel=[16,18,20,24,26,36,48,50,51,52]
# Exact pixels expanded uniformly 4x; no geometry/color changes for QA other than requested grade.
sheet=Image.new('RGB',(3*280,38+len(sel)*220),(18,18,18));draw=ImageDraw.Draw(sheet)
for j,title in enumerate(['SOURCE SYNC','PROTOTYPE OR','MASQUE (blanc = influence)']):draw.text((j*280+5,8),title,font=font,fill='white')
for k,n in enumerate(sel):
 y=38+k*220
 for col,src in enumerate([DIR/f'src_{n+1:03d}.png',DIR/'graded'/f'frame_{n:03d}.png',DIR/'mask'/f'mask_{n:03d}.png']):
  im=Image.open(src).convert('RGB').crop((392,206,452,250)).resize((240,176),Image.Resampling.NEAREST);sheet.paste(im,(col*280,y+30))
  draw.text((col*280+3,y+5),f'n{n:02d} | {n/24:.3f}s',font=font,fill='white')
sheet.save(DIR/'P06_GRILLZ_BEFORE_AFTER_MASK.png')
# Compact six-sample before/after suitable for direct visual comparison.
sel2=[18,20,24,48,50,51]
small=Image.new('RGB',(3*360,2*250),(18,18,18)); d=ImageDraw.Draw(small)
for k,n in enumerate(sel2):
 ox=k%3*360;oy=k//3*250;d.text((ox+5,oy+5),f'n{n:02d} / {n/24:.3f}s  AVANT | APRÈS',font=font,fill='white')
 for col,src in enumerate([DIR/f'src_{n+1:03d}.png',DIR/'graded'/f'frame_{n:03d}.png']):
  im=Image.open(src).crop((400,208,444,252)).resize((176,176),Image.Resampling.NEAREST);small.paste(im,(ox+col*180,oy+35))
small.save(DIR/'P06_GRILLZ_COMPARISON_CROPS.jpg',quality=96)
summary={'source':str(SRC),'output':str(OUT),'frames':N,'fps':FPS,'duration':4.0,'voice_gate_seconds':VOICE,'changed_frames':[r['frame'] for r in rows if r['changed_pixels']],'zero_mask_outside_voice_gate':all(r['changed_pixels']==0 for r in rows if not r['in_voice_gate']),'total_changed_pixels_across_time':sum(r['changed_pixels'] for r in rows),'max_changed_pixels_per_frame':max(r['changed_pixels'] for r in rows),'max_abs_luma_change_before_encoding':max(r['max_abs_luma_change_before_encoding'] for r in rows),'limitations':['Only visible, blurred upper tooth patch is graded. No lower dental row is reconstructed.','No geometry, luma lift, sharpening, painted dental separation, or lip changes.','All-frame H264 re-encoding causes normal small compression changes outside the mask; raw compositing is exactly unchanged there.','Audio is source audio trimmed to 4 seconds and re-encoded AAC; final episode should use approved V49 mix.'],'parameters':{'first_polygon':[(408,229),(410,226),(414,224),(422,222.5),(426,224),(426,228),(422,229.5),(412,230.5)],'last_polygon':[(414,216.5),(417,214),(424,211.5),(430,210.5),(432,212),(433,215.5),(428,217),(418,218)],'luminance_gate':[52,74],'neutrality_saturation_gate':[.30,.43],'max_strength':.88,'source_chroma_retention':.15},'frames_stats':rows,'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest()}
(DIR/'P06_GRILLZ_MASK_TIMING_STATS.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k not in ['frames_stats','parameters']},indent=2))

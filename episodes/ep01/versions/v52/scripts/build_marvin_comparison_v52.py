#!/usr/bin/env python3
"""Deterministic 226-frame V49/V52 cinema comparison, approved source mix only."""
from pathlib import Path
from fractions import Fraction
import subprocess, json, hashlib, io
import numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont
ROOT=Path('/workspace/scratch/4919db443c25/angle_mort')
V=ROOT/'v52'; QA=V/'qa_comparison'; OUT=V/'outputs'; QA.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
SOURCE=ROOT/'sources/ANGLE_MORT_EP01_YOUTUBE_16x9_V49.mp4'
OUTPUT=OUT/'ANGLE_MORT_MARVIN_AVANT_APRES_V52.mp4'
WAV=QA/'MIX_V49_COMPARAISON_226F.wav'
FPS=24; RATE=48000; WIDTH=1920; HEIGHT=1080
SEGMENTS=[
 {'id':'M2','quote':'Même par les petites rues ?','start_frame':2643,'frames':60,'after':ROOT/'analysis/SEEDANCE_S08_M2_V51_VOIX_ORIGINALE.mp4','before_crop':[400,200,580,300],'after_crop':[335,190,515,290],'before_marvin_offscreen_from':52,'qa_frames':[0,30,51,52,59]},
 {'id':'P04','quote':'On coupe par les petites rues…','start_frame':2814,'frames':99,'after':V/'synced/P04_SYNC_V52.mp4','after_crop':[335,190,515,290],
  'before_crop_tracks':[{'frames':[0,99],'mouth_center_anchors':[[0,714,273],[6,659,282],[12,616,274],[24,609,281],[49,624,275],[74,637,274],[98,636,279]]}],
  'qa_frames':[0,6,12,24,49,74,98]},
 {'id':'P06','quote':'Alors tu proposes quoi ?','start_frame':3034,'frames':67,'frames_note':'Original camera cuts at local frames 19 and 57.','after':V/'selected/P06_HD_MASTER_ALIGNED_V52.mp4','after_crop':[400,200,580,300],
  'before_crop_tracks':[
   {'frames':[0,19],'mouth_center_anchors':[[0,704,209],[6,696,211],[12,675,211],[18,657,214]]},
   {'frames':[19,57],'mouth_center_anchors':[[19,546,249],[30,556,246],[42,563,250],[56,571,246]]},
   {'frames':[57,67],'mouth_center_anchors':[[57,602,237],[66,600,236]]}],
  'qa_frames':[0,18,19,33,56,57,66]},
]
N=sum(s['frames'] for s in SEGMENTS);DURATION=Fraction(N,FPS)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fonts={n:ImageFont.truetype(FONT,n) for n in [18,20,24,26,29]};bold={n:ImageFont.truetype(BOLD,n) for n in [20,31,34]}
# Decode the only audio source once. Float samples are sliced/concatenated with no resampling,
# synthesis, gain, stretch, fades or mixing. Each 24 fps frame corresponds to 2000 samples.
r=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','1','-i',str(SOURCE),'-map','0:a:0','-vn','-acodec','pcm_f32le','-ar',str(RATE),'-ac','2','-f','f32le','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
audio=np.frombuffer(r.stdout,dtype='<f4').reshape(-1,2)
parts=[audio[s['start_frame']*2000:(s['start_frame']+s['frames'])*2000] for s in SEGMENTS]
approved=np.concatenate(parts).copy();wavfile.write(WAV,RATE,approved)
assert approved.shape==(452000,2)
print('Approved V49 mix: 452000 samples per channel, 9.416667 s, unprocessed.',flush=True)

def read_exact(pipe,n):
 data=bytearray()
 while len(data)<n:
  x=pipe.read(n-len(data))
  if not x:raise RuntimeError(f'Short video read: {len(data)} of {n} bytes')
  data.extend(x)
 return bytes(data)

def decoder(path,count,source_start=None):
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-threads','1']
 if source_start is not None:
  second=source_start//FPS; offset=source_start-second*FPS
  cmd+=['-ss',str(second)]
 else:offset=0
 # setpts can clear filter framerate metadata in FFmpeg 7: the rawvideo muxer
 # otherwise guesses 25 fps and repeats frames. Explicit passthrough retains
 # exactly one decoded image per selected 24 fps source image.
 cmd+=['-i',str(path),'-map','0:v:0','-an','-sn','-vf',f'trim=start_frame={offset}:end_frame={offset+count},setpts=N/(24*TB)','-frames:v',str(count),'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
 return subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE),cmd

def centered(draw,text,center,y,font,fill):
 box=draw.textbbox((0,0),text,font=font);draw.text((center-(box[2]-box[0])/2,y),text,font=font,fill=fill)

def before_crop(s,n):
 # Track the actual mouth in each original camera. No interpolation across a cut;
 # only the enlarged review panel moves. Complete cinema frames remain unchanged.
 if 'before_crop' in s:return s['before_crop']
 track=next(t for t in s['before_crop_tracks'] if t['frames'][0]<=n<t['frames'][1])
 anchors=np.array(track['mouth_center_anchors'],dtype=float)
 x=int(round(float(np.interp(n,anchors[:,0],anchors[:,1]))))
 y=int(round(float(np.interp(n,anchors[:,0],anchors[:,2]))))
 return [x-90,y-50,x+90,y+50]

def template(s,index):
 im=Image.new('RGB',(WIDTH,HEIGHT),(15,18,25));d=ImageDraw.Draw(im)
 d.text((40,20),'MARVIN — CONTRÔLE AVANT / APRÈS',font=bold[31],fill=(243,245,249))
 d.text((40,68),f'{s["id"]}  •  « {s["quote"]} »',font=fonts[26],fill=(203,210,223))
 d.text((1790,29),f'{index}/3',font=fonts[29],fill=(175,186,205))
 d.text((40,113),'AVANT V49',font=bold[34],fill=(241,226,207))
 d.text((1000,113),'APRÈS V52',font=bold[34],fill=(154,218,238))
 d.line((960,113,960,1020),fill=(62,71,85),width=2)
 for x in [32,992]:d.rectangle((x-1,163,x+896,668),outline=(70,81,100),width=1)
 for center,x in [(480,228),(1440,1188)]:
  centered(d,'DÉTAIL DES LÈVRES',center,692,bold[20],(205,214,228))
  d.rectangle((x-1,727,x+504,1008),outline=(70,81,100),width=1)
 centered(d,'Son unique : mix approuvé V49  •  Vitesse réelle  •  Images cinéma complètes au-dessus',960,1037,fonts[20],(193,204,222))
 return im

enc_cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{WIDTH}x{HEIGHT}','-framerate',str(FPS),'-i','pipe:0','-i',str(WAV),'-map','0:v:0','-map','1:a:0','-frames:v',str(N),'-t',str(float(DURATION)),'-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-preset','medium','-crf','18','-threads','2','-pix_fmt','yuv420p','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',str(OUTPUT)]
enc=subprocess.Popen(enc_cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
segments_meta=[];start_out=0
for index,s in enumerate(SEGMENTS,1):
 before,bcmd=decoder(SOURCE,s['frames'],s['start_frame']);after,acmd=decoder(s['after'],s['frames']);base=template(s,index);crop_records=[]
 for n in range(s['frames']):
  b=Image.frombytes('RGB',(1280,720),read_exact(before.stdout,1280*720*3));a=Image.frombytes('RGB',(1280,720),read_exact(after.stdout,1280*720*3))
  frame=base.copy();frame.paste(b.resize((896,504),Image.Resampling.LANCZOS),(32,164));frame.paste(a.resize((896,504),Image.Resampling.LANCZOS),(992,164))
  offscreen=n>=s.get('before_marvin_offscreen_from',99999)
  crop=None if offscreen else before_crop(s,n);crop_records.append(crop)
  if offscreen:
   panel=Image.new('RGB',(504,280),(24,29,39));d=ImageDraw.Draw(panel)
   centered(d,'Coupe de la V49 :',252,98,fonts[24],(223,230,240));centered(d,'Marvin est hors champ.',252,140,fonts[24],(223,230,240))
   frame.paste(panel,(228,728))
  else:frame.paste(b.crop(crop).resize((504,280),Image.Resampling.LANCZOS),(228,728))
  frame.paste(a.crop(s['after_crop']).resize((504,280),Image.Resampling.LANCZOS),(1188,728))
  if n in s['qa_frames']:frame.save(QA/f'COMPARAISON_LAYOUT_{s["id"]}_n{n:03d}.jpg',quality=96)
  enc.stdin.write(frame.tobytes())
 for who,p in [('before',before),('after',after)]:
  p.stdout.close();err=p.stderr.read().decode();ret=p.wait()
  if ret:raise RuntimeError(f'{s["id"]} {who} decode {ret}: {err}')
 segments_meta.append({'id':s['id'],'quote_label':s['quote'],'output_start_frame':start_out,'output_end_frame_exclusive':start_out+s['frames'],'frame_count':s['frames'],'source_video':str(SOURCE),'source_start_frame':s['start_frame'],'source_end_frame_exclusive':s['start_frame']+s['frames'],'source_interval_seconds':[s['start_frame']/FPS,(s['start_frame']+s['frames'])/FPS],'after_video':str(s['after']),'after_frames':[0,s['frames']],'approved_audio_sample_interval':[s['start_frame']*2000,(s['start_frame']+s['frames'])*2000],'before_crop_tracks':s.get('before_crop_tracks'),'before_crop_xyxy_by_local_frame':crop_records,'after_crop_xyxy':s['after_crop'],'offscreen_note_from_local_frame':s.get('before_marvin_offscreen_from'),'decoder_commands':[bcmd,acmd]})
 start_out+=s['frames'];print(f'{s["id"]}: {s["frames"]} frames composed, cumulative {start_out}.',flush=True)
enc.stdin.close();err=enc.stderr.read().decode();ret=enc.wait()
if ret:raise RuntimeError(f'Encode failed {ret}: {err}')
# PCM proof is bit-exact against the selected samples decoded from V49.
rate,check=wavfile.read(WAV);assert rate==RATE and np.array_equal(check,approved)
meta={'output':str(OUTPUT),'purpose':'Supplementary before/after review; does not replace the complete episode exports.','layout':{'canvas':[WIDTH,HEIGHT],'before_left':True,'after_right':True,'complete_cinema_frames':{'size':[896,504],'xy':[[32,164],[992,164]]},'mouth_detail':{'size':[504,280],'xy':[[228,728],[1188,728]],'source_crop_size':[180,100],'note':'Uniform enlargement only, no sharpening, painting, geometry warp, color grade, or generated images. Source camera changes are retained in complete cinema images.'},'before_M2_cut':'V49 cuts to Carla at local frame 52. Its complete image is retained, while the mouth enlargement explicitly states Marvin is off screen; no frozen replacement mouth.'},'fps':FPS,'frames':N,'duration_fraction':str(DURATION),'duration_seconds':float(DURATION),'segments':segments_meta,'audio':{'source':str(SOURCE),'source_stream':'0:a:0','sample_rate':RATE,'channels':2,'sample_frames':len(approved),'pcm_excerpt':str(WAV),'pcm_bit_exact_to_decoded_v49_slices':True,'gain_changed':False,'time_stretched':False,'synthetic_voice':False,'output_codec':'AAC 256 kbps, one stereo stream','note':'Only AAC final encoding changes waveform samples; approved mix is not processed.'},'encoding_command':enc_cmd,'output_sha256':hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),'script':str(Path(__file__))}
meta['frame_handling']={'raw_decoders':'fps_mode passthrough: one output image per selected input image','composition_input_fps':24,'camera_crop_changes':'P06 local 19 and 57, with no cross-cut interpolation; M2 off-screen note begins at 52','full_cinema_images':'Original full-frame content at every time, resized uniformly; never frozen or substituted.'}
meta['inputs_sha256']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [SOURCE]+[s['after'] for s in SEGMENTS]}
meta['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
(OUT/'ANGLE_MORT_MARVIN_AVANT_APRES_V52_PROVENANCE.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print(json.dumps({'output':str(OUTPUT),'frames':N,'seconds':float(DURATION),'bytes':OUTPUT.stat().st_size,'audio_samples':len(approved)},indent=2),flush=True)

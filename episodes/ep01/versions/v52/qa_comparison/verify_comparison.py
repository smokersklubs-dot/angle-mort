from pathlib import Path
import subprocess,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.io import wavfile
from scipy.signal import correlate,correlation_lags
P=Path('/workspace/scratch/4919db443c25/angle_mort/v52');Q=P/'qa_comparison';O=P/'outputs';f=O/'ANGLE_MORT_MARVIN_AVANT_APRES_V52.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]));(Q/'COMPARAISON_PROBE.json').write_text(json.dumps(probe,indent=2))
r=subprocess.run(['ffmpeg','-v','error','-i',str(f),'-map','0','-f','null','-'],capture_output=True)
ns=[0,30,51,52,59,60,66,72,84,109,134,158,159,177,178,192,215,216,225]
sel='+'.join(f'eq(n\\,{n})' for n in ns)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(f),'-vf',f'select={sel}','-vsync','0',str(Q/'ENCODED_FINAL_QA_%02d.png')],check=True)
b=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:a:0','-c:a','pcm_f32le','-f','f32le','-']);audio=np.frombuffer(b,dtype='<f4').reshape(-1,2)
rate,ref=wavfile.read(Q/'MIX_V49_COMPARAISON_226F.wav');n=min(len(audio),len(ref));corrs=[float(np.corrcoef(audio[:n,c],ref[:n,c])[0,1]) for c in range(2)]
a=audio[:n].mean(1);rr=ref[:n].mean(1);cc=correlate(a,rr,method='fft');lags=correlation_lags(len(a),len(rr));mask=np.abs(lags)<=200;lag=int(lags[mask][np.argmax(cc[mask])])
streams=probe['streams'];v=next(s for s in streams if s['codec_type']=='video');au=next(s for s in streams if s['codec_type']=='audio');blob=f.read_bytes()
qa={'output':str(f),'result':'PASS_TECHNICAL_VISUAL_REVIEW_PENDING','video':{'width':v['width'],'height':v['height'],'fps':v['r_frame_rate'],'frames':int(v['nb_frames']),'duration':float(v['duration']),'codec':v['codec_name'],'pixel_format':v['pix_fmt'],'color_space':v.get('color_space'),'faststart':blob.find(b'moov')<blob.find(b'mdat')},'audio':{'codec':au['codec_name'],'channels':au['channels'],'sample_rate':au['sample_rate'],'duration':float(au['duration']),'stream_count':sum(x['codec_type']=='audio' for x in streams),'decoded_sample_frames_including_codec_padding':len(audio),'approved_pcm_sample_frames':len(ref),'aac_roundtrip_channel_correlations':corrs,'aac_roundtrip_best_lag_samples_within_200':lag,'peak_decoded_float':float(np.max(np.abs(audio))),'clipped_samples_abs_gt_1':int(np.sum(np.abs(audio)>1)),'perceptual_listen_performed':False},'decode_exit_code':r.returncode,'decoder_stderr':r.stderr.decode(),'visual_frames_extracted':ns,'visual_scope':'Actual encoded frames across all three segments, all segment boundaries, original M2 cut to Carla, and both sides of original P06 camera cuts at local frames 19 and 57.','limitations':['This is a comparison supplement, not a full-episode export.','Cropped enlargements only assist inspection; the complete cinema images above retain original framing and camera changes.','No phoneme-by-phoneme or perceptual audio certification is claimed.']}
(Q/'COMPARAISON_QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2));print(json.dumps(qa,ensure_ascii=False,indent=2))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17);out=Image.new('RGB',(1280,3*384),(18,18,18));d=ImageDraw.Draw(out)
for k,i in enumerate([2,4,9,11,15,18]):
 im=Image.open(Q/f'ENCODED_FINAL_QA_{i:02d}.png');x=k%2*640;y=k//2*384;out.paste(im.resize((640,360)),(x,y+24));d.text((x+4,y+3),f'Image {ns[i-1]} / {ns[i-1]/24:.3f}s',font=font,fill='white')
out.save(Q/'COMPARAISON_FINAL_CONTACT.jpg',quality=95)

# Detect the original camera cuts in the complete left cinema images. This catches
# any repeated/dropped intermediary frame and verifies precise crop-switch timing.
segment_cuts={}
for name,start,count,expected in [('M2',0,60,[52]),('P04',60,99,[]),('P06',159,67,[19,57])]:
 raw=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(f),'-vf',f'trim=start_frame={start}:end_frame={start+count},crop=896:504:32:164,scale=320:180','-frames:v',str(count),'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])
 images=np.frombuffer(raw,dtype=np.uint8).reshape(-1,180,320,3)
 diff=np.mean(np.abs(images[1:].astype(float)-images[:-1].astype(float)),axis=(1,2,3))
 cuts=(np.where(diff>15)[0]+1).tolist()
 segment_cuts[name]={'expected_local_frames':expected,'actual_local_frames':cuts,'match':cuts==expected,'frame_count':len(images)}
 assert cuts==expected, (name,cuts,expected)
 assert len(images)==count
qa['source_camera_cut_validation']=segment_cuts
qa['output_bytes']=f.stat().st_size
qa['output_sha256']=__import__('hashlib').sha256(f.read_bytes()).hexdigest()
(Q/'COMPARAISON_QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
print('Exact source camera cuts:',json.dumps(segment_cuts),flush=True)

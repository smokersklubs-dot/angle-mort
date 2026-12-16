"""Reconstruct P02_S02 V59 with newly licensed SFX scoped to this video only."""
from pathlib import Path
import numpy as np
import subprocess, json, hashlib
from scipy.signal import butter, sosfilt
BASE=Path(__file__).resolve().parent
SR=48000; N=8*SR
def read(p,ch=1):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ar',str(SR),'-ac',str(ch),'-f','f32le','-']),dtype=np.float32).reshape(-1,ch).copy()
def rms(x): return float(np.sqrt(np.mean(x.astype(np.float64)**2)))
def db(x): return 20*np.log10(max(float(x),1e-10))
def ampl(d):return 10**(d/20)
def fade(x,fi=.015,fo=.04):
    x=x.copy(); a=min(len(x)//2,int(fi*SR)); b=min(len(x)//2,int(fo*SR))
    if a: x[:a]*=np.linspace(0,1,a)[:,None]
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
def write(p,x):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',str(p)],input=x.astype('<f4').tobytes(),check=True)
raw={k:read(BASE/'sfx'/f'{k}.mp3',2 if k=='street' else 1) for k in ('street','sneakers','slides','cloth','van_open')}
foley=np.zeros((N,2),np.float32); cues=[]
def add(name,start,source_start,duration,peak,pan,role):
    x=raw[name][round(source_start*SR):round((source_start+duration)*SR),:]
    x=sosfilt(butter(2,65,fs=SR,btype='highpass',output='sos'),x,axis=0).astype(np.float32)
    x=fade(x,.008,.035)
    # Control the very short MP3 transient peaks without burying the perceptible Foley body.
    target = (-30 if name in ('sneakers','slides') else -36 if name=='cloth' else -24)
    if name in ('sneakers','slides'): target += (peak+23)*.55
    ceiling=ampl(-15 if name in ('sneakers','slides') else -22 if name=='cloth' else -11)
    x*=ampl(target)/max(rms(x),1e-8)
    x=ceiling*np.tanh(x/ceiling)
    # Equal power screen-position panning, -1=left and +1=right.
    theta=(pan+1)*np.pi/4
    x=x*np.array([np.cos(theta),np.sin(theta)],np.float32)[None,:]
    i=round(start*SR); j=min(i+len(x),N)
    foley[i:j]+=x[:j-i]
    cues.append(dict(sound=name,role=role,time_s=start,source_s=source_start,duration_s=duration,relative_cue_level=peak,actual_stereo_peak_dBFS=round(db(np.max(np.abs(x))),2),actual_stereo_rms_dBFS=round(db(rms(x)),2),pan=pan))
# Select individual transients from the fresh stock clips; timecode is approximate visually timed foley.
def step(asset,t,source_peak,peak,pan,role):
    add(asset,t-.075,source_peak-.075,.32,peak,pan,role)
for t,s,p in [(0.16,.33,-22),(0.66,1.05,-22),(1.16,1.74,-24)]:
    step('sneakers',t,s,p,-.35,'Marvin – marche')
for t,s,p in [(0.35,2.50,-24),(0.86,3.10,-25),(1.35,3.78,-25)]:
    step('sneakers',t,s,p,-.05,'Carla – marche')
for t,s,p in [(3.88,.33,-22),(4.33,.78,-23),(4.91,1.39,-22),(5.45,1.99,-23),(6.02,2.51,-24),(7.73,2.88,-27)]:
    step('slides',t,s,p,-.15,'Dylan – claquettes')
for t,s,p in [(4.74,4.48,-25),(5.21,5.17,-24),(5.70,5.81,-24),(6.12,6.49,-25),(7.84,7.18,-27)]:
    step('sneakers',t,s,p,.30,'Carla – vers portière')
for t,s,p in [(5.25,8.60,-23),(5.81,9.30,-22),(6.30,10.07,-23),(6.84,10.68,-22),(7.37,11.39,-22),(7.84,12.19,-24)]:
    step('sneakers',t,s,p,-.30,'Marvin – vers véhicule')
for t,src,d,p,pan,role in [(0.04,.05,1.38,-31,-.15,'marche initiale'),(3.75,3.35,1.25,-31,-.1,'Dylan recule'),(4.93,6.03,1.26,-31,.15,'vêtements en mouvement'),(6.32,8.17,1.44,-30,.30,'bras vers poignées')]:
    add('cloth',t,src,d,p,pan,role)
# First clearly visible opening: front passenger door, near 7.7s. No door closure or engine.
add('van_open',7.54,0,.46,-12,.34,'ouverture portière avant droite')
street=raw['street'][6*SR:14*SR]
street=sosfilt(butter(2,60,fs=SR,btype='highpass',output='sos'),street,axis=0).astype(np.float32)
street*=ampl(-34.5)/max(rms(street),1e-8)
street=fade(street,.13,.10)
voice=read(BASE.parent/'angle-v58/voice/guide_dylan_only.wav')
assert len(voice)==N
dialogue=np.repeat(voice,2,axis=1)*ampl(-2)
# Duck environment subtly under existing Dylan voice, retain stereo atmosphere.
ducker=np.ones(N,np.float32)
ducker[int(.58*SR):int(2.95*SR)]=ampl(-2.5)
ramp=int(.15*SR)
ducker[int(.58*SR)-ramp:int(.58*SR)]=np.linspace(1,ampl(-2.5),ramp)
ducker[int(2.95*SR):int(2.95*SR)+ramp]=np.linspace(ampl(-2.5),1,ramp)
mix=dialogue+(street+foley)*ducker[:,None]
gain=min(1.,ampl(-1.5)/max(np.max(np.abs(mix)),1e-8))
mix*=gain
assert np.max(np.abs(mix))<1
write(BASE/'audio/V59_MIX_DYLAN_FOLEY_STEREO.wav',mix)
metrics={k:{'peak_dBFS':round(db(np.max(np.abs(x))),2),'rms_dBFS':round(db(rms(x)),2)} for k,x in [('dialogue',dialogue),('ambience',street),('foley',foley),('mix',mix)]}
checks={'duration_s':8,'sample_rate':SR,'channels':2,'mix_gain_dB':round(db(gain),2),'metrics':metrics,'ambience_source_start_s':6,'ambience_source_duration_s':8,'ambience_target_RMS_dBFS':-34.5,'cues':cues,'unavailable':'Carla — original voice blocked by exhausted HeyGen speech quota; no replacement.'}
(BASE/'audio/cues_v59.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(metrics,indent=2)); print('cues:',len(cues))

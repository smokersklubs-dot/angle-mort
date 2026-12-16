"""Sound design for P02_S04 only, licensed fresh Epidemic Sound assets."""
import subprocess,numpy as np,json
from pathlib import Path
from scipy.signal import butter,sosfilt
BASE=Path(__file__).parent
SR=48000; N=11*SR
def read(p,ch=1):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ac',str(ch),'-ar',str(SR),'-f','f32le','-']),dtype=np.float32).reshape(-1,ch).copy()
def db(x):return float(20*np.log10(max(float(x),1e-10)))
def amp(x):return 10**(x/20)
def rms(x):return np.sqrt(np.mean(x.astype(np.float64)**2))
def fade(x,fi=.015,fo=.04):
 x=x.copy();a=min(len(x)//2,int(fi*SR));b=min(len(x)//2,int(fo*SR))
 if a:x[:a]*=np.linspace(0,1,a)[:,None]
 if b:x[-b:]*=np.linspace(1,0,b)[:,None]
 return x
def filt(x,low=55,high=None):
 x=sosfilt(butter(2,low,btype='highpass',fs=SR,output='sos'),x,axis=0)
 if high:x=sosfilt(butter(2,high,btype='lowpass',fs=SR,output='sos'),x,axis=0)
 return x.astype(np.float32)
def write(p,x):
 subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',str(p)],input=x.astype('<f4').tobytes(),check=True)
raw={k:read(BASE/'sfx'/f'{k}.mp3',2) for k in ('engine','wet','seat','street')}
bed=np.zeros((N,2),np.float32); foley=np.zeros_like(bed); dialogue=np.zeros_like(bed); cues=[]
def ambience(name,start,level,high,low,fade_in=.12,fade_out=.13):
 x=raw[name][round(start*SR):round((start+11)*SR)]
 x=filt(x,low,high)
 x*=amp(level)/max(rms(x),1e-8)
 x=fade(x,fade_in,fade_out)
 bed[:len(x)]+=x
 cues.append(dict(sound=name,time_s=0,source_s=start,body_rms_dBFS=level,duration_s=len(x)/SR,filters_Hz=[low,high]))
def effect(name,at,source,dur,target,peak,pan=0):
 x=raw[name][round(source*SR):round((source+dur)*SR)]
 x=filt(x,60,6500)
 x=fade(x,.008,.045)
 x*=amp(target)/max(rms(x),1e-8);lim=amp(peak)
 x=lim*np.tanh(x/lim)
 x*=np.array([np.sqrt(1-pan),np.sqrt(1+pan)])[None,:]
 i=round(at*SR);j=min(N,i+len(x));foley[i:j]+=x[:j-i]
 cues.append(dict(sound=name,time_s=at,source_s=source,duration_s=(j-i)/SR,actual_rms_dBFS=db(rms(x)),actual_peak_dBFS=db(np.max(np.abs(x))),pan=pan))
# Continuous engine and wet road carry on from the previous shot.
ambience('engine',24.0,-29.5,3000,45,fade_in=.06,fade_out=.08)
ambience('wet',24.0,-33.5,4600,90,fade_in=.06,fade_out=.08)
ambience('street',6.0,-39.8,1000,120,fade_in=.08,fade_out=.08)
# Subtle seat/fabric contact, no new ignition or door close.
effect('seat',1.68,.45,.68,-33,-20,0)
effect('seat',4.30,4.0,.62,-34,-22,.12)
effect('seat',7.05,8.0,.60,-33,-20,-.06)
voice=read(BASE/'voice/P02_S04_V61_GUIDE_ALL_VOICES.wav')
assert len(voice)==N
# Marvin central, Dylan offscreen slightly right.
for a,b,pan in [(0,4.4,0),(4.4,7.15,.22),(7.15,11,0)]:
 i=round(a*SR);j=round(b*SR);dialogue[i:j]=voice[i:j]*np.array([np.sqrt(1-pan),np.sqrt(1+pan)])
# Gentle 2.5 dB ducking below speech, engine and road remain audible.
env=np.max(np.abs(dialogue),axis=1)
active=np.convolve((env>.025).astype(np.float32),np.ones(960)/960,mode='same')
# simple smooth via 40 ms block interpolation
H=480;blocks=active.reshape(-1,H).max(axis=1)
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
ducker=1-(1-amp(-2.5))*np.interp(np.arange(N),np.arange(len(blocks))*H,gaussian_filter1d(maximum_filter1d(blocks,size=13),3)).clip(0,1)
mix=dialogue+(bed*ducker[:,None])+foley
gain=min(1.,amp(-1.3)/max(np.max(np.abs(mix)),1e-8));mix*=gain
write(BASE/'voice/P02_S04_V61_FULL_MIX.wav',mix)
metrics={k:dict(peak_dBFS=round(db(np.max(np.abs(x))),2),rms_dBFS=round(db(rms(x)),2)) for k,x in [('dialogue',dialogue),('bed',bed),('foley',foley),('mix',mix)]}
info=dict(duration_s=11,sample_rate=SR,channels=2,metrics=metrics,mix_gain_dB=db(gain),cues=cues)
(BASE/'voice/mix_cues.json').write_text(json.dumps(info,indent=2)+'\n')
print(json.dumps(metrics,indent=2))

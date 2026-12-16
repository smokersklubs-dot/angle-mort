import subprocess,numpy as np,json
from pathlib import Path
from scipy.signal import butter,sosfilt
BASE=Path(__file__).parent
SR=48000; N=SR*11
def read(p):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ac','1','-ar',str(SR),'-f','f32le','-']),dtype=np.float32).copy()
def db(x):return float(20*np.log10(max(float(x),1e-10)))
specs=[
 ('Dylan','L01.mp3',0.0,2.40,16/24,'J’ai un contact dans la zone. Il a du carburant.'),
 ('Marvin','L02.wav',.37,1.05,113/24,'T’en es sûr ?'),
 ('Dylan','L03.mp3',.07,2.71,145/24,'Il peut nous dépanner, je te dis. Je cherche aussi, moi.')
]
y=np.zeros(N,np.float32); info=[]
for name,filename,start,end,offset,line in specs:
 x=read(BASE/'voice'/filename)
 a=x[round(start*SR):round(end*SR)].copy()
 if name=='Dylan':a=sosfilt(butter(2,75,btype='highpass',fs=SR,output='sos'),a).astype(np.float32)
 a[:int(.01*SR)]*=np.linspace(0,1,int(.01*SR));a[-int(.02*SR):]*=np.linspace(1,0,int(.02*SR))
 gain=min(10**(-3/20)/max(np.max(np.abs(a)),1e-8),1.)
 a*=gain
 i=round(offset*SR);y[i:i+len(a)]+=a
 info.append(dict(name=name,file=filename,trim_s=[start,end],offset_s=offset,duration_s=len(a)/SR,peak_dBFS=db(np.max(np.abs(a))),gain_dB=db(gain),text=line))
assert np.max(np.abs(y))<1
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s24le',str(BASE/'voice/P02_S06_V63_GUIDE_ALL_VOICES.wav')],input=y.astype('<f4').tobytes(),check=True)
(BASE/'voice/guide_cues.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(info,ensure_ascii=False,indent=2))

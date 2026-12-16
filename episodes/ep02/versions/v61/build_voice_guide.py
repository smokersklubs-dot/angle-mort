import subprocess,numpy as np,json
from pathlib import Path
BASE=Path(__file__).parent
SR=48000; N=SR*11
def read(p):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ac','1','-ar',str(SR),'-f','f32le','-']),dtype=np.float32).copy()
def db(x):return float(20*np.log10(max(float(x),1e-10)))
def trim(x,start,end):
 a=x[round(start*SR):round(end*SR)].copy()
 a[:int(.008*SR)]*=np.linspace(0,1,int(.008*SR));a[-int(.012*SR):]*=np.linspace(1,0,int(.012*SR))
 return a
specs=[
 ('Marvin','L01.wav',[(.13,1.4429)],0,49/24,'Il nous reste combien de temps ?'),
 ('Dylan','L02.mp3',[(.07,2.24)],0,109/24,'Pour trouver de l’essence ou pour arriver ?'),
 ('Marvin','L03.wav',[(.35,1.04),(2.12,2.5)],.15,178/24,'Pour les deux. Ji ?')
]
y=np.zeros(N,np.float32); info=[]
for name,filename,segments,pause,offset,line in specs:
 x=read(BASE/'voice'/filename)
 parts=[trim(x,s,e) for s,e in segments]
 a=parts[0] if len(parts)==1 else np.concatenate([parts[0],np.zeros(round(pause*SR),dtype=np.float32),parts[1]])
 gain=min(10**(-3/20)/max(np.max(np.abs(a)),1e-8),1.)
 a*=gain
 i=round(offset*SR);y[i:i+len(a)]+=a
 info.append(dict(name=name,file=filename,trim_s=segments,pause_s=pause,offset_s=offset,duration_s=len(a)/SR,peak_dBFS=db(np.max(np.abs(a))),gain_dB=db(gain),text=line))
assert np.max(np.abs(y))<1
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s24le',str(BASE/'voice/P02_S04_V61_GUIDE_ALL_VOICES.wav')],input=y.astype('<f4').tobytes(),check=True)
(BASE/'voice/guide_cues.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(info,ensure_ascii=False,indent=2))

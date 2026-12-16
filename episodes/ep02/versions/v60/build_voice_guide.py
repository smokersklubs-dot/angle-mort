import subprocess,numpy as np,json
from pathlib import Path
BASE=Path(__file__).parent
SR=48000; N=SR*12
def read(p):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ac','1','-ar',str(SR),'-f','f32le','-']),dtype=np.float32).copy()
def db(x):return float(20*np.log10(max(float(x),1e-10)))
specs=[('Dylan','DYLAN_P02_S03_PROVIDER_ORIGINAL.mp3',0.0,2.72,.96,'Vous avez vu la fumée ? Elle est juste devant nous.'),
       ('Marvin','MARVIN_P02_S03_REFERENCE_GUIDED.wav',.25,1.42,4.93,'On la voit, Dylan.'),
       ('Carla','CARLA_P02_S03_REFERENCE_GUIDED.wav',.30,4.92,6.57,'Ji, doucement. On sait pas encore ce qu’il y a devant.')]
y=np.zeros(N,np.float32); info=[]
for name,filename,start,end,offset,line in specs:
    x=read(BASE/'voice'/filename)
    a=x[round(start*SR):round(end*SR)].copy()
    a[:int(.01*SR)]*=np.linspace(0,1,int(.01*SR));a[-int(.025*SR):]*=np.linspace(1,0,int(.025*SR))
    peak=np.max(np.abs(a))
    gain=min(10**(-3/20)/max(peak,1e-8),1.)
    a*=gain
    i=round(offset*SR);y[i:i+len(a)]+=a
    info.append(dict(name=name,file=filename,trim_s=[start,end],offset_s=offset,duration_s=len(a)/SR,peak_dBFS=db(np.max(np.abs(a))),gain_dB=db(gain),text=line))
assert np.max(np.abs(y))<1
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s24le',str(BASE/'voice/P02_S03_V60_GUIDE_ALL_VOICES.wav')],input=y.astype('<f4').tobytes(),check=True)
(BASE/'voice/guide_cues.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(info,ensure_ascii=False,indent=2))

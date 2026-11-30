from pathlib import Path
import json
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
OUT = ROOT / 'outputs'
SOURCE = ROOT / 'sources' / 'EP01_V48.mp4'
OUT.mkdir(parents=True, exist_ok=True)

SEGMENTS = [[0,289,440,440],[289,625,470,650],[625,745,450,450],[745,937,876,840],[937,1029,560,660],[1029,1188,680,680],[1188,1245,440,440],[1245,1345,600,700],[1345,1536,220,260],[1536,1632,260,300],[1632,1753,300,230],[1753,1993,440,380],[1993,2052,600,600],[2052,2076,876,850],[2076,2112,850,620],[2112,2148,620,470],[2148,2184,470,350],[2184,2232,350,360],[2232,2280,360,460],[2280,2353,460,550],[2353,2415,160,200],[2415,2542,140,160],[2542,2623,780,800],[2623,2695,240,260],[2695,2752,760,760],[2752,2810,620,620],[2810,2924,540,560],[2924,3001,540,520],[3001,3053,780,480],[3053,3091,300,270],[3091,3120,180,180],[3120,3172,450,450],[3172,3217,500,500],[3217,3301,500,550],[3301,3396,160,160],[3396,3446,620,620],[3446,3504,600,600],[3504,3600,220,220]]
assert SEGMENTS[0][0] == 0 and SEGMENTS[-1][1] == 3600
assert all(a[1] == b[0] for a, b in zip(SEGMENTS, SEGMENTS[1:]))

EDL = {'version':'V49','source':'EP01_V48.mp4','fps':24,'total_frames':3600,'crop':{'width':404,'height':720,'y':0},'output':{'width':1080,'height':1920},'fields':['start_frame','end_frame_exclusive','x0','x1'],'segments':SEGMENTS,'interpolation':'linear, inclusive start and last frame; x rounded to source chroma grid by ffmpeg crop','source_validation':'114 visual checkpoints across 38 segments; does not validate lip sync'}
(WORK/'vertical_edl.json').write_text(json.dumps(EDL, ensure_ascii=False, indent=2)+'\n')

CUES = [
 (43.800,45.680,'On va pas faire le port avec ça.'),
 (61.300,64.308,'Si on tourne pour rien,\non finit à pied.'),
 (101.582,104.705,'Carla, dis-moi que t’as du nouveau.\nÇa passe ou pas ?'),
 (106.169,109.261,'Non. Derrière l’épicerie,\nc’est bloqué.'),
 (110.831,112.142,'Même par les petites rues ?'),
 (113.352,114.400,'Faut voir.'),
 (118.067,120.685,'On coupe par les petites rues.\nOn peut pas rester là.'),
 (122.511,125.201,'Tu vois le barrage ?\nIls nous attendent au tournant.'),
 (127.162,128.692,'Alors tu proposes quoi ?'),
 (129.980,132.202,'De réfléchir avant de foncer.'),
 (139.463,140.826,'Il sait déjà.'),
]

def stamp(seconds, ass=False):
    scale=100 if ass else 1000
    value=round(seconds*scale)
    h, value=divmod(value,3600*scale)
    m, value=divmod(value,60*scale)
    s, fraction=divmod(value,scale)
    return f'{h}:{m:02}:{s:02}.{fraction:02}' if ass else f'{h:02}:{m:02}:{s:02},{fraction:03}'

SRT = OUT/'ANGLE_MORT_EP01_FR_V49.srt'
SRT.write_text('\n\n'.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{t}' for i,(a,b,t) in enumerate(CUES,1))+'\n',encoding='utf-8')
vertical_cues=CUES[:2]+[(101.582,103.650,'Carla, dis-moi\nque t’as du nouveau.'),(103.790,104.705,'Ça passe ou pas ?')]+CUES[3:]
ASS=WORK/'captions_vertical.ass'
ass_header='''[Script Info]
Title: ANGLE MORT — Episode 01 — French captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Dialogue,Noto Sans,54,&H00FFFFFF,&H00FFFFFF,&H00131317,&H80000000,-1,0,0,0,100,100,0,0,1,3.2,1.4,2,80,120,400,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
ass_events=[]
for a,b,t in vertical_cues:
    text=t.replace('\n',r'\N')
    ass_events.append(f'Dialogue: 0,{stamp(a,True)},{stamp(b,True)},Dialogue,,0,0,0,,{text}')
ASS.write_text(ass_header+'\n'.join(ass_events)+'\n',encoding='utf-8')

def run(label,args):
    print(label,flush=True)
    with (WORK/f'{label}.log').open('w') as log:
        subprocess.run(['ffmpeg','-hide_banner','-y',*args],stderr=log,stdout=log,check=True)
    print(f'{label}: complete',flush=True)

audio=WORK/'EP01_V49_AUDIO.m4a'
normalization='loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=-24.18:measured_TP=-0.82:measured_LRA=12.80:measured_thresh=-34.20:offset=-0.27:linear=false:print_format=json,aresample=48000,asetpts=N/SR/TB,apad=whole_dur=150,atrim=duration=150'
run('01_audio_normalize',['-i',str(SOURCE),'-map','0:a:0','-vn','-af',normalization,'-ar','48000','-c:a','aac','-b:a','256k','-t','150',str(audio)])

youtube=OUT/'ANGLE_MORT_EP01_YOUTUBE_16x9_V49.mp4'
run('02_youtube',['-i',str(SOURCE),'-i',str(audio),'-i',str(SRT),'-map','0:v:0','-map','1:a:0','-map','2:s:0','-c:v','copy','-c:a','copy','-c:s','mov_text','-metadata:s:a:0','language=fra','-metadata:s:s:0','language=fra','-metadata:s:s:0','title=Français','-disposition:s:0','0','-metadata','title=ANGLE MORT — Épisode 01','-metadata','comment=V49 — montage existant V48, voix de Carla existante, mix normalisé.','-movflags','+faststart','-t','150',str(youtube)])

expr=str(SEGMENTS[-1][2])
for start,end,x0,x1 in reversed(SEGMENTS):
    x=str(x0) if x0==x1 else f'({x0}+({x1-x0})*(n-{start})/{end-start-1})'
    expr=f'if(lt(n,{end}),{x},{expr})'
vf=f"crop=404:720:x='{expr}':y=0,scale=1080:1920:flags=lanczos,setsar=1,ass='{ASS}'"
(WORK/'vertical_filter.txt').write_text(vf+'\n')
tiktok=OUT/'ANGLE_MORT_EP01_TIKTOK_9x16_V49.mp4'
run('03_tiktok',['-i',str(SOURCE),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-vf',vf,'-c:v','libx264','-threads','4','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','copy','-metadata:s:a:0','language=fra','-metadata','title=ANGLE MORT — Épisode 01 — Vertical','-metadata','comment=V49 — recadrage 9:16 de la source 720p, sous-titres français incrustés, voix de Carla existante.','-movflags','+faststart','-t','150',str(tiktok)])

probes={}
for path in [youtube,tiktok]:
    probes[path.name]=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)],text=True))
(WORK/'exports_probe.json').write_text(json.dumps(probes,ensure_ascii=False,indent=2)+'\n')
print('ALL_EXPORTS_COMPLETE',flush=True)

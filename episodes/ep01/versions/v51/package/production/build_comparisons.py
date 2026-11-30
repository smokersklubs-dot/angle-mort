from pathlib import Path
import subprocess, json

ROOT = Path('/workspace/scratch/4919db443c25/angle_mort')
WORK = ROOT / 'qa_independent/comparison_build'
OUT = ROOT / 'outputs'
WORK.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def tf(name, text):
    p = WORK / (name + '.txt')
    p.write_text(text, encoding='utf-8')
    return p

def dt(path, x, y, size, color='white', bold=False, enable=None):
    f = FONT_BOLD if bold else FONT
    s = f"drawtext=fontfile={f}:textfile={path}:x={x}:y={y}:fontsize={size}:fontcolor={color}:line_spacing=7"
    if enable:
        s += f":enable='{enable}'"
    return s

title = tf('title', 'ANGLE MORT')
subtitle = tf('subtitle', 'Marvin — « Même par les petites rues ? »')
detail = tf('detail', 'DÉTAIL\nBOUCHE')
speed1 = tf('speed1', 'VITESSE NORMALE · 1×')
speed2 = tf('speed2', 'RELECTURE · VITESSE NORMALE 1×')
speed3 = tf('speed3', 'RALENTI · 0,5× · SON ÉTIRÉ')
cut = tf('cut', 'COUPE VERS CARLA')

cases = [
    ('AVANT_APRES', 'AVANT_S08_M2_V49_2p5s.mp4', 'SEEDANCE_S08_M2_V51_VOIX_ORIGINALE.mp4',
     'AVANT V49', 'ESSAI V51 · SEEDANCE',
     'Même piste audio approuvée pour les deux images.',
     'ANGLE_MORT_MARVIN_AVANT_APRES_V51.mp4'),
    ('SEEDANCE_MAGI', 'SEEDANCE_S08_M2_V51_VOIX_ORIGINALE.mp4', 'MAGI2_S08_M2_V51_VOIX_ORIGINALE.mp4',
     'ESSAI SEEDANCE · 28 CRÉDITS', 'ESSAI MAGI-2 · 10 CRÉDITS',
     'Coûts des prises générées de 4 s. Même audio approuvé.',
     'ANGLE_MORT_COMPARAISON_SEEDANCE_MAGI2_V51.mp4'),
]

for tag, file_a, file_b, label_a, label_b, foot, filename in cases:
    la = tf(tag + '_label_a', label_a)
    lb = tf(tag + '_label_b', label_b)
    footp = tf(tag + '_footer', foot)
    graph = [
        '[0:v]trim=duration=2.5,setpts=PTS-STARTPTS,split=2[af0][ac0]',
        '[1:v]trim=duration=2.5,setpts=PTS-STARTPTS,split=2[bf0][bc0]',
        '[af0]scale=960:540:flags=lanczos,setsar=1[af]',
        '[bf0]scale=960:540:flags=lanczos,setsar=1[bf]',
        '[ac0]crop=iw*260/1280:ih*150/720:iw*320/1280:ih*170/720,scale=416:240:flags=lanczos,setsar=1[ac]',
        '[bc0]crop=iw*260/1280:ih*150/720:iw*320/1280:ih*170/720,scale=416:240:flags=lanczos,setsar=1[bc]',
        'color=c=0x0C121B:s=1080x1920:r=24:d=2.5[canvas]',
        '[canvas][af]overlay=60:176:shortest=1[p1]',
        '[p1][bf]overlay=60:1040:shortest=1[p2]',
        '[p2][ac]overlay=332:726:shortest=1[p3]',
        '[p3][bc]overlay=332:1590:shortest=1[p4]',
    ]
    decorations = [
        'drawbox=x=60:y=176:w=960:h=540:color=0x394555:t=1',
        'drawbox=x=60:y=1040:w=960:h=540:color=0x394555:t=1',
        'drawbox=x=332:y=726:w=416:h=240:color=0x394555:t=1',
        'drawbox=x=332:y=1590:w=416:h=240:color=0x394555:t=1',
        'drawbox=x=60:y=980:w=960:h=1:color=0x394555:t=fill',
        dt(title,60,20,38,bold=True),
        dt(subtitle,60,72,27,color='0xCFD7E3'),
        dt(la,60,128,32,color='0xD9E4F4',bold=True),
        dt(lb,60,992,32,color='0xD9E4F4',bold=True),
        dt(detail,60,809,24,color='0xAAB7C9',bold=True),
        dt(detail,60,1673,24,color='0xAAB7C9',bold=True),
    ]
    if tag == 'AVANT_APRES':
        decorations += [
            "drawbox=x=332:y=806:w=416:h=63:color=0x0C121B@0.85:t=fill:enable='gte(t,2.166667)'",
            dt(cut,351,823,27,enable='gte(t,2.166667)'),
        ]
    graph.append('[p4]' + ','.join(decorations) + '[base]')
    graph.extend([
        '[base]split=3[n0][n1][s0]',
        '[s0]setpts=2*PTS,fps=24,tpad=stop_mode=clone:stop_duration=0.1,trim=duration=5,setpts=PTS-STARTPTS[s1]',
        '[2:a]atrim=duration=2.5,asetpts=PTS-STARTPTS,asplit=3[a0][a1][as0]',
        '[as0]atempo=0.5,apad=pad_dur=0.2,atrim=duration=5,asetpts=PTS-STARTPTS[a2]',
        '[n0][a0][n1][a1][s1][a2]concat=n=3:v=1:a=1[vseq][aout]',
    ])
    footer = [
        dt(speed1,60,1852,28,bold=True,enable='lt(t,2.5)'),
        dt(speed2,60,1852,28,bold=True,enable='gte(t,2.5)*lt(t,5)'),
        dt(speed3,60,1852,28,bold=True,enable='gte(t,5)'),
        dt(footp,60,1893,23,color='0xAAB7C9'),
    ]
    graph.append('[vseq]' + ','.join(footer) + '[vout]')
    fp = WORK / (tag + '.filter.txt')
    fp.write_text(';\n'.join(graph), encoding='utf-8')
    target = OUT / filename
    cmd = [
        'ffmpeg','-hide_banner','-loglevel','warning','-y',
        '-i',str(ROOT/'analysis'/file_a),
        '-i',str(ROOT/'analysis'/file_b),
        '-i',str(ROOT/'analysis/MIX_APPROUVE_S08_M2_2p5s.wav'),
        '-filter_complex_threads','2','-filter_complex_script',str(fp),
        '-map','[vout]','-map','[aout]',
        '-c:v','libx264','-preset','medium','-crf','18','-threads','4',
        '-pix_fmt','yuv420p','-r','24',
        '-c:a','aac','-b:a','192k','-ar','48000',
        '-t','10','-movflags','+faststart',
        '-metadata','title='+filename.removesuffix('.mp4'),
        str(target),
    ]
    print('Rendering',filename,flush=True)
    subprocess.run(cmd,check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)],text=True))
    (WORK/(tag+'_probe.json')).write_text(json.dumps(probe,indent=2),encoding='utf-8')
    print('Completed',filename,probe['format']['duration'],target.stat().st_size,flush=True)

#!/usr/bin/env python3
"""Retime selected V52 pictures only; approved audio is always copied at assembly."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('spec', type=Path)
    args = p.parse_args()
    spec = json.loads(args.spec.read_text())
    root = Path(__file__).resolve().parents[2]
    src, dst = root / spec['input'], root / spec['output']
    a, b = spec['from'], spec['to']
    assert len(a) == len(b) and a[0] == b[0] == 0
    assert all(y > x for x, y in zip(a, a[1:]))
    assert all(y > x for x, y in zip(b, b[1:]))
    branches = [f'{b[i]:.12f}+(T-{a[i]:.12f})*{(b[i+1]-b[i])/(a[i+1]-a[i]):.12f}' for i in range(len(a)-1)]
    expression = branches[-1]
    for i in range(len(branches)-2, -1, -1):
        expression = f'if(lt(T,{a[i+1]:.12f}),{branches[i]},{expression})'
    frames = round(spec['duration'] * 24)
    vf = (f"setpts='({expression})/TB',minterpolate=fps=24:mi_mode=blend,"
          f'tpad=stop_mode=clone:stop_duration={spec["duration"]},trim=end_frame={frames},setpts=N/(24*TB),'
          'scale=1280:720:flags=lanczos,setsar=1,format=yuv420p')
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = ['ffmpeg','-v','error','-nostdin','-y','-threads','2','-filter_threads','2','-i',str(src),
           '-map','0:v:0','-an','-sn','-dn','-vf',vf,'-frames:v',str(frames),'-r','24','-c:v','libx264',
           '-crf','16','-preset','fast','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)]
    subprocess.run(cmd, check=True)
    probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(dst)]))
    s = probe['streams'][0]
    assert len(probe['streams']) == 1 and s['codec_type'] == 'video'
    assert int(s['nb_read_frames']) == frames and (s['width'],s['height']) == (1280,720)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dst),'-f','null','-'], check=True)
    report = dict(spec, input_sha256=digest(src), output_sha256=digest(dst), filter=vf,
                  output_frames=frames, muted=True, full_decode='passed', command=cmd)
    rp = args.spec.with_name(args.spec.stem + '_result.json')
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({'output':str(dst),'frames':frames,'sha256':report['output_sha256'],'report':str(rp)}))

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Deterministic S06: source screen tracked into the static corrected console.

No media generation, no new text, no retiming and no audio processing.
Requires Python, numpy, scipy, Pillow, ffmpeg, ffprobe.
"""
from pathlib import Path
import subprocess
import json
import hashlib
import struct
import time
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
QA = Path(__file__).resolve().parent
SOURCE = ROOT / 'sources/ANGLE_MORT_EP01_YOUTUBE_16x9_V49.mp4'
PLATE = QA / 'S06_CONSOLE_UTILITAIRE_V52_PLATE.png'
OUTPUT = QA / 'FINAL_S06_CONSOLE_V52.mp4'
TRACKING = QA / 'S06_SCREEN_TRACKING.json'
WIDTH, HEIGHT, FPS, COUNT = 1280, 720, 24, 240
SOURCE_FIRST_FRAME = 1753

# Four points lie inside the dark glass; the rounded feathered matte stays
# inside the immutable generated bezel. Order: TL, TR, BR, BL.
SOURCE_SCREEN = np.array([[537.,126.],[749.,120.],[758.,579.],[541.,583.]])
TARGET_SCREEN = np.array([[537.,126.],[748.,119.],[758.,575.],[541.,580.]])
CENTER = np.array([650.,350.])

def source_pipe(pix_fmt):
    # 73.000 s is exactly source frame 1752 (last Ji frame).
    # Remove that one frame, retaining n1753..n1992 inclusive.
    return subprocess.Popen([
        'ffmpeg','-v','error','-ss','73','-i',str(SOURCE),'-an',
        '-vf','trim=start_frame=1:end_frame=241,setpts=PTS-STARTPTS',
        '-frames:v',str(COUNT),'-pix_fmt',pix_fmt,'-f','rawvideo','pipe:1'
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def read_exact(pipe, size):
    data = bytearray()
    while len(data) < size:
        chunk = pipe.read(size-len(data))
        if not chunk:
            raise RuntimeError(f'Unexpected video end: {len(data)} / {size}')
        data.extend(chunk)
    return bytes(data)

def affine_matrix(p):
    dx,dy,sx,sy,shx,shy = p
    linear=np.array([[sx,shx],[shy,sy]])
    trans=CENTER+np.array([dx,dy])-linear@CENTER
    return np.column_stack((linear,trans))

def estimate_tracking():
    pipe=source_pipe('gray')
    raw=read_exact(pipe.stdout,WIDTH*HEIGHT)
    first=np.frombuffer(raw,np.uint8).reshape(HEIGHT,WIDTH).astype(np.float64)
    first=gaussian_filter(first,.65)
    gy,gx=np.gradient(first)
    mag=np.hypot(gx,gy)
    zone=np.zeros((HEIGHT,WIDTH),bool)
    zone[100:138,535:747]=True
    zone[145:340,741:781]=True
    zone[480:574,746:786]=True
    zone[155:340,516:543]=True
    zone[480:560,519:546]=True
    zone[577:603,550:748]=True
    ys,xs=np.nonzero(zone & (mag>2.5))
    if len(xs)>4500:
        rng=np.random.default_rng(52)
        choose=rng.choice(len(xs),4500,replace=False)
        xs,ys=xs[choose],ys[choose]
    xs,ys=xs.astype(float),ys.astype(float)
    xx,yy=xs-CENTER[0],ys-CENTER[1]
    template=first[ys.astype(int),xs.astype(int)]
    params=np.array([0.,0.,1.,1.,0.,0.])
    rows=[{'frame':0,'source_frame':SOURCE_FIRST_FRAME,'params':params.tolist(),
           'matrix':affine_matrix(params).tolist(),'median_abs_residual':0.,'nfev':0}]
    for i in range(1,COUNT):
        raw=read_exact(pipe.stdout,WIDTH*HEIGHT)
        frame=np.frombuffer(raw,np.uint8).reshape(HEIGHT,WIDTH).astype(np.float64)
        frame=gaussian_filter(frame,.65)
        grad_y,grad_x=np.gradient(frame)
        def coords(p):
            dx,dy,sx,sy,shx,shy=p
            return np.array([CENTER[1]+dy+shy*xx+sy*yy,
                             CENTER[0]+dx+sx*xx+shx*yy])
        def residual(p):
            return map_coordinates(frame,coords(p),order=1,mode='nearest',prefilter=False)-template
        def jac(p):
            c=coords(p)
            ix=map_coordinates(grad_x,c,order=1,mode='nearest',prefilter=False)
            iy=map_coordinates(grad_y,c,order=1,mode='nearest',prefilter=False)
            return np.column_stack((ix,iy,ix*xx,iy*yy,ix*yy,iy*xx))
        fit=least_squares(residual,params,jac=jac,loss='soft_l1',f_scale=8,
                          x_scale=[10,10,.05,.05,.03,.03],max_nfev=35,
                          ftol=2e-5,xtol=2e-5,gtol=2e-5)
        params=fit.x
        rows.append({'frame':i,'source_frame':SOURCE_FIRST_FRAME+i,
                     'params':params.tolist(),'matrix':affine_matrix(params).tolist(),
                     'median_abs_residual':float(np.median(np.abs(residual(params)))),
                     'nfev':int(fit.nfev)})
        if i%40==0:
            print(f'tracked {i}/{COUNT}, residual {rows[-1]["median_abs_residual"]:.3f}',flush=True)
    stderr=pipe.stderr.read().decode()
    if pipe.wait():
        raise RuntimeError(stderr)
    TRACKING.write_text(json.dumps({'method':'Affine Lucas-Kanade style robust intensity registration on source phone bezel, warm started per frame; no screen-content landmarks',
        'point_count':len(xs),'source_screen_quad':SOURCE_SCREEN.tolist(),
        'target_screen_quad':TARGET_SCREEN.tolist(),'tracking':rows},indent=2))
    return rows

def homography(src,dst):
    # Forward map src -> dst, last element fixed to 1.
    a=[];b=[]
    for (x,y),(u,v) in zip(src,dst):
        a.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
        b.extend([u,v])
    return np.append(np.linalg.solve(np.asarray(a),np.asarray(b)),1).reshape(3,3)

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def compose(rows):
    original_plate=Image.open(PLATE).convert('RGB')
    # The generated file is 1672 x 941, effectively 16:9 with sub-pixel rounding.
    plate=np.array(original_plate.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS))
    Image.fromarray(plate).save(QA/'S06_PLATE_1280_REFERENCE.png')
    unit=np.array([[0.,0.],[224.,0.],[224.,448.],[0.,448.]])
    h_unit=homography(TARGET_SCREEN,unit)
    h_source=homography(TARGET_SCREEN,SOURCE_SCREEN)
    x0,y0,x1,y1=525,110,771,589
    gy,gx=np.mgrid[y0:y1,x0:x1]
    xy=np.stack((gx.ravel(),gy.ravel(),np.ones(gx.size)))
    uv=h_unit@xy;uv=uv[:2]/uv[2:]
    ref=h_source@xy;ref=ref[:2]/ref[2:]
    # Rounded rectangle signed distance, 24-pixel radius in canonical glass.
    q=np.abs(uv-np.array([[112.],[224.]]))-np.array([[88.],[200.]])
    sdf=np.hypot(np.maximum(q[0],0),np.maximum(q[1],0))+np.minimum(np.maximum(q[0],q[1]),0)-24
    alpha=np.clip(-sdf/2.0,0,1).reshape(gy.shape)
    Image.fromarray(np.uint8(alpha*255)).save(QA/'S06_SCREEN_MATTE_ROI.png')
    pipe=source_pipe('rgb24')
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
        '-s',f'{WIDTH}x{HEIGHT}','-r',str(FPS),'-i','pipe:0','-an',
        '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',
        '-frames:v',str(COUNT),'-movflags','+faststart',str(OUTPUT)],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    proof_frames={0,19,20,26,48,68,79,80,81,82,120,239}
    first_source=None
    for i,row in enumerate(rows):
        raw=read_exact(pipe.stdout,WIDTH*HEIGHT*3)
        source=np.frombuffer(raw,np.uint8).reshape(HEIGHT,WIDTH,3)
        if i==0:first_source=source.copy()
        affine=np.asarray(row['matrix'])
        coords=affine@np.vstack((ref,np.ones(ref.shape[1])))
        samples=np.stack([map_coordinates(source[:,:,c].astype(float),[coords[1],coords[0]],
                    order=1,mode='nearest',prefilter=False) for c in range(3)],axis=1)
        samples=samples.reshape((*gy.shape,3))
        frame=plate.copy()
        background=frame[y0:y1,x0:x1].astype(float)
        frame[y0:y1,x0:x1]=np.clip(np.rint(background*(1-alpha[:,:,None])+samples*alpha[:,:,None]),0,255).astype(np.uint8)
        enc.stdin.write(frame.tobytes())
        if i in proof_frames:
            Image.fromarray(frame).save(QA/f'S06_COMPOSITE_QA_{i:03d}.png')
            Image.fromarray(source).save(QA/f'S06_SOURCE_QA_{i:03d}.png')
            debug=Image.fromarray(source.copy());d=ImageDraw.Draw(debug)
            corners=(affine@np.column_stack((SOURCE_SCREEN,np.ones(4))).T).T
            d.line([tuple(x) for x in corners]+[tuple(corners[0])],fill=(255,0,0),width=2)
            debug.save(QA/f'S06_TRACK_QA_{i:03d}.jpg',quality=94)
        if i%60==0:print(f'composited {i}/{COUNT}',flush=True)
    enc.stdin.close()
    enc_err=enc.stderr.read().decode();status=enc.wait()
    src_err=pipe.stderr.read().decode();src_status=pipe.wait()
    if status or src_status:raise RuntimeError(enc_err+'\n'+src_err)
    Image.fromarray(first_source).save(QA/'S06_ORIGINAL_FIRST_FRAME.png')
    return original_plate.size

def verify(original_plate_size,rows):
    probe=json.loads(subprocess.run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(OUTPUT)],check=True,capture_output=True,text=True).stdout)
    subprocess.run(['ffmpeg','-v','error','-i',str(OUTPUT),'-f','null','-'],check=True)
    (QA/'FINAL_S06_CONSOLE_V52_PROBE.json').write_text(json.dumps(probe,indent=2))
    atoms=[];data=OUTPUT.read_bytes();offset=0
    while offset+8<=len(data):
        size,kind=struct.unpack('>I4s',data[offset:offset+8]);atoms.append(kind.decode('ascii','ignore'))
        if size==1:size=struct.unpack('>Q',data[offset+8:offset+16])[0]
        if not size:break
        offset+=size
    v=next(s for s in probe['streams'] if s['codec_type']=='video')
    assert v['width']==WIDTH and v['height']==HEIGHT
    assert int(v['nb_frames'])==COUNT and v['r_frame_rate']=='24/1'
    assert not any(s['codec_type']=='audio' for s in probe['streams'])
    assert abs(float(probe['format']['duration'])-10)<.001
    report={'output':str(OUTPUT),'source':str(SOURCE),'plate':str(PLATE),
        'source_sha256':sha(SOURCE),'plate_sha256':sha(PLATE),'output_sha256':sha(OUTPUT),
        'source_interval_seconds':[SOURCE_FIRST_FRAME/FPS,(SOURCE_FIRST_FRAME+COUNT)/FPS],
        'source_frames_inclusive':[SOURCE_FIRST_FRAME,SOURCE_FIRST_FRAME+COUNT-1],
        'frame_count':COUNT,'fps':FPS,'duration':10,'dimensions':[WIDTH,HEIGHT],
        'original_plate_dimensions':original_plate_size,'audio_streams':0,
        'codec':v['codec_name'],'pix_fmt':v['pix_fmt'],'faststart':atoms.index('moov')<atoms.index('mdat'),
        'full_decode':'passed','notification':'Original source pixels from the corresponding source frame; no text, timing change, invented UI or audio processing.',
        'geometry':'Source phone bezel tracked by a six-parameter affine transform. Original screen projected into fixed plate glass via homography; rounded 2-pixel feather inside immutable plate bezel.',
        'tracking_median_residual_max':max(r['median_abs_residual'] for r in rows),
        'qa_limitation':'Tracking residual is an intensity measure, not a certified geometric error. See the separate visual review and decoded-frame evidence.'}
    (QA/'FINAL_S06_CONSOLE_V52_PROVENANCE.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
    print(json.dumps(report,indent=2,ensure_ascii=False),flush=True)

if __name__=='__main__':
    start=time.time()
    if TRACKING.exists():
        saved=json.loads(TRACKING.read_text())
        rows=saved['tracking']
        saved['source_screen_quad']=SOURCE_SCREEN.tolist()
        saved['target_screen_quad']=TARGET_SCREEN.tolist()
        TRACKING.write_text(json.dumps(saved,indent=2))
        print('Using saved tracking',flush=True)
    else:rows=estimate_tracking()
    size=compose(rows)
    verify(size,rows)
    print(f'Elapsed {time.time()-start:.1f} s',flush=True)

#!/usr/bin/env python3
"""Deterministic clay frame exporter: seek by absolute time, never record a slow realtime browser.

Input voice files are never uploaded. Optional --audio points to a local approved MP3.
Run from anywhere, no server setup needed. Requires playwright, Chromium and ffmpeg.
"""
from __future__ import annotations
import argparse,base64,datetime,json,math,mimetypes,os,pathlib,shutil,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[1]


def playwright_chromium():
    from playwright.sync_api import sync_playwright
    return sync_playwright

def render(scene_name, options):
    from playwright.sync_api import sync_playwright
    scene=json.loads((ROOT/'scenes'/f'{scene_name}.json').read_text())
    duration=float(scene['durationSec']);fps=int(scene['fps']);total=math.ceil(duration*fps)
    if options.limit_frames:total=min(total,options.limit_frames)
    output=pathlib.Path(options.out).resolve() if options.out else ROOT/'output'
    output.mkdir(parents=True,exist_ok=True)
    outname=f'ANGLE_MORT_EP01_{scene_name}_CLAY_V32'
    outfile=output/(outname+'.mp4')
    qa_file=output/(outname+'_qa.json')
    stills=output/(outname+'_keyframes')
    stills.mkdir(exist_ok=True)
    print(f'{scene_name}: {total} frames, {fps} fps, reference duration {duration:.3f}s')
    html=(ROOT/'index.html').read_text(encoding='utf8').replace('<head>','<head><base href="https://whitebox.local/">')
    # Route from local disk only; all remote media, font and CDN requests are intentionally blocked.
    def local_route(route):
        url=route.request.url
        if url.startswith('https://whitebox.local/'):
            relative=url.removeprefix('https://whitebox.local/').split('?')[0].lstrip('/')
            local=(ROOT/relative).resolve()
            if local.is_file() and local.is_relative_to(ROOT):
                ctype=mimetypes.guess_type(str(local))[0] or 'application/octet-stream'
                return route.fulfill(status=200,body=local.read_bytes(),content_type=ctype,headers={'Access-Control-Allow-Origin':'*'})
        route.abort()
    with sync_playwright() as p:
        path=options.chrome or shutil.which('chromium') or shutil.which('google-chrome') or shutil.which('chrome')
        launch={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader']}
        if path:launch['executable_path']=path
        browser=p.chromium.launch(**launch)
        page=browser.new_page(viewport={'width':max(960,options.width+380),'height':max(720,int(options.width*.66))},device_scale_factor=1)
        errors=[];page.on('pageerror',lambda exc:errors.append(str(exc)))
        page.route('**/*',local_route)
        page.set_content(html,wait_until='domcontentloaded')
        page.wait_for_function('window.__WHITEBOX__?.ready()',timeout=16000)
        page.evaluate('(s)=>window.__WHITEBOX__.selectScene(s)',scene_name)
        engine=page.evaluate('window.__WHITEBOX__.getEngine()')
        print('Renderer:',engine)
        if options.require_three and engine!='three':
            raise RuntimeError('Three.js local vendor absent. Run: npm install && npm run vendor:three')
        page.evaluate('(w)=>{const canvas=document.getElementById("sceneCanvas");canvas.style.width=w+"px";canvas.style.height=(w*9/16)+"px";}',options.width)
        page.wait_for_timeout(100)
        q=page.evaluate('window.__WHITEBOX__.qa()')
        q['exportEngine']=engine;q['timestampUTC']=datetime.datetime.now(datetime.timezone.utc).isoformat();q['exportLimitFrames']=total;q['approvedAudioIncluded']=bool(options.audio)
        qa_file.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        still_times=[0,1,4,6,9,11,13,15,17,18.8] if scene_name=='S08' else [0,2,5.6,8,10.8,13.5,16.3]
        stillframes={int(min(total-1,max(0,round(x*fps)))) for x in still_times}
        # MP4 frame encoder; exact absolute timeline at each frame.
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-r',str(fps),'-i','pipe:0']
        if options.audio:
            if not pathlib.Path(options.audio).is_file():raise FileNotFoundError(options.audio)
            cmd+=['-i',str(pathlib.Path(options.audio).resolve()),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','192k']
        cmd+=['-c:v','libx264','-pix_fmt','yuv420p','-preset','ultrafast','-crf','22','-movflags','+faststart','-t',f'{min(duration,total/fps):.3f}',str(outfile)]
        ff=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        tic=time.monotonic()
        try:
            for frame in range(total):
                encoded=page.evaluate('''(t) => {window.__WHITEBOX__.seek(t);return document.getElementById('sceneCanvas').toDataURL('image/jpeg',0.83).split(',')[1]}''',frame/fps)
                framebytes=base64.b64decode(encoded)
                ff.stdin.write(framebytes)
                if frame in stillframes:(stills/f'{frame:04d}.jpg').write_bytes(framebytes)
                if frame>0 and frame%96==0:print('  rendered',frame,'/',total,'frames')
        finally:
            ff.stdin.close()
            outputerr=ff.stderr.read().decode('utf8',errors='replace')
            code=ff.wait(timeout=30)
            browser.close()
        if code:raise RuntimeError('FFmpeg error: '+outputerr[-1200:])
        print('Completed:',outfile,'bytes',outfile.stat().st_size,'elapsed',round(time.monotonic()-tic,1),'s')
        print('QA:',qa_file)
        if errors:print('Browser warnings/errors:',errors[:5])
    return outfile

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--scene',choices=['S08','S09','all'],default='S08')
    ap.add_argument('--audio',help='Path to approved local MP3, single-scene exports only')
    ap.add_argument('--out',help='Output directory')
    ap.add_argument('--width',type=int,default=640)
    ap.add_argument('--limit-frames',type=int,default=0,help='Smoke-test only: render first N frames')
    ap.add_argument('--chrome',help='Path to Chrome/Chromium executable')
    ap.add_argument('--require-three',action='store_true',help='Fail instead of using the 2.5D fallback')
    opts=ap.parse_args()
    if opts.scene=='all' and opts.audio:ap.error('--audio cannot be used with all; render each scene separately')
    for s in (['S08','S09'] if opts.scene=='all' else [opts.scene]):render(s,opts)
if __name__=='__main__':main()

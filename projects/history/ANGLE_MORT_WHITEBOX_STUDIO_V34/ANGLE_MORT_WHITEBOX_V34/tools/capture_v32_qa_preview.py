#!/usr/bin/env python3
"""Capture actual UI canvas at dialogue times (fallback unless Three.js is installed)."""
import mimetypes, pathlib, shutil
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
def serve(route):
 u=route.request.url
 if u.startswith('https://whitebox.local/'):
  f=(ROOT/u.removeprefix('https://whitebox.local/').split('?')[0].lstrip('/')).resolve()
  if f.is_file() and f.is_relative_to(ROOT):
   return route.fulfill(status=200,body=f.read_bytes(),content_type=mimetypes.guess_type(str(f))[0] or 'application/octet-stream',headers={'Access-Control-Allow-Origin':'*'})
 route.abort()
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader'])
 pg=browser.new_page(viewport={'width':1200,'height':850})
 pg.route('**/*',serve)
 html=(ROOT/'index.html').read_text().replace('<head>','<head><base href="https://whitebox.local/">')
 pg.set_content(html,wait_until='domcontentloaded')
 pg.wait_for_function('window.__WHITEBOX__?.ready()',timeout=16000)
 photos=[]
 for name,t,cam in [('CARLA',9.4,'CARLA_FACE_QA'),('MARVIN',13.35,'MARVIN_FACE_QA')]:
  pg.locator(f'[data-camera="{cam}"]').click()
  pg.evaluate('(t)=>window.__WHITEBOX__.seek(t)',t)
  raw=pg.locator('#viewport').screenshot()
  import io
  i=Image.open(io.BytesIO(raw)).convert('RGB').resize((640,364))
  photos.append((name,t,i))
 img=Image.new('RGB',(1280,412),'#121822');dr=ImageDraw.Draw(img)
 for k,(name,t,i) in enumerate(photos):
  img.paste(i,(640*k,38));dr.text((640*k+15,13),f'{name} / S08 / {t:.2f}s - PREVIS PROXY 2.5D',fill='white')
 out=ROOT/'output'/'APERCU_S08_BOUCHES_V32_FALLBACK.jpg';img.save(out,quality=82)
 print('Saved',out,'renderer',pg.evaluate('window.__WHITEBOX__.getEngine()'))
 browser.close()

#!/usr/bin/env python3
"""Browser smoke tests without internet; verifies app control wiring, export and proxy QA."""
import json,mimetypes,pathlib,shutil
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
html=(ROOT/'index.html').read_text(encoding='utf-8').replace('<head>','<head><base href="https://whitebox.local/">')

def serve(route):
 url=route.request.url
 if url.startswith('https://whitebox.local/'):
  p=(ROOT/url.removeprefix('https://whitebox.local/').split('?')[0].lstrip('/')).resolve()
  if p.is_file() and p.is_relative_to(ROOT):
   route.fulfill(status=200,body=p.read_bytes(),content_type=mimetypes.guess_type(str(p))[0] or 'application/octet-stream',headers={'Access-Control-Allow-Origin':'*'});return
 route.abort()

with sync_playwright() as p:
 path=shutil.which('chromium') or shutil.which('google-chrome')
 kwargs={'headless':True,'args':['--no-sandbox','--enable-unsafe-swiftshader']}
 if path:kwargs['executable_path']=path
 browser=p.chromium.launch(**kwargs)
 page=browser.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
 errors=[];page.on('pageerror',lambda exc:errors.append(str(exc)))
 page.route('**/*',serve)
 page.set_content(html,wait_until='domcontentloaded')
 page.wait_for_function('window.__WHITEBOX__?.ready()',timeout=16000)
 assert page.evaluate('window.__WHITEBOX__.scene().shotId')=='EP01-P01-S08'
 assert page.evaluate('window.__WHITEBOX__.scene().dialogues[0].cues[0].phoneme')
 assert 'PHONÉTIQUE' in page.locator('.brandtext').inner_text()
 page.locator('[data-camera="DIALOGUE_QA"]').click()
 assert 'DIALOGUE' in page.locator('#cameraName').inner_text()
 assert abs(page.evaluate('window.__WHITEBOX__.scene().durationSec')-19.042)<1e-6
 page.evaluate('window.__WHITEBOX__.seek(5.4)')
 assert page.evaluate("window.__WHITEBOX__.actorMouth('PERS-004',5.4).openness")==0
 page.evaluate('window.__WHITEBOX__.seek(9.2)')
 assert page.evaluate("window.__WHITEBOX__.actorMouth('PERS-001',9.2).openness")==0
 page.locator('[data-camera="CARLA_FACE_QA"]').click()
 assert 'CARLA' in page.locator('#cameraName').inner_text()
 page.locator('#dialogueList .dialogue:nth-child(2)').click()
 assert 'IPA' in page.locator('#phonemeInfo').inner_text()
 assert page.locator('#mouthQA').count()==1
 assert 'S08-C-A' in page.locator('#visemeEditor').inner_text()
 page.locator('#visemeEditor [data-viseme="O"]').click()
 with page.expect_download() as dl:page.locator('#exportSceneBtn').click()
 assert 'scene' in dl.value.suggested_filename
 page.locator('#shotSelect').select_option('S09')
 page.wait_for_function("window.__WHITEBOX__?.scene().shotId==='EP01-P01-S09'",timeout=3000)
 assert page.evaluate('window.__WHITEBOX__.scene().durationSec')==17
 assert page.evaluate('window.__WHITEBOX__.qa().status')=='REVIEW'
 assert not errors,errors
 page.screenshot(path=str(ROOT/'output'/'PREVIEW_V32_FALLBACK_S09.png'),full_page=True)
 print('Browser smoke PASS: S08/S09, IPA cues, dialogue camera, mouth HUD, speaker isolation, JSON export, scene QA.')
 print('Renderer:',page.evaluate('window.__WHITEBOX__.getEngine()'))
 browser.close()

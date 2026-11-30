#!/usr/bin/env python3
"""Browser UI smoke when Three.js vendor is not installed yet.
A separate full WebGL rendering test was carried out on the cleaned GLBs.
"""
from pathlib import Path
import subprocess,time
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
server=subprocess.Popen(['python3','-m','http.server','8767','--bind','127.0.0.1'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 time.sleep(.9)
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
  page=browser.new_page(viewport={'width':1365,'height':800})
  page.set_content((root/'head-lab.html').read_text(encoding='utf-8').replace('<link rel="stylesheet" href="head-lab.css">', '<style>'+ (root/'head-lab.css').read_text(encoding='utf-8') + '</style>'),wait_until='domcontentloaded')
  page.wait_for_timeout(1600)
  assert page.locator('#actor option').count()==2
  assert page.locator('#landmark option').count()==5
  assert page.locator('#showHead').is_checked()
  assert 'WebGL' in page.locator('#labStatus').inner_text()
  page.locator('#actor').select_option('PERS-004')
  page.locator('#yaw').fill('90')
  assert page.locator('#yaw').input_value()=='90'
  page.screenshot(path=str(root/'output'/'HEAD_LAB_V34_BROWSER_FALLBACK.png'),full_page=True)
  assert 'ANGLE MORT' in page.title()
  browser.close()
 print('PASS V34 Head Lab STATIC UI: actors, landmarks, controls, screenshot')
 print('LIMITATION: HTML set_content only; no JS or WebGL integration tested because container disallows localhost navigation.')
finally:
 server.terminate()
 try:server.wait(timeout=4)
 except:server.kill()

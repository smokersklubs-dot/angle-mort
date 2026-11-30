#!/usr/bin/env python3
"""Standalone check of French IPA PRE-ALIGNMENT: NOT sound-level QA."""
from pathlib import Path
import json,math
ROOT=Path(__file__).resolve().parents[1]
FPS=24
for name in ['S08','S09']:
 sc=json.loads((ROOT/'scenes'/f'{name}.json').read_text(encoding='utf8'))
 errors=[]
 for d in sc['dialogues']:
  cues=d['cues'];start=round(d['startSec']*FPS);end=round(d['endSec']*FPS)
  if cues[0]['startFrame']!=start or cues[-1]['endFrame']!=end: errors.append(d['id']+': boundaries')
  for a,b in zip(cues,cues[1:]):
   if a['endFrame']>b['startFrame']:errors.append(d['id']+': overlap')
  if any(c['shape'] not in ('A','E','O','U','M','F','S','REST') for c in cues):errors.append(d['id']+': viseme shape')
  if any(not (0<=c['weight']<=1) for c in cues):errors.append(d['id']+': cue weight')
  if d['visemeStatus'] not in ('PHONEMETIC_APPROX_REQUIRES_HUMAN_ALIGNMENT','ASR_WORD_APPROX_PHONEMES_NOT_ACOUSTICALLY_FORCED'):errors.append(d['id']+': status')
  if len(d['wordAlignment'])<2:errors.append(d['id']+': no words')
  print(name,d['id'],len(d['wordAlignment']),'mots',len(cues),'visèmes',f'{d["startSec"]:.2f}–{d["endSec"]:.2f}s')
 if errors:raise SystemExit('\n'.join(errors))
 print(name,': OK données prévisionnelles, QA audio et visages PAS validée')

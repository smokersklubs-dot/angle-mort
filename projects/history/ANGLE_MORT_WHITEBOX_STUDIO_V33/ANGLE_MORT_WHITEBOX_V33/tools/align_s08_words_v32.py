#!/usr/bin/env python3
"""Improve S08 cue placement with timestamps observed in the approved S08 MP3.

Whisper-base word timestamps (26 Nov 2026) are imperfect, not frame-accurate;
French pronunciations within each word remain eSpeak estimates. The S09 ASR
was unreliable and must not be silently forced onto its cues.
"""
import json,sys,math
from pathlib import Path
from build_phonetics_v32 import ROOT,FPS,ipa_word,phone_list,phone_shape,WEIGHTS,distribute_frames
P=ROOT/'scenes'/'S08.json'
anchors={
 'S08-M-A':[
  ('Carla',3.26,3.86),('dis-moi',3.86,4.70),('que',4.70,4.90),("t'as",4.90,5.06),('du',5.06,5.18),('nouveau',5.18,5.46),('Ça',5.84,5.92),('passe',5.92,6.06),('ou',6.06,6.32),('pas',6.32,6.48)
 ],
 'S08-C-A':[
  ('Non',7.70,8.38),('Derrière',8.98,9.42),("l'épicerie",9.42,10.14),("c'est",10.14,10.64),('bloqué',10.64,11.06)
 ],
 'S08-M-B':[
  ('Même',12.60,13.06),('par',13.06,13.28),('les',13.28,13.44),('petites',13.44,13.72),('rues',13.72,14.02)
 ],
 'S08-C-B':[
  ('Faut',15.22,15.50),('voir',15.50,15.92)
 ]
}

def aligned_segment(word,start,end,dialogue_id,ordinal):
 s=round(start*FPS);e=round(end*FPS);count=e-s
 if count<=0: return []
 phones=phone_list(ipa_word(word)) or ['ə']
 parts=[]
 for phone in phones:
  sh=phone_shape(phone)
  if parts and parts[-1][1]==sh: parts[-1]=(parts[-1][0]+phone,sh)
  else: parts.append((phone,sh))
 while len(parts)>count:
  # The waveform can't resolve more distinct viseme changes than available
  # frames; merge the least visible consonant with a neighbor.
  selected=next((i for i,(_,sh) in enumerate(parts) if sh in ('S','F','M') and i+1<len(parts)),0)
  i=selected
  if i+1<len(parts):parts[i+1]=(parts[i][0]+parts[i+1][0],parts[i+1][1])
  else:parts[i-1]=(parts[i-1][0]+parts[i][0],parts[i-1][1])
  parts.pop(i)
 weights=[1.4 if sh in ('A','E','O','U') else .9 for _,sh in parts]
 lengths=distribute_frames(count,weights)
 cues=[];f=s
 for i,((phone,shape),n) in enumerate(zip(parts,lengths)):
  cues.append({'id':f'{dialogue_id}-ASR{ordinal:02d}{i:02d}','startFrame':f,'endFrame':f+n,'startSec':f/FPS,'endSec':(f+n)/FPS,'shape':shape,'weight':WEIGHTS[shape],
   'word':word,'phoneme':phone,'source':'S08_WHISPER_BASE_APPROX_WORD_BOUNDARY_ESPEAK_PHONE_ESTIMATE'})
  f+=n
 return cues

def main():
 sc=json.loads(P.read_text(encoding='utf-8'))
 for d in sc['dialogues']:
  aa=anchors[d['id']]
  d['startSec']=round(aa[0][1]*FPS)/FPS
  d['endSec']=round(aa[-1][2]*FPS)/FPS
  d['cues']=[];d['wordAlignment']=[]
  for i,(word,s,e) in enumerate(aa):
   cs=aligned_segment(word,s,e,d['id'],i)
   d['cues'].extend(cs)
   if cs:d['wordAlignment'].append({'index':i,'text':word,'ipa':ipa_word(word),'startFrame':cs[0]['startFrame'],'endFrame':cs[-1]['endFrame'],'startSec':cs[0]['startSec'],'endSec':cs[-1]['endSec'],'source':'WHISPER_BASE_S08_MP3_WORD_APPROX'})
  d['visemeStatus']='ASR_WORD_APPROX_PHONEMES_NOT_ACOUSTICALLY_FORCED'
  d['qa']='REVIEW'
  print(d['id'],f'{d["startSec"]:.3f}–{d["endSec"]:.3f}',len(d['cues']),'visèmes',len(d['wordAlignment']),'mots')
 sc['phonemeAlignment']='S08_WHISPER_BASE_WORD_TIMESTAMP_APPROX_PLUS_ESPEAK_FR_PHONEMES_NOT_VERIFIED'
 sc['note']='S08 word-time markers estimated from accepted audio via faster-whisper base and manually grouped. Pause gaps remain closed. The precise viseme boundaries are NOT validated against the waveform.'
 P.write_text(json.dumps(sc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()

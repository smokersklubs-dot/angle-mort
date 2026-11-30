#!/usr/bin/env python3
"""V32 phonetic PRE-ALIGNMENT for approved French dialogue.

Uses local espeak's French dictionary to estimate lip shapes from words.
It DOES NOT force-align voices or measure the recorded speaker's phonemes.
User must correct every scene before claiming finished lipsync.
"""
from __future__ import annotations
import json,re,subprocess,math,sys
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
FPS=24
WORDFIND=re.compile(r"[A-Za-zÀ-ÿ]+(?:['’\-][A-Za-zÀ-ÿ]+)*",re.UNICODE)
# IPA stress / accent modifiers are not individual phonemes.
SKIP=set('ˈˌːˑʰʲ̴̩̯̥̬̪̺̻̞̝̠̟̹̜̃̊̈͜͡\u0361')
VOWELS=set('aeiouyɛəɑɔœøɪʊɐɒʌɥwɜɞɤɵʏæ')
VSHAPES={
 'a':'A','ɑ':'A','ɐ':'A','æ':'A','ɒ':'A','ʌ':'A',
 'ɛ':'E','e':'E','ə':'E','i':'E','ɪ':'E','ɜ':'E',
 'o':'O','ɔ':'O','ɵ':'O','ɤ':'O','œ':'O','ø':'O',
 'u':'U','y':'U','ʊ':'U','ʏ':'U','w':'U','ɥ':'U',
 'p':'M','b':'M','m':'M','f':'F','v':'F'
}
WEIGHTS={'A':0.85,'E':0.67,'O':0.78,'U':0.70,'M':0.34,'F':0.48,'S':0.30,'REST':0.0}

@lru_cache(maxsize=500)
def ipa_word(word: str)->str:
 try:
  p=subprocess.run(['espeak','-q','--ipa=3','-v','fr-fr',word],capture_output=True,text=True,timeout=5)
  if p.returncode!=0:raise RuntimeError('espeak failed')
  return p.stdout.strip().replace(' ','').replace('\n','')
 except (FileNotFoundError,subprocess.TimeoutExpired,RuntimeError) as e:
  raise RuntimeError('espeak with French voice is required for build:phonetics') from e

def phone_list(ipa:str)->list[str]:
 # Separating IPA phoneme bases preserves the word-to-sound ordering but does
 # NOT know acoustic alignment and may split complex digraphs.
 import unicodedata
 phonemes=[]
 for c in ipa:
  if c in SKIP or unicodedata.combining(c) or c.isspace() or c in {'-','_','.',',','(',')'}:continue
  if unicodedata.category(c).startswith('L'):
   phonemes.append(c)
 return phonemes

def phone_shape(phone: str)->str:
 return VSHAPES.get(phone,'S')

def distribute_frames(n:int,weights:list[float])->list[int]:
 if not weights:return []
 if n<len(weights):
  # Keep every gesture at least one frame by selecting only the most meaningful
  # phonemes. Mark separately as approximated if this happens.
  raise ValueError(f'{n} frames cannot hold {len(weights)} distinct phonemes')
 base=[1]*len(weights);remaining=n-len(weights)
 total=sum(weights) or 1.0
 want=[remaining*w/total for w in weights]
 full=[math.floor(v) for v in want]
 rem=remaining-sum(full)
 order=sorted(range(len(weights)),key=lambda i:(want[i]-full[i],weights[i]),reverse=True)
 for i in order[:rem]:full[i]+=1
 return [base[i]+full[i] for i in range(len(weights))]

def align_dialogue(d):
 tokens=WORDFIND.findall(d['text'])
 if not tokens:raise ValueError('No words '+d['id'])
 words=[]
 for word in tokens:
  ipa=ipa_word(word)
  phones=phone_list(ipa)
  if not phones:
   phones=['ə']
  words.append({'text':word,'ipa':ipa,'phones':phones})
 start=round(d['startSec']*FPS);end=round(d['endSec']*FPS);n=end-start
 # Some eSpeak output yields more phones than rendered frame count;
 # compress contiguous repeated viseme shapes, not arbitrarily discard words.
 phonetic=[]
 for i,w in enumerate(words):
  shapes=[(p,phone_shape(p)) for p in w['phones']]
  compact=[]
  for p,shape in shapes:
   if compact and compact[-1]['shape']==shape:
    compact[-1]['phone']+=p
    compact[-1]['weight']+=0.35
   else:compact.append({'phone':p,'shape':shape,'weight':1.0 if shape in {'A','E','O','U'} else .70})
  phonetic.append(compact)
 # Never delete an entire word. If > frames, merge unvoiced middle phonemes.
 count=sum(len(x) for x in phonetic)
 while count>n:
  candidates=[(v['weight'],w_i,p_i) for w_i,gs in enumerate(phonetic) for p_i,v in enumerate(gs) if len(gs)>1]
  if not candidates:raise ValueError('Not enough video frames even for one shape per word '+d['id'])
  _,wi,pi=min(candidates)
  group=phonetic[wi]
  # merge to next if possible, else previous; safe neutral approximation.
  if pi+1<len(group): group[pi+1]['phone']=group[pi]['phone']+group[pi+1]['phone']
  else:group[pi-1]['phone']+=group[pi]['phone']
  group.pop(pi);count-=1
 flat=[]
 for i,grp in enumerate(phonetic):
  for v in grp:flat.append((i,v))
 lengths=distribute_frames(n,[v['weight']* (1.3 if v['shape'] in {'A','E','O','U'} else 1) for _,v in flat])
 cues=[];alignedWords=[];f=start
 for k,((word_index,v),flen) in enumerate(zip(flat,lengths)):
  w=words[word_index]
  if not alignedWords or alignedWords[-1]['index']!=word_index:
   alignedWords.append({'index':word_index,'text':w['text'],'ipa':w['ipa'],'startFrame':f,'endFrame':f+flen})
  else:alignedWords[-1]['endFrame']=f+flen
  cues.append({'id':f"{d['id']}-P{k+1:03}",'startSec':f/FPS,'endSec':(f+flen)/FPS,
   'startFrame':f,'endFrame':f+flen,'shape':v['shape'],'weight':WEIGHTS[v['shape']],
   'phoneme':v['phone'],'word':w['text'],'source':'ESPEAK_FR_IPA_ESTIMATE_NOT_AUDIO_ALIGNED'})
  f+=flen
 assert f==end
 d['cues']=cues
 d['wordAlignment']=[{**w,'startSec':w['startFrame']/FPS,'endSec':w['endFrame']/FPS} for w in alignedWords]
 d['visemeStatus']='PHONEMETIC_APPROX_REQUIRES_HUMAN_ALIGNMENT'
 d['qa']='REVIEW'
 return len(cues)

def run():
 print('SOURCE: local eSpeak French / timing proportional to phonemes, NOT waveform forced alignment')
 for name in ['S08','S09']:
  p=ROOT/'scenes'/f'{name}.json'
  scene=json.loads(p.read_text(encoding='utf8'))
  total=0
  for d in scene['dialogues']:
   count=align_dialogue(d);total+=count
   print(name,d['id'],f'{d["startSec"]:.2f}-{d["endSec"]:.2f}', 'words',len(d['wordAlignment']),'visemes',count)
  scene['phonemeAlignment']='ESPEAK_FR_IPA_TEXT_TIMING_ESTIMATE_NOT_FORCED_AUDIO'
  scene['whiteboxVersion']='V32-PHONETIC-MVP'
  p.write_text(json.dumps(scene,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
  print(name,'total',total)
if __name__=='__main__':run()

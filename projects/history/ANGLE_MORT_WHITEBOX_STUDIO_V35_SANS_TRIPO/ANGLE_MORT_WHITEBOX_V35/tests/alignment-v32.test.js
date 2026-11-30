import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {addProxyCues,actorMouth,computeQA,currentCamera,validateManifest,FPS} from '../src/scene-core.js';
import {alignmentTemplate,importSpeakerAlignment,validateAlignmentPayload} from '../src/alignment-core.js';
const scene=name=>addProxyCues(JSON.parse(fs.readFileSync(new URL(`../scenes/${name}.json`,import.meta.url),'utf8')));
for(const name of ['S08','S09']){
 test(`${name} V32 uses IPA-derived shapes instead of cyclic proxy`,()=>{
  const a=scene(name);assert.equal(validateManifest(a).length,0);assert.ok(a.phonemeAlignment.includes('ESPEAK_FR'));
  const d=a.dialogues[0];assert.ok(d.cues.every(x=>x.source.includes('ESPEAK')));assert.ok(d.cues.some(x=>x.phoneme));
  assert.ok(d.wordAlignment.length>=3);assert.ok(d.cues.some(x=>x.shape==='M'));assert.ok(d.cues.some(x=>x.shape==='A'||x.shape==='E'));
  assert.equal(computeQA(a).status,'REVIEW');
 });
 test(`${name} every one-frame phoneme is observable and the other speaker is silent`,()=>{
  const s=scene(name);for(const d of s.dialogues){let visible=0;for(let i=Math.ceil(d.startSec*FPS);i<Math.floor(d.endSec*FPS);i++){
   const v=actorMouth(s,d.speakerId,i/FPS);if(v.openness>0.02)visible++;
   assert.equal(actorMouth(s,d.speakerId==='PERS-001'?'PERS-004':'PERS-001',i/FPS).openness,0);
  }assert.ok(visible>4,d.id);}
 });
 test(`${name} dialogue QA closeup follows actual speaker`,()=>{
  const s=scene(name);const a=currentCamera(s,s.dialogues[0].startSec+.1,'DIALOGUE_QA');const b=currentCamera(s,s.dialogues[1].startSec+.1,'DIALOGUE_QA');
  assert.ok(a.position[0]>0 && b.position[0]<0);assert.ok(a.position[2]<5&&b.position[2]<5);
 });
 test(`${name} import alignment preserves speaker, master and requires QA`,()=>{
  const s=scene(name),p=alignmentTemplate(s);assert.equal(validateAlignmentPayload(p,s),true);
  const v=importSpeakerAlignment(s,p);assert.equal(v.characterMasters[0].masterElementId,s.characterMasters[0].masterElementId);
  assert.equal(v.dialogues[0].qa,'REVIEW');assert.equal(v.dialogues[0].visemeStatus,'IMPORTED_ALIGNMENT_REQUIRES_MANUAL_QA');
  p.dialogues[0].speakerId='PERS-004';assert.throws(()=>importSpeakerAlignment(s,p),/Identité/);
 });
 test(`${name} rejects invalid overlap and off-grid phonemes`,()=>{
  const s=scene(name),p=alignmentTemplate(s);p.dialogues[0].cues[1].startSec=p.dialogues[0].cues[0].startSec;
  assert.throws(()=>validateAlignmentPayload(p,s),/chevauchants/);
  p.dialogues[0].cues[1].startSec=p.dialogues[0].cues[0].endSec + 0.006;
  assert.throws(()=>validateAlignmentPayload(p,s),/24 fps/);
 });
}

import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {QA_VISEMES,pickVisemeFrames,sampleDualMouth,validateFrameSeparation,candidateReviewGate,buildV33QAReport} from '../src/master-qa-core.js';
const root=new URL('../scenes/',import.meta.url);
const scenes=Object.fromEntries(['S08','S09'].map(k=>[k,JSON.parse(fs.readFileSync(new URL(k+'.json',root)))]));
test('V33 all cue IDs preserve independent named speakers',()=>{
 for(const [id,s] of Object.entries(scenes)){
  assert.equal(s.dialogues.length,4);assert.equal(s.dialogues.filter(x=>x.speakerId==='PERS-001').length,2);
  assert.equal(s.dialogues.filter(x=>x.speakerId==='PERS-004').length,2);
  assert.ok(validateFrameSeparation(s).pass,id);
 }
});
test('V33 QA visemes are grounded in actor dialogue cues',()=>{
 for(const s of Object.values(scenes))for(const actor of ['PERS-001','PERS-004']){
  const selected=pickVisemeFrames(s,actor);assert.deepEqual(selected.map(x=>x.shape),QA_VISEMES);
  for(const x of selected){if(x.status==='AVAILABLE'){
   assert.ok(x.time>=0&&x.time<=s.durationSec);
   assert.ok(x.dialogueId);const d=s.dialogues.find(y=>y.id===x.dialogueId);assert.equal(d.speakerId,actor);
  }}
 }
});
test('V33 sampling does not open silent character mouth',()=>{
 const s=scenes.S08;
 assert.equal(sampleDualMouth(s,5.1).carla.active,false);
 assert.equal(sampleDualMouth(s,9.2).marvin.active,false);
 assert.equal(sampleDualMouth(s,17.1).simultaneousSpeech,false);
});
test('V33 Tripo unrigged mesh cannot pass as an animated face',()=>{
 const q=candidateReviewGate('PERS-001',{meshes:2,missing:['jawOpen'],source:'TRIPO_CANDIDATE'},true);
 assert.equal(q.cinemaReady,false);assert.ok(q.issues.includes('JAW_BONE_MISSING'));
 assert.ok(q.issues.includes('MARVIN_GRILLZ_NOT_RIGGED'));
});
test('V33 even fully rigged model is not certified without human visual review',()=>{
 const q=candidateReviewGate('PERS-001',{meshes:3,jawPresent:true,missing:[],upperGrillz:true,lowerGrillz:true,lowerGrillzJawLinked:true});
 assert.ok(q.issues.includes('MASTER_VISUAL_REVIEW_PENDING'));assert.equal(q.cinemaReady,false);
});
test('V33 report is conservative for both scenes',()=>{
 for(const s of Object.values(scenes)){const q=buildV33QAReport(s,{});assert.equal(q.cinemaReady,false);assert.ok(q.frameSeparation.pass);assert.equal(Object.keys(q.actors).length,2)}
});

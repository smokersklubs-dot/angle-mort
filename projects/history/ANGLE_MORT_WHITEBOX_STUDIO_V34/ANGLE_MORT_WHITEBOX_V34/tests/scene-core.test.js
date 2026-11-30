import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {addProxyCues,actorMouth,actorsAt,activeDialogue,currentCamera,computeQA,validateManifest,setCue,FPS} from '../src/scene-core.js';
const read=n=>addProxyCues(JSON.parse(fs.readFileSync(new URL(`../scenes/${n}.json`,import.meta.url))));
for(const name of ['S08','S09']){
 test(name+' shot manifest and duration',()=>{const sc=read(name);assert.deepEqual(validateManifest(sc),[]);assert.equal(sc.fps,FPS);assert.equal(sc.dialogues.length,4);assert.equal(sc.durationSec,name==='S08'?19.042:17)});
 test(name+' speaker isolation',()=>{const s=read(name);for(let f=0;f<Math.ceil(s.durationSec*FPS);f++){const t=f/FPS,active=activeDialogue(s,t);const m=actorsAt(s,t);if(!active){assert.equal(m['PERS-001'].openness,0);assert.equal(m['PERS-004'].openness,0);}else{let other=active.speakerId==='PERS-001'?'PERS-004':'PERS-001';assert.equal(m[other].openness,0)}}});
 test(name+' open on speech (interior) and closed in silence',()=>{const s=read(name);for(const d of s.dialogues){const a=[];for(let f=Math.ceil((d.startSec+.1)*FPS);f<Math.floor((d.endSec-.1)*FPS);f++)a.push(actorMouth(s,d.speakerId,f/FPS).openness);assert.ok(a.some(x=>x>.2),d.id)};assert.equal(actorMouth(s,'PERS-001',0).openness,0)});
 test(name+' geometry grillz rule and review not final PASS',()=>{const r=computeQA(read(name));assert.equal(r.checks.grillzUpperLowerGeometryPresent,true);assert.equal(r.status,'REVIEW');assert.equal(r.errors.length,0)});
 test(name+' cue editable frame precision',()=>{const s=read(name),d=s.dialogues[0],v=d.cues[0];const changed=setCue(s,d.id,v.id,'weight',.33);assert.equal(changed.dialogues[0].cues[0].weight,.33);assert.notEqual(s.dialogues[0].cues[0].weight,.33)});
}
test('S08 camera is wide, S09 camera uses dialogue cuts',()=>{const a=read('S08'),b=read('S09');assert.equal(currentCamera(a,4).position[2],7.8);assert.ok(currentCamera(b,2).position[2]<5);assert.ok(currentCamera(b,6).position[0]<0)});

import test from 'node:test';
import assert from 'node:assert/strict';
import {findChannel,poseFromMouth,normKey,matchesGoldGroup,inspectRigObject,applyFacePose,rigQAStatus} from '../src/rig-core.js';
for(const [alias,expected] of [['jawOpen','jawOpen'],['viseme_aa','jawOpen'],['mouthSmileLeft','mouthSmile'],['viseme_PP','mouthClose'],['mouthFunnel','mouthFunnel'],['mouthPucker','mouthPucker'],['mouthStretchRight','mouthStretch'],['viseme_O','mouthFunnel']]){
 test('Morph alias '+alias,()=>assert.equal(findChannel(alias),expected));
}
test('Quiet people never articulate',()=>{assert.ok(Object.values(poseFromMouth({active:false,shape:'A',openness:1})).every(v=>v===0));assert.ok(Object.values(poseFromMouth({active:true,shape:'REST',openness:0.3})).every(v=>v===0));});
test('Each vowel has distinct phoneme geometry',()=>{
 const o=poseFromMouth({active:true,shape:'O',openness:.7});assert.ok(o.mouthFunnel>.5);assert.ok(o.jawOpen>.2);
 const e=poseFromMouth({active:true,shape:'E',openness:.7});assert.ok(e.mouthStretch>.5);
 const m=poseFromMouth({active:true,shape:'M',openness:.25});assert.ok(m.mouthClose>.2);assert.equal(m.jawOpen,0);
});
test('Gold grillz are two separate groups',()=>{assert.ok(matchesGoldGroup('grillz_upper','upper'));assert.ok(matchesGoldGroup('LowerGoldTeeth','lower'));assert.equal(matchesGoldGroup('grillz_upper','lower'),false)});
test('Rig scan detects Marvin dual grillz and jaw + all six shapes',()=>{
 const facial={isMesh:true,name:'FaceMouthMorph',morphTargetDictionary:Object.fromEntries(['jawOpen','mouthFunnel','mouthPucker','mouthSmile','mouthClose','mouthStretch'].map((v,i)=>[v,i]))};
 const jaw={name:'Jaw'};const lower={name:'grillz_lower',parent:jaw};
 const obj={traverse(fn){for(const x of [facial,jaw,{name:'Head'},{name:'grillz_upper'},lower])fn(x)}};
 const q=inspectRigObject(obj,'PERS-001');assert.equal(q.completeTechnicalRig,true);assert.equal(q.upperGrillz,true);assert.equal(q.lowerGrillz,true);assert.equal(q.lowerGrillzJawLinked,true);assert.deepEqual(q.missing,[]);
 assert.equal(rigQAStatus({...q,isMaster:false},'PERS-001').status,'TECH_READY_NOT_MASTER');
});
test('Rig scan refuses missing mouth geometry, prevents false cinematic PASS',()=>{
 const obj={traverse(fn){fn({name:'Head'});fn({name:'Jaw'});fn({name:'grillz_upper'});}};
 const q=inspectRigObject(obj,'PERS-001');assert.ok(q.issues.includes('NO_FACIAL_MORPHS'));assert.ok(q.issues.includes('MISSING_UPPER_OR_LOWER_GRILLZ'));assert.equal(rigQAStatus(q,'PERS-001').status,'REVIEW');
});
test('Mesh facial morphs are updated to target pose and closed in silence',()=>{
 const arr=[0,0,0,0],dict={jawOpen:0,mouthFunnel:1,mouthClose:2,mouthStretch:3};
 const obj={traverse(fn){fn({isMesh:true,morphTargetDictionary:dict,morphTargetInfluences:arr})}};
 assert.equal(applyFacePose(obj,poseFromMouth({active:true,shape:'O',openness:.8})),4);
 assert.ok(arr[0]>.4 && arr[1]>.6);
 applyFacePose(obj,poseFromMouth({active:false,shape:'REST',openness:0}));assert.deepEqual(arr,[0,0,0,0]);
});
import fs from 'node:fs';
import {validateEmbeddedGLB} from '../src/rig-core.js';
for(const [person,file] of [['PERS-001','MARVIN_PROCEDURAL_FACIAL_RIG_V35.glb'],['PERS-004','CARLA_PROCEDURAL_FACIAL_RIG_V35.glb']]){
 test(person+' baked GLB has valid embedded glTF 2.0',()=>{
  const buffer=fs.readFileSync(new URL('../assets/rigs/'+file,import.meta.url));
  const data=buffer.buffer.slice(buffer.byteOffset,buffer.byteOffset+buffer.byteLength);
  const found=validateEmbeddedGLB(data);
  assert.ok(found.nodeCount>20);assert.ok(found.meshCount>20);
 });
}
test('Rejects malformed or externalized GLB',()=>assert.throws(()=>validateEmbeddedGLB(new ArrayBuffer(20)),/En-tête/));

test('Lower grillz must follow jaw, not head root',()=>{const jaw={name:'Jaw'};const face={isMesh:true,morphTargetDictionary:Object.fromEntries(['jawOpen','mouthFunnel','mouthPucker','mouthSmile','mouthClose','mouthStretch'].map((v,i)=>[v,i]))};const root={traverse(fn){for(const x of [face,jaw,{name:'grillz_upper'},{name:'grillz_lower',parent:{name:'Head'}}])fn(x)}};const result=inspectRigObject(root,'PERS-001');assert.ok(result.issues.includes('LOWER_GRILLZ_NOT_PARENTED_TO_JAW'));assert.equal(result.completeTechnicalRig,false)});

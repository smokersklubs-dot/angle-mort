import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {poseFromMouth} from '../src/rig-core.js';
import {actorMouth,activeDialogue,FPS} from '../src/scene-core.js';
const base=new URL('../',import.meta.url);
const read=(p)=>fs.readFileSync(new URL(p,base));
const gltf=(name)=>{
 const b=read('assets/rigs/'+name);assert.equal(b.toString('utf8',0,4),'glTF');
 const n=b.readUInt32LE(12);return JSON.parse(b.subarray(20,20+n).toString('utf8'));
};
const actors=[['MARVIN','MARVIN_PROCEDURAL_FACIAL_RIG_V35.glb'],['CARLA','CARLA_PROCEDURAL_FACIAL_RIG_V35.glb']];
for(const [actor,file] of actors){
 test(`${actor} V35 is purely procedural and remains explicitly non-MASTER`,()=>{
  const j=gltf(file);const extra=j.asset.extras;
  assert.match(extra.modelOrigin,/PROCEDURAL_NO_3D_GENERATOR/);
  assert.equal(extra.notCanonicalFace,true);
  assert.equal(extra.personId,actor==='MARVIN'?'PERS-001':'PERS-004');
  assert.ok(!j.skins&&!j.animations);
  assert.equal(j.meshes.find(x=>x.name==='FaceMouthMorph').primitives[0].targets.length,8);
 });
 test(`${actor} has jaw-attached lower lip and tongue`,()=>{
  const j=gltf(file),nodes=j.nodes;
  const jaw=nodes.find(x=>x.name==='Jaw');assert.ok(jaw);
  const children=(jaw.children||[]).map(n=>nodes[n].name);
  assert.ok(children.includes('LowerJawClay'));
  assert.ok(children.includes('LowerLipAttachedToJaw'));
  assert.ok(children.includes('TongueAttachedToJaw'));
 });
}
test('Marvin complete gold teeth mount Head upper and Jaw lower',()=>{
 const j=gltf(actors[0][1]),nodes=j.nodes;
 const byName=n=>nodes.findIndex(x=>x.name===n);
 assert.ok(nodes[byName('Head')].children.includes(byName('grillz_upper')));
 assert.ok(nodes[byName('Jaw')].children.includes(byName('grillz_lower')));
 assert.ok(!nodes[byName('Jaw')].children.includes(byName('grillz_upper')));
});
test('Carla has no Marvin gold teeth',()=>{
 const j=gltf(actors[1][1]);assert.ok(!j.nodes.some(n=>/grillz_/i.test(n.name)));
});
test('M/F mouth poses use lipPress and non-speakers are entirely neutral',()=>{
 assert.ok(poseFromMouth({active:true,shape:'M',openness:.6}).mouthPress>.35);
 assert.ok(poseFromMouth({active:true,shape:'F',openness:.8}).mouthPress>0);
 assert.ok(Object.values(poseFromMouth({active:false,shape:'O',openness:.9})).every(v=>v===0));
});
for(const name of ['S08','S09'])test(`${name}: no cross-talk in all 24 fps frames`,()=>{
 const s=JSON.parse(read(`scenes/${name}.json`).toString('utf8'));
 for(let frame=0;frame<Math.ceil(s.durationSec*FPS);frame++){
  const t=frame/FPS,d=activeDialogue(s,t),a=actorMouth(s,'PERS-001',t),b=actorMouth(s,'PERS-004',t);
  assert.ok(!(a.openness>.01&&b.openness>.01),`${name} both mouths open at ${frame}`);
  if(d){assert.equal(d.speakerId==='PERS-001'?b.openness:a.openness,0)}
 }
});
test('V35 asset manifest excludes external generated assets',()=>{
 const j=JSON.parse(read('assets/rigs/manifest_v35.json').toString('utf8'));
 assert.equal(j.external3dProviderUsed,false);
 assert.equal(j.externalGeneratorOutputsExcluded,true);
 assert.equal(j.approvedFaceMasters3D,false);
});

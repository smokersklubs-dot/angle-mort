import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {actorMouth} from '../src/scene-core.js';
const root=new URL('..',import.meta.url);
function glb(name){
 const bytes=fs.readFileSync(new URL(`assets/rigs/${name}_PHOTO_PROXY_FACIAL_RIG_V36.glb`,root));
 assert.equal(bytes.subarray(0,4).toString(),'glTF');
 assert.equal(bytes.readUInt32LE(8),bytes.length);
 const len=bytes.readUInt32LE(12);const doc=JSON.parse(bytes.subarray(20,20+len).toString());return doc;
}
test('Marvin V36 contains approved photograph as embedded glTF image',()=>{
 const g=glb('MARVIN');assert.equal(g.asset.extras.personId,'PERS-001');
 assert.equal(g.asset.extras.masterProjectionV36.notFull3D,true);
 assert.ok(g.images.some(i=>i.name==='MARVIN_MASTER_APPROVED_CROP'&&Number.isInteger(i.bufferView)));
 assert.ok(g.meshes.some(m=>m.name.includes('MASTER_FACE')));
});
test('Carla V36 has independent photographic mesh and no grillz',()=>{
 const g=glb('CARLA');assert.equal(g.asset.extras.personId,'PERS-004');
 assert.ok(g.meshes.some(m=>m.name.includes('MASTER_FACE')));
 assert.equal(g.nodes.some(n=>n.name==='grillz_upper'),false);
});
test('V36 facial morph targets have eight independently addressable channels',()=>{
 for(const n of ['MARVIN','CARLA']){
  const g=glb(n);const m=g.meshes.find(m=>m.name.includes('MASTER_FACE'));
  assert.equal(m.primitives[0].targets.length,8);
  assert.deepEqual(new Set(m.extras.targetNames),new Set(['jawOpen','mouthFunnel','mouthPucker','mouthSmile','mouthClose','mouthStretch','mouthPress','mouthFrown']));
 }
});
test('Marvin upper grillz stay under Head and lower grillz under Jaw',()=>{
 const g=glb('MARVIN');const i=name=>g.nodes.findIndex(n=>n.name===name);
 assert.ok(g.nodes[i('Head')].children.includes(i('grillz_upper')));
 assert.ok(g.nodes[i('Jaw')].children.includes(i('grillz_lower')));
});
test('V36 artifacts are not 360-degree master faces',()=>{
 for(const n of ['MARVIN','CARLA']){
  const g=glb(n);
  assert.equal(g.asset.extras.masterProjectionV36.notApprovedForFinalFilm,true);
  assert.equal(g.asset.extras.masterProjectionV36.singleView,true);
  assert.equal(g.asset.generator.includes('Tripo'),false);
 }
});
test('S08/09 speakers are exclusive: Carla does not activate Marvin mouth',()=>{
 for(const s of ['S08','S09']){
  const scene=JSON.parse(fs.readFileSync(new URL(`scenes/${s}.json`,root)));
  for(let i=0;i<Math.ceil(scene.durationSec*24);i++){
    const t=i/24;
    const a=actorMouth(scene,'PERS-001',t);
    const b=actorMouth(scene,'PERS-004',t);
    assert.ok(!(a.active&&b.active),`${s} overlap at ${t}`);
  }
 }
});

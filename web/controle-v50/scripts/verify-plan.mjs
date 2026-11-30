import fs from 'node:fs';
import assert from 'node:assert/strict';
import * as THREE from '../dist/vendor/build/three.module.js';
import {createMouthRig} from '../dist/mouth-rig.js';
import {DEFAULT_CAMERAS,ACTORS,cameraData,axisChecks} from '../dist/plan-geometry.js';
const plan=JSON.parse(fs.readFileSync(new URL('../dist/assets/proposed_shots.json',import.meta.url)));
const env=JSON.parse(fs.readFileSync(new URL('../dist/assets/marvin_jaw_envelope.json',import.meta.url)));
assert.equal(plan.shots.length,8);assert.equal(plan.shots[0].start,98);assert.equal(plan.shots.at(-1).end,150);
for(let i=1;i<plan.shots.length;i++)assert.equal(plan.shots[i-1].end,plan.shots[i].start);
for(const shot of plan.shots.slice(1))for(const v of plan.dialogue_windows)assert.ok(!(shot.start>v.start&&shot.start<v.end),`${shot.id} coupe ${v.id}`);
assert.equal(env.samples.length,1248);
const rig=createMouthRig();let offVoice=0,articulated=0;
for(const s of env.samples){const active=plan.dialogue_windows.some(v=>v.acteur==='Marvin'&&s.absolute_time>=v.start&&s.absolute_time<v.end);rig.setPose(active?s.jaw*.55:0,{pucker:0,close:0});const r=rig.inspect();assert.deepEqual(r.issues,[]);assert.equal(r.upperParent,'Head');assert.equal(r.lowerParent,'Jaw');if(!active){offVoice++;assert.equal(r.jawOpen,0);assert.equal(r.teethVisible,false)}else if(r.jawOpen>0)articulated++;}
const lower=rig.group.getObjectByName('LowerCap4'), upper=rig.group.getObjectByName('UpperCap4');
rig.setPose(0,{pucker:0,close:0});const lowerRest=new THREE.Vector3();lower.getWorldPosition(lowerRest);const upperRest=new THREE.Vector3();upper.getWorldPosition(upperRest);
rig.setPose(.7,{pucker:0,close:0});const lowerOpen=new THREE.Vector3();lower.getWorldPosition(lowerOpen);const upperOpen=new THREE.Vector3();upper.getWorldPosition(upperOpen);assert.ok(lowerRest.distanceTo(lowerOpen)>.001,'Lower grill must move with jaw');assert.ok(upperRest.distanceTo(upperOpen)<1e-9,'Upper grill must remain on skull');
rig.setPose(1,{close:1,pucker:1});assert.equal(rig.inspect().teethVisible,false);
assert.ok(axisChecks(DEFAULT_CAMERAS).pass);
for(const id of Object.keys(DEFAULT_CAMERAS))for(const yaw of [-30,0,30]){const s=structuredClone(DEFAULT_CAMERAS);s[id].yaw=yaw;assert.ok(axisChecks(s).pass,`${id} crossed axis at ${yaw}`)}
const c=cameraData('wide');const cam=new THREE.PerspectiveCamera(36,16/9,.1,100);cam.position.set(...c.position);cam.lookAt(...c.target);cam.setFocalLength(c.focal);cam.updateMatrixWorld();
const mp=new THREE.Vector3(...ACTORS.marvin.position).add(new THREE.Vector3(0,1.5,0)).project(cam);const cp=new THREE.Vector3(...ACTORS.carla.position).add(new THREE.Vector3(0,1.5,0)).project(cam);assert.ok(mp.x<0&&cp.x>0,'Screen side continuity');
const formatFraming={};
for(const [format,aspect] of [['16:9',16/9],['9:16',9/16]]){formatFraming[format]={};for(const id of Object.keys(DEFAULT_CAMERAS)){const d=cameraData(id);const testCamera=new THREE.PerspectiveCamera(36,aspect,.1,100);testCamera.position.set(...d.position);testCamera.lookAt(...d.target);testCamera.setFocalLength(d.focal);testCamera.updateMatrixWorld();const actors=id==='wide'?['marvin','carla']:[id];for(const actor of actors){const p=new THREE.Vector3(...ACTORS[actor].position).add(new THREE.Vector3(0,1.61,0)).project(testCamera);assert.ok(Math.abs(p.x)<.95&&Math.abs(p.y)<.95,`${format} ${id} misses ${actor} head center`);formatFraming[format][id+'_'+actor]={x:p.x,y:p.y};}}}
const result={pass:true,shots:8,seconds:52,frameSamples:1248,offVoiceClosedFrames:offVoice,articulatedFrames:articulated,cutsInsideDialogue:0,upperAttachedToHead:true,lowerAttachedToJaw:true,lowerFollowsJaw:true,upperRemainsOnHead:true,closedPoseHidesGrillz:true,axisSameSideAtSliderLimits:true,screenPositions:{marvin:mp.x,carla:cp.x},defaultHeadCentersWithinBothFormats:formatFraming,limits:'Technical rig and geography checks only; no certification of source-film lip sync.'};
fs.writeFileSync(new URL('../dist/assets/verification_3d.json',import.meta.url),JSON.stringify(result,null,2));console.log(JSON.stringify(result));

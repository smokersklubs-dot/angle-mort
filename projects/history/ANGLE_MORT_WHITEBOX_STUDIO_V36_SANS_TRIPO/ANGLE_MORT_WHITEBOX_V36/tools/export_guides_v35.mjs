#!/usr/bin/env node
// Derive deterministic frame-by-frame guides from user-approved S08/S09 manifests.
// This is previs metadata, NOT generated video and NOT phoneme-forced alignment.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {addProxyCues,computeQA,actorMouth,currentCamera,activeDialogue,FPS} from '../src/scene-core.js';
import {poseFromMouth} from '../src/rig-core.js';
const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const out=path.join(ROOT,'guides');fs.mkdirSync(out,{recursive:true});
const ids=['PERS-001','PERS-004'];
const cases=[];
for(const shot of ['S08','S09']){
 const sc=addProxyCues(JSON.parse(fs.readFileSync(path.join(ROOT,'scenes',shot+'.json'),'utf8')));
 const count=Math.ceil(sc.durationSec*FPS);
 const frames=[];
 for(let n=0;n<count;n++){
  const t=n/FPS;const active=activeDialogue(sc,t);
  const cam=currentCamera(sc,t,'MASTER');const qaCam=currentCamera(sc,t,'DIALOGUE_QA');
  const mouths=Object.fromEntries(ids.map(id=>{const m=actorMouth(sc,id,t);return [id,{...m,morphWeights:poseFromMouth(m)}]}));
  frames.push({frame:n,t:Number(t.toFixed(5)),speakerId:active?.speakerId||null,camera:{position:cam.position,target:cam.target,fov:cam.fov},speakerQAView:{position:qaCam.position,target:qaCam.target,fov:qaCam.fov},mouths});
 }
 const qa=computeQA(sc);
 const guide={guideVersion:'V35-PROCEDURAL-LOCAL-FRENCH-IPA-TEXT-ESTIMATE',status:'PREALIGNED_IPA_TEXT_NOT_FORCED_AUDIO',
  source:{shotId:sc.shotId,timecode:sc.canonTimecode,bible:'V22',canon:'V26',audioValidated:true},
  fps:FPS,frames:count,durationSec:sc.durationSec,location:sc.setId,
  actors:sc.characterMasters.map(c=>({id:c.id,name:c.name,masterElementId:c.masterElementId,meshMasterAvailable:false,rigSource:'PROCEDURAL_LOCAL_NOT_EXTERNAL',jawAndLipRigTested:true,technicalRigFile:c.id==='PERS-001'?'MARVIN_PROCEDURAL_FACIAL_RIG_V35.glb':'CARLA_PROCEDURAL_FACIAL_RIG_V35.glb',mandatoryUpperAndLowerGoldGrillz:!!c.fullUpperLowerGoldGrillz})),
  masterCameraRule:sc.cameraMasterRule,
  dialogue:sc.dialogues.map(d=>({id:d.id,speakerId:d.speakerId,text:d.text,startSec:d.startSec,endSec:d.endSec,audioApproved:d.audioApproved,visemeApproval:d.visemeStatus,phonemeCues:d.cues,words:d.wordAlignment||[]})),
  originalVideo:sc.originalVideoReferenceUrl||null,
  approvedAudio:sc.approvedAudioMixUrl,
  alignmentMethod:sc.phonemeAlignment,alignmentVerified:false,qa,rigVersion:'V35',rigGeneratedLocally:true,rigAssetIsFaceMaster:false,frameData:frames,
  restrictions:['eSpeak French IPA and proportional timing is not acoustic forced alignment','Do not substitute other faces for MASTER images','Procedural face rig is not a photographic likeness and does not replace the approved character master','Camera guide alone does not guarantee Higgsfield lip-sync','Carla must visibly articulate her own voice','Marvin must retain full gold upper and lower grillz']};
 fs.writeFileSync(path.join(out,`ANGLE_MORT_EP01_${shot}_WHITEBOX_GUIDE_V35.json`),JSON.stringify(guide,null,2)+'\n');
 cases.push({shot,frames:count,durationSec:sc.durationSec,qa:qa.status,speakers:sc.dialogues.length});
}
fs.writeFileSync(path.join(out,'RESUME_GUIDES_V35.json'),JSON.stringify(cases,null,2)+'\n');
console.log(cases);

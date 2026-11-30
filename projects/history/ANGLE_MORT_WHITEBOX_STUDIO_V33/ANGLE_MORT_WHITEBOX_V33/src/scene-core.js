// Deterministic timing and QA logic — browser and Node share exactly this code.
export const FPS = 24;
export const SPEAKERS = ['PERS-001','PERS-004'];
export const COLORS = {'PERS-001':'#DCAA55','PERS-004':'#A88BC6'};
export const MOUTH_SHAPES = ['A','E','O','U','M','F','S','REST'];
const PATTERN = ['A','E','O','M','A','S','U','F','E','A'];
export const clamp = (x,a,b)=>Math.min(b,Math.max(a,x));
export const roundFrame = (s,fps=FPS)=>Math.round(s*fps)/fps;
export const fmt = s=>`${String(Math.floor(s/60)).padStart(2,'0')}:${String(Math.floor(s%60)).padStart(2,'0')}:${String(Math.floor((s%1)*FPS)).padStart(2,'0')}`;

export function validateManifest(scene){
 const problems=[];
 if(!scene||typeof scene!=='object')return ['Scene is not an object'];
 if(!scene.shotId?.startsWith('EP01-P01-S0')) problems.push('Invalid shot ID');
 if(!Number.isFinite(scene.durationSec)||scene.durationSec<=0)problems.push('Invalid duration');
 if(scene.fps!==24)problems.push('FPS must be 24');
 if(!Array.isArray(scene.dialogues)||scene.dialogues.length!==4)problems.push('Exactly four dialogue turns expected');
 let last=-1;
 for(const d of (scene.dialogues||[])){
   if(!SPEAKERS.includes(d.speakerId))problems.push('Unknown speaker: '+d.id);
   if(!Number.isFinite(d.startSec)||!Number.isFinite(d.endSec)||d.endSec<=d.startSec||d.startSec<0||d.endSec>scene.durationSec)problems.push('Invalid time bounds: '+d.id);
   if(d.startSec<last-1e-6)problems.push('Dialogue overlaps earlier turn: '+d.id);
   last=d.endSec;
   if(Array.isArray(d.cues)&&d.cues.length){
    let prior=d.startSec-1/FPS;
    for(const cue of d.cues){
     if(!Number.isFinite(cue.startSec)||!Number.isFinite(cue.endSec)||cue.endSec<=cue.startSec||cue.startSec<roundFrame(d.startSec)-1e-4||cue.endSec>roundFrame(d.endSec)+1e-4)problems.push('Invalid phoneme bounds: '+cue.id);
     if(cue.startSec<prior-1e-5)problems.push('Phoneme overlap: '+cue.id);
     if(!MOUTH_SHAPES.includes(cue.shape)||!Number.isFinite(cue.weight)||cue.weight<0||cue.weight>1)problems.push('Invalid phoneme shape/weight: '+cue.id);
     prior=cue.endSec;
    }
   }
 }
 if(scene.characterMasters?.length!==2) problems.push('Missing one of the two character masters');
 const marvin=scene.characterMasters?.find(x=>x.id==='PERS-001');
 if(!marvin?.fullUpperLowerGoldGrillz)problems.push('Upper/lower grillz rule missing');
 return problems;
}

// Proxy cues are NOT true French phoneme alignment. Each speech event is made
// visible and adjustable at frame resolution. Do not mark them approved by default.
export function buildProxyCues(d, fps=FPS){
 const dur=d.endSec-d.startSec;
 const count=Math.max(5,Math.ceil(dur/0.185));
 const cueDur=dur/count;
 const cues=[];
 let salt=Array.from(d.text).reduce((n,c)=>n+c.charCodeAt(0),0)%PATTERN.length;
 for(let i=0;i<count;i++){
   const start=roundFrame(d.startSec+cueDur*i,fps);
   const end=(i===count-1)?roundFrame(d.endSec,fps):roundFrame(d.startSec+cueDur*(i+1),fps);
   if(end<=start)continue;
   const shape=PATTERN[(i+salt)%PATTERN.length];
   cues.push({id:`${d.id}-V${String(i+1).padStart(2,'0')}`,startSec:start,endSec:end,shape,weight:shape==='M'?0.12:(shape==='E'?0.60:shape==='O'||shape==='U'?0.78:0.91),source:'PROXY_REQUIRES_ALIGNMENT'});
 }
 return cues;
}
export function addProxyCues(scene){
 const result=structuredClone(scene);
 result.dialogues=result.dialogues.map(d=>({...d,cues:d.cues?.length?d.cues:buildProxyCues(d),visemeStatus:d.cues?.length?(d.visemeStatus||'REVIEW'):'PROXY_MANUAL_QA_REQUIRED',qa:d.qa||'NOT_RUN'}));
 return result;
}
export function activeDialogue(scene,t){return scene.dialogues.find(d=>t>=d.startSec && t<d.endSec)||null}
export function actorMouth(scene,speaker,t){
 const d=activeDialogue(scene,t);
 if(!d||d.speakerId!==speaker) return {speaker,active:false,shape:'REST',openness:0,dialogueId:null,cueId:null};
 const cues=d.cues||[];
 const cue=cues.find(c=>t>=c.startSec && t<c.endSec);
 // Important for S08: silence between phrases is a closed mouth, not the
 // following phoneme smeared over the gap.
 if(!cue)return {speaker,active:true,shape:'REST',openness:0,dialogueId:d.id,cueId:null};
 // Sub-frame midpoint sampling: one-frame visemes must be visible on that frame.
 const local=clamp((t-cue.startSec+0.5/FPS)/(cue.endSec-cue.startSec),0,1);
 const window=Math.min(1,Math.max(0.2,Math.sin(Math.PI*local)*1.18));
 const attack=Math.min(1,(t-d.startSec)/.065);
 const release=Math.min(1,(d.endSec-t)/.065);
 const amount=(cue.shape==='REST'?0:cue.weight*window*clamp(attack,0,1)*clamp(release,0,1));
 return {speaker,active:true,shape:cue.shape,openness:clamp(amount,0,1),dialogueId:d.id,cueId:cue.id};
}
export function actorsAt(scene,t){
 return Object.fromEntries(SPEAKERS.map(id=>[id,actorMouth(scene,id,t)]));
}
export function currentCamera(scene,t,requested='MASTER'){
 const s=scene.camera||{};
 const wide={position:s.master||[0,2.15,7.8],target:s.target||[0,1.58,0],fov:s.fov||39};
 const x1=scene.blocking?.['PERS-001']?.x||1.2,x2=scene.blocking?.['PERS-004']?.x||-1.2;
 const close=(x,side=0)=>({position:[x+side,1.95,4.05],target:[x,1.56,0],fov:29});
 if(requested==='DIALOGUE_QA'){
   const d=activeDialogue(scene,t) || [...scene.dialogues].reverse().find(x=>x.startSec<=t) || scene.dialogues[0];
   return d?.speakerId==='PERS-004'?close(x2,.30):close(x1,-.30);
  }
 if(requested==='MARVIN_FACE_QA')return close(x1,-0.25);
 if(requested==='CARLA_FACE_QA')return close(x2,0.25);
 if(requested==='OVERHEAD')return {position:[0,10.5,0.2],target:[0,0,0],fov:42};
 if(requested==='MASTER' && scene.masterShotType==='shot_reverse_shot'){
   const d=activeDialogue(scene,t) || [...scene.dialogues].reverse().find(x=>x.startSec<=t) || scene.dialogues[0];
   if(d) return d.speakerId==='PERS-001'?close(x1,-0.45):close(x2,0.45);
 }
 return wide;
}
export function setCue(scene,dialogueId,cueId,field,value){
 const next=structuredClone(scene);
 const d=next.dialogues.find(x=>x.id===dialogueId);
 if(!d)throw new Error('Dialogue not found');
 const cue=d.cues?.find(x=>x.id===cueId);
 if(!cue)throw new Error('Cue not found');
 if(field==='shape'){
   if(!MOUTH_SHAPES.includes(value))throw new Error('Unknown viseme');
 }else if(field==='weight'){
   value=clamp(Number(value),0,1);
 }else if(['startSec','endSec'].includes(field)){
   value=clamp(roundFrame(Number(value)),d.startSec,d.endSec);
 }else throw new Error('Unsupported cue field');
 cue[field]=value;
 if(cue.endSec<=cue.startSec)throw new Error('Cue must have positive duration');
 d.visemeStatus='MANUAL_EDIT_IN_PROGRESS'; d.qa='REVIEW';
 return next;
}
export function computeQA(scene){
 const errors=validateManifest(scene);const cautions=[];let talkFrameCount=0,restViolations=0,crossTalk=0,stillFrames=0;
 const n=Math.ceil(scene.durationSec*scene.fps);
 for(let f=0;f<n;f++){
   const t=f/scene.fps,a=actorsAt(scene,t);const d=activeDialogue(scene,t);
   if(!d){if(SPEAKERS.some(id=>a[id].openness>0.02))restViolations++;continue;}
   talkFrameCount++;
   const other=SPEAKERS.find(id=>id!==d.speakerId);
   if(a[other].openness>0.02)crossTalk++;
   if(a[d.speakerId].openness<0.04)stillFrames++;
 }
 if(crossTalk)errors.push(`Wrong speaker moved on ${crossTalk} frames`);
 if(restViolations)errors.push(`Mouth active during silence: ${restViolations} frames`);
 if(stillFrames>talkFrameCount*.35)errors.push(`Speaking mouth insufficiently animated on ${stillFrames} frames`);
 if(scene.dialogues.some(x=>x.visemeStatus!=='APPROVED_MANUAL_ALIGNMENT'))cautions.push('Viseme timing is a proxy, not approved French phoneme alignment');
 if(scene.dialogues.some(x=>x.qa!=='PASS'))cautions.push('Manual identity, mouth and grillz QA not approved for all dialogue turns');
 cautions.push('Automated geometry QA does not prove facial fidelity of a generated video');
 return {shotId:scene.shotId,fps:scene.fps,frames:n,duration:scene.durationSec,errors,cautions,checks:{speechOnlyOwnMouth:crossTalk===0,mouthClosedDuringSilence:restViolations===0,mouthMovesWhenSpeaking:stillFrames<=talkFrameCount*.35,grillzUpperLowerGeometryPresent:Boolean(scene.characterMasters.find(x=>x.id==='PERS-001')?.fullUpperLowerGoldGrillz)},status:errors.length?'FAIL':cautions.length?'REVIEW':'PASS',examinedAt:new Date().toISOString()};
}

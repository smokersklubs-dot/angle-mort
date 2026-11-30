// ANGLE MORT V33: deterministic viseme/contact-sheet planning and independent
// visual review gates. Does not infer true face identity from topology alone.
import {FPS, actorMouth} from './scene-core.js';
export const QA_VISEMES=['A','E','O','U','M','F','S'];
export const CANONICAL_ACTORS={
 'PERS-001':{name:'MARVIN « LE M »',elementId:'eb326baa-0c1d-48ea-9cea-56237c2fa82d',source:'approved MASTER GIF « Le Ti Marché »'},
 'PERS-004':{name:'CARLA',elementId:'d804b586-db15-4767-b2a0-22c0bb7a97c8',source:'approved MASTER portrait V22 / V26'}
};
export const toFrame=s=>Math.round(s*FPS);
export function pickVisemeFrames(scene,actorId){
 if(!scene||!CANONICAL_ACTORS[actorId])throw new Error('Identité ou scène non canonique');
 const result=[];
 for(const shape of QA_VISEMES){
  const eligible=scene.dialogues.filter(d=>d.speakerId===actorId).flatMap(d=>(d.cues||[]).filter(c=>c.shape===shape).map(c=>({d,c}))).sort((a,b)=>(b.c.weight||0)-(a.c.weight||0));
  const v=eligible[0];
  if(!v){result.push({shape,status:'NO_MATCHING_VISEME',time:null,frame:null,dialogueId:null});continue}
  const time=Math.min(scene.durationSec,Math.max(0,(v.c.startSec+v.c.endSec)/2));
  result.push({shape,status:'AVAILABLE',time:+time.toFixed(3),frame:toFrame(time),dialogueId:v.d.id});
 }
 return result;
}
export function sampleDualMouth(scene,t){
 const m=actorMouth(scene,'PERS-001',t),c=actorMouth(scene,'PERS-004',t);
 return {time:t,marvin:{active:m.active,shape:m.shape,openness:m.openness},carla:{active:c.active,shape:c.shape,openness:c.openness},simultaneousSpeech:Boolean(m.active&&c.active)};
}
export function validateFrameSeparation(scene){
 const violations=[];
 for(let k=0;k<=Math.ceil(scene.durationSec*FPS);k++){
  const d=sampleDualMouth(scene,k/FPS);if(d.simultaneousSpeech)violations.push({frame:k,time:+(k/FPS).toFixed(3)});
 }
 return {fps:FPS,frameCount:Math.ceil(scene.durationSec*FPS),pass:violations.length===0,violations};
}
export function candidateReviewGate(actorId,rigInfo,visualReview=false){
 if(!CANONICAL_ACTORS[actorId])throw new Error('Personnage inconnu');
 const issues=[];
 if(!rigInfo||rigInfo.meshes<1)issues.push('CANDIDATE_MESH_MISSING');
 if(!rigInfo?.jawPresent)issues.push('JAW_BONE_MISSING');
 if(rigInfo?.missing?.length)issues.push('FACE_MORPHS_MISSING');
 if(actorId==='PERS-001'&&(!rigInfo?.upperGrillz||!rigInfo?.lowerGrillz||!rigInfo?.lowerGrillzJawLinked))issues.push('MARVIN_GRILLZ_NOT_RIGGED');
 if(!visualReview)issues.push('MASTER_VISUAL_REVIEW_PENDING');
 // Even an accepted visual match is not a final face-acting certification.
 return {actorId,technicalRigReady:issues.filter(x=>x!=='MASTER_VISUAL_REVIEW_PENDING').length===0,visualReviewRecorded:Boolean(visualReview),cinemaReady:false,issues,source:rigInfo?.source||null};
}
export function buildV33QAReport(scene,rigs,reviewed={}){
 const sep=validateFrameSeparation(scene);
 return {version:'33',shotId:scene.shotId,fps:FPS,masterCanonical:CANONICAL_ACTORS,
  timecode:scene.canonTimecode,frameSeparation:sep,
  actors:Object.fromEntries(Object.keys(CANONICAL_ACTORS).map(k=>[k,{...candidateReviewGate(k,rigs?.[k],reviewed?.[k]),visemes:pickVisemeFrames(scene,k)}])),
  validation:'TECHNICAL_PREVIS_ONLY',cinemaReady:false,
  caution:'An image-derived mesh is NOT a verified face master. Audio-to-viseme mapping and generated-video lip synchronization need per-shot human review.'};
}

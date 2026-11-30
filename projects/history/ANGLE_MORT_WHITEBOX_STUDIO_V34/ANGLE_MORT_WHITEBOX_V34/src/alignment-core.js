import {MOUTH_SHAPES,FPS,roundFrame,validateManifest} from './scene-core.js';

// Exact-user-correction import only; never classify an imported alignment as
// approved audio alignment until a human has checked each image against sound.
export function validateAlignmentPayload(payload, scene){
 if(!payload||typeof payload!=='object'||Array.isArray(payload))throw new Error('Alignement JSON invalide');
 if(payload.schemaVersion!=='whitebox-alignment-v1')throw new Error('Version attendue : whitebox-alignment-v1');
 if(payload.shotId!==scene.shotId)throw new Error('Mauvaise scène '+payload.shotId);
 if(payload.fps!==FPS)throw new Error('Alignement attendu à 24 images/seconde');
 if(!Array.isArray(payload.dialogues)||payload.dialogues.length!==scene.dialogues.length)throw new Error('Les 4 interventions sont nécessaires');
 const seen=new Set();
 for(const item of payload.dialogues){
  if(!item||typeof item.id!=='string'||seen.has(item.id))throw new Error('Réplique dupliquée ou absente');
  seen.add(item.id);
  const original=scene.dialogues.find(x=>x.id===item.id);
  if(!original||original.speakerId!==item.speakerId)throw new Error('Identité du locuteur différente: '+item.id);
  if(!Array.isArray(item.cues)||!item.cues.length||item.cues.length>360)throw new Error('Cues invalides '+item.id);
  let prev=original.startSec-1/FPS;
  for(const cue of item.cues){
   if(!cue||!MOUTH_SHAPES.includes(cue.shape)||!Number.isFinite(cue.weight)||cue.weight<0||cue.weight>1)throw new Error('Visème invalide '+item.id);
   if(!Number.isFinite(cue.startSec)||!Number.isFinite(cue.endSec)||cue.endSec<=cue.startSec)throw new Error('Visème sans durée '+item.id);
   if(cue.startSec<roundFrame(original.startSec)-1e-3||cue.endSec>roundFrame(original.endSec)+1e-3)throw new Error('Visème hors réplique '+item.id);
   if(cue.startSec<prev-1e-3)throw new Error('Visèmes chevauchants '+item.id);
   if(Math.abs(roundFrame(cue.startSec)-cue.startSec)>1e-3||Math.abs(roundFrame(cue.endSec)-cue.endSec)>1e-3)throw new Error('Visème non aligné sur 24 fps');
   prev=cue.endSec;
  }
 }
 return true;
}
export function importSpeakerAlignment(scene,payload){
 validateAlignmentPayload(payload,scene);
 const output=structuredClone(scene);
 for(const d of output.dialogues){
  const item=payload.dialogues.find(x=>x.id===d.id);
  d.cues=item.cues.map((cue,i)=>({
   id:`${d.id}-I${String(i+1).padStart(3,'0')}`,startSec:roundFrame(cue.startSec),endSec:roundFrame(cue.endSec),
   shape:cue.shape,weight:cue.weight,phoneme:typeof cue.phoneme==='string'?cue.phoneme.slice(0,24):'',
   word:typeof cue.word==='string'?cue.word.slice(0,80):'',source:'IMPORTED_ALIGNMENT_REQUIRES_MANUAL_QA'
  }));
  d.visemeStatus='IMPORTED_ALIGNMENT_REQUIRES_MANUAL_QA';d.qa='REVIEW';
 }
 output.phonemeAlignment='IMPORTED_WORD_PHONE_TIMING_NOT_VERIFIED';
 const problems=validateManifest(output);if(problems.length)throw new Error(problems.join('; '));
 return output;
}
export function alignmentTemplate(scene){
 return {schemaVersion:'whitebox-alignment-v1',shotId:scene.shotId,fps:FPS,
  note:'Import the corrected frame-accurate cues. Review in camera QA before approving.',
  dialogues:scene.dialogues.map(x=>({id:x.id,speakerId:x.speakerId,cues:x.cues.map(c=>({startSec:c.startSec,endSec:c.endSec,shape:c.shape,weight:c.weight,word:c.word||'',phoneme:c.phoneme||''}))}))};
}

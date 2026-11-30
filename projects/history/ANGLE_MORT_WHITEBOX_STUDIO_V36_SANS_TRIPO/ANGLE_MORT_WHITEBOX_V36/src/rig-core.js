// Facial rig adapter: pure functions shared by tests and the Three.js renderer.
// Does NOT perform phoneme alignment, identity verification, or face reconstruction.
export const REQUIRED_CHANNELS=['jawOpen','mouthFunnel','mouthPucker','mouthSmile','mouthClose','mouthStretch'];
export const UPPER_GRILLZ_NAMES=['grillzupper','uppergrillz','topgrillz','uppergoldteeth','goldteethupper'];
export const LOWER_GRILLZ_NAMES=['grillzlower','lowergrillz','bottomgrillz','lowergoldteeth','goldteethlower'];
const clamp=(v)=>Math.min(1,Math.max(0,Number(v)||0));
export function normKey(k){return String(k??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'')}
export function findChannel(name){
 const n=normKey(name);
 if(!n)return null;
 const includes=(...xs)=>xs.some(x=>n===x||n.endsWith(x));
 if(includes('jawopen','mouthopen','visemeaa','visemea','visemeah'))return 'jawOpen';
 if(includes('mouthfunnel','visemeoh','visemeo'))return 'mouthFunnel';
 if(includes('mouthpucker','visemeou','visemeu'))return 'mouthPucker';
 if(includes('mouthsmile','mouthsmileleft','mouthsmileright','visemeee'))return 'mouthSmile';
 if(includes('mouthclose','mouthpress','visemepp','visemesil'))return 'mouthClose';
 if(includes('mouthpress','lippress'))return 'mouthPress';
 if(includes('mouthfrown','mouthfrownleft','mouthfrownright'))return 'mouthFrown';
 if(includes('mouthstretch','mouthstretchleft','mouthstretchright','visemee','visemeih','visemess','visemeff'))return 'mouthStretch';
 return null;
}
export function poseFromMouth(mouth){
 const z={jawOpen:0,mouthFunnel:0,mouthPucker:0,mouthSmile:0,mouthClose:0,mouthStretch:0,mouthPress:0,mouthFrown:0};
 if(!mouth?.active||mouth?.shape==='REST'||!mouth?.openness)return z;
 const w=clamp(mouth.openness);
 switch(mouth.shape){
  case 'A': z.jawOpen=w;break;
  case 'E': z.jawOpen=w*.48;z.mouthStretch=w*.85;z.mouthSmile=w*.22;break;
  case 'O': z.jawOpen=w*.65;z.mouthFunnel=w*.86;break;
  case 'U': z.jawOpen=w*.42;z.mouthPucker=w*.92;break;
  case 'M': z.mouthClose=w;z.mouthPress=w*.75;break;
  case 'F': z.mouthStretch=w*.55;z.mouthClose=w*.18;z.mouthPress=w*.26;break;
  case 'S': z.jawOpen=w*.18;z.mouthStretch=w*.77;break;
 }
 return z;
}
export function matchesGoldGroup(name,side){const a=side==='upper'?UPPER_GRILLZ_NAMES:LOWER_GRILLZ_NAMES;return a.some(x=>normKey(name).includes(x))}
export function inspectRigObject(root,personId){
 let meshes=0,morphMeshes=0,jaw=null,head=null,upper=false,lower=false;
 const lowerNodes=[];
 const morphChannels=new Set();const availableNames=[];
 root.traverse?.((o)=>{
  if(normKey(o.name)==='jaw'||normKey(o.name)==='mandible'||normKey(o.name)==='lowerjaw')jaw ||= o;
  if(normKey(o.name)==='head'||normKey(o.name)==='headbone')head ||= o;
  if(matchesGoldGroup(o.name,'upper'))upper=true;
  if(matchesGoldGroup(o.name,'lower')){lower=true;lowerNodes.push(o)}
  if(o.isMesh){meshes++;
   for(const name of Object.keys(o.morphTargetDictionary||{})){
    const v=findChannel(name);if(v)morphChannels.add(v);
    availableNames.push(name);
   }
   if(Object.keys(o.morphTargetDictionary||{}).length)morphMeshes++;
  }
 });
 const missing=REQUIRED_CHANNELS.filter(k=>!morphChannels.has(k));
 const issues=[];
 if(!meshes)issues.push('NO_MESH');
 if(!jaw)issues.push('NO_JAW_NODE');
 if(!morphMeshes)issues.push('NO_FACIAL_MORPHS');
 if(personId==='PERS-001'&&!(upper&&lower))issues.push('MISSING_UPPER_OR_LOWER_GRILLZ');
 // Imported GLBs need the bottom teeth to follow the jaw node; otherwise
 // they appear to float while the actor talks. Parent graph is inspected.
 const underJaw=(o)=>{let n=o.parent,depth=0;while(n&&depth++<128){if(n===jaw)return true;n=n.parent}return false};
 const lowerJawLinked=Boolean(jaw&&lowerNodes.some(underJaw));
 if(personId==='PERS-001'&&lower&&!lowerJawLinked)issues.push('LOWER_GRILLZ_NOT_PARENTED_TO_JAW');
 return {personId,meshes,morphMeshes,channels:[...morphChannels],availableNames,missing,
  jawPresent:Boolean(jaw),headPresent:Boolean(head),upperGrillz:upper,lowerGrillz:lower,lowerGrillzJawLinked:lowerJawLinked,
  completeTechnicalRig:issues.length===0&&missing.length===0,issues};
}
export function applyFacePose(root,pose){
 let assigned=0;
 root.traverse?.((o)=>{
  if(!o.isMesh||!o.morphTargetDictionary||!o.morphTargetInfluences)return;
  for(const [name,index] of Object.entries(o.morphTargetDictionary)){
   const channel=findChannel(name);
   if(channel){o.morphTargetInfluences[index]=clamp(pose[channel]);assigned++}
  }
 });
 return assigned;
}
// These checks are about 3D diagnostics, not verification against the true face MASTER.
export function rigQAStatus(status,personId){
 if(!status)return {status:'NO_RIG',issues:['Aucun GLB chargé']};
 const issues=[...(status.issues||[])];
 if(status.missing?.length)issues.push('CHANNELS_MISSING:'+status.missing.join(','));
 if(status.isMaster!==true)issues.push('TECHNICAL_PROXY_NOT_MASTER_FACE');
 if(personId==='PERS-001'&&(!status.upperGrillz||!status.lowerGrillz))issues.push('GRILLZ_INCOMPLETE');
 return {status:issues.some(x=>x!=='TECHNICAL_PROXY_NOT_MASTER_FACE')?'REVIEW':'TECH_READY_NOT_MASTER',issues};
}
// Restrict local imports to a valid embedded GLB. This avoids external texture
// requests or references in a model that should stay private/offline.
export function validateEmbeddedGLB(bytes){
 if(!(bytes instanceof ArrayBuffer)||bytes.byteLength<20)throw new Error('Fichier GLB incomplet');
 const v=new DataView(bytes);
 if(v.getUint32(0,true)!==0x46546c67||v.getUint32(4,true)!==2)throw new Error('En-tête glTF 2.0 invalide');
 const length=v.getUint32(8,true);
 if(length!==bytes.byteLength)throw new Error('Taille du GLB incohérente');
 const jlen=v.getUint32(12,true),jtype=v.getUint32(16,true);
 if(jtype!==0x4e4f534a||20+jlen>bytes.byteLength)throw new Error('Bloc JSON glTF manquant');
 let doc;
 try{doc=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,jlen)).trim())}catch{throw new Error('JSON glTF illisible')}
 if(doc.asset?.version!=='2.0')throw new Error('Seul glTF 2.0 est accepté');
 const external=[...(doc.buffers||[]),...(doc.images||[])].some(x=>typeof x.uri==='string'&&!x.uri.startsWith('data:'));
 if(external)throw new Error('GLB avec ressources externes refusé : exporter textures et buffers intégrés');
 return {generator:doc.asset.generator||'unknown',nodeCount:doc.nodes?.length||0,meshCount:doc.meshes?.length||0};
}

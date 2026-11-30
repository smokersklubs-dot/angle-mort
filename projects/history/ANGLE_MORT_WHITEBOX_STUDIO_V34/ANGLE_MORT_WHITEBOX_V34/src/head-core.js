// V34 geometry extraction diagnostics. This does not assert identity or facial rig readiness.
export const REQUIRED_LANDMARKS=['mouth_center','mouth_left','mouth_right','chin','jaw_hinge'];
export const ACTORS=['PERS-001','PERS-004'];
export function actorRecord(manifest,id){
 if(!ACTORS.includes(id)||!manifest?.actors?.[id])throw Error('Unknown canonical actor');
 return manifest.actors[id];
}
export function roiStats(record){
 for(const k of ['sourceVertices','cleanVertices','sourceTriangles','cleanTriangles'])if(!Number.isInteger(record?.[k])||record[k]<=0)throw Error('Missing geometry count: '+k);
 if(record.cleanTriangles>=record.sourceTriangles||record.cleanVertices>=record.sourceVertices)throw Error('ROI geometry is not reduced');
 return {vertexRetention:Number((100*record.cleanVertices/record.sourceVertices).toFixed(1)),triangleRetention:Number((100*record.cleanTriangles/record.sourceTriangles).toFixed(1)),trianglesRemoved:record.sourceTriangles-record.cleanTriangles};
}
export function validLandmark(x){return x && REQUIRED_LANDMARKS.includes(x.name)&&ACTORS.includes(x.actorId)&&Array.isArray(x.localPoint)&&x.localPoint.length===3&&x.localPoint.every(v=>Number.isFinite(v)) && x.modelVersion==='HEAD_ROI_V34'}
export function normalizeLandmarks(items,actorId){
 if(!ACTORS.includes(actorId))throw Error('Unknown actor');
 const known=new Map();
 for(const x of items||[]){if(!validLandmark(x)||x.actorId!==actorId)throw Error('Invalid landmark');known.set(x.name,x)}
 return [...known.values()];
}
export function headAudit(manifest,actorId,landmarks=[]){
 const a=actorRecord(manifest,actorId),stats=roiStats(a),selected=normalizeLandmarks(landmarks,actorId);
 const missing=REQUIRED_LANDMARKS.filter(name=>!selected.some(x=>x.name===name));
 const issues=[];
 if(!a.jawPresent)issues.push('NO_JAW_BONE');
 if(!(a.morphTargets>=6))issues.push('NO_FACE_MORPH_TARGETS');
 if(!a.skinCount)issues.push('NO_SKIN');
 if(actorId==='PERS-001'&&!(a.upperGrillzLinked&&a.lowerGrillzLinked))issues.push('MISSING_LINKED_UPPER_LOWER_GRILLZ');
 if(missing.length)issues.push('FACE_LANDMARKS_INCOMPLETE');
 issues.push('VISUAL_MASTER_REVIEW_REQUIRED');
 return {version:'V34',actorId,status:'HEAD_ROI_CANDIDATE_NOT_MASTER',geometry:stats,landmarks:selected,landmarksMissing:missing,issues,faceRigReady:false,cinemaReady:false,sourceVersion:'TRIPO_V33',targetScenes:['S08','S09']};
}

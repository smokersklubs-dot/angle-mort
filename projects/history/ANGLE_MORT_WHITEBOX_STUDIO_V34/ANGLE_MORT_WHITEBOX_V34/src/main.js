import {addProxyCues,activeDialogue,actorMouth,computeQA,fmt,MOUTH_SHAPES,setCue,clamp,FPS} from './scene-core.js';
import {createFallbackStage} from './fallback-stage.js';
import {rigQAStatus} from './rig-core.js';
import {importSpeakerAlignment,validateAlignmentPayload} from './alignment-core.js';
import {pickVisemeFrames,buildV33QAReport,QA_VISEMES} from './master-qa-core.js';
const $=id=>document.getElementById(id);
const canvas=$('sceneCanvas'),audio=$('approvedAudio');
let scene=null,shot='S08',time=0,playing=false,speed=1,lastStamp=0,cameraMode='MASTER',stage=null,selectedDialogue=null,selectedCue=null;
let fileAudioUrl=null,loadState='REMOTE';
let renderPending=false;
let loadingRigs=false;
const originalScenes={};
const masterRefs={'PERS-001':null,'PERS-004':null};
let masterQABusy=false;
const escaped=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const colors={'PERS-001':'marvin','PERS-004':'carla'};
const prettyType=t=>t==='medium_two_shot'?'Plan moyen · deux personnages':'Champ / contrechamp';
const showStatus=s=>{$('footerStatus').textContent=s};
const download=(name,blob)=>{const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),2000)};
const saveJSON=(name,data)=>download(name,new Blob([JSON.stringify(data,null,2)+'\n'],{type:'application/json'}));

async function engine(){
 // Offline first. `npm install && npm run vendor:three` enables full WebGL without CDN.
 let THREE=null;
 try{THREE=await import('../vendor/three.module.js')}catch{}
 if(!THREE){
  try{
   THREE=await Promise.race([
    import('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js'),
    new Promise((_,reject)=>setTimeout(()=>reject(new Error('CDN timeout')),1700))
   ]);
  }catch{}
 }
 if(THREE){try{const {createThreeStage}=await import('./three-stage.js');stage=createThreeStage(THREE,canvas)}catch(e){console.warn('Three.js WebGL unavailable',e)}}
 if(!stage){stage=createFallbackStage(canvas);$('engineNotice').classList.remove('hidden')}
 $('engineBadge').textContent=stage.isWebGL?'● THREE.JS / WEBGL':'◌ PROXY 2.5D / SANS THREE.JS';
 $('engineBadge').style.borderColor=stage.isWebGL?'#55775c':'#92704b';
 render();
 if(stage.isWebGL)await loadDemoRigs();
 else updateRigStatuses();
}
async function loadCandidateRigs(){
 if(!stage?.loadCandidateRig){showStatus('WebGL requis pour les modèles Tripo.');return}
 $('rigStatuses').textContent='Chargement candidat Tripo…';
 const results=await Promise.allSettled(['PERS-001','PERS-004'].map(id=>stage.loadCandidateRig(id)));
 const errors=results.map((r,i)=>r.status==='rejected'?(['Marvin','Carla'][i]+': '+r.reason.message):null).filter(Boolean);
 updateRigStatuses();render();
 showStatus(errors.length?'Candidat indisponible : '+errors.join(' / '):'GLB Tripo chargés comme CANDIDATS, pas MASTER; vérifier visage et rig facial.');
}
async function loadDemoRigs(){
 if(!stage?.loadDemoRig)return;
 loadingRigs=true;
 $('rigStatuses').textContent='Chargement des deux GLB clay articulés…';
 const result=await Promise.allSettled(['PERS-001','PERS-004'].map(x=>stage.loadDemoRig(x)));
 loadingRigs=false;
 updateRigStatuses();render();
 const fails=result.map((x,i)=>x.status==='rejected'?(['Marvin','Carla'][i]+': '+x.reason.message):null).filter(Boolean);
 if(fails.length)showStatus('Rig GLB : '+fails.join(' | '));
 else showStatus('Rigs clay V31 actifs · 6 canaux faciaux, mâchoire et grillz vérifiables · identité MASTER non validée');
}
function updateRigStatuses(){
 const r=stage?.getRigStatus?.()||{};
 const el=$('rigStatuses');
 if(!stage?.isWebGL){el.innerHTML='<span class="warn">Mode secours 2.5D : exécuter npm install puis npm run vendor:three pour charger les rigs GLB.</span>';return;}
 el.innerHTML=['PERS-001','PERS-004'].map(id=>{
  const v=r[id]||{}, report=rigQAStatus(v,id);
  const name=id==='PERS-001'?'MARVIN':'CARLA';
  const valid=v.completeTechnicalRig;
  const extra=id==='PERS-001'?` · grillz haut/bas : ${v.upperGrillz&&v.lowerGrillz?'oui':'NON'}`:'';
  const issues=report.issues.filter(s=>s!=='TECHNICAL_PROXY_NOT_MASTER_FACE').join(' / ');
  return `<div><b>${name}</b> : <span class="${valid?'good':'warn'}">${valid?'RIG TECHNIQUE CHARGÉ':'À CONTRÔLER'}</span><br>${v.morphMeshes||0} mesh facial · ${(v.channels||[]).length}/6 canaux · mâchoire : ${v.jawPresent?'oui':'non'}${extra}<br><small>${escaped(v.source||'PROXY')} · ${escaped(issues||'Visage MASTER non validé')}</small></div>`;
 }).join('<hr style="border:none;border-top:1px solid #374150;margin:8px 0">');
}
async function importRig(file,id){
 if(!file)return;
 if(!/\.glb$/i.test(file.name)){showStatus('Import refusé : fichier .glb requis.');return}
 if(file.size>60*1024*1024){showStatus('Fichier volumineux : limite de 60 Mio pour ce prototype local.');return}
 if(!stage?.isWebGL){showStatus('Three.js requis pour lire les GLB. Lancer npm install puis npm run vendor:three.');return}
 $('rigStatuses').textContent='Lecture locale du GLB…';
 try{
  const info=await stage.loadRig(id,await file.arrayBuffer(),'LOCAL:'+file.name);
  updateRigStatuses();render();
  showStatus((id==='PERS-001'?'Marvin':'Carla')+' · '+info.meshes+' meshes / '+info.morphMeshes+' meshes morph · '+info.missing.length+' canaux absents. Aucune ressource transmise au cloud.');
 }catch(e){updateRigStatuses();showStatus('Rig refusé : '+e.message)}
}


async function loadScene(id){
 shot=id;playing=false;$('playBtn').textContent='▶ LECTURE';audio.pause();
 if(!originalScenes[id]){const r=await fetch(`scenes/${id}.json`);if(!r.ok)throw new Error(`Missing ${id}.json`);originalScenes[id]=await r.json()}
 let stored=null;try{stored=localStorage.getItem('angle_mort_scene_v34_'+id)||localStorage.getItem('angle_mort_scene_v32_'+id)}catch{}
 if(stored){try{scene=JSON.parse(stored)}catch{scene=addProxyCues(originalScenes[id])}}else scene=addProxyCues(originalScenes[id]);
 // Immutable user-source identifiers in the bundled approved V29 manifest.
 scene.characterMasters=structuredClone(originalScenes[id].characterMasters);
 $('shotSelect').value=id;$('canonTimecode').textContent=scene.canonTimecode.replace('-', ' → ');$('shotType').textContent=prettyType(scene.masterShotType);
 $('viewportTitle').innerHTML=`${id} <span>—</span> ${id==='S08'?'Dialogues épicerie':'Désaccord / petites rues'}`;
 $('scrubber').max=String(scene.durationSec);$('clockTotal').textContent=fmt(scene.durationSec);
 time=0;selectedDialogue=scene.dialogues[0]?.id;selectedCue=scene.dialogues[0]?.cues?.[0]?.id;
 if(fileAudioUrl){URL.revokeObjectURL(fileAudioUrl);fileAudioUrl=null}
 audio.src=scene.approvedAudioMixUrl;loadState='REMOTE';$('audioStatus').textContent='Piste approuvée — Higgsfield (connexion nécessaire)';
 drawBlocking();drawRuler();drawTracks();drawDialogue();drawVisemeEditor();drawQA();updateClock();render();
 showStatus(id+' · données et visèmes proxy chargés · QA manuelle requise');
}
function persist(){try{localStorage.setItem('angle_mort_scene_v34_'+shot,JSON.stringify(scene));$('saveBadge').textContent='ENREGISTRÉ EN LOCAL'}catch{$('saveBadge').textContent='EXPORT JSON DISPONIBLE'}}
function drawBlocking(){
 const box=$('blockingControls');box.innerHTML='';
 for(const id of ['PERS-001','PERS-004']){
  const row=scene.blocking[id],div=document.createElement('div');div.className='block-card';div.innerHTML=`<div class="block-title ${colors[id]==='marvin'?'gold':'purple'}"><span>${id==='PERS-001'?'MARVIN':'CARLA'}</span><span>${id}</span></div>`;
  for(const [field,min,max,step,legend] of [['x',-3,3,.05,'X'],['z',-2,2,.05,'Z'],['yaw',-1.5,1.5,.025,'ROT'],['jawGain',.4,1.6,.05,'MÂCH']]){
   const r=document.createElement('div');r.className='block-row';r.innerHTML=`<label>${legend}</label><input aria-label="${id} ${field}" type="range" min="${min}" max="${max}" step="${step}" value="${row[field]}"><output>${Number(row[field]).toFixed(2)}</output>`;
   const inp=r.querySelector('input'),out=r.querySelector('output');inp.oninput=()=>{scene.blocking[id][field]=Number(inp.value);out.textContent=Number(inp.value).toFixed(2);render();persist();drawQA()};div.appendChild(r)
  }box.appendChild(div)
 }
}
function drawRuler(){const r=$('ruler');r.innerHTML='';for(let i=0;i<=5;i++){const el=document.createElement('span');el.textContent=(scene.durationSec*i/5).toFixed(1)+'s';r.append(el)}}
function trackAdd(parent,text,start,end,className,callback){const root=parent.querySelector('.track-events');const div=document.createElement('button');div.className=`event ${className}`;div.style.left=(start/scene.durationSec*100)+'%';div.style.width=Math.max(.20,(end-start)/scene.durationSec*100)+'%';div.textContent=text;div.title=`${start.toFixed(2)}—${end.toFixed(2)}s : ${text}`;div.onclick=e=>{e.stopPropagation();callback()};root.append(div);return div}
function drawTracks(){
 for(const id of ['trackMarvin','trackCarla','trackVisemes'])$(id).querySelector('.track-events').replaceChildren();
 for(const d of scene.dialogues){
  const track=d.speakerId==='PERS-001'?'trackMarvin':'trackCarla';
  const ev=trackAdd($(track),d.id,d.startSec,d.endSec,colors[d.speakerId],()=>{selectedDialogue=d.id;selectedCue=d.cues?.[0]?.id;seek(d.startSec+.08);drawDialogue();drawVisemeEditor();drawTracks()});
  if(selectedDialogue===d.id)ev.classList.add('selected');
  if(selectedDialogue===d.id){
   // Each phoneme is shown on a zoomed LOCAL dialogue timeline; the former
   // whole-shot scale was too compressed to inspect individual frames.
   for(const c of (d.cues||[])){
     const ev=document.createElement('button');ev.className='event viseme';
     const dur=Math.max(1/FPS,d.endSec-d.startSec),span=d.endSec-d.startSec;
     ev.style.left=(((c.startSec-d.startSec)/span)*100)+'%';
     ev.style.width=Math.max(.9,(dur/span*100))+'%';
     ev.textContent=c.shape;ev.title=`${c.word||''} / ${c.phoneme||''} · ${c.startSec.toFixed(3)}s`;
     ev.onclick=e=>{e.stopPropagation();selectedCue=c.id;seek((c.startSec+c.endSec)/2);drawVisemeEditor();drawTracks()};
     if(selectedCue===c.id)ev.classList.add('selected');
     $('trackVisemes').querySelector('.track-events').append(ev);
   }
  }
 }
 for(const rowId of ['trackMarvin','trackCarla','trackVisemes']){
  $(rowId).querySelector('.track-events').onclick=e=>{if(e.target!==e.currentTarget)return;let rect=e.currentTarget.getBoundingClientRect();{const d=scene.dialogues.find(x=>x.id===selectedDialogue);if(rowId==='trackVisemes'&&d)seek(d.startSec+(e.clientX-rect.left)/rect.width*(d.endSec-d.startSec));else seek((e.clientX-rect.left)/rect.width*scene.durationSec)}};
 }
 updateClock();
}
function drawDialogue(){const root=$('dialogueList');root.replaceChildren();for(const d of scene.dialogues){const card=document.createElement('article');card.className='dialogue'+(d.id===selectedDialogue?' active':'');const color=d.speakerId==='PERS-001'?'voice-gold':'voice-purple';card.innerHTML=`<div class="who"><span class="${color}">${d.speakerId==='PERS-001'?'MARVIN':'CARLA'} · ${d.id}</span><span class="time">${d.startSec.toFixed(2)}–${d.endSec.toFixed(2)}</span></div><p>${escaped(d.text)}</p><div class="qa-buttons"><button data-qa="REVIEW" class="${d.qa==='REVIEW'?'active':''}">REVIEW</button><button data-qa="PASS" class="${d.qa==='PASS'?'active':''}">PASS</button><button data-qa="FAIL" class="${d.qa==='FAIL'?'bad':''}">FAIL</button></div>`;
  card.onclick=()=>{selectedDialogue=d.id;selectedCue=d.cues?.[0]?.id;seek(d.startSec+.08);drawTracks();drawVisemeEditor();drawDialogue()};
  for(const btn of card.querySelectorAll('[data-qa]'))btn.onclick=e=>{e.stopPropagation();d.qa=btn.dataset.qa;d.visemeStatus=d.qa==='PASS'?'APPROVED_MANUAL_ALIGNMENT':'MANUAL_EDIT_IN_PROGRESS';persist();drawDialogue();drawQA()};root.append(card)}
}
function drawVisemeEditor(){const root=$('visemeEditor'),d=scene.dialogues.find(x=>x.id===selectedDialogue),cue=d?.cues?.find(x=>x.id===selectedCue);if(!cue){root.innerHTML='<div class="note">Sélectionne une réplique.</div>';return}
 $('phonemeInfo').innerHTML=`<strong>${escaped(d.text)}</strong><br>Mot : ${escaped(cue.word||'—')} · IPA : ${escaped(cue.phoneme||'PROXY')} · ${escaped(d.visemeStatus||'')}`;
 root.innerHTML=`<div class="fieldlabel">${escaped(d.id)} — ${escaped(cue.id)}</div><div class="fieldlabel">FORME DE BOUCHE</div><div class="viseme-grid">${MOUTH_SHAPES.map(s=>`<button data-viseme="${s}" class="${cue.shape===s?'selected':''}">${s}</button>`).join('')}</div><div class="fieldlabel">OUVERTURE / INTENSITÉ</div><input id="weightSlider" type="range" min="0" max="1" step="0.025" value="${cue.weight}"/><span id="weightValue">${Math.round(cue.weight*100)}%</span><div class="fieldlabel">CALAGE (IMAGE PRÈS)</div><div class="qa-buttons"><button data-adjust="startSec:-1">Début −1f</button><button data-adjust="startSec:1">Début +1f</button></div><div class="qa-buttons" style="margin-top:5px"><button data-adjust="endSec:-1">Fin −1f</button><button data-adjust="endSec:1">Fin +1f</button></div><p class="micro">${cue.startSec.toFixed(3)} → ${cue.endSec.toFixed(3)} s · Ajustement manuel requis</p>`;
 for(const btn of root.querySelectorAll('[data-viseme]'))btn.onclick=()=>changeCue('shape',btn.dataset.viseme);
 const slid=$('weightSlider');slid.oninput=()=>{scene=setCue(scene,selectedDialogue,selectedCue,'weight',Number(slid.value));$('weightValue').textContent=Math.round(Number(slid.value)*100)+'%';persist();render()};slid.onchange=()=>{drawTracks();drawQA()};
 for(const btn of root.querySelectorAll('[data-adjust]'))btn.onclick=()=>{const [field,delta]=btn.dataset.adjust.split(':');const current=cue[field];try{changeCue(field,current+Number(delta)/FPS)}catch(e){showStatus('Calage refusé : '+e.message)}};
}
function changeCue(field,value){scene=setCue(scene,selectedDialogue,selectedCue,field,value);persist();drawVisemeEditor();drawTracks();drawQA();render()}
function fullQA(){const q=computeQA(scene);q.masterReviewV33=buildV33QAReport(scene,stage?.getRigStatus?.()||{});q.technicalTimingStatus=q.status;q.rigDiagnostics=stage?.getRigStatus?.()||{};q.facialMasterReady=false;q.finalRenderReady=false;q.rigNotice='Technical clay rigs are not validated actor likenesses; real MASTER models required';q.phoneticAlignment=scene.phonemeAlignment||'UNKNOWN';q.alignmentIsVerified=false;
if(q.status==='PASS'){q.status='REVIEW';q.cautions.push('No final cinematic PASS without verified MASTER facial models and manually checked video lip-sync')}return q}
function drawQA(){if(!scene)return;const q=fullQA();const root=$('qaBox');root.innerHTML=`<div class="qa-status ${q.status==='PASS'?'pass':''}">● ${q.status} · ${q.frames} images analysées</div>${Object.entries(q.checks).map(([k,v])=>`<div>${v?'✓':'✗'} ${escaped(k)}</div>`).join('')}${q.errors.map(e=>`<div class="qa-error">✖ ${escaped(e)}</div>`).join('')}${q.cautions.slice(0,2).map(e=>`<div style="color:#c8af77">• ${escaped(e)}</div>`).join('')}`}
function updateClock(){if(!scene)return;$('clockCurrent').textContent=fmt(time);$('timecodeView').textContent=fmt(time);$('scrubber').value=String(time);const progress=time/scene.durationSec*100;$('playhead').style.left=`calc(70px + (100% - 70px)*${progress/100})`;const act=activeDialogue(scene,time);$('speakerInfo').textContent=act?`${act.speakerId==='PERS-001'?'MARVIN':'CARLA'} · ${act.id}`:'SILENCE · BOUCHE FERMÉE';
const m=actorMouth(scene,'PERS-001',time),c=actorMouth(scene,'PERS-004',time);
$('mouthQA').textContent=`MARVIN ${m.active?m.shape+' '+Math.round(m.openness*100)+'%':'FERMÉ'}  |  CARLA ${c.active?c.shape+' '+Math.round(c.openness*100)+'%':'FERMÉ'}`;$('cameraName').textContent=cameraMode.replaceAll('_',' ')}
function render(){if(!stage||!scene||renderPending)return;stage.draw(scene,time,cameraMode);updateClock()}
function seek(t){if(!scene)return;time=clamp(Number(t),0,scene.durationSec);if(audio.src&&audio.readyState>=1){try{audio.currentTime=time}catch{}}render()}
async function playToggle(){if(playing){playing=false;audio.pause();$('playBtn').textContent='▶ LECTURE';return}if(time>=scene.durationSec-.05)seek(0);playing=true;lastStamp=performance.now();$('playBtn').textContent='Ⅱ PAUSE';if(audio.src){try{audio.currentTime=time;audio.playbackRate=speed;await audio.play()}catch{showStatus('Audio distant indisponible : importer le fichier MP3 pour écouter.')}}}
function loop(stamp){if(playing&&scene){const delta=Math.min((stamp-lastStamp)/1000,.12);if(audio.readyState>=2&&!audio.paused){time=audio.currentTime}else time+=delta*speed;if(time>=scene.durationSec){time=scene.durationSec;playing=false;audio.pause();$('playBtn').textContent='▶ LECTURE'}render()}lastStamp=stamp;requestAnimationFrame(loop)}
function wire(){
 $('shotSelect').onchange=e=>loadScene(e.target.value).catch(err=>showStatus(err.message));
 for(const b of document.querySelectorAll('[data-camera]'))b.onclick=()=>{cameraMode=b.dataset.camera;for(const x of document.querySelectorAll('[data-camera]'))x.classList.toggle('active',x===b);render()};
 $('playBtn').onclick=()=>playToggle();$('backFrame').onclick=()=>{playing=false;audio.pause();seek(time-1/FPS)};$('forwardFrame').onclick=()=>{playing=false;audio.pause();seek(time+1/FPS)};
 $('scrubber').oninput=e=>{playing=false;audio.pause();seek(Number(e.target.value))};
 $('speedSelect').onchange=e=>{speed=Number(e.target.value);audio.playbackRate=speed};
 $('snapshotBtn').onclick=()=>{stage&&download(`${shot}_${fmt(time).replaceAll(':','-')}_clay.png`,dataURItoBlob(stage.capture()))};
 $('audioLoadBtn').onclick=()=>$('audioFile').click();$('audioFile').onchange=e=>{const file=e.target.files?.[0];if(!file)return;if(fileAudioUrl)URL.revokeObjectURL(fileAudioUrl);fileAudioUrl=URL.createObjectURL(file);audio.src=fileAudioUrl;loadState='LOCAL';$('audioStatus').textContent=`Fichier privé : ${file.name}`;audio.load()};
 $('audioMuteBtn').onclick=()=>{audio.muted=!audio.muted;$('audioMuteBtn').textContent=audio.muted?'SON OFF':'MUET'};
 $('demoRigsBtn').onclick=()=>loadDemoRigs();
 $('candidateRigsBtn').onclick=()=>loadCandidateRigs();
 $('marvinGlb').onchange=e=>importRig(e.target.files?.[0],'PERS-001');
 $('carlaGlb').onchange=e=>importRig(e.target.files?.[0],'PERS-004');
 for(const [inputId,actor,previewId] of [['marvinMasterRef','PERS-001','marvinMasterPreview'],['carlaMasterRef','PERS-004','carlaMasterPreview']]){
  $(inputId).onchange=e=>{
   const f=e.target.files?.[0];if(!f)return;
   if(!/^image\/(png|jpeg|webp)$/.test(f.type)||f.size>12*1024*1024){showStatus('Référence rejetée : PNG/JPG/WEBP ≤12 Mio');return}
   if(masterRefs[actor])URL.revokeObjectURL(masterRefs[actor]);
   masterRefs[actor]=URL.createObjectURL(f);
   const img=document.createElement('img');img.alt='Portrait MASTER importé localement, à comparer';img.src=masterRefs[actor];
   $(previewId).replaceChildren(img);
   $('masterQaStatus').textContent='Référence privée '+actor+' chargée. Comparer visuellement chaque pose 3D; le logiciel ne prouve pas l’identité.';
  }
 }
 $('captureVisemeSheetBtn').onclick=()=>captureVisemeSheet().catch(e=>showStatus('Capture visèmes impossible: '+e.message));
 $('exportMasterQABtn').onclick=()=>saveJSON(`${shot}_audit_master_v33.json`,{...buildV33QAReport(scene,stage?.getRigStatus?.()||{}),referenceImagesLoaded:Object.fromEntries(Object.entries(masterRefs).map(([k,v])=>[k,Boolean(v)]))});

 $('exportSceneBtn').onclick=()=>saveJSON(`${shot}_scene_edited.json`,scene);
 $('exportCueBtn').onclick=()=>saveJSON(`${shot}_visemes_24fps.json`,{fps:FPS,shotId:scene.shotId,alignmentStatus:'PROXY_REQUIRES_MANUAL_QA',dialogues:scene.dialogues.map(d=>({id:d.id,speakerId:d.speakerId,cues:d.cues}))});
 $('exportQABtn').onclick=()=>saveJSON(`${shot}_qa_report.json`,fullQA());
 $('importAlignmentBtn').onclick=()=>$('alignmentFile').click();
 $('alignmentFile').onchange=async e=>{const f=e.target.files?.[0];if(!f)return;try{if(f.size>5*1024*1024)throw new Error('JSON supérieur à 5 Mio');const payload=JSON.parse(await f.text());validateAlignmentPayload(payload,scene);scene=importSpeakerAlignment(scene,payload);selectedDialogue=scene.dialogues[0].id;selectedCue=scene.dialogues[0].cues?.[0]?.id;persist();drawTracks();drawDialogue();drawVisemeEditor();drawQA();render();showStatus('Alignement importé localement, QA manuelle toujours obligatoire.');}catch(err){showStatus('Alignement refusé : '+err.message)}e.target.value=''};
 window.addEventListener('keydown',e=>{if(['INPUT','SELECT','TEXTAREA'].includes(document.activeElement?.tagName))return;if(e.code==='Space'){e.preventDefault();playToggle()}else if(e.key==='ArrowLeft'){e.preventDefault();playing=false;audio.pause();seek(time-1/FPS)}else if(e.key==='ArrowRight'){e.preventDefault();playing=false;audio.pause();seek(time+1/FPS)}});
 window.addEventListener('resize',()=>render());
 audio.onended=()=>{playing=false;$('playBtn').textContent='▶ LECTURE'};
 audio.onerror=()=>{if(loadState==='REMOTE')$('audioStatus').textContent='Audio distant indisponible ici — charge le MP3 approuvé depuis ton appareil'};
}
async function captureVisemeSheet(){
 if(masterQABusy||!scene||!stage)return;
 masterQABusy=true;const originalT=time,originalCamera=cameraMode,wasPlaying=playing;
 playing=false;audio.pause();
 try{
  const colW=300,rowH=205,ctxCanvas=document.createElement('canvas');ctxCanvas.width=colW*7;ctxCanvas.height=rowH*2;
  const ctx=ctxCanvas.getContext('2d');ctx.fillStyle='#101821';ctx.fillRect(0,0,ctxCanvas.width,ctxCanvas.height);
  for(const [row,actorId] of ['PERS-001','PERS-004'].entries()){
   cameraMode=actorId==='PERS-001'?'MARVIN_FACE_QA':'CARLA_FACE_QA';
   for(const [col,cue] of pickVisemeFrames(scene,actorId).entries()){
    const x=col*colW,y=row*rowH;
    if(cue.time!=null){time=cue.time;stage.draw(scene,time,cameraMode);
      const raw=stage.capture();const img=new Image();img.src=raw;
      await new Promise((res,rej)=>{if(img.complete)res();else{img.onload=res;img.onerror=rej}});
      ctx.drawImage(img,x,y+21,colW,rowH-23);
    }else {ctx.fillStyle='#25313d';ctx.fillRect(x,y+21,colW,rowH-23)}
    ctx.fillStyle='#111721';ctx.fillRect(x,y,colW,22);ctx.fillStyle='#f2c272';ctx.font='bold 13px sans-serif';
    ctx.fillText(`${actorId==='PERS-001'?'MARVIN':'CARLA'} · ${cue.shape} · ${cue.status==='AVAILABLE'?cue.time+' s':'ABSENT'}`,x+8,y+16);
  }}
  ctxCanvas.toBlob(blob=>{if(blob)download(`${shot}_VISEMES_14_POSES_QA_V33.png`,blob)},'image/png');
  showStatus('Planche 14 cases exportée — contrôle humain identité + mouvements toujours obligatoire.');
 }finally{time=originalT;cameraMode=originalCamera;playing=wasPlaying&&false;render();masterQABusy=false;}
}
function dataURItoBlob(data){const bits=atob(data.split(',')[1]);const arr=new Uint8Array(bits.length);for(let i=0;i<bits.length;i++)arr[i]=bits.charCodeAt(i);return new Blob([arr],{type:'image/png'})}
wire();await loadScene(new URLSearchParams(location.search).get('scene')==='S09'?'S09':'S08');await engine();requestAnimationFrame(loop);
window.__WHITEBOX__={captureVisemeSheet,masterQAV33:()=>buildV33QAReport(scene,stage?.getRigStatus?.()||{}),loadCandidateRigs,seek,selectScene:loadScene,scene:()=>scene,actorMouth:(id,t)=>actorMouth(scene,id,t),capture:()=>stage.capture(),qa:()=>fullQA(),ready:()=>Boolean(stage&&scene),getTime:()=>time,getEngine:()=>stage?.isWebGL?'three':'fallback',rigStatus:()=>stage?.getRigStatus?.()||{},loadDemoRigs};

// ANGLE MORT V34 — GLB head cleanup visual review and manual landmark picking.
// No face reenactment, skinning, jaw rig, identity verification or uploads.
import {headAudit,roiStats,REQUIRED_LANDMARKS} from './head-core.js';
import {validateEmbeddedGLB} from './rig-core.js';

const $=id=>document.getElementById(id);
const manifest=await (await fetch('./assets/heads/manifest_v34.json',{cache:'no-cache'})).json();
let THREE=null,loader=null,renderer=null,scene=null,camera=null,raycaster=null,stage=null;
const state={actorId:'PERS-001',yaw:0,zoom:4.3,models:{source:null,head:null},landmarks:new Map(),marks:[],masterURL:null,drag:false,x:0,startedAt:0};
const status=message=>{$('labStatus').textContent=message};
const download=(filename,blob)=>{const a=document.createElement('a'),url=URL.createObjectURL(blob);a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000)};
function infoBlock(){const a=manifest.actors[state.actorId],q=roiStats(a);
 $('sourceTriangles').textContent=a.sourceTriangles.toLocaleString('fr-FR');$('headTriangles').textContent=a.cleanTriangles.toLocaleString('fr-FR');$('retained').textContent=q.triangleRetention+' %';}
function landmarkItems(){return [...(state.landmarks.get(state.actorId)||new Map()).values()].map(v=>({...v}))}
function renderList(){const values=landmarkItems();$('landmarkList').textContent=REQUIRED_LANDMARKS.map(k=>{
 const found=values.find(x=>x.name===k);return (found?'✓ ':'○ ')+k+(found?' · ['+found.localPoint.map(y=>y.toFixed(4)).join(', ')+']':'');
}).join('\n')}
async function boot(){try{
 THREE=await import('../vendor/three.module.js');
 const m=await import('../vendor/examples/jsm/loaders/GLTFLoader.js');loader=new m.GLTFLoader();
 renderer=new THREE.WebGLRenderer({canvas:$('canvas'),alpha:false,antialias:true,preserveDrawingBuffer:true});
 renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.setPixelRatio(Math.min(1.6,window.devicePixelRatio||1));
 scene=new THREE.Scene();scene.background=new THREE.Color('#38434d');
 camera=new THREE.PerspectiveCamera(36,1,.01,100);raycaster=new THREE.Raycaster();
 scene.add(new THREE.AmbientLight(0xffffff,2.3));scene.add(new THREE.HemisphereLight(0xffffff,0x29394d,1.7));
 const sunlight=new THREE.DirectionalLight(0xffefdd,4);sunlight.position.set(-2,5,6);scene.add(sunlight);
 const fill=new THREE.DirectionalLight(0xb5d6f7,2.1);fill.position.set(3,2,-4);scene.add(fill);
 const base=new THREE.Mesh(new THREE.PlaneGeometry(20,20),new THREE.MeshStandardMaterial({color:0x262d35,roughness:1}));base.rotation.x=-Math.PI/2;base.position.y=-.025;scene.add(base);
 stage=new THREE.Group();scene.add(stage);
 window.addEventListener('resize',render);
 await loadActor(state.actorId);
 $('staticPreview').style.display='none';
 status('GLB V33 et têtes V34 chargés · vérification humaine nécessaire');
 }catch(error){console.error('Head lab initialization failed',error);status('Mode WebGL indisponible : npm install && npm run vendor:three · '+error.message);}}
async function fetchGLB(path,remote){
 let result=await fetch(path,{cache:'no-store'}).catch(()=>null);
 if(!result?.ok){result=await fetch(remote,{mode:'cors'});if(!result.ok)throw new Error('GLB distant indisponible: '+result.status)}
 const bytes=await result.arrayBuffer();validateEmbeddedGLB(bytes);
 return new Promise((resolve,reject)=>loader.parse(bytes,'',resolve,reject));
}
function placeLabel(text,x){const cvs=document.createElement('canvas');cvs.width=512;cvs.height=72;const c=cvs.getContext('2d');c.fillStyle='#1b2028';c.fillRect(0,0,512,72);c.font='bold 29px sans-serif';c.textAlign='center';c.fillStyle='#f6c773';c.fillText(text,256,46);const label=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(cvs),transparent:true}));label.scale.set(1.12,.16,1);label.position.set(x,2.12,0);return label}
async function loadActor(id){
 status('Chargement 3D : '+(id==='PERS-001'?'Marvin':'Carla'));
 for(const mark of state.marks){scene.remove(mark.visual);mark.visual.geometry.dispose();mark.visual.material.dispose()}
 stage.clear();state.models={source:null,head:null};state.marks=[];state.actorId=id;
 const a=manifest.actors[id],local='./assets/heads/';
 const [src,head]=await Promise.all([fetchGLB('./assets/candidates/'+a.sourceFile,a.sourceUrl),fetchGLB(local+a.cleanFile,a.cleanUrl)]);
 const bounds=new THREE.Box3().setFromObject(src.scene),sz=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
 const scale=1.75/Math.max(sz.y,.000001);
 const yOffset=-bounds.min.y*scale;
 const xCenter=-center.x*scale,zCenter=-center.z*scale;
 for(const [kind,model,x] of [['source',src,-1.2],['head',head,1.2]]){
  const holder=new THREE.Group();holder.position.x=x;
  const root=model.scene;
  root.scale.setScalar(scale);root.position.set(xCenter,yOffset,zCenter);
  root.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.castShadow=true}});
  holder.add(root);stage.add(holder);
  state.models[kind]={holder,root};
  stage.add(placeLabel(kind==='source'?'V33 • ORIGINAL':'V34 • TÊTE',x));
 }
 state.landmarks.has(id)||state.landmarks.set(id,new Map());state.yaw=0;$('yaw').value='0';$('yawValue').textContent='0°';
 // Restore visual marks previously saved locally for this actor. They remain manual.
 const saved=state.landmarks.get(id);
 if(saved?.size){for(const data of saved.values()){let obj=null;head.scene.traverse(node=>{if(node.isMesh&&(node.name||'unnamed-mesh')===data.meshName)obj||=node});if(obj){const local=new THREE.Vector3(...data.localPoint);const visual=new THREE.Mesh(new THREE.SphereGeometry(.028,10,10),new THREE.MeshBasicMaterial({color:0xffbb44,depthTest:false}));scene.add(visual);state.marks.push({object:obj,local,visual,data})}}}
 infoBlock();renderList();applyVisibility();render();
}
function applyVisibility(){if(state.models.source)state.models.source.holder.visible=$('showOriginal').checked;if(state.models.head)state.models.head.holder.visible=$('showHead').checked;
 for(const m of Object.values(state.models))m?.root.traverse(o=>{if(o.isMesh)o.material.wireframe=$('wireframe').checked});
 for(const marker of state.marks)marker.visual.visible=$('showHead').checked;render();}
function render(){if(!renderer||!scene||!camera)return;const canvas=$('canvas'),w=canvas.clientWidth,h=canvas.clientHeight;if(w<1||h<1)return;renderer.setSize(w,h,false);camera.aspect=w/h;camera.position.set(0,1.2,state.zoom);camera.lookAt(0,1.2,0);camera.updateProjectionMatrix();
 for(const m of Object.values(state.models)){if(m)m.holder.rotation.y=state.yaw*Math.PI/180}
 for(const marker of state.marks){if(marker.object?.parent){marker.object.updateWorldMatrix(true,false);marker.visual.position.copy(marker.object.localToWorld(marker.local.clone()))}}
 renderer.render(scene,camera);}
function clickPick(e){if(!renderer||!state.models.head?.holder.visible||state.drag)return;
 const rect=$('canvas').getBoundingClientRect(),mouse=new THREE.Vector2(((e.clientX-rect.left)/rect.width)*2-1,-((e.clientY-rect.top)/rect.height)*2+1);
 raycaster.setFromCamera(mouse,camera);
 const intersections=raycaster.intersectObject(state.models.head.root,true).filter(x=>x.object.isMesh);
 if(!intersections.length){status('Clique précisément sur la tête V34 (à droite).');return;}
 const hit=intersections[0],name=$('landmark').value,local=hit.object.worldToLocal(hit.point.clone());
 const point={actorId:state.actorId,name,modelVersion:'HEAD_ROI_V34',meshName:hit.object.name||'unnamed-mesh',localPoint:[+local.x.toFixed(7),+local.y.toFixed(7),+local.z.toFixed(7)],recordedManually:true};
 state.landmarks.get(state.actorId).set(name,point);
 state.marks=state.marks.filter(m=>{if(m.data.name===name){scene.remove(m.visual);m.visual.geometry.dispose();m.visual.material.dispose();return false}return true});
 const ball=new THREE.Mesh(new THREE.SphereGeometry(.028,10,10),new THREE.MeshBasicMaterial({color:0xffbb44,depthTest:false}));ball.renderOrder=999;scene.add(ball);state.marks.push({object:hit.object,local:local.clone(),visual:ball,data:point});renderList();render();status('Repère manuel '+name+' enregistré pour '+state.actorId);
}
function exportJSON(filename,content){download(filename,new Blob([JSON.stringify(content,null,2)+'\n'],{type:'application/json'}))}
function wire(){
 $('actor').onchange=async e=>{try{await loadActor(e.target.value);status('Candidat chargé : aucun rig facial');}catch(error){status('Chargement impossible : '+error.message)}};
 $('yaw').oninput=e=>{state.yaw=Number(e.target.value);$('yawValue').textContent=state.yaw+'°';render()};
 $('zoom').oninput=e=>{state.zoom=Number(e.target.value);$('zoomValue').textContent=state.zoom.toFixed(1);render()};
 for(const id of ['showOriginal','showHead','wireframe'])$(id).onchange=applyVisibility;
 for(const [id,val] of [['front',90],['profile',0],['threeQuarter',45]])$(id).onclick=()=>{state.yaw=val;$('yaw').value=String(val);$('yawValue').textContent=val+'°';render()};
 $('canvas').addEventListener('pointerdown',e=>{state.x=e.clientX;state.startedAt=e.timeStamp;state.drag=false});
 $('canvas').addEventListener('pointermove',e=>{if(!e.buttons)return;const dx=e.clientX-state.x;if(Math.abs(dx)>3){state.drag=true;state.yaw=Math.max(-180,Math.min(180,state.yaw+dx*.5));$('yaw').value=String(state.yaw);$('yawValue').textContent=Math.round(state.yaw)+'°';render();}state.x=e.clientX});
 $('canvas').addEventListener('click',e=>{if(state.drag){state.drag=false;return}clickPick(e)});
 $('canvas').addEventListener('wheel',e=>{e.preventDefault();state.zoom=Math.max(2.7,Math.min(8,state.zoom+Math.sign(e.deltaY)*.25));$('zoom').value=String(state.zoom);$('zoomValue').textContent=state.zoom.toFixed(1);render()},{passive:false});
 $('capture').onclick=()=>{if(!renderer)return;render();const binary=atob(renderer.domElement.toDataURL('image/png').split(',')[1]);const bytes=new Uint8Array(binary.length);for(let i=0;i<binary.length;i++)bytes[i]=binary.charCodeAt(i);download('ANGLE_MORT_V34_'+state.actorId+'_WEBGL.png',new Blob([bytes],{type:'image/png'}))};
 $('exportLandmarks').onclick=()=>exportJSON('ANGLE_MORT_V34_'+state.actorId+'_REPÈRES.json',{version:'V34',status:'MANUAL_UNVERIFIED',actorId:state.actorId,landmarks:landmarkItems()});
 $('exportAudit').onclick=()=>exportJSON('ANGLE_MORT_V34_'+state.actorId+'_AUDIT.json',headAudit(manifest,state.actorId,landmarkItems()));
 $('resetLandmarks').onclick=()=>{state.landmarks.set(state.actorId,new Map());for(const marker of state.marks){scene.remove(marker.visual);marker.visual.geometry.dispose();marker.visual.material.dispose()}state.marks=[];renderList();render();status('Repères de '+state.actorId+' effacés localement')};
 $('masterImage').onchange=e=>{const f=e.target.files?.[0];if(!f)return;if(f.size>15*1024*1024||!/^image\/(png|jpeg|webp)$/.test(f.type)){status('Image refusée : JPG, PNG ou WebP de moins de 15 Mio');return}if(state.masterURL)URL.revokeObjectURL(state.masterURL);state.masterURL=URL.createObjectURL(f);const img=document.createElement('img');img.src=state.masterURL;img.alt='Portrait MASTER local, non téléversé';$('masterPreview').replaceChildren(img)};
}
wire();renderList();await boot();
window.__ANGLE_MORT_HEAD_LAB__={ready:()=>!!renderer&&!!state.models.head,actor:()=>state.actorId,report:()=>headAudit(manifest,state.actorId,landmarkItems()),getModelStatus:()=>state.models.head?.root?true:false};

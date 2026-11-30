// True THREE/WebGL renderer. Character meshes are intentional diagnostic proxies,
// never photographic replacements for the user's canonically approved faces.
import {actorMouth,currentCamera} from './scene-core.js';
import {poseFromMouth,applyFacePose,inspectRigObject,validateEmbeddedGLB} from './rig-core.js';
export function createThreeStage(THREE, canvas){
 const renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:false,preserveDrawingBuffer:true});
 renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.8));
 renderer.outputColorSpace=THREE.SRGBColorSpace;
 renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=THREE.PCFSoftShadowMap;
 renderer.setClearColor(0xd8dde2,1);
 const scene=new THREE.Scene();
 scene.background=new THREE.Color('#C9D0D7');
 scene.fog=new THREE.Fog('#C9D0D7',16,30);
 const camera=new THREE.PerspectiveCamera(39,16/9,0.05,200);
 const a=new THREE.AmbientLight(0xffffff,2.0);scene.add(a);
 const sun=new THREE.DirectionalLight(0xfff7e8,3.2);sun.position.set(3,10,6);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.camera.left=-13;sun.shadow.camera.right=13;sun.shadow.camera.top=13;sun.shadow.camera.bottom=-13;scene.add(sun);
 const mat=(hex,metal=0,rough=.8)=>new THREE.MeshStandardMaterial({color:hex,metalness:metal,roughness:rough});
 const clay=mat('#AEB7BF'),lightClay=mat('#E6E6E3'),darkClay=mat('#778590'),asphalt=mat('#6F7A82'),glass=mat('#99A8B0',.08,.17),black=mat('#272D34'),hair=mat('#3E4249'),gold=mat('#D6A64D',.84,.22),lip=mat('#5B4145'),mouth=mat('#272123');
 const rect=(w,h,d,material,x=0,y=0,z=0,cast=true)=>{const mesh=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),material);mesh.position.set(x,y,z);mesh.castShadow=cast;mesh.receiveShadow=true;scene.add(mesh);return mesh};
 const sphere=(w,h,d,material,x,y,z)=>{const mesh=new THREE.Mesh(new THREE.SphereGeometry(1,18,12),material);mesh.scale.set(w,h,d);mesh.position.set(x,y,z);mesh.castShadow=true;return mesh};
 const floor=rect(70,.16,50,asphalt,0,-.11,-8,false);floor.receiveShadow=true;
 rect(18,.28,3.5,clay,0,-.07,-2.0,false);
 rect(14,5.0,1.3,lightClay,0,2.35,-3.96,false);
 rect(11.4,.19,1.8,darkClay,0,2.91,-3.18,false);
 for(let k=0;k<5;k++){const windowpane=rect(1.62,2.0,.06,glass,-4.25+k*2.12,1.75,-3.25,false);windowpane.castShadow=false;rect(1.72,.08,.12,darkClay,-4.25+k*2.12,2.75,-3.19,false)}
 rect(2.6,.18,.12,darkClay,0,3.58,-3.21,false);
 const signCanvas=document.createElement('canvas');signCanvas.width=512;signCanvas.height=96;const c=signCanvas.getContext('2d');c.fillStyle='#DDE0E1';c.fillRect(0,0,512,96);c.fillStyle='#404951';c.font='bold 55px sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText('ÉPICERIE',256,52);
 const signTex=new THREE.CanvasTexture(signCanvas);const sign=new THREE.Mesh(new THREE.PlaneGeometry(3.6,.68),new THREE.MeshBasicMaterial({map:signTex}));sign.position.set(0,3.55,-3.123);scene.add(sign);
 for(let i=-2;i<=2;i++)rect(1.15,.025,.11,mat('#D9DCE0'),i*2.8,-.008,3.65,false);
 function barrier(x,z){rect(1.3,.75,.15,lightClay,x,.45,z,false);rect(1.2,.07,.17,mat('#AA8D79'),x,.58,z-.1,false);rect(.13,.76,.18,mat('#BC9C81'),x-.57,.45,z-.1,false);rect(.13,.76,.18,mat('#BC9C81'),x+.57,.45,z-.1,false)}
 barrier(-4.4,-.4);barrier(-2.9,-.4);
 function simpleTree(x,z){const trunk=new THREE.Mesh(new THREE.CylinderGeometry(.09,.16,3.1,8),darkClay);trunk.position.set(x,1.5,z);scene.add(trunk);const top=sphere(.8,1.3,.85,clay,x,3.55,z);scene.add(top)}
 simpleTree(-7.0,-3);simpleTree(6.8,-4.5);
 function boxLabel(text,width=256){const canvas=document.createElement('canvas');canvas.width=width;canvas.height=64;const ctx=canvas.getContext('2d');ctx.clearRect(0,0,width,64);ctx.font='bold 24px sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#fff';ctx.strokeStyle='#222';ctx.lineWidth=6;ctx.strokeText(text,width/2,34);ctx.fillText(text,width/2,34);const tex=new THREE.CanvasTexture(canvas);const m=new THREE.Sprite(new THREE.SpriteMaterial({map:tex,transparent:true,depthTest:false}));m.scale.set(1.45,.38,1);return m}
 const actors={};
 const rigs={};
 let loaderPromise=null;
 function getLoader(){
  if(!loaderPromise)loaderPromise=import('../vendor/examples/jsm/loaders/GLTFLoader.js').catch(()=>import('https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/loaders/GLTFLoader.js')).then(m=>new m.GLTFLoader());
  return loaderPromise;
 }
 async function loadRig(id,bytes,source='IMPORTED_GLB'){
  if(!actors[id])throw new Error('Unknown character: '+id);
  validateEmbeddedGLB(bytes);
  const loader=await getLoader();
  const gltf=await new Promise((resolve,reject)=>loader.parse(bytes,'',resolve,reject));
  if(!gltf.scene)throw new Error('GLB sans scène 3D');
  const inspection=inspectRigObject(gltf.scene,id);
  if(!inspection.meshes)throw new Error('GLB sans mesh utilisable');
  if(rigs[id]){scene.remove(rigs[id].holder)}
  const holder=new THREE.Group();scene.add(holder);
  const instance=gltf.scene;holder.add(instance);
  instance.updateMatrixWorld(true);
  const bounds=new THREE.Box3().setFromObject(instance);
  const size=new THREE.Vector3();bounds.getSize(size);
  if(size.y<.001)throw new Error('GLB de hauteur nulle');
  const targetHeight=actors[id].opts.h;
  const scale=Math.max(.01,Math.min(20,targetHeight/size.y));
  instance.scale.setScalar(scale);
  instance.position.set(-(bounds.min.x+bounds.max.x)*.5*scale,-bounds.min.y*scale,-(bounds.min.z+bounds.max.z)*.5*scale);
  instance.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true}});
  const jaw=instance.getObjectByName('Jaw')||instance.getObjectByName('Mandible')||instance.getObjectByName('LowerJaw');
  const head=instance.getObjectByName('Head')||instance.getObjectByName('HeadBone');
  const lab=boxLabel(id==='PERS-001'?'MARVIN · GLB':'CARLA · GLB');lab.position.set(0,targetHeight+.52,0);holder.add(lab);
  actors[id].root.visible=false;
  const status={...inspection,source,isMaster:false,rigHeight:Number(size.y.toFixed(3)),scale:Number(scale.toFixed(3)),note:source.includes('PHOTO_PROJECTION')?'MASTER portrait pixels on curved 3D shell, no full 3D likeness':'TECHNICAL CLAY: MASTER identity comparison required'};
  rigs[id]={holder,instance,jaw,head,status,restJawX:jaw?.rotation.x||0,restHeadX:head?.rotation.x||0,restHeadY:head?.rotation.y||0};
  return status;
 }
 async function loadDemoRig(id){
  const name=id==='PERS-001'?'MARVIN_PROCEDURAL_FACIAL_RIG_V35.glb':'CARLA_PROCEDURAL_FACIAL_RIG_V35.glb';
  const r=await fetch('assets/rigs/'+name,{cache:'no-store'});
  if(!r.ok)throw new Error('Rig de démo manquant: '+name);
  return loadRig(id,await r.arrayBuffer(),'PROCEDURAL_RIG_V35_NO_EXTERNAL_GENERATOR');
 }
 async function loadPhotoRig(id){
  // A view-constrained 3D shell with embedded pixels from the approved MASTER.
  // No third-party image-to-3D service, and not a 360-degree reconstruction.
  const name=id==='PERS-001'?'MARVIN_PHOTO_PROXY_FACIAL_RIG_V36.glb':'CARLA_PHOTO_PROXY_FACIAL_RIG_V36.glb';
  const r=await fetch('assets/rigs/'+name,{cache:'no-store'});
  if(!r.ok)throw new Error('Photo-proxy local manquant: '+name);
  const result=await loadRig(id,await r.arrayBuffer(),'MASTER_STILL_PHOTO_PROJECTION_V36_FRONT_VIEW_ONLY');
  return {...result,notFull3D:true};
 }
 function getRigStatus(){return Object.fromEntries(Object.keys(actors).map(id=>[id,rigs[id]?.status||{source:'PROXY_GEOMETRY',completeTechnicalRig:false,issues:['GLB_NOT_LOADED']}]))}
 function createActor(id,opts){
  const root=new THREE.Group();scene.add(root);
  const bodyH=opts.h*0.45;
  const torso=new THREE.Mesh(new THREE.CapsuleGeometry(opts.broad?.38:.30,bodyH*.62,5,12),opts.coat?lightClay:black);torso.position.y=opts.h*.52;torso.castShadow=true;root.add(torso);
  const hips=new THREE.Mesh(new THREE.BoxGeometry(opts.broad?.65:.49,.22,.31),darkClay);hips.position.y=opts.h*.37;root.add(hips);
  for(const sx of [-1,1]){
   const leg=new THREE.Mesh(new THREE.CapsuleGeometry(opts.broad?.145:.12,.5,4,10),darkClay);leg.position.set(sx*(opts.broad?.18:.13),.43,0);leg.castShadow=true;root.add(leg);
   const foot=new THREE.Mesh(new THREE.BoxGeometry(.28,.15,.47),lightClay);foot.position.set(sx*(opts.broad?.18:.13),.085,.13);root.add(foot);
   const arm=new THREE.Mesh(new THREE.CapsuleGeometry(.105,.54,4,10),opts.coat?lightClay:black);arm.position.set(sx*(opts.broad?.44:.34),opts.h*.58,.015);arm.rotation.z=sx*.24;arm.castShadow=true;root.add(arm);
  }
  const headGroup=new THREE.Group();headGroup.position.y=opts.h-.29;root.add(headGroup);
  const head=sphere(opts.broad?.255:.225,.31,.245,clay,0,0,0);headGroup.add(head);
  const nose=sphere(.048,.072,.085,clay,0,-.045,.25);headGroup.add(nose);
  for(const xx of [-.10,.10]){const eye=sphere(.03,.025,.011,black,xx,.055,.229);headGroup.add(eye)}
  for(let i=0;i<(opts.broad?9:12);i++){
   const angle=2*Math.PI*i/(opts.broad?9:12),radius=opts.broad?.22:.21;
   const strand=new THREE.Mesh(new THREE.CapsuleGeometry(.022,opts.broad?.42:.56,4,6),hair);
   strand.position.set(Math.cos(angle)*radius,.01-(i%3)*.08,Math.sin(angle)*radius);
   strand.rotation.z=Math.sin(angle)*.24;headGroup.add(strand);
   if(!opts.broad && i%3===0){const band=new THREE.Mesh(new THREE.TorusGeometry(.025,.008,4,10),gold);band.position.set(strand.position.x,-.24,strand.position.z);band.rotation.x=Math.PI/2;headGroup.add(band)}
  }
  const mouthGroup=new THREE.Group();mouthGroup.position.set(0,-.14,.255);headGroup.add(mouthGroup);
  const cavity=sphere(.155,.038,.022,mouth,0,0,0);mouthGroup.add(cavity);
  const upperLip=sphere(.16,.017,.02,lip,0,.061,.02);mouthGroup.add(upperLip);
  const jaw=new THREE.Group();jaw.position.y=-.032;mouthGroup.add(jaw);
  const lowerLip=sphere(.155,.022,.02,lip,0,-.022,.02);jaw.add(lowerLip);
  const goldParts={upper:[],lower:[]};
  if(opts.broad){
   const toothMat=gold;
   for(let i=-3;i<=3;i++){
    const top=new THREE.Mesh(new THREE.BoxGeometry(.036,.042,.023),toothMat);
    top.position.set(i*.038,.025,.033);mouthGroup.add(top);goldParts.upper.push(top);
    const bottom=new THREE.Mesh(new THREE.BoxGeometry(.035,.039,.023),toothMat);
    bottom.position.set(i*.038,-.059,.033);jaw.add(bottom);goldParts.lower.push(bottom);
   }
   const ch=new THREE.Mesh(new THREE.TorusGeometry(.24,.025,7,40,Math.PI),gold);ch.rotation.x=Math.PI;ch.position.set(0,opts.h*.71,.23);root.add(ch);
  }
  const label=boxLabel(opts.label);label.position.set(0,opts.h+.52,0);root.add(label);
  root.position.set(opts.x,0,opts.z);root.rotation.y=opts.yaw;
  actors[id]={root,headGroup,mouthGroup,cavity,jaw,goldParts,baseJawY:-.032,opts};
 }
 createActor('PERS-001',{x:1.2,z:0,yaw:-.36,h:1.94,broad:true,label:'MARVIN / PERS-001'});
 createActor('PERS-004',{x:-1.2,z:0,yaw:.36,h:1.70,broad:false,coat:true,label:'CARLA / PERS-004'});
 function resize(){const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;if(canvas.width!==Math.floor(w*renderer.getPixelRatio())||canvas.height!==Math.floor(h*renderer.getPixelRatio()))renderer.setSize(w,h,false)}
 function drawView(spec,left,top,width,height,sceneData,t){
   const ratio=width/height;camera.aspect=ratio;camera.fov=spec.fov;camera.updateProjectionMatrix();
   camera.position.set(...spec.position);camera.lookAt(...spec.target);
   renderer.setViewport(left,top,width,height);renderer.setScissor(left,top,width,height);renderer.render(scene,camera);
 }
 function draw(sceneData,t,mode='MASTER'){
  resize();
  for(const id of Object.keys(actors)){
   const a=actors[id],opts=sceneData.blocking?.[id]||a.opts;
   a.root.position.set(opts.x??a.opts.x,0,opts.z??a.opts.z);a.root.rotation.y=opts.yaw??a.opts.yaw;
   const cue=actorMouth(sceneData,id,t),v=cue.openness*(opts.jawGain??1);
   a.cavity.scale.y=Math.max(.38,1+v*3.1);
   a.cavity.scale.x=cue.shape==='O'||cue.shape==='U'?.72:cue.shape==='E'?1.26:1;
   a.jaw.position.y=a.baseJawY-v*.14;
   a.jaw.rotation.x=v*.15;
   a.headGroup.rotation.y=.045*Math.sin(t*.9+(id==='PERS-001'?1:0));
   a.headGroup.rotation.x=.035*Math.sin(t*.65);
   const rig=rigs[id];
   if(rig){
    rig.holder.position.set(opts.x??a.opts.x,0,opts.z??a.opts.z);
    rig.holder.rotation.y=opts.yaw??a.opts.yaw;
    const pose=poseFromMouth(cue);
    applyFacePose(rig.instance,pose);
    if(rig.jaw)rig.jaw.rotation.x=rig.restJawX+Math.min(.34,cue.openness*.28*(opts.jawGain??1));
    // Both rows exist, but show only when lips are parted; bottom row is a child of Jaw.
    const reveal=pose.jawOpen>0.11 && cue.shape!=='M';
    const upper=rig.instance.getObjectByName('grillz_upper');
    const lower=rig.instance.getObjectByName('grillz_lower');
    if(upper)upper.visible=reveal;
    if(lower)lower.visible=reveal;
    if(rig.head){rig.head.rotation.y=rig.restHeadY+.035*Math.sin(t*.88+(id==='PERS-001'?1:0));rig.head.rotation.x=rig.restHeadX+.026*Math.sin(t*.6)}
   }
  }
  renderer.setScissorTest(true);
  const width=canvas.width,height=canvas.height;
  if(mode==='SPLIT_QA'){
   const w=Math.floor(width/2);
   drawView(currentCamera(sceneData,t,'MARVIN_FACE_QA'),0,0,w,height,sceneData,t);
   drawView(currentCamera(sceneData,t,'CARLA_FACE_QA'),w,0,width-w,height,sceneData,t);
  }else drawView(currentCamera(sceneData,t,mode),0,0,width,height,sceneData,t);
  renderer.setScissorTest(false);
 }
 return {draw,loadRig,loadDemoRig,loadPhotoRig,getRigStatus,capture:()=>canvas.toDataURL('image/png'),isWebGL:true,dispose:()=>renderer.dispose()};
}

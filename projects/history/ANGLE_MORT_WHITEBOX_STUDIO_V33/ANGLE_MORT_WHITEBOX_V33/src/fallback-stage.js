// Offline fallback preview: clay 2.5D diagram when Three.js cannot be loaded.
// The same deterministic dialogue and viseme engine runs in both modes.
import {actorMouth,activeDialogue} from './scene-core.js';
export function createFallbackStage(canvas){
 const ctx=canvas.getContext('2d');
 const C={sky:'#D4D8DD',building:'#E2E3E2',shade:'#C3C7CA',road:'#849098',metal:'#D5A658',ink:'#3B4146'};
 function resize(){const rect=canvas.getBoundingClientRect();const dpr=Math.min(window.devicePixelRatio||1,1.8);const w=Math.max(300,Math.round(rect.width*dpr)),h=Math.max(170,Math.round(rect.height*dpr));if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}}
 function label(t,x,y,size=16,color=C.ink){ctx.font=`700 ${size}px Inter,system-ui`;ctx.textAlign='center';ctx.fillStyle=color;ctx.fillText(t,x,y)}
 function actor(x,y,s,id,data,t,profile=false){
  const {openness,shape}=actorMouth(data,id,t);const marvin=id==='PERS-001',color=marvin?'#51545C':'#B3A5B7';
  ctx.save();ctx.translate(x,y);ctx.scale(s,s);ctx.fillStyle='rgba(30,35,40,.12)';ctx.beginPath();ctx.ellipse(0,3,75,15,0,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#747F89';for(const sign of [-1,1]){ctx.fillRect(sign*18-13,-94,25,90);ctx.fillStyle='#E7E7E5';ctx.fillRect(sign*18-14,-6,27,8);ctx.fillStyle='#747F89'}
  ctx.fillStyle=color;ctx.beginPath();ctx.moveTo(-48,-225);ctx.lineTo(48,-225);ctx.lineTo(41,-93);ctx.lineTo(-41,-93);ctx.fill();
  ctx.strokeStyle=color;ctx.lineWidth=25;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(-38,-218);ctx.lineTo(-64,-144);ctx.moveTo(38,-218);ctx.lineTo(64,-145);ctx.stroke();
  ctx.fillStyle='#9CA5AD';ctx.fillRect(-12,-243,24,32);ctx.beginPath();ctx.ellipse(0,-270,47,59,0,0,Math.PI*2);ctx.fill();
  ctx.strokeStyle='#50555B';ctx.lineWidth=6;for(let i=-4;i<=4;i++){ctx.beginPath();ctx.moveTo(i*10,-322);ctx.quadraticCurveTo(i*13,-275,i*12,-241+(i%2)*18);ctx.stroke()}
  for(const sign of [-1,1]){ctx.fillStyle='#34383E';ctx.beginPath();ctx.ellipse(sign*17,-280,5,3,0,0,Math.PI*2);ctx.fill()}
  ctx.fillStyle='#4E3B3E';ctx.beginPath();const wide=shape==='O'||shape==='U'?.61:shape==='E'?1.18:1;ctx.ellipse(0,-247,22*wide,Math.max(2.2,5+openness*15),0,0,Math.PI*2);ctx.fill();
  if(marvin){ctx.fillStyle=C.metal;for(const row of [-1,1])for(let i=-3;i<=3;i++){const off=row===-1?-247-4:-247+3+openness*10;ctx.fillRect(i*5.3-2.3,off,4.6,4.2)}}
  if(marvin){ctx.strokeStyle=C.metal;ctx.lineWidth=4;ctx.beginPath();ctx.ellipse(0,-210,28,10,0,0,Math.PI);ctx.stroke()}
  ctx.fillStyle=marvin?'#D6A658':'#AA89C3';ctx.fillRect(-43,-347,86,22);label(marvin?'MARVIN':'CARLA',0,-331,12,'#252C32');
  ctx.restore();return openness;
 }
 function draw(data,t,mode='MASTER'){
  resize();const w=canvas.width,h=canvas.height;
  ctx.fillStyle=C.sky;ctx.fillRect(0,0,w,h);
  const scaleX=w/960,scaleY=h/540;ctx.save();ctx.scale(scaleX,scaleY);
  ctx.fillStyle=C.building;ctx.fillRect(0,70,960,310);ctx.fillStyle='#B8C0C4';ctx.fillRect(0,330,960,68);
  ctx.fillStyle='#ABB4BD';for(let i=0;i<5;i++)ctx.fillRect(i*190+42,210,124,116);
  ctx.fillStyle='#8D98A1';ctx.fillRect(25,88,910,30);ctx.fillStyle='#DDE0E2';ctx.fillRect(330,123,300,65);label('ÉPICERIE',480,167,40);
  ctx.fillStyle='#D1D4D6';ctx.fillRect(0,388,960,34);
  ctx.fillStyle=C.road;ctx.fillRect(0,422,960,118);
  ctx.fillStyle='#DEE0DF';ctx.fillRect(76,484,200,6);ctx.fillRect(684,484,200,6);
  const d=activeDialogue(data,t);
  if(mode==='OVERHEAD'){
    ctx.fillStyle='#CCD1D4';ctx.fillRect(70,54,820,370);ctx.fillStyle='#70777D';ctx.fillRect(70,300,820,80);
    ctx.fillStyle='#D6A658';ctx.beginPath();ctx.arc(625,260,39,0,Math.PI*2);ctx.fill();ctx.fillStyle='#A88BC6';ctx.beginPath();ctx.arc(330,260,35,0,Math.PI*2);ctx.fill();
    label('MARVIN',625,207,20);label('CARLA',330,207,20);
    ctx.restore();return;
  }
  if(mode==='MARVIN_FACE_QA'||(mode==='MASTER'&&data.masterShotType==='shot_reverse_shot'&&d?.speakerId==='PERS-001')){
    actor(490,540,1.72,'PERS-001',data,t);label('CAMÉRA / MARVIN — DIAGNOSTIC',478,38,18);ctx.restore();return;
  }
  if(mode==='CARLA_FACE_QA'||(mode==='MASTER'&&data.masterShotType==='shot_reverse_shot'&&d?.speakerId==='PERS-004')){
    actor(470,530,1.72,'PERS-004',data,t);label('CAMÉRA / CARLA — DIAGNOSTIC',478,38,18);ctx.restore();return;
  }
  if(mode==='SPLIT_QA'){
    ctx.save();ctx.beginPath();ctx.rect(0,0,480,540);ctx.clip();actor(255,525,1.12,'PERS-001',data,t);ctx.restore();
    ctx.save();ctx.beginPath();ctx.rect(480,0,480,540);ctx.clip();actor(723,525,1.12,'PERS-004',data,t);ctx.restore();
    ctx.strokeStyle='#FFFFFF';ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(480,0);ctx.lineTo(480,540);ctx.stroke();ctx.restore();return;
  }
  actor(633,515,1.07,'PERS-001',data,t);actor(335,510,.98,'PERS-004',data,t);
  label('WHITEBOX / CAMÉRA MAÎTRE',480,39,21);
  ctx.restore();
 }
 return {draw,capture:()=>canvas.toDataURL('image/png'),isWebGL:false,dispose:()=>{}};
}

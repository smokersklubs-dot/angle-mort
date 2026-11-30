import * as THREE from './vendor/build/three.module.js';
export const ACTORS={marvin:{position:[-1,0,-1.35],yaw:Math.PI/2},carla:{position:[1,0,-1.35],yaw:-Math.PI/2}};
export const DEFAULT_CAMERAS={wide:{focal:50,yaw:0,height:1.55},marvin:{focal:65,yaw:0,height:1.65},carla:{focal:65,yaw:0,height:1.65}};
export function cameraData(id,settings=DEFAULT_CAMERAS){
 const bases={wide:{position:[0,1.55,4.8],target:[0,1.15,-1.35]},marvin:{position:[1.15,1.65,1.7],target:[-.66,1.5,-1.35]},carla:{position:[-1.15,1.65,1.7],target:[.66,1.5,-1.35]}};
 const b=bases[id]||bases.wide,s=settings[id]||DEFAULT_CAMERAS[id],target=new THREE.Vector3(...b.target),pos=new THREE.Vector3(...b.position);
 const delta=pos.clone().sub(target);delta.applyAxisAngle(new THREE.Vector3(0,1,0),THREE.MathUtils.degToRad(Number(s.yaw)||0));pos.copy(target).add(delta);pos.y=Number(s.height)||b.position[1];
 return {id,position:pos.toArray(),target:target.toArray(),focal:Number(s.focal)||50,axisSide:pos.z+1.35};
}
export function cameraForShot(shot){return shot.acteur==='Marvin'?'marvin':shot.acteur==='Carla'?'carla':'wide'}
export function axisChecks(settings){const cameras=Object.keys(DEFAULT_CAMERAS).map(id=>cameraData(id,settings));return {pass:cameras.every(c=>c.axisSide>0.05),cameras};}

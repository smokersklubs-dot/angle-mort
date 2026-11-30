// Reproducible V34 geometry-only ROI extraction from private Tripo V33 GLBs.
// This is NOT topology reconstruction or facial rigging.
// npm install, npm run candidate:cache, npm run head:crop
const {NodeIO}=require('@gltf-transform/core');
const fs=require('fs');
const path=require('path');
const root=path.resolve(__dirname,'..');
const manifest=JSON.parse(fs.readFileSync(path.join(root,'assets/heads/manifest_v34.json'),'utf8'));
(async()=>{
 const io=new NodeIO();
 for(const [actor,rec] of Object.entries(manifest.actors)){
  const src=path.join(root,'assets/candidates',rec.sourceFile),out=path.join(root,'assets/heads',rec.cleanFile);
  if(!fs.existsSync(src))throw Error('Run npm run candidate:cache first; missing '+src);
  const doc=await io.read(src),m=doc.getRoot().listMeshes()[0],p=m.listPrimitives()[0],vertices=p.getAttribute('POSITION').getArray(),idx=p.getIndices().getArray(),N=vertices.length/3;
  const mins=[Infinity,Infinity,Infinity],maxs=[-Infinity,-Infinity,-Infinity];
  for(let v=0;v<N;v++)for(let ax=0;ax<3;ax++){const value=vertices[v*3+ax];mins[ax]=Math.min(mins[ax],value);maxs[ax]=Math.max(maxs[ax],value)}
  const roi=rec.roi,inside=new Uint8Array(N);
  for(let i=0;i<N;i++){
   inside[i]=1;
   for(let ax=0;ax<3;ax++){const k=['X','Y','Z'][ax],v=(vertices[3*i+ax]-mins[ax])/(maxs[ax]-mins[ax]);if(v<roi['min'+k]||v>roi['max'+k])inside[i]=0}
  }
  const selected=[];for(let i=0;i<idx.length;i+=3){if(inside[idx[i]]&&inside[idx[i+1]]&&inside[idx[i+2]])selected.push(idx[i],idx[i+1],idx[i+2])}
  const ids=Uint32Array.from(new Set(selected)),reindex=new Map();ids.forEach((v,i)=>reindex.set(v,i));
  const buffer=doc.getRoot().listBuffers()[0];
  for(const sem of p.listSemantics()){
   const attr=p.getAttribute(sem),srcArr=attr.getArray(),dims=srcArr.length/N,newArr=new srcArr.constructor(ids.length*dims);
   ids.forEach((v,i)=>newArr.set(srcArr.subarray(v*dims,(v+1)*dims),i*dims));
   p.setAttribute(sem,doc.createAccessor(sem+'_HEAD').setType(attr.getType()).setArray(newArr).setNormalized(attr.getNormalized()).setBuffer(buffer));
  }
  p.setIndices(doc.createAccessor('TRIANGLES').setType('SCALAR').setArray(Uint32Array.from(selected.map(i=>reindex.get(i)))).setBuffer(buffer));
  m.setName((actor==='PERS-001'?'MARVIN':'CARLA')+'_HEAD_ROI_V34_NOT_RIGGED');
  fs.writeFileSync(out,await io.writeBinary(doc));
  console.log(actor,'triangles',selected.length/3,'vertices',ids.length,'saved',out);
  if(selected.length/3!==rec.cleanTriangles)throw Error('Mesh mismatch — inspect Tripo source version');
 }
})().catch(e=>{console.error(e);process.exitCode=1});

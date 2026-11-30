import fs from 'node:fs';
import path from 'node:path';
const src = path.resolve('node_modules/three/build/three.module.js');
const dest = path.resolve('vendor/three.module.js');
if (!fs.existsSync(src)) {console.error('Run npm install first (requires internet).'); process.exit(1);}
fs.mkdirSync(path.dirname(dest), {recursive:true});
fs.copyFileSync(src,dest);
console.log('Three.js vendored at vendor/three.module.js');

for(const f of [
 'examples/jsm/loaders/GLTFLoader.js',
 'examples/jsm/utils/BufferGeometryUtils.js'
]) {
 const from=path.resolve('node_modules/three',f);
 const to=path.resolve('vendor',f);
 if(!fs.existsSync(from)){console.error('Missing Three.js source: '+f);process.exit(1)}
 fs.mkdirSync(path.dirname(to),{recursive:true});fs.copyFileSync(from,to);
 console.log('Vendored:',f)
}

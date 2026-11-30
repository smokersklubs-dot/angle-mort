import fs from 'node:fs';
import path from 'node:path';
const src = path.resolve('node_modules/three/build/three.module.js');
const dest = path.resolve('vendor/three.module.js');
if (!fs.existsSync(src)) {console.error('Run npm install first (requires internet).'); process.exit(1);}
fs.mkdirSync(path.dirname(dest), {recursive:true});
fs.copyFileSync(src,dest);
console.log('Three.js vendored at vendor/three.module.js');

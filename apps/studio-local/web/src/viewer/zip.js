const table = new Uint32Array(256).map((_, n) => { let c=n; for(let k=0;k<8;k++) c=(c&1)?0xedb88320^(c>>>1):c>>>1; return c>>>0; });
function crc(data){let c=0xffffffff;for(const b of data)c=table[(c^b)&255]^(c>>>8);return (c^0xffffffff)>>>0;}
export async function makeZip(files){
 const chunks=[],central=[];let offset=0;const enc=new TextEncoder();
 for(const [name,value] of Object.entries(files)){
  const n=enc.encode(name), data=value instanceof Blob?new Uint8Array(await value.arrayBuffer()):value instanceof Uint8Array?value:enc.encode(String(value));
  const h=new Uint8Array(30+n.length),v=new DataView(h.buffer),c=crc(data);
  v.setUint32(0,0x04034b50,true);v.setUint16(4,20,true);v.setUint16(6,0x800,true);v.setUint32(14,c,true);v.setUint32(18,data.length,true);v.setUint32(22,data.length,true);v.setUint16(26,n.length,true);h.set(n,30);
  const d=new Uint8Array(46+n.length),dv=new DataView(d.buffer);dv.setUint32(0,0x02014b50,true);dv.setUint16(4,20,true);dv.setUint16(6,20,true);dv.setUint16(8,0x800,true);dv.setUint32(16,c,true);dv.setUint32(20,data.length,true);dv.setUint32(24,data.length,true);dv.setUint16(28,n.length,true);dv.setUint32(42,offset,true);d.set(n,46);
  chunks.push(h,data);central.push(d);offset+=h.length+data.length;
 }
 const size=central.reduce((n,a)=>n+a.length,0),end=new Uint8Array(22),e=new DataView(end.buffer);e.setUint32(0,0x06054b50,true);e.setUint16(8,central.length,true);e.setUint16(10,central.length,true);e.setUint32(12,size,true);e.setUint32(16,offset,true);return new Blob([...chunks,...central,end],{type:'application/zip'});
}

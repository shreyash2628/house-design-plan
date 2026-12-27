// node pack_glb.mjs: makes web_next/room.glb smaller (normals as bytes, light-map UVs as shorts). three.js reads this without a decoder.
import{readFileSync as r,writeFileSync as w}from'fs';
const f='web_next/room.glb',b=r(f),n=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+n)),bin=b.subarray(28+n);
if(j.extensionsUsed?.includes('KHR_mesh_quantization'))throw Error('already packed');
const swap=new Map;
for(const m of j.meshes)for(const p of m.primitives){
 const pack=(k,C,ct,max,comp,stride)=>{const i=p.attributes[k];if(i===undefined||swap.has(i))return;const a=j.accessors[i],v=j.bufferViews[a.bufferView],s=new DataView(bin.buffer,bin.byteOffset+(v.byteOffset||0)+(a.byteOffset||0)),o=new C(a.count*stride);
  for(let q=0;q<a.count;q++)for(let c=0;c<comp;c++)o[q*stride+c]=Math.max(max===127?-max:0,Math.min(max,Math.round(s.getFloat32((q*comp+c)*4,true)*max)));
  swap.set(i,1);a.componentType=ct;a.normalized=true;delete a.min;delete a.max;delete a.byteOffset;v.data=Buffer.from(o.buffer);if(stride!==comp)v.byteStride=stride};
 pack('NORMAL',Int8Array,5120,127,3,4);pack('TEXCOORD_1',Uint16Array,5123,65535,2,2)}
const out=[];let at=0;for(const v of j.bufferViews){const d=v.data||bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);delete v.data;v.byteOffset=at;v.byteLength=d.length;out.push(d);at+=d.length;const z=(4-at%4)%4;if(z){out.push(Buffer.alloc(z));at+=z}}
j.buffers[0].byteLength=at;j.extensionsUsed=[...(j.extensionsUsed||[]),'KHR_mesh_quantization'];j.extensionsRequired=[...(j.extensionsRequired||[]),'KHR_mesh_quantization'];
let js=Buffer.from(JSON.stringify(j));js=Buffer.concat([js,Buffer.alloc((4-js.length%4)%4,32)]);const h=Buffer.alloc(20),h2=Buffer.alloc(8);h.write('glTF');h.writeUInt32LE(2,4);h.writeUInt32LE(28+js.length+at,8);h.writeUInt32LE(js.length,12);h.write('JSON',16);h2.writeUInt32LE(at,0);h2.writeUInt32LE(0x004e4942,4);
w(f,Buffer.concat([h,js,h2,...out]));console.log((b.length/1e6).toFixed(1)+' MB to '+((28+js.length+at)/1e6).toFixed(1)+' MB');

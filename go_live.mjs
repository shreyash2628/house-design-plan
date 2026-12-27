// node go_live.mjs: swaps the finished model and lighting from web_next/ into web/, all together, then rebuilds index.html.
// It refuses if the lighting is unfinished or failed, so old lighting never shows on a new model.
import{readFileSync as r,existsSync as has,readdirSync as ls,renameSync as mv,rmdirSync as rd}from'fs';
const N='web_next/',L=N+'light/',p=JSON.parse(r(L+'progress.json','utf8')),saved=p.done.map(d=>d[0]).join();
if(p.error||!p.finished)throw Error(p.error||'lighting is not finished yet');
for(const a of'ABC')for(const t of['day','eve'])if(!saved.includes(`'save', '${a}_${t}'`)||!has(`${L}lm_${a}_${t}.jpg`))throw Error('missing light map '+a+'_'+t);
const b=r(N+'room.glb'),j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));if(!j.extensionsUsed?.includes('KHR_mesh_quantization'))throw Error('run node pack_glb.mjs first');
for(const f of ls(L))mv(L+f,'web/light/'+f);mv(N+'room.glb','web/room.glb');rd(L);rd(N);await import('./build_viewer.mjs');console.log('live');

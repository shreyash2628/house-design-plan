// node shrink.mjs: makes the small files the website loads, from web/room.glb and the light maps.
// web/home.glb: packed shapes with tiny pictures, enough to open the home. web/tex, web/light/*.webp: the sharp pictures that follow in the background.
// Needs: npm i @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 draco3dgltf sharp   (in this folder, or set TOOLS to a folder that has them)
import{createRequire}from'module';import{pathToFileURL}from'url';import{mkdirSync,writeFileSync,readdirSync,readFileSync,rmSync,statSync}from'fs';import path from'path';
const at=pathToFileURL(path.join(process.env.TOOLS||process.cwd(),'x.js')),rq=createRequire(at),get=async n=>{const m=await import(pathToFileURL(rq.resolve(n)));return m.default&&Object.keys(m).length<3?m.default:m};
const{NodeIO}=await get('@gltf-transform/core'),{ALL_EXTENSIONS,KHRDracoMeshCompression,EXTTextureWebP}=await get('@gltf-transform/extensions'),{weld}=await get('@gltf-transform/functions'),draco=await get('draco3dgltf'),sharp=await get('sharp');
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'draco3d.encoder':await draco.createEncoderModule(),'draco3d.decoder':await draco.createDecoderModule()});
const d=await io.read('web/room.glb'),data=/_(arm|rough|metal|nor_gl|n)(_1k)?$/;rmSync('web/tex',{recursive:true,force:true});mkdirSync('web/tex',{recursive:true});
let full=0;await Promise.all(d.getRoot().listTextures().map(async(t,i)=>{const src=sharp(Buffer.from(t.getImage())),{width:w}=await src.metadata(),dat=data.test(t.getName()),id='t'+i;
 const big=await src.clone().resize(dat&&w>512?512:w).webp({quality:dat?86:82,effort:5,smartSubsample:true}).toBuffer(),small=await src.clone().resize(Math.min(w,w>1400?128:64)).webp({quality:60}).toBuffer();
 if(big.length<4000){t.setImage(new Uint8Array(big)).setName('')}else{writeFileSync(`web/tex/${id}.webp`,big);full+=big.length;t.setImage(new Uint8Array(small)).setName(id)}t.setMimeType('image/webp')}));
d.createExtension(EXTTextureWebP).setRequired(true);await d.transform(weld());
d.createExtension(KHRDracoMeshCompression).setRequired(true).setEncoderOptions({encodeSpeed:0,decodeSpeed:4,quantizationVolume:'mesh',quantizationBits:{POSITION:15,NORMAL:8,TEX_COORD:14,COLOR:8,GENERIC:12}});
const uv=d.getRoot().listMeshes().flatMap(m=>m.listPrimitives()).filter(p=>p.getAttribute('TEXCOORD_1')).length;await io.write('web/home.glb',d);
let lo=0,hi=0;await Promise.all(readdirSync('web/light').filter(f=>/\.jpg$/.test(f)).map(async f=>{const s=sharp('web/light/'+f),n='web/light/'+f.slice(0,-4),b=await s.clone().webp({quality:86,effort:5,smartSubsample:true}).toBuffer();writeFileSync(n+'.webp',b);hi+=b.length;if(/^lm_/.test(f)){const q=await s.clone().resize(1024,1024,{kernel:'mitchell'}).webp({quality:78,effort:5}).toBuffer();writeFileSync(n+'_s.webp',q);lo+=q.length}}));
console.log('home.glb',(statSync('web/home.glb').size/1e6).toFixed(2),'MB, pieces with light:',uv,'| small light',(lo/1e6).toFixed(2),'| background: pictures',(full/1e6).toFixed(2),'light',(hi/1e6).toFixed(2));

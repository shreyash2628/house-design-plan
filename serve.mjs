// node serve.mjs, then open http://localhost:4178
import http from'http';import{readFile}from'fs/promises';import{fileURLToPath}from'url';import path from'path';
const root=path.dirname(fileURLToPath(import.meta.url)),T={'.html':'text/html; charset=utf-8','.glb':'model/gltf-binary','.jpg':'image/jpeg','.webp':'image/webp','.json':'application/json'};
http.createServer(async(q,s)=>{const u=decodeURIComponent(new URL(q.url,'http://x').pathname),p=u==='/'||u==='/index.html'?'/index.html':u;
 if(p!=='/index.html'&&!/^\/web\/[\w/]+\.(glb|jpg|webp|json)$/.test(p)){s.writeHead(404);return s.end()}
 try{const b=await readFile(path.join(root,p));s.writeHead(200,{'content-type':T[path.extname(p)],'content-length':b.length,'cache-control':'no-cache'});s.end(b)}catch{s.writeHead(404);s.end()}}).listen(4178,'127.0.0.1');

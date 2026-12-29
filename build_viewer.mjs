// index.html loads web/home.glb and web/light/*, so open it through serve.mjs, not by double-click
import{readFileSync,writeFileSync,statSync}from'fs';writeFileSync('index.html',readFileSync('viewer.src.html','utf8').replace('__GLB_SIZE__',statSync('web/home.glb').size));

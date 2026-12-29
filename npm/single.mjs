// packs the viewer, three.js, fonts, model and lighting into one offline HTML file
import fs from 'fs'; import {build} from 'esbuild';
const S='../site/', out=process.argv[2]; let h=fs.readFileSync(S+'index.html','utf8'); const b64=f=>fs.readFileSync(f).toString('base64');
let js=h.match(/<script type="module">([\s\S]*?)<\/script>/)[1].trim(); js=js.replace(/^\{/,'').replace(/\}$/,'');
js="import * as T3 from 'three';import * as OC from 'three/addons/controls/OrbitControls.js';import * as GL from 'three/addons/loaders/GLTFLoader.js';import * as MD from 'three/addons/libs/meshopt_decoder.module.js';\n"+js.replace(/await Promise\.all\(\[import\('three'\).*?\]\)/s,'[T3,OC,GL,MD]');
if(js.includes("import('three")) throw 'dynamic import left';
const r=await build({stdin:{contents:js,resolveDir:process.cwd()},bundle:true,external:['./film.js'],format:'esm',minify:true,write:false,target:'es2022',legalComments:'inline'});
const code=r.outputFiles[0].text.replaceAll('</script','<\\/script');
const F='node_modules/@fontsource-variable/rubik/files/', face=(n,u)=>`@font-face{font-family:Rubik;font-weight:300 900;src:url(data:font/woff2;base64,${b64(F+n)}) format("woff2");unicode-range:${u}}`;
h=h.replace(/<link [^>]*(googleapis|gstatic)[^>]*>\s*/g,'').replace(/<script type="importmap">[\s\S]*?<\/script>\s*/,'').replace('<style>',()=>'<style>\n'+face('rubik-hebrew-wght-normal.woff2','U+0307-0308,U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F')+face('rubik-latin-wght-normal.woff2','U+0000-00FF,U+2000-206F'));
const walk=d=>fs.existsSync(S+d)?fs.readdirSync(S+d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(d+e.name+'/'):[d+e.name]):[];
const data=['nav.json','model-s.glb','light0.jpg','light1.jpg','light2.jpg','light3.jpg',...walk('status/')].filter(f=>fs.existsSync(S+f)).map(f=>`<script type="application/octet-stream" id="file:${f}">${b64(S+f)}</script>`).join('\n');
h=h.replace(/<script type="module">[\s\S]*?<\/script>/,()=>data+'\n<script type="module">'+code+'</script>');
fs.writeFileSync(out,h); console.log(out,(h.length/1048576).toFixed(1)+' MB');

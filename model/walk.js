const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const c=await b.newContext({viewport:{width:390,height:780},hasTouch:true,isMobile:true});await c.setOffline(true);const p=await c.newPage();p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.goto('file://'+require('path').join(__dirname,'../out/kokis.html'));await p.waitForFunction(()=>document.querySelector('#load').hidden,null,{timeout:90000});
await p.screenshot({path:'r/m_home.png'});
console.log(await p.evaluate(()=>{const k=__k,o={};const go=(f,x,y)=>{k.enter({f,v:[x,y,x+100,y],n:'t',id:''});};
const E=-Math.PI/2,W=Math.PI/2,N=0,S=Math.PI;
go(0,3600,-560);k.face(N);o.wallN=k.sim('KeyW',200);
go(0,3930,-735);k.face(W);o.a=k.sim('KeyW',36);k.face(S);o.b=k.sim('KeyW',14);k.face(E);o.c=k.sim('KeyW',40);k.face(N);o.d=k.sim('KeyW',20);k.face(W);o.e=k.sim('KeyW',36);k.face(S);o.f=k.sim('KeyW',14);k.face(E);o.g=k.sim('KeyW',40);k.face(W);o.h=k.sim('KeyW',40);k.face(N);o.i=k.sim('KeyW',14);k.face(E);o.j=k.sim('KeyW',40);o.overflow=document.documentElement.scrollWidth;const bad=[];for(const e of document.querySelectorAll('button'))if(e.offsetParent&&e.offsetHeight<44)bad.push(e.textContent);o.small=bad;return JSON.stringify(o);}));
await p.evaluate(()=>__k.enter(__k.nav.rooms.find(r=>r.id==='130')));await p.waitForTimeout(500);await p.screenshot({path:'r/m_130.png'});
await p.evaluate(()=>document.querySelector('#roomsBtn').click());await p.waitForTimeout(300);await p.screenshot({path:'r/m_rooms.png'});
await p.evaluate(()=>{document.querySelector('#floors [data-f="1"]').click();document.querySelector('#mType').click();});await p.waitForTimeout(1500);await p.screenshot({path:'r/m_type.png'});await b.close();})().catch(e=>{console.log('FAIL',e.message);process.exit(1)})

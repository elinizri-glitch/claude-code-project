// A film goes up in parts of at most 30 MB. Every part is a playable mp4: the opening of the film, then the next stretch of it.
// Nothing is encoded again. All parts without the repeated opening (init bytes) give back the whole film: rounds/join.py
const MAX=30e6, STEP=4<<20;
export async function* parts(file){
  if(file.size<=MAX&&file.type==='video/mp4'){ yield {blob:file,init:0,done:1}; return; }
  const M=await import('https://cdn.jsdelivr.net/npm/mp4box@2.6.0/dist/mp4box.all.mjs');
  const f=M.createFile(); let bad=null, open=new Set(), out=[], init=null, total=0;
  f.onError=(m,t)=>{ bad=t||m; };
  f.onReady=info=>{ for(const t of [...info.videoTracks,...info.audioTracks]){ open.add(t.id); total+=t.nb_samples; f.setSegmentOptions(t.id,null,{nbSamples:1e9,nbSamplesPerFragment:200,sizePerSegment:t.video?6e6:4e5,rapAlignement:false}); }
    init=new Uint8Array(f.initializeSegmentation().buffer); f.start(); };
  f.onSegment=(id,_,b,n,last)=>{ out.push(new Uint8Array(b)); f.releaseUsedSamples(id,n); if(last) open.delete(id); };
  let pos=0, hold=[], size=0, still=0; const pack=()=>{ const p={blob:new Blob([init,...hold],{type:'video/mp4'}),init:init.length}; hold=[]; size=0; return p; };
  while(!init||open.size){
    if(pos>=file.size) throw new Error(init?'הסרטון נקטע באמצע':'זה לא קובץ MP4 שאפשר לקרוא');
    const b=await file.slice(pos,pos+STEP).arrayBuffer(); b.fileStart=pos; const next=f.appendBuffer(b); if(bad) throw new Error('לא הצלחתי לקרוא את הסרטון'); 
    const q=typeof next==='number'&&next>=0?next:pos+b.byteLength; still=q===pos?still+1:0; if(still>2) throw new Error('לא הצלחתי לקרוא את הסרטון'); pos=q;
    while(out.length){ const s=out.shift(); if(size&&init.length+size+s.length>MAX) yield {...pack(),done:Math.min(.99,pos/file.size)}; hold.push(s); size+=s.length; }
  }
  f.flush(); if(size) yield {...pack(),done:1};
}
// size, length and shape of the film, as far as this browser can open it
export const look=file=>new Promise(r=>{ const v=document.createElement('video'), u=URL.createObjectURL(file), end=x=>{ clearTimeout(t); URL.revokeObjectURL(u); v.removeAttribute('src'); r(x); }, t=setTimeout(()=>end(null),12000); v.preload='metadata'; v.muted=true; v.onloadedmetadata=()=>end(v.videoWidth?{w:v.videoWidth,h:v.videoHeight,s:v.duration}:null); v.onerror=()=>end(null); v.src=u; });

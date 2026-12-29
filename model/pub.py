# makes ../pub, the web version of ../site: the model travels as base64 JSON because some hosts serve .glb only as a download
import base64,json,os,re,shutil
os.makedirs('../pub',exist_ok=True)
for f in ['nav.json','thumb.jpg','film.js']+[f'light{i}.jpg' for i in range(4)]: shutil.copy('../site/'+f,'../pub/'+f)
json.dump({'glb':base64.b64encode(open('../site/model-s.glb','rb').read()).decode()},open('../pub/model.json','w'))
# every date that was filmed: status/<date>/, its model as JSON too
shutil.rmtree('../pub/status',ignore_errors=True)
if os.path.exists('../site/status'):
    shutil.copytree('../site/status','../pub/status')
    for r,_,fs in os.walk('../pub/status'):
        for f in fs:
            if f.endswith('.glb'): json.dump({'glb':base64.b64encode(open(f'{r}/{f}','rb').read()).decode()},open(f'{r}/{f[:-4]}.json','w')); os.remove(f'{r}/{f}')
s=open('../site/index.html').read()
for a,b in [(r'"model-s\.glb": \d+',f'"model.json": {os.path.getsize("../pub/model.json")}'),
            (re.escape("return new Blob(ch); }"),"const all=new Blob(ch); return u.endsWith('.json')?unpack(JSON.parse(await all.text()).glb):all; }"),
            (re.escape("const packed=async u=>"),"const unpack=b=>{ const t=atob(b), a=new Uint8Array(t.length); for(let i=0;i<t.length;i++) a[i]=t.charCodeAt(i); return new Blob([a]); };\nconst packed=async u=>"),
            (re.escape("blobs['model-s.glb']"),"blobs['model.json']"),
            (re.escape("get('model.glb')"),"get('model.json').then(async b=>unpack(JSON.parse(await b.text()).glb))")]:
    s,n=re.subn(a,lambda m:b,s); assert n==1,a
open('../pub/index.html','w').write(s)

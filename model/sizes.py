import os,re,json
d='../site/'; s=open(d+'index.html').read(); fs=[f for f in ['model-s.glb']+[f'light{i}.jpg' for i in range(4)] if os.path.exists(d+f)]
s=re.sub(r'/\*SIZES\*/.*?/\*END\*/','/*SIZES*/'+json.dumps({f:os.path.getsize(d+f) for f in fs})+'/*END*/',s); open(d+'index.html','w').write(s)

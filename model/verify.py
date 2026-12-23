import trimesh,json,numpy as np
from shapely.geometry import Polygon,box,LineString,MultiLineString
from shapely.ops import unary_union
from scipy.spatial import cKDTree
S=trimesh.load('kokis.glb',process=False)
def cut(names,z):   # plan section of the finished mesh at height z (cm), returns points along section lines in plan cm
    P=[]
    for n in names:
        g=S.geometry.get(n)
        gs=[v for k,v in S.geometry.items() if k==n or k.startswith(n+'_')]
        for m in gs:
            T=m.vertices[m.faces]; y=T[:,:,1]*100-z; k=(y.min(1)<0)&(y.max(1)>0)
            for t,d in zip(T[k],y[k]):
                q=[]
                for a,b in((0,1),(1,2),(2,0)):
                    if d[a]*d[b]<0: f=d[a]/(d[a]-d[b]); q.append(t[a]+(t[b]-t[a])*f)
                if len(q)==2: P.append([[p[0]*100+3955,-p[2]*100-900] for p in q])
    return np.array(P)
def pts(L,st=5):
    o=[]
    for a,b in L: n=max(1,int(np.hypot(*(np.array(b)-a))/st)); o+= [np.array(a)+(np.array(b)-a)*k/n for k in range(n+1)]
    return np.array(o)
for i in range(3):
    f=json.load(open(f'../work/f{i+1}.json')); dx=44 if i==2 else 0
    h=[Polygon([(x+dx,y) for x,y in p]).buffer(0) for q in f['hatch'] if q['layer']=='A-WLBH' for p in q['p'] if len(p)>2]
    h=unary_union([p for p in h if p.bounds[0]>1700 and p.bounds[2]<5900 and p.bounds[1]>-1900 and p.bounds[3]<100]); B=[]
    for g in h.geoms:
        c=np.array(g.exterior.coords); B+=[[a,b] for a,b in zip(c,c[1:])]
    A=pts(B); M=pts(cut([f'f{i}_walls'],i*384+130),2); d,_=cKDTree(M).query(A)
    print(f'floor {i}: {len(A)} plan wall points; model within 1 cm {np.mean(d<1.01):.3f}, within 5.1 cm (plaster/insulation line) {np.mean(d<5.2):.3f}, median {np.median(d):.2f} cm'); np.save(f'far{i}.npy',A[d>5.2])
Z=S.bounds; print('levels: top',round(Z[1][1]*100),'low',round(Z[0][1]*100))

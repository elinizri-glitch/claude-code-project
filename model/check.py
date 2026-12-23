import json
from data import *
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
for i,(W,O,dx) in enumerate(((W0,O0,0),(W1,O1,0),(W2,O2,44)),1):
    o=json.load(open(f'../work/f{i}.json')); h=[Polygon([(x+dx,y) for x,y in p]).buffer(0) for q in o['hatch'] if q['layer']=='A-WLBH' for p in q['p'] if len(p)>2]
    h=unary_union([p for p in h if p.bounds[0]>1700 and p.bounds[2]<5900 and p.bounds[1]>-1900 and p.bounds[3]<100])
    U=unary_union([box(*w[:4]) for w in W if len(w)<6 or w[5]==0]); cut=unary_union([box(*q['r']) for q in O]); V=U.difference(cut)
    miss=h.difference(V.buffer(1.5)); ex=V.difference(h.buffer(1.5))
    f=lambda G:[(tuple(round(v) for v in g.bounds),round(g.area)) for g in getattr(G,'geoms',[G]) if g.area>60]
    print(f'F{i} plan {h.area/1e4:.2f} m2 | model {V.area/1e4:.2f} | plan covered {h.intersection(V.buffer(.5)).area/h.area:.4f}'); print('  in plan, not in model',f(miss)); print('  in model, no hatch',f(ex))

import pymupdf,sys,math,json,pickle
from collections import defaultdict
n=sys.argv[1]; p=pymupdf.open(f'../src/{n}.pdf')[0]; R=p.rotation_matrix
L=defaultdict(list)
for x in p.get_drawings():
    c=x['fill'] or x['color'] or (); k=(x.get('layer') or '',tuple(round(v,2) for v in c))
    for it in x['items']:
        if it[0]=='l': pts=[it[1],it[2]]
        elif it[0]=='c': 
            a,b,cc,d=it[1:5]; pts=[]
            for t in (0,.25,.5,.75,1): pts.append(pymupdf.Point((1-t)**3*a.x+3*(1-t)**2*t*b.x+3*(1-t)*t*t*cc.x+t**3*d.x,(1-t)**3*a.y+3*(1-t)**2*t*b.y+3*(1-t)*t*t*cc.y+t**3*d.y))
        elif it[0]=='re': r=it[1]; pts=[r.tl,r.tr,r.br,r.bl,r.tl]
        elif it[0]=='qu': q=it[1]; pts=[q.ul,q.ur,q.lr,q.ll,q.ul]
        else: continue
        pts=[q*R for q in pts]; L[k].append([(q.x,q.y) for q in pts])
pickle.dump(dict(L),open(f'land_{n}.pkl','wb'))
# angle
w=[l for k,v in L.items() if k[0].endswith('|A-WLB') for l in v]
import collections
A=collections.Counter()
for l in w:
    dx,dy=l[-1][0]-l[0][0],l[-1][1]-l[0][1]; d=math.hypot(dx,dy)
    if d>20: A[round(math.degrees(math.atan2(-dy,dx))%90,2)]+=d
print(n,A.most_common(4)); xs=[q[0] for l in w for q in l]; ys=[q[1] for l in w for q in l]; print(min(xs),max(xs),min(ys),max(ys),len(w))
for k,v in sorted(L.items(),key=lambda t:-len(t[1])):
    if k[0].startswith(('NRA_','00','NRA-','$0$')) and '|' not in k[0] and len(v)>15: print('  ',len(v),k)

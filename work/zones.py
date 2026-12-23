import pickle,json,math,sys,numpy as np,cv2
n,fi=sys.argv[1],sys.argv[2]; L=pickle.load(open(f'land_{n}.pkl','rb')); f=json.load(open(f'f{fi}.json'))
K=100/2.8346/1.0/ (100/100)  # cm per pt at 1:100
K=1/0.28346; a=math.radians(-3.05); ca,sa=math.cos(a),math.sin(a)
def T0(q): x,y=q[0]*K,-q[1]*K; return (x*ca-y*sa,x*sa+y*ca)
import re
def pick(sfx): return [ [T0(q) for q in l] for k,v in L.items() if k[0].endswith(sfx) for l in v]
from scipy.spatial import cKDTree
src=np.array([q for l in pick('|A-WLB') for q in l]); ox=44 if fi=='3' else 0
dst=np.array([[s[i]+ox,s[i+1]] for s in f['lines']['A-WLB'] if min(s[0],s[2])>1700 and max(s[0],s[2])<6000 and -1950<min(s[1],s[3]) and max(s[1],s[3])<150 for i in(0,2)])
t=np.array([np.median([src[:,0].max(),]),0]); t=np.array([dst[:,0].max()-src[:,0].max(),dst[:,1].max()-src[:,1].max()])
tr=cKDTree(dst)
best=None
for dx in range(-150,151,10):
    for dy in range(-150,151,10):
        d,_=tr.query(src+t+[dx,dy],distance_upper_bound=15); s=np.isfinite(d).sum()
        if best is None or s>best[0]: best=(s,dx,dy)
t=t+[best[1],best[2]]
for _ in range(20):
    d,i=tr.query(src+t,distance_upper_bound=12); ok=np.isfinite(d); t=t+np.median(dst[i[ok]]-(src[ok]+t),axis=0)
print(n,'match',ok.mean(),'median err',np.median(d[ok]),t)
T=lambda q:(T0(q)[0]+t[0],T0(q)[1]+t[1])
pickle.dump((K,a,t),open(f'T_{n}.pkl','wb'))
X0,Y0,X1,Y1=(-1200,-3800,8800,900) if n=='N1' else (2000,-1900,5900,100); S=2.
W,H=int((X1-X0)/S),int((Y1-Y0)/S)
G={'lightblue':('NRA_HOLEM',(0.48,0.69,0.87)),'pink':('NRA_HOLEM',(0.87,0.7,0.83)),'darkblue':('NRA_HOLEM',(0.06,0.34,0.54)),'yellow':('NRA_HOLEM',(0.9,0.91,0.47)),'deck':('NRA_HATCH_DECK',(0.72,0.54,0.36)),'green':('NRA_ZIM',(0.51,0.59,0.13)),'sand':('NRA_SEND',(0.5,0.44,0.24)),'grass':('NRA_HATCH_GRASS',(0.36,0.72,0.0)),'earth':('NRA_HATCH2',(1.0,.92,.73)),
'pave':('NRA_HATCH_0.09',(0,0,0)),'aux':('00-hatch-rizuf',(0,0,0)),'bench':('00-safsal',(0.72,0.54,0.36)),'conc':('NRA_P_CONCRETE HATCH',(0,0,1.0)),'betonH':('NRA_HATCH_BETON',(0,0,1.0)),'egan':('NRA_P_EGAN',(0,0,0)),'maake':('NRA_MAAKE',(.87,.5,1.0)),'trunk':('NRA_Trunks',(0,0,0)),'tree':('NRA_TREE_KAYAM',(0,0,0)),'play':('NRA_PLAY',(0,0,0)),'furn':('NRA_Furn',(0,0,0)),'furn2':('NRA_FURNITURE',(0,0,0)),'gras2':('NRA_HATCH_GRASS',(0,0,0))}
out={}
vis=np.full((H,W,3),255,np.uint8)
C={'lightblue':(222,176,122),'pink':(212,178,222),'darkblue':(138,87,15),'yellow':(120,232,230),'deck':(92,138,184),'green':(33,150,130),'sand':(61,112,128),'grass':(0,184,92),'earth':(186,235,255),'pave':(190,190,190),'aux':(120,120,120),'bench':(40,80,160),'conc':(255,0,0),'betonH':(255,80,80),'egan':(0,0,0),'maake':(255,0,255),'tree':(0,100,0),'play':(0,0,200),'furn':(0,120,200),'furn2':(0,60,120),'trunk':(20,60,90),'gras2':(100,200,100)}
for g,k in G.items():
    ls=[[T(q) for q in l] for l in L.get(k,[])+L.get(('$0$'+k[0],k[1]),[])]
    out[g]=ls
    m=np.zeros((H,W),np.uint8)
    for l in ls:
        P=np.array([[(x-X0)/S,(Y1-y)/S] for x,y in l]).round().astype(int); cv2.polylines(m,[P.reshape(-1,1,2)],False,255,1)
    if g in('lightblue','pink','darkblue','yellow','deck','green','sand','earth','grass'):
        kk=9 if g!='green' else 15; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kk*2+1,)*2)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
    vis[m>0]=C[g]
for l in pick('|A-WLB'):
    P=np.array([[(x+t[0]-X0)/S,(Y1-y-t[1])/S] for x,y in l]).round().astype(int); cv2.polylines(vis,[P.reshape(-1,1,2)],False,(0,0,0),2)
cv2.imwrite(f'zone_{n}.png',cv2.resize(vis,None,fx=.5 if n=='N1' else 1,fy=.5 if n=='N1' else 1,interpolation=cv2.INTER_AREA)); pickle.dump(out,open(f'z_{n}.pkl','wb'))

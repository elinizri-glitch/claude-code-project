import numpy as np,cv2,json,os
from data import *
EM=2.6
import pyoidn,pickle
PK=pickle.load(open('final_probes.pkl','rb')); CH=PK['charts']
AMB=.3
def probes(X,L):   # light samples for thin parts; a sample that landed inside a solid borrows from the nearest open one
    from scipy.spatial import cKDTree
    P=np.array([c for c,_ in L]); V=np.array([[X[y:y+3,x+3*k:x+3*k+3].reshape(-1,3).mean(0) for k in range(6)] for _,(x,y) in L]); lum=V.mean(2); good=(lum.mean(1)>.06)&(lum.min(1)>.004)
    t=cKDTree(P[good]*[1,1,2]); d,i=t.query(P*[1,1,2],k=4); w=1/(d+15)**2; Vg=(V[good][i]*w[...,None,None]).sum(1)/w.sum(1)[:,None,None]; V=np.where(good[:,None,None],.6*V+.4*Vg,Vg); V=np.maximum(V,.3*V.mean(1,keepdims=True))
    for (_,(x,y)),v in zip(L,V):
        for k in range(6): X[y:y+3,x+3*k:x+3*k+3]=v[k]
    print('probes repaired',int((~good).sum()),'of',len(L))
def fill(X,ok):
    from scipy.ndimage import distance_transform_edt as E
    i=E(~ok,return_distances=False,return_indices=True); return X[i[0],i[1]]
def one(X,w,h,x,y,cov=0):   # each surface filtered on its own, so light never leaks between unrelated surfaces
    C=X[y+1:y+h-1,x+1:x+w-1].copy(); L=C.mean(2); ok=L>1e-5
    if np.percentile(L,90)<.035: return 1   # sealed voids (above ceilings, inside shafts), only seen in cut-away views
    if cov: ok[:int(np.ceil(cov*len(ok)))+1]=False
    ok&=L>.16*np.percentile(L,85)   # texels hidden behind furniture must not bleed into the visible part
    if not ok.all(): C=fill(C,ok)
    s=min(C.shape[:2]); p=20
    if s>=5:
        med=np.dstack([cv2.medianBlur(C[...,c],3) for c in range(3)]); hot=C.mean(2)>2.5*med.mean(2)+.02; C[hot]=med[hot]
    Q=np.pad(C,((p,p),(p,p),(0,0)),'edge')
    if s>=12: Q=cv2.GaussianBlur(pyoidn.denoise(np.ascontiguousarray(Q),filter_type='RTLightmap'),(0,0),1. if Q.mean()>.14 else 3.)
    else:
        k=lambda n:2.6 if n>=12 else 1.4
        Q=cv2.GaussianBlur(Q,(0,0),sigmaX=k(C.shape[1]),sigmaY=k(C.shape[0]))
    X[y:y+h,x:x+w]=np.maximum(Q[p-1:-p+1,p-1:-p+1],.02); return 0
for a in range(4):
    f=f'lm{a}.npy'
    if not os.path.exists(f): continue
    X=np.load(f).astype(np.float32); X=np.nan_to_num(X); lum=X.mean(2); m=(lum>1e-6).astype(np.float32)
    probes(X,PK['probes'][a])
    cv={tuple(q):f for b,q,f in PK['cover'] if b==a}; K=np.array(PK['keys'][a],float); lo,hi,nn=K[:,:3]/5,K[:,3:6]/5,K[:,6:9]/2; void=np.array([one(X,*q,cv.get(tuple(q),0)) for q in CH[a]],bool); g=np.where(~void)[0]; near=0
    for v in np.where(void)[0]:   # surfaces with no measured light: continue from the same wall next to them, else a neutral level
        w,h,x,y=CH[a][v]; same=g[(np.abs(nn[g]-nn[v]).max(1)<.01)]; gap=np.maximum(np.maximum(lo[same]-hi[v],lo[v]-hi[same]),0).max(1) if len(same) else np.array([99]); 
        off=np.abs(((lo[same]+hi[same]-lo[v]-hi[v])/2*nn[v]).sum(1)) if len(same) else np.array([99]); ok=(gap<45)&(off<4); c=AMB*np.array([1,.985,.96])
        if ok.any(): u=same[ok][np.argmin(gap[ok])]; W,H,x2,y2=CH[a][u]; c=np.median(X[y2:y2+H,x2:x2+W].reshape(-1,3),0); near+=1
        X[y:y+h,x:x+w]=c
    print('void',int(void.sum()),'continued',near)
    X=.36*np.power(np.maximum(X,1e-5)/.36,.68)
    v=np.clip(X/EM,0,1); s=np.where(v<=.0031308,v*12.92,1.055*np.power(np.maximum(v,1e-9),1/2.4)-.055); s=s*255+np.random.default_rng(a).uniform(-.5,.5,s.shape); cv2.imwrite(f'../site/light{a}.jpg',np.clip(s,0,255).astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,93,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111]); print(a,round(float(np.percentile(lum[lum>1e-6],50)),3),round(float(np.percentile(lum[lum>1e-6],99)),2),os.path.getsize(f'../site/light{a}.jpg')//1024,'KB')
# navigation data: solid grids (10 cm), rooms
X0,Y0,NX,NY=2100,-1830,372,186; nav=dict(x0=X0,y0=Y0,nx=NX,ny=NY,floors=[],rooms=[])
import base64
FL=[(W0,O0,R0),(W1,O1,R1),(W2,O2,R2)]; COL={0:[(2164,-1765),(2164,-1195),(2619,-1765),(2164,-770),(2164,-40),(5744,-1765)],1:[(2164,-1765),(2164,-1195),(2619,-1765),(2619,-1195),(3404,-1765),(5744,-1765),(5744,-1195),(5744,-770),(5744,-35)],2:[]}
xs=X0+5+10*np.arange(NX); ys=Y0+5+10*np.arange(NY); gx,gy=np.meshgrid(xs,ys)
for i,(W,O,R) in enumerate(FL):
    s=np.zeros((NY,NX),bool); 
    for w in W:
        if len(w)>6 and w[5]>150: continue
        s|=(gx>=w[0]-4)&(gx<=w[2]+4)&(gy>=w[1]-4)&(gy<=w[3]+4)
    for o in O:
        if o['z'][0]==0: r=o['r']; s&=~((gx>r[0])&(gx<r[2])&(gy>r[1])&(gy<r[3]))
    for x,y in COL[i]: s|=(gx-x)**2+(gy-y)**2<24**2
    if i==1: s|=((gx<2158)&(gx>2120)&(gy<-820))|((gy<-1770)&(gx<4030))|((gy<-1770)&(gx>4970))|((gx>5748))|((gy>-30)&(gx>5070))
    if i==2:
        for x0,y0,x1,y1 in((2199,-1730,2574,-1010),(5309,-1730,5709,-1010)): s|=(gx>x0-14)&(gx<x1+14)&(gy>y0-14)&(gy<y1+14)
    if i: s|=(gx>3645)&(gx<3895)&(gy>-660)&(gy<-640)
    s|=(gx>3565)&(gx<3896)&(gy>-822)&(gy<-798)
    s|=(gx>4069)&(gx<4244)&(gy>-860)&(gy<-652)
    nav['floors'].append(dict(z=i*3.84,grid=base64.b64encode(np.packbits(s).tobytes()).decode(),walls=[list(map(round,w[:4])) for w in W if len(w)<=6 or w[5]<10]))
NM={'101':'אולם כניסה','102':'הנהלה','103':'מחסן כללי','104':'שירותים נגישים','105':'מבואה','106':'כניסה אחורית','107':'חדר חשמל','108':'יציאת מילוט','120':'כיתת גן','121':'מטבחון','122':'שירותי ילדים','123':'מחסן','124':'ממ״מ 1 / חדר עזר','130':'כיתת גן','131':'מטבחון','132':'שירותי ילדים','133':'מחסן','134':'ממ״מ 2 / חדר עזר','201':'מבואה','202':'ממ״מ / חדר עזר','220':'כיתת גן','221':'מטבחון','222':'שירותי ילדים','223':'מחסן','230':'כיתת גן','231':'מטבחון','232':'שירותי ילדים','233':'מחסן','241':'מרפסת־חצר','242':'מרפסת־חצר','301':'מבואה','302':'ממ״מ / חדר עזר','320':'כיתת גן','321':'מטבחון','322':'שירותי ילדים','323':'מחסן','330':'כיתת גן','331':'מטבחון','332':'שירותי ילדים','333':'מחסן','340':'מרפסת־חצר'}
# viewpoint [x,y] and look-at [x,y] per room
VP={'101':(3560,-1660,4300,-1150),'102':(4640,-1540,4850,-1720),'103':(4650,-1090,4800,-680),'104':(4790,-1190,4920,-1290),'105':(4800,-560,3500,-500),'106':(4050,-330,4050,-60),'107':(4300,-180,4180,-300),'108':(4900,-1400,4600,-1400),'120':(3300,-560,2700,-200),'121':(2920,-950,2700,-790),'122':(3090,-870,3060,-1180),'123':(2930,-1080,2640,-1140),'124':(3520,-300,3880,-80),'130':(5040,-660,5650,-1080),'131':(5330,-500,5700,-560),'132':(5290,-350,5480,-70),'133':(5010,-130,5320,-80),'134':(4420,-60,4750,-300),'201':(3340,-560,4400,-480),'202':(3510,-300,4400,-80),'220':(3230,-690,2650,-200),'221':(2370,-480,2540,-700),'222':(2470,-340,2180,-320),'223':(2300,-480,2170,-720),'230':(4120,-1340,4850,-900),'231':(4520,-1580,4850,-1440),'232':(4420,-1470,4380,-1750),'233':(4540,-1660,4850,-1770),'241':(2300,-1000,3700,-1450),'242':(4600,-690,5600,-300),'301':(3340,-560,4450,-480),'302':(3510,-300,4300,-80),'320':(3230,-690,2650,-200),'321':(2370,-480,2540,-700),'322':(2470,-340,2180,-320),'323':(2290,-480,2170,-720),'330':(4640,-690,5250,-200),'331':(5520,-480,5350,-700),'332':(5430,-340,5700,-320),'333':(5620,-480,5740,-720),'340':(2700,-880,4400,-1400)}
from shapely.geometry import box; from shapely.ops import unary_union
for i,(W,O,R) in enumerate(FL):
    for k,n in NM.items():
        if k in R:
            U=unary_union([box(*q) for q in R[k][3]]); p=U.representative_point() if not U.contains(U.centroid) else U.centroid; big=max(R[k][3],key=lambda q:(q[2]-q[0])*(q[3]-q[1])); c=((big[0]+big[2])/2,(big[1]+big[3])/2)
            nav['rooms'].append(dict(id=k,n=n,f=i,c=[round(v) for v in c],v=VP[k],r=[list(map(round,q)) for q in R[k][3]],cls=R[k][1] or ''))
json.dump(nav,open('../site/nav.json','w'),ensure_ascii=False,separators=(',',':')); print('nav',os.path.getsize('../site/nav.json')//1024,'KB',len(nav['rooms']),'rooms')
# each viewpoint must be free of walls
for r in nav['rooms']:
    s=np.unpackbits(np.frombuffer(base64.b64decode(nav['floors'][r['f']]['grid']),np.uint8))[:NX*NY].reshape(NY,NX); x,y=r['v'][:2]
    if s[int((y-Y0)//10),int((x-X0)//10)]: print('blocked view',r['id'])

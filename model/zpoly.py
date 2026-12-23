import pickle,cv2,numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
out={}
for n,(X0,Y0,X1,Y1) in {'N1':(-1200,-3800,8800,900),'N2':(2000,-1900,5900,100),'N3':(2000,-1900,5900,100)}.items():
    z=pickle.load(open(f'../work/z_{n}.pkl','rb')); S=2.; W,H=int((X1-X0)/S),int((Y1-Y0)/S); M={}
    for g in('lightblue','pink','darkblue','yellow','deck','green','sand','conc'):
        m=np.zeros((H,W),np.uint8)
        for l in z[g]:
            P=np.array([[(x-X0)/S,(Y1-y)/S] for x,y in l]).round().astype(int); cv2.polylines(m,[P.reshape(-1,1,2)],False,255,1)
        kk={'green':15,'conc':5}.get(g,9); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kk*2+1,)*2)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3) if g=='conc' else (7,7),np.uint8))
        if g=='yellow': m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
        M[g]=m
    for g,m in M.items():
        cs,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); P=[]
        for i,c in enumerate(cs):
            if h[0][i][3]>=0 or len(c)<8: continue
            f=lambda c:[(X0+S*(p[0][0]+.5),Y1-S*(p[0][1]+.5)) for p in cv2.approxPolyDP(c,.9,True)]
            ho=[]; j=h[0][i][2]
            while j>=0:
                if cv2.contourArea(cs[j])>40: ho.append(f(cs[j]))
                j=h[0][j][0]
            e=f(c)
            if len(e)>2: 
                q=Polygon(e,[k for k in ho if len(k)>2]).buffer(0); 
                if q.area>1500: P.append(q)
        out[n,g]=unary_union(P); print(n,g,len(P),round(out[n,g].area/1e4,1),'m2')
pickle.dump(out,open('zpoly.pkl','wb'))

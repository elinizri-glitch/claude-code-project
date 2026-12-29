"a plain passenger car, metres, nose toward +x, wheels on z=0. no marks, no plates"
import numpy as np
def car(K,m,x,y,z,head,L=4.4,W=1.82,H=1.62,suv=True):
    a=np.radians(90-head); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); put=lambda T:np.asarray(T,float).reshape(-1,3,3)@R.T+np.array([x,y,z])
    k=H/1.62; S=[(0.,.38,.74,.75,.62,.50),(.10,.27,.86,.88,.82,.62),(.35,.22,.94,.97,.88,.70),(.95,.21,1.00,1.03,.90,.74),(1.28,.21,1.04,1.07,.91,.75),(1.62,.21,1.05,1.36,.91,.67),(1.98,.21,1.05,1.57,.91,.62),(2.40,.21,1.05,1.62,.91,.62),(2.52,.21,1.05,1.62,.91,.62),(3.30,.21,1.07,1.60,.91,.61),(3.42,.21,1.07,1.59,.91,.60),(3.95,.22,1.09,1.52,.90,.57),(4.22,.25,1.09,1.20,.87,.60),(4.36,.30,.98,1.00,.80,.62),(4.40,.42,.80,.82,.70,.55)]
    s=L/4.4; ring=[]
    for X,zb,zs,zr,w,wr in S:
        zs,zr=zs*k,zr*k; hw=W/2/.91; w*=hw; wr*=hw; ring.append([(X*s,q[0],q[1]) for q in((0,zb),(w*.86,zb),(w*.985,zb+.16),(w,(zb+zs)/2+.06),(w*.965,zs-.03),(w*.93,zs),(wr+.035,zr-.10 if zr-zs>.25 else zs+(zr-zs)*.6),(wr*.86,zr-.015),(0,zr))])
    G=np.array(ring); G[...,0]=L/2-G[...,0]; B,D=[],[]
    for i in range(len(S)-1):
        for j in range(8):
            q=[G[i,j],G[i+1,j],G[i+1,j+1],G[i,j+1]]; gl=False
            if j==5: gl=4<=i<=11 and i not in(7,9) and not(i==4)
            if j in(6,7): gl=i in(4,5) or i==11
            T=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]; M=[[p*[1,-1,1] for p in t[::-1]] for t in T]; (D if gl else B).extend(T+M)
    B=np.array(B); D=np.array(D); K.tri(m,put(B)); K.tri('carglass',put(D)); 
    for e in(0,-1):
        for j in range(0,8):
            p,q=G[e,j],G[e,j+1]; t=np.array([[p,q,q*[1,-1,1]],[p,q*[1,-1,1],p*[1,-1,1]]]); K.tri(m,put(t if e else t[:,::-1]))
    r=.335*k; hub=.2*k
    for X in(.82*s,3.45*s):
        for sg in(-1,1):
            cx=L/2-X; n=20; t=np.arange(n+1)*2*np.pi/n; yo=sg*(W/2+.004); yi=sg*(W/2-.2); C=lambda q,rr,yy:(cx+rr*np.cos(q),yy,r+rr*np.sin(q)); T=[];H_=[];A=[]
            for i in range(n):
                T+=[[C(t[i],r,yo),C(t[i+1],r,yo),C(t[i+1],r,yi)],[C(t[i],r,yo),C(t[i+1],r,yi),C(t[i],r,yi)],[C(t[i],r,yo),C(t[i],hub,yo+sg*.004),C(t[i+1],hub,yo+sg*.004)],[C(t[i],r,yo),C(t[i+1],hub,yo+sg*.004),C(t[i+1],r,yo)]]; H_+=[[C(t[i],hub,yo+sg*.006),(cx,yo-sg*.02,r),C(t[i+1],hub,yo+sg*.006)]]
                if np.sin(t[i])>-.55: A+=[[C(t[i],r+.075,yo-sg*.012),C(t[i+1],r+.075,yo-sg*.012),(cx,yo-sg*.012,r)]]
            K.tri('tyre',put(T)); K.tri('hub',put(H_)); K.tri('tyre',put(A))
    for sg in(-1,1): K.box('carlamp',0,0,0,1,1,1) if 0 else None
    lamp=lambda X0,X1,y0,y1,z0,z1,mm:[K.tri(mm,put(np.array([[(X0,sg*y0,z0),(X1,sg*y1,z0),(X1,sg*y1,z1)],[(X0,sg*y0,z0),(X1,sg*y1,z1),(X0,sg*y0,z1)]]))) for sg in(-1,1)]
    lamp(L/2-.075*s,L/2-.33*s,.60,.845,.70*k,.84*k,'carlamp'); lamp(-L/2+.02*s,-L/2+.17*s,.60,.82,.80*k,.98*k,'taillamp')

"small geometry kit in metres. L = surfaces with a place of their own in the light picture, V = thin things that carry their light in the corners"
import numpy as np, math
from collections import defaultdict
MAT={}
def mat(n,color=(1,1,1),tex=None,rough=.85,metal=0.,alpha=False): MAT[n]=dict(color=tuple(color),tex=tex,rough=rough,metal=metal,alpha=alpha)
def srgb(r,g,b): c=np.array([r,g,b])/255.; return tuple(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))
class Kit:
    def __init__(s): s.L=[]; s.V=defaultdict(list); s.g='s'      # g: s = the site itself, n = neighbour houses, b = backdrop, c = caps shown when the houses are cut
    # ---- surfaces with a light picture
    def quad(s,m,a,b,c,d,uv=None,den=9.,grid=None):
        "a b c d around the surface; uv of a and c as a box (u0,v0,u1,v1), v downwards from the top of the picture"
        a,b,c,d=[np.array(p,float) for p in(a,b,c,d)]; w=(np.linalg.norm(b-a)+np.linalg.norm(c-d))/2; h=(np.linalg.norm(d-a)+np.linalg.norm(c-b))/2; nx,ny=grid or (1,1); U,V=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1)); P=((1-U)*(1-V))[...,None]*a+(U*(1-V))[...,None]*b+(U*V)[...,None]*c+((1-U)*V)[...,None]*d
        u0,v0,u1,v1=uv or (0,1,1,0); s.L.append(dict(m=m,g=s.g,P=P,uv0=np.dstack([u0+(u1-u0)*U,v0+(v1-v0)*V]),uv1=np.dstack([U,V]),w=w,h=h,den=den))
    def net(s,m,P,uv0,w,h,den): ny,nx=P.shape[:2]; U,V=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny)); s.L.append(dict(m=m,g=s.g,P=P,uv0=uv0,uv1=np.dstack([U,V]),w=w,h=h,den=den))
    def wall(s,m,p,q,z0,z1,t=.06,den=9.,uv=None,cap=True,zq=None):
        "upright panel from p to q (plan), thickness t, both faces; zq = (z0,z1) at q"
        p,q=np.array(p,float),np.array(q,float); d=(q-p)/np.linalg.norm(q-p); n=np.array([d[1],-d[0]])*t/2; zq=zq or (z0,z1)
        for sg in(1,-1):
            a,b=(p,q) if sg>0 else (q,p); za,zb=((z0,z1),zq) if sg>0 else (zq,(z0,z1)); s.quad(m,(*(a+n*sg),za[0]),(*(b+n*sg),zb[0]),(*(b+n*sg),zb[1]),(*(a+n*sg),za[1]),uv,den)
        if cap:
            s.tri(m,[[(*(p+n),z1),(*(q+n),zq[1]),(*(q-n),zq[1])],[(*(p+n),z1),(*(q-n),zq[1]),(*(p-n),z1)]])
            for e,z in((p,(z0,z1)),(q,zq)): s.tri(m,[[(*(e+n),z[0]),(*(e+n),z[1]),(*(e-n),z[1])],[(*(e+n),z[0]),(*(e-n),z[1]),(*(e-n),z[0])]])
    def slab(s,m,c4,t,den=9.):
        "flat or leaning sheet given by its four corners, thickness t away from its normal"
        a,b,c,d=[np.array(p,float) for p in c4]; n=np.cross(b-a,d-a); n/=np.linalg.norm(n); s.quad(m,a,b,c,d,den=den); a2,b2,c2,d2=[p-n*t for p in(a,b,c,d)]; s.quad(m,b2,a2,d2,c2,den=den*.6)
        for p,q,p2,q2 in((a,b,a2,b2),(b,c,b2,c2),(c,d,c2,d2),(d,a,d2,a2)): s.tri(m,[[p,p2,q2],[p,q2,q]])
    # ---- thin things
    def tri(s,m,T,uv=None):
        T=np.asarray(T,float).reshape(-1,3,3); s.V[s.g,m].append((T,np.zeros((len(T),3,2)) if uv is None else np.asarray(uv,float).reshape(-1,3,2)))
    def box(s,m,x0,y0,z0,x1,y1,z1,rot=0.,sub=0,jit=None):
        "box around its middle turned by rot degrees; sub = how many times each side is halved"
        c=np.array([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); e=np.array([x1-x0,y1-y0,z1-z0])/2; a=math.radians(rot); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); F=[]; k=2**sub; t=np.linspace(-1,1,k+1)
        for ax in range(3):
            for sg in(-1,1):
                i,j=[(1,2),(2,0),(0,1)][ax]
                for u0,u1 in zip(t,t[1:]):
                    for v0,v1 in zip(t,t[1:]):
                        q=np.zeros((4,3)); q[:,ax]=sg; q[:,i]=[u0,u1,u1,u0]; q[:,j]=[v0,v0,v1,v1]; q=q if sg>0 else q[::-1]; F+=[q[[0,1,2]],q[[0,2,3]]]
        F=np.array(F); 
        if jit is not None: F=jit(F)
        s.tri(m,(F*e)@R.T+c)
    def tube(s,m,P,r,n=6,cap=True):
        P=[np.array(p,float) for p in P]; T=[]; t=np.arange(n)*2*np.pi/n
        for a,b in zip(P,P[1:]):
            d=b-a; L=np.linalg.norm(d)
            if L<1e-6: continue
            d/=L; u=np.cross(d,[0,0,1.]); u=np.array([1.,0,0]) if np.linalg.norm(u)<1e-3 else u/np.linalg.norm(u); v=np.cross(u,d); R=[r*(np.cos(q)*u+np.sin(q)*v) for q in t]
            for i in range(n): j=(i+1)%n; T+=[[a+R[j],a+R[i],b+R[i]],[a+R[j],b+R[i],b+R[j]]]
        if cap:
            for i in range(1,n-1): T+=[[b+R[0],b+R[i],b+R[i+1]],[P[0]+R[0]*0+R[0],P[0]+R[i+1],P[0]+R[i]]]
        s.tri(m,T)
    def cyl(s,m,x,y,z0,z1,r,n=16): s.tube(m,[(x,y,z0),(x,y,z1)],r,n)
def pack(L,A):
    "places for all light pictures on one sheet of A pixels. returns the factor on the density"
    k=float(__import__("os").environ.get("LMK",2.2))
    while True:
        for q in L: q['px']=(max(3,int(round(q['w']*q['den']*k)))+2,max(3,int(round(q['h']*q['den']*k)))+2)
        x=y=row=0; ok=True
        for q in sorted(L,key=lambda q:-q['px'][1]):
            w,h=q['px']
            if w>A: ok=False; break
            if x+w>A: x=0;y+=row;row=0
            q['at']=(x,y); x+=w; row=max(row,h)
        if ok and y+row<=A: print('light sheet',A,'surfaces',len(L),'filled to',y+row,'density x%.2f'%k); return k
        k*=.96

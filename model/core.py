import pickle, numpy as np, json, struct, math
from collections import defaultdict
from shapely.geometry import Polygon, box as sbox, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import mapbox_earcut as ec
SW=json.load(open('swatches.json')); C0=np.array([3955.,-900.,0.])
def hx(s): return [int(s[i:i+2],16) for i in(1,3,5)]
MAT={}
def mat(n,color=None,tex=None,size=1.,rough=.8,metal=0.,nrm=None,ns=1.,alpha=None,mode=None,emit=None): MAT[n]=dict(color=color,tex=tex,size=size if isinstance(size,tuple) else (size,size),rough=rough,metal=metal,nrm=nrm,ns=ns,alpha=alpha,mode=mode,emit=emit)
def lin(c): c=np.array(c)/255.; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
class Buf:
    def __init__(s): s.d=defaultdict(list)
    def tri(s,m,T,uv=None):
        T=np.asarray(T,float).reshape(-1,3,3)
        if len(T)==0: return
        n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(n,axis=1); k=a>1e-6; T,n,a=T[k],n[k],a[k]
        if len(T)==0: return
        n=n/a[:,None]
        if uv is None:
            w,h=MAT[m]['size']; uv=np.zeros((len(T),3,2)); f=abs(n[:,2])>.7
            uv[f]=T[f][:,:,:2]
            t=np.stack([-n[:,1],n[:,0]],1); L=np.linalg.norm(t,axis=1); L[L==0]=1; t/=L[:,None]
            # consistent sign so texture does not mirror between facing walls
            uv[~f,:,0]=np.einsum('ijk,ik->ij',T[~f][:,:,:2],t[~f]); uv[~f,:,1]=T[~f][:,:,2]
            uv=uv/100/np.array([w,h])
        else: uv=np.asarray(uv,float).reshape(-1,3,2)[k]
        s.d[m].append((T,np.repeat(n[:,None],3,1),uv))
    def quad(s,m,a,b,c,d,uv=None): s.tri(m,[[a,b,c],[a,c,d]],None if uv is None else [[uv[0],uv[1],uv[2]],[uv[0],uv[2],uv[3]]])
    def box(s,m,x0,y0,z0,x1,y1,z1,skip=''):
        x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1)); p=lambda i,j,k:(x1 if i else x0,y1 if j else y0,z1 if k else z0)
        F={'b':(p(0,0,0),p(0,1,0),p(1,1,0),p(1,0,0)),'t':(p(0,0,1),p(1,0,1),p(1,1,1),p(0,1,1)),'s':(p(0,0,0),p(1,0,0),p(1,0,1),p(0,0,1)),'n':(p(1,1,0),p(0,1,0),p(0,1,1),p(1,1,1)),'w':(p(0,1,0),p(0,0,0),p(0,0,1),p(0,1,1)),'e':(p(1,0,0),p(1,1,0),p(1,1,1),p(1,0,1))}
        for k,q in F.items():
            if k not in skip: s.quad(m,*q)
    def obox(s,m,cx,cy,ang,lx,ly,z0,z1):   # oriented box
        ca,sa=math.cos(ang),math.sin(ang); P=[(cx+u*ca-v*sa,cy+u*sa+v*ca) for u,v in((-lx/2,-ly/2),(lx/2,-ly/2),(lx/2,ly/2),(-lx/2,ly/2))]; s.prism({'side':m,'top':m,'bot':m},Polygon(P),z0,z1)
    def flat(s,m,poly,z,up=True):
        for g in polys(poly):
            V,I=earcut(g); T=np.c_[V[I.reshape(-1)],np.full(I.size,z)].reshape(-1,3,3)
            nz=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,2]; w=(nz>0)!=up; T[w]=T[w][:,::-1]; s.tri(m,T)
    def prism(s,ms,poly,z0,z1):
        if isinstance(ms,str): ms={'side':ms,'top':ms,'bot':ms}
        for g in polys(poly):
            if ms.get('top'): s.flat(ms['top'],g,z1)
            if ms.get('bot'): s.flat(ms['bot'],g,z0,False)
            if ms.get('side'):
                for ir,r in enumerate([g.exterior,*g.interiors]):
                    c=np.array(r.coords)[:,:2]
                    if (ir==0)!=r.is_ccw: c=c[::-1]
                    for a,b in zip(c,c[1:]): s.quad(ms['side'],(*a,z0),(*b,z0),(*b,z1),(*a,z1))
    def cyl(s,m,x,y,r,z0,z1,n=24,cap=True,r1=None):
        r1=r if r1 is None else r1; t=np.linspace(0,2*np.pi,n+1); c,sn=np.cos(t),np.sin(t)
        for i in range(n): s.quad(m,(x+r*c[i],y+r*sn[i],z0),(x+r*c[i+1],y+r*sn[i+1],z0),(x+r1*c[i+1],y+r1*sn[i+1],z1),(x+r1*c[i],y+r1*sn[i],z1))
        if cap:
            for i in range(n): s.tri(m,[[(x,y,z1),(x+r1*c[i],y+r1*sn[i],z1),(x+r1*c[i+1],y+r1*sn[i+1],z1)]]); 
    def tube(s,m,P,r,n=8):
        P=[np.array(p,float) for p in P]
        for a,b in zip(P,P[1:]):
            d=b-a; L=np.linalg.norm(d)
            if L<1e-6: continue
            d/=L; u=np.cross(d,[0,0,1.]); u=np.array([1.,0,0]) if np.linalg.norm(u)<1e-3 else u/np.linalg.norm(u); v=np.cross(u,d); t=np.linspace(0,2*np.pi,n+1); R=[r*(np.cos(q)*u+np.sin(q)*v) for q in t]
            for i in range(n): s.quad(m,a+R[i+1],a+R[i],b+R[i],b+R[i+1])
    def beam(s,m,a,b,w,h):  # rectangular bar between points, w horizontal, h vertical-ish
        a,b=np.array(a,float),np.array(b,float); d=b-a; d/=np.linalg.norm(d); u=np.cross(d,[0,0,1.]); u=np.array([1.,0,0]) if np.linalg.norm(u)<1e-3 else u/np.linalg.norm(u); v=np.cross(u,d); c=[u*w/2+v*h/2,-u*w/2+v*h/2,-u*w/2-v*h/2,u*w/2-v*h/2]
        for i in range(4): s.quad(m,a+c[(i+1)%4],a+c[i],b+c[i],b+c[(i+1)%4])
        s.quad(m,a+c[0],a+c[1],a+c[2],a+c[3]); s.quad(m,b+c[3],b+c[2],b+c[1],b+c[0])
def polys(g):
    if g is None or g.is_empty: return []
    return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.5] if g.geom_type!='GeometryCollection' else [p for q in g.geoms for p in polys(q)]
def earcut(g):
    rs=[np.array(r.coords)[:-1,:2] for r in [g.exterior,*g.interiors]]; V=np.vstack(rs); e=np.cumsum([len(r) for r in rs]).astype(np.uint32); return V,ec.triangulate_float64(V,e)
def atlas_of(k): return {'f0':0,'f1':1,'f2':2}.get(k[:2],3)
class LM:
    DEN={0:5.,1:5.,2:5.,3:7.}
    def __init__(s,scene): s.ch=[{} for _ in range(4)]; s.pr=[{} for _ in range(4)]; s.sc=scene
    def key(s,T): b=np.round(np.concatenate([T.reshape(-1,3).min(0),T.reshape(-1,3).max(0)])*5).astype(int); return tuple(b)
    def basis(s,n):
        if abs(n[2])>.95: return np.array([1.,0,0]),np.array([0,1.,0])
        u=np.array([-n[1],n[0],0]); u/=np.linalg.norm(u); return u,np.cross(n,u)
    def spec(s,a,T,N,wall=False):   # classify one emitted planar piece
        n=N[0,0]; u,v=s.basis(n); P=T.reshape(-1,3); pu,pv=P@u,P@v; w,h=np.ptp(pu),np.ptp(pv)
        flat=np.abs((P-P[0])@n).max()<.5
        if not flat or min(w,h)<(.8 if wall else 5) or w*h<180:
            c=P.mean(0); cell=tuple((c//np.array([100,100,75])).astype(int)); s.pr[a].setdefault(cell,c+n*7); return ('p',cell)
        k=s.key(T)+tuple(np.round(n*2).astype(int)); d=s.DEN[a]
        if w*h>4e7: d=100.
        s.ch[a].setdefault(k,[int(np.ceil(w/d))+3,int(np.ceil(h/d))+3,0,0,(pu.min(),pv.min(),w,h),u,v]); return ('c',k)
    def pack(s,A=2048):
        s.size=A; s.pp={}
        a=0; D=dict(s.DEN)
        while a<4:
            for c in s.ch[a].values(): d=100. if c[4][2]*c[4][3]>4e7 else D[a]; c[0]=int(np.ceil(c[4][2]/d))+3; c[1]=int(np.ceil(c[4][3]/d))+3
            items=[(c[1],c[0],k) for k,c in s.ch[a].items()]; 
            for k,c in s.ch[a].items(): 
                if c[0]>A: raise SystemExit('chart too wide %s'%c[0])
            items.sort(key=lambda t:(-t[0],-t[1])); x=y=0; row=0
            prs=list(s.pr[a])
            for h,w,k in items:
                if x+w>A: x=0;y+=row;row=0
                if row==0: row=h
                s.ch[a][k][2:4]=[x,y]; x+=w
            y+=row; x=0
            for c in prs:
                if x+18>A: x=0;y+=3
                s.pp[a,c]=(x,y); x+=18
            y+=3; print('atlas',a,'charts',len(items),'probes',len(prs),'fill rows',y,'of',A)
            if y>A: D[a]*=1.12; continue
            print('   density',D[a]); a+=1
    def uv1(s,a,sp,T,N):
        A=s.size
        if sp[0]=='p':
            x,y=s.pp[a,sp[1]]; n=N[0,0]; i=int(np.argmax(np.abs(n)))*2; i+=int(n[i//2]<0); return np.full((len(T),3,2),[(x+i*3+1.5)/A,(y+1.5)/A])
        w,h,x,y,(u0,v0,W,H),u,v=s.ch[a][sp[1]]; pu,pv=(T@u-u0)/max(W,1e-6),(T@v-v0)/max(H,1e-6); return np.stack([(x+1+pu*(w-2))/A,(y+1+pv*(h-2))/A],-1)
class Scene:
    def orient(s):   # turn pieces whose normal faces into solid material while their back is in open space
        import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
        V=[];ref=[]
        for k,b in s.g.items():
            if k.endswith('_shell'): continue
            for m,L in b.d.items():
                if m=='glass' : continue
                for j,x in enumerate(L): V.append(x[0].reshape(-1,3)); ref.append((k,m,j))
        P=np.concatenate(V); tree=BVHTree.FromPolygons(P.tolist(),np.arange(len(P)).reshape(-1,3).tolist()); rg=np.random.default_rng(1); H=rg.normal(size=(14,3)); H/=np.linalg.norm(H,axis=1)[:,None]; nf=0; from collections import Counter; C=Counter()
        for (k,m,j) in ref:
            x=s.g[k].d[m][j]; T,N=x[0],x[1]; e=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); t=int(np.argmax((e**2).sum(1))); n=N[t,0]
            if np.abs((N[:,0]@n)-1).max()>.01: continue
            D=np.where((H@n)[:,None]<0,-H,H); f=[0,0]; w=0
            for bc in((.34,.33,.33),(.7,.15,.15),(.15,.7,.15)):
                p=bc[0]*T[t,0]+bc[1]*T[t,1]+bc[2]*T[t,2]
                for si,sg in((0,1),(1,-1)):
                    o=Vector(p+n*sg*.25)
                    for d in D[w*4:w*4+5]:
                        h=tree.ray_cast(o,Vector(d*sg),25 if si==0 else 70); f[si]+=h[0] is None
                w+=1
            if f[0]<=1 and f[1]>=9: s.g[k].d[m][j]=(T[:,::-1].copy(),-N[:,::-1],None if x[2] is None else x[2][:,::-1].copy()); nf+=1; C[k,m]+=1
        print('pieces turned outward',nf,'of',len(ref),C.most_common(14))
    def flatten(s,names):
        for g,L in list(s.i.items()):
            keep=[]
            for n,x,y,z,r in L:
                if n not in names: keep.append((n,x,y,z,r)); continue
                a=math.radians(r); R=np.array([[math.cos(a),math.sin(a),0],[-math.sin(a),math.cos(a),0],[0,0,1]])
                for m,Q in s.p[n].d.items():
                    for T,N,uv in Q: s.g[g].tri(m,T@R+np.array([x,y,z]),uv)
            s.i[g]=keep
    def __init__(s): s.g=defaultdict(Buf); s.p={}; s.i=defaultdict(list)
    def __getitem__(s,k): return s.g[k]
    def proto(s,n):
        if n not in s.p: s.p[n]=Buf()
        return s.p[n]
    def put(s,grp,n,x,y,z,rot=0): s.i[grp].append((n,x,y,z,rot))
    def save(s,fn,texdir='tex/'):
        s.orient(); lm=LM(s); SP={}
        for k,b in s.g.items():
            a=atlas_of(k)
            for m,L in b.d.items():
                if m in('glass',): continue
                SP[k,m]=[lm.spec(a,x[0],x[1],k.endswith(('_walls','_shell'))) for x in L]
        lm.pack(); s.lm=lm
        s.cover=[]
        for (k,m),L in SP.items():
            Q=s.g[k].d[m]; F={}
            for j,x in enumerate(Q):   # fan caps share one light sample
                if len(x[0])==1: F.setdefault((tuple(np.round(x[0][0,0],1)),tuple(np.round(x[1][0,0],2))),[]).append(j)
            for (o,n),J in F.items():
                if len(J)<8: continue
                a=atlas_of(k); ps=[L[j] for j in J if L[j][0]=='p']
                if not ps:
                    C=list(lm.pr[a]); V=np.array([lm.pr[a][q] for q in C]); ps=[('p',C[int(np.argmin(((V-np.array(o)-np.array(n)*7)**2).sum(1)))])]
                for j in J: L[j]=ps[0]
            if m=='white' and k.endswith('_furn'):   # cabinet carcass back lying in the same plane as the raised counter panel
                B=[np.r_[x[0].reshape(-1,3).min(0),x[0].reshape(-1,3).max(0)] for x in Q]; drop=set()
                for ax in(0,1):
                    T_=[j for j,b in enumerate(B) if b[ax+3]-b[ax]<.05 and b[5]-b[2]>40]
                    for p in T_:
                        for q in T_:
                            bp,bq=B[p],B[q]
                            if p!=q and q not in drop and abs(bp[ax]-bq[ax])<.06 and bq[5]-bq[2]>bp[5]-bp[2]+5 and (bp[:3]>=bq[:3]-.3).all() and (bp[3:]<=bq[3:]+.3).all():
                                drop.add(p); 
                                if L[q][0]=='c': s.cover.append((atlas_of(k),lm.ch[atlas_of(k)][L[q][1]][:4],float((bp[5]-bq[2])/(bq[5]-bq[2]))))
                if drop: print('coplanar backs removed',k,len(drop)); s.g[k].d[m]=[x for j,x in enumerate(Q) if j not in drop]; SP[k,m]=[x for j,x in enumerate(L) if j not in drop]
        bin=bytearray(); J=dict(asset=dict(version='2.0',generator='BY_01 model'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],accessors=[],bufferViews=[])
        def bv(b,target=None):
            while len(bin)%4: bin.append(0)
            v=dict(buffer=0,byteOffset=len(bin),byteLength=len(b)); 
            if target: v['target']=target
            bin.extend(b); J['bufferViews'].append(v); return len(J['bufferViews'])-1
        def acc(a,ct,ty,tg,mm=False):
            d=dict(bufferView=bv(a.tobytes(),tg),componentType=ct,count=len(a),type=ty)
            if mm: d['min']=[float(x) for x in a.min(0)]; d['max']=[float(x) for x in a.max(0)]
            J['accessors'].append(d); return len(J['accessors'])-1
        tx={}
        def tex(n):
            if n not in tx:
                f=n if '.' in n else n+'.jpg'; J['images'].append(dict(name=n,mimeType='image/png' if f.endswith('png') else 'image/jpeg',bufferView=bv(open(texdir+f,'rb').read()))); J['textures'].append(dict(source=len(J['images'])-1,sampler=0)); tx[n]=len(J['textures'])-1
            return tx[n]
        mi={}
        def mt(n):
            if n not in mi:
                m=MAT[n]; c=lin(m['color']) if m['color'] is not None else np.ones(3); p=dict(baseColorFactor=[*[float(x) for x in c],float(m['alpha'] if m['alpha'] is not None else 1)],metallicFactor=m['metal'],roughnessFactor=m['rough']); d=dict(name=n,pbrMetallicRoughness=p,doubleSided=True)
                if m['tex']: p['baseColorTexture']=dict(index=tex(m['tex']))
                if m['nrm']: d['normalTexture']=dict(index=tex(m['nrm']),scale=m['ns'])
                if m['mode']=='MASK': d['alphaMode']='MASK'; d['alphaCutoff']=.5
                elif m['alpha'] is not None: d['alphaMode']='BLEND'
                if m['emit']: d['emissiveFactor']=m['emit']
                J['materials'].append(d); mi[n]=len(J['materials'])-1
            return mi[n]
        st=dict(tri=0,itri=0)
        def mesh(name,buf,world):
            at=atlas_of(name)
            pr=[]
            for m,L in buf.d.items():
                P=np.concatenate([x[0] for x in L]).reshape(-1,3); N=np.concatenate([x[1] for x in L]).reshape(-1,3); U=np.concatenate([x[2] for x in L]).reshape(-1,2)
                if world: P=P-C0
                P=np.c_[P[:,0],P[:,2],-P[:,1]]/100; N=np.c_[N[:,0],N[:,2],-N[:,1]]; U=np.c_[U[:,0],-U[:,1]]
                U1=np.concatenate([lm.uv1(at,sp,x[0],x[1]) for sp,x in zip(SP[name,m],L)]).reshape(-1,2) if world and (name,m) in SP else np.zeros((len(U),2))
                K=np.round(np.c_[P*2000,N*60,U*2000,U1*8192]).astype(np.int32); _,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); o=np.argsort(ix); rk=np.empty_like(o); rk[o]=np.arange(len(o)); inv=rk[inv.reshape(-1)]; ix=ix[o]
                if world: st['tri']+=len(inv)//3
                a=dict(POSITION=acc(P[ix].astype('<f4'),5126,'VEC3',34962,True),NORMAL=acc(N[ix].astype('<f4'),5126,'VEC3',34962),TEXCOORD_0=acc(U[ix].astype('<f4'),5126,'VEC2',34962))
                if world: a['TEXCOORD_1']=acc(U1[ix].astype('<f4'),5126,'VEC2',34962)
                pr.append(dict(attributes=a,indices=acc(inv.astype('<u4'),5125,'SCALAR',34963),material=mt(m)))
            J['meshes'].append(dict(name=name,primitives=pr)); return len(J['meshes'])-1
        for k,b in s.g.items():
            if b.d: J['nodes'].append(dict(name=k,mesh=mesh(k,b,True))); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
        pm={}
        for k,L in s.i.items():
            ch=[]
            for n,x,y,z,r in L:
                if n not in pm: pm[n]=mesh('p_'+n,s.p[n],False)
                a=math.radians(r); J['nodes'].append(dict(name=n,mesh=pm[n],translation=[(x-C0[0])/100,z/100,-(y-C0[1])/100],rotation=[0,math.sin(a/2),0,math.cos(a/2)])); ch.append(len(J['nodes'])-1)
            J['nodes'].append(dict(name=k,children=ch)); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
        pickle.dump(dict(probes=[[(c.tolist(),lm.pp[a,k]) for k,c in lm.pr[a].items()] for a in range(4)],size=lm.size,charts=[[c[:4] for c in lm.ch[a].values()] for a in range(4)],keys=[list(lm.ch[a]) for a in range(4)],cover=s.cover),open('probes.pkl','wb'))
        while len(bin)%4: bin.append(0)
        J['buffers']=[dict(byteLength=len(bin))]; j=json.dumps(J,separators=(',',':'),ensure_ascii=False).encode(); j+=b' '*(-len(j)%4)
        open(fn,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bin))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bin),0x004E4942)+bin); return st,len(bin)

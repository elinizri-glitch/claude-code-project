import pickle,json,math,sys,numpy as np
from core import *; from data import *
rgb=lambda k:SW[k]
# ---------------- materials
mat('render',tex='render',size=1.2,rough=.93,nrm='render_n',ns=.9); mat('plaster',tex='plaster',size=1.5,rough=.9)
mat('concrete',tex='concrete',size=2.4,rough=.78,nrm='concrete_n',ns=.8); mat('block',tex='block',size=.8,rough=.95,nrm='block_n'); mat('gypsum',tex='gyps',size=1.2,rough=.9)
mat('bamboo',tex='bamboo',size=.24,rough=.6,nrm='bamboo_n',ns=.8); mat('cork',tex='cork',size=.5,rough=.95); mat('oakpvc',tex='oak',size=1.45,rough=.55)
mat('terr80',tex='terr80',size=1.6,rough=.45); mat('terr60',tex='terr60',size=1.2,rough=.5); mat('ceppo',tex='ceppo',size=1.,rough=.45); mat('skirtpt',tex='terr80',size=1.6,rough=.45)
mat('birch',tex='birch',size=(2.4,1.6),rough=.5); mat('hplwood',tex='hplwood',size=.8,rough=.55); mat('finw',tex='finwood',size=.8,rough=.55); mat('lamp',color=[255,250,240],rough=.6,emit=[1.,.97,.92])
mat('pvcw',color=[240,240,236],rough=.5); mat('white',color=[240,240,236],rough=.35); mat('quartz',color=[238,238,234],rough=.25); mat('ceramic',color=[247,247,245],rough=.12)
for q in('120','130','220','230','320','330'): mat('p'+q,color=rgb('c'+q),rough=.5); mat('t'+q,tex='tile'+q,size=.6,rough=.15); mat('h'+q,color=rgb('h320') if q=='320' else rgb('c'+q),rough=.4)
mat('t00',tex='tile00',size=.6,rough=.15)
mat('alu',color=rgb('ral7015'),rough=.45,metal=.35); mat('steelw',color=rgb('ral9010'),rough=.5); mat('yel',color=rgb('ral1023'),rough=.45); mat('grn',color=rgb('ral6021'),rough=.45); mat('door',color=[215,213,203],rough=.45); mat('inox',color=[196,198,200],rough=.32,metal=.9); mat('oakn',tex='hplwood',size=1.,rough=.5)
mat('dark',color=[48,48,50],rough=.7); mat('red',color=[176,28,28],rough=.45); mat('mirror',color=[205,215,218],rough=.04,metal=1.)
mat('glass',color=[196,214,216],rough=.05,alpha=.22); mat('acoust',tex='acoust',size=.6,rough=.95); mat('tray',tex='tray',size=.3,rough=.5); mat('ceilw',color=[238,237,232],rough=.95)
mat('hpl_p',color=[172,109,141],rough=.5); mat('hpl_g',color=[121,137,104],rough=.5); mat('hpl_b',color=[147,157,165],rough=.5)
mat('coping',color=[158,155,147],rough=.7); mat('gravel',tex='gravel',size=.5,rough=1.); mat('paving',tex='paving',size=2.4,rough=.9); mat('basalt',tex='basalt',size=1.6,rough=.8); mat('deck',tex='deck',size=1.2,rough=.7)
for k,c in dict(lightblue=[122,176,222],pink=[222,178,212],darkblue=[15,87,138],yellow=[230,232,120]).items(): mat('r_'+k,color=c,tex='rubber',size=.6,rough=.95)
mat('sand',tex='sand',size=1.,rough=1.); mat('plant',tex='plant',size=1.6,rough=1.); mat('leaf',tex='leaf.png',size=1.,rough=.8,mode='MASK'); mat('bark',color=[104,86,68],rough=1.); mat('earth',color=[150,132,104],rough=1.); mat('asphalt',color=[96,96,97],rough=1.); mat('street',color=[172,168,160],rough=1.)
mat('expand',tex='expand.png',size=.25,rough=.5,mode='MASK'); mat('canvas',color=[226,196,120],rough=.9); mat('canvas2',color=[232,228,214],rough=.9); mat('rope',color=[60,96,150],rough=.9); mat('plred',color=[200,72,58],rough=.4); mat('plgreen',color=[122,168,82],rough=.4); mat('plblue',color=[58,120,178],rough=.4); mat('water',color=[52,104,160],rough=.4); mat('screen',color=[20,22,25],rough=.15); mat('rug',color=[70,74,80],rough=1.)
CM={'conc':'concrete','block':'block','gyps':'gypsum'}
sc=Scene(); OUT=sbox(2124,-1805,5784,5)
FL=[(W0,O0,R0),(W1,O1,R1),(W2,O2,R2)]; Z=[0,384,768]
def room_at(R,x,y):
    for k,(a,c_,h,rs) in R.items():
        for r in rs:
            if r[0]<=x<=r[2] and r[1]<=y<=r[3]: return k
# ---------------- walls
def corkw(i,k,x,y,nx,ny):
    if i==0:
        if k=='120': return (ny<0 and y>-30) or (nx<0 and 3270<x<3285)
        if k=='130': return (nx<0 and x>5700) or (nx>0 and x<5000 and y<-640)
        return k=='101' and (nx!=0 or ny>0) and not(y>-1000)
    return k in('220','230','320','330')
def finish(i,R,x,y,nx,ny,zm):  # x,y = point just outside the face
    k=room_at(R,x,y)
    if k is None:
        if not OUT.contains(Point(x,y)) or (i==2 and y<-985) : return 'render'
        return None
    a,cl,h,_=R[k]
    if a=='terr':
        if k=='108': return 'render'
        if i==2 and (y<-980 and not(3389<x<4264 and ny<0 and y>-990)): return 'render'
        if i==1 and (y>-40 or x>5700 or y<-1770): return 'render'
        if i==0 and (y>-40 and x<2590 or x>5750 or y<-1775 or x<2155): return 'render'
        return 'bamboo' if zm<240 else 'render'
    if a=='cls' or k=='101':
        if zm<9: return 'pvcw' if a=='cls' else 'skirtpt'
        cw=corkw(i,k,x,y,nx,ny)
        if k=='101' and not cw: return 'plaster'
        if zm<36: return 'p'+(cl or '120')
        return 'cork' if cw and zm<156 else 'plaster'
    if a=='wet': return 't'+cl if zm<h+4 else 'plaster'
    if a=='stair': return 'plaster'
    if a=='shaft': return 'concrete'
    return 'skirtpt' if zm<9 else 'plaster'
def walls(grp,shell,i,W,O,R,z0,Hh,fin,bands=(0,9,36,156,240,264),topcap=True):
    zs=set(b_ for b_ in bands if b_<=Hh)|{Hh}
    for w in W: zs|={w[5],w[6]} if len(w)>6 else set()
    for o in O: zs|=set(o['z'])
    zs=sorted(z for z in zs if 0<=z<=Hh); XS=sorted({v for w in W for v in(w[0],w[2])}|{v for r in R.values() for q in r[3] for v in(q[0],q[2])}); YS=sorted({v for w in W for v in(w[1],w[3])}|{v for r in R.values() for q in r[3] for v in(q[1],q[3])})
    prev=None; prevm=None
    jr=[(sbox(*o['r']),o) for o in O]
    for za,zb in zip(zs,zs[1:]):
        zm=(za+zb)/2; act=[w for w in W if len(w)<=6 or w[5]<=zm<=w[6]]; cut=unary_union([sbox(*o['r']) for o in O if o['z'][0]<=zm<=o['z'][1]]) if O else Polygon()
        bm={}; used=Polygon()
        for m in('conc','block','gyps'):
            u=unary_union([sbox(*w[:4]) for w in act if w[4]==m]).difference(used).difference(cut); used=used.union(u); bm[m]=u
        sol=unary_union([u for u in bm.values()]).buffer(.01,join_style=2).buffer(-.01,join_style=2)
        byt=[(m,w) for m in('conc','block','gyps') for w in act if w[4]==m]; mt=lambda x,y:next((m for m,w in byt if w[0]<=x<=w[2] and w[1]<=y<=w[3]),'block')
        for g in polys(sol):
            for ir,r in enumerate([g.exterior,*g.interiors]):
                P=np.round(np.array(r.coords)[:,:2],1)
                if (ir==0)!=r.is_ccw: P=P[::-1]
                for a,b_ in zip(P,P[1:]):
                    d=b_-a; L=np.hypot(*d)
                    if L<.3: continue
                    d=d/L; n=np.array([d[1],-d[0]]); ax=0 if abs(d[0])>.5 else 1; c=XS if ax==0 else YS
                    lo,hi=sorted((a[ax],b_[ax])); bp=[lo]+[v for v in c if lo+.6<v<hi-.6]+[hi]; bp=bp if a[ax]<b_[ax] else bp[::-1]
                    seg=[]
                    for u,v in zip(bp,bp[1:]):
                        mid=(u+v)/2; q=np.array(a,float); q[ax]=mid; o=q+n*2.5; s_=q-n*1.; cm=mt(*s_); 
                        if topcap is not False: f=fin(i,R,o[0],o[1],n[0],n[1],zm)
                        else: f='render'
                        if f is None:
                            je=[q2 for q2 in O if q2['r'][0]-1<o[0]<q2['r'][2]+1 and q2['r'][1]-1<o[1]<q2['r'][3]+1]
                            ext=je and (je[0]['col'] or je[0]['k'] in('win','louver','mamad') or any(room_at(R,je[0]['r'][0]+dx,je[0]['r'][1]+dy) is None or R[room_at(R,je[0]['r'][0]+dx,je[0]['r'][1]+dy)][0]=='terr' for dx,dy in((-4,5),(5,-4),((je[0]['r'][2]-je[0]['r'][0])+4,5),(5,(je[0]['r'][3]-je[0]['r'][1])+4))))
                            f='render' if ext else 'plaster'
                        if seg and seg[-1][2:]==(f,cm): seg[-1]=(seg[-1][0],v,f,cm)
                        else: seg.append((u,v,f,cm))
                    for u,v,f,cm in seg:
                        A=a.copy();B_=a.copy();A[ax]=u;B_[ax]=v
                        for gr,m in((grp,f),(shell,CM[cm])):
                            if gr: sc[gr].quad(m,(*A,z0+za),(*B_,z0+za),(*B_,z0+zb),(*A,z0+zb))
        if prev is not None:   # sills, heads
            for m in bm:
                u=prevm[m].difference(sol); 
                if not u.is_empty: sc[grp].flat('coping' if zm>50 and zm<240 else 'render',u.buffer(-.02,join_style=2),z0+za); shell and sc[shell].flat(CM[m],u.buffer(-.02,join_style=2),z0+za)
                u=bm[m].difference(prev)
                if not u.is_empty: sc[grp].flat('render',u.buffer(-.02,join_style=2),z0+za,False); shell and sc[shell].flat(CM[m],u.buffer(-.02,join_style=2),z0+za,False)
        prev,prevm=sol,bm
    if topcap:
        for m,u in prevm.items():
            sc[grp].flat(CM[m],u,z0+Hh-.2); shell and sc[shell].flat(CM[m],u,z0+Hh-.2)
    return prevm
for i,(W,O,R) in enumerate(FL): walls(f'f{i}_walls',f'f{i}_shell',i,W,O,R,Z[i],H,finish)
# F2 terrace parapet tops
sc['f2_walls'].box('coping',2121,-1808,923,2153,-985,926); sc['f2_walls'].box('coping',5755,-1808,923,5787,-985,926); sc['f2_walls'].box('coping',2153,-1808,923,5755,-1777,926)
# ---------------- slabs + floors + ceilings
F2V=[sbox(2199,-1730,2574,-1010),sbox(5309,-1730,5709,-1010)]; STO=sbox(3414,-960,3898,-660); LIFT=sbox(4069,-860,4244,-660)
slab1=sbox(2149,-1780,5759,-20).difference(unary_union([STO,LIFT])); slab2=slab1.difference(unary_union(F2V)); roofs=sbox(2149,-960,5759,-20).difference(LIFT)
zp=pickle.load(open('zpoly.pkl','rb'))
def terrace(grp,n,area,z):
    left=area; order=[('sand',None),('yellow','r_yellow'),('darkblue','r_darkblue'),('lightblue','r_lightblue'),('pink','r_pink'),('deck','deck')]
    for k,m in order:
        g=zp[n,k].buffer(3,join_style=2).buffer(-1.5).intersection(left); left=left.difference(g)
        if m: sc[grp].flat(m,g.simplify(.6),z)
        else: sandbox(grp,g,z)
    # slivers go to nearest zone; what remains large is paving
    sl=[p for p in polys(left)]; pv=unary_union([p for p in sl]).buffer(-4).buffer(4) if sl else Polygon()
    sc[grp].flat('paving',left,z-.3); return left
def sandbox(grp,g,z):
    for p in polys(g):
        x0,y0,x1,y1=p.bounds
        if x1-x0<120: continue
        sc[grp].flat('sand',sbox(x0,y0,x1,y1),z+6); r=sbox(x0-22,y0-22,x1+22,y1+22).difference(sbox(x0,y0,x1,y1)); sc[grp].prism({'side':'coping','top':'hplwood'},r,z,z+28)
for i,(W,O,R) in enumerate(FL):
    g=f'f{i}_floor'; cg=f'f{i}_ceil'; z=Z[i]; b_=sc[g]
    if i==0: sc[g].prism({'side':'concrete'},sbox(2599,-1805,4974,5).union(sbox(4969,-1215,5784,5)).difference(sbox(2590,-1810,3389,-1215)),-25,-1)
    else:
        sl=[None,slab1,slab1.difference(unary_union([v.buffer(12,join_style=2) for v in F2V]))][i]; sc[g].prism({'side':'concrete','bot':'ceilw'},sl,z-50,z-25); sc[g].prism({'side':'plaster'},sl,z-25,z-.6)
        if i==2:  # edges of the voids get a neat concrete kerb
            for v in F2V: sc[g].prism({'side':'render','top':'concrete'},v.buffer(12,join_style=2).difference(v).intersection(slab1),z-86,z+4)
    ind=unary_union([sbox(*q) for k,r in R.items() if r[0] not in('terr','shaft','stair') for q in r[3]])
    thr=unary_union([sbox(*o['r']) for o in O if o['z'][0]==0]+[ind]).buffer(1,join_style=2)
    if i: thr=thr.difference(unary_union([STO,LIFT]))
    b_.flat('terr80',thr,z-.3)
    for k,(a,cl,h,rs) in R.items():
        U=unary_union([sbox(*q) for q in rs]).buffer(.5,join_style=2).buffer(-.5,join_style=2)
        if a=='terr':
            if i==0:
                if k=='108': b_.flat('paving',U,z-.2)
                sc[cg].flat('ceilw',U,299 if k=='108' else 299,False)
            elif i==1: terrace(g,'N2',U,z); sc[cg].flat('ceilw',U.difference(unary_union([v.buffer(11.5,join_style=2) for v in F2V])),z+299,False)
            else: terrace(g,'N3',U.difference(unary_union([v.buffer(12,join_style=2) for v in F2V])),z)
            continue
        if a in('shaft','stair'):
            if a=='stair' and i==0: b_.flat('terr80',U,z)
            continue
        b_.flat({'cls':'oakpvc','wet':'terr60','store':'terr60'}.get(a,'terr80'),U,z)
        m={'cls':'acoust','wet':'tray','store':'ceilw'}.get(a,'acoust'); m='ceilw' if k in('124','134','202','302','107','103') else m
        if a!='store' or True: sc[cg].flat(m,U,z+h,False)
    # reveal / lintel above openings under suspended ceilings handled by walls
# ---------------- windows, doors, glazing
def frame(b_,ax,p0,p1,u0,u1,z0,z1,t=6,m='alu'):
    f=(lambda a,c_,za,zb:b_.box(m,a,p0,za,c_,p1,zb)) if ax=='x' else (lambda a,c_,za,zb:b_.box(m,p0,a,za,p1,c_,zb))
    f(u0,u0+t,z0,z1);f(u1-t,u1,z0,z1);f(u0+t,u1-t,z0,z0+t);f(u0+t,u1-t,z1-t,z1)
def pane(b_,ax,p,u0,u1,z0,z1,m='glass'):
    if ax=='x': b_.quad(m,(u0,p,z0),(u1,p,z0),(u1,p,z1),(u0,p,z1))
    else: b_.quad(m,(p,u0,z0),(p,u1,z0),(p,u1,z1),(p,u0,z1))
def bx(b_,ax,m,u0,u1,p0,p1,z0,z1): b_.box(m,u0,p0,z0,u1,p1,z1) if ax=='x' else b_.box(m,p0,u0,z0,p1,u1,z1)
def handle(b_,x,y,z,ax): b_.box('inox',x-1.5,y-1.5,z-9,x+1.5,y+1.5,z+9)
def leaf(b_,o,z):
    r=o['r']; ax=o['ax']; u0,u1=(r[0],r[2]) if ax=='x' else (r[1],r[3]); p0,p1=(r[1],r[3]) if ax=='x' else (r[0],r[2]); t=o['typ']; h=o['z'][1]; w=u1-u0; s=o['side']; pf=p1 if s>0 else p0
    m={'mamad':'steelw','louvd':'alu'}.get(t,'door'); tt=8 if t=='mamad' else 5
    bx(b_,ax,m,u0,u0+4,p0-1.5,p1+1.5,z,z+h); bx(b_,ax,m,u1-4,u1,p0-1.5,p1+1.5,z,z+h); bx(b_,ax,m,u0+4,u1-4,p0-1.5,p1+1.5,z+h-4,z+h)
    L=Buf(); W_=w-8; hh=h-6   # local: hinge at origin, leaf along +x, thickness y
    win_=t=='esc'
    if t=='esc':
        a0,a1=W_-52,W_-12; L.box(m,0,0,1,W_,tt,125); L.box(m,0,0,175,W_,tt,hh); L.box(m,0,0,125,a0,tt,175); L.box(m,a1,0,125,W_,tt,175); L.quad('glass',(a0,tt/2,125),(a1,tt/2,125),(a1,tt/2,175),(a0,tt/2,175))
        for yy in(-7,): L.box('inox',10,yy,100,W_-10,yy+3.5,104); L.box('inox',12,yy+3,99,15,0,105); L.box('inox',W_-15,yy+3,99,W_-12,0,105)
        L.box('inox',W_-12,tt,98,W_-9,tt+6,101); L.box('inox',W_-24,tt+4,98,W_-9,tt+6.5,101)
    elif t=='louvd':
        L.box(m,0,0,1,W_,tt,115); L.box(m,0,0,115,8,tt,hh); L.box(m,W_-8,0,115,W_,tt,hh); L.box(m,8,0,hh-8,W_-8,tt,hh)
        for q in np.arange(118,hh-10,8): L.quad(m,(8,0,q),(W_-8,0,q),(W_-8,tt,q+6),(8,tt,q+6))
    else:
        L.box(m,0,0,1,W_,tt,hh)
        for yy in(-6,tt+2.5): L.box('inox',W_-20,yy,100,W_-7,yy+3,103); L.box('inox',W_-10,min(yy,yy),100,W_-7,max(yy+3,0) if yy<0 else yy,103)
        if t=='mamad':
            for q in(35,150): L.box('inox',W_-30,-5,q,W_-6,0,q+4)
    hu=u0+4 if o['hinge']==0 else u1-4; d=1 if o['hinge']==0 else -1; th=math.radians(o['ang'])
    # closed direction along +-u, rotates toward side s
    def tf(P):
        x,y,zz=P[...,0],P[...,1],P[...,2]; e=np.array([d*math.cos(th),s*math.sin(th)]); n=np.array([d*math.sin(th),-s*math.cos(th)]); U_=hu+x*e[0]+y*n[0]; V_=pf+x*e[1]+y*n[1]
        return np.stack([U_,V_,zz+z],-1) if ax=='x' else np.stack([V_,U_,zz+z],-1)
    for mm,Ls in L.d.items():
        for T,N_,uv in Ls: b_.tri(mm,tf(T))
for i,(W,O,R) in enumerate(FL):
    b_=sc[f'f{i}_open']; z=Z[i]
    for o in O:
        r=o['r']; ax=o['ax']; k=o['k']
        if k=='open': continue
        if k=='door': leaf(b_,o,z); continue
        u0,u1=(r[0],r[2]) if ax=='x' else (r[1],r[3]); p0,p1=(r[1],r[3]) if ax=='x' else (r[0],r[2]); a,c_=z+o['z'][0],z+o['z'][1]
        # which side is outside
        pm=(p0+p1)/2; q=lambda p:room_at(R,*( ((u0+u1)/2,p) if ax=='x' else (p,(u0+u1)/2))); kr=q(p1+6); out=1 if (kr is None or R[kr][0]=='terr') else -1; inn=p0 if out>0 else p1; pf=inn+out*7
        lo,hi=sorted((pf-3.5,pf+3.5))
        if k=='win':
            frame(b_,ax,lo,hi,u0,u1,a,c_,5); bx(b_,ax,'alu',u0+5,u1-5,lo,hi,z+146,z+154); frame(b_,ax,lo+1,hi-1+out*0,u0+5,u1-5,z+154,c_-5,4.5); pane(b_,ax,pf,u0+5,u1-5,a+5,z+146); pane(b_,ax,pf,u0+9,u1-9,z+158,c_-9); um=(u0+u1)/2; bx(b_,ax,'inox',um-7,um+7,*sorted((pf-out*3.5,pf-out*6)),z+157,z+159.5)
            bx(b_,ax,'pvcw',u0,u1,*sorted((inn-out*2,inn+out*4)),a-2.5,a)
        elif k=='louver':
            frame(b_,ax,lo,hi,u0,u1,a,c_,5)
            for q2 in np.arange(a+7,c_-8,7):
                e=out*3.5
                if ax=='x': b_.quad('alu',(u0+5,pf-e,q2+6),(u1-5,pf-e,q2+6),(u1-5,pf+e,q2),(u0+5,pf+e,q2))
                else: b_.quad('alu',(pf-e,u0+5,q2+6),(pf-e,u1-5,q2+6),(pf+e,u1-5,q2),(pf+e,u0+5,q2))
        elif k=='fixed': frame(b_,ax,lo-1,hi+1,u0,u1,a,c_,5); pane(b_,ax,pf,u0+5,u1-5,a+5,c_-5)
        elif k=='mamad':
            frame(b_,ax,lo,hi,u0,u1,a,c_,6); pane(b_,ax,pf,u0+6,u1-6,a+6,c_-6)
            # sliding steel blast leaf parked in its pocket, outer face
            ps=pf+out*18; w=u1-u0; bx(b_,ax,'steelw',u0-2,u1+2,*sorted((ps,ps+out*3)),a-3,a); bx(b_,ax,'steelw',u0-2,u1+2,*sorted((ps,ps+out*3)),c_,c_+3); bx(b_,ax,'steelw',u0-3,u0+3,*sorted((ps-4,ps+4)),a,c_)
        if o['col']:  # aluminium box frame + HPL panel, projects 20
            pe=p1 if out>0 else p0; e0,e1=sorted((pe-out*3,pe+out*20)); w0,w1=u0-2.5,u1+2.5; f=lambda a_,b2,za,zb,m='alu',s0=e0,s1=e1:bx(b_,ax,m,a_,b2,s0,s1,z+za,z+zb)
            f(w0,w0+2.5,0,240);f(w1-2.5,w1,0,240);f(w0+2.5,w1-2.5,237.5,240.2);f(w0+2.5,w1-2.5,-.2,2.5); f(u0,u1,o['z'][0]-2.5,o['z'][0],'alu',*sorted((pf+out*3.5,pe+out*8))); f(u0,u1,2.5,o['z'][0]-2.5,o['col'],*sorted((pe+out*1.5,pe+out*4)))
def curtain(i,ax,p,m,doors,ends,sill=0,top=240):
    b_=sc[f'f{i}_open']; z=Z[i]; e0,e1=ends; q0,q1=p-5,p+5
    for u in [e0+2,*m,e1-2]: bx(b_,ax,'alu',u-2,u+2,q0,q1,z,z+top)
    bx(b_,ax,'alu',e0,e1,q0,q1,z+top-5,z+top)
    P=sorted([e0+2,*m,e1-2])
    for a,c_ in zip(P,P[1:]):
        d=next((d for d in doors if abs(d[0]-(a+c_)/2)<abs(c_-a)/2),None)
        if not d: bx(b_,ax,'alu',a+2,c_-2,q0,q1,z,z+5); pane(b_,ax,p,a+2,c_-2,z+5,z+top-5); continue
        w=[(a+2,c_-2)]
        if len(d)>1 and d[1]: s_=a+2+(c_-a-4)*d[1]; w=[(a+2,s_-.4),(s_+.4,c_-2)]
        for a1,c1 in w:
            f=lambda x0,x1,za,zb,t=4:bx(b_,ax,'alu',x0,x1,p-t/2-1,p+t/2+1,z+za,z+zb)
            f(a1,a1+7,1,top-6);f(c1-7,c1,1,top-6);f(a1+7,c1-7,1,31);f(a1+7,c1-7,91,116);f(a1+7,c1-7,top-14,top-6); pane(b_,ax,p,a1+7,c1-7,z+31,z+91); pane(b_,ax,p,a1+7,c1-7,z+116,z+top-14)
            for s in(-1,1): bx(b_,ax,'inox',a1+9,c1-9,*sorted((p+s*9,p+s*11.5)),z+102,z+105); bx(b_,ax,'inox',a1+10,a1+13,*sorted((p+s*3,p+s*9)),z+101,z+106); bx(b_,ax,'inox',c1-13,c1-10,*sorted((p+s*3,p+s*9)),z+101,z+106)
curtain(0,'y',2614,[-144,-215,-287,-461,-533],[(-374,.35)],(-605,-70))
curtain(0,'y',3401,[-1355,-1470],[(-1594,.5)],(-1720,-1245)); curtain(0,'x',-1200,[5072,5175,5278,5379,5553,5655],[(5466,.35)],(4972,5759))
curtain(0,'x',-820,[3918],[(3983,)],(3807,4049)); curtain(0,'x',-820,[4313],[(4411,.42)],(4264,4509))
curtain(1,'x',-770,[2829,2922,3012,3102,3192],[(2742,.63)],(2654,3279)); curtain(1,'x',-770,[4608,4721,4835],[],(4494,4949)); curtain(1,'y',4961,[-1100,-1203],[(-1288,.6)],(-1375,-1000))
s44=lambda *a:[v+44 for v in a]
curtain(2,'x',-770,s44(2795,2905,3015,3127),[(2752,.63)],(2664,3279)); curtain(2,'x',-770,s44(4636,4734),[],(4589,4874)); curtain(2,'x',-770,s44(5090),[(5220,.63)],(4999,5309))
# lift doors
for i in range(3):
    b_=sc[f'f{i}_open']; z=Z[i]; b_.box('inox',4084,-655,z,4143.5,-651,z+215); b_.box('inox',4144.5,-655,z,4204,-651,z+215); b_.box('inox',4080,-660,z,4084,-638,z+219); b_.box('inox',4204,-660,z,4208,-638,z+219); b_.box('inox',4080,-660,z+215,4208,-638,z+219); b_.box('inox',4222,-640,z+95,4230,-638.5,z+120)
b_=sc['f0_furn']; b_.box('oakn',4082,-845,2,4085,-672,225); b_.box('oakn',4228,-845,2,4231,-672,225); b_.box('mirror',4085,-846,2,4228,-843,225); b_.box('terr60',4082,-846,0,4231,-670,2); b_.box('ceilw',4082,-846,225,4231,-670,228)
# ---------------- round columns
COL={0:[(2164,-1765),(2164,-1195),(2619,-1765),(2164,-770),(2164,-40),(5744,-1765)],1:[(2164,-1765),(2164,-1195),(2619,-1765),(2619,-1195),(3404,-1765),(5744,-1765),(5744,-1195),(5744,-770),(5744,-35)]}
for i,L_ in COL.items():
    for x,y in L_: sc[f'f{i}_walls'].cyl('plaster',x,y,20,Z[i],Z[i]+334,36); sc[f'f{i}_shell'].cyl('concrete',x,y,20,Z[i],Z[i]+334,36)
# ---------------- HPL fins (exact positions from plan inserts) and railings
def seen(L,x,y,t=3): return any(abs(x-a)<t and abs(y-c_)<t for a,c_ in L)
FIN={}
for i in range(3):
    o=json.load(open(f'../work/f{i+1}.json')); L_=[]
    for q in o['ins']:
        if '20mm x 200mm' in q['name']:
            if not q['bb']: continue
            x0,y0,x1,y1=q['bb']; x=(x0+x1)/2+(44 if i==2 else 0); y=(y0+y1)/2
            if not seen([l[:2] for l in L_],x,y): L_.append((x,y,x1-x0,y1-y0,q['rot']))
    FIN[i]=L_
FIN[2]=[]; print('fins',{k:len(v) for k,v in FIN.items()})
for i,L_ in FIN.items():
    b_=sc[f'f{i}_open']; z=Z[i]+(5 if i else 0)
    for x,y,w,d,r in L_:
        if min(w,d)>6: b_.obox('finw',x,y,math.radians(45 if (x<4000)==(y<-900) else 135),20,2,z+3,z+232 if i else 237)
        else: b_.box('finw',x-w/2,y-d/2,z+3,x+w/2,y+d/2,z+(232 if i else 237))
    if L_:
        for xs in(2136,5771):
            ys=[l[1] for l in L_ if abs(l[0]-xs)<14]
            if ys:
                for zz in(z,z+(232 if i else 237)): b_.box('alu',xs-2.5,min(ys)-3,zz,xs+2.5,max(ys)+3,zz+3)
        for yp in(-1795,-8):
            xs=[l[0] for l in L_ if abs(l[1]-yp)<14]
            for lo,hi in((0,3414),(4960,9999)):
                q=[v for v in xs if lo<v<hi]
                if q:
                    for zz in(z,z+(232 if i else 237)): b_.box('alu',min(q)-3,yp-2.5,zz,max(q)+3,yp+2.5,zz+3)
def bars(b_,m,p,q,z0,h,step=9,post=200,bar=(.6,3),fr=(1,5),gap=8,foot=True):
    p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.hypot(*d); a=math.atan2(d[1],d[0]); d/=L; c_=(p+q)/2
    b_.obox(m,*c_,a,L,fr[1],z0+h-fr[0]*1.5,z0+h); b_.obox(m,*c_,a,L,fr[1],z0+gap,z0+gap+fr[0]*1.5)
    n=max(1,round(L/step))
    for k in range(1,n): b_.obox(m,*(p+d*L*k/n),a,bar[0],bar[1],z0+gap,z0+h-1)
    n=max(1,round(L/post))
    for k in range(n+1): b_.obox(m,*(p+d*L*k/n),a,1.4,fr[1],z0,z0+h)
b_=sc['f1_open']
for p,q in(((2152,-820),(2152,-1777)),((2152,-1777),(4022,-1777)),((4976,-1777),(5756,-1777)),((5756,-1777),(5756,-444)),((5756,-316),(5756,-23)),((5076,-23),(5756,-23))): bars(b_,'yel',p,q,384,155,8,195)
b_=sc['f2_open']
for v in F2V:
    x0,y0,x1,y1=v.buffer(6,join_style=2).bounds
    for p,q in(((x0,y1),(x1,y1)),((x1,y1),(x1,y0)),((x1,y0),(x0,y0)),((x0,y0),(x0,y1))): bars(b_,'yel',p,q,772,150,8,195)
bars(b_,'yel',(2137,-820),(2137,-826),768,150)
# F0 yard fence behind the fins (2.4 m vertical bars) with gates
b_=sc['f0_open']
for p,q in(((2154,-1200),(2154,-1776)),((2154,-1776),(2892,-1776)),((3017,-1776),(3389,-1776))): bars(b_,'alu',p,q,0,237,9,250)
def gate(b_,x,y,ang,w,h,m='alu',z=0): d=(math.cos(math.radians(ang)),math.sin(math.radians(ang))); bars(b_,m,(x,y),(x+d[0]*w,y+d[1]*w),z,h,8.5,w)
gate(b_,2892,-1776,-20,122,237)
# escape-stair gates on floors 1, 2
for i in(1,2): gate(sc[f'f{i}_open'],2137,-956,82,128,150,'yel',Z[i])
# ---------------- internal stairs: 12 risers x 16, two flights a storey
RD=30.
for i in range(3):
    b_=sc[f'f{i}_stairs']; z=Z[i]; X0_=3898
    for fl,(y0,y1,s,xs,zs) in enumerate(((-800,-660,-1,X0_,z),(-960,-821,1,3563,z+192))):
        for k in range(11):
            x=xs+s*RD*k; zt=zs+16*(k+1); xa,xb=sorted((x,x+s*RD)); b_.box('ceppo',xa-(3 if s<0 else 0)*0,y0,zt-4,xb,y1,zt); b_.box('ceppo',*(sorted((x,x+s*2))[0],y0,zt-16,sorted((x,x+s*2))[1],y1,zt-4)); b_.box('dark',*(sorted((x+s*3,x+s*6))[0],y0+4,zt-.2,sorted((x+s*3,x+s*6))[1],y1-4,zt+.25))
        x=xs+s*RD*11; b_.box('ceppo',*(sorted((x,x+s*2))[0],y0,zs+176,sorted((x,x+s*2))[1],y1,zs+188))
        # soffit / waist (exposed smooth concrete)
        A=(xs,zs); B_=(xs+s*330,zs+176); t=14
        prof=[(xs,zs),(xs,zs+12)]; 
        for k in range(11): prof+= [(xs+s*RD*k,zs+16*(k+1)-4),(xs+s*RD*(k+1),zs+16*(k+1)-4)]
        prof+=[(xs+s*330,zs+176-22),(xs+s*28,zs-4 if zs%384 else zs)]
        V=Polygon([(p[0]+s*1.2,p[1]) for p in prof]).buffer(0)
        for g_ in polys(V):
            vv,I=earcut(g_)
            for yy in(y0+.3,y1-.3): b_.tri('concrete',np.c_[vv[I.reshape(-1)][:,0],np.full(I.size,yy),vv[I.reshape(-1)][:,1]].reshape(-1,3,3))
            c_=np.array(g_.exterior.coords)
            for a,q in zip(c_,c_[1:]): b_.quad('concrete',(a[0],y0+.3,a[1]),(q[0],y0+.3,q[1]),(q[0],y1-.3,q[1]),(a[0],y1-.3,a[1]))
    b_.box('concrete',3414,-960,z+167,3563,-660,z+188); b_.box('ceppo',3414,-960,z+188,3563,-660,z+192)
    if i<2: b_.box('ceppo',3893,-960,z+379,4049,-660,z+384.2)
    else: b_.box('ceppo',3893,-960,z+379,4049,-660,z+384.2); b_.box('concrete',3893,-960,z+359,4049,-660,z+379)
    # well railing: vertical bars RAL6021
    def slope(y,xa,za,xb,zb):
        n=round(abs(xb-xa)/11.)
        for k in range(n+1): x=xa+(xb-xa)*k/n; zz=za+(zb-za)*k/n; b_.box('grn',x-.4,y-1.5,zz-12,x+.4,y+1.5,zz+108)
        b_.beam('grn',(xa,y,za+110),(xb,y,zb+110),5,1.5); b_.beam('grn',(xa,y,za-14),(xb,y,zb-14),1,22); b_.tube('inox',[(xa,y,za+92),(xb,y,zb+92)],2)
    slope(-803,3898,z+8,3568,z+184); slope(-818,3568,z+200,3898,z+376); b_.box('grn',3563,-820,z+192,3567,-801,z+302)
    b_.tube('inox',[(3898,-667,z+98),(3568,-667,z+274),(3421,-667,z+282),(3421,-953,z+282),(3568,-953,z+290),(3898,-953,z+466)],2)
    if i<2: # guard at lobby edge of the stair opening, floors 1,2
        bars(sc[f'f{i+1}_stairs'],'grn',(3649,-650),(3892,-650),Z[i+1],110,10,240)
bars(sc['f2_stairs'],'grn',(3896,-822),(3896,-958),1152,110,10,140) if False else None
bars(sc['roof_walls'],'grn',(3896,-664),(3896,-800),1152,110,10,140)
# ---------------- escape stairs (steel, RAL1023)
b_=sc['escape']; RT=175-0
def plat(P,z): b_.prism('yel',P,z-4,z); 
for i in range(2):
    z=Z[i]; 
    plat(sbox(1789,-1003,2099,-820).union(sbox(2089,-960,2124,-820)),z+384); plat(sbox(1789,-1482,2089,-1322),z+192)
    for x0,x1,s,ys,zs in((1959,2089,-1,-1003,z),(1789,1919,1,-1322,z+192)):
        for k in range(11):
            yk=ys+s*29*k; zt=zs+16*(k+1); a,c_=sorted((yk,yk+s*29)); b_.box('yel',x0,a,zt-4,x1,c_,zt)
        e0,e1=ys,ys+s*319
        for x in(x0-4,x1+4): b_.beam('yel',(x,e0,zs+4),(x,e1,zs+180),8,30)
        for x in(x0-4,x1+4):
            for k in range(36): t=(k+.5)/36; y=e0+(e1-e0)*t; zz=zs+8+176*t; b_.box('yel',x-.4,y-1.5,zz,x+.4,y+1.5,zz+150)
            b_.beam('yel',(x,e0,zs+158),(x,e1,zs+334),5,1.5); b_.tube('yel',[(x+(6 if x<x0 else -6),e0,zs+98),(x+(6 if x<x0 else -6),e1,zs+274)],2)
    for x in(1785,2093): bars(b_,'yel',(x,-1480),(x,-1322),z+192,150,9,160); b_.box('yel',x-4,-1480,z+162,x+4,-1322,z+192)
    bars(b_,'yel',(1923,-1326),(1955,-1326),z+192,150,9,30)
    # half round landing
    t=np.linspace(np.pi,2*np.pi,33); C_=(1939,-1480); arc=[(C_[0]+160*np.cos(a),C_[1]+160*np.sin(a)) for a in t]; plat(Polygon(arc),z+192)
    for a,q in zip(arc,arc[1:]): b_.quad('yel',(*a,z+162),(*q,z+162),(*q,z+194),(*a,z+194)); b_.quad('yel',(*q,z+162),(*a,z+162),(*a,z+194),(*q,z+194)); b_.beam('yel',(*a,z+341),(*q,z+341),5,1.5)
    b_.tube('yel',[(C_[0]+(p[0]-C_[0])*.96,C_[1]+(p[1]-C_[1])*.96,z+282) for p in arc],2)
    for a in np.linspace(np.pi,2*np.pi,56): b_.obox('yel',C_[0]+160*np.cos(a),C_[1]+160*np.sin(a),a,3,.8,z+192,z+342)
    bars(b_,'yel',(1785,-1003),(1785,-820),z+384,150); bars(b_,'yel',(1785,-820),(2122,-820),z+384,150); bars(b_,'yel',(2093,-960),(2122,-960),z+384,150,9,30); bars(b_,'yel',(2093,-1003),(2093,-960),z+384,150,9,45); bars(b_,'yel',(1923,-1003),(1955,-1003),z+384,150,9,30)
    b_.beam('yel',(1785,-820,z+365),(2124,-820,z+365),8,30); b_.beam('yel',(1785,-820,z+365),(1785,-1003,z+365),8,30)
    if i==1: bars(b_,'yel',(1955,-1003),(2093,-1003),z+384,150,9,90)
for x,y,h in((1938,-976,918),(1938,-1368,918),(1852,-1368,186),(2024,-1368,186)): b_.box('yel',x-10,y-10,-5,x+10,y+10,h)
# flight 1 start plate at ground
# ---------------- furniture
exec(open('furn.py').read())
exec(open('site.py').read())
sc.flatten(('chair','table')); st,n=sc.save('kokis.glb'); print(st,'bytes',n,'nodes',{k:sum(len(x[0]) for L in v.d.values() for x in L) for k,v in sc.g.items()},{k:len(v) for k,v in sc.i.items()})

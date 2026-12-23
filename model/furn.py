def place(grp,buf,x0,y0,x1,y1,f):
    M={'N':lambda P:(x0+P[...,0],y0+P[...,1]),'S':lambda P:(x1-P[...,0],y1-P[...,1]),'E':lambda P:(x0+P[...,1],y1-P[...,0]),'W':lambda P:(x1-P[...,1],y0+P[...,0])}[f]
    for m,L in buf.d.items():
        for T,N_,uv in L: a,c_=M(T); sc[grp].tri(m,np.stack([a,c_,T[...,2]],-1),uv)
SOL=[unary_union([sbox(*w[:4]) for w in W if len(w)<=6 or w[5]==0]) for W,_,_ in FL]
def facing(i,x0,y0,x1,y1,axis=None,near=None):
    R=FL[i][2]; cx,cy=(x0+x1)/2,(y0+y1)/2; d={}
    for f,(dx,dy) in dict(N=(0,1),S=(0,-1),E=(1,0),W=(-1,0)).items():
        if axis=='x' and dx==0 or axis=='y' and dy==0: continue
        h=((x1-x0)*abs(dx)+(y1-y0)*abs(dy))/2; k=0
        while k<400 and not SOL[i].contains(Point(cx+dx*(h+k+1),cy+dy*(h+k+1))): k+=4
        d[f]=k
    return max(d,key=d.get)
def cubby(B,x0,x1,z0,z1,d,nx,nz,t=1.8,back='birch',m='birch'):
    B.box(m,x0,0,z0,x1,1,z1)
    for k in range(nx+1): x=x0+(x1-x0-t)*k/nx; B.box(m,x,1,z0,x+t,d,z1)
    for k in range(nz+1): z=z0+(z1-z0-t)*k/nz; B.box(m,x0+.05,1,z,x1-.05,d-.2,z+t)
def doors(B,x0,x1,z0,z1,d,n,m='birch',hh=None):
    B.box(m,x0,0,z0,x1,d-2,z1)
    for k in range(n):
        a=x0+(x1-x0)*k/n+.2;b=x0+(x1-x0)*(k+1)/n-.2; B.box(m,a,d-2,z0+.2,b,d,z1-.2)
        hx_=b-5 if k%2==0 else a+3.8; hz=hh or (z0+8 if z0>90 else z1-22); B.box('inox',hx_,d,hz,hx_+1.2,d+2.5,hz+14)
def lobby(w,d,cl):
    B=Buf(); B.box('dark',0,2,0,w,d-5,8); n=max(1,round(w/90)); 
    for k in range(n):
        a,b=w*k/n,w*(k+1)/n; cubby(B,a,b,8,125,d,3,3)
    doors(B,0,w,125,240,d,n*2); return B
def tall(w,d,h,m='birch'): B=Buf(); B.box('dark',0,2,0,w,d-5,8); n=max(1,round(w/50)); doors(B,0,w,8,min(h,210) if h>215 else h,d,n,m,105); h>215 and doors(B,0,w,210,h,d,n,m); return B
def kitchen(w,d,cl,sink='l'):
    B=Buf(); n=max(2,round(w/60)); lw=62; B.box('dark',0,3,0,w,d-6,10)
    a,b=(0,w-lw); doors(B,a,b,10,81,d-2,n-1,'white');
    B.box('white',a,0,10,b,2,110); B.box('white',b,0,10,w,2,60); B.box('h'+cl,a,-.4,9,w,0,45); B.box('dark',a,1.6,0,w,3,9); B.box('white',a,2,85,a+2,d,110) if False else None
    B.box('quartz',a,2,81,b-0,d,85); doors(B,b,w,10,51,d-2,1,'white'); B.box('quartz',b,2,51,w,d,55); B.box('white',b-2,0,51,b,d,81)
    def sk(x0,x1,z): 
        B.box('inox',x0,10,z-16,x1,d-8,z-15.5); 
        for q in((x0,10,x0+1,d-8),(x1-1,10,x1,d-8),(x0,10,x1,11),(x0,d-9,x1,d-8)): B.box('inox',q[0],q[1],z-16,q[2],q[3],z+.6)
        B.box('dark',x0+1,11,z+.1,x1-1,d-9,z+.2); xm=(x0+x1)/2; B.tube('inox',[(xm,6,z),(xm,6,z+26),(xm,12,z+30),(xm,24,z+28),(xm,24,z+22)],1.2)
    sk(20,75,85); sk(b+8,w-8,55); B.cyl('inox',b-22,20,9,85,108,20); return B
def trough(w,d,cl):
    B=Buf(); B.box('birch',0,0,0,2,d,60);B.box('birch',w-2,0,0,w,d,60); doors(B,2,w-2,8,42,d-6,max(2,round(w/55)),'h'+cl); B.box('ceramic',0,0,44,w,3,68); B.box('ceramic',0,d-3,44,w,d,60);B.box('ceramic',0,3,44,3,d-3,60);B.box('ceramic',w-3,3,44,w,d-3,60); B.box('ceramic',3,3,44,w-3,d-3,47)
    n=max(2,round(w/52))
    for k in range(n): x=w*(k+.5)/n; B.tube('inox',[(x,3,74),(x,14,74),(x,14,70)],1.1)
    B.box('mirror',2,.2,82,w-2,1,165); return B
def house(w,d,cl):   # N-41: 170x80x210 play library, front at y=d
    B=Buf(); t=2; e,ap=150,210; g=(ap-e)/(w/2); s=25
    def plate(P,y0,m='birch',th=t):
        for g_ in polys(P):
            V,I=earcut(g_); q=V[I.reshape(-1)]
            for y in(y0,y0+th): B.tri(m,np.c_[q[:,0],np.full(len(q),y),q[:,1]].reshape(-1,3,3))
            for R in[g_.exterior,*g_.interiors]:
                c=list(R.coords)
                for (xa,za),(xb,zb) in zip(c,c[1:]): B.quad(m,(xa,y0,za),(xb,y0,zb),(xb,y0+th,zb),(xa,y0+th,za))
    out=Polygon([(0,11),(w,11),(w,e),(w/2,ap),(0,e)]); hole=Polygon([(s,14),(w-s,14),(w-s,e-12),(w/2,ap-31),(s,e-12)])
    plate(out,0); plate(out.buffer(-2.2,join_style=2),t,'h'+cl,.4); plate(out.difference(hole),d-t)
    for x in(0,w-t):
        for q in((x,t,11,x+t,d-t,92),(x,t,137,x+t,d-t,e),(x,t,92,x+t,14,137),(x,d-14,92,x+t,d-t,137)): B.box('birch',*q)
    for a,b in((0,w/2),(w,w/2)): B.quad('birch',(a,-1,e),(b,-1,ap),(b,d+1,ap),(a,d+1,e)); B.quad('birch',(a,-1,e-2),(b,-1,ap-2),(b,d+1,ap-2),(a,d+1,e-2)); B.quad('birch',(a,d+1,e-2),(b,d+1,ap-2),(b,d+1,ap),(a,d+1,e))
    B.box('birch',t,t,11,w-t,d-t,14)
    r=np.random.default_rng(3)
    for x in(t,w-s):
        for z in(45,70,95): B.box('birch',x,t,z-2,x+s-t,d-t,z)
        for z in(14,45,70): bookrow(B,r,x+1,x+s-t-1,t+1,z,30,1,25,21)
    for x in(12,w-12):
        for y in(12,d-12): B.cyl('dark',x,y,4,0,11,10)
    return B
BK=['plred','plblue','plgreen','p120','p220','p230','pvcw']
def bookrow(B,r,x0,x1,y0,z0,dp,rows,pit,hmax=26):
    for k in range(rows):
        x=x0
        while x<x1-4:
            w=r.uniform(1.6,4.2); 
            if r.random()<.75: B.box(BK[r.integers(0,7)],x,y0,z0+k*pit,x+w-.2,y0+dp*r.uniform(.55,.8),z0+k*pit+r.uniform(17,hmax))
            x+=w
def lowunit(w,d,cl,h=70): B=Buf(); B.box('birch',0,0,0,w,d,3); cubby(B,0,w,3,h,d,max(2,round(w/45)),2); r=np.random.default_rng(int(w)); bookrow(B,r,3,w-3,2,5.5,d*.8,2,(h-3)/2,22); B.box('screen',w*.22,1,95,w*.78,5,180) if w>240 else None; return B
def costume(w,d,cl):
    B=Buf(); B.box('birch',0,0,0,w,d,3);B.box('birch',0,0,0,2,d,120);B.box('birch',w-2,0,0,w,d,120);B.box('birch',0,0,0,w,1.5,120);B.tube('inox',[(2,d/2,108),(w-2,d/2,108)],1.3); r=np.random.default_rng(5)
    for k in range(int(w/9)): x=8+k*9; B.box(BK[r.integers(0,7)],x,8,45+r.uniform(-8,8),x+2.5,d-8,104)
    B.box('h'+cl,2,2,3,w-2,d-1,32); return B
def shelves(w,d,h=230):
    B=Buf(); r=np.random.default_rng(int(w)); n=max(1,round(w/100))
    for k in range(n+1): x=(w-4)*k/n; B.box('alu',x,0,0,x+4,3,h);B.box('alu',x,d-3,0,x+4,d,h)
    for k in range(5): z=12+k*(h-20)/4; B.box('steelw',0,0,z,w,d,z+3); 
    for k in range(4):
        z=15+k*(h-20)/4; x=8
        while x<w-40: q=r.uniform(24,42); r.random()<.72 and B.box(['birch','pvcw','p230','p120'][r.integers(0,4)],x,5,z,x+q-3,d-4,z+r.uniform(18,36)); x+=q
    return B
def wcbowl(small):  # local: back y=0; w 36 d 54
    B=Buf(); s=.82 if small else 1; h=30 if small else 42
    def ell(cx,cy,a,b_,z0,z1,m,a1=None,b1=None,n=26):
        a1=a1 or a;b1=b1 or b_; t=np.linspace(0,2*np.pi,n+1)
        for u,v in zip(t,t[1:]): B.quad(m,(cx+a*math.cos(u),cy+b_*math.sin(u),z0),(cx+a*math.cos(v),cy+b_*math.sin(v),z0),(cx+a1*math.cos(v),cy+b1*math.sin(v),z1),(cx+a1*math.cos(u),cy+b1*math.sin(u),z1)); B.tri(m,[[(cx,cy,z1),(cx+a1*math.cos(u),cy+b1*math.sin(u),z1),(cx+a1*math.cos(v),cy+b1*math.sin(v),z1)]])
    ell(18,30*s,11*s,17*s,0 if not small else 6,h-3,'ceramic',17*s,23*s); B.box('ceramic',18-14*s,0,6,18+14*s,16*s,h-3); ell(18,30*s,17.5*s,23.5*s,h-3,h+1,'ceramic'); ell(18,30*s,18*s,24*s,h+1,h+3,'pvcw'); B.box('inox',6,.2,95,30,1.4,111); return B
def basin(w,d,h=62): B=Buf(); B.box('ceramic',0,0,h-14,w,d,h-10);B.box('ceramic',0,0,h-14,2.5,d,h);B.box('ceramic',w-2.5,0,h-14,w,d,h);B.box('ceramic',0,d-2.5,h-14,w,d,h);B.box('ceramic',0,0,h-14,w,8,h);B.tube('inox',[(w/2,4,h),(w/2,4,h+14),(w/2,16,h+13)],1.3);B.cyl('ceramic',w/2,8,5,10,h-14,14);B.box('mirror',2,.2,h+25,w-2,1,h+95); return B
P_=sc.proto('table'); P_.box('birch',-45,-35,53,45,35,55.5); P_.box('birch',-44.6,-34.6,55.5,44.6,34.6,56)
for x in(-40,40):
    for y in(-30,30): P_.cyl('birch',x,y,2.4,0,53,10,False)
P_=sc.proto('chair')   # front = -y
for x in(-14,14):
    for y in(-13,13): P_.cyl('birch',x,y,1.5,0,29 if y<0 else 58,8,True)
P_.box('birch',-17,-16,29,17,15,31); P_.box('birch',-16,12.6,33,16,14.4,60)
_cnt={}
for i in range(3):
    o=json.load(open(f'../work/f{i+1}.json')); R=FL[i][2]; z=Z[i]; g=f'f{i}_furn'; dx=44 if i==2 else 0; done=[]; CH=[];TB=[]
    for q in o['ins']:
        n=q['name']; bb=q['bb']
        if not bb: continue
        x0,y0,x1,y1=bb[0]+dx,bb[1],bb[2]+dx,bb[3]; w,d=x1-x0,y1-y0
        if w<8 or d<8 or not(1700<x0<5900 and -2300<y0<60): continue
        cx,cy=(x0+x1)/2,(y0+y1)/2; k=room_at(R,cx,cy); cl=(R[k][1] if k else '') or '120'; cl='120' if cl=='00' else cl
        key=(n.split(' - ')[0][:16],round(cx/12),round(cy/12))
        if key in done or any(kk[0]==key[0] and abs(kk[1]-key[1])<=1 and abs(kk[2]-key[2])<=1 for kk in done): continue
        ax='x' if w<d else 'y'; B=None; f=None; ln=max(w,d); dp=min(w,d)
        if n.startswith('Table 1'): TB.append((cx,cy,q['rot'])); sc.put(g,'table',cx,cy,z,q['rot'])
        elif 'ETA-STG' in n: CH.append((cx,cy))
        elif 'ארון מבואה גן - 101' in n: x0,x1,y0,y1=3434,3807,-985,-821; B=None; bu=Buf(); [bu.box('birch',3434+k*46.6,-988,0,3434+k*46.6+1.6,-960,min(280,max(60,40+ (3807-3434-k*46.6)*0+280))) for k in range(0)]; done.append(key); continue
        elif 'ארון מבואה' in n:
            if i==1 and 'f1lob' in done: continue
            segs=[(3464,3974),(4114,4224),(4334,4949)] if i==0 else ([(3464,4224)] if i==1 else [(3299,4224),(4334,4560)])
            if ('lob',i) in done: continue
            done.append(('lob',i))
            done.append(('lob',i,0))
            for a,b in segs:
                B=lobby(b-a,45,cl)
                for m,L in B.d.items():
                    for t_ in L: t_[0][...,2]+=z
                place(g,B,a,-440,b,-395,'S')
            continue
        elif 'ארון אש' in n: B=tall(ln,dp,240); f='E' if i==1 else 'W'; f='E'
        elif 'Kitchen w sink' in n:
            f={(0,'121'):'S',(0,'131'):'N',(1,'221'):'W',(1,'231'):'S',(2,'321'):'W',(2,'331'):'E'}.get((i,k)); 
            print('kitchen',i,k,f)
            if f is None: f='S' if w>d and i<2 else ('E' if x0>3955 else 'W')
            B=kitchen(ln,dp,cl)
        elif 'Washtrough' in n: B=trough(ln,dp,cl); f=facing(i,x0,y0,x1,y1,ax)
        elif 'ספריית משחק' in n: B=house(ln,dp,cl); f=facing(i,x0,y0,x1,y1,ax)
        elif 'קופסת תחפושות' in n: B=costume(ln,dp,cl); f=facing(i,x0,y0,x1,y1,ax)
        elif 'רהיט תחת לוח' in n: B=lowunit(ln,dp,cl); f=facing(i,x0,y0,x1,y1,ax)
        elif 'מדפים' in n: B=shelves(ln,dp); f=facing(i,x0,y0,x1,y1,ax)
        elif 'Heigh Kitchen' in n: B=tall(ln,dp,240,'h'+cl); f=facing(i,x0,y0,x1,y1,ax)
        elif 'Low toilet' in n: B=tall(ln,dp,85); f='N'
        elif 'Closet Type' in n: B=tall(ln,dp,220); f=facing(i,x0,y0,x1,y1,ax)
        elif 'Generic Furniture' in n: B=lowunit(ln,dp,cl,70); f=facing(i,x0,y0,x1,y1,ax)
        elif 'אגנית' in n: B=tall(ln,dp,85); f=facing(i,x0,y0,x1,y1,ax)
        elif 'WC-Wall' in n:
            a='x' if w>d else 'y'; f=facing(i,x0,y0,x1,y1,a); B=wcbowl(k in('122','132','222','232','322','332') and 'IRL' not in n); 
            if a=='x': y0,y1=cy-18,cy+18
            else: x0,x1=cx-18,cx+18
            off=9; 
            if f=='S': y1+=off
            if f=='N': y0-=off
            if f=='E': x0-=off
            if f=='W': x1+=off
        elif 'Basin-Wall' in n: f=facing(i,x0,y0,x1,y1); B=basin(w if f in'NS' else d,d if f in 'NS' else w,85 if k=='104' else 62)
        elif 'שרותים כימיים' in n: f=facing(i,x0,y0,x1,y1); B=Buf(); B.box('water',10,8,0,58,55,38); B.box('pvcw',14,12,38,54,52,42); B.box('dark',20,16,42,48,46,42.6)
        elif 'מיכל מים' in n: bu=sc[g]; bu.cyl('water',cx,cy,27,z,z+88,24,True); bu.cyl('water',cx,cy,9,z+88,z+93,14); 
        elif 'וילון' in n: sc[g].box('canvas2',x0,cy-1 if w>d else y0,z+15,x1,cy+1 if w>d else y1,z+205) if w>d else sc[g].box('canvas2',cx-1,y0,z+15,cx+1,y1,z+205); sc[g].tube('inox',[(x0,cy,z+206),(x1,cy,z+206)] if w>d else [(cx,y0,z+206),(cx,y1,z+206)],1.2)
        elif 'שטיח' in n: sc[g].box('rug',x0,y0,z,x1,y1,z+.8)
        elif 'Benchtop-Variable - Left' in n: sc[g].box('birch',x0,y0,z+71,x1,y1,z+74); [sc[g].box('alu',a,b,z,a+4,b+4,z+71) for a in(x0+2,x1-6) for b in(y0+2,y1-6)]; sc[g].box('screen',cx+18,cy-26,z+90,cx+20,cy+26,z+122); sc[g].box('dark',cx+14,cy-3,z+74,cx+18,cy+3,z+92); sc[g].box('dark',cx-22,cy-20,z+74,cx-10,cy+20,z+76)
        elif 'Casework-Benchtop' in n: B=tall(ln,dp,85); f='E'
        elif 'High Cupboard' in n: B=Buf(); doors(B,0,ln,150,240,35,5); f='E'
        elif 'Draftsman' in n or 'Muuto' in n: bu=sc[g]; bu.cyl('dark',cx,cy,28,z+2,z+5,5); bu.cyl('inox',cx,cy,2.5,z+5,z+44,10); bu.cyl('p230' if 'Muuto' in n else 'dark',cx,cy,24,z+44,z+50,24); a=facing(i,x0,y0,x1,y1); bu.box('p230' if 'Muuto' in n else 'dark',cx-(20 if 'Muuto' in n else 24),cy-20 if 'Muuto' not in n else cy-24,z+58,cx-(-20) if 'Muuto' in n else cx-20,cy+20 if 'Muuto' not in n else cy-20,z+90)
        elif 'Salvatori' in n: sc[g].cyl('birch',cx,cy,30,z+40,z+43,30); sc[g].cyl('dark',cx,cy,3,z,z+40,12); sc[g].cyl('dark',cx,cy,18,z,z+1.5,24)
        elif 'Water_Heater' in n: sc[g].cyl('white',cx,cy,17,z+175,z+250,20,True)
        elif 'X_Partition' in n: 
            pass
        elif n.startswith('Kitchen-Toilet') or n.startswith('Basic Gate'): pass
        elif 'Toilet Gate' in n or 'Basic Gate' in n: pass
        else: continue
        done.append(key)
        if B is not None: 
            for m,L in B.d.items():
                for t_ in L: t_[0][...,2]+=z
            place(g,B,x0,y0,x1,y1,f); _cnt[f'{i} {n[:22]}']=_cnt.get(f'{i} {n[:22]}',0)+1
    for x,y in CH:
        t=min(TB,key=lambda t:abs(t[0]-x)+abs(t[1]-y)) if TB else (x,y-1); a=math.radians(t[2]); lx=(t[0]-x)*math.cos(a)+(t[1]-y)*math.sin(a); ly=-(t[0]-x)*math.sin(a)+(t[1]-y)*math.cos(a)
        v=(lx,0) if abs(lx)>abs(ly)*1.05 and abs(ly)<30 else (0,ly); wx,wy=v[0]*math.cos(a)-v[1]*math.sin(a),v[0]*math.sin(a)+v[1]*math.cos(a); sc.put(g,'chair',x,y,z,math.degrees(math.atan2(wy,wx))+90)
    print('floor',i,'tables',len(TB),'chairs',len(CH))
print(_cnt)
# WC partitions 1.5 m high, 13 mm HPL, neutral (from the partition lines on plan); child gates h=104
def pt(i,x0,y0,x1,y1,z0=15,z1=150,m='pvcw'): sc[f'f{i}_furn'].box(m,x0,y0,Z[i]+z0,x1,y1,Z[i]+z1)
pt(0,3078,-1189,3079.3,-1023); pt(0,2990,-1022.6,3003,-1021.3);pt(0,3063,-1022.6,3093,-1021.3);pt(0,3153,-1022.6,3167,-1021.3); pt(0,3005,-1022.6,3061,-1021.3,15,130,'h120');pt(0,3095,-1022.6,3151,-1021.3,15,130,'h120')
pt(0,5421.5,-187,5422.8,-21); pt(0,5341,-189.3,5347,-188);pt(0,5407,-189.3,5437,-188);pt(0,5497,-189.3,5504,-188);pt(0,5349,-189.3,5405,-188,15,130,'h130');pt(0,5439,-189.3,5495,-188,15,130,'h130')
for i,x,dx,s in((1,2317,0,'220'),(2,2317,0,'320')):
    pt(i,2150,-327,2316,-325.7); pt(i,x,-252,x+1.3,-245);pt(i,x,-342,x+1.3,-312);pt(i,x,-408,x+1.3,-402);pt(i,x,-310,x+1.3,-254,15,130,'h'+s);pt(i,x,-400,x+1.3,-344,15,130,'h'+s)
pt(2,5587,-327,5744,-325.7);pt(2,5585,-252,5586.3,-245);pt(2,5585,-342,5586.3,-312);pt(2,5585,-408,5586.3,-402);pt(2,5585,-310,5586.3,-254,15,130,'h330');pt(2,5585,-400,5586.3,-344,15,130,'h330')
pt(1,4373,-1779,4374.3,-1613);pt(1,4279,-1612.3,4298,-1611);pt(1,4358,-1612.3,4388,-1611);pt(1,4448,-1612.3,4477,-1611);pt(1,4300,-1612.3,4356,-1611,15,130,'h230');pt(1,4390,-1612.3,4446,-1611,15,130,'h230')
def cg(i,ax,hx_,hy,L,ang,cl,ch): a=math.radians(ang); c_=(hx_+math.cos(a)*L/2,hy+math.sin(a)*L/2); sc[f'f{i}_furn'].prism('h'+cl,Polygon([(c_[0]+u*math.cos(a)-v*math.sin(a),c_[1]+u*math.sin(a)+v*math.cos(a)) for u,v in((-L/2,-1),(L/2,-1),(L/2,1),(-L/2,1))]),Z[i]+8,Z[i]+104)
cg(0,'x',2989,-822,88,-80,'120',0);cg(0,'x',5249,-203,86,-20,'130',0);cg(0,'x',5249,-406,86,-20,'130',0);cg(1,'y',2509,-411,92,160,'220',0);cg(1,'x',4579,-1420,88,-100,'230',0);cg(2,'y',2514,-411,92,160,'320',0);cg(2,'y',5389,-411,92,20,'330',0)
# under-stair cabinet facing the entrance hall, 393 long (carpentry: 180-290 high)
b_=sc['f0_furn']; xa,xb=3434,3807
for k in range(8): a=xa+(xb-xa)*k/8; b=xa+(xb-xa)*(k+1)/8; b_.box('birch',a+.2,-988,8,b-.2,-986,min(268,180+max(0,(a+b)/2-3573)*.46)); b_.box('inox',b-5,-990.5,100,b-3.8,-988,114)
b_.box('birch',xa,-986,0,xb,-960,8); b_.box('plaster',xa,-985.6,8,xb,-985.1,280)
# systems niche doors in lobbies and shaft doors
for i in range(3): g=sc[f'f{i}_furn']; z=Z[i]; g.box('door',4240,-435,z+4,4283,-433,z+210); g.box('door',4295,-435,z+4,4318,-433,z+210); g.box('door',4225,-435,z+210,4333,-433,z+259); g.box('inox',4277,-437,z+100,4279,-435,z+112)
b_=sc['f0_furn']; b_.box('door',4080,-998,6,4161,-996,212); b_.box('door',4162,-998,6,4243,-996,212); b_.box('plaster',4080,-998,212,4243,-994,334); b_.box('red',4150,-999.5,95,4157,-998,110);b_.box('red',4166,-999.5,95,4173,-998,110)

_nl=0
for i,(W,O,R) in enumerate(FL):
    for k,(t_,c_,h_,rs) in R.items():
        if t_!='cls': continue
        x0,y0,x1,y1=max(rs,key=lambda q:(q[2]-q[0])*(q[3]-q[1])); w,d=x1-x0,y1-y0; nx,ny=max(2,round(w/190)),max(2,round(d/190))
        for a in range(nx):
            for b in range(ny):
                x,y=x0+w*(a+.5)/nx,y0+d*(b+.5)/ny; sc[f'f{i}_ceil'].cyl('lamp',x,y,30,Z[i]+h_-1.5,Z[i]+h_-.4,28); _nl+=1
print('class luminaires',_nl)

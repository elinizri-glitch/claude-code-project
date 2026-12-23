G=-.0; b_=sc['site']; BLD=sbox(2599,-1805,4974,5).union(sbox(4969,-1215,5784,5)).difference(sbox(2590,-1810,3389,-1215))
gz=zp['N1','green'].buffer(2); conc=zp['N1','conc']; 
road=sbox(-1200,-3300,8800,700)
allz=unary_union([zp['N1',k].buffer(3).buffer(-1.5) for k in('lightblue','pink','darkblue','yellow')])
site=unary_union([Polygon([(820,-1000),(820,150),(900,200),(1150,225),(2840,250),(5160,275),(5170,310),(6080,320),(6080,-2800),(4965,-2800),(4440,-3050),(4440,-2065),(1460,-2065),(1460,-1000)]),sbox(-1200,-1190,1500,-992),sbox(4440,-3060,8800,-2790)])
left=site.difference(BLD); b_.flat('street',road.difference(site),-14); b_.flat('street',sbox(-14000,-19000,22000,17000).difference(road),-14.2)
g=gz.intersection(left); left=left.difference(g); b_.flat('plant',g,3); 
for p in polys(g):   # shrub clumps
    b2=p.buffer(-14); rr=np.random.default_rng(11); x0,y0,x1,y1=p.bounds
    for _ in range(int(p.area/9000)):
        q=Point(rr.uniform(x0,x1),rr.uniform(y0,y1))
        if b2.contains(q): sc.put('trees','bush%d'%rr.integers(0,3),q.x,q.y,2,rr.uniform(0,360))
# edging strip
ed=g.boundary.buffer(5).intersection(left); b_.prism({'side':'coping','top':'coping'},ed,-6,6); left=left.difference(ed)
for k in('yellow','darkblue','lightblue','pink'):
    q=zp['N1',k].buffer(3).buffer(-1.5).intersection(left); left=left.difference(q); b_.flat('r_'+k,q.simplify(.6),0)
sandbox('site',zp['N1','sand'],0)
b_.flat('paving',left.simplify(.3),-.4)
wl=conc.simplify(1.5).difference(sbox(4760,-2800,4985,-2060)).difference(BLD.buffer(5)); b_.prism({'side':'coping','top':'coping'},wl,-14,45)
encl=conc.intersection(sbox(4760,-2800,4985,-2060)); b_.prism('concrete',encl.simplify(1),-10,200)
def fence(P,h=200,z=0,m='alu'):
    for a,c_ in zip(P,P[1:]): bars(b_,m,a,c_,z,h,9,250,(.6,4),(1,5),8)
fence([(-1200,-992),(820,-992),(820,150),(900,200),(1150,225),(2840,250),(5160,275),(5170,310),(6080,320),(6080,-2800),(8800,-2800)],200,0)
fence([(820,-660),(1520,-660),(1800,-750),(1930,-750),(1930,-1035),(2491,-1035)]); fence([(2576,-1035),(2596,-1035)]); gate(b_,2491,-1035,-65,84,200)
fence([(1950,-1035),(1950,-1365),(2138,-1365)]); fence([(2138,-1035),(2138,-1190)]); fence([(1460,-1600),(1460,-1700)]); fence([(1460,-1945),(1460,-2065),(4440,-2065),(4440,-3050)]); gate(b_,1460,-1700,-15,120,200); gate(b_,1460,-1945,15,120,200)
fence([(4965,-1810),(4965,-2360)]); gate(b_,4965,-2360,195,130,200); fence([(4980,-2800),(6080,-2800)]); fence([(5786,-1025),(5834,-1025)]); fence([(5920,-1025),(6080,-1025)]); gate(b_,5834,-1025,-70,84,200); fence([(2840,250),(2840,160)]); fence([(2840,40),(2840,8)]); gate(b_,2840,160,200,115,200)
# trees
rr=np.random.default_rng(4)
def leafq(B,c_,s,n):
    for _ in range(n):
        u=rr.normal(size=3);u/=np.linalg.norm(u); v=np.cross(u,rr.normal(size=3)); v/=np.linalg.norm(v); w=np.cross(u,v); p=c_
        q=[p-v*s-w*s,p+v*s-w*s,p+v*s+w*s,p-v*s+w*s]; B.quad('leaf',*q,uv=[(0,0),(1,0),(1,1),(0,1)])
def tree(name,H_,R_,tr,n):
    B=sc.proto(name); B.cyl('bark',0,0,tr,0,H_*.45,10,False,tr*.7)
    for k in range(6): a=k*1.05+rr.uniform(-.2,.2); B.tube('bark',[(0,0,H_*.4),(math.cos(a)*R_*.35,math.sin(a)*R_*.35,H_*.62),(math.cos(a)*R_*.62,math.sin(a)*R_*.62,H_*.78)],tr*.35,6)
    for _ in range(n):
        d=rr.normal(size=3); d/=np.linalg.norm(d); r=rr.uniform(.45,1)**.5; leafq(B,np.array([0,0,H_*.72])+d*r*np.array([R_,R_,H_*.27]),R_*.2,2)
tree('treeA',480,170,7,190); tree('treeB',540,190,8,210); tree('treeBig',760,330,22,300)
for k in range(3):
    B=sc.proto('bush%d'%k)
    for _ in range(12): d=rr.normal(size=3);d[2]=abs(d[2]); d/=np.linalg.norm(d); leafq(B,d*np.array([24,24,30+8*k])*rr.uniform(.4,1)+np.array([0,0,8]),15,1)
for k,(x,y) in enumerate(((2256,192),(2665,196),(3165,200),(3722,198),(4285,208),(4828,233),(5406,236),(5996,-817),(5995,-276),(5989,230),(6030,-1380),(1531,-1395),(942,-941),(1302,-776),(1665,-952))): sc.put('trees','treeA' if k%2 else 'treeB',x,y,0,k*47)
sc.put('trees','treeBig',4545,-2271,0,20); sc.put('trees','treeBig',4510,-2833,0,130)
# benches, seats, bike racks, bins
def bench(B,x0,y0,x1,y1,z=0,ang=0):
    cx,cy=(x0+x1)/2,(y0+y1)/2; a=math.radians(ang)
    for k in range(5): v=(k-2)*(y1-y0)/5.2; B.obox('hplwood',cx-v*math.sin(a),cy+v*math.cos(a),a,x1-x0,(y1-y0)/6.2,z+41,z+45)
    for u in(-.38,.38): B.obox('alu',cx+u*(x1-x0)*math.cos(a),cy+u*(x1-x0)*math.sin(a),a,6,(y1-y0)*.9,z,z+41)
bench(b_,5149,-1286,5283,-1216);bench(b_,3403,-2056,3538,-1985);bench(b_,3546,-2056,3681,-1985); bench(b_,2496,-714,2630,-649,0,90)
for x,y,l,a in((2300,-1355,130,-25),(2415,-1415,70,-38),(2510,-1508,70,-55),(2578,-1635,130,-70)): bench(b_,x-l/2,y-32,x+l/2,y+32,0,a)
for k in range(6): x=1535+k*100; b_.tube('inox',[(x,-2050,0),(x,-2050,75),(x+36,-1996,75),(x+36,-1996,0)],2.4,10)
for y in(-2430,-2690):
    b_.box('plgreen',4815,y-50,18,4940,y+50,118); b_.prism('dark',sbox(4811,y-54,4944,y+54),118,126); [b_.cyl('dark',x,yy,9,0,18,10) for x in(4828,4928) for yy in(y-38,y+38)]
# umbrellas
def umb(B,x,y,z,m='canvas'):
    B.cyl('alu',x,y,3.2,z,z+262,12); B.cyl('coping',x,y,32,z,z+10,20); t=[math.radians(30+60*k) for k in range(7)]; r=123
    for a,c_ in zip(t,t[1:]): p=(x+r*math.cos(a),y+r*math.sin(a),z+212); q=(x+r*math.cos(c_),y+r*math.sin(c_),z+212); B.tri(m,[[p,q,(x,y,z+260)]]); B.quad(m,(p[0],p[1],z+202),(q[0],q[1],z+202),q,p); B.beam('alu',(x,y,z+256),p,1.6,1.6)
umb(b_,1961,-532,0); umb(b_,5655,-1605,0); umb(sc['f1_furn'],3807,-1238,384); umb(sc['f1_furn'],5482,-760,384); umb(sc['f2_furn'],3200,-1367,768); umb(sc['f2_furn'],4555,-1367,768)
# play equipment
def deckhouse(B,x,y,ang,z,m='plred',steps=True,slide=True,wd=110,h=95,sl=1):
    a=math.radians(ang); T=lambda u,v:(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)); O_=lambda mt,u,v,lx,ly,z0,z1:B.obox(mt,*T(u,v),a,lx,ly,z+z0,z+z1)
    for u in(-wd/2,wd/2):
        for v in(-wd/2,wd/2): O_('birch',u,v,9,9,0,215)
    O_('birch',0,0,wd,wd,h-4,h); 
    for v in(-wd/2,wd/2):
        O_('plblue',0,v,wd-9,2,h+4,h+60)
    p=[T(u,v) for u,v in((-wd/2-10,-wd/2-10),(wd/2+10,-wd/2-10),(wd/2+10,wd/2+10),(-wd/2-10,wd/2+10))]; r0,r1=T(-wd/2-10,0),T(wd/2+10,0); zt=z+215; ap=z+262
    B.quad(m,(*p[0],zt),(*p[1],zt),(*r1,ap),(*r0,ap)); B.quad(m,(*p[2],zt),(*p[3],zt),(*r0,ap),(*r1,ap)); B.tri(m,[[(*p[1],zt),(*p[2],zt),(*r1,ap)],[(*p[3],zt),(*p[0],zt),(*r0,ap)]])
    if slide:
        n=12; P=[(wd/2+4+165*(k/n),h*(1-k/n)**1.35+(14 if k<n else 12)*.9) for k in range(n+1)]
        for (u0,z0),(u1,z1) in zip(P,P[1:]):
            B.quad('plgreen',(*T(u0,-24),z+z0),(*T(u1,-24),z+z1),(*T(u1,24),z+z1),(*T(u0,24),z+z0))
            for v in(-24,24): B.quad('plgreen',(*T(u0,v),z+z0-3),(*T(u1,v),z+z1-3),(*T(u1,v),z+z1+16),(*T(u0,v),z+z0+16)); 
        O_('birch',wd/2+160,0,6,40,0,11)
    if steps:
        for k in range(5): O_('birch',-wd/2-10-15*(4-k),0,17,62,h*(k+1)/6-3,h*(k+1)/6)
        for v in(-31,31): B.beam('birch',(*T(-wd/2,v),z+h-4),(*T(-wd/2-82,v),z+4),4,12); B.tube('inox',[(*T(-wd/2,v),z+h+55),(*T(-wd/2-75,v),z+62),(*T(-wd/2-75,v),z)],1.8)
def net(B,x0,y0,x1,y1,z,h=150):
    cx,cy=(x0+x1)/2,(y0+y1)/2; w=x1-x0
    for x in(x0+8,x1-8): B.cyl('birch',x,cy,5.5,z,z+h+12,12)
    B.tube('birch',[(x0+4,cy,z+h),(x1-4,cy,z+h)],4.5,10); L=(y1-y0)/2
    for s in(-1,1):
        for k in range(6): x=x0+18+(w-36)*k/5; B.tube('rope',[(x,cy,z+h),(x,cy+s*L,z)],1.1,6)
        for k in range(1,7): t=k/7; B.tube('rope',[(x0+18,cy+s*L*t,z+h*(1-t)),(x1-18,cy+s*L*t,z+h*(1-t))],1.1,6)
def seesaw(B,cx,cy,z,L=200,ang=0):
    a=math.radians(ang); c_,s=math.cos(a),math.sin(a); B.box('dark',cx-14,cy-14,z,cx+14,cy+14,z+34); t=.13
    e=[(cx+c_*u,cy+s*u,z+42+u*t) for u in(-L/2,L/2)]; B.beam('plred',e[0],e[1],14,7)
    for q in e: B.cyl('plblue',q[0],q[1],15,q[2]+3,q[2]+8,18); 
    for u in(-L/2+30,L/2-30): zz=z+45+u*t; B.tube('inox',[(cx+c_*u-s*16,cy+s*u+c_*16,zz+26),(cx+c_*u+s*16,cy+s*u-c_*16,zz+26)],1.6); B.tube('inox',[(cx+c_*u,cy+s*u,zz),(cx+c_*u,cy+s*u,zz+26)],1.6)
b1,b2=sc['f1_furn'],sc['f2_furn']
deckhouse(b1,2805,-1530,0,384); net(b1,3336,-1569,3500,-1359,384); net(b1,4587,-374,4750,-164,384); seesaw(b1,3805,-1594,384); seesaw(b1,5614,-232,384,200,90); deckhouse(b1,5085,-240,-52,384,'plblue')
net(b2,2706,-1472,2870,-1262,768); deckhouse(b2,3760,-1425,90,768,'plred',False); deckhouse(b2,4050,-1425,180,768,'plblue',True,False)
for y in(-1465,-1385): b2.tube('rope',[(3815,y,768+150),(3995,y,768+150)],1.6)
for k in range(11): b2.box('birch',3818+k*16,-1465,768+91-3*math.sin(math.pi*(k+.5)/11)*3,3832+k*16,-1385,768+94-9*math.sin(math.pi*(k+.5)/11))
seesaw(b2,4073,-1124,768)
for x in(4905,5195):  # swing frame with nest seat
    for yy in(-1428,-1233): b2.tube('birch',[(x,-1330,768+205),(x,yy,768)],4.5,10)
b2.tube('birch',[(4900,-1330,768+205),(5200,-1330,768+205)],4.5,10); t=[2*math.pi*k/28 for k in range(29)]; b2.tube('rope',[(5050+50*math.cos(a),-1330+50*math.sin(a),768+45) for a in t],3,8)
for k in range(-4,5): r=(50**2-(k*10)**2)**.5; b2.tube('rope',[(5050+k*10,-1330-r,813),(5050+k*10,-1330+r,813)],.8,6); b2.tube('rope',[(5050-r,-1330+k*10,813),(5050+r,-1330+k*10,813)],.8,6)
for sx in(-1,1):
    for sy in(-1,1): b2.tube('rope',[(5050+sx*36,-1330+sy*36,813),(5050+sx*40,-1330,973)],.9,6)
deckhouse(b_,1990,-420+60,200,0,'plred'); net(b_,1620,-560,1784,-350,0); net(b_,5350,-2560,5514,-2350,0); deckhouse(b_,5480,-1760+10,-60,0,'plblue')
# terrace planters
for n,gn,z in(('N2','f1_furn',384),('N3','f2_furn',768)):
    for p in polys(zp[n,'green']):
        x0,y0,x1,y1=p.bounds; w,d=x1-x0,y1-y0; B=sc[gn]
        if p.area/(w*d)>.9: B.prism({'side':'alu','top':'earth'},sbox(x0,y0,x1,y1),z,z+45); n_=max(3,int(max(w,d)/28)); [sc.put(gn,'bush%d'%(k%3),x0+w*(k+.5)/n_ if w>d else (x0+x1)/2,(y0+y1)/2 if w>d else y0+d*(k+.5)/n_,z+42,k*70) for k in range(n_)]
        else:
            q=p.buffer(-9); 
            for c_ in polys(q): cx,cy=c_.centroid.x,c_.centroid.y; r=min(38,max(14,(c_.area/math.pi)**.5+9)); B.cyl('p220' if r<27 else 'coping',cx,cy,r*.8,z,z+50,28,False,r); B.flat('earth',Point(cx,cy).buffer(r*.96),z+46); [sc.put(gn,'bush%d'%k,cx+(k-1)*r*.4,cy,z+44,k*50) for k in range(3)]
# ---------------- roof
R_=sc['roof_walls']; z=1152; RW=[(2124,-985,2149,5,'conc',0,155),(2124,-20,5784,5,'conc',0,155),(5759,-985,5784,5,'conc',0,155),(2124,-985,3394,-960,'conc',0,155),(4264,-985,5784,-960,'conc',0,155),(3389,-985,3414,-640,'conc'),(3389,-985,4269,-960,'conc'),(3389,-660,3768,-640,'conc'),(3763,-660,3788,-324,'conc'),(3763,-349,4269,-324,'conc'),(4244,-985,4269,-324,'conc'),(4049,-880,4069,-640,'conc'),(4049,-660,4264,-640,'conc'),(4049,-880,4264,-860,'conc')]
RR={'401':('dry','',450,[(3788,-640,4049,-349),(4049,-640,4244,-349)]),'st4':('stair','',450,[(3414,-960,4049,-660)]),'l4':('shaft','',450,[(4069,-860,4244,-660)]),'m4':('store','',450,[(4049,-960,4244,-880)])}
RO=[dr('x',(-349,-324),3900,4030,210,'esc',0,1,ang=0),dict(r=(4244,-840,4269,-690),z=(370,440),k='louver',ax='y',col=None),dict(r=(3923,-985,4043,-960),z=(320,390),k='louver',ax='x',col=None),op(4084,-660,4204,-640,0,215)]
def rf(i,R,x,y,nx,ny,zm):
    k=room_at(R,x,y); return ('render' if not any(sbox(*w[:4]).buffer(1).contains(Point(x,y)) for w in RW) or True else None) if k is None else ({'shaft':'concrete'}.get(R[k][0]) or ('skirtpt' if zm<9 and R[k][0]=='dry' else 'plaster'))
walls('roof_walls',None,2,RW,RO,RR,z,470,rf,(0,9,155,470),True)
rb=sc['roof_floor']; rb.prism({'side':'concrete','bot':'ceilw'},roofs,z-50,z-25); rb.prism({'side':'concrete'},roofs,z-25,z-5); head=sbox(3394,-985,4269,-640).union(sbox(3768,-660,4269,-324)); rb.flat('gravel',roofs.difference(head),z-4); rb.flat('terr80',unary_union([sbox(*q) for q in RR['401'][3]]),z+.1)
top=sc['roof_top']; hd=head; top.flat('concrete',hd,z+470.1); top.flat('ceilw',hd.buffer(-24,join_style=2),z+450,False); top.flat('gravel',hd.buffer(-26,join_style=2),z+481); rim=hd.difference(hd.buffer(-25,join_style=2)); top.prism({'side':'render','top':'coping'},rim,z+470,z+520); top.prism({'side':'coping','top':'coping','bot':'coping'},hd.buffer(3,join_style=2).difference(hd.buffer(-28,join_style=2)),z+520,z+523)
cop=unary_union([sbox(*w[:4]) for w in RW[:5]]).difference(head).buffer(3.4,join_style=2); R_.prism({'side':'coping','top':'coping','bot':'coping'},cop.difference(head.buffer(1)),z+155,z+158)
b_=sc['roof_open']
for o in RO:
    if o['k']=='door': leaf(b_,o,z)
    if o['k']=='louver':
        r=o['r']; ax=o['ax']; u0,u1=(r[0],r[2]) if ax=='x' else (r[1],r[3]); pf=(4263 if ax=='y' else -979); frame(b_,ax,pf-3.5,pf+3.5,u0,u1,z+o['z'][0],z+o['z'][1],4,'steelw'); e=3.5 if ax=='y' else -3.5
        for q2 in np.arange(z+o['z'][0]+5,z+o['z'][1]-6,7): b_.quad('alu',*(((pf-e,u0+4,q2+6),(pf-e,u1-4,q2+6),(pf+e,u1-4,q2),(pf+e,u0+4,q2)) if ax=='y' else ((u0+4,pf-e,q2+6),(u1-4,pf-e,q2+6),(u1-4,pf+e,q2),(u0+4,pf+e,q2))))
# AC screen, expanded metal in RAL9010 frame, height 4.5 m incl. top
def scr(p,q,z0,z1):
    n=max(1,round(math.hypot(q[0]-p[0],q[1]-p[1])/150))
    for k in range(n+1): x,y=p[0]+(q[0]-p[0])*k/n,p[1]+(q[1]-p[1])*k/n; b_.box('steelw',x-4,y-4,z0,x+4,y+4,z1)
    for zz in(z0+12,(z0+z1)/2,z1-4): b_.beam('steelw',(*p,zz),(*q,zz),6,6)
    b_.quad('expand',(*p,z0+12),(*q,z0+12),(*q,z1-4),(*p,z1-4))
scr((3049,-960),(3049,-324),z,z+470); scr((3049,-324),(3764,-324),z,z+470); b_.quad('expand',(3049,-324,z+468),(3764,-324,z+468),(3764,-640,z+468),(3049,-640,z+468)); b_.quad('expand',(3049,-640,z+468),(3390,-640,z+468),(3390,-960,z+468),(3049,-960,z+468))
for x in np.arange(3049,3764,143): b_.beam('steelw',(x,-324,z+466),(x,-640 if x>3390 else -960,z+466),6,8)
for k in range(5): x=3110+k*125; y=-430; b_.box('steelw',x,y-40,z+14,x+98,y,z+150); b_.cyl('dark',x+34,y-20,16,z+150,z+151,20); b_.cyl('dark',x+70,y-20,16,z+150,z+151,20); b_.box('alu',x+5,y-40.6,z+30,x+93,y-40,z+138)
# pergola
P=sc['pergola']
def hea(p,q,zt): p=np.array(p,float);q=np.array(q,float); P.beam('steelw',(*p,zt-.5),(*q,zt-.5),14,.9); P.beam('steelw',(*p,zt-12.8),(*q,zt-12.8),14,.9); P.beam('steelw',(*p,zt-6.6),(*q,zt-6.6),.6,11.6)
XB=[2133+404*k for k in range(10)]
for x in XB: 
    hea((x,-986),(x,-1487),1140); P.cyl('steelw',x,-1286,1.6,1140,1146,8); P.tube('steelw',[(x,-986,1290),(x,-1286,1141)],1.3,8); P.box('steelw',x-9,-987,1278,x+9,-985,1300)
hea((XB[0]-7,-1487),(XB[-1]+7,-1487),1140); hea((XB[0]-7,-993),(XB[-1]+7,-993),1140); hea((XB[0],-1286),(XB[-1],-1286),1140)
for a,c_ in zip(XB,XB[1:]):
    n=int((c_-a-20)/16.7)
    for k in range(n): x=a+12+k*(c_-a-24)/(n-1); P.beam('alu',(x-3.6,-1000,1131),(x-3.6,-1480,1131),.4,3) ; P.quad('alu',(x-3.6,-1480,1136),(x+4,-1480,1129),(x+4,-1000,1129),(x-3.6,-1000,1136))
# yellow rain pipes, service cabinets, hose reels, roof ladder rail
b_=sc['roof_open']; g=sc['pipes']
for x in(4931,3390): g.cyl('yel',x,16,8,0,1130,18); g.box('yel',x-15,6,1130,x+15,28,1160); [g.box('yel',x-10,5,zz,x+10,18,zz+3) for zz in range(150,1130,300)]
g.cyl('yel',4279,-932,5,1158,1596,14); g.box('yel',4270,-945,1596,4290,-919,1622)
for i,(x,y) in enumerate(((2670,5),(5784,-1196))): b2=sc['pipes']; b2.box('red',*( (2631,5,78,2709,31,156) if i==0 else (5784,-1235,78,5810,-1157,156)))

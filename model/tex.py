# material library: colours sampled from the shades list, samples from the PDF where available
import numpy as np, cv2, json
from scipy.ndimage import gaussian_filter as G
M='../work/mat/'; rng=np.random.default_rng(7); N=1024
def rd(n): return cv2.imread(M+n)[:,:,::-1].astype(float)
def med(n,box): a=rd(n); h,w=a.shape[:2]; x0,y0,x1,y1=box; return np.median(a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)].reshape(-1,3),0)
SW={'mirage':med('p1_29.png',(.4,.2,.9,.6)),'toast':med('p1_30.png',(.4,.2,.9,.6)),'c120':med('p1_28.png',(.4,.2,.9,.6)),'c130':med('p1_32.png',(.4,.2,.9,.6)),'c220':med('p1_33.png',(.4,.1,.9,.5)),'c230':med('p1_34.png',(.4,.1,.9,.5)),'c320':med('p1_36.png',(.4,.1,.9,.5)),'c330':med('p1_37.png',(.4,.1,.9,.5)),
'ral9010':med('p2_50.png',(.1,.5,.9,.9)),'ral1023':med('p2_48.png',(.1,.5,.9,.9)),'ral6021':med('p4_75.png',(.1,.5,.9,.9)),'ral7015':med('p4_73.png',(.1,.5,.9,.9)),'h320':med('p5_83.png',(.1,.1,.9,.9)),'g120':med('p3_58.png',(.1,.05,.9,.4)),'g130':med('p3_60.png',(.1,.05,.9,.4))}
g=rd('p3_61.png'); H=g.shape[0]
def gs(col,row): x=[.18,.5,.8][col]; y=[.105,.25,.4,.545,.695,.85][row]; return np.median(g[int((y-.01)*H):int((y+.01)*H),int((x-.05)*H):int((x+.05)*H)].reshape(-1,3),0)
SW['g230']=gs(1,0); SW['g220']=gs(1,2); SW['g320']=gs(2,5); SW['g330']=np.array([172,199,121.])
json.dump({k:[round(float(x)) for x in v] for k,v in SW.items()},open('swatches.json','w')); print({k:'#%02x%02x%02x'%tuple(int(round(x)) for x in v) for k,v in SW.items()})
def noise(s,n=N): 
    a=G(rng.standard_normal((n,n)),s,mode='wrap'); return a/a.std()
def norm(h,k,name):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k
    n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); save((n*.5+.5)*255,name,88)
def save(a,name,q=82): cv2.imwrite(f'tex/{name}.jpg',np.clip(a,0,255).astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,q])
def tone(c,h): return np.asarray(c)[None,None,:]*(1+h[...,None])
def seamless(a,n):   # blend edges so the photo sample tiles
    a=cv2.resize(a,(n,n),interpolation=cv2.INTER_AREA).astype(float); lo=G(a,(n/8,n/8,0)); a=a-lo+a.mean((0,1))
    b=np.roll(a,(n//2,n//2),(0,1)); r=np.minimum(np.arange(n),n-1-np.arange(n))/(n*.12); w=np.clip(np.minimum.outer(r,r),0,1)[...,None]; w=w*w*(3-2*w); return a*w+b*(1-w)
# acrylic render: fine mineral grain
gr=noise(1.1)*.7+noise(2.2)*.5; h=np.tanh(gr); save(tone(SW['mirage'],h*.028+noise(60)*.006),'render',86); norm(h,.75,'render_n')
# interior plaster
h=noise(2.5)*.5+noise(7)*.5; save(tone(SW['toast'],h*.006),'plaster',86); 
# exposed concrete: formwork panels 1.2x2.4? texture = 2.4x2.4 m
c=noise(90)*.045+noise(25)*.03+noise(5)*.018+noise(1)*.02; hh=noise(3)*.15
for x in(0,N//2): 
    c[:,max(0,x-1):x+2]-=.16; hh[:,max(0,x-1):x+2]-=2
c[0:2]-=.16; hh[0:2]-=2
for y in(N//8,3*N//8,5*N//8,7*N//8):
    for x in(N//8,3*N//8,5*N//8,7*N//8):
        yy,xx=np.ogrid[:N,:N]; d=np.hypot(yy-y,xx-x); m=d<6; c[m]-=.28; hh[m]-=3; c[(d>=6)&(d<8)]-=.08
for _ in range(500):
    y,x=rng.integers(0,N,2); r=rng.integers(1,3); cv2.circle(c,(int(x),int(y)),int(r),float(c[y,x]-.13),-1)
save(tone([158,156,151],c),'concrete',84); norm(hh,.5,'concrete_n')
# blocks 40x20, texture 0.8x0.8 (2 courses x 4 rows)
n=1024; b=np.zeros((n,n)); t=rng.normal(0,.05,(4,2)); hh=np.zeros((n,n))
yy,xx=np.mgrid[:n,:n]; row=yy//(n//4); xs=(xx+(row%2)*n//4)%n; col=xs//(n//2); b=t[row,col]; m=((yy%(n//4))<14)|((xs%(n//2))<14)
p=noise(2)*.05+noise(5)*.03; a=tone([171,168,160],b+p); a[m]=(np.array([196,193,186])*(1+noise(2)[...,None]*.02))[m]; save(a,'block',80); hh=noise(2)*.5; hh[m]=-4; norm(G(hh,1,mode='wrap'),.5,'block_n')
# gypsum board (green = moisture board in plans) 1.2 x 2.4 joints -> texture 1.2x1.2
a=tone([206,209,205],noise(3,512)*.008); a[:,:9]=[232,231,226]; a[::64,30:34]=[190,190,186]; save(a,'gyps')
# real samples
save(seamless(rd('p3_59.png'),512),'cork',84)
te=seamless(rd('p2_45.png'),512)
def slab(sz,name,div):
    a=np.tile(te,(2,2,1)); k=a.shape[0]//div; hh=np.zeros(a.shape[:2])
    for i in range(div): a[i*k:i*k+3]=a[i*k:i*k+3]*.35+np.array([120,118,112])*.65; a[:,i*k:i*k+3]=a[:,i*k:i*k+3]*.35+np.array([120,118,112])*.65
    save(a,name,80)
slab(.8,'terr80',2); slab(.6,'terr60',2)
ce=rd('p2_44.png'); ce=ce[:int(ce.shape[0]*.88)]; save(seamless(ce,768),'ceppo',82)
# PVC oak planks, base tone from sample
o=rd('p3_57.png'); oc=o.mean((0,1)); W=np.zeros((N,N,3))
for r in range(8):
    k=N//8; off=int(rng.integers(0,N)); 
    s=cv2.resize(o[int(rng.integers(0,60)):][:120,:],(N,k),interpolation=cv2.INTER_CUBIC).astype(float); 
    if rng.random()<.5: s=s[:,::-1]
    if rng.random()<.5: s=s[::-1]
    f=np.linspace(0,1,80)[None,:,None]; s[:,:80]=s[:,:80]*f+s[:,-1:]*(1-f)
    s=(s-s.mean((0,1)))*.7+oc*(1+rng.normal(0,.05)); s=np.roll(s,off,1); s[:2]*=.7; s[:,off:off+2]*=.7; W[r*k:(r+1)*k]=s
save(W,'oak',82)
b=rd('p4_76.png'); lo=cv2.GaussianBlur(b,(0,0),60); b2=b-lo+b.mean((0,1)); b2=np.concatenate([b2,b2[:,::-1]],1); b2=np.concatenate([b2,b2[::-1]],0); save(cv2.resize(b2,(1024,672),interpolation=cv2.INTER_CUBIC),'birch',84)
# bamboo: 10 half-round slats per 0.4 m, colours from sample
bs=rd('p4_71.png'); bc=bs.reshape(-1,3); bm=np.median(bc,0); n=1024; x=np.arange(n); k=n/10; ph=(x%k)/k; prof=np.sqrt(np.clip(1-(2*ph-1)**2,0,1)); fib=G(rng.standard_normal((n,n)),(40,1.0),mode='wrap'); fib/=fib.std(); big=G(rng.standard_normal((n,n)),(120,6),mode='wrap'); big/=big.std()
sl=rng.normal(0,.08,10)[(x//k).astype(int)%10]; v=(.6+.52*prof)[None,:]*(1+fib*.045+big*.04+sl[None,:]*.8); a=np.array([158,124,84.])[None,None]*.45+bm[None,None]*.55; save(a*v[...,None],'bamboo',84); norm(np.tile(prof*22,(n,1))+fib*.3,.35,'bamboo_n')
# HPL wood look fins (2230)
n=512; f=G(rng.standard_normal((n,n)),(60,1.2),mode='wrap'); f/=f.std(); f2=G(rng.standard_normal((n,n)),(90,9),mode='wrap'); f2/=f2.std(); save(tone([176,132,88],f*.07+f2*.06),'hplwood'); save(tone([140,107,81],f*.07+f2*.06),'finwood')
# glossy tile 60x20 horizontal, grout by class; texture .6x.6 m
for c in('120','130','220','230','320','330','00'):
    n=512; a=np.ones((n,n,3))*np.array([233,234,231]); a*=1+G(rng.standard_normal((n,n)),30,mode='wrap')[...,None]*.25; gcol=SW['g'+c] if c!='00' else np.array([190,190,186.])
    for i in range(3): y=round(i*n/3); a[y:y+4]=gcol
    a[:,0:4]=gcol; save(a,'tile'+c,86)
# neutral speckle for EPDM rubber (tinted)
n=512; s=(rng.random((n,n))); s=G(s,.8,mode='wrap'); s=(s-s.mean())/s.std(); save(np.repeat((232+s*17)[...,None],3,2),'rubber',84)
# paving 20x20 and 20x30 running bond, 20% white 40% grey 40% black ; tex 2.4 m
n=1024; a=np.zeros((n,n,3)); k=n//12; cols=[[205,203,196]]*2+[[142,141,138]]*4+[[84,84,86]]*4
for r in range(12):
    x=-int(rng.integers(0,k)); s0=x; row=[]
    x=0
    while x<n: 
        w=min([k,int(k*1.5)][rng.integers(0,2)],n-x); w=n-x if n-x-w<k*.6 else w; a[r*k:(r+1)*k,x:x+w]=np.array(cols[rng.integers(0,10)])*(1+rng.normal(0,.03)); a[r*k:(r+1)*k,x:x+3]=[104,101,96]; x+=w
    a[r*k:r*k+3]=[104,101,96]
a[12*k:]=a[11*k:11*k+1]; a*=1+(noise(1.5)*.035+noise(8)*.02)[...,None]; save(a,'paving',80)
a=np.ones((512,512,3))*np.array([70,70,72.]); 
for i in range(0,512,64): a[i:i+4]=[48,48,48]; a[:,i:i+4]=[48,48,48]
save(a*(1+noise(1.5,512)*.05)[...,None],'basalt') if False else save(a*(1+(noise(1.5,512)*.05)[...,None]),'basalt')
# ipe deck 15 cm boards
n=1024;f=G(rng.standard_normal((n,n)),(1.2,70),mode='wrap');f/=f.std(); a=tone([132,84,52],f*.1+np.repeat(rng.normal(0,.07,8),n//8)[:,None]); 
for i in range(8): a[i*128:i*128+6]=[34,24,18]
save(a,'deck',80)
save(tone([214,190,146],noise(1,512)*.05+noise(20,512)*.03),'sand')
a=np.zeros((N,N,3)); lay=noise(2)*.5+noise(5)*.6+noise(14)*.4; a=np.array([78,104,42])[None,None]*(1+lay[...,None]*.33); a[noise(3)>1.9]=[150,160,70]; save(a,'plant',80)
# white roof aggregate
from scipy.spatial import cKDTree
n=512; pt=rng.random((2600,2))*n; pp=np.concatenate([pt+[i*n,j*n] for i in(-1,0,1) for j in(-1,0,1)]); q=np.dstack(np.mgrid[:n,:n]).reshape(-1,2); d,i=cKDTree(pp).query(q,k=2); e=(d[:,1]-d[:,0]).reshape(n,n); s=rng.normal(0,.07,2600)[i[:,0]%2600].reshape(n,n); save(np.array([226,223,214])[None,None]*((.62+.38*np.clip(e/4,0,1))*(1+s))[...,None],'gravel',82)
# acoustic ceiling 60x60 fineline, metal tray 40
a=np.ones((512,512,3))*np.array([243,243,240.]); a[rng.random((512,512))<.03]-=22; a[:5]=[205,205,202]; a[:,:5]=[205,205,202]; save(a,'acoust',86)
a=np.ones((256,256,3))*np.array([225,223,214.]); a[:3]=[178,177,170]; save(a,'tray',88)
# expanded metal alpha
n=256; yy,xx=np.mgrid[:n,:n]; u=(xx/64)%1; v=(yy/32)%1; d=np.minimum(abs((u+v)%1),1-(u+v)%1); d2=np.minimum(abs((u-v)%1),1-(u-v)%1); m=np.minimum(d,d2)<.13; o=np.dstack([np.ones((n,n))*x for x in SW['ral9010'][::-1]]+[m*255]).astype(np.uint8); cv2.imwrite('tex/expand.png',o)
# leaf cluster alpha
n=256; o=np.zeros((n,n,4),np.uint8)
for _ in range(120):
    ang=rng.random()*6.28; r=(rng.random()**.6)*104; c=(int(128+r*np.cos(ang)),int(128+r*np.sin(ang))); s=rng.uniform(.75,1.2); col=[int(x*s) for x in(52,122,88)]; cv2.ellipse(o,c,(int(rng.integers(11,17)),int(rng.integers(5,8))),float(rng.random()*360),0,360,(*col,255),-1,cv2.LINE_AA)
cv2.imwrite('tex/leaf.png',o)

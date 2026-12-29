"packs one date for the page: python3 round.py <scene> <rounds/id.json> <light.jpg> <model.glb> <map.jpg> <site folder>.  only adds; a date that is already there is never replaced without --again"
import sys,os,json,base64,shutil,importlib,numpy as np
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]; import state; from levels import h
sc,inf,light,model,mapp,site=sys.argv[1:7]; I=json.load(open(inf)); D=f'{site}/status/{I["id"]}'
if os.path.exists(D+'/model.glb') and '--again' not in sys.argv: sys.exit(f'{D} is already there; a date is never replaced')
os.makedirs(D,exist_ok=True); mod=importlib.import_module(sc); M=state.meshes(mod.K)
# ground heights, 1 m
X0,X1,Y0,Y1=-10,114,-72,34; xs,ys=np.arange(X0,X1+1),np.arange(Y0,Y1+1); gx,gy=np.meshgrid(xs,ys); H=np.round(h(gx,gy)*100).astype('<i2')
# what a person cannot walk through, 25 cm cells: anything between 35 and 150 cm above the ground
c=.25; nx,ny=int((X1-X0)/c),int((Y1-Y0)/c); S=np.zeros((ny,nx),bool); SKIP={'near','far','plain','back','cap','leaf','mud','roof'}
for g in M:
    if g['g'] in'bc' or g['m'] in SKIP: continue
    P=g['P']; z=P[...,2]; gz=np.asarray(h(P[:,:,0].mean(1),P[:,:,1].mean(1)),float); k=(z.min(1)<gz+1.5)&(z.max(1)>gz+.35); P=P[k]; gz=gz[k]
    if not len(P): continue
    L=np.linalg.norm(P-np.roll(P,1,1),axis=2).max(1); 
    for n_ in(3,8,24,80,220):
        lo={3:0,8:.3,24:.8,80:2.4,220:8}[n_]; hi={3:.3,8:.8,24:2.4,80:8,220:1e9}[n_]; q=(L>=lo)&(L<hi); Q=P[q]; G=gz[q]
        if not len(Q): continue
        a,b=np.meshgrid(np.linspace(0,1,n_),np.linspace(0,1,n_)); w=(a+b)<=1.0001; a,b=a[w],b[w]
        for i in range(0,len(Q),max(1,2000000//len(a))):
            q_=Q[i:i+max(1,2000000//len(a))]; T=q_[:,None,0]*(1-a-b)[None,:,None]+q_[:,None,1]*a[None,:,None]+q_[:,None,2]*b[None,:,None]; g0=np.asarray(h(T[...,0].ravel(),T[...,1].ravel()),float); T=T.reshape(-1,3); r=(T[:,2]>g0+.35)&(T[:,2]<g0+1.5); T=T[r]; ix=((T[:,0]-X0)/c).astype(int); iy=((T[:,1]-Y0)/c).astype(int); r=(ix>=0)&(iy>=0)&(ix<nx)&(iy<ny); S[iy[r],ix[r]]=True
from scipy.ndimage import binary_fill_holes,label


free=~S; lab,n=label(free); at=lambda p:lab[int((p[1]-Y0)/c),int((p[0]-X0)/c)]
print('blocked',round(S.mean()*100,1),'% ; views are connected:',[int(at(v['p'])) for v in I['views']])

ok=at(I['views'][0]['p']); S|=(lab!=ok)
nav=dict(x0=X0,y0=Y0,hx=len(xs),hy=len(ys),h=base64.b64encode(H.tobytes()).decode(),c=c,nx=nx,ny=ny,s=base64.b64encode(np.packbits(S,axis=1).tobytes()).decode(),row=(nx+7)//8,map=[-4.,109.5,-55.5,3.5],cut=mod.CUT); json.dump(nav,open(D+'/nav.json','w'))
shutil.copy(light,D+'/light.jpg'); shutil.copy(model,D+'/model.glb'); shutil.copy(mapp,D+'/map.jpg')
P=[[int(n),round(x,2),round(y,2),int(l),int(n in mod.SEEN)] for n,x,y,l in mod.PIL]; json.dump(P,open(D+'/piles.json','w'))
p=f'{site}/status/index.json'; J=json.load(open(p)) if os.path.exists(p) else dict(rounds=[]); I['size']=os.path.getsize(D+'/model.glb')+os.path.getsize(D+'/light.jpg')+os.path.getsize(D+'/nav.json')+os.path.getsize(D+'/map.jpg')
J['rounds']=sorted([r for r in J['rounds'] if r['id']!=I['id']]+[I],key=lambda r:r['id']); json.dump(J,open(p,'w'),ensure_ascii=False,indent=1); print('dates on the page:',[r['date'] for r in J['rounds']],{f:os.path.getsize(D+'/'+f)//1024 for f in os.listdir(D)})

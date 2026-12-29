"scene of one date -> meshes, Blender scene, light, glb.  python3 state.py <scene module> render|bake|glb ..."
import sys,os,json,math,time,importlib,numpy as np
HERE=os.environ.get('KOKIS_ROUNDS',os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[HERE,os.path.dirname(os.path.abspath(__file__))]
from kit import MAT,pack
A=2048
FILM={'fac':(.55,.50),'near':(.72,.30),'far':(.72,.30),'back':(.0,1.)}    # light = a*light+e for surfaces whose picture was taken in that same daylight
def normals(T,ang):
    "corner normals: faces that meet at less than ang are smooth"
    fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(fn,axis=1); u=fn/np.maximum(ar,1e-12)[:,None]; P=np.round(T.reshape(-1,3)*2000).astype(np.int64); _,g=np.unique(P,axis=0,return_inverse=True); g=g.ravel(); o=np.argsort(g,kind='stable'); s=np.r_[0,np.cumsum(np.bincount(g))]; f=np.arange(len(g))//3; N=np.zeros((len(g),3)); c=math.cos(math.radians(ang)); cnt=np.diff(s)
    for k in np.unique(cnt):
        idx=np.where(cnt==k)[0]
        for part in np.array_split(idx,max(1,len(idx)*k*k//4000000)): M=o[s[part][:,None]+np.arange(k)]; F=f[M]; U=u[F]; W=fn[F]; d=np.einsum('aik,ajk->aij',U,U)>=c; N[M.ravel()]=np.einsum('aij,ajk->aik',d.astype(float),W).reshape(-1,3)
    l=np.linalg.norm(N,axis=1); N[l<1e-12]=np.repeat(u,3,0)[l<1e-12]; return (N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]).reshape(-1,3,3)
def meshes(K):
    out=[]; pack(K.L,A); by={}
    for q in K.L:
        x,y=q['at']; w,h=q['px']; P=q['P']; ny,nx=P.shape[:2]; i,j=np.meshgrid(np.arange(ny-1),np.arange(nx-1),indexing='ij'); i,j=i.ravel(),j.ravel(); up=np.cross(P[0,-1]-P[0,0],P[-1,0]-P[0,0]); net=nx*ny>4
        uv1=np.dstack([(x+1+q['uv1'][...,0]*(w-2))/A,(y+1+q['uv1'][...,1]*(h-2))/A]); G=lambda Z:np.stack([np.stack([Z[i,j],Z[i,j+1],Z[i+1,j+1]],1),np.stack([Z[i,j],Z[i+1,j+1],Z[i+1,j]],1)],1).reshape(-1,3,Z.shape[2]); T=G(P); 
        if 0: pass
        by.setdefault((q['g'],q['m']),[]).append((T,G(q['uv0']),G(uv1),normals(T,80 if net else 10)))
    for (g_,m),L in by.items(): out.append(dict(name=f'L{g_}_{m}',g=g_,m=m,P=np.concatenate([a[0] for a in L]),uv0=np.concatenate([a[1] for a in L]),uv1=np.concatenate([a[2] for a in L]),N=np.concatenate([a[3] for a in L])))
    for (g_,m),L in K.V.items():
        P=np.concatenate([a[0] for a in L]); ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); k=ar>1e-9; P=P[k]; out.append(dict(name=f'V{g_}_{m}',g=g_,m=m,P=P,uv0=np.concatenate([a[1] for a in L])[k],uv1=None,N=normals(P,10 if m in('leaf','mesh') else 42)))
    return out
def blend(M,h=None,cut=None,sky=1.2,sun=2.0,mode='render'):
    import bpy,mathutils as mu
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.render.threads_mode='FIXED'; S.render.threads=int(os.environ.get('TH',4)); S.cycles.max_bounces=5; S.cycles.diffuse_bounces=4; S.cycles.transparent_max_bounces=24; S.cycles.caustics_reflective=S.cycles.caustics_refractive=False
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; nt=W.node_tree; bg=nt.nodes['Background']; bg.inputs[1].default_value=sky
    if mode=='render':   # clouds for the eye of the camera only; the light stays even
        n=nt.nodes; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,1.2,3.4); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.9; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.55; cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.36; cr.color_ramp.elements[0].color=(.50,.66,.86,1); cr.color_ramp.elements[1].position=.60; cr.color_ramp.elements[1].color=(.93,.95,.97,1); lp=n.new('ShaderNodeLightPath'); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; b=[i for i in mx.inputs if i.type=='RGBA']; b[0].default_value=(.90,.95,1.0,1); l=nt.links; l.new(tc.outputs['Generated'],mp.inputs[0]); l.new(mp.outputs[0],no.inputs['Vector']); l.new(no.outputs['Fac' if 'Fac' in no.outputs else 0],cr.inputs[0]); l.new(cr.outputs[0],b[1]); l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); l.new([o for o in mx.outputs if o.type=='RGBA'][0],bg.inputs[0])
    else: bg.inputs[0].default_value=(.90,.95,1.0,1)
    q=bpy.data.lights.new('sun','SUN'); q.energy=sun; q.color=(1,.96,.90); q.angle=math.radians(38); so=bpy.data.objects.new('sun',q); S.collection.objects.link(so); az,el=math.radians(205),math.radians(38); so.rotation_euler=mu.Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
    I={}; mats={}; objs={}
    for g in M:
        if g['g']=='c' and cut is None: continue
        m=g['m']; d=MAT[m]
        if m not in mats:
            b=bpy.data.materials.new(m); b.use_nodes=True; n=b.node_tree.nodes; p=n['Principled BSDF']; p.inputs['Roughness'].default_value=d['rough']; p.inputs['Metallic'].default_value=d['metal']; p.inputs['Base Color'].default_value=(*d['color'],1)
            if mode!='render': p.inputs['Metallic'].default_value=0
            if d['tex']:
                t=n.new('ShaderNodeTexImage'); t.image=I[d['tex']] if d['tex'] in I else I.setdefault(d['tex'],bpy.data.images.load(d['tex'])); uvn=n.new('ShaderNodeUVMap'); uvn.uv_map='a'; b.node_tree.links.new(uvn.outputs[0],t.inputs[0]); b.node_tree.links.new(t.outputs[0],p.inputs['Base Color'])
                if d['alpha']: t.interpolation='Linear'; b.node_tree.links.new(t.outputs[1],p.inputs['Alpha'])
            if m in FILM and mode=='render':      # pictures from the film hold their own daylight already
                a_,e_=FILM[m]; l=b.node_tree.links; mu_=n.new('ShaderNodeMix'); mu_.data_type='RGBA'; mu_.blend_type='MULTIPLY'; q_=[i for i in mu_.inputs if i.type=='RGBA']; mu_.inputs[0].default_value=1; q_[1].default_value=(a_,a_,a_,1); l.new(t.outputs[0],q_[0]); l.new([o for o in mu_.outputs if o.type=='RGBA'][0],p.inputs['Base Color']); l.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e_
            mats[m]=b
        P=g['P'].reshape(-1,3).copy()
        if mode=='bake' and g['uv1'] is None and h is not None: gz=np.asarray(h(P[:,0],P[:,1]),float)+.05; inside=(P[:,0]>-9)&(P[:,0]<113)&(P[:,1]>-71)&(P[:,1]<33); P[:,2]=np.where(inside,np.maximum(P[:,2],gz),P[:,2])
        n=len(P); me=bpy.data.meshes.new(g['name']); me.vertices.add(n); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.loops.add(n); me.loops.foreach_set('vertex_index',np.arange(n,dtype=np.int32)); me.polygons.add(n//3); me.polygons.foreach_set('loop_start',np.arange(0,n,3,dtype=np.int32)); me.update(calc_edges=True)
        for nm,uv in(('a',g['uv0']),('b',g['uv1'])):
            if uv is None: continue
            l=me.uv_layers.new(name=nm); z=uv.reshape(-1,2).copy(); z[:,1]=1-z[:,1]; l.data.foreach_set('uv',z.astype(np.float32).ravel())
        me.polygons.foreach_set('use_smooth',np.ones(n//3,bool)); me.normals_split_custom_set([tuple(v) for v in g['N'].reshape(-1,3)]); me.materials.append(mats[m]); o=bpy.data.objects.new(g['name'],me); S.collection.objects.link(o); objs[g['name']]=o
        if cut is not None and g['g']=='n':
            import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,cut),plane_no=(0,0,1),clear_outer=True); bm.to_mesh(me); bm.free()
    return S,objs,mats
def camera(S,t,head,pitch,fov,w,h):
    import bpy,mathutils as mu
    a,b=math.radians(head),math.radians(pitch); f=mu.Vector((math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b))); c=bpy.data.cameras.new('c'); c.sensor_fit='HORIZONTAL'; c.angle=math.radians(fov); c.clip_end=600; c.clip_start=.05; o=bpy.data.objects.new('c',c); o.location=t; o.rotation_euler=f.to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o; S.render.resolution_x=w; S.render.resolution_y=h; S.render.resolution_percentage=100
def look(S,spp=24,view='Khronos PBR Neutral',exp=0.):
    S.view_settings.view_transform=view; S.view_settings.exposure=exp; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=92
EM=2.6
def bake(M,h,spp,out):
    import bpy
    S,O,_=blend(M,h,mode='bake'); S.cycles.samples=spp; S.cycles.use_adaptive_sampling=False; S.cycles.sample_clamp_indirect=4
    img=bpy.data.images.new('lm',A,A,float_buffer=True,alpha=True); T=[]; vt=[]
    for g in M:
        o=O.get(g['name']); 
        if o is None: continue
        if g['uv1'] is not None:
            m=o.data.materials[0]; o.data.uv_layers.active=o.data.uv_layers['b']; n=m.node_tree.nodes; t=n.new('ShaderNodeTexImage'); t.image=img
            for q in n: q.select=False
            t.select=True; n.active=t; T.append(o)
        elif g['g']!='b':
            me=o.data.copy(); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)+g['N'].reshape(-1,3)*.006; me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.update(); pm=bpy.data.materials.new('t'); pm.use_nodes=True; me.materials.clear(); me.materials.append(pm); q=me.color_attributes.new('l','FLOAT_COLOR','POINT'); me.color_attributes.active_color=q; d=bpy.data.objects.new('T_'+g['name'],me); S.collection.objects.link(d); d.visible_diffuse=d.visible_shadow=d.visible_glossy=d.visible_transmission=False; vt.append((g['name'],d))
    sel=lambda L:(bpy.ops.object.select_all(action='DESELECT'),[o.select_set(True) for o in L],setattr(bpy.context.view_layer.objects,'active',L[0]))
    t0=time.time(); sel(T); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=True,margin=2); X=np.empty(A*A*4,np.float32); img.pixels.foreach_get(X); np.save(out+'_lm.npy',X.reshape(A,A,4)[::-1,:,:3].astype(np.float16)); print('surfaces',round(time.time()-t0),'s',flush=True)
    t0=time.time(); V={}; S.cycles.samples=spp*3
    for n,d in vt: sel([d]); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS'); q=np.empty(len(d.data.vertices)*4,np.float32); d.data.color_attributes['l'].data.foreach_get('color',q); V[n]=q.reshape(-1,4)[:,:3]
    np.savez(out+'_v.npz',**V); print('thin things',round(time.time()-t0),'s',flush=True)
def calm(P,N,l,k=.66):
    "corners that touch a neighbour came out black: inside one body, corners that look the same way stay near each other"
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    n=len(P); _,g=np.unique(np.round(P*1500).astype(np.int64),axis=0,return_inverse=True); g=g.ravel(); t=g.reshape(-1,3); m=g.max()+1; _,lab=cc(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(m,m)),directed=False); b=lab[g]; a=np.abs(N).argmax(1); s=b.astype(np.int64)*6+a*2+(N[np.arange(n),a]>0); o=np.argsort(s,kind='stable'); u,st=np.unique(s[o],return_index=True); _,z=np.unique(g.astype(np.int64)*6+a*2+(N[np.arange(n),a]>0),return_inverse=True); z=z.ravel(); w0=np.bincount(z); l=np.stack([np.bincount(z,l[:,i])/w0 for i in range(3)],1)[z]      # same corner, same side: one light
    L=l.mean(1); out=l.copy()
    for i,j in zip(st,np.r_[st[1:],n]):
        q=o[i:j]; v=L[q]; r=np.percentile(v,75); c=l[q][v>=r-1e-6].mean(0); w=np.clip(1-v/max(k*r,1e-6),0,1)[:,None]; out[q]=np.maximum(l[q],c*k*w+l[q]*(1-w))
    return out
def enc(X): v=np.clip(X/EM,0,1); return np.where(v<=.0031308,v*12.92,1.055*np.power(np.maximum(v,1e-9),1/2.4)-.055)*255
def light(K,src,dst):
    import cv2,pyoidn
    X=np.nan_to_num(np.load(src+'_lm.npy').astype(np.float32))
    for q in K.L:
        x,y=q['at']; w,h=q['px']; C=X[y+1:y+h-1,x+1:x+w-1].copy(); L=C.mean(2); md=max(float(np.percentile(L,80)),.02); bad=L<.10*md
        if bad.any() and not bad.all():
            from scipy.ndimage import distance_transform_edt as E
            i=E(bad,return_distances=False,return_indices=True); C2=C[i[0],i[1]]; C=np.where(bad[...,None],np.maximum(C,.45*C2),C)
        p=16; Q=np.pad(C,((p,p),(p,p),(0,0)),'edge'); Q=pyoidn.denoise(np.ascontiguousarray(Q),filter_type='RTLightmap') if min(C.shape[:2])>=10 else cv2.GaussianBlur(Q,(0,0),1.2)
        if q['m'].startswith('panel') and min(C.shape[:2])>=10: Q=cv2.GaussianBlur(Q,(0,0),1.6)
        a,e=FILM.get(q['m'],(1,0)); X[y:y+h,x:x+w]=(np.maximum(Q[p-1:-p+1,p-1:-p+1],.03)*a+e)
    v=enc(X)+np.random.default_rng(0).uniform(-.5,.5,X.shape); cv2.imwrite(dst,np.clip(v,0,255).astype(np.uint8)[...,::-1],[1,88]); print('light',os.path.getsize(dst)//1024,'KB')
def glb(M,src,dst):
    import struct; V=np.load(src+'_v.npz'); B=bytearray(); views=[]; acc=[]; js=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]); ims={}; mid={}
    def put(b,target=None):
        while len(B)%4: B.append(0)
        views.append(dict(buffer=0,byteOffset=len(B),byteLength=len(b),**({'target':target} if target else {}))); B.extend(b); return len(views)-1
    def ac(a,ct,ty,target,**k): acc.append(dict(bufferView=put(a.tobytes(),target),componentType=ct,count=len(a),type=ty,**k)); return len(acc)-1
    for g in M:
        m=g['m']; d=MAT[m]
        if m not in mid:
            q=dict(name=m,pbrMetallicRoughness=dict(baseColorFactor=[*map(float,d['color']),1.] if not d['tex'] else [1,1,1,1],metallicFactor=float(d['metal']),roughnessFactor=float(d['rough'])))
            if d['tex']:
                if d['tex'] not in ims: js['images'].append(dict(bufferView=put(open(d['tex'],'rb').read()),mimeType='image/jpeg' if d['tex'].endswith('jpg') else 'image/png',name=os.path.basename(d['tex']))); js['textures'].append(dict(source=len(js['images'])-1,sampler=0)); ims[d['tex']]=len(js['textures'])-1
                q['pbrMetallicRoughness']['baseColorTexture']=dict(index=ims[d['tex']])
            if d['alpha']: q.update(alphaMode='MASK',alphaCutoff=.42,doubleSided=True)
            js['materials'].append(q); mid[m]=len(js['materials'])-1
        P=g['P'].reshape(-1,3); N=g['N'].reshape(-1,3); W=lambda a:np.c_[a[:,0]-39.55,a[:,2],-(a[:,1]+9.0)]     # the page: x east, y up, z south, same zero as the planned building
        cols=[np.round(W(P),4),np.round(np.c_[N[:,0],N[:,2],-N[:,1]],3)]; tx=d['tex'] is not None
        if tx: cols.append(np.round(g['uv0'].reshape(-1,2),5))
        if g['uv1'] is not None: cols.append(np.round(g['uv1'].reshape(-1,2),6))
        else:
            c=V[g['name']] if g['name'] in V.files else np.ones((len(P),3)); c=np.nan_to_num(c); c=.42+.75*c if m=='leaf' else c; c=calm(P,N,c,.86 if m.startswith('foam') else .66) if m not in('leaf','back','cap','plain','mesh') and g['name'] in V.files else c; lo={'leaf':.42,'back':1.,'cap':.9,'plain':.55}.get(m,.10); c=np.maximum(c,lo*np.array([.97,1,1.03])); c=np.minimum(c,1.0) if m in('cap',) else c; cols.append(np.round(enc(c)/3)*3)
        Z=np.concatenate(cols,1).astype(np.float32); U,inv=np.unique(Z,axis=0,return_inverse=True); inv=inv.ravel().astype(np.uint32); at={}; at['POSITION']=ac(U[:,:3],5126,'VEC3',34962,min=U[:,:3].min(0).tolist(),max=U[:,:3].max(0).tolist()); n=U[:,3:6]; n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6); at['NORMAL']=ac(n.astype(np.float32),5126,'VEC3',34962); k=6
        if tx: at['TEXCOORD_0']=ac(U[:,k:k+2].astype(np.float32),5126,'VEC2',34962); k+=2
        if g['uv1'] is not None:
            if not tx: at['TEXCOORD_0']=ac(np.zeros((len(U),2),np.float32),5126,'VEC2',34962)
            at['TEXCOORD_1']=ac(U[:,k:k+2].astype(np.float32),5126,'VEC2',34962)
        else: at['COLOR_0']=ac(np.c_[np.clip(U[:,k:k+3],0,255),np.full(len(U),255)].astype(np.uint8),5121,'VEC4',34962,normalized=True)
        js['meshes'].append(dict(primitives=[dict(attributes=at,indices=ac(inv,5125,'SCALAR',34963),material=mid[m])])); js['nodes'].append(dict(name=g['name'],mesh=len(js['meshes'])-1)); js['scenes'][0]['nodes'].append(len(js['nodes'])-1)
    js['bufferViews']=views; js['accessors']=acc; js['buffers']=[dict(byteLength=len(B))]; j=json.dumps(js,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    while len(B)%4: B.append(0)
    open(dst,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+bytes(B)); print('glb',os.path.getsize(dst)//1024,'KB')
if __name__=='__main__':
    mod=importlib.import_module(sys.argv[1]); M=meshes(mod.K); cmd=sys.argv[2]
    if cmd=='render':     # out, frame:head:pitch:fov ... : film above, model below
        import cv2,subprocess; out=sys.argv[3]; S,_,_=blend(M); look(S,int(os.environ.get('SPP',16))); C=json.load(open(HERE+'/../w/solved.json'))['cams']; W,H=map(int,os.environ.get('WH','960x640').split('x'))
        for i,q in enumerate(sys.argv[4:]):
            f,hd,p,v=q.split(':'); camera(S,C[f'f_{f}.jpg']['t'],float(hd),float(p),float(v),W,H); S.render.filepath=f'{out}_{i}.jpg'; import bpy; bpy.ops.render.render(write_still=True)
    if cmd=='free':       # out x,y,z:head:pitch:fov[:WxH]
        import bpy; out=sys.argv[3]; S,_,_=blend(M,cut=mod.CUT-.01 if os.environ.get('CUT') else None); look(S,int(os.environ.get('SPP',16)))
        for i,q in enumerate(sys.argv[4:]):
            a=q.split(':'); w,h_=map(int,(a[4] if len(a)>4 else '960x640').split('x')); camera(S,[float(v) for v in a[0].split(',')],*map(float,a[1:4]),w,h_); S.render.filepath=f'{out}_{i}.jpg'; bpy.ops.render.render(write_still=True)
    if cmd=='bake': from levels import h; bake(M,h,int(sys.argv[4]),sys.argv[3])
    if cmd=='light': light(mod.K,sys.argv[3],sys.argv[4])
    if cmd=='glb': glb(M,sys.argv[3],sys.argv[4])
    if cmd=='map':        # the plan of the site seen from straight above
        import bpy; S,_,_=blend(M,cut=mod.CUT-.01); look(S,24); camera(S,(52.75,-26.0,120),0,-90,50,1200,624); o=S.camera; o.data.type='ORTHO'; o.data.ortho_scale=113.5; o.rotation_euler=(0,0,0); S.render.filepath=sys.argv[3]; bpy.ops.render.render(write_still=True)

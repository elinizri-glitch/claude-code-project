import bpy,sys,math,pickle,time,numpy as np, mathutils as M
from data import *
a,spp,th=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='kokis.glb'); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.render.threads_mode='FIXED'; S.render.threads=th; S.cycles.samples=spp; S.cycles.use_adaptive_sampling=False; S.cycles.max_bounces=6; S.cycles.diffuse_bounces=5; S.cycles.transparent_max_bounces=16; S.cycles.sample_clamp_indirect=6; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
V=lambda p:M.Vector(((p[0]-3955)/100,(p[1]+900)/100,p[2]/100))
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']; bg.inputs[0].default_value=(.80,.90,1.0,1); bg.inputs[1].default_value=.75
L=bpy.data.lights.new('sun','SUN'); L.energy=3.4; L.color=(1,.95,.87); sun=bpy.data.objects.new('sun',L); S.collection.objects.link(sun); az,el=math.radians(215),math.radians(48); sun.rotation_euler=M.Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
for i,(R,z) in enumerate(((R0,0),(R1,384),(R2,768))):
    for k,(t,cl,h,rs) in R.items():
        if t in('terr','shaft') : continue
        for r in rs:
            w,d=r[2]-r[0],r[3]-r[1]
            if min(w,d)<70: continue
            q=bpy.data.lights.new('l','AREA'); q.shape='RECTANGLE'; q.size=max(.3,w/100*.6); q.size_y=max(.3,d/100*.6); q.energy=(4.2 if t!='stair' else 6)*w*d/1e4; q.color=(1,.985,.955); o=bpy.data.objects.new('l',q); o.location=V(((r[0]+r[2])/2,(r[1]+r[3])/2,z+h-4 if t!='stair' else z+330)); S.collection.objects.link(o)
for x0,y0,x1,y1 in((3788,-640,4240,-349),(3414,-960,4049,-660)):
    q=bpy.data.lights.new('l','AREA'); q.shape='RECTANGLE'; q.size=(x1-x0)/200; q.size_y=(y1-y0)/200; q.energy=4*(x1-x0)*(y1-y0)/1e4; o=bpy.data.objects.new('l',q); o.location=V(((x0+x1)/2,(y0+y1)/2,1590)); S.collection.objects.link(o)
for m in bpy.data.materials:
    if m.name=='glass':
        n=m.node_tree.nodes; n.clear(); out=n.new('ShaderNodeOutputMaterial'); t=n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.84,.9,.89,1); m.node_tree.links.new(t.outputs[0],out.inputs[0])
pre={0:'f0',1:'f1',2:'f2'}; T=[]
for o in list(S.objects):
    if o.name.endswith('_shell'): bpy.data.objects.remove(o); continue
    if o.type!='MESH' or o.parent and o.parent.type=='EMPTY' and o.name[:4] in('bush','tree') : continue
    if len(o.data.uv_layers)<2: continue
    at={'f0':0,'f1':1,'f2':2}.get(o.name[:2],3)
    if at==a: T.append(o)
P=pickle.load(open('probes.pkl','rb')); A=P['size']; vs,fs,uv=[],[],[]; e=.012
for c,(x,y) in P['probes'][a]:
    p=np.array(V(c)); 
    for k in range(6):
        ax=k//2; s=-1 if k%2 else 1; u=np.zeros(3);v=np.zeros(3); n=np.zeros(3); n[ax]=s; u[(ax+1)%3]=1; v[(ax+2)%3]=s; q=[p+e*(n-u-v),p+e*(n+u-v),p+e*(n+u+v),p+e*(n-u+v)]; b=len(vs); vs+=[tuple(t) for t in q]; fs.append((b,b+1,b+2,b+3)); x0,x1,y0,y1=(x+k*3)/A,(x+k*3+3)/A,1-y/A,1-(y+3)/A; uv+=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
me=bpy.data.meshes.new('probe'); me.from_pydata(vs,[],fs); me.uv_layers.new(name='a'); l=me.uv_layers.new(name='b'); l.data.foreach_set('uv',np.array(uv).ravel()); me.uv_layers.active=l; pm=bpy.data.materials.new('pm'); pm.use_nodes=True; me.materials.append(pm); po=bpy.data.objects.new('probe',me); S.collection.objects.link(po); po.visible_diffuse=False; po.visible_shadow=False; po.visible_glossy=False; po.visible_transmission=False; T.append(po)
img=bpy.data.images.new('lm',A,A,float_buffer=True,alpha=True)
cp={}
for o in T:
    o.data.uv_layers.active=o.data.uv_layers[1]
    for sl in o.material_slots:
        m=sl.material
        if m.name.startswith('B_'): continue
        if m.name not in cp:
            n=m.copy(); n.name='B_'+m.name; t=n.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img; 
            for q in n.node_tree.nodes: q.select=False
            t.select=True; n.node_tree.nodes.active=t; cp[m.name]=n
        sl.material=cp[m.name]
bpy.ops.object.select_all(action='DESELECT')
for o in T: o.select_set(True)
bpy.context.view_layer.objects.active=T[0]; S.render.bake.use_clear=True; S.render.bake.margin=2; S.render.bake.margin_type='EXTEND'; tot=None
for name,flt,sn in(('d',{'DIRECT'},False),('i',{'INDIRECT'},True)):
    sun.hide_render=not sn; t0=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt,use_clear=True,margin=2); X=np.empty(A*A*4,np.float32); img.pixels.foreach_get(X); X=X.reshape(A,A,4)[::-1].copy(); print('BAKE',a,name,round(time.time()-t0,1),X[...,:3].mean(),X[...,:3].max(),flush=True); tot=X if tot is None else tot+X
np.save(f'lm{a}.npy',tot[...,:3].astype(np.float16))

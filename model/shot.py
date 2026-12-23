import bpy,sys,math,json,time
# usage: shot.py out cfg.json : Cycles preview/final renders
a=sys.argv; cfg=json.load(open(a[1])); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='kokis.glb'); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.render.threads_mode='FIXED'; S.render.threads=cfg.get('threads',4)
S.cycles.samples=cfg.get('samples',32); S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=7; S.cycles.diffuse_bounces=4; S.cycles.transparent_max_bounces=24; S.cycles.sample_clamp_indirect=4; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; 
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; nt=W.node_tree; sky=nt.nodes.new('ShaderNodeTexSky'); 
try: sky.sky_type='MULTIPLE_SCATTERING'
except Exception: sky.sky_type='NISHITA'
sky.sun_disc=False; sky.sun_elevation=math.radians(48); sky.sun_rotation=math.radians(205); bg=nt.nodes['Background']; bg.inputs[1].default_value=cfg.get('sky',.24); nt.links.new(sky.outputs[0],bg.inputs[0])
L=bpy.data.lights.new('sun','SUN'); L.energy=cfg.get('sun',3.4); L.angle=math.radians(.6); L.color=(1,.95,.87); o=bpy.data.objects.new('sun',L); S.collection.objects.link(o); az=math.radians(cfg.get('az',215)); el=math.radians(cfg.get('el',48)); d=(math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)); import mathutils as M; o.rotation_euler=M.Vector(d).to_track_quat('Z','Y').to_euler()
for m in bpy.data.materials:
    if m.name=='glass':
        n=m.node_tree.nodes; n.clear(); out=n.new('ShaderNodeOutputMaterial'); mx=n.new('ShaderNodeMixShader'); t=n.new('ShaderNodeBsdfTransparent'); g=n.new('ShaderNodeBsdfGlossy'); f=n.new('ShaderNodeFresnel'); t.inputs[0].default_value=(.86,.92,.91,1); g.inputs['Roughness'].default_value=.02; f.inputs[0].default_value=1.5; l=m.node_tree.links; l.new(f.outputs[0],mx.inputs[0]); l.new(t.outputs[0],mx.inputs[1]); l.new(g.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
for o in S.objects:
    if o.name.endswith('_shell'): o.hide_render=True
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; V=lambda p:M.Vector(((p[0]-3955)/100,(p[1]+900)/100,p[2]/100))
for v in cfg['views']:
    if a[2:] and v['n'] not in a[2:]: continue
    hide=v.get('hide',[]); lights=[]
    for o in S.objects:
        if o.type=='MESH' or o.type=='EMPTY':
            r=o
            while r.parent: r=r.parent
            o.hide_render=r.name.endswith('_shell')!=bool(v.get('shell')) and ('_shell' in r.name or '_walls' in r.name and bool(v.get('shell')) and r.name[0]=='f') or any(r.name.startswith(h) or r.name.endswith(h) for h in hide)
    for (x,y,z,sx,sy,e) in v.get('lights',[]):
        q=bpy.data.lights.new('a','AREA'); q.shape='RECTANGLE'; q.size=sx/100; q.size_y=sy/100; q.energy=e; q.color=(1,.96,.9); w=bpy.data.objects.new('a',q); w.location=V((x,y,z)); S.collection.objects.link(w); w.visible_camera=False; lights.append(w)
    p,t=V(v['p']),V(v['t']); co.location=p; co.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); cam.clip_start=.05; cam.clip_end=600; cam.type='ORTHO' if v.get('ortho') else 'PERSP'
    if v.get('ortho'): cam.ortho_scale=v['ortho']/100
    else: cam.angle=math.radians(v.get('fov',65))
    S.render.resolution_x,S.render.resolution_y=v.get('res',cfg.get('res',[960,600])); S.view_settings.exposure=v.get('ev',cfg.get('ev',0)); S.render.filepath=cfg.get('out','/tmp/')+v['n']+'.png'; t0=time.time(); bpy.ops.render.render(write_still=True); print('VIEW',v['n'],round(time.time()-t0,1),flush=True)
    for w in lights: bpy.data.objects.remove(w)

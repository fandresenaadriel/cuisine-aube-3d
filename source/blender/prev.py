import bpy, sys, os, re, time, json, mathutils
sys.path.insert(0,'/home/claude/work/b3d')
from kitchens import K, open_scene, interior_state
key=sys.argv[1]; specs=json.loads(sys.argv[2]); W=int(sys.argv[3]) if len(sys.argv)>3 else 416; spp=int(sys.argv[4]) if len(sys.argv)>4 else 10
sc=open_scene(key); interior_state(key); G=K[key]['groups']
def grp(n):
    for g,r in G:
        if re.search(r,n): return g
for o in bpy.data.objects:
    if o.type=='LIGHT' and grp(o.name)=='jour': o.data.energy*=0.1
if sc.world and sc.world.node_tree:
    for n in sc.world.node_tree.nodes:
        if n.type=='BACKGROUND': n.inputs['Strength'].default_value*=0.1
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=False
c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=5; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6
r.resolution_x=W; r.resolution_y=int(W*9/16); r.resolution_percentage=100; r.image_settings.file_format='JPEG'; r.image_settings.quality=88
sc.view_settings.exposure+=0.9 if key in('chene','clair','arche','quartz','ligne') else 0.6
cd=bpy.data.cameras.new('H'); co=bpy.data.objects.new('H',cd); sc.collection.objects.link(co); sc.camera=co; cd.clip_start=0.05
for i,s in enumerate(specs):
    p=mathutils.Vector(s['p']); t=mathutils.Vector(s['t']); co.location=p; co.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); cd.lens=s.get('f',24); cd.shift_y=s.get('sy',0)
    for o in bpy.data.objects:
        if any(o.name.startswith(h) for h in s.get('hide',[])): o.visible_camera=False
        elif o.type in('MESH','CURVE'): o.visible_camera=True
    r.filepath=f'/home/claude/work/b3d/hero/prev_{key}_{i}.jpg'; t0=time.time(); bpy.ops.render.render(write_still=True); print('PREV',key,i,round(time.time()-t0))

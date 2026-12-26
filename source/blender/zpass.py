"""exact planar depth (one sample, no antialiasing) at twice the size, nearest of 2x2 kept: thin cables stay whole"""
import bpy, sys, os, json, mathutils, numpy as np, time
sys.path.insert(0,'/home/claude/work/b3d')
from kitchens import K, open_scene, interior_state
for key in sys.argv[1:]:
    t=time.time(); sc=open_scene(key); interior_state(key); CAM=json.load(open('/home/claude/work/b3d/cams.json'))[key]
    for l in bpy.data.lights: l.energy=0
    r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=1; c.use_denoising=False; c.use_adaptive_sampling=False; c.max_bounces=0; c.pixel_filter_type='BOX'; c.filter_width=.01
    r.resolution_x=3840; r.resolution_y=2160; r.resolution_percentage=100; vl=sc.view_layers[0]; vl.use_pass_z=True
    cd=bpy.data.cameras.new('H'); co=bpy.data.objects.new('H',cd); sc.collection.objects.link(co); sc.camera=co; cd.clip_start=.05
    p=mathutils.Vector(CAM['p']); q=mathutils.Vector(CAM['t']); co.location=p; co.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); cd.lens=CAM['f']
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE') and any(o.name.startswith(h) for h in CAM.get('hide',[])): o.visible_camera=False
    sc.use_nodes=True; nt=sc.node_tree; nt.nodes.clear(); rl=nt.nodes.new('CompositorNodeRLayers'); out=nt.nodes.new('CompositorNodeOutputFile'); D=f'/home/claude/work/b3d/hero/{key}_wide'; os.makedirs(D,exist_ok=True); out.base_path=D; out.format.file_format='OPEN_EXR'; out.format.color_depth='32'; out.file_slots.clear(); out.file_slots.new('Z_'); nt.links.new(rl.outputs['Depth'],out.inputs[0]); cp=nt.nodes.new('CompositorNodeComposite'); nt.links.new(rl.outputs['Image'],cp.inputs[0])
    bpy.ops.render.render(); import glob; f=sorted(glob.glob(D+'/Z_*.exr'))[-1]; im=bpy.data.images.load(f); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,0]; a=np.where(a>1e4,1e4,a); a=np.minimum(np.minimum(a[::2,::2],a[1::2,::2]),np.minimum(a[::2,1::2],a[1::2,1::2])); np.save(D+'/z.npy',a.astype(np.float32)); os.remove(f); print('Z',key,a.shape,a.min().round(2),np.percentile(a,99).round(2),round(time.time()-t),'s',flush=True)

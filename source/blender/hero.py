import bpy, sys, os, re, time, math
sys.path.insert(0,'/home/claude/work/b3d')
from kitchens import K, open_scene, interior_state
import json, mathutils
key=sys.argv[1]; W=int(sys.argv[2]); H=int(sys.argv[3]); SPP=int(sys.argv[4]); tag=sys.argv[5] if len(sys.argv)>5 else 'wide'
CAM=json.load(open('/home/claude/work/b3d/cams.json'))[key if tag=='wide' else key+'_'+tag]
sc=open_scene(key); interior_state(key)
vl=sc.view_layers[0]
G=K[key]['groups']
for g,_ in G: vl.lightgroups.add(name=g)
def grp(name):
    for g,r in G:
        if re.search(r,name): return g
emis=set()
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED' and (n.inputs['Emission Strength'].default_value>0 or n.inputs['Emission Strength'].is_linked): emis.add(m.name)
cnt={}
for o in bpy.data.objects:
    if o.type=='LIGHT' or (o.type in('MESH','CURVE') and any(s.material and s.material.name in emis for s in o.material_slots)):
        g=grp(o.name); o.lightgroup=g; cnt.setdefault(g,[]).append(o.name)
if sc.world: sc.world.lightgroup='jour'
for g,v in cnt.items(): print('GROUP',g,len(v),v[:8])
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=SPP
c.use_denoising=False; c.use_adaptive_sampling=True; c.adaptive_threshold=0.03; c.adaptive_min_samples=12
c.max_bounces=7; c.diffuse_bounces=4; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=8
c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=8; c.blur_glossy=0.5
c.use_light_tree=True
r.resolution_x=W; r.resolution_y=H; r.resolution_percentage=100; r.film_transparent=False
r.use_persistent_data=False
vl.cycles.denoising_store_passes=True
vl.use_pass_mist=True; vl.use_pass_combined=True
ms=sc.world.mist_settings; ms.use_mist=True; ms.start=0.0; ms.depth=12.0; ms.falloff='LINEAR'
cd=bpy.data.cameras.new('H'); co=bpy.data.objects.new('H',cd); sc.collection.objects.link(co); sc.camera=co; cd.clip_start=0.05
p=mathutils.Vector(CAM['p']); t_=mathutils.Vector(CAM['t']); co.location=p; co.rotation_euler=(t_-p).to_track_quat('-Z','Y').to_euler(); cd.lens=CAM['f']
for o in bpy.data.objects:
    if o.type in('MESH','CURVE') and any(o.name.startswith(h) for h in CAM.get('hide',[])): o.visible_camera=False
# denoise every light group with the shared albedo and normal passes, then write each one as EXR
sc.use_nodes=True; nt=sc.node_tree; nt.nodes.clear()
rl=nt.nodes.new('CompositorNodeRLayers')
out=nt.nodes.new('CompositorNodeOutputFile'); D=f'/home/claude/work/b3d/hero/{key}_{tag}'; os.makedirs(D,exist_ok=True)
out.base_path=D; out.format.file_format='OPEN_EXR'; out.format.color_depth='16'; out.format.exr_codec='ZIP'; out.file_slots.clear()
for g,_ in G:
    dn=nt.nodes.new('CompositorNodeDenoise'); dn.use_hdr=True; dn.prefilter='ACCURATE'
    nt.links.new(rl.outputs[f'Combined_{g}'],dn.inputs['Image']); nt.links.new(rl.outputs['Denoising Albedo'],dn.inputs['Albedo']); nt.links.new(rl.outputs['Denoising Normal'],dn.inputs['Normal'])
    out.file_slots.new(g+'_'); nt.links.new(dn.outputs[0],out.inputs[g+'_'])
out.file_slots.new('mist_'); nt.links.new(rl.outputs['Mist'],out.inputs['mist_'])
comp=nt.nodes.new('CompositorNodeComposite'); nt.links.new(rl.outputs['Image'],comp.inputs[0])
t=time.time(); bpy.ops.render.render(write_still=False); print('HERO',key,tag,round(time.time()-t),'s')


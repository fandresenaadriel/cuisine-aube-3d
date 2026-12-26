import bpy, sys, os, time, glob
U="/mnt/user-data/uploads/Cuisine Aube 3D"
bpy.ops.wm.open_mainfile(filepath=f"{U}/Noyer coin cafe/blend/Cuisine_Aube_F.blend")
for im in bpy.data.images:
    if im.source=='FILE':
        p=f"{U}/_script/textures/{im.name}"
        if os.path.exists(p): im.filepath=p; im.reload()
sc=bpy.context.scene; sc.frame_set(sc.frame_end)
# interior: show every wall, hide networks
for o in bpy.data.objects:
    n=o.name
    if n.startswith(('Mur_','Plafond','Exterieur')) and 'decoupe' not in n.lower() and o.type=='MESH': o.hide_render=False
for c in ('Plomberie','Electricite','Cotes'): bpy.data.collections[c].hide_render=True
sc.render.engine='CYCLES'; sc.cycles.device='CPU'
sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=0.03
sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=4; sc.cycles.glossy_bounces=3; sc.cycles.transmission_bounces=4; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False
sc.render.resolution_x=960; sc.render.resolution_y=540; sc.render.resolution_percentage=100
sc.camera=bpy.data.objects['CAM_vue_large']
sc.render.image_settings.file_format='PNG'
# night: only the LEDs and the pendants
def night(on):
    for o in bpy.data.objects:
        if o.type!='LIGHT': continue
        led=('LED' in o.name) or ('Suspension' in o.name)
        o.hide_render = not led if on else led
sc.view_settings.exposure=-1.6
night(True)
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.02
bpy.data.materials['Exterieur'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0.05
t=time.time(); sc.render.filepath='/home/claude/work/b3d/test_night.png'; bpy.ops.render.render(write_still=True); print('NIGHT',time.time()-t)

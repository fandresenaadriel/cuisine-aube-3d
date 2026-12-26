import bpy, sys, collections
f=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f)
sc=bpy.context.scene
print('FILE',f.split('/')[-1],'engine',sc.render.engine,'frames',sc.frame_start,sc.frame_end,'fps',sc.render.fps,'res',sc.render.resolution_x,sc.render.resolution_y, 'view',sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure)
ty=collections.Counter(o.type for o in bpy.data.objects); print('types',dict(ty))
print('collections',[c.name+':'+str(len(c.objects)) for c in bpy.data.collections][:40])
mods=collections.Counter(m.type for o in bpy.data.objects for m in o.modifiers); print('mods',dict(mods))
tri=0; dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type in('MESH','CURVE','FONT','SURFACE'):
        try:
            e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); tri+=len(m.loop_triangles); e.to_mesh_clear()
        except Exception as ex: pass
print('tris',tri)
an=[o for o in bpy.data.objects if o.animation_data and o.animation_data.action]
print('animated objs',len(an)); 
paths=collections.Counter()
for o in an:
    for fc in o.animation_data.action.fcurves: paths[fc.data_path]+=1
print(dict(paths))
la=[l.name for l in bpy.data.lights if l.animation_data and l.animation_data.action]; print('animated lights',len(la), la[:5])
ma=[m.name for m in bpy.data.materials if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action]; print('animated mats',ma)
print('CAMERAS',[(o.name,round(o.data.lens,1),o.data.type,[round(x,2) for x in o.matrix_world.translation]) for o in bpy.data.objects if o.type=='CAMERA'])
print('LIGHTS',[(o.name,o.data.type,round(o.data.energy,1)) for o in bpy.data.objects if o.type=='LIGHT'][:30])
print('MATS',len(bpy.data.materials))
for m in bpy.data.materials:
    if not m.use_nodes: print('  ',m.name,'no nodes'); continue
    nt=collections.Counter(n.type for n in m.node_tree.nodes)
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    info=''
    if b:
        bc=b.inputs['Base Color']; info=f"col={'LINK' if bc.is_linked else [round(x,3) for x in bc.default_value[:3]]} r={'L' if b.inputs['Roughness'].is_linked else round(b.inputs['Roughness'].default_value,2)} m={round(b.inputs['Metallic'].default_value,2)} tr={round(b.inputs['Transmission Weight'].default_value,2)} em={round(b.inputs['Emission Strength'].default_value,2)}"
    print('  ',m.name,info,dict(nt), 'users',m.users)
print('IMAGES',[(i.name,tuple(i.size),bool(i.packed_file)) for i in bpy.data.images])

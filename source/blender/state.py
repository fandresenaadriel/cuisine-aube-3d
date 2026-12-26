import bpy, sys, collections
f=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=f)
sc=bpy.context.scene
sc.frame_set(sc.frame_end)
for c in bpy.data.collections:
    v=[o.name for o in c.objects if not o.hide_render]; h=[o.name for o in c.objects if o.hide_render]
    print(f'## {c.name} hidden_col={c.hide_render} visible {len(v)} hidden {len(h)}'); 
    if h: print('   hidden:',h[:40])
    if c.name in('Piece','Deco','01_Piece','Electricite','08_Deco_tabourets'): print('   visible:',v[:60])
print('parents',collections.Counter(bool(o.parent) for o in bpy.data.objects))
print('rot',[ (o.name,[round(x,2) for x in o.matrix_world.to_euler()]) for o in bpy.data.objects if o.type=='MESH' and any(abs(x)>1e-3 for x in o.matrix_world.to_euler())][:40])
print('scale',[ (o.name,[round(x,3) for x in o.matrix_world.to_scale()]) for o in bpy.data.objects if o.type=='MESH' and any(abs(x-1)>1e-3 for x in o.matrix_world.to_scale())][:20])
w=sc.world
print('world',[ (n.type,[ (i.name, getattr(i,'default_value',None) if not hasattr(getattr(i,'default_value',None),'__len__') else list(i.default_value)) for i in n.inputs]) for n in w.node_tree.nodes] if w and w.use_nodes else None)

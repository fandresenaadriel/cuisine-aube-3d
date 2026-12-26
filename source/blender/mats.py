import bpy, sys, os, re, collections
sys.path.insert(0,'/home/claude/work/b3d')
from kitchens import K, open_scene, interior_state
for key in sys.argv[1:]:
    sc=open_scene(key); interior_state(key); dg=bpy.context.evaluated_depsgraph_get()
    area=collections.Counter(); nob=collections.Counter(); hidden=[]
    for o in bpy.data.objects:
        if o.type not in('MESH','CURVE'): continue
        if o.hide_render or any(c.hide_render for c in o.users_collection): hidden.append(o.name); continue
        e=o.evaluated_get(dg); m=e.to_mesh()
        if m is None: continue
        mw=o.matrix_world; s=mw.to_scale(); k=abs(s.x*s.y*s.z)**(2/3)
        for p in m.polygons:
            mt=m.materials[p.material_index] if len(m.materials)>p.material_index else None
            area[mt.name if mt else None]+=p.area*k
        for mt in m.materials: nob[mt.name if mt else None]+=1
        e.to_mesh_clear()
    print('=====',key,'hidden',len(hidden),hidden[:40])
    for n,a in area.most_common():
        m=bpy.data.materials.get(n) if n else None
        d=''
        if m and m.use_nodes:
            b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
            kinds=[x.type for x in m.node_tree.nodes if x.type not in('BSDF_PRINCIPLED','OUTPUT_MATERIAL')]
            if b:
                bc=b.inputs['Base Color']; d=f"col={'LINK' if bc.is_linked else [round(v,3) for v in bc.default_value[:3]]} r={'L' if b.inputs['Roughness'].is_linked else round(b.inputs['Roughness'].default_value,2)} m={round(b.inputs['Metallic'].default_value,2)} t={round(b.inputs['Transmission Weight'].default_value,2)} coat={round(b.inputs['Coat Weight'].default_value,2)} em={round(b.inputs['Emission Strength'].default_value,1)} a={round(b.inputs['Alpha'].default_value,2)}"
            d+=' '+','.join(k[:9] for k in kinds)
        print(f'  {a:7.2f} m2 x{nob[n]:3d} {n} :: {d}')

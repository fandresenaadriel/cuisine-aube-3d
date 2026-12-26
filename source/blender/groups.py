import bpy, sys, re
sys.path.insert(0,'/home/claude/work/b3d')
from kitchens import K, open_scene, interior_state
for key in ('noyer','foret','onyx','arche','quartz','chene','clair'):
    sc=open_scene(key); G=K[key]['groups']; cnt={}
    emis={}
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='EMISSION': emis[m.name]=round(n.inputs['Strength'].default_value,2)
                if n.type=='BSDF_PRINCIPLED' and (n.inputs['Emission Strength'].default_value>0 or n.inputs['Emission Strength'].is_linked): emis[m.name]=round(n.inputs['Emission Strength'].default_value,2)
    for o in bpy.data.objects:
        if o.type=='LIGHT' or (o.type in('MESH','CURVE') and any(s.material and s.material.name in emis for s in o.material_slots)):
            for g,r in G:
                if re.search(r,o.name): cnt.setdefault(g,[]).append((o.name, round(o.data.energy,1) if o.type=='LIGHT' else 'M')); break
    print('==',key,'EMIS',emis)
    for g,v in cnt.items(): print('  ',g,len(v),v[:26])

import bpy, sys, mathutils
sys.path.insert(0,'/home/claude/work/b3d')
from kitchens import K, open_scene, interior_state
def bb(o):
    c=[o.matrix_world@mathutils.Vector(v) for v in o.bound_box]
    return [round(min(p[i] for p in c),2) for i in range(3)],[round(max(p[i] for p in c),2) for i in range(3)]
for key in K:
    sc=open_scene(key); interior_state(key)
    vis=[o for o in bpy.data.objects if o.type in('MESH','CURVE') and not o.hide_render and not any(c.hide_render for c in o.users_collection)]
    lo=[min(bb(o)[0][i] for o in vis) for i in range(3)]; hi=[max(bb(o)[1][i] for o in vis) for i in range(3)]
    print('==',key,'res',sc.render.resolution_x,sc.render.resolution_y,'all',lo,hi,'nvis',len(vis),'view',sc.view_settings.view_transform,sc.view_settings.look,round(sc.view_settings.exposure,2))
    for o in vis:
        n=o.name.lower()
        if n.startswith(('mur','plafond','sol','plancher','fenetre','fenêtre','exterieur','porte','rideau')) or 'ilot' in n and ('comptoir' in n or 'plan' in n) or 'peninsule' in n and 'comptoir' in n or 'uspension' in n and ('abat' in n or 'cone' in n or 'corps' in n) :
            a,b=bb(o); print('  ',o.name,a,b)
    for o in bpy.data.objects:
        if o.type=='CAMERA': print('   CAM',o.name,[round(x,2) for x in o.matrix_world.translation],round(o.data.lens,1),[round(x,2) for x in (o.matrix_world.to_quaternion()@mathutils.Vector((0,0,-1)))])

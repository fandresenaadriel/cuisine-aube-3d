import os
U="/mnt/user-data/uploads/Cuisine Aube 3D"
# light groups: first regex that matches the light / emissive object's name wins
K={
 'noyer':   dict(file=f"{U}/Cuisine noyer ilot et coin cafe/cuisine_noyer_ilot_coin_cafe.blend", cam='Cam_2_Ilot_3-4',
                 groups=[('sol',r'socle'),('cafe',r'cafe'),('haut',r'sous_ho|sous_hauts|hotte'),('susp',r'uspension|Spot'),('jour',r'.')]),
 'chene':   dict(file=f"{U}/Chene pierre/blend/Cuisine_Aube_B.blend", cam='CAM_vue_large',
                 groups=[('cafe',r'^Cafe'),('gauche',r'^Haut_gauche'),('haut',r'LED'),('jour',r'.')]),
 'clair':   dict(file=f"{U}/Chene quartz/blend/Cuisine_Aube_C.blend", cam='CAM_vue_large',
                 groups=[('gauche',r'^Haut_gauche'),('haut',r'LED'),('jour',r'.')]),
 'arche':   dict(file=f"{U}/Blanche shaker ilot/blend/Cuisine_Aube_D.blend", cam='CAM_vue_large',
                 groups=[('cafe',r'^(Cafe|Niche|Vitrine)'),('susp',r'^Suspension'),('haut',r'LED'),('jour',r'.')]),
 'quartz':  dict(file=f"{U}/Blanche quartz noir/blend/Cuisine_Aube_E.blend", cam='CAM_vue_large',
                 groups=[('sol',r'plinthe'),('susp',r'^Suspension'),('haut',r'LED'),('jour',r'.')]),
 'ligne':   dict(file=f"{U}/Noyer coin cafe/blend/Cuisine_Aube_F.blend", cam='CAM_vue_large',
                 groups=[('sol',r'plinthe'),('cafe',r'^Cafe'),('susp',r'^Suspension'),('haut',r'LED'),('jour',r'.')]),
 'foret':   dict(file=f"{U}/Cuisine verte/cuisine_verte.blend", cam='Camera_face',
                 groups=[('haut',r'LED'),('susp',r'[Ss]pot'),('jour',r'.')]),
 'onyx':    dict(file=f"{U}/Quartz lumineux/quartz_lumineux.blend", cam='Camera_Face',
                 groups=[('onyx',r'Quartz|Ilot'),('haut',r'LED'),('susp',r'Suspension|Ampoule'),('jour',r'.')]),
}
TEX=f"{U}/_script/textures"
def open_scene(key):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=K[key]['file'])
    for im in bpy.data.images:
        if im.source=='FILE' and not im.packed_file:
            p=f"{TEX}/{im.name}"
            if os.path.exists(p): im.filepath=p; im.reload()
            else: print('MISSING',im.name)
    sc=bpy.context.scene; sc.frame_set(sc.frame_end)
    return sc
def interior_state(key):
    """every wall, ceiling and window visible; networks, dimensions and boolean cutters hidden"""
    import bpy
    for o in bpy.data.objects:
        n=o.name.lower()
        if o.type not in('MESH','CURVE'): continue
        if 'decoupe' in n and not n.startswith('sol'): o.hide_render=True; continue
        if n.startswith(('mur_','plafond','exterieur','fenetre_','chevron','poutre_faitiere')): o.hide_render=False
    for c in bpy.data.collections:
        if any(w in c.name.lower() for w in('plomberie','electricite','reseaux','cotes')): c.hide_render=True

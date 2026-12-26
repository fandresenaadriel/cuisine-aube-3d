"""Blender kitchen -> web: geometry + original assembly animation + crisp material tiles + baked light.
   python k3d.py KEY geo                -> tiles, geometry, animation, uv2, saves bake.blend
   python k3d.py KEY bake SF SS SPP     -> lightmaps (furniture SF, shell SS)"""
import bpy, sys, os, re, json, math, time, numpy as np, mathutils
sys.path.insert(0,'/home/claude/work/b3d')
from kitchens import K, open_scene, interior_state
V=mathutils.Vector
key=sys.argv[1]; mode=sys.argv[2]
OUT=f'/home/claude/work/b3d/k3d/{key}'; os.makedirs(OUT,exist_ok=True)
t00=time.time()
NET=re.compile(r'^(Eau_|Evac|Alim|Gaine|Boite_|Boitier|Vanne|Siphon|Tuyau|Cable|Prise_cable)',re.I)
SHELL=re.compile(r'^(Mur|Plafond|Sol|Plancher)',re.I)
DAYM=re.compile(r'(Exterieur|Vitre_Jour|Nuit|Plafonnier|Afficheur|Frigo vin)',re.I)
LEDM=re.compile(r'(LED|Ruban|Ampoule|Onyx_Lum)',re.I)
GLASS=re.compile(r'^(Vitre($| )|Verre($|_depoli| clair| trans)|Vitre$|Verre$)',re.I)

def bsdf(m):
    if not m or not m.use_nodes: return None
    return next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
def is_glass(m):
    b=bsdf(m); return bool(b and b.inputs['Transmission Weight'].default_value>.5)
def emission(m):
    b=bsdf(m)
    if b: return b.inputs['Emission Strength'].default_value
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='EMISSION': return n.inputs['Strength'].default_value
    return 0

def geo():
    sc=open_scene(key)
    F1=sc.frame_end; F0=sc.frame_start
    for c in bpy.data.collections:
        if 'cote' in c.name.lower(): c.hide_render=True
    objs=[]
    for o in bpy.data.objects:
        if o.type not in('MESH','CURVE'): continue
        n=o.name.lower()
        if 'decoupe' in n and not n.startswith('sol'): continue
        if n.startswith(('cote_','texte','fleche')): continue
        if any(c.hide_render for c in o.users_collection): continue
        objs.append(o)
    # ---- the original animation, sampled from the evaluated scene
    step=2; frames=list(range(F0,F1+1,step)); 
    if frames[-1]!=F1: frames.append(F1)
    T=np.zeros((len(frames),len(objs),16),np.float32); Vz=np.zeros((len(frames),len(objs)),bool)
    for i,f in enumerate(frames):
        sc.frame_set(f)
        for j,o in enumerate(objs):
            T[i,j]=np.array(o.matrix_world,dtype=np.float32).ravel(); Vz[i,j]=not o.hide_render
    sc.frame_set(F1)
    final_hidden={o.name for j,o in enumerate(objs) if o.hide_render}
    interior_state(key)
    dg=bpy.context.evaluated_depsgraph_get()
    # ---- gather
    P=[];N=[];TRI=[];MAT=[];OBJ=[];SH=[]; names=[]; mats=[]; midx={}; pv=[]; rec=[]
    vo=0
    centre=None
    lo=np.array([1e9]*3); hi=-lo
    for o in objs:
        if re.match(r'^(Sol|Plancher)',o.name): 
            for c in o.bound_box:
                w=o.matrix_world@V(c); lo=np.minimum(lo,w); hi=np.maximum(hi,w)
    centre=(lo+hi)/2; centre[2]=1.35
    print('floor',lo,hi)
    for j,o in enumerate(objs):
        if o.hide_render and not NET.match(o.name): continue
        e=o.evaluated_get(dg)
        try: m=e.to_mesh()
        except RuntimeError: continue
        if m is None or len(m.polygons)==0: continue
        m.calc_loop_triangles()
        nv=len(m.vertices); mw=np.array(o.matrix_world)
        co=np.empty(nv*3,np.float32); m.vertices.foreach_get('co',co); co=co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
        nt=len(m.loop_triangles); tl=np.empty(nt*3,np.int32); m.loop_triangles.foreach_get('loops',tl)
        lv=np.empty(len(m.loops),np.int32); m.loops.foreach_get('vertex_index',lv)
        cn=np.empty(len(m.loops)*3,np.float32); m.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3)
        nm=np.linalg.inv(mw[:3,:3]); cn=cn@nm; cn/=np.maximum(np.linalg.norm(cn,axis=1,keepdims=True),1e-9)
        tm=np.empty(nt,np.int32); m.loop_triangles.foreach_get('material_index',tm)
        flip=np.linalg.det(mw[:3,:3])<0
        tri=tl.reshape(-1,3)
        if flip: tri=tri[:,::-1]
        shell=bool(SHELL.match(o.name)) and 'ventil' not in o.name.lower()
        p=co[lv[tri]]; n=cn[tri]
        slots=[mt.name if mt else None for mt in m.materials] or [None]
        mi=np.array([slots[min(k,len(slots)-1)] is not None and slots[min(k,len(slots)-1)] or '' for k in tm],object)
        if shell:   # only the faces that look into the room
            fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fc=p.mean(1); keep=((centre-fc)*fn).sum(1)>1e-7
            p=p[keep]; n=n[keep]; mi=mi[keep]
        e.to_mesh_clear()
        if len(p)==0: continue
        oid=len(names); names.append(o.name); pv.append([float(x) for x in mw[:3,3]])
        for nmn in set(mi):
            if nmn not in midx: midx[nmn]=len(mats); mats.append(nmn)
        P.append(p); N.append(n); MAT.append(np.array([midx[x] for x in mi],np.int32)); OBJ.append(np.full(len(p),oid,np.int32)); SH.append(np.full(len(p),shell,bool))
        rec.append(j)
    P=np.concatenate(P);N=np.concatenate(N);MAT=np.concatenate(MAT);OBJ=np.concatenate(OBJ);SH=np.concatenate(SH)
    print(key,'objects',len(names),'tris',len(P),'shell',SH.sum(),'mats',len(mats))
    # ---- animation keys relative to the final pose
    anim=[]
    for oid,j in enumerate(rec):
        A=T[:,j].reshape(-1,4,4); L=A[:,:3,3]; 
        dec=[mathutils.Matrix(a.tolist()).decompose() for a in A]
        lF,qF,sF=dec[-1]; RF=np.abs(np.array(qF.to_matrix()))
        rows=[]
        qp=None
        for (l,q,s) in dec:
            rel=q@qF.inverted(); th=2*math.atan2(rel.z,rel.w); th=(th+math.pi)%(2*math.pi)-math.pi
            sr=np.array([s[k]/sF[k] if abs(sF[k])>1e-6 else 1 for k in range(3)]); sw=RF@sr
            rows.append([l[0]-lF[0],l[1]-lF[1],l[2]-lF[2],th,sw[0],sw[1],sw[2]])
        R=np.array(rows); vis=Vz[:,j]
        if names[oid] in final_hidden and not NET.match(names[oid]): vis=np.ones(len(vis),bool)   # walls, ceiling, windows: shown from the start
        elif NET.match(names[oid]): vis=vis if vis.any() else np.ones(len(vis),bool)
        first=int(np.argmax(vis)) if vis.any() else 0
        R=R[first:]; fr=np.array(frames[first:],float)
        # simplify: keep the points a straight line would miss
        W=np.array([1,1,1,1,1,1,1.0]); keep={0,len(R)-1}
        def rdp(a,b):
            if b-a<2: return
            t=((fr[a:b+1]-fr[a])/(fr[b]-fr[a]))[:,None]; d=np.abs(R[a:b+1]-(R[a]*(1-t)+R[b]*t)).max(1); k=int(d.argmax())
            if d[k]>0.012: keep.add(a+k); rdp(a,a+k); rdp(a+k,b)
        rdp(0,len(R)-1); ks=sorted(keep)
        if np.abs(R).max(0)[:4].max()<1e-3 and np.abs(R[:,4:]-1).max()<1e-3: ks=[0]
        anim.append({'a':frames[first],'k':[[float(fr[k])]+[round(float(v),4) for v in R[k]] for k in ks]})
    # ---- material tiles
    areaN={}
    fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(fn,axis=1)/2
    minfo=[]
    for i,nmn in enumerate(mats):
        m=bpy.data.materials.get(nmn) if nmn else None; b=bsdf(m); s=MAT==i
        d={'n':nmn,'area':round(float(ar[s].sum()),3)}
        if b:
            bc=b.inputs['Base Color']; d.update(c=[round(v,4) for v in bc.default_value[:3]],r=round(b.inputs['Roughness'].default_value,3),m=round(b.inputs['Metallic'].default_value,2),coat=round(b.inputs['Coat Weight'].default_value,2),e=round(b.inputs['Emission Strength'].default_value,2),ec=[round(v,4) for v in b.inputs['Emission Color'].default_value[:3]],glass=is_glass(m),linked=bc.is_linked,rl=b.inputs['Roughness'].is_linked)
            hz=float(ar[s][np.abs(fn[s][:,2])>np.abs(fn[s][:,:2]).max(1)].sum()); d['horiz']=hz>0.5*d['area']
        elif m: d.update(c=[.8,.8,.8],r=.6,m=0,e=emission(m),ec=[1,1,1],glass=False,linked=False)
        else: d.update(c=[.8,.8,.8],r=.6,m=0,e=0,glass=False,linked=False)
        minfo.append(d)
    json.dump({'names':names,'pivots':pv,'anim':anim,'mats':minfo,'f0':F0,'f1':F1,'fps':sc.render.fps,'centre':centre.tolist(),'lo':lo.tolist(),'hi':hi.tolist()},open(OUT+'/meta.json','w'))
    np.savez(OUT+'/geo.npz',P=P.astype(np.float32),N=N.astype(np.float32),MAT=MAT,OBJ=OBJ,SH=SH)
    tiles(minfo)
    build_bake(P,N,MAT,OBJ,SH,mats,minfo)

def tiles(minfo):
    """each patterned material rendered flat, 1.2 m (floors 2.4 m) across, base colour only"""
    sc=bpy.data.scenes.new('T'); bpy.context.window.scene=sc if bpy.context.window else None
    w=bpy.data.worlds.new('W0'); sc.world=w
    sc.render.engine='CYCLES'; sc.cycles.samples=6; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
    sc.render.resolution_x=sc.render.resolution_y=1024; sc.render.image_settings.file_format='PNG'
    cd=bpy.data.cameras.new('TC'); cd.type='ORTHO'; co=bpy.data.objects.new('TC',cd); sc.collection.objects.link(co); sc.camera=co
    for d in minfo:
        if not d.get('linked') or d['area']<0.12: continue
        m=bpy.data.materials[d['n']].copy(); nt=m.node_tree; b=bsdf(m); src=b.inputs['Base Color'].links[0].from_socket
        em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(src,em.inputs['Color']); out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
        nt.links.new(em.outputs[0],out.inputs['Surface'])
        S=2.4 if re.search(r'(Sol|Parquet|Carrelage|Marbre noir)',d['n']) else 1.2
        me=bpy.data.meshes.new('q')
        if d['horiz']: vs=[(0,0,0),(S,0,0),(S,S,0),(0,S,0)]
        else: vs=[(0,0,0),(S,0,0),(S,0,S),(0,0,S)]
        me.from_pydata(vs,[],[(0,1,2,3)]); me.uv_layers.new(name='u'); 
        for k,uv in enumerate([(0,0),(1,0),(1,1),(0,1)]): me.uv_layers[0].data[k].uv=uv
        me.materials.append(m); ob=bpy.data.objects.new('q',me); sc.collection.objects.link(ob)
        cd.ortho_scale=S
        if d['horiz']: co.location=(S/2,S/2,3); co.rotation_euler=(0,0,0)
        else: co.location=(S/2,-3,S/2); co.rotation_euler=(math.pi/2,0,0)
        fn=re.sub(r'[^a-z0-9]+','_',d['n'].lower().replace('é','e').replace('è','e')).strip('_'); d['tile']=fn; d['ts']=S
        sc.render.filepath=f'{OUT}/tile_{fn}.png'; bpy.ops.render.render(write_still=True,scene=sc.name)
        bpy.data.objects.remove(ob)
    j=json.load(open(OUT+'/meta.json')); j['mats']=minfo; json.dump(j,open(OUT+'/meta.json','w'))
    if bpy.context.window: bpy.context.window.scene=bpy.data.scenes[0]
    print('tiles',[d['tile'] for d in minfo if 'tile' in d],round(time.time()-t00))

def build_bake(P,N,MAT,OBJ,SH,mats,minfo):
    sc=next(s for s in bpy.data.scenes if s.name!='T')
    if bpy.context.window: bpy.context.window.scene=sc
    glass={i for i,d in enumerate(minfo) if d.get('glass')}; ext={i for i,d in enumerate(minfo) if d['n'] and re.search(r'(Exterieur|Vitre_Jour|Nuit)',d['n'])}
    names=json.load(open(OUT+'/meta.json'))['names']; netid={i for i,n in enumerate(names) if NET.match(n)}
    isn=np.isin(OBJ,list(netid)); isg=np.isin(MAT,list(glass)); isx=np.isin(MAT,list(ext))
    parts={'S':SH&~isg&~isx,'F':~SH&~isg&~isx&~isn}
    # the originals leave the bake; what stays: lights, world, the window backdrop
    for o in list(bpy.data.objects):
        if o.type in('MESH','CURVE','FONT','EMPTY'):
            if o.type=='MESH' and any(s.material and re.search(r'(Exterieur|Vitre_Jour|Nuit)',s.material.name) for s in o.material_slots): 
                o.hide_render=False; continue
            if o.type=='EMPTY' and o.children: continue
            bpy.data.objects.remove(o)
    for c in bpy.data.collections: c.hide_render=False
    uv={}
    for tag,sel in parts.items():
        idx=np.nonzero(sel)[0]; me=bpy.data.meshes.new('B'+tag); p=P[idx].reshape(-1,3)
        # weld corners so that flat neighbours share an island
        q=np.round(p*2e4).astype(np.int64); ob_=np.repeat(OBJ[idx],3); kk=np.concatenate([q,ob_[:,None]],1)
        u,inv=np.unique(kk,axis=0,return_inverse=True); inv=inv.ravel(); first=np.zeros(len(u),int); first[inv]=np.arange(len(inv))
        tri=inv.reshape(-1,3); bad=(tri[:,0]==tri[:,1])|(tri[:,1]==tri[:,2])|(tri[:,0]==tri[:,2])
        me.vertices.add(len(u)); me.vertices.foreach_set('co',p[first].ravel())
        me.loops.add(len(tri)*3); me.loops.foreach_set('vertex_index',tri.ravel().astype(np.int32))
        me.polygons.add(len(tri)); me.polygons.foreach_set('loop_start',np.arange(0,len(tri)*3,3,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(tri),3,np.int32))
        used=sorted(set(MAT[idx].tolist())); rm={m:i for i,m in enumerate(used)}
        for m in used: me.materials.append(bpy.data.materials.get(mats[m]) or bpy.data.materials.new('vide'))
        me.polygons.foreach_set('material_index',np.array([rm[m] for m in MAT[idx]],np.int32)); me.update(calc_edges=True)
        o=bpy.data.objects.new('B'+tag,me); sc.collection.objects.link(o)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        me.uv_layers.new(name='lm'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=0,area_weight=0,correct_aspect=False,scale_to_bounds=False)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=0.0011 if tag=='F' else 0.003,shape_method='AABB')
        bpy.ops.object.mode_set(mode='OBJECT')
        a=np.empty(len(me.loops)*2,np.float32); me.uv_layers['lm'].data.foreach_get('uv',a); a=a.reshape(-1,3,2); uv[tag]=(idx,a)
        e1=a[:,1]-a[:,0]; e2=a[:,2]-a[:,0]; print('uv',tag,'tris',len(idx),'fill',round(float(np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()/2),3),'range',a.min().round(3),a.max().round(3),round(time.time()-t00))
    UV2=np.zeros((len(P),3,2),np.float32)
    for tag,(idx,a) in uv.items(): UV2[idx]=a
    np.savez(OUT+'/uv2.npz',UV2=UV2,part=np.where(parts['S'],1,np.where(parts['F'],2,np.where(isn,3,np.where(isx,4,5)))).astype(np.int8))
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/bake.blend',compress=True); print('saved',round(time.time()-t00))

def bake():
    SF=int(sys.argv[3]); SS=int(sys.argv[4]); SPP=int(sys.argv[5])
    bpy.ops.wm.open_mainfile(filepath=OUT+'/bake.blend'); sc=next(s for s in bpy.data.scenes if s.name!='T')
    G=K[key]['groups']
    def grp(n):
        for g,r in G:
            if re.search(r,n): return g
    r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.use_denoising=False; c.use_adaptive_sampling=False
    c.max_bounces=5; c.diffuse_bounces=5; c.glossy_bounces=1; c.transmission_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; c.use_light_tree=True
    bs=r.bake; bs.use_pass_direct=True; bs.use_pass_indirect=True; bs.use_pass_color=False; bs.margin=6; bs.margin_type='EXTEND'; bs.use_clear=True
    lights=[o for o in bpy.data.objects if o.type=='LIGHT']; base={m.name:emission(m) for m in bpy.data.materials}
    bgs=[n for n in (sc.world.node_tree.nodes if sc.world and sc.world.use_nodes else []) if n.type=='BACKGROUND']; bg0=[n.inputs['Strength'].default_value for n in bgs]
    def setem(m,v):
        b=bsdf(m)
        if b:
            for l in list(b.inputs['Emission Strength'].links): m.node_tree.links.remove(l)
            b.inputs['Emission Strength'].default_value=v
    onyx=1.0 if key=='onyx' else 0
    def light(day):
        for o in lights: o.hide_render = (grp(o.name)!='jour') if day else (grp(o.name)=='jour')
        for m in bpy.data.materials:
            if DAYM.search(m.name): setem(m, base[m.name] if day else 0)
            elif LEDM.search(m.name): setem(m, 0 if day else (max(base[m.name],2.6) if 'Onyx' in m.name else base[m.name]))
        for n,v in zip(bgs,bg0): n.inputs['Strength'].default_value = v if day else 0
        for o in bpy.data.objects:
            if o.type=='MESH' and o.name not in('BS','BF') and day is not None: o.hide_render=not day
    def run(ob,name,size,spp):
        im=bpy.data.images.new(name,size,size,alpha=False,float_buffer=True)
        for s in ob.material_slots:
            m=s.material
            if not m.use_nodes: m.use_nodes=True
            nt=m.node_tree; nd=nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); nd.name='BAKE'; nd.image=im; nt.nodes.active=nd
        c.samples=spp; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
        t=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); 
        a=np.empty(size*size*4,np.float32); im.pixels.foreach_get(a); np.save(f'{OUT}/lm_{name}.npy',a.reshape(size,size,4)[:,:,:3].astype(np.float16))
        print('BAKE',key,name,size,spp,round(time.time()-t),'s mean',a.reshape(-1,4)[:,:3].mean().round(4),flush=True)
        for s in ob.material_slots: s.material.node_tree.nodes.remove(s.material.node_tree.nodes['BAKE'])
        bpy.data.images.remove(im)
    S=bpy.data.objects['BS']; F=bpy.data.objects['BF']
    only=os.environ.get('ONLY','Sj,Fj,Se,Sl,Fl').split(',')
    if 'Sj' in only: light(True); run(S,'Sj',SS,SPP)
    if 'Fj' in only: light(True); run(F,'Fj',SF,SPP)
    if 'Se' in only: light(True); F.hide_render=True; run(S,'Se',SS//2,SPP); F.hide_render=False
    if 'Sl' in only: light(False); run(S,'Sl',SS,SPP)
    if 'Fl' in only: light(False); run(F,'Fl',SF,SPP)
    print('BAKEDONE',key,round(time.time()-t00))
{'geo':geo,'bake':bake}[mode]()

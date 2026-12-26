"""OIDN on the lightmaps, guided by normals and object ids drawn in the same UV space"""
import bpy, sys, os, numpy as np
sys.path.insert(0,'/home/claude/work/b3d')
for key in sys.argv[1:]:
    I=f'/home/claude/work/b3d/k3d/{key}/'; aux=np.load(I+'aux.npz')
    for nm in ('Sj','Sl','Se','Fj','Fl'):
        p=I+f'pre_{nm}.npy'
        if not os.path.exists(p): continue
        a=np.load(p).astype(np.float32); n=a.shape[0]; sc=bpy.context.scene; sc.use_nodes=True; nt=sc.node_tree; nt.nodes.clear()
        def im(name,x):
            i=bpy.data.images.new(name,n,n,alpha=False,float_buffer=True); i.colorspace_settings.name='Non-Color'; i.pixels.foreach_set(np.concatenate([x,np.ones((n,n,1),np.float32)],2).astype(np.float32).ravel()); i.update(); i.pack(); nd=nt.nodes.new('CompositorNodeImage'); nd.image=i; return nd
        part=nm[0]; N=aux[f'{part}{n}_n'].astype(np.float32); C=aux[f'{part}{n}_a'].astype(np.float32)
        A=im('c',a); B=im('n',N); D=im('a',C); dn=nt.nodes.new('CompositorNodeDenoise'); dn.use_hdr=True; dn.prefilter='NONE'
        nt.links.new(A.outputs[0],dn.inputs['Image']); nt.links.new(B.outputs[0],dn.inputs['Normal']); nt.links.new(D.outputs[0],dn.inputs['Albedo'])
        out=nt.nodes.new('CompositorNodeOutputFile'); out.base_path=I; out.format.file_format='OPEN_EXR'; out.format.color_depth='32'; out.format.color_management='OVERRIDE'; out.format.linear_colorspace_settings.name='Non-Color'; out.file_slots.clear(); out.file_slots.new(f'dn_{nm}_'); nt.links.new(dn.outputs[0],out.inputs[0])
        co=nt.nodes.new('CompositorNodeComposite'); nt.links.new(dn.outputs[0],co.inputs[0])
        r=sc.render; r.resolution_x=r.resolution_y=n; r.resolution_percentage=100; bpy.ops.render.render()
        import glob; f=sorted(glob.glob(I+f'dn_{nm}_*.exr'))[-1]; q=bpy.data.images.load(f); q.colorspace_settings.name='Non-Color'; b=np.empty(n*n*4,np.float32); q.pixels.foreach_get(b); b=b.reshape(n,n,4)[:,:,:3]; np.save(I+f'dn_{nm}.npy',b.astype(np.float16)); os.remove(f)
        print('DN',key,nm,n,'mean',a.mean().round(3),b.mean().round(3),flush=True)
        for i in list(bpy.data.images): bpy.data.images.remove(i)

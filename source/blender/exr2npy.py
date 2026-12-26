import bpy, sys, os, glob, numpy as np
for D in sys.argv[1:]:
    d={}
    for f in glob.glob(D+'/*.exr'):
        im=bpy.data.images.load(os.path.abspath(f)); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a)
        n=os.path.basename(f).split('_')[0]; d[n]=(a.reshape(h,w,4)[::-1,:,0] if n=='mist' else a.reshape(h,w,4)[::-1,:,:3]).astype(np.float16); bpy.data.images.remove(im)
    np.savez(D+'/raw.npz',**d); print(D,list(d))

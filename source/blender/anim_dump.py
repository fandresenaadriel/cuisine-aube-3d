import bpy, sys, json
f=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=f)
sc=bpy.context.scene
rows=[]
for o in bpy.data.objects:
    if not(o.animation_data and o.animation_data.action): continue
    d={}
    for fc in o.animation_data.action.fcurves:
        d[f'{fc.data_path}[{fc.array_index}]']=[(round(k.co[0],1),round(k.co[1],3),k.interpolation) for k in fc.keyframe_points]
    rows.append((o.name,o.users_collection[0].name if o.users_collection else '',d))
print('N',len(rows))
import itertools
rows.sort(key=lambda r:min(k[0][0] for k in r[2].values()))
for n,c,d in rows[:14]+rows[60:66]+rows[150:154]+rows[-10:]:
    print(n,'|',c,'|',json.dumps(d)[:700])
print([ (m.name,m.frame) for m in sc.timeline_markers])
for l in bpy.data.lights:
    if l.animation_data and l.animation_data.action:
        print(l.name,[(fc.data_path,[(k.co[0],round(k.co[1],2)) for k in fc.keyframe_points]) for fc in l.animation_data.action.fcurves]); break

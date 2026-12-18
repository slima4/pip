"""Read-only fit check in a disposable Blender background process."""
import bpy,math
assert bpy.app.background
from mathutils.bvhtree import BVHTree
S=bpy.context.scene
assert S.name=='The Memory Stall'
def tree(o,mesh=None,stock=False):
    m=mesh if mesh else o.data
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons if not stock or m.materials[p.material_index].name=='MS_Stock'])
static={o.name:tree(o) for c in list(S.collection.children)[:4] for o in c.objects if o.type=='MESH' and o.name!='Deck'}
rig=S.objects['Merchant_Rig']
for act in rig.animation_data.nla_tracks:
    action=act.strips[0].action
    rig.animation_data.action=action
    hits=set()
    for f in range(1,int(action.frame_range[1])+1,1):
        S.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        for name in ['Merchant','OfferedMemory']:
            ob=S.objects[name].evaluated_get(deps)
            mesh=ob.to_mesh();bv=tree(ob,mesh);ob.to_mesh_clear()
            for k,t in static.items():
                if bv.overlap(t):hits.add((name,k))
    print(action.name,'contacts',hits)
    assert not hits
for case in ['CaseWest','CaseEast']:
    lid=S.objects[case+'Lid'];base=S.objects[case]
    mem=tree(base,stock=True);hits=set()
    for i in range(lid['open_degrees'],91):
        lid.rotation_euler.x=math.radians(i);bpy.context.view_layer.update()
        t=tree(lid)
        if t.overlap(mem):hits.add('stock')
        for k,bv in static.items():
            if k not in [case,lid.name] and t.overlap(bv):hits.add(k)
    print(case,'sweep contacts',hits)
    assert not hits

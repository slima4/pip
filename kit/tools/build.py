"""Lantern Exchange. Run in Blender 5.2 in object mode. Adds new scenes only."""
import bpy, bmesh, math, random, os
import numpy as np
from pathlib import Path
from math import sin,cos,pi,tau
from mathutils import Vector, Matrix
root=Path(__file__).resolve().parents[2]
tmp=root/'tmp/kit'
tmp.mkdir(exist_ok=True,parents=True)
rng=random.Random(137)
def rgb(h):
    return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def linear(h):
    return tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in rgb(h))
def scene(name):
    s=bpy.data.scenes.new(name)
    s.unit_settings.system='METRIC'
    s.render.engine='CYCLES'
    s.cycles.samples=15
    s.cycles.use_denoising=True
    s.cycles.max_bounces=4
    s.render.resolution_percentage=100
    s.render.resolution_x=1680
    s.render.resolution_y=1120
    s.view_settings.view_transform='Khronos PBR Neutral'
    s.world=bpy.data.worlds.new(name+' • Dusk')
    s.world.color=(.19,.15,.37)
    return s
library=scene('01 • Lantern Exchange | Kit')
street=scene('02 • Lantern Exchange | Test street')
def coll(s,name):
    c=bpy.data.collections.new(name)
    s.collection.children.link(c)
    return c
# One UV atlas. 16 banks of pixel clusters, chipped paint and wet highlights.
colors=['231c37','362747','503863','664b7a','392e58','534066','88533d','e79845',
        'edaa56','967299','25182d','443560','a24e35','d85509','ff8a08','ffc119']
arr=np.ones((512,512,4),dtype=np.float32)
rand=np.random.default_rng(59)
for j,h in enumerate(colors):
    part=arr[128*(j//4):128*(j//4+1),128*(j%4):128*(j%4+1),:3]
    mult=np.ones((128,128))
    for scale,k in [(8,.035),(4,.035),(2,.045),(1,.023)]:
        mult+=rand.integers(-2,3,(128//scale,128//scale)).repeat(scale,0).repeat(scale,1)*k
    part[:]=np.array(rgb(h))*mult[:,:,None]
    for i in range(165):
        x,y=rand.integers(1,125,2)
        w=int(rand.choice([1,1,1,2,3]))
        chip=part[y:y+1,x:x+w]
        if i%7==0 and j<6:chip[:]=rgb('a0644c')
        elif j==11 and i%3==0:chip[:]=rgb('996c90' if i%2 else '9188be')
        else:chip*=1.33 if i%2 else .70
    if j>=13:
        for i in range(128):
            part[i,:,:]*=1-.17*(i/128)
np.clip(arr,0,1,out=arr)
atlas=bpy.data.images.new('LE • Foundry 512',width=512,height=512,alpha=False)
atlas.pixels.foreach_set(arr.ravel())
atlas.update()
atlas.pack()
mats=[]
for name,met,rough,em in [('Enamel',.28,.39,0),('Brass',.60,.31,0),('Rain',.31,.17,0),('Ember',0,.32,3.0)]:
    m=bpy.data.materials.new('LE • '+name)
    m.use_nodes=True
    t=m.node_tree
    bs=t.nodes.get('Principled BSDF')
    bs.inputs['Metallic'].default_value=met
    bs.inputs['Roughness'].default_value=rough
    tex=t.nodes.new('ShaderNodeTexImage')
    tex.image=atlas
    tex.interpolation='Closest'
    tex.location=(-390,260)
    t.links.new(tex.outputs[0],bs.inputs['Base Color'])
    if em:
        t.links.new(tex.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=em
    mats.append(m)
# Append polygon shells to a common mesh per rigid part.
def begin():
    global verts,faces,swatches
    verts=[];faces=[];swatches=[]
def shell(v,f,k):
    j=len(verts)
    verts.extend(v)
    faces.extend(tuple(j+a for a in face) for face in f)
    swatches.extend([k]*len(f))
def box(x,y,z,w,d,h,k,angle=0,axis='Y'):
    R=Matrix.Rotation(angle,3,axis)
    v=[R@Vector((a*w/2,b*d/2,c*h/2))+Vector((x,y,z)) for c in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    shell(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
def shape(points,y,d,k):
    n=len(points)
    v=[(x,Y,z) for Y in (y-d/2,y+d/2) for x,z in points]
    shell(v,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],k)
def cyl(x,y,z,r,d,k,n=12,axis='Y'):
    rot={'Y':Matrix.Identity(3),'Z':Matrix.Rotation(pi/2,3,'X'),'X':Matrix.Rotation(-pi/2,3,'Z')}[axis]
    v=[rot@Vector((r*cos(tau*i/n),u,r*sin(tau*i/n)))+Vector((x,y,z)) for u in (-d/2,d/2) for i in range(n)]
    shell(v,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],k)
def arc(x,z,r,R,y,d,k,n=24,a=0,b=tau):
    for i in range(n):
        t=a+(b-a)*i/n
        u=a+(b-a)*(i+1)/n
        shape([(x+rad*cos(ang),z+rad*sin(ang)) for rad,ang in [(r,t),(R,t),(R,u),(r,u)]],y,d,k)
def bolt(x,y,z,r=.035):
    cyl(x,y,z,r,.024,0,8)
    cyl(x,y-.014,z,r*.67,.016,6,6)
def finish(name,bevel=.009):
    me=bpy.data.meshes.new('LE_'+name)
    me.from_pydata(verts,[],faces)
    me.update()
    bm=bmesh.new();bm.from_mesh(me)
    for face,k in zip(bm.faces,swatches):face.material_index=k
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bevel:
        # Keep small hardware faceted. Chamfer only the larger boxes.
        ed=[e for e in bm.edges if e.calc_length()>.055 and all(len(f.verts)==4 for f in e.link_faces) and e.calc_face_angle(0)>1.3 and all(t.calc_length()>.028 for v in e.verts for t in v.link_edges)]
        if ed:bmesh.ops.bevel(bm,geom=ed,offset=bevel,segments=1,affect='EDGES',clamp_overlap=True)
    bm.to_mesh(me);bm.free();me.update()
    uv=me.uv_layers.new(name='Pixel atlas')
    used={}
    for p in me.polygons:
        k=p.material_index
        bank=3 if k>=13 else 1 if k in (6,7,8) else 2 if k==11 else 0
        if bank not in used:
            used[bank]=len(used);me.materials.append(mats[bank])
        p.material_index=used[bank]
        axis=max(range(3),key=lambda a:abs(p.normal[a]))
        axes=[i for i in range(3) if i!=axis]
        pts=[me.vertices[me.loops[l].vertex_index].co for l in p.loop_indices]
        for a,b in enumerate(axes):
            lo=min(v[b] for v in pts)
            span=max(v[b] for v in pts)-lo
            off=(k%4 if a==0 else k//4)*128+rng.uniform(2,max(2,125-span*40))
            for l,v in zip(p.loop_indices,pts):uv.data[l].uv[a]=(off+(v[b]-lo)*40)/512
    obj=bpy.data.objects.new('LE_'+name,me)
    return obj
modules={}
def register(key,obj,location,extras=()):
    c=coll(library,'LE • '+key)
    c.objects.link(obj)
    for child,local in extras:
        c.objects.link(child);child.parent=obj;child.location=local
    obj.location=location
    obj['grid_m']=1
    obj['kit_id']=key
    c.instance_offset=location
    c.asset_mark()
    c.asset_data.description='The Lantern Exchange • '+key+' • metric grid'
    modules[key]=(c,obj)
    return obj
def deck():
    begin()
    box(1,-1,-.159,1.98,1.98,.166,0)
    for i in range(4):
        for j in range(4):
            x=.25+i*.5;y=-.25-j*.5
            box(x,y,-.046,.495,.495,.092,11)
            for a in [-1,1]:
                cyl(x+a*.196,y+.193,-.001,.015,.003,6,6,'Z')
    for s in (0,1):
        for i in range(6):
            q=.375+.25*i
            box(q,-.04-s*1.92,-.128,.247,.08,.225,2 if i%2 else 4)
            box(.04+s*1.92,-q,-.128,.08,.247,.225,4 if i%2 else 2)
        box(1,-.36-s*1.28,-.285,1.83,.21,.13,1)
        for t in (0,1):
            x=.125+s*1.75;y=-.125-t*1.75
            # Corner shoes sit below the flat walking surface.
            box(x,y,-.138,.25,.25,.259,7)
            if t:cyl(x,-1.997,-.13,.039,.012,1,8)
            box(x,y,.001,.232,.232,.002,7)
            cyl(x,y,.002,.033,.003,6,8,'Z')
            x=.34+s*1.32;y=-.34-t*1.32
            box(x,y,-.423,.275,.27,.39,4)
            box(x,y,-.592,.31,.31,.105,1)
            cyl(x,y,-.685,.099,.085,0,10,'Z')
    for y in (-.365,-1.635):
        cyl(1,y,-.487,.098,1.29,1,12,'X')
        for x in (.54,1.46):
            cyl(x,y,-.487,.132,.178,6,12,'X')
            cyl(x,y,-.487,.136,.096,13,12,'X')
        cyl(1,y,-.487,.118,.10,4,12,'X')
    return finish('Deck_2x2')
def post(x,y,lit=True):
    box(x,y,.435,.152,.152,.82,4)
    for z in (.08,.785):
        box(x,y,z,.218,.218,.15,7)
        bolt(x,y-.111,z,.027)
    box(x,y,.89,.23,.23,.065,1)
    if lit:
        box(x,y,1.025,.185,.185,.21,14)
        box(x,y,1.025,.19,.19,.124,15)
        for a in (-1,1):
            for b in (-1,1):box(x+a*.095,y+b*.095,1.026,.018,.018,.212,7)
        box(x,y,1.15,.22,.22,.045,7)
        box(x,y,1.184,.149,.149,.024,6)
def rail(width=2,ends=False):
    begin()
    x=.12 if ends else 0
    y=-.12 if ends else 0
    if ends:
        post(x,y);post(width-x,y)
    for z in (.39,.788):
        box(width/2,y,z,width-2*x-.15,.088,.09,2)
        for t in (.26,width-.26):
            box(t+x*(1 if t<1 else -1),y,z,.07,.104,.104,6)
    return finish('Rail_Inset' if ends else 'Rail_Beams')
def stair():
    begin()
    for i in range(6):
        z=(i+1)/6
        y=-2+(i+.5)/3
        box(1,y,(z-.024)/2,1.84,.331,z-.024,4)
        box(1,y,z-.024,1.79,.322,.048,11)
        box(1,y-.152,z-.059,1.78,.029,.072,3)
        for x in (.23,1.77):box(x,y-.158,z-.05,.109,.04,.079,7)
    for x in (.11,1.89):
        post(x,-1.89,False)
        box(x,-.11,.90,.16,.16,1.78,4)
        for z in (.965,1.68):
            box(x,-.11,z,.211,.211,.15,7)
            bolt(x,-.221,z)
        for z in (.394,1.23):box(x,-1,z,.133,1.995,.14,2,math.atan(.5),'X')
        box(x,-1,1.312,.108,1.99,.042,6,math.atan(.5),'X')
    return finish('Stair_1m')
def curb():
    begin()
    for i in range(4):box(.25+i/2,-.10,.134,.496,.20,.267,4)
    for x in (.12,1.88):
        box(x,-.10,.15,.235,.215,.30,2)
        box(x,-.10,.315,.24,.218,.063,7)
        bolt(x,-.209,.181)
    return finish('Curb')
register('Deck',deck(),(-5.1,-.95,0))
register('Railing',rail(ends=True),(-2.39,-.95,0))
register('Span',rail(),(-5.05,-4.1,-.77))
begin();post(0,0)
register('Post',finish('End_Post'),(-3.05,-4.1,-.77))
register('Curb',curb(),(3.1,-.95,0))
register('Stair',stair(),(.40,-.95,-.77))
def wall(kind):
    begin()
    for x in (.094,1.906):
        box(x,-.138,1.5,.18,.227,2.95,4)
        for z in (.14,2.86):
            box(x+(.045 if x<1 else -.045),-.158,z,.276,.316,.28,7)
            bolt(x+(.045 if x<1 else -.045),-.32,z,.049)
        for z in (.46,1.51,2.54):
            box(x,-.15,z,.187,.241,.045,2)
            bolt(x,-.281,z,.026)
    box(1,-.13,2.89,1.695,.25,.215,2)
    if kind!='Door':box(1,-.13,.11,1.69,.25,.215,4)
    for x in (.43,1,1.57):
        bolt(x,-.261,2.884,.029)
    if kind=='Door':
        for x in (.286,1.714):
            box(x,-.116,1.392,.229,.202,2.784,1)
            box(x,-.23,.915,.161,.156,1.83,6)
            box(x,-.32,.916,.093,.074,1.83,2)
            for z in (.19,.97,1.75):bolt(x,-.363,z)
        top=[(1+.6*cos(i*pi/16),1.83+.6*sin(i*pi/16)) for i in range(17)]
        shape(top+[(.4,2.8),(1.6,2.8)],-.11,.202,1)
        arc(1,1.83,.6,.769,-.235,.143,6,16,0,pi)
        arc(1,1.83,.634,.75,-.319,.067,2,16,0,pi)
        for i in (2,4,8,12,14):
            bolt(1+.69*cos(pi*i/16),-.362,1.83+.69*sin(pi*i/16))
        box(1,-.328,2.55,.164,.10,.181,7)
        frame=finish('Wall_Door')
        begin()
        shape([(.004,.006),(1.186,.006)]+[(.595+.591*cos(i*pi/16),1.83+.591*sin(i*pi/16)) for i in range(17)],0,.087,6)
        for x in (.315,.875):
            for z in (.26,.635):box(x,-.055,z,.515,.04,.32,1)
            box(x,-.058,1.35,.512,.04,.902,14)
            box(x,-.082,1.324,.494,.019,.741,15)
            box(x,-.099,1.35,.042,.044,.92,6)
        for z in (.879,1.352,1.832):box(.595,-.096,z,1.16,.057,.063,6)
        shape([(.595+.523*cos(i*pi/16),1.83+.523*sin(i*pi/16)) for i in range(17)],-.061,.028,14)
        for i in (1,2,3):
            t=i*pi/4
            box(.595+.257*cos(t),-.092,1.83+.257*sin(t),.529,.041,.045,6,-t)
        cyl(.595,-.11,1.83,.118,.074,7)
        box(.595,-.093,.924,.048,.077,1.826,6)
        box(1.05,-.103,.793,.075,.061,.162,7)
        cyl(1.05,-.161,.793,.054,.074,8)
        return frame,[(finish('Door_Hinge',.005),(.405,-.11,0))]
    # Recessed plate skins
    box(1,-.073,1.5,1.668,.14,2.69,0)
    for i in range(2):
        for j in range(3):
            x=.593+.814*i;z=.648+j*.855
            box(x,-.168,z,.806,.063,.844,[2,4,1,2,2,4][j+3*i])
            for px in (x-.324,x+.324):
                for pz in (z-.34,z+.34):
                    if kind=='Solid' or abs(pz-1.6)>.87:bolt(px,-.205,pz,.023)
    if kind=='Window':
        box(1,-.216,1.65,1.57,.097,1.856,0)
        for x in (.313,1.687):box(x,-.299,1.65,.112,.129,1.856,6)
        for z in (.79,2.515):
            box(1,-.33,z,1.682,.256,.143,2)
            for x in (.345,1,1.655):bolt(x,-.46,z)
        for x in (.485,1.515):box(x,-.284,.624,.153,.186,.234,6)
        for i in range(3):
            for j in range(3):
                x=.582+i*.418;z=1.12+.53*j
                box(x,-.273,z,.407,.057,.513,13 if j==2 else 14)
                box(x,-.306,z-.057,.36,.02,.401,14 if j==2 else 15)
        for x in (.792,1.208):box(x,-.327,1.65,.054,.075,1.62,6)
        for z in (1.384,1.915):box(1,-.332,z,1.31,.084,.056,6)
    if kind=='Fan':
        cyl(1,-.224,1.56,.787,.052,0,32)
        cyl(1,-.257,1.56,.698,.016,13,32)
        for i in range(13):
            x=(i-6)*.103
            box(1+x,-.276,1.56,.038,.019,2*math.sqrt(.7**2-x*x),6)
        arc(1,1.56,.704,.823,-.334,.237,0,32)
        arc(1,1.56,.727,.803,-.457,.052,6,32)
        arc(1,1.56,.816,.855,-.354,.112,3,32)
        for i in range(8):
            a=pi*i/4
            bolt(1+.764*cos(a),-.488,1.56+.764*sin(a),.029)
        case=finish('Wall_Fan')
        begin()
        for i in range(5):
            a=i*tau/5
            pts=[(x*cos(a)-z*sin(a),x*sin(a)+z*cos(a)) for x,z in [(.09,-.066),(.36,-.185),(.586,-.242),(.67,-.082),(.663,.058),(.56,.10),(.16,.078)]]
            shape(pts,0,.071,2)
            shape([pts[j] for j in (0,1,2,3)],-.038,.013,4)
        cyl(0,-.013,0,.174,.141,6,16)
        cyl(0,-.091,0,.124,.047,2,12)
        cyl(0,-.126,0,.057,.036,7,8)
        return case,[(finish('Fan_Rotor',.005),(1,-.366,1.56))]
    return finish('Wall_'+kind),[]
for i,kind in enumerate(['Solid','Window','Door','Fan']):
    obj,parts=wall(kind)
    register('Wall_'+kind,obj,(-5.1+2.735*i,3.9,-.77),parts)
def copy_part(s,source,xyz,yaw=0):
    p=modules[source][1]
    obj=p.copy()
    s.objects.link(obj)
    obj.location=xyz;obj.rotation_euler.z=yaw
    for ch in p.children:
        clone=ch.copy();s.objects.link(clone);clone.parent=obj
    return obj
show=coll(library,'Display • Underlays')
for x in (-2.39,3.1):copy_part(show,'Deck',(x,-.95,0))
bpy.context.window.scene=library; bpy.context.view_layer.update()
for key in ('Post','Span'):
    layer=library.view_layers[0].layer_collection.children[modules[key][0].name]
    layer.exclude=True
# Assembled example uses linked meshes so edits propagate to this scene.
demo=coll(street,'Street • Upper promenade')
for i,name in enumerate(('Solid','Door','Window','Fan')):
    x=-4+i*2
    copy_part(demo,'Wall_'+name,(x,0,1))
    for y in (0,-2):copy_part(demo,'Deck',(x,y,1))
copy_part(demo,'Stair',(-2,-4,0))
for y in (-6,-8):copy_part(demo,'Deck',(-2,y,0))
def edge(x,y,z,length,rot):
    obj=copy_part(demo,'Span',(x,y,z),rot)
    obj.scale.x=(length-.15)/1.85
    obj.location+=Vector((cos(rot),sin(rot),0))*(.075*(1-obj.scale.x))
for x in (-3.88,-1.9,-.1,1.89,3.88):copy_part(demo,'Post',(x,-3.88,1))
for x in (-3.88,-.1,1.89):edge(x,-3.88,1,1.98 if x< -1 else 1.99,0)
for x in (-3.88,3.88):
    edge(x,-3.88,1,2,pi/2)
    copy_part(demo,'Post',(x,-1.88,1))
    edge(x,-1.88,1,1.70,pi/2)
for x in (-1.88,-.12):
    for y in (-9.88,-7.88):
        copy_part(demo,'Post',(x,y,0))
        edge(x,y,0,2 if y< -8 else 1.99,pi/2)
def studio(s,pos,target,scale):
    stage=coll(s,'Studio • Render only')
    def item(data,xyz,target=None):
        o=bpy.data.objects.new(data.name,data)
        stage.objects.link(o);o.location=xyz
        if target:o.rotation_euler=(Vector(target)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        return o
    cd=bpy.data.cameras.new('Studio | orthographic')
    cd.type='ORTHO';cd.ortho_scale=scale
    s.camera=item(cd,pos,target)
    def light(name,typ,xyz,color,power,size,look=None):
        data=bpy.data.lights.new(name,typ)
        data.energy=power;data.color=rgb(color)
        if typ=='AREA':data.shape='DISK';data.size=size
        else:data.shadow_soft_size=size
        return item(data,xyz,look)
    light('Apricot • key','AREA',(-5,-6,8),'ff9375',1350,6,target)
    light('Violet • fill','AREA',(5,-5,4),'985bff',830,5,target)
    light('Dusk • rim','AREA',(-1,4,6),'4c74ff',1800,4,target)
    light('Peach • bounce','AREA',(0,-7,.6),'ff5729',280,4,target)
    if s==library:
        for x in (-1.36,1.39):light('Window','POINT',(x,3.23,.85),'ff590c',46,.65)
    else:
        for x in (-1,1,3):light('Window','POINT',(x,-.74,2.25),'ff5807',65,.46)
        for x in (-1.88,-.12):
            for y in (-10,-8,-6):light('Lamp','POINT',(x,y,.94),'ff5807',9,.21)
    begin()
    box(0,0,-.833,90,90,.1,1)
    floor=finish('Backdrop',0);stage.objects.link(floor)
    ground=bpy.data.materials.new('Studio • Midnight')
    ground.use_nodes=True
    bs=ground.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*linear('3b356a'),1)
    bs.inputs['Roughness'].default_value=.43
    bs.inputs['Emission Color'].default_value=(.021,.012,.06,1)
    bs.inputs['Emission Strength'].default_value=1
    floor.data.materials[0]=ground
    stage.hide_select=True
    # Subtle lantern diffusion, leaving texels intact
    nt=bpy.data.node_groups.new('LE • Amber halation','CompositorNodeTree')
    s.compositing_node_group=nt
    nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    rl=nt.nodes.new('CompositorNodeRLayers');rl.scene=s
    glow=nt.nodes.new('CompositorNodeGlare');glow.inputs['Type'].default_value='Fog Glow'
    glow.inputs['Threshold'].default_value=1.45
    glow.inputs['Size'].default_value=.36
    glow.inputs['Strength'].default_value=.92
    dest=nt.nodes.new('NodeGroupOutput')
    rl.location.x=-320;dest.location.x=300
    nt.links.new(rl.outputs['Image'],glow.inputs[0]);nt.links.new(glow.outputs[0],dest.inputs[0])
    s.render.filepath='//preview/'+('Modules' if s==library else 'Street')+'.png'
studio(library,(3,-25,11.8),(0,.44,-.15),12.2)
studio(street,(8,-19,10),(0,-3.55,1.45),14.7)
def stats():
    return {k:sum(len(poly.vertices)-2 for o in c.objects for poly in o.data.polygons) for k,(c,_) in modules.items()}
def write(path):
    bpy.data.libraries.write(str(path),{library,street},fake_user=True,compress=True)

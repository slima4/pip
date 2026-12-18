"""Generate the merchant in an isolated Blender background session. Units below are cm."""
from pathlib import Path
import math, sys, random, bpy, bmesh
from math import sin, cos, pi, tau, radians
from mathutils import Vector as V, Matrix, Euler
import numpy as np

assert bpy.app.background and not bpy.data.filepath, "Run with --background --factory-startup"
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.name='Lantern Exchange | The Memory Merchant'
S.unit_settings.system='METRIC'
S.render.fps=30
S.frame_start=1
S.frame_end=121
out=Path(__file__).resolve().parents[1]
preview=out/'preview'
preview.mkdir(exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
def collection(name):
    c=bpy.data.collections.new(name); S.collection.children.link(c); return c
actor=collection('01 | Memory Merchant')
studio=collection('02 | Lantern light')
def obj(name,data,where=actor):
    o=bpy.data.objects.new(name,data);where.objects.link(o);return o
def rgb(h):return [int(h[i:i+2],16)/255 for i in [0,2,4]]
# Woven violet, plum shadows, saffron braid, brass, leather, glass, light.
colors=['251538','371952','472368','592981','693698','8148ac','311448','1a102a',
        '723314','cf6b1a','ffb62e','ffca56','6e331c','391725','191124','0c0815',
        'ff9917','ff5803','ffcf48','883717','b75b21','452035','242038','995a28',
        '49216e','4f2479','542882','2b1545','391951','692c86','703995','3c1f60']
im=bpy.data.images.new('Merchant | Woven atlas',width=512,height=256,alpha=False)
pix=np.ones((256,512,4),dtype=np.float32)
rng=np.random.default_rng(77)
for i,h in enumerate(colors):
    u,v=i%8*64,i//8*64
    sw=pix[v:v+64,u:u+64,:3]
    mult=np.ones((64,64))
    for scale,k in [(8,.032),(4,.046),(2,.024),(1,.011)]:
        mult+=rng.integers(-1,2,(64//scale,64//scale)).repeat(scale,0).repeat(scale,1)*k
    sw[:]=np.array(rgb(h))*mult[:,:,None]
    for j in range(25):
        a,b=rng.integers(0,60,2)
        sw[a:a+2,b:b+2]*=rng.choice([.83,.91,1.08])
np.clip(pix,0,1,out=pix);im.pixels.foreach_set(pix.ravel());im.update();im.pack()
materials=[]
for name,rough,metal,em in [('Mantle',.89,0,0),('Brass',.37,.37,0),('Leather',.61,.12,0),('Visor',.32,.29,0),('Eyes',.3,0,4.3),('Memory',.3,0,2.05),('Braid',.61,.12,0)]:
    mat=bpy.data.materials.new('Merchant_'+name);mat.use_nodes=True
    nd=mat.node_tree;bs=nd.nodes.get('Principled BSDF')
    tex=nd.nodes.new('ShaderNodeTexImage');tex.image=im;tex.interpolation='Closest';tex.location=(-385,150)
    nd.links.new(tex.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if em:
        nd.links.new(tex.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=em
    materials.append(mat)
def material(k):
    if k==16:return 4
    if k in (17,18):return 5
    if k in (8,9,10,11,23):return 1
    if k in (12,13,14,19,21,22):return 2
    if k==15:return 3
    if k==20:return 6
    return 0
bones={}
def bind(key,parent,p,length=9):
    global active
    active=key;bones[key]=(parent,p,length)
def reset_mesh():
    global vertices,polys,inks,groups
    vertices=[];polys=[];inks=[];groups=[]
reset_mesh()
origin=V((0,0,0));basis=Matrix.Identity(3)
def transform(p):return origin+basis@V(p)
def shell(pts,faces,k):
    n=len(vertices)
    vertices.extend([transform(p)*.01 for p in pts])
    groups.extend([active]*len(pts))
    polys.extend([tuple(i+n for i in f) for f in faces])
    inks.extend(k if isinstance(k,list) else [k]*len(faces))
def loft(loops,k,ends=None):
    n=len(loops[0]);f=[tuple(range(n-1,-1,-1))];inks=[ends if ends!=None else k if type(k)==int else k[0][0]]
    for j,row in enumerate(loops[:-1]):
        for i in range(n):
            l=(i+1)%n;f.append((i+j*n,l+j*n,l+(j+1)*n,i+(j+1)*n))
            inks.append(k if type(k)==int else k[j][i])
    f.append(tuple(range((len(loops)-1)*n,len(loops)*n)));inks.append(inks[0])
    shell(sum(loops,[]),f,inks)
def box(x,y,z,w,d,h,k,b=0,rot=(0,0,0)):
    m=Euler(tuple(map(radians,rot))).to_matrix()
    X,Y,Z=w/2,d/2,h/2
    b=min(b,X*.85,Y*.85,Z*.85)
    if b>=.48:
        # Eight clipped corners on every plate with a narrow edge to catch a highlight.
        steps=[(-Z,b*.45),(-Z+b*.45,0),(Z-b*.45,0),(Z,b*.45)]
    else:steps=[(-Z,0),(Z,0)]
    rows=[]
    for a,t in steps:
        u=X-t;v=Y-t
        shape=[(-u+b,-v),(u-b,-v),(u,-v+b),(u,v-b),(u-b,v),(-u+b,v),(-u,v-b),(-u,-v+b)] if b>=.48 else [(-u,-v),(u,-v),(u,v),(-u,v)]
        rows.append([V((x,y,z))+m@V((i,j,a)) for i,j in shape])
    loft(rows,k)
def disc(x,y,z,r,d,k,axis='x',N=16):
    rows=[]
    for h in [-d/2,d/2]:
        pts=[]
        for i in range(N):
            a=(i+.5)*tau/N
            p,q=r*cos(a),r*sin(a)
            pts.append((x+h,y+p,z+q) if axis=='x' else (x+p,y+h,z+q))
        rows.append(pts)
    loft(rows,k)
def square(x,y,z,w,h,th,depth,k):
    for s in (-1,1):
        box(x+s*(w-th)/2,y,z,th,depth,h,k,.3)
        box(x,y,z+s*(h-th)/2,w-2*th,depth,th,k,.25)
def clasp(x,y,z,w):
    box(x,y+.9,z,w+1,3,w+1,8,1)
    box(x,y-.8,z,w-1,2,w-1,15,.6)
    square(x,y-1.6,z,w,w,w*.17,2.2,10)
    box(x,y-2.78,z+w*.41,w*.74,.32,.54,11)
    box(x,y-2,z,w*.26,.83,w*.26,19)
bind('Base',None,(0,0,0))
for s in [-1,1]:
    x=s*24
    box(x,-14,3.8,30,51,7.6,14,3)
    box(x,-15,9.5,29,50,8.6,12,3)
    box(x,-18,14,28,44,10,23,3)
    box(x,-16,19,25,40,3.8,9,1.8)
    box(x,0,23,21,26,18,8,2)
    box(x,-40.2,11,18,1,1,9)
# Angular fluted panels. Front is -Y. Each row describes height, radii, centre,
# amplitude of vertical folds and drop of the sides.
def drape(rows,tones,n=48,panels=False):
    rings=[];cols=[]
    for j,(z,w,d,y,flute,drop) in enumerate(rows):
        pts=[];color=[]
        for i in range(n):
            a=tau*i/n; u=min(i,n-i)
            f=(.86*cos(12*a)+.24*sin(8*a))*flute
            elev=z-drop*abs(sin(a))**1.15
            if panels:
                elev+=max(0,1-z/45)*8
                f+=max(0,1-z/100)*1.25*cos(12*a)
                w0=w+14*max(0,1-z/150)**.9
            else:w0=w
            pts.append(((w0+f)*sin(a),y-(d+f)*cos(a),elev))
            if j<len(tones):
                k=tones[j]
                if panels:
                    edge=[4,4,3,3,2,2,1,1,1][j]
                    l=min(i,n-i-1)
                    if l<edge:k=1 if l%2 else 27
                    elif l==edge:k=2 if k!=10 else 10
                    elif l==edge+1:k=4 if k!=10 else 10
                    elif k!=10:k=[k,k,24,2][i%4]
                color.append(k)
        rings.append(pts);cols.append(color)
    loft(rings,cols,7)
drape([(10,54,34,0,3,-2),(14,54,34,0,3,-2),(19,54,34,0,3,-2),
       (35,50,33,1,3,-2),(50,47,32,1,3,-2),(67,43,30,1,2,-1),
       (86,40,29,1,2,0),(104,38,28,0,2,0),(119,38,26,-1,1,0),(138,33,23,-3,1,0)],
       [8,10,3,3,3,3,3,3,2],panels=True)
# Long central stole and braided stepped edges on the lapels.
loft([[(-w,y,z),(w,y,z),(w,y+7,z),(-w,y+7,z)] for z,w,y in
      [(16,7,-40),(22,7,-40),(59,6,-36),(99,5,-33),(121,5,-33)]],
     [[k]*4 for k in (3,25,3,25)],2)
for s in (-1,1):
    for i in range(13):
        t=i/12
        z=22+i*7.7;x=7+round((1-t)**1.4*7)*4.2
        y=-math.sqrt(1-(x/(68-27*t))**2)*(34-7*t)-5
        box(s*x,y,z,6,6,8.0,10)
        if i%2==0:box(s*(x+1),y-3.1,z+2,2,.4,1.75,11)
# Shoulders and two separate mantle layers.
bind('Mantle','Base',(0,0,105))
box(0,0,130,65,41,46,1,5)
drape([(145,64,43,0,1,46),(150,64,43,0,1,46),(153,63,42,0,1,45),
       (154,58,40,-2,1,29),(160,49,35,-4,1,17),(168,35,29,-5,1,5)],
       [8,10,2,3,2])
drape([(146,65,44,-1,1,41),(150,65,44,-1,1,41),(154,63,43,-2,1,40),
       (156,60,40,-3,1,32),(160,57,38,-3,1,27),(163,52,36,-4,1,20),(168,43,34,-6,1,11),(171,33,28,-6,0,7)],
       [10,1,3,3,25,4,3])
for s in [-1,1]:
    for j in range(7):
        a=(j+.9)*.157
        x=65*sin(a);y=-2-44*cos(a);z=149-41*sin(a)**1.15
        box(s*x,y,z,6.1,4,5.4,10,.4,(0,0,s*math.degrees(a)))
        box(s*x,y-1.9,z,2.75,.54,2.45,8)
# Bunched hood folds at the neck.
for j,(z,w,d,y) in enumerate([(150,47,37,-9),(156,44,37,-11),(161,42,36,-10)]):
    drape([(z,w-3,d-3,y,1,3),(z+3,w,d,y,1,3),(z+7,w,d,y,1,3),(z+12,w-4,d-4,y,1,3)],[1,4 if j==1 else 3,25],32)
box(0,-45,146,34,5,5,12,1)
for s in [-1,1]:clasp(7*s,-47,146,10)
box(0,-34,121,40,5,6,12,1)
clasp(0,-37,121,14)
for s in [-1,1]:box(s*15,-37,121,2,2,7,10)
# Back rack with its two straps and four stored memories
for s in [-1,1]:
    box(s*16,40,129,6,6,33,12,1)
    square(s*16,45,138,10,10,1.6,3,10)
box(0,42,114,49,13,43,13,2)
box(0,49,114,45,3,40,12,1)
square(0,51,114,42,38,3,3,9)
for a in [-1,1]:
    for b in [-1,1]:
        box(a*9.5,52,114+b*8.6,16.3,4,15.4,19,1)
        square(a*9.5,54.4,114+b*8.6,11,11,1.5,1,17)
        box(a*9.5,54.5,114+b*8.6,3.25,1.1,3.25,16)
        box(a*22,49,114+b*19,6,6,6,10,1)
        disc(a*22,52,114+b*19,1,1,8,'y',8)
# Stepped hood, pitched towards the hand. Rings follow the opening of the visor.
bind('Hood','Mantle',(0,-12,159),26)
origin=V((0,-26,182))
basis=Euler((radians(16),0,radians(-12))).to_matrix()
def hoodprofile(w,h,dy,z):
    pts=[]
    for a,b in [(-.68,-1),(.68,-1),(.68,-.91),(.86,-.91),(.86,-.74),(1,-.74),
                (1,.56),(.91,.56),(.91,.76),(.75,.76),(.75,.90),(.55,.90),(.55,1),
                (-.55,1),(-.55,.90),(-.75,.90),(-.75,.76),(-.91,.76),(-.91,.56),
                (-1,.56),(-1,-.74),(-.86,-.74),(-.86,-.91),(-.68,-.91)]:
        pts.append((w*a,dy,h*b+z))
    return pts
hd=[(20,19,37,0),(26,24,32,1),(29,27,25,2),(31,29,14,2),(32,30,-5,2),
    (31,29,-17,2),(30,28,-24,2),(28,26,-30,2),(26,24,-33,1),(24,21,-33,0),(23,19,-29,0),(23,18,-22,0)]
loft([hoodprofile(*row) for row in hd],[[c]*24 for c in [1,2,3,4,25,4,3,4,10,9,7]],7)
box(0,-24,0,45,11,35,14,4)
box(0,-30,.2,42,3.8,31,15,1.8)
box(0,-32,-11,11,.74,1.65,7)
for s in [-1,1]:
    box(s*19,-32,-10,2.2,1.2,3.8,8)
    for x,r,d,k in [(30,13,5,7),(33,11.6,4,8),(35,10,3,10),(37,7.3,1.75,9),(38,5.1,1.5,23)]:
        disc(s*x,-11,0,r,d,k)
    for a in range(4):
        disc(s*37,-11+8.64*sin(a*pi/2),8.64*cos(a*pi/2),.63,1,11,'x',8)
    bind('Eye'+('R' if s==-1 else 'L'),'Hood',transform((s*9,-32,1.5)),5)
    box(s*9,-32.2,1.5,6.8,1.8,14,16,.55)
    active='Hood'
origin=V((0,0,0));basis=Matrix.Identity(3)
# Offering sleeve runs from the shoulder to the flared cuff, with a dark lining.
bind('Sleeve','Mantle',(-34,-15,137),13)
def sleeve(rows,colors):
    pts=[]
    for x,y,z,r,h in rows:
        pts.append([(x+r*cos(a*tau/20),y,z+h*sin(a*tau/20)) for a in range(20)])
    loft(pts,[[c]*20 for c in colors],7)
sleeve([(-34,-12,134,19,17),(-42,-33,128,20,20),(-43,-45,123,22,22),
        (-43,-52,121,22,22),(-43,-54,121,19,19),(-42,-65,119,22,21),(-41,-71,119,23,22),
        (-41,-73,119,21,21),(-39,-80,120,23,23),(-38,-86,120,24,23),(-37,-93,120,25,23),
        (-37,-98,120,25,23),(-37,-98,120,20,19),(-37,-89,120,19,18)],
       [2,3,4,1,3,4,2,3,4,3,10,9,7])
disc(-37,-96,115,11,12,22,'y')
disc(-37,-101,115,9,4,10,'y')
disc(-37,-104,115,8,4,8,'y')
bind('Palm','Sleeve',(-37,-105,115))
box(-35,-115,113,22,23,8,8,2)
box(-35,-115,116,21,21,4,23,1)
box(-35,-115,118,14,12,1.5,9)
for i in range(4):
    x=-44+i*6;length=[10,13,14,11][i]
    bind('Digit'+str(i+1),'Palm',(x,-124,114),4)
    disc(x,-125,114,3.4,5.65,14,'x',10)
    box(x,-126-length*.5,114.6,5.45,length,5.8,9,.8,(-8,0,0))
    y=-126-length
    disc(x,y,116,2.7,5.7,8,'x',10)
    box(x,y-3.1,118.5,5.25,8.5,5.2,10,.75,(-34,0,0))
bind('Thumb','Palm',(-25,-112,114),5)
box(-22,-114,117,7,15,7,9,1,(-25,0,28))
box(-19,-121,121,6.6,10,6,10,.85,(-15,0,-12))
bind('Socket','Palm',(-34,-132.5,145),6)
# The second sleeve hangs beneath the mantle.
bind('RestArm','Mantle',(32,0,115))
for z,w,k in [(104,32,2),(92,33,3),(81,35,25),(74,37,3),(68,36,10)]:
    box(32,1,z,w-13,w-13,12 if z!=68 else 4,k,3)
box(32,2,63,21,18,12,8,2)
for i in range(4):box(24.5+i*5,0,56,4.55,11,11,9,1)
# Build a skinned character. The optional preview cube is a separate mesh.
def finish(name,skin=True):
    mesh=bpy.data.meshes.new(name+' | geometry');mesh.from_pydata(vertices,[],polys);mesh.update()
    body=obj(name,mesh)
    if skin:
        for key in bones:
            ids=[j for j,k in enumerate(groups) if k==key]
            vg=body.vertex_groups.new(name=key)
            if ids:vg.add(ids,1,'REPLACE')
    for f,k in zip(mesh.polygons,inks):f.material_index=k
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh);bm.free();mesh.update()
    for m in materials:mesh.materials.append(m)
    uv=mesh.uv_layers.new(name='Woven atlas')
    for p in mesh.polygons:
        k=p.material_index;p.material_index=material(k)
        skip=max(range(3),key=lambda j:abs(p.normal[j]))
        for j,a in enumerate(l for l in range(3) if l!=skip):
            vals=[mesh.vertices[v].co[a] for v in p.vertices]
            offset=64*(k//8 if j else k%8)+2
            for idx,t in zip(p.loop_indices,vals):
                uv.data[idx].uv[j]=(offset+(t+1.6)*15)/(256 if j else 512)
    print(name,len(mesh.vertices),'verts',sum(len(p.vertices)-2 for p in mesh.polygons),'triangles')
    return body
body=finish('Merchant')
reset_mesh()
# The nested square appears on each exposed side.
box(0,0,0,31,31,31,17,.8)
for i in range(4):
    basis=Matrix.Rotation(i*pi/2,3,'Z')
    square(0,-15.58,0,30.5,30.5,1.25,.5,18)
    square(0,-15.65,0,17,17,2.3,.5,18)
    box(0,-15.7,0,4,.5,4,18)
basis=Matrix.Rotation(-pi/2,3,'X')
square(0,-15.64,0,29,29,1.4,.4,18)
square(0,-15.64,0,15,15,2,.4,18)
cube=finish('OfferedMemory',False)
arm=bpy.data.armatures.new('Merchant | joints')
rig=obj('Merchant_Rig',arm);arm.display_type='STICK'
body.parent=rig
mod=body.modifiers.new('Merchant | pose','ARMATURE');mod.object=rig
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,pos,length) in bones.items():
    b=arm.edit_bones.new(name);b.head=V(pos)*.01;b.tail=b.head+V((0,0,length*.01))
    if parent:b.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
pose=rig.pose.bones
cube.parent=rig;cube.parent_type='BONE';cube.parent_bone='Socket'
cube.location=(0,-.06,0);cube.rotation_euler=(-pi/2,.27,0)
def turn(name,x=0,y=0,z=0):
    b=pose[name]; q=b.bone.matrix_local.to_quaternion()
    b.rotation_quaternion=q.inverted() @ Euler(tuple(radians(a) for a in (x,y,z))).to_quaternion() @ q
anim=rig.animation_data_create()
for name,frames in [('Idle',120),('Offer',60),('Acknowledge',42)]:
    act=bpy.data.actions.new(name);anim.action=act;act.use_fake_user=True
    for i in range(frames+1):
        t=i/frames;a=t*tau;wave=sin(t*pi)**2
        nod=wave if name=='Acknowledge' else 0
        offer=wave if name=='Offer' else 0
        idle=sin(a) if name=='Idle' else 0
        blink=max(0,1-abs(t-(.68 if name=='Idle' else .43))*(25 if name=='Idle' else 8)) if name!='Offer' else 0
        turn('Hood',1.45*idle+11*nod-6*offer,2*offer,3*idle-4*nod)
        turn('Sleeve',-.46*idle-4.4*offer)
        turn('Palm',.46*idle+4.4*offer)
        turn('Socket',0,0,idle*7+offer*15)
        pose['Socket'].location.y=.023*idle+.016*offer
        for j in range(4):turn('Digit'+str(j+1),-7*offer+1.6*idle)
        turn('Thumb',-6*offer)
        for key in ['EyeL','EyeR']:pose[key].scale.y=1-.94*blink
        for key in ['EyeL','EyeR','Hood','Sleeve','Palm','Socket','Thumb']+['Digit'+str(j+1) for j in range(4)]:
            b=pose[key];b.keyframe_insert('scale' if key.startswith('Eye') else 'rotation_quaternion',frame=1+i,group=key)
        pose['Socket'].keyframe_insert('location',frame=1+i,group='Socket')
    tr=anim.nla_tracks.new();tr.name=name;tr.strips.new(name,1,act);tr.mute=True;anim.action=None
anim.action=bpy.data.actions['Idle'];S.frame_set(1)
bpy.context.view_layer.update()
print('Memory location',cube.matrix_world.translation[:])
def aim(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
cam=obj('Portrait',bpy.data.cameras.new('Portrait'),studio);S.camera=cam
cam.data.type='ORTHO'
def camera(pos,target,scale):
    cam.location=pos;aim(cam,target);cam.data.ortho_scale=scale
camera((4.8,-6.5,2.52),(-.13,-.34,1.08),2.71)
def lum(name,pos,c,power,size,kind='AREA'):
    light=bpy.data.lights.new(name,kind);o=obj(name,light,studio)
    o.location=pos;aim(o,(0,-.2,1.1));light.energy=power;light.color=c
    if kind=='AREA':light.size=size
    else:light.shadow_soft_size=size
    return o
lum('Paper | key',(-2,-4,4.2),(1,.57,.37),248,3)
lum('Blue hour | fill',(3,-1.7,3.8),(.61,.55,1),225,3)
lum('Tower | rim',(-.4,2,3.7),(.25,.33,1),690,1.55)
lum('Stall | kicker',(2,1,1.8),(1,.24,.055),75,1.3)
bulb=lum('Memory | spill',(0,0,0),(1,.28,.025),11,.19,'POINT')
bulb.parent=cube
# A light just outside the display glass throws the amber bounce onto the visor.
bulb.location=(0,.245,0)
lum('Braid | bounce',(-.4,-3,.58),(1,.42,.16),63,1.75)
S.world=bpy.data.worlds.new('Periwinkle dusk');S.world.color=(.23,.16,.37)
S.view_settings.view_transform='Standard';S.view_settings.exposure=-.47
S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=True
S.render.resolution_x=1200;S.render.resolution_y=1200;S.render.resolution_percentage=100
S.render.filepath='//preview/Merchant.png'
nt=bpy.data.node_groups.new('Lantern bloom','CompositorNodeTree');S.compositing_node_group=nt
nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=nt.nodes.new('CompositorNodeRLayers');rl.scene=S;rl.location.x=-320
glow=nt.nodes.new('CompositorNodeGlare');glow.inputs['Type'].default_value='Fog Glow'
glow.inputs['Threshold'].default_value=1.5;glow.inputs['Size'].default_value=.45
glow.inputs['Strength'].default_value=1.2
dest=nt.nodes.new('NodeGroupOutput');dest.location.x=340
nt.links.new(rl.outputs[0],glow.inputs[0]);nt.links.new(glow.outputs[0],dest.inputs[0])
floor=bpy.data.meshes.new('Studio | ground')
floor.from_pydata([(-80,-80,-.001),(80,-80,-.001),(80,80,-.001),(-80,80,-.001)],[],[(0,1,2,3)])
obj('Backdrop',floor,studio)
back=bpy.data.materials.new('Studio | Indigo');back.use_nodes=True
bs=back.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.032,.026,.13,1)
bs.inputs['Roughness'].default_value= .28
bs.inputs['Emission Color'].default_value=(.046,.032,.17,1)
bs.inputs['Emission Strength'].default_value=1
floor.materials.append(back);studio.hide_select=True
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.overlay.show_overlays=False
        sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=5
        sp.shading.type='MATERIAL';sp.shading.use_scene_lights=True;sp.shading.use_scene_world=True
for o in actor.objects:o.select_set(True)
if '--draft' not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Merchant.blend'),compress=True,relative_remap=False)
    ok=bpy.ops.export_scene.gltf(filepath=str(out/'Merchant.glb'),export_format='GLB',use_selection=True,use_active_scene=True,export_yup=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_anim_slide_to_zero=True,export_frame_range=False,export_skins=True,export_image_format='AUTO')
    assert 'FINISHED' in ok
else:
    S.cycles.samples=4;S.render.resolution_percentage=60
for name in ['Merchant','Pack','Counter']:
    if name=='Pack':camera((-3.25,6,2.23),(0,0,1.08),2.63)
    if name=='Counter':camera((1.43,-6,2.57),(-.09,-.45,1.55),2.02);S.render.resolution_y=860
    S.render.filepath=str(preview/(name+'.png'))
    bpy.ops.render.render(write_still=True)

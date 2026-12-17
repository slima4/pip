"""Build Pip in a private Blender scene. Coordinates follow the artist's 506 px turnaround."""
import bpy, bmesh, math, random
import numpy as np
from math import sin,cos,pi,tau,radians,sqrt,acos,atan2
from mathutils import Vector, Matrix, Euler
from pathlib import Path
out=Path(__file__).resolve().parents[2]/'tmp/pip'
out.mkdir(parents=True,exist_ok=True)
U=1.2/506
scene=bpy.data.scenes.new('Pip | Character')
scene.unit_settings.system='METRIC'
scene.render.fps=30
scene.frame_start=1
scene.frame_end=61
def collection(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
actor=collection('01 • Pip')
studio=collection('02 • Studio')
def obj(name,data,where):
    o=bpy.data.objects.new(name,data);where.objects.link(o);return o
def rgb(h):return [int(h[i:i+2],16)/255 for i in [0,2,4]]
# Atlas swatches: shell, ivory trim, ceramic shadow, exposed alloy,
# mechanism, ink, rubber, brass, visor, signal textiles and lights.
pal=['f1dfbf','fff1d2','c8ac83','766051','39343a','211c27','50484b','a56a37',
     '141421','df2016','a31313','ff3c20','64191a','ff8003','ff8e01','ff8c03']
atlas=bpy.data.images.new('Pip • Enamel 256',width=256,height=256,alpha=False)
pix=np.ones((256,256,4),dtype=np.float32)
rng=np.random.default_rng(42)
for i,col in enumerate(pal):
    x,y=i%4*64,i//4*64
    sw=pix[y:y+64,x:x+64,:3]
    mult=np.ones((64,64))
    for scale,k in [(4,.018),(2,.022),(1,.011)]:
        mult+=rng.integers(-1,2,(64//scale,64//scale)).repeat(scale,0).repeat(scale,1)*k
    sw[:]=np.array(rgb(col))*mult[:,:,None]
    if i<8 or 9<=i<12:
        for j in range(29):
            a,b=rng.integers(0,62,2)
            sw[a,b:b+2]*=rng.choice([.83,.91,1.08])
np.clip(pix,0,1,out=pix)
atlas.pixels.foreach_set(pix.ravel());atlas.update();atlas.pack()
materials=[]
for name,rough,metal,em in [('Shell',.46,.11,0),('Visor',.29,.34,0),('Scarf',.84,0,0),('Eyes',.36,0,3.45),('Signal',.38,0,3.8)]:
    mat=bpy.data.materials.new('Pip_'+name);mat.use_nodes=True
    nd=mat.node_tree;bs=nd.nodes.get('Principled BSDF')
    tex=nd.nodes.new('ShaderNodeTexImage');tex.image=atlas;tex.interpolation='Closest';tex.location=(-385,150)
    nd.links.new(tex.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if em:
        nd.links.new(tex.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=em
    materials.append(mat)
bones={};verts=[];faces=[];codes=[];weights=[]
def bone(name,parent,p,length=24):
    global active
    active=name;bones[name]=(parent,p,length)
def shell(points,polys,k,bind=None):
    idx=len(verts)
    verts.extend([tuple(U*x for x in p) for p in points])
    faces.extend([tuple(idx+j for j in pp) for pp in polys])
    codes.extend([k]*len(polys))
    weights.extend(bind if bind else [{active:1} for p in points])
def cube(x,y,z,w,d,h,k,angle=0):
    m=Matrix.Rotation(radians(angle),3,'Y')
    shell([Vector((x,y,z))+m@Vector((a*w/2,b*d/2,c*h/2)) for c in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
def plate(path,y,d,k):
    n=len(path)
    shell([(x,Y,z) for Y in (y-d/2,y+d/2) for x,z in path],[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],k)
def stepped(x,y,z,w,d,h,s,k):
    a=x-w/2;b=x+w/2;c=z-h/2;e=z+h/2
    plate([(a+s,c),(b-s,c),(b-s,c+s),(b,c+s),(b,e-s),(b-s,e-s),(b-s,e),(a+s,e),(a+s,e-s),(a,e-s),(a,c+s),(a+s,c+s)],y,d,k)
def rod(a,b,w,d,k):
    x,y,z=a;X,Y,Z=b
    cube((x+X)/2,(y+Y)/2,(z+Z)/2,w,d,math.hypot(X-x,Z-z)+2,k,math.degrees(atan2(X-x,Z-z)))
bone('Root',None,(0,0,0),50)
bone('Pelvis','Root',(0,0,165))
cube(0,0,172,99,66,34,4)
cube(0,1,158,51,60,21,3)
cube(0,29,161,29,9,17,2)
for s in (-1,1):cube(s*50,0,171,13,57,20,6)
bone('Chest','Pelvis',(0,0,186),56)
cube(0,0,218,101,70,73,4)
cube(0,36,221,42,10,63,0)
cube(0,41,230,41,3,5,2)
for s in (-1,1):
    cube(s*39,33,218,23,11,60,6)
    cube(s*48,0,214,11,61,51,3)
cube(0,0,267,88,67,61,5)
bone('Pack','Chest',(0,-40,215))
cube(0,-46,215,105,24,97,5)
stepped(0,-61,216,103,23,97,7,4)
cube(0,-75,216,90,8,83,3)
cube(0,-80,216,84,5,77,5)
cube(0,-83,216,74,3,68,4)
for s in (-1,1):
    for t in (-1,1):
        cube(s*34,-86,216+t*31,6,4,6,7)
        cube(s*34,-88,216+t*31,3,2,3,3)
for width,stroke in [(44,5),(16,3)]:
    for s in (-1,1):
        cube(0,-87,216+s*(width-stroke)/2,width,4,stroke,15)
        cube(s*(width-stroke)/2,-87,216,stroke,4,width-2*stroke,15)
# The rear plate, raised earpieces, stepped brow and inset visor share one rigid pivot.
bone('Head','Chest',(0,0,290),110)
stepped(0,0,372,199,138,150,15,0)
cube(0,-1,443,129,117,18,1)
cube(0,-1,301,155,121,15,2)
for s in (-1,1):
    cube(s*98,0,366,14,126,107,2)
    cube(s*108,0,361,22,76,71,0)
    cube(s*119,0,361,5,66,63,2)
    cube(s*121,0,361,4,63,58,0)
    cube(s*84,66,369,19,17,113,0)
    cube(s*87,-65,370,15,15,99,2)
stepped(0,-70,374,143,10,95,16,2)
stepped(0,-76,376,138,8,91,16,0)
cube(0,-70,427,119,6,13,1)
cube(0,70,393,161,9,40,0)
cube(0,76,390,131,12,23,1)
stepped(0,75,345,148,15,86,12,3)
stepped(0,83,345,140,6,77,11,8)
cube(0,72,301,132,9,10,0)
for s in (-1,1):
    bone('Eye'+('.L' if s<0 else '.R'),'Head',(s*32,87,344),12)
    cube(s*32,87,344,18,5,22,14)
bone('Aerial','Head',(-101,12,409),42)
for x,z,w,h in [(-102,413,17,23),(-106,438,13,30),(-114,454,16,14),(-124,464,14,23),(-129,477,14,15)]:
    cube(x,12,z,w,15,h,4)
cube(-129,12,489,40,33,34,13)
cube(-129,12,504,39,33,4,14)
# Thick scarf cowl, offset square folds and a knot over the left shoulder
bone('Collar','Chest',(0,0,268))
cube(0,0,271,140,101,29,10)
cube(-6,1,259,156,98,21,9)
cube(-5,0,281,118,92,16,9)
cube(0,-49,268,114,11,17,9)
cube(-26,-55,274,56,7,10,11)
for x,z,w in [(-61,266,38),(-34,257,31),(-4,251,39),(28,254,32),(53,263,29)]:
    cube(x,51,z,w+5,17+(x%3),19,9)
cube(-69,-31,266,37,59,28,10)
cube(-74,-44,272,31,42,20,9)
for i,s in enumerate((-1,1)):
    suf='.L' if s<0 else '.R'
    bone('Arm'+suf,'Chest',(s*58,0,245),26)
    cube(s*61,0,240,31,39,29,4,-s*20)
    cube(s*65,0,235,26,44,19,2,-s*22)
    rod((s*65,0,228),(s*76,0,202),19,23,5)
    cube(s*71,0,217,27,29,15,6,-s*20)
    bone('Forearm'+suf,'Arm'+suf,(s*76,0,206),22)
    cube(s*79,0,201,30,34,20,4,-s*18)
    cube(s*88,0,175,50,48,38,0,-s*18)
    cube(s*89,0,173,39,51,35,1,-s*18)
    bone('Hand'+suf,'Forearm'+suf,(s*95,0,153),20)
    cube(s*97,1,146,34,28,21,5,-s*10)
    cube(s*85,10,140,11,16,18,4)
    for select in (-1,1):
        cube(s*101,select*8,134,21,13,24,4)
        cube(s*96,select*8,125,18,13,10,6)
    bone('Thigh'+suf,'Pelvis',(s*31,0,168),27)
    rod((s*31,0,170),(s*39,0,132),29,36,4)
    cube(s*36,0,152,34,37,14,5,-s*10)
    bone('Shin'+suf,'Thigh'+suf,(s*39,0,131),25)
    cube(s*39,0,132,40,40,17,6,-s*12)
    rod((s*39,0,126),(s*48,0,78),24,28,4)
    cube(s*44,0,98,44,44,20,6,-s*8)
    bone('Foot'+suf,'Shin'+suf,(s*48,0,81),26)
    cube(s*55,9,11,89,99,22,5)
    cube(s*55,49,12,84,23,19,3)
    cube(s*55,-36,12,84,19,19,4)
    for t in (-1,1):cube(s*55+t*31,-44,9,5,5,13,5)
    cube(s*55,9,36,83,94,32,0)
    cube(s*55,42,43,78,37,23,1)
    cube(s*52,0,58,75,74,25,2)
    cube(s*50,0,75,71,69,34,0,-s*5)
    cube(s*50,35,78,37,6,29,1,-s*5)
# Two scarf ribbons. Adjacent steps share the same interpolated motion at the seam.
def ribbon(prefix,profile):
    links=[];parent='Collar'
    for i in range(0,len(profile)-1,3):
        name=prefix+str(len(links)+1);x,y,z,h=profile[i]
        bone(name,parent,(-x,y,z),19);parent=name;links.append(name)
    def w(i):
        j=min(i//3,len(links)-1);t=(i%3)/3
        if t==0 or j+1==len(links):return {links[j]:1}
        return {links[j]:1-t,links[j+1]:t}
    for i,((x,y,z,h),(X,Y,_,_)) in enumerate(zip(profile,profile[1:])):
        for j,(a,b,k) in enumerate([(-h/2,-h/2+6,10),(-h/2+6,h/2,9)]):
            pts=[(-u,v+dy,z+dz) for u,v in [(x,y),(X,Y)] for dy,dz in [(-6,a),(6,a),(6,b),(-6,b)]]
            quads=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
            shell(pts,quads,k,[w(i)]*4+[w(i+1)]*4)
ribbon('SilkA',[(67,-55,263,23),(87,-64,255,28),(107,-72,246,31),(128,-77,234,37),(150,-81,228,39),(171,-84,229,37),(191,-82,235,38),(210,-80,243,40),(231,-78,252,42),(254,-75,251,43),(276,-73,244,40),(297,-76,232,35),(317,-83,213,30),(335,-91,202,26)])
ribbon('SilkB',[(65,-48,255,23),(85,-48,239,29),(106,-45,223,31),(126,-44,211,32),(143,-44,199,31),(162,-49,189,34),(181,-56,186,35),(201,-63,180,35),(221,-68,173,35),(239,-70,160,40),(259,-72,145,35),(275,-72,128,32),(289,-73,109,25),(303,-74,96,23)])
# Construct one weighted mesh. A short chamfer catches light on larger hard panels.
mesh=bpy.data.meshes.new('Pip • Skin')
mesh.from_pydata(verts,[],faces);mesh.update()
body=obj('Pip_Body',mesh,actor)
for key in bones:body.vertex_groups.new(name=key)
for i,d in enumerate(weights):
    for key,value in d.items():body.vertex_groups[key].add([i],value,'REPLACE')
bm=bmesh.new();bm.from_mesh(mesh)
for f,k in zip(bm.faces,codes):f.material_index=k
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
edges=[e for e in bm.edges if e.calc_length()>9*U and all(f.material_index not in [9,10,11,12] and len(f.verts)==4 for f in e.link_faces) and all(t.calc_length()>5*U for v in e.verts for t in v.link_edges) and e.calc_face_angle(0)>1.3]
bmesh.ops.bevel(bm,geom=edges,offset=1.35*U,segments=1,affect='EDGES',clamp_overlap=True)
# Each connected part is monochrome. Bevel caps inherit the nearest original swatch.
for face in bm.faces:
    if face.material_index==0:
        neighbors=[other.material_index for v in face.verts for other in v.link_faces if other.material_index]
        if neighbors:face.material_index=neighbors[0]
bm.to_mesh(mesh);bm.free();mesh.update()
for m in materials:mesh.materials.append(m)
uv=mesh.uv_layers.new(name='Pixel atlas')
random.seed(90)
for p in mesh.polygons:
    k=p.material_index
    p.material_index=4 if k==15 else 3 if k in [13,14] else 2 if k in [9,10,11,12] else 1 if k==8 else 0
    skip=max(range(3),key=lambda j:abs(p.normal[j]))
    coords=[mesh.vertices[mesh.loops[i].vertex_index].co for i in p.loop_indices]
    for j,a in enumerate(l for l in range(3) if l!=skip):
        start=min(v[a] for v in coords)
        offset=64*(k//4 if j else k%4)+random.uniform(2,59-(max(v[a] for v in coords)-start)*95)
        for l,v in zip(p.loop_indices,coords):uv.data[l].uv[j]=(offset+95*(v[a]-start))/256
for v in mesh.vertices:assert abs(sum(g.weight for g in v.groups)-1)<1e-4
rigdata=bpy.data.armatures.new('Pip • Skeleton')
rig=obj('Pip_Rig',rigdata,actor);rigdata.display_type='STICK'
body.parent=rig
mod=body.modifiers.new('Pip • Articulation','ARMATURE');mod.object=rig
bpy.context.window.scene=scene
bpy.context.view_layer.update()
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,pos,length) in bones.items():
    b=rigdata.edit_bones.new(name);b.head=Vector(pos)*U;b.tail=b.head+Vector((0,0,length*U))
    if parent:b.parent=rigdata.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
pose=rig.pose.bones
for b in pose:b.rotation_mode='QUATERNION'
def turn(name,x=0,y=0,z=0):
    # All rest axes share a vertical orientation
    b=pose[name]
    q=b.bone.matrix_local.to_quaternion()
    b.rotation_quaternion=q.inverted() @ Euler(tuple(radians(a) for a in [x,y,z]),'XYZ').to_quaternion() @ q
def move(name,x=0,y=0,z=0):
    b=pose[name];b.location=b.bone.matrix_local.to_quaternion().inverted() @ Vector((x*U,y*U,z*U))
def smooth(x):return x*x*(3-2*x)
def stride(s,t,fast):
    # Analytic two-link leg solve. Stationary contact in the moving reference frame.
    stance=.36 if fast else .56
    reach=48 if fast else 33
    if t<stance:
        y=reach*(1-2*t/stance);lift=0;pitch=0
    else:
        f=(t-stance)/(1-stance)
        y=reach*(2*smooth(f)-1)
        lift=(26 if fast else 16)*sin(pi*f)**2
        pitch=(-19 if fast else -12)*sin(tau*f)*sin(pi*f)**2
    drop=168+pelvisZ-81-lift
    a,b=37,50
    length=min(a+b-.001,math.hypot(y,drop))
    hip=atan2(y,drop)+acos((length**2+a*a-b*b)/(2*length*a))
    knee=-acos((length**2-a*a-b*b)/(2*a*b))
    turn('Thigh'+s,math.degrees(hip))
    turn('Shin'+s,math.degrees(knee))
    turn('Foot'+s,pitch-math.degrees(hip+knee))
def motion(clip,t):
    global pelvisZ
    phase=t*tau;step=clip in ('Walk','Run');fast=clip=='Run'
    crouch=sin(pi*t)**2 if clip=='Listen' else 0
    reach=sin(pi*t)**2 if clip=='Interact' else 0
    for b in pose:
        b.location=(0,0,0);b.rotation_quaternion=(1,0,0,0);b.scale=(1,1,1)
    if step:
        pelvisZ=(-15 if fast else -9)-(2 if fast else 1.5)*cos(2*phase)
        move('Pelvis',z=pelvisZ)
        turn('Chest',-13 if fast else -5,2*sin(phase),(-7 if fast else -5)*cos(phase))
        turn('Head',9 if fast else 4,-sin(phase),4*cos(phase))
    else:
        pelvisZ=-36*crouch
        move('Pelvis',z=pelvisZ)
        move('Chest',z=1.55*sin(phase))
        turn('Chest',-14*crouch-5*reach,0,-8*reach)
        turn('Head',1.8*sin(phase)+5*crouch+8*reach,14*crouch,5*sin(phase)+16*crouch)
    for sign,s in [(-1,'.L'),(1,'.R')]:
        local=(t+(.5 if sign==1 else 0))%1
        if step:
            stride(s,local,fast)
            swing=cos(tau*local)
            turn('Arm'+s,-(54 if fast else 31)*swing-(20 if fast else 8),-sign*6)
            turn('Forearm'+s,(51 if fast else 18)+7*swing)
        else:
            turn('Arm'+s,3*sin(phase)+crouch*20+reach*(85 if sign==1 else -14),-sign*(1+2*cos(phase)+reach*7))
            turn('Forearm'+s,4+reach*(34 if sign==1 else 0)+15*crouch)
            if crouch:stride(s,.28,False)
        blink=max(0,1-abs(t-.74)*26) if not step else 0
        pose['Eye'+s].scale.y=1-.93*blink
    turn('Aerial',6*sin(2*phase) if step else 3*sin(phase),6*sin(phase)-17*crouch)
    for a in 'AB':
        for i in range(5):
            arg=phase-i*.84+(0 if a=='A' else 1.65)
            turn('Silk'+a+str(i+1),1.2*sin(arg), (6 if step else 3.8)*sin(arg)+(4 if fast else 1.8 if step else 0), (32 if fast else 17 if step else 0)*(i==0)+3*cos(arg))
# Each strip is muted for editing, while its source action remains directly selectable.
ad=rig.animation_data_create()
clips={'Idle':60,'Walk':30,'Run':20,'Listen':60,'Interact':42}
for key,n in clips.items():
    act=bpy.data.actions.new(key);ad.action=act;act.use_fake_user=True
    for i in range(n+1):
        motion(key,i/n)
        for b in pose:
            b.keyframe_insert('rotation_quaternion',frame=1+i,group=b.name)
            if b.name in ('Pelvis','Chest'):b.keyframe_insert('location',frame=1+i,group=b.name)
            if b.name.startswith('Eye'):b.keyframe_insert('scale',frame=1+i,group=b.name)
    track=ad.nla_tracks.new();track.name=key
    track.strips.new(key,1,act)
    track.mute=True;ad.action=None
ad.action=next(tr.strips[0].action for tr in ad.nla_tracks if tr.name=='Idle')
scene.frame_set(1)
bpy.context.view_layer.update()
def camera(pos,target,scale):
    data=bpy.data.cameras.new('Portrait');cam=obj('Pip | Rear',data,studio);cam.location=pos
    cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    data.type='ORTHO';data.ortho_scale=scale;scene.camera=cam
    return cam
def light(pos,col,energy,size):
    data=bpy.data.lights.new('Softbox','AREA')
    o=obj('Light | '+col,data,studio);o.location=pos
    o.rotation_euler=(Vector((0,0,.65))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    data.energy=energy;data.color=rgb(col);data.size=size
cam=camera((.46,-5,1.36),(-.19,0,.585),1.51)
light((-1.4,-2,2.4),'ffcc9a',65,1.75)
light((1.33,1.75,2.52),'ffdfba',70,1.55)
light((.5,-.05,2.5),'9caaff',25,1)
light((-1,.5,.75),'ff7937',12,1.5)
scene.world=bpy.data.worlds.new('Pip | Twilight');scene.world.color=(.19,.16,.29)
scene.view_settings.exposure=-.25
scene.render.engine='CYCLES';scene.cycles.samples=10;scene.cycles.use_denoising=True
scene.render.resolution_x=1024;scene.render.resolution_y=1024
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'
scene.render.filepath='//preview/Pip.png'
nt=bpy.data.node_groups.new('Pip • Warmth','CompositorNodeTree');scene.compositing_node_group=nt
nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=nt.nodes.new('CompositorNodeRLayers');rl.scene=scene;rl.location.x=-320
glow=nt.nodes.new('CompositorNodeGlare');glow.inputs['Type'].default_value='Fog Glow'
glow.inputs['Threshold'].default_value=1.27;glow.inputs['Size'].default_value=.44
glow.inputs['Strength'].default_value=1.2
dest=nt.nodes.new('NodeGroupOutput');dest.location.x=340
nt.links.new(rl.outputs[0],glow.inputs[0]);nt.links.new(glow.outputs[0],dest.inputs[0])
# Low, dark periwinkle cyclorama
floor=bpy.data.meshes.new('Studio • ground')
floor.from_pydata([(-45,-45,-.001),(45,-45,-.001),(45,45,-.001),(-45,45,-.001)],[],[(0,1,2,3)])
obj('Backdrop',floor,studio)
back=bpy.data.materials.new('Studio • Indigo');back.use_nodes=True
bs=back.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.042,.033,.112,1)
bs.inputs['Roughness'].default_value=.79
bs.inputs['Emission Color'].default_value=(.014,.011,.035,1)
bs.inputs['Emission Strength'].default_value=1
floor.materials.append(back)
studio.hide_select=True
def save():
    bpy.data.libraries.write(str(out/'Pip-source.blend'),{scene},fake_user=True,compress=True)

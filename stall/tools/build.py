"""The Lantern Exchange, bay 1. Run in Blender 5.2. Coordinates in centimetres."""
import bpy, bmesh, sys, random, math
from math import sin, cos, pi, tau, radians
from mathutils import Vector as V, Matrix, Euler
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parents[1]
repo=out.parent
draft='--draft' in sys.argv
S=bpy.data.scenes.new('The Memory Stall')
S.unit_settings.system='METRIC'
S.render.fps=30
S.frame_start=1;S.frame_end=121
def col(name):
    c=bpy.data.collections.new(name);S.collection.children.link(c);return c
frame=col('01 | Joinery and canopy')
wares=col('02 | Velvet cases and stock')
hanging=col('03 | Lights and charms')
helper=col('04 | Lantern helper')
studio=col('06 | Portrait studio')
def add(name,data,collection):
    o=bpy.data.objects.new(name,data);collection.objects.link(o);return o
# Each 64-square patch is a miniature material study. Worn gilding, dark
# oxidized inclusions and cut threads are drawn into the map at texel scale.
palette=[
 '241931','37203c','44283a','57323a','693936','854639','a35b3b','c88351',
 '16152a','242038','36324a','474360','67607a','352035','432337','2a142b',
 '5c2a18','8f451a','ae6023','d3852b','eda23c','ffc85e','ffe19b','376960',
 '5b0d32','841339','a50e2c','bd1230','da2330','f9494e','f78836','ffb341',
 '270d23','460e2d','640f36','86113e','a3214b','bd3361','41183a','66264f',
 '421832','6b293a','972d32','3d2440','864329','aa6e41','ceb086','ffe6ba',
 '9a4112','e57816','ffb734','ffd565','ff6830','ff8d32','ffb642','ffe281',
 'cc5510','f38f19','ffcd55','ffa945','5a2131','3f2030','e0ae6a','e9d8bd']
im=bpy.data.images.new('Exchange | Enamel, textile and patina',width=512,height=512,alpha=False)
pix=np.ones((512,512,4),dtype=np.float32)
rng=np.random.default_rng(349)
def rgb(i):return np.array([int(palette[i][j:j+2],16)/255 for j in (0,2,4)])
for k in range(64):
    x,y=64*(k%8),64*(k//8)
    a=pix[y:y+64,x:x+64,:3]
    blend=np.ones((64,64))
    for scale,amp in [(8,.054),(4,.05),(2,.026),(1,.013)]:
        blend+=rng.integers(-1,2,(64//scale,64//scale)).repeat(scale,0).repeat(scale,1)*amp
    a[:]=blend[:,:,None]*rgb(k)
    if k<8 or k in (44,45):
        for j in range(50):
            u,v=rng.integers(0,63,2);a[v:v+1,u:u+rng.integers(2,27)]*=rng.choice([.70,1.21,.86])
    elif 16<=k<22:
        for j in range(19):
            u,v=rng.integers(0,58,2); a[v:v+2,u:u+4]*=.66
            a[v+2:v+3,u+1:u+4]=rgb(22)
            if j%4==0:a[v:v+2,u:u+2]=rgb(23)*.75
    elif 24<=k<38:
        for j in range(42):
            u,v=rng.integers(0,63,2);a[v:v+2,u:u+1]*=rng.choice([.82,1.14])
    elif 56<=k<=58:
        # Storefront stock has a warm core and the same two-square stamp as the hero cube.
        for edge,c in [(0,48),(3,50),(5,k),(13,51),(18,k),(27,51)]:
            a[edge:64-edge,edge:64-edge]=rgb(c)
        a[5:10,6:9]=rgb(51)
np.clip(pix,0,1,out=pix);im.pixels.foreach_set(pix.ravel());im.update();im.pack()
def new_mat(name,rough,metal,glow=0):
    m=bpy.data.materials.new('MS_'+name);m.use_nodes=True
    nd=m.node_tree;bs=nd.nodes.get('Principled BSDF')
    tex=nd.nodes.new('ShaderNodeTexImage');tex.image=im;tex.interpolation='Closest';tex.location=(-405,170)
    nd.links.new(tex.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if glow:
        nd.links.new(tex.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=glow
    return m
mats=[new_mat(*args) for args in [('Walnut',.78,.04),('Iron',.48,.36),('Brass',.35,.49),
    ('Velvet',.94,0),('Stock',.42,.09,.63),('Paper',.6,0,1.72),('Ceramic',.46,.1)]]
def index(k):
    if k<8 or k in [40,41,42,43,44,45,60,61]:return 0
    if k<16:return 1
    if k<24:return 2
    if k<40:return 3
    if 56<=k<=58:return 4
    if 52<=k<=55 or k==59:return 5
    return 6
def start():
    global coords,faces,swatches
    coords=[];faces=[];swatches=[]
start()
def poly(points,polygons,color):
    n=len(coords);coords.extend(V(p)*.01 for p in points)
    faces.extend(tuple(n+i for i in f) for f in polygons)
    swatches.extend([color]*len(polygons) if isinstance(color,int) else color)
def flush(name,collection,at=(0,0,0),parent=None,angle=(0,0,0),pivot=(0,0,0)):
    mesh=bpy.data.meshes.new(name+' | mesh')
    mesh.from_pydata([v-V(pivot)*.01 for v in coords],[],faces);mesh.update()
    for f,k in zip(mesh.polygons,swatches):f.material_index=k
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh);bm.free();mesh.update()
    used=sorted(set(index(k) for k in swatches))
    for j in used:mesh.materials.append(mats[j])
    uv=mesh.uv_layers.new(name='Atlas')
    for f in mesh.polygons:
        k=f.material_index;f.material_index=used.index(index(k))
        skip=max(range(3),key=lambda j:abs(f.normal[j]))
        for j,axis in enumerate(i for i in range(3) if i!=skip):
            vals=[mesh.vertices[v].co[axis] for v in f.vertices]
            span=max(vals)-min(vals)
            length=60 if 56<=k<=58 else min(60,max(1.0,span*(142 if 16<=k<24 else 65)))
            offset=64*(k//8 if j else k%8)+2+(60-length)*((f.index*31+17*j)%97)/97
            for loop,t in zip(f.loop_indices,vals):
                uv.data[loop].uv[j]=(offset+length*(t-min(vals))/max(span,1e-8))/512
    o=add(name,mesh,collection);o.parent=parent;o.location=V(at)*.01;o.rotation_euler=tuple(map(radians,angle))
    start();return o
Q=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(x,y,z,w,d,h,k,b=0,rot=None):
    assert min(w,d,h)>0
    a=V((x,y,z));X,Y,Z=w/2,d/2,h/2
    M=Euler(tuple(map(radians,rot))).to_matrix() if rot else None
    def p(i,j,l):return a+(M@V((i,j,l)) if M else V((i,j,l)))
    if not b:
        poly([p(i,j,l) for l in [-Z,Z] for i,j in [(-X,-Y),(X,-Y),(X,Y),(-X,Y)]],Q,k)
    else:
        b=min(b,X*.83,Y*.83,Z*.83)
        rows=[]
        for l,t in [(-Z,b*.55),(-Z+b*.55,0),(Z-b*.55,0),(Z,b*.55)]:
            u=X-t;v=Y-t
            rows.append([p(i,j,l) for i,j in [(-u+b,-v),(u-b,-v),(u,-v+b),(u,v-b),(u-b,v),(-u+b,v),(-u,v-b),(-u,-v+b)]])
        loft(rows,k)
def loft(rows,k):
    n=len(rows[0]);f=[tuple(range(n-1,-1,-1))]
    for j in range(len(rows)-1):
        for i in range(n):
            l=(i+1)%n;f.append((i+j*n,l+j*n,l+(j+1)*n,i+(j+1)*n))
    f.append(tuple(range((len(rows)-1)*n,len(rows)*n)))
    poly(sum(rows,[]),f,k)
def peg(x,y,z,r,d,k,axis='y',n=8):
    rows=[]
    for h in [-d/2,d/2]:
        pts=[]
        for i in range(n):
            a=(i+.5)*tau/n;u,v=r*cos(a),r*sin(a)
            pts.append((x+u,y+h,z+v) if axis=='y' else (x+h,y+u,z+v) if axis=='x' else (x+u,y+v,z+h))
        rows.append(pts)
    loft(rows,k)
def rod(a,b,w,k,depth=None):
    v=V(b)-V(a);m=v.to_track_quat('Z','Y').to_matrix()
    mid=(V(a)+V(b))*.5;u=w*.5;t=(depth or w)*.5
    poly([mid+m@V((x,y,z)) for z in (-v.length*.5,v.length*.5) for x,y in [(-u,-t),(u,-t),(u,t),(-u,t)]],Q,k)
def border(x,y,z,w,h,t,d,k):
    for s in [-1,1]:
        box(x+s*(w-t)/2,y,z,t,d,h,k)
        box(x,y,z+s*(h-t)/2,w-2*t,d,t,k)
def rivet(x,y,z,r=1.6):
    peg(x,y,z,r,1.35,16)
    box(x-.25,y-.7,z+r*.35,r*.78,.15,r*.34,21)
def worn(x,y,z,w,h):
    # Irregular nicks, exposed bright edge and a small cluster of verdigris.
    box(x-w*.18,y,z+h*.45,w*.54,.28,.53,21)
    box(x+w*.33,y,z-h*.28,w*.17,.32,.94,16)
    box(x+w*.39,y,z-h*.17,w*.10,.33,.79,23)
def stock(x,y,z,w,k=56):
    box(x,y,z+w/2,w,w,w,k)
random.seed(72)
pick=random.choice
# Deck sits below the street datum. Gaps read as iron panel seams.
box(0,8,-9,398,244,14,8,2)
for i in range(10):
    for j in range(6):
        x=-180+40*i;y=-92+40*j
        box(x,y,-1.5,39.6,39.6,3,pick([9,10,10,11]))
        if i in (0,9) or j==0:
            for s in [-1,1]:box(x+15*s,y-15,.08,1.65,1.65,.24,12)
for i in range(10):
    box(-180+40*i,-114,-8,39.4,5,14,10)
    rivet(-180+40*i,-116.6,-7)
flush('Deck',frame)
# Back wall, open upper transom and shelf joinery.
for j in range(22):
    box(-173.25+j*16.5,127,144,16.1,8,288,pick([0,1,2,3]))
for z in [13,84,252,282]:box(0,119,z,372,10,9,2)
for x in [-164,-69,0,69,164]:
    box(x,117,166,7,10,206,1)
for s in (-1,1):
    for y in [-57,118]:
        x=s*185
        top=277 if y<0 else 328
        box(x,y,top/2,15,16,top,3,1.35)
        box(x+6*s,y-7,top/2,3.8,4,top,5)
        for z in [15,91,157,256,top-5]:
            if abs(top-5-z)<17 and z!=top-5:continue
            box(x,y,z,19,21,14,18,.85)
            rivet(x,y-10.8,z,1.85);worn(x,y-10.69,z,18,14)
            peg(x+9.5*s,y,z,1.7,1.4,16,'x')
        box(x,y,5,22,23,9.5,9,1)
    for z in [22,85,240]:box(s*185,31,z,10,173,10,2)
    rod((185*s,-55,211),(185*s,-119,263),8,5)
    rod((185*s,118,264),(185*s,66,302),9,4)
    rod((185*s,-134,266),(185*s,118,321),11,3)
    rod((185*s,-55,206),(140*s,-55,267),7,4)
    for y,z in [(-136,264),(122,322)]:
        box(185*s,y,z,20,19,19,19,1.2)
        rivet(185*s,y-10,z,2.1)
        peg(195*s,y,z,2,1,16,'x')
for y,z in [(-130,262),(-57,260),(118,323)]:box(0,y,z,374,12,11,3)
flush('Frame',frame)
for s in (-1,1):
    for j,z in enumerate([77,131,186,238]):
        x=s*118
        box(x,95,z,112,46,5.6,4,.9)
        box(x,71.5,z,114,4,6,6)
        for a in [-1,1]:
            box(x+a*49,72,z,5,6,7,18)
            rod((x+a*45,116,z-29),(x+a*45,76,z-4),4,2)
            rivet(x+a*49,68.7,z,1)
        for i in range(3):
            u=x-32+i*31
            if (i+j+(1 if s==1 else 0))%4==0 or j==0:
                box(u,97,z+15,26,30,24,pick([13,14,3,41]),1)
                box(u,81.4,z+18,26,1.6,2,17)
                box(u,80,z+13,5,2,5,19)
                if j==0 or i==0:box(u,97,z+30,27,30,5,16)
            else:
                size=pick([15,17,20,23])
                stock(u,91,z+2.9,size)
                if i==1 and size<=17:stock(u,91,z+2.9+size,12)
flush('Shelves',frame)
# Counter and cash drawers. Top and runner finish at Z = 93.4.
box(0,-76,42.5,266,45,85,0)
for i in range(19):
    x=-126+i*14
    box(x,-99.7,43,13.55,5,79,pick([2,3,3,4,5]))
for z in (10,80):
    box(0,-102.5,z,269,5.5,8,2)
    box(0,-105.4,z+3.3,268,.7,1,17)
for x in [-127,-74,74,127]:
    box(x,-103,44,8,7,81,1)
    for z in (9,80):
        box(x,-105,z,13,9,12,18,.65);rivet(x,-110,z,1.6);worn(x,-109.64,z,13,12)
for j in range(3):
    box(0,-101.75+20.4*j,88.8,269,20.18,7.6,5+j%2,1)
for s in (-1,1):
    box(131*s,-81.4,88.9,8,62.5,9,18)
    rivet(131*s,-113,89)
for j in range(15):
    x=(j-7)*9;drop=[28,34,32,28,40,47,50,50,50,47,40,28,32,34,28][j]
    c=pick([25,26,26,27])
    box(x,-82,93,9.03,61,.8,c)
    box(x,-113,93-drop/2,9.01,2.4,drop,c)
    box(x,-113.1,93-drop,9.03,2.7,5,30)
border(0,-114.4,71,21,21,2.25,.8,31)
box(0,-114.6,71,7,.9,7,30)
flush('Counter',frame)
def trunk(x,y,z,w,d,h):
    box(x,y,z+h*.50,w-2,d-2,h,2)
    for j in range(5):box(x+w*(j-2)/5,y-d/2,z+h/2,w/5-.48,3,h-6,pick([3,4,5]))
    for i in (-1,1):
        for j in (-1,1):box(x+i*(w/2-3),y+j*(d/2-3),z+h/2,6,7,h-3,1)
    for a in [z+5,z+h-5]:
        box(x,y,a,w+1,d+1,9,4)
        for i in (-1,1):
            for j in (-1,1):
                u=x+i*(w/2-4);v=y+j*(d/2-4)
                box(u,v,a,11,12,11.38,18,.85)
                rivet(u,v-6.3,a,1.4);worn(u,v-6.22,a,10,10)
                peg(u+5.6*i,v,a,1.3,1,16,'x')
    border(x,y-d/2-2,z+h*.5,22,21,4,1.55,19)
    for i in [-1,1]: box(x+i*(w/2-7),y,z+h+.18,3,d,.74,17)
trunk(166,-82,0,54,51,69)
trunk(-166,-81,0,55,50,66)
trunk(-160,12,0,62,54,54)
trunk(-161,12,55,48,44,38)
trunk(156,30,0,58,65,56)
flush('Travelling trunks',frame)
# Curved canopy strips, dark seam folds, pixel-stepped gold valance.
for i in range(45):
    x=(i-22)*8; j=i%9; sag=[-1,0,1.4,2,2.4,2,1.4,0,-1][j]
    c=pick([25,26,26,26,27]) if j not in (0,8) else pick([25,26])
    if i in (0,44):c=30
    rows=[]
    for t in range(11):
        q=t/10
        y=-138+264*q
        z=271+59*q**2.25-sag
        rows.append([(x+a,y,z+b) for a,b in [(-4,-2),(4,-2),(4,1),(-4,1)]])
    loft(rows,c)
    drop=[7,15,21,24,24,24,21,15,7][j]
    box(x,-139,271-drop/2,8,5.1,drop+1,c)
    box(x,-139.2,271-drop,8,5.6,4.6,31 if i%2 else 30)
    if j in [0,8]:
        box(x,-141.7,269,3,.7,2,29)
    if j==0:
        box(x,121,330,6,9,3,18)
for s in (-1,1):
    for j in range(3):
        box(185*s,45+j*23,205,3,23,111,25+j%2)
        box(185*s,45+j*23,149,3.8,23,6,30)
flush('Canopy',frame)
# The velvet pockets sit between stiff leather walls, with separate doors.
def case(name,x,y,z,scale,missing,tilt):
    box(0,0,3.25,79,53,6.5,13,1.6)
    box(0,0,7.6,77,51,3.6,32,1)
    for s in (-1,1):
        box(0,s*25.8,9,79,3.3,14,43)
        box(0,s*26.6,3,79.7,2.6,2.4,18)
        box(0,s*26.8,15.2,79.7,2.2,1.35,19)
        box(s*38,0,9,3.1,50,14,14)
        box(s*38.3,0,15,3.4,50,1.6,19)
        box(0,s*23.4,12,74,2,7,35)
        for t in (-1,1):
            box(s*36.5,t*24.4,9,7.4,7.7,14.4,19,.66)
            rivet(s*36.5,t*24.4-4.1,8.5,1)
            worn(s*36.5,t*24.4-4.02,9,7,13)
        for j in range(3):peg(s*24+4*j-4,25.9,16,2.25,3.7,18+j%2,'x')
    for u in (-36,-12,12,36):box(u,0,12,2.1,46,8.12,35)
    box(0,0,12,71,2.1,8,35)
    for i in range(6):
        u=(i%3-1)*24;v=(i//3-.5)*23
        box(u,v,10,21,20,3.5,34,1)
        if i not in missing:stock(u,v,11.8,16,57 if i%3==1 else 56)
    box(0,-28.3,10,14,3,11,16,.6)
    border(0,-30.1,10,12,10,2,1.9,20)
    box(0,-30.5,10,4,2,4,19)
    base=flush(name,wares,(x,y,z));base.scale=(scale,)*3
    # In lid space +Z extends away from the hinge and -Y faces the customer.
    box(0,18.75,26.5,79,4,53,14,1.2)
    box(0,16.3,26.5,75,3,49,32)
    for j in range(2):
        for i in range(3):
            u=(i-1)*23;v=15.4+j*22.2
            box(u,15.15,v,22.75,6,21.8,35 if (j+i)%2 else 34,2.8)
            box(u,12.08,v,14,.32,13,35 if (j+i)%2 else 34)
    for s in (-1,1):
        box(s*37,9.3,26.5,4.5,18.6,53,13)
        box(s*37,.42,26.5,2,1.4,53,18)
        for v in [4,49]:
            box(s*36.1,10.2,v,7.6,20.5,8.3,19,.68)
            rivet(s*36.1,-.38,v,1.1)
            worn(s*36.1,-.25,v,7,8)
    for v in (2,51):
        box(0,9.55,v,70,19,3.8,14)
        box(0,.15,v,70,1.1,1.7,19)
    box(0,5,52,15,13,4,19,.65)
    border(0,-1.5,51.8,12,9,2,2,20)
    box(0,-2.1,51.8,4,1,3,18)
    lid=flush(name+'Lid',wares,(0,26,16.3),base,(-tilt,0,0))
    lid['open_degrees']=-tilt;lid['closed_degrees']=90
    return base,lid
left,west=case('CaseWest',-93,-82,92.65,.96,[2],17)
right,east=case('CaseEast',104,-82,92.65,.8,[0,3,5],11)
# Upright tray on a block and little stepped stack in a brass cradle.
def tray(x,y,z,w,d):
    box(x,y,z+1.6,w,d,3.2,4)
    for a in [-1,1]:
        box(x,y+a*d/2,z+4,w,2,7,18)
        box(x+a*w/2,y,z+4,2,d,7,18)
        rivet(x+a*(w/2-3),y-d/2-1.1,z+4,1.1)
tray(45,-85,93.4,38,38)
for x in [36,54]:
    for y in [-94,-76]:stock(x,y,96.6,16)
stock(45,-85,112.6,16,57)
tray(-166,-81,67,48,42)
for x in [-176,-155]:
    for y in [-90,-71]:stock(x,y,70.2,17)
stock(-166,-79,87.2,20,57)
flush('Counter trays',wares)
# Faceted silk lanterns hung under each corner of the eave.
def lantern(name,x,y,z,length):
    box(0,0,-length*.5,2.6,2.6,length+4,16)
    peg(0,0,-2,5,4,19,'z')
    for a in range(2):
        box(0,0,-length+4+a*7,4.3,4.3,3,19)
    r=20
    for j,(top,bottom,rt,rb,k) in enumerate([(0,6,10,16,52),(6,13,16,r,52),(13,20,r,r,53),(20,28,r,r,54),(28,35,r,r,54),(35,40,r,15,53),(40,44,15,10,52)]):
        loft([[(q*cos(tau*(i+.5)/8),q*sin(tau*(i+.5)/8),-length-v) for i in range(8)] for q,v in [(rt,top),(rb,bottom)]],k)
        if j in [1,3,4]:peg(0,0,-length-bottom,rb+.48,1,30,'z')
    for i in range(8):
        a=tau*(i+.5)/8
        box(20*cos(a),20*sin(a),-length-24,1,1,22,30)
    for v in (0,-44):
        peg(0,0,v-length,11,4,16,'z')
        peg(0,0,v-length-1.4,11.4,1.5,20,'z')
    peg(0,0,-length-48,6.6,5,19,'z')
    box(0,0,-length-54,2,2,8,16)
    for j in (-1,0,1):box(1.7*j,0,-length-60,1.65,3,10+j*3,27 if j else 30)
    flush(name,hanging,(x,y,z))
lantern('LampWest',-171,-123,262,35)
lantern('LampEast',169,-117,262,23)
def charm(name,x,y,z,length,kind):
    box(0,0,-length/2,1.25,1.25,length+3,16)
    for j in range(4):
        box(0,0,-length+3+5*j,3,2.7,2.4,19 if j%2 else 21)
    box(0,0,-length*.27,3,3,4,23)
    v=-length
    if kind=='key':
        border(0,0,v-5,13,12,2.75,3,20)
        box(0,0,v-20,3,3,19,19)
        for j in [0,5]:box(3,0,v-28+j,6,3,2.8,21)
    elif kind=='chime':
        for j in range(3):peg(0,0,v-2-j*4,4+j*2.15,4,18+j,'z')
        box(0,0,v-15,2,2,7,16)
        peg(0,0,v-19,2.8,4,21,'z')
        for s in (-1,0,1):box(s*1.6,0,v-29,1.55,3,15-s*2,27 if s else 30)
    else:
        for i in (-1,1):
            for j in (-1,1):rod((0,0,v-12+i*12),(j*10,0,v-12),2.6,20)
        box(0,0,v-12,7,6,7,57,0,(0,45,0))
        box(0,0,v-29,1,1,12,19)
        box(0,0,v-36,4,4,13,26)
    flush(name,hanging,(x,y,z))
for n,(x,l,kind) in enumerate([(-138,44,'key'),(-117,46,'diamond'),(-94,33,'chime'),(102,45,'diamond'),(127,30,'chime')]):
    charm('Charm'+str(n+1),x,-57,264,l,kind)
# The rabbit-eared lantern helper from sheet 02, seated on the end crate.
box(0,0,14,20,15,22,46,2)
box(0,-8,15,14,2,13,11)
border(0,-9,16,8,8,1.3,2,19)
box(0,0,27,11,11,6,8)
box(0,0,39,35,27,24,63,3.4)
box(0,-13,39,29,5,18,8,1.9)
for i in [-1,1]:
    box(i*6.3,-16,39,4,1.35,8.6,59)
    peg(i*18,0,39,7,4,17,'x')
    peg(i*20,0,39,5.3,2,20,'x')
    box(i*8,3,51,8,8,8,11)
    box(i*10,6,62,7.3,8.5,25,63,1.3,(-14,i*10,0))
    box(i*10,2.1,63,3.4,1.1,18,45,0,(-14,i*10,0))
    box(i*12,0,19,8,11,10,63,1)
    box(i*13,-5,12,6,7,8,9)
    box(i*13,-8,8,7.7,10,9,46,.7)
    box(i*13,-13,6,7,4,7,8)
    box(i*6,-11,5,8,20,8,9)
    box(i*6,-20,4,9,10,9,63,1)
    box(i*6,-21,1,9.3,11,3,8)
flush('Helper',helper,(166,-81,70),angle=(0,0,-14))
# Pack an independent merchant into the presentation scene, outside of the stall export.
with bpy.data.libraries.load(str(repo/'merchant/Merchant.blend'),link=False) as (source,dest):
    dest.collections=[next(n for n in source.collections if n.startswith('01 | Memory Merchant'))]
dealer=dest.collections[0];dealer.name='05 | Merchant (fit reference)'
S.collection.children.link(dealer)
rig=next(o for o in dealer.objects if o.type=='ARMATURE')
rig.location.x=.24
def aim(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
cam=add('Stall portrait',bpy.data.cameras.new('Stall portrait'),studio)
S.camera=cam;cam.data.type='ORTHO'
def camera(pos,target,scale):
    cam.location=pos;aim(cam,target);cam.data.ortho_scale=scale
camera((3.65,-11.2,3.48),(0,0,1.53),6.04)
def lum(name,pos,c,power,size,kind='AREA'):
    light=bpy.data.lights.new(name,kind);o=add(name,light,studio)
    o.location=pos;aim(o,(0,-.35,1.32));light.energy=power;light.color=c
    if kind=='AREA':light.size=size
    else:light.shadow_soft_size=size
lum('Paper | key',(-2.6,-4,5.25),(1,.57,.37),385,3)
lum('Blue hour | fill',(3.7,-2.8,4.7),(.50,.46,1),355,3)
lum('Tower | rim',(-.4,2,5.5),(.20,.29,1),640,1.9)
lum('Kicker',(3.5,2,3.2),(1,.35,.12),182,1.3)
lum('Over the counter',(-.32,-3,1.8),(1,.43,.20),60,1.8)
for s in (-1,1):
    lum('Paper lantern', (1.66*s,-1.2,2.1+s*.08),(1,.235,.04),35,.25,'POINT')
    lum('Shelves',(1.16*s,.42,1.63),(1,.28,.05),16,.31,'POINT')
    lum('Velvet case',(.98*s,-.94,1.28),(1,.35,.06),5,.18,'POINT')
lum('Cube',(-.12,-1.1,1.5),(1,.34,.04),14,.16,'POINT')
S.world=bpy.data.worlds.new('Periwinkle dusk');S.world.color=(.20,.14,.32)
S.view_settings.view_transform='Standard';S.view_settings.exposure=-.47
S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=True
S.render.resolution_x=1620;S.render.resolution_y=1180;S.render.resolution_percentage=100
S.render.filepath='//preview/Stall.png'
nt=bpy.data.node_groups.new('Lantern bloom','CompositorNodeTree');S.compositing_node_group=nt
nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=nt.nodes.new('CompositorNodeRLayers');rl.scene=S;rl.location.x=-320
glow=nt.nodes.new('CompositorNodeGlare');glow.inputs['Type'].default_value='Fog Glow'
glow.inputs['Threshold'].default_value=1.27;glow.inputs['Size'].default_value=.44
glow.inputs['Strength'].default_value=1.3
dest=nt.nodes.new('NodeGroupOutput');dest.location.x=340
nt.links.new(rl.outputs[0],glow.inputs[0]);nt.links.new(glow.outputs[0],dest.inputs[0])
floor=bpy.data.meshes.new('Studio | ground')
floor.from_pydata([(-100,-100,-.16),(100,-100,-.16),(100,100,-.16),(-100,100,-.16)],[],[(0,1,2,3)])
add('Backdrop',floor,studio)
back=bpy.data.materials.new('Studio | Indigo');back.use_nodes=True
bs=back.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.032,.026,.13,1)
bs.inputs['Roughness'].default_value=.47
bs.inputs['Emission Color'].default_value=(.046,.032,.17,1)
bs.inputs['Emission Strength'].default_value=1
floor.materials.append(back);studio.hide_select=True
bpy.context.window.scene=S
S.frame_set(1);bpy.context.view_layer.update()
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.overlay.show_overlays=False
        sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=8
        sp.shading.type='MATERIAL';sp.shading.use_scene_lights=True;sp.shading.use_scene_world=True
if bpy.app.background:
    # Only the new scene belongs to the standalone file. The factory scene is local to this job.
    assert not bpy.data.filepath
    for other in list(bpy.data.scenes):
        if other!=S:bpy.data.scenes.remove(other)
    if not draft:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'Memory-Stall.blend'),compress=True,relative_remap=False)
        for group in [frame,wares,hanging,helper]:
            for o in group.objects:o.select_set(True)
        ok=bpy.ops.export_scene.gltf(filepath=str(out/'Memory-Stall.glb'),export_format='GLB',use_selection=True,use_active_scene=True,export_yup=True,export_animations=False,export_extras=True,export_image_format='AUTO')
        assert 'FINISHED' in ok
    else:S.cycles.samples=4;S.render.resolution_percentage=58
    for view in ['Stall','Cases','Charms']:
        if view=='Cases':camera((-.44,-3.3,2.76),(-.93,-.7,1.235),1.60)
        if view=='Charms':camera((-.2,-4.5,2.16),(-1.32,-.91,2.04),1.59)
        S.render.filepath=str((repo/'tmp/stall' if draft else out/'preview')/(view+'.png'))
        bpy.ops.render.render(write_still=True)

# blender -b -P tools/make_models.py -- outdir     (Blender Z-up; -Y is "front" => +Z in Godot)
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix
OUT = sys.argv[sys.argv.index("--")+1]
COL = dict(paper=(.93,.89,.8,1), ink=(.1,.12,.18,1), accent=(.88,.62,.2,1), red=(.8,.16,.12,1), white=(1,1,1,1), wood=(.6,.45,.3,1), shade=(.7,.68,.62,1))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for k,c in COL.items():
        m=bpy.data.materials.new(k); m.diffuse_color=c
def mk(name, verts, faces, mat, smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],faces); me.materials.append(bpy.data.materials[mat])
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=smooth
    return ob
def lathe(prof, n, mat, smooth=True, off=(0,0,0), rot=None):
    v=[];f=[]
    for r,z in prof:
        for i in range(n):
            a=2*math.pi*i/n; v.append(Vector((r*math.cos(a),r*math.sin(a),z)))
    for j in range(len(prof)-1):
        for i in range(n):
            f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    f.append(tuple(range(n))); f.append(tuple((len(prof)-1)*n+i for i in range(n)))
    M=(rot or Matrix.Identity(3))
    return mk("l",[M@x+Vector(off) for x in v],f,mat,smooth)
def box(c,s,mat,rot=None):
    v=[Vector((x*s[0]/2,y*s[1]/2,z*s[2]/2)) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
    M=(rot or Matrix.Identity(3)); v=[M@x+Vector(c) for x in v]
    return mk("b",v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat)
def both(ob):  # thin paper: give thickness
    m=ob.modifiers.new("s","SOLIDIFY"); m.thickness=.03; return ob
def save(name):
    for ob in bpy.context.collection.objects: ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,name+".glb"),export_format="GLB",export_apply=True,export_yup=True)
    print("SAVED",name)
R=lambda a,ax: Matrix.Rotation(math.radians(a),3,ax)

# ---- the comma: a round head and a tail that curls under and back
reset()
path=[(0,0,.78,.36),(0,.03,.52,.34),(0,.10,.32,.255),(0,.13,.16,.17),(0,.08,.04,.10),(0,-.04,-.03,.045),(0,-.13,-.05,.012)]
def cr(a,b,c,d,t): return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)
P=[]
for i in range(len(path)-1):
    q=[path[max(0,i-1)],path[i],path[i+1],path[min(len(path)-1,i+2)]]
    for k in range(6): P.append([cr(*[z[j] for z in q],k/6) for j in range(4)])
P.append(list(path[-1]))
n=24; v=[];f=[]
cap=[(math.sin(a)*.36,.78+math.cos(a)*.36) for a in [math.radians(x) for x in (6,20,35,50,65,80)]]
for r,z in cap:
    for i in range(n): a=2*math.pi*i/n; v.append((r*math.cos(a),r*math.sin(a),z))
for (x,y,z,r) in P:
    for i in range(n): a=2*math.pi*i/n; v.append((x+max(r,.01)*math.cos(a),y+max(r,.01)*math.sin(a),z))
rows=len(cap)+len(P)
for j in range(rows-1):
    for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
f.append(tuple(range(n)));f.append(tuple((rows-1)*n+i for i in range(n)))
mk("body",v,f,"ink",True)
for sx in(-1,1):
    lathe([(.012,-.012),(.05,0),(.058,.02),(.045,.045),(.01,.055)],14,"white",True,(sx*.125,-.325,.86),R(90,'X')@Matrix.Diagonal((1,1.5,1)))
save("comma")

# ---- falling ink drop
reset(); lathe([(.01,.62),(.05,.5),(.12,.34),(.22,.16),(.28,0),(.26,-.13),(.17,-.24),(.02,-.29)],18,"accent"); save("drop")
# ---- nib checkpoint: a pen nib planted in the page, with a pennant
reset()
lathe([(.02,0),(.05,.3),(.05,1.9),(.02,2.0)],10,"ink")
mk("nib",[(-.0,0,0),(.2,0,.5),(.14,0,.85),(-.14,0,.85),(-.2,0,.5),(0,-.07,.5)],[(0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5),(0,4,3,2,1)],"accent"); save("nib")
reset(); both(mk("pen",[(0,0,.0),(1.0,.06,-.26),(0,0,-.52),(.5,-.05,-.26)],[(0,1,3),(1,2,3),(2,0,3)],"accent")); save("pennant")
# ---- the boat Perhaps
def hull(L,W,H,mat,mat2,sc=8):
    v=[];f=[]
    for i in range(sc+1):
        t=i/sc; y=-L/2+L*t; w=W/2*math.sin(math.pi*(.12+.80*t))**.7*(1 if t>.1 else .35); sh=H*(1+.35*(abs(t-.6)*1.6)**2)
        if i==0: w=.03
        v+=[(-w,y,sh),(-w*.62,y,H*.28),(0,y+(.25 if i==0 else 0),0),(w*.62,y,H*.28),(w,y,sh)]
    for i in range(sc):
        for k in range(4): f.append((i*5+k,i*5+k+1,(i+1)*5+k+1,(i+1)*5+k))
    f.append(tuple(sc*5+k for k in range(5)))
    o=mk("hull",v,f,mat); m=o.modifiers.new("s","SOLIDIFY"); m.thickness=.09
    d=[];df=[]
    for i in range(sc+1):
        a=v[i*5];b=v[i*5+4]; d+=[(a[0]*.86,a[1],a[2]*.72),(b[0]*.86,b[1],b[2]*.72)]
    for i in range(sc): df.append((i*2,i*2+1,i*2+3,i*2+2))
    mk("deck",d,df,mat2)
reset(); hull(5,1.9,.9,"red","wood")
box((0,-.3,.86),(1.5,.35,.08),"wood"); box((0,1.2,.86),(1.5,.35,.08),"wood")
box((0,2.6,.95),(.34,.42,.6),"ink"); box((0,2.72,.35),(.12,.16,.9),"ink")
lathe([(.05,.6),(.05,3.0),(.02,3.05)],8,"wood",True,(0,-1.1,0)); both(mk("sail",[(0,-1.02,2.95),(0,-1.0,1.1),(.12,1.0,1.15)],[(0,1,2)],"paper"))
save("perhaps")
# ---- ferry (deck is unit sized: top at z=0, 1x1, scaled by the game)
reset()
v=[(-.5,-.42,0),(0,-.62,0),(.5,-.42,0),(.5,.42,0),(0,.62,0),(-.5,.42,0),(-.38,-.36,-1),(0,-.48,-1),(.38,-.36,-1),(.38,.36,-1),(0,.48,-1),(-.38,.36,-1)]
mk("h",v,[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]+[(0,1,2,3,4,5),(6,7,8,9,10,11)],"accent"); save("ferryhull")
# ---- origami boat, gull
reset()
both(mk("pb",[(-.0,-1.5,.75),(0,1.5,.75),(-.5,0,.15),(.5,0,.15),(-.55,0,.75),(.55,0,.75),(0,0,1.45),(0,-.75,0),(0,.75,0)],[(0,7,2,4),(0,7,3,5),(1,8,2,4),(1,8,3,5),(7,2,8,3),(4,6,0),(5,6,0),(4,6,1),(5,6,1)],"paper")); save("paperboat")
reset(); both(mk("g",[(0,-.6,.05),(0,.7,.0),(-1.2,.25,.42),(1.2,.25,.42),(0,0,.16),(0,.1,-.14)],[(0,2,4),(4,2,1),(0,4,3),(4,1,3),(0,5,2),(0,3,5)],"white")); save("gull")
# ---- folded hill
random.seed(4)
for k in range(3):
    reset(); n=9+k; v=[(0,0,1)]; 
    for ring,(r,z) in enumerate([(.38,.62),(.72,.3),(1.05,0)]):
        for i in range(n):
            a=2*math.pi*(i+ring*.5)/n; rr=r*random.uniform(.8,1.15); v.append((rr*math.cos(a),rr*math.sin(a),z*random.uniform(.8,1.2) if z else 0))
    f=[(0,1+i,1+(i+1)%n) for i in range(n)]
    for ring in range(2):
        A=1+ring*n;B=A+n
        for i in range(n): f+= [(A+i,B+i,A+(i+1)%n),(A+(i+1)%n,B+i,B+(i+1)%n)]
    mk("hill",v,f,"paper" if k<2 else "shade"); save("hill%d"%k)
# ---- house, lighthouse, tree
reset(); box((0,0,.9),(2,2.4,1.8),"paper")
mk("roof",[(-1.25,-1.45,1.75),(1.25,-1.45,1.75),(1.25,1.45,1.75),(-1.25,1.45,1.75),(0,-1.45,2.9),(0,1.45,2.9)],[(0,1,4),(2,3,5),(0,4,5,3),(1,2,5,4),(0,3,2,1)],"accent")
box((0,-1.21,.55),(.5,.06,1.1),"ink"); box((.62,-1.21,1.1),(.4,.06,.45),"white"); box((-.62,-1.21,1.1),(.4,.06,.45),"white"); box((.6,.6,2.7),(.35,.35,.9),"shade"); save("house")
reset(); lathe([(1.3,0),(1.15,2),(1.0,4)],14,"paper",False); lathe([(1.0,4),(.92,5.4)],14,"red",False); lathe([(.92,5.4),(.8,7.4)],14,"paper",False)
lathe([(1.15,7.4),(1.15,7.6)],14,"ink",False); lathe([(.55,7.6),(.55,8.6)],10,"white",False); lathe([(.85,8.6),(.05,9.5)],10,"red",False); save("lighthouse")
reset(); lathe([(.09,0),(.06,.9)],7,"ink",False)
for z,r in((.6,.75),(1.15,.6),(1.7,.42)): lathe([(r,z),(.03,z+.85)],7,"accent",False,(0,0,0),R(z*90,'Z'))
save("tree")
# ---- giant stationery
reset(); lathe([(.02,0),(.16,.9),(.34,1.5)],20,"shade"); lathe([(.36,1.5),(.44,2.6),(.5,3.4),(.5,7.6),(.44,8.4),(.1,8.8)],20,"ink"); lathe([(.53,3.35),(.53,3.6)],20,"accent"); lathe([(.53,6.2),(.53,6.4)],20,"accent"); save("pen")
reset(); lathe([(.02,0),(.06,.18)],6,"ink",False); lathe([(.06,.18),(.42,1.2)],12,"wood",False); lathe([(.42,1.2),(.42,8)],6,"accent",False); lathe([(.44,8),(.44,8.5)],12,"shade"); lathe([(.42,8.5),(.42,9.1),(.3,9.25)],12,"red"); save("pencil")
reset(); lathe([(1.5,0),(1.6,.15),(1.6,1.5),(1.35,1.85),(.75,2.0),(.7,2.3),(.88,2.35),(.88,2.6),(.62,2.62),(.6,2.2)],8,"shade",False); lathe([(1.3,2.0),(.0,2.02)],8,"ink",False,(0,0,.18)); save("inkwell")
reset(); both(mk("env",[(-1.6,0,0),(1.6,0,0),(1.6,0,2),(-1.6,0,2),(0,-.1,.95)],[(0,1,4),(1,2,4),(0,4,3),(3,4,2),(0,3,2,1)],"white")); lathe([(.22,0),(.24,.05),(.18,.1)],14,"red",True,(0,-.1,1.0),R(90,'X')); save("envelope")
reset()
lathe([(.38,0),(.32,.2),(.26,.4),(.26,1.0),(.42,1.1),(.42,1.3),(.3,1.38)],14,"ink")
for z in(.5,.64,.78): 
    lathe([(.3,z-.07),(.37,z),(.3,z+.07)],14,"wood")
save("bollard")
reset(); box((0,0,0),(1,1,1),"white"); save("stamp")
# mailbox / bulldog clip / crumpled ball
reset(); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
for q in bm.verts: q.co*=random.uniform(.72,1.12)
me=bpy.data.meshes.new("c"); bm.to_mesh(me); me.materials.append(bpy.data.materials["paper"]); bpy.context.collection.objects.link(bpy.data.objects.new("c",me)); save("crumple")
reset(); box((0,0,1.1),(.14,.14,2.2),"ink"); lathe([(.05,2.1),(.3,2.2),(.3,2.62),(.36,2.66),(.05,2.95)],6,"accent",False); lathe([(.2,2.24),(.2,2.6)],6,"white",False); save("lamp")

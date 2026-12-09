# Ground dressing generator for L_DrownedGrove.
#
# Run through the Unreal MCP server: ProgrammaticToolset.execute_tool_script
# (paste this file as the `script` argument, with the editor open on L_DrownedGrove).
# It deletes every actor labelled "Dress_*" and rebuilds one dressing actor per
# ground section (folder "Dressing"): instanced rocks, moss, grass, roots, reeds,
# cave mushrooms/stalagmites and swamp-log bark/fungus. All instances have
# NoCollision, so gameplay is unaffected. Output is deterministic per section seed;
# change a seed in SECTIONS to reroll one section.
#
# IMPORTANT: afterwards run Tools/dress_ground_cleanup.py as a separate script call.
# The editor appends one stray identity instance (drawn at each dressing actor's
# origin) to every freshly created instanced component after this script returns.
import json, math
P='editor_toolset.toolsets.'
def T(n, **kw):
    return execute_tool(P+n, json.dumps(kw))['returnValue']
def SETP(o, d):
    return T('object.ObjectTools.set_properties', instance=o, values=json.dumps(d))

class R:
    def __init__(s, seed): s.v = (seed * 2654435761) % 4294967296 or 1
    def f(s):
        s.v = (1664525 * s.v + 1013904223) % 4294967296
        return s.v / 4294967296.0
    def u(s, a, b): return a + (b - a) * s.f()
    def i(s, a, b): return int(math.floor(s.u(a, b + 1 - 1e-9)))
    def ch(s, p): return s.f() < p

def mat(loc, rot, sc):
    p,y,r=[math.radians(v) for v in rot]
    SP,CP,SY,CY,SR,CR=math.sin(p),math.cos(p),math.sin(y),math.cos(y),math.sin(r),math.cos(r)
    X=(CP*CY, CP*SY, SP); Yv=(SR*SP*CY-CR*SY, SR*SP*SY+CR*CY, -SR*CP); Z=(-(CR*SP*CY+SR*SY), CY*SR-CR*SP*SY, CR*CP)
    pl=lambda v,s:{'x':v[0]*s,'y':v[1]*s,'z':v[2]*s,'w':0}
    return {'transform':{'xPlane':pl(X,sc[0]),'yPlane':pl(Yv,sc[1]),'zPlane':pl(Z,sc[2]),'wPlane':{'x':loc[0],'y':loc[1],'z':loc[2],'w':1}}}

def seg(p1, p2, radius):
    d=[p2[i]-p1[i] for i in range(3)]
    L=math.sqrt(sum(x*x for x in d)) or 1.0; d=[x/L for x in d]
    s=math.sqrt(d[0]**2+d[1]**2)
    pitch=math.degrees(math.atan2(-s, d[2]))
    yaw=math.degrees(math.atan2(d[1], d[0])) if s>1e-6 else 0
    c=[(p1[i]+p2[i])/2 for i in range(3)]
    return (c,(pitch,yaw,0),(radius/50.0,radius/50.0,L/100.0))

SPH='/Engine/BasicShapes/Sphere.Sphere'; CYL='/Engine/BasicShapes/Cylinder.Cylinder'
CUB='/Engine/BasicShapes/Cube.Cube'; CON='/Engine/BasicShapes/Cone.Cone'
def MI(n): return '/Game/DrownedGrove/Materials/%s.%s'%(n,n)
LAYERS = {  # name: (mesh, material, cast shadow)
 'Rocks':(SPH,MI('MI_DressRock'),True), 'RocksAngular':(CUB,MI('MI_DressRock'),True),
 'Spires':(CON,MI('MI_DressRock'),True), 'Pebbles':(SPH,MI('MI_DressPebble'),False),
 'Moss':(SPH,MI('MI_DressMoss'),True), 'Grass':(CON,MI('MI_DressGrass'),True),
 'Roots':(CYL,MI('MI_DressRoot'),True), 'Bark':(CYL,MI('MI_DressBark'),True),
 'Reeds':(CYL,MI('MI_Reeds'),True), 'Cattails':(SPH,MI('MI_Cattail'),True),
 'MushStems':(CYL,MI('MI_Root'),False), 'MushCaps':(SPH,MI('MI_Mushroom'),False),
 'Fungus':(CYL,MI('MI_Fungus'),False),
}

def hang(L, r, x, y, z0, total, n, rad, dirx=0.0):
    p=(x,y,z0)
    for k in range(n):
        q=(p[0]+dirx*r.u(0,8)+r.u(-7,7), p[1]+r.u(-5,5), p[2]-total/n*r.u(0.75,1.25))
        L['Roots'].append(seg(p,q,rad*(1-0.25*k)))
        p=q

def reeds(L, r, x, y, z0, hmin, hmax, n):
    for k in range(n):
        h=r.u(hmin,hmax); rad=r.u(0.55,1.1)
        bx=x+r.u(-12,12); by=y+r.u(-10,10)
        tp=r.u(-9,9); tr=r.u(-9,9)
        L['Reeds'].append(((bx,by,z0+h/2),(tp,r.u(0,360),tr),(rad/50,rad/50,h/100)))
        if h>70 and r.ch(0.45):
            # approximate tip position of the tilted reed
            ox=-math.sin(math.radians(tp))*h*0.42; oy=math.sin(math.radians(tr))*h*0.42
            L['Cattails'].append(((bx+ox,by+oy,z0+h*0.84),(tp,0,tr),(0.032,0.032,0.12)))

def ground(L, r, kind, x0, x1, cave=False, shore=False, edge_start=False, edge_end=False):
    rock = kind=='rock'
    length=x1-x0
    # front lip moss: big soft clumps overhanging the edge
    x=x0+r.u(5,20)
    while x<x1-12:
        if not (cave and r.ch(0.4)):
            L['Moss'].append(((x,r.u(118,134),r.u(-6,1)),(r.u(-6,6),r.u(-20,20),r.u(-10,10)),(r.u(.35,.9),r.u(.22,.38),r.u(.12,.22))))
        x+=r.u(22,45)
    # grass fringe drooping over the front lip (kept <18cm so it never hides the kid's feet)
    x=x0+r.u(5,25)
    while x<x1-10:
        if r.ch(0.3 if cave else 0.8):
            for b in range(r.i(3,6)):
                h=r.u(12,20); rad=r.u(1.0,2.0); roll=r.u(25,65); pitch=r.u(-20,20)
                bx=x+r.u(-8,8); by=r.u(118,130)
                cy=by+math.sin(math.radians(roll))*h/2; cz=math.cos(math.radians(roll))*h/2-1
                L['Grass'].append(((bx,cy,cz),(pitch,0,roll),(rad/50,rad*0.45/50,h/100)))
        x+=r.u(15,35)
    # lip rocks: irregular clusters, some breaking the top silhouette
    x=x0+r.u(10,80)
    while x<x1-20:
        for k in range(r.i(1,3)):
            rx=x+r.u(-25,25); rz=r.u(-55,0) if k else r.u(-20,2)
            if rock and r.ch(0.55):
                s=r.u(20,65)
                L['RocksAngular'].append(((rx,r.u(116,130),rz),(r.u(-25,25),r.u(-45,45),r.u(-25,25)),(s/100*r.u(.8,1.5),s/100*r.u(.6,1),s/100*r.u(.5,.9))))
            else:
                L['Rocks'].append(((rx,r.u(116,130),rz),(r.u(-25,25),r.u(-40,40),r.u(-25,25)),(r.u(.2,.8),r.u(.22,.4),r.u(.15,.42))))
        x+=r.u(80,220)
    # moss beards hanging down the face
    for k in range(int(length/110)):
        L['Moss'].append(((r.u(x0+10,x1-10),131,r.u(-14,-32)),(0,r.u(-10,10),0),(r.u(.12,.28),.05,r.u(.16,.36))))
    # a few stones set into the face (sparse, varied)
    zmax = 600 if rock else 340
    for k in range(int(length/(70 if rock else 140))):
        fx=r.u(x0+15,x1-15); fz=-r.u(40,zmax)
        if rock and r.ch(0.6):
            s=r.u(25,90)
            L['RocksAngular'].append(((fx,r.u(124,129),fz),(r.u(-30,30),r.u(-20,20),r.u(-30,30)),(s/100*r.u(.8,1.6),r.u(.1,.16),s/100*r.u(.4,1))))
        else:
            s=r.u(8,45)
            L['Rocks'].append(((fx,r.u(127,131),fz),(r.u(-30,30),0,r.u(-30,30)),(s/100,r.u(.06,.12),s/100*r.u(.4,.9))))
    # hanging roots over the front edge
    for k in range(int(length/220)+1):
        hang(L, r, r.u(x0+20,x1-20), r.u(128,133), -2, r.u(60,170), 3, r.u(1.4,2.8))
    # pebbles on top
    for k in range(int(length/32)):
        s=r.u(3,9)
        L['Pebbles'].append(((r.u(x0+5,x1-5),r.u(-125,125),0.4),(0,r.u(0,360),0),(s/100,s/100*r.u(.6,1),s/100*r.u(.35,.6))))
    # back boulders
    x=x0+r.u(20,120)
    while x<x1-30:
        if rock and r.ch(0.5):
            s=r.u(60,160)
            L['RocksAngular'].append(((x,r.u(-150,-110),r.u(-20,5)),(r.u(-18,18),r.u(-60,60),r.u(-18,18)),(s/100*r.u(.8,1.4),s/100*r.u(.6,1),s/100*r.u(.5,1))))
        else:
            L['Rocks'].append(((x,r.u(-142,-100),r.u(-15,0)),(r.u(-12,12),r.u(0,360),r.u(-12,12)),(r.u(.5,1.3),r.u(.4,.8),r.u(.3,.85))))
        x+=r.u(110,250)
    # grass tufts: short in front of the path, taller behind
    dens = 0.3 if cave else (0.55 if rock else 1.0)
    for (ymin,ymax,hmin,hmax,step) in ((70,118,9,18,(30,80)),(-125,-55,16,40,(25,60))):
        x=x0+r.u(5,40)
        while x<x1-8:
            if r.ch(dens):
                cy=r.u(ymin,ymax)
                for b in range(r.i(3,7)):
                    h=r.u(hmin,hmax); rad=r.u(1.0,2.1)
                    L['Grass'].append(((x+r.u(-7,7),cy+r.u(-5,5),h/2-1.5),(r.u(-24,24),r.u(0,360),r.u(-24,24)),(rad/50,rad*0.45/50,h/100)))
            x+=r.u(*step)
    if cave:
        x=x0+r.u(30,150)
        while x<x1-40:
            rr=r.u(12,30); h=r.u(40,140)
            L['Spires'].append(((x,r.u(-145,-110),h/2-10),(r.u(-6,6),0,r.u(-6,6)),(rr/50,rr/50,h/100)))
            x+=r.u(120,260)
        x=x0+r.u(60,200)
        while x<x1-30:
            front = r.ch(0.25)
            cy = r.u(85,112) if front else r.u(-118,-70)
            for k in range(r.i(2,4)):
                h=r.u(5,18) if not front else r.u(4,9); rad=r.u(0.8,2.0)
                mx=x+r.u(-10,10); my=cy+r.u(-8,8)
                L['MushStems'].append(((mx,my,h/2),(r.u(-8,8),0,r.u(-8,8)),(rad/50,rad/50,h/100)))
                c=r.u(6,16) if not front else r.u(4,8)
                L['MushCaps'].append(((mx,my,h),(0,0,0),(c/100,c/100,c/100*r.u(.35,.5))))
            x+=r.u(150,320)
    if shore:
        # reeds at the water's edge and out in the water
        x=80
        while x<250:
            reeds(L, r, x, r.u(-128,-70), 0, 50, 150, r.i(3,6))
            if r.ch(0.6): reeds(L, r, x, r.u(118,140), 0, 25, 60, r.i(2,4))
            x+=r.u(25,55)
        x=260
        while x<720:
            reeds(L, r, x, r.u(-260,-120), -75, 90, 190, r.i(3,7))
            if r.ch(0.35): reeds(L, r, x, r.u(150,230), -75, 70, 130, r.i(2,4))
            x+=r.u(50,120)
    # roots dangling over pit / chasm edges
    if edge_end:
        for k in range(r.i(5,8)):
            hang(L, r, x1+r.u(1,5), r.u(-110,125), -2, r.u(90,320 if rock else 220), r.i(3,4), r.u(1.2,3.0), 1.0)
    if edge_start:
        for k in range(r.i(5,8)):
            hang(L, r, x0-r.u(1,5), r.u(-110,125), -2, r.u(90,320 if rock else 220), r.i(3,4), r.u(1.2,3.0), -1.0)

def swamplog(L, r, x0, x1):
    Rad=120.0; zc=-120.0
    def surf(th, rad=Rad):
        t=math.radians(th); return (rad*math.sin(t), zc+rad*math.cos(t))
    length=x1-x0
    # bark ridges along the log
    for k in range(int(length/45)):
        th = r.u(-85,-14) if r.ch(0.5) else r.u(14,85)
        y,z=surf(th, Rad-1.5); x=r.u(x0+40,x1-40); ln=r.u(120,380); rad=r.u(2.5,5.5)
        L['Bark'].append(((x,y,z),(-90,0,0),(rad/50,rad/50,ln/100)))
    # moss patches mostly on the back-top
    for k in range(int(length/60)):
        th = r.u(-72,-14) if r.ch(0.8) else r.u(14,50)
        y,z=surf(th, Rad-1); x=r.u(x0+30,x1-30)
        L['Moss'].append(((x,y,z),(0,r.u(-12,12),th),(r.u(.3,.8),r.u(.2,.4),r.u(.06,.12))))
    # bracket fungus shelves on the camera-facing side
    for k in range(int(length/320)):
        x=r.u(x0+80,x1-80); th=r.u(52,80)
        for j in range(r.i(2,4)):
            t2=th+j*r.u(5,9); y,z=surf(t2, Rad-2); rr=r.u(5,12)
            L['Fungus'].append(((x+r.u(-12,12),y+rr*0.35,z),(r.u(-6,6),0,r.u(-8,0)),(rr/50,rr/50,0.022)))
    # broken branch stubs
    for k in range(5):
        th = r.u(-55,-25) if r.ch(0.6) else r.u(30,55)
        y,z=surf(th, Rad-6); x=r.u(x0+250,x1-250)
        n=(0,math.sin(math.radians(th)),math.cos(math.radians(th)))
        out=r.u(28,50); p1=(x+r.u(-15,15), y+n[1]*out, z+n[2]*out+r.u(8,22))
        rad=r.u(6,10)
        L['Bark'].append(seg((x,y,z),p1,rad))
        p2=(p1[0]+r.u(-20,20), p1[1]+n[1]*r.u(10,20), p1[2]+r.u(10,25))
        L['Bark'].append(seg(p1,p2,rad*0.5))
    # reeds in the water on both sides
    x=x0+r.u(20,80)
    while x<x1:
        if r.ch(0.8): reeds(L, r, x, r.u(-240,-140), -75, 80, 190, r.i(3,7))
        if r.ch(0.45): reeds(L, r, x, r.u(140,220), -75, 50, 95, r.i(2,5))
        x+=r.u(80,200)

SECTIONS = [
 ('Dress_StartShore', 'mud',  -900,  250, 11, dict(shore=True)),
 ('Dress_CaveFloorA', 'mud',  3250, 4700, 23, dict(cave=True, edge_end=True)),
 ('Dress_CaveFloorB', 'mud',  5700, 7300, 37, dict(cave=True, edge_start=True)),
 ('Dress_SwampLog',   'log',  7225, 11075, 67, {}),
 ('Dress_LedgeA',     'rock', 10950, 12520, 41, dict(edge_end=True)),
 ('Dress_LedgeB',     'rock', 13300, 15700, 53, dict(edge_start=True)),
]

def run():
    # idempotent: clear previous dressing
    for a in T('scene.SceneTools.find_actors', name='Dress_', tag='', collision_channels=[]):
        T('scene.SceneTools.remove_from_scene', actor=a)
    report={}
    for (label, kind, x0, x1, seed, opts) in SECTIONS:
        r=R(seed); L={k:[] for k in LAYERS}
        if kind=='log': swamplog(L, r, x0, x1)
        else: ground(L, r, kind, x0, x1, **opts)
        a=T('scene.SceneTools.add_to_scene_from_class', actor_type={'refPath':'/Script/Engine.Actor'}, name=label, xform={'location':{'x':x0,'y':0,'z':0}})
        T('actor.ActorTools.set_label', actor=a, label=label)
        T('scene.SceneTools.set_actor_folder', actor=a, folder_path='Dressing')
        counts={}
        for name,(mesh,mtl,shadow) in LAYERS.items():
            inst=L[name]
            if not inst: continue
            c=T('actor.ActorTools.add_component', owner=a, component_type={'refPath':'/Script/Engine.InstancedStaticMeshComponent'}, name=name)
            data=[mat((p[0]-x0,p[1],p[2]),rot,sc) for (p,rot,sc) in inst]
            SETP(c, {'StaticMesh':mesh,'OverrideMaterials':[mtl],'CastShadow':shadow,
                     'BodyInstance':{'collisionProfileName':'NoCollision','collisionEnabled':'NoCollision'},
                     'PerInstanceSMData':data})
            counts[name]=len(inst)
        report[label]=counts
    return report

# Rebuilds Chapter I "The Drowned Shore" (L_Ch1_Shore) to the design in Docs/Story.md.
#
# Run through the Unreal MCP server: ProgrammaticToolset.execute_tool_script, with
# L_Ch1_Shore loaded. Run it TWICE, as two separate calls:
#   1. with MODE='build'   - deletes and recreates everything
#   2. with MODE='reapply' - only re-sets the instance data of the Dress_Env_* actors.
# The editor drops one instance from every newly created instanced component once the
# creating script returns; the second pass restores them (the data is deterministic).
#
# What it does
#  - creates the extra material instances it needs (MI_WetWood, MI_Silhouette, ...)
#  - extends the walkable shore west to x=-3800 and moves the start there
#  - builds the playable rooms: upturned boat, mud bank + fallen trunk, the net hut
#    (crate puzzle), the Netkeeper beach with hiding spots, the rock step + lever ledge
#  - builds one continuous 3D world around the path, in depth layers, replacing the
#    flat painted backdrop: foreground silhouettes, mud banks running into the water,
#    stilt huts, pier pilings, dead trees, a drowned forest, a sunken church tower,
#    a distant stilt village with one light, far hills, a moon, and the lake surface
#  - every decorative instance has no collision; actors are labelled Env_* / Dress_Env_*
# It is idempotent: it deletes the Env_* / Dress_Env_* actors it made before rebuilding.
import json, math
MODE='build'   # 'build' or 'reapply' (see above)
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
def box(c, size, rot=(0,0,0)):
    return (c, rot, (size[0]/100.0, size[1]/100.0, size[2]/100.0))

SPH='/Engine/BasicShapes/Sphere.Sphere'; CYL='/Engine/BasicShapes/Cylinder.Cylinder'
CUB='/Engine/BasicShapes/Cube.Cube'; CON='/Engine/BasicShapes/Cone.Cone'; PLN='/Engine/BasicShapes/Plane.Plane'
def MI(n): return '/Game/DrownedGrove/Materials/%s.%s'%(n,n)
MAPS='/Game/DrownedGrove/Blueprints/'

# ---------------------------------------------------------------- materials
NEW_MI = {  # name: (rgb, roughness, glow)
 'MI_WetWood':      ((0.085,0.062,0.042), 0.55, 0.0),
 'MI_DarkWood':     ((0.030,0.025,0.020), 0.80, 0.0),
 'MI_Net':          ((0.060,0.062,0.050), 0.90, 0.0),
 'MI_Barrel':       ((0.075,0.048,0.030), 0.60, 0.0),
 'MI_Shoe':         ((0.300,0.045,0.035), 0.50, 0.0),
 'MI_Cloth':        ((0.030,0.036,0.034), 0.90, 0.0),
 'MI_SilhouetteMid':((0.024,0.027,0.034), 0.95, 0.0),
 'MI_Silhouette':   ((0.010,0.012,0.018), 1.00, 0.0),
 'MI_HutLamp':      ((1.000,0.550,0.200), 0.50, 22.0),
 'MI_FarLight':     ((1.000,0.600,0.250), 0.50, 60.0),
 'MI_KeeperEye':    ((0.700,1.000,0.850), 0.50, 45.0),
}
def make_materials():
    made=[]
    tmpl=json.loads(T('object.ObjectTools.get_properties', instance={'refPath':MI('MI_Ember')}, properties=['ScalarParameterValues','VectorParameterValues']))
    for name,(rgb,rough,glow) in NEW_MI.items():
        path='/Game/DrownedGrove/Materials/'+name
        if not T('asset.AssetTools.exists', path=path):
            T('asset.AssetTools.duplicate', path='/Game/DrownedGrove/Materials/MI_Ember', new_path=path)
            made.append(name)
        sc=[]
        for e in tmpl['ScalarParameterValues']:
            e=dict(e); n=e['parameterInfo']['name']
            e['parameterValue']={'Roughness':rough,'Metallic':0.0,'Glow':glow}.get(n, e['parameterValue'])
            sc.append(e)
        vc=[]
        for e in tmpl['VectorParameterValues']:
            e=dict(e); e['parameterValue']={'r':rgb[0],'g':rgb[1],'b':rgb[2],'a':1}; vc.append(e)
        SETP({'refPath':MI(name)}, {'ScalarParameterValues':sc,'VectorParameterValues':vc})
    return made

# ---------------------------------------------------------------- helpers
def find(label):
    for a in T('scene.SceneTools.find_actors', name=label, tag='', collision_channels=[]):
        if T('actor.ActorTools.get_label', actor=a)==label: return a
    return None

def place(label, asset, loc, rot=(0,0,0), scale=(1,1,1), folder='Env'):
    a=T('scene.SceneTools.add_to_scene_from_asset', asset_path=asset, name=label,
        xform={'location':{'x':loc[0],'y':loc[1],'z':loc[2]},'rotation':{'pitch':rot[0],'yaw':rot[1],'roll':rot[2]},'scale':{'x':scale[0],'y':scale[1],'z':scale[2]}})
    T('actor.ActorTools.set_label', actor=a, label=label)
    T('scene.SceneTools.set_actor_folder', actor=a, folder_path=folder)
    return a

def solid(label, mesh, center, size, mtl, rot=(0,0,0), collide=True):
    """A static-mesh actor (cube/cylinder) sized in world units, with or without collision."""
    a=place(label, mesh.split('.')[0], center, rot, (size[0]/100.0,size[1]/100.0,size[2]/100.0))
    for c in T('actor.ActorTools.get_components', actor=a):
        d={'OverrideMaterials':[mtl]}
        if not collide: d['BodyInstance']={'collisionProfileName':'NoCollision','collisionEnabled':'NoCollision'}
        try: SETP(c, d)
        except Exception: pass
    return a

def light(label, loc, color, intensity, radius, shadows=False):
    a=T('scene.SceneTools.add_to_scene_from_class', actor_type={'refPath':'/Script/Engine.PointLight'}, name=label,
        xform={'location':{'x':loc[0],'y':loc[1],'z':loc[2]}})
    T('actor.ActorTools.set_label', actor=a, label=label)
    T('scene.SceneTools.set_actor_folder', actor=a, folder_path='Env')
    for c in T('actor.ActorTools.get_components', actor=a):
        if 'LightComponent' in c['refPath']:
            SETP(c, {'Intensity':intensity,'LightColor':{'r':color[0],'g':color[1],'b':color[2],'a':255},
                     'AttenuationRadius':radius,'CastShadows':shadows})
    return a

def ism_actor(label, x0, layers, data, tags=None):
    """One actor holding an InstancedStaticMeshComponent per non-empty layer."""
    if MODE=='reapply':
        a=find(label); n={}
        for name in layers:
            inst=data.get(name) or []
            if not inst: continue
            SETP({'refPath':a['refPath']+'.'+name}, {'PerInstanceSMData':[mat((p[0]-x0,p[1],p[2]),rot,sc) for (p,rot,sc) in inst]})
            n[name]=len(inst)
        return n
    a=T('scene.SceneTools.add_to_scene_from_class', actor_type={'refPath':'/Script/Engine.Actor'}, name=label,
        xform={'location':{'x':x0,'y':0,'z':0}})
    T('actor.ActorTools.set_label', actor=a, label=label)
    T('scene.SceneTools.set_actor_folder', actor=a, folder_path='Env')
    if tags: SETP(a, {'Tags':tags})
    n={}
    for name,(mesh,mtl,shadow) in layers.items():
        inst=data.get(name) or []
        if not inst: continue
        c=T('actor.ActorTools.add_component', owner=a, component_type={'refPath':'/Script/Engine.InstancedStaticMeshComponent'}, name=name)
        SETP(c, {'StaticMesh':mesh,'OverrideMaterials':[mtl],'CastShadow':shadow,
                 'BodyInstance':{'collisionProfileName':'NoCollision','collisionEnabled':'NoCollision'},
                 'PerInstanceSMData':[mat((p[0]-x0,p[1],p[2]),rot,sc) for (p,rot,sc) in inst]})
        n[name]=len(inst)
    return n

# ---------------------------------------------------------------- generators
def tree(L, r, layer, x, y, h, rad, z0=-120.0, twig_layer=None):
    """Dead tree: leaning tapered trunk in 3 segments plus forked bare branches."""
    twig_layer = twig_layer or layer
    lean=(r.u(-0.12,0.12), r.u(-0.06,0.06))
    pts=[(x,y,z0)]
    for k in range(3):
        px,py,pz=pts[-1]
        pts.append((px+lean[0]*h/3+r.u(-15,15), py+lean[1]*h/3, pz+h/3))
    for k in range(3):
        L[layer].append(seg(pts[k], pts[k+1], rad*(1.0-0.28*k)))
    for b in range(r.i(3,6)):
        t=r.u(0.45,0.95); k=min(2,int(t*3))
        base=[pts[k][i]+(pts[k+1][i]-pts[k][i])*(t*3-k) for i in range(3)]
        ang=r.u(0,2*math.pi); out=r.u(0.18,0.35)*h
        tip=(base[0]+math.cos(ang)*out, base[1]+math.sin(ang)*out*0.5, base[2]+r.u(0.08,0.3)*h)
        br=rad*r.u(0.22,0.38)
        L[layer].append(seg(base, tip, br))
        for j in range(r.i(1,3)):
            a2=ang+r.u(-0.9,0.9); o2=out*r.u(0.3,0.55)
            t2=(tip[0]+math.cos(a2)*o2, tip[1]+math.sin(a2)*o2*0.5, tip[2]+r.u(-0.05,0.18)*h)
            L[twig_layer].append(seg(tip, t2, br*0.45))

def stilt_hut(L, r, x, y, w, d, floorz, wall='HutWall', lit=False):
    """Half-drowned stilt hut: posts into the water, floor, walls, gable roof (sometimes broken)."""
    for sx in (-0.45,0.45):
        for sy in (-0.4,0.4):
            L['Posts'].append(seg((x+sx*w+r.u(-8,8), y+sy*d, -260), (x+sx*w, y+sy*d, floorz+r.u(0,30)), r.u(7,11)))
    L['Planks'].append(box((x,y,floorz-8),(w*1.08,d*1.1,16)))
    h=r.u(190,260)
    tilt=r.u(-4,4)
    L[wall].append(box((x,y,floorz+h/2),(w,d,h),(0,0,tilt*0.3)))
    rz=floorz+h; ang=r.u(28,38); half=d*0.62
    L['Roof'].append(box((x, y-half*0.45, rz+half*0.28),(w*1.15,half,12),(0,0,ang)))
    if r.ch(0.75):
        L['Roof'].append(box((x, y+half*0.45, rz+half*0.28),(w*1.15,half,12),(0,0,-ang)))
    else:   # caved-in front: a few hanging boards
        for k in range(3):
            L['Planks'].append(box((x+r.u(-w/3,w/3), y+half*0.5, rz-r.u(10,60)),(r.u(60,120),8,14),(r.u(-30,30),0,r.u(40,80))))
    if lit:
        L['Windows'].append(box((x+r.u(-w/4,w/4), y+d/2+1, floorz+h*0.55),(34,4,40)))
    # a ladder or ramp of planks down to the water
    if r.ch(0.5):
        for k in range(4):
            L['Planks'].append(box((x+w*0.55+k*18, y+d*0.2, floorz-30-k*45),(60,40,8),(0,0,0)))

def reeds(L, r, layer, x, y, z0, hmin, hmax, n):
    for k in range(n):
        h=r.u(hmin,hmax); rad=r.u(0.6,1.3)
        L[layer].append(((x+r.u(-14,14), y+r.u(-12,12), z0+h/2),(r.u(-10,10),r.u(0,360),r.u(-10,10)),(rad/50,rad/50,h/100)))

# ---------------------------------------------------------------- build
def build_playable(log):
    # --- remove props from the old layout
    for lab in ['ShoreCrate']:
        a=find(lab)
        if a: T('scene.SceneTools.remove_from_scene', actor=a)
    # --- extend the walkable shore west; move the start wall and the player start
    shore=find('StartShore')
    smat=json.loads(T('object.ObjectTools.get_properties', instance=T('actor.ActorTools.get_components', actor=shore)[0], properties=['OverrideMaterials']))['OverrideMaterials']
    moss=find('StartShoreMoss')
    mmat=json.loads(T('object.ObjectTools.get_properties', instance=T('actor.ActorTools.get_components', actor=moss)[0], properties=['OverrideMaterials']))['OverrideMaterials']
    solid('Env_ShoreWest', CUB, (-2350,0,-200), (2900,260,400), smat[0]['refPath'] if isinstance(smat[0],dict) else smat[0])
    solid('Env_ShoreWestMoss', CUB, (-2350,0,4), (2900,260,8), mmat[0]['refPath'] if isinstance(mmat[0],dict) else mmat[0], collide=False)
    w=find('WallStart')
    T('actor.ActorTools.set_actor_transform', actor=w, xform={'location':{'x':-3850,'y':0,'z':550}})
    ps=find('PlayerStart')
    T('actor.ActorTools.set_actor_transform', actor=ps, xform={'location':{'x':-3420,'y':0,'z':100}})
    kz=find('KillZone_Water')
    T('actor.ActorTools.set_actor_transform', actor=kz, xform={'location':{'x':3250,'y':0,'z':-170},'scale':{'x':156,'y':30,'z':1}})
    # --- mud banks so the ground runs back into the water and forward toward the camera
    solid('Env_MudBack', CUB, (-1800,-430,-62), (4100,600,100), MI('MI_Ground_Mud'), collide=False)
    solid('Env_MudBack2', CUB, (-1500,-900,-92), (3600,500,80), MI('MI_Ground_Mud'), rot=(0,0,-3), collide=False)
    solid('Env_MudFront', CUB, (-1800,265,-78), (4100,270,100), MI('MI_Ground_Mud'), collide=False)
    # --- room 2: the fallen trunk to jump over
    solid('Env_FallenTrunk', CYL, (-2950,0,36), (80,80,320), MI('MI_Bark'), rot=(0,0,90))
    # --- room 3: the net hut (floor at z=160, reached by pushing the crate to its skirt)
    solid('Env_HutFloor', CUB, (-2100,0,150), (500,300,20), MI('MI_WetWood'))
    solid('Env_HutSkirt', CUB, (-2345,0,75), (12,262,150), MI('MI_DarkWood'))
    light('Env_HutLamp', (-2040,40,390), (255,150,70), 60, 700, shadows=True)
    crate=place('HutCrate', MAPS+'Puzzle/BP_Crate', (-2650,0,2), folder='Puzzles')
    # --- room 4/5: rock step up to the lever ledge
    solid('Env_StepRock', CUB, (-955,0,40), (110,260,80), MI('MI_Ground_Rock'))
    # --- hiding spots on the Netkeeper beach + a checkpoint before it
    for i,x in enumerate([-1600,-1300,-1060]):
        place('KeeperHide%d'%(i+1), MAPS+'Puzzle/BP_HideSpot', (x,0,0), folder='Puzzles')
    cp=place('Checkpoint_Hut', MAPS+'BP_Checkpoint', (-1760,0,60), scale=(1,1,3), folder='Puzzles')
    log.append('playable ok')

def build_env(log):
    r=R(101)
    LAY = {
     'Posts':(CYL,MI('MI_DarkWood'),True), 'Planks':(CUB,MI('MI_WetWood'),True),
     'HutWall':(CUB,MI('MI_DarkWood'),True), 'Roof':(CUB,MI('MI_DarkWood'),True),
     'Windows':(CUB,MI('MI_HutLamp'),False),
     'Trees':(CYL,MI('MI_DeadTree'),True), 'Twigs':(CYL,MI('MI_DeadTree'),False),
     'Boats':(SPH,MI('MI_BoatWood'),True), 'Reeds':(CYL,MI('MI_Reeds'),False),
     'Rocks':(SPH,MI('MI_DressRock'),True),
    }
    # --- mid-ground (5-20 m behind the path): stilt huts, pilings, boats, dead trees
    M={k:[] for k in LAY}
    for (x,y,w,d,fz,lit) in [(-3250,-1150,380,300,120,False),(-2550,-1650,300,260,160,False),
                             (-1500,-1300,420,320,110,True),(-450,-1800,340,280,150,False),
                             (700,-1200,400,300,120,False),(1750,-1550,360,280,140,True),
                             (2800,-1250,420,320,120,False),(-4300,-1400,380,300,130,False)]:
        stilt_hut(M, r, x, y, w, d, fz, lit=lit)
    x=-4200
    while x<300:   # an old pier of rotting pilings behind the shore
        if r.ch(0.8):
            h=r.u(60,240); M['Posts'].append(seg((x,-600+r.u(-30,30),-200),(x+r.u(-15,15),-600,h),r.u(8,13)))
        x+=r.u(130,220)
    for (x,y,yaw) in [(-2900,-900,20),(-600,-1000,-15),(1300,-850,35),(2300,-1900,-25)]:
        M['Boats'].append(((x,y,-55),(r.u(-8,8),yaw,r.u(-15,15)),(2.4,1.0,0.6)))
    for k in range(5):
        tree(M, r, 'Trees', r.u(-4600,3800), r.u(-1000,-2300), r.u(500,950), r.u(18,34), twig_layer='Twigs')
    for k in range(40):
        reeds(M, r, 'Reeds', r.u(-4400,3500), r.u(-700,-1600), -60, 60, 200, r.i(4,9))
    for k in range(25):
        M['Rocks'].append(((r.u(-4200,300), r.u(-700,-1100), -60),(r.u(0,40),r.u(0,360),0),(r.u(0.6,1.8),r.u(0.5,1.2),r.u(0.3,0.7))))
    log.append(('mid', ism_actor('Dress_Env_Mid', 0, LAY, M)))

    # --- far (25-150 m): drowned forest, church tower, a distant village with one light, hills
    FL = {
     'Forest':(CYL,MI('MI_SilhouetteMid'),False), 'ForestFar':(CYL,MI('MI_Silhouette'),False),
     'Tower':(CUB,MI('MI_SilhouetteMid'),False), 'Spire':(CON,MI('MI_SilhouetteMid'),False),
     'Village':(CUB,MI('MI_Silhouette'),False), 'VillageLight':(CUB,MI('MI_FarLight'),False),
     'Hills':(SPH,MI('MI_Silhouette'),False), 'Moon':(SPH,MI('MI_Moon'),False),
    }
    F={k:[] for k in FL}
    for k in range(22):
        tree(F, r, 'Forest', r.u(-7000,6000), r.u(-3000,-4800), r.u(900,1700), r.u(26,46))
    for k in range(40):
        tree(F, r, 'ForestFar', r.u(-9000,8000), r.u(-4800,-7500), r.u(1300,2600), r.u(45,80))
    # the sunken church tower, leaning
    F['Tower'].append(box((900,-3700,300),(420,420,1500),(0,0,-6)))
    F['Tower'].append(box((900,-3700,1110),(470,470,60),(0,0,-6)))
    F['Spire'].append(((830,-3700,1420),(0,0,-6),(4.4,4.4,6.0)))
    # the distant stilt village, one window still lit
    for k,(x,w,h) in enumerate([(-2900,260,220),(-2500,320,260),(-2050,240,200),(-1700,300,240)]):
        F['Village'].append(box((x,-6400,h/2+120),(w,220,h)))
        F['Village'].append(box((x,-6400,h+150),(w*1.2,240,60),(0,0,0)))
        for sx in (-0.4,0.4): F['Village'].append(box((x+sx*w,-6400,-40),(16,16,320)))
    F['VillageLight'].append(box((-2500,-6285,250),(40,6,46)))
    for (x,w,h) in [(-8000,9000,1600),(-1500,8000,2200),(5500,9000,1700),(11000,8000,1500)]:
        F['Hills'].append(((x,-9500,-300),(0,0,0),(w/100,25,h/100)))
    F['Moon'].append(((-1800,-11000,2600),(0,0,0),(5.5,5.5,5.5)))
    log.append(('far', ism_actor('Dress_Env_Far', 0, FL, F, tags=['NoBackdrop'])))
    if MODE=='build': light('Env_VillageLight', (-2500,-6200,260), (255,160,80), 60000, 2500)

    # --- foreground silhouettes between the camera and the path (sparse, low)
    GL = {'ForeReeds':(CYL,MI('MI_Silhouette'),False), 'ForePosts':(CYL,MI('MI_Silhouette'),False),
          'ForeRope':(CYL,MI('MI_Silhouette'),False)}
    G={k:[] for k in GL}
    x=-4300
    while x<700:
        kind=r.f()
        y=r.u(380,620)
        if kind<0.55: reeds(G, r, 'ForeReeds', x, y, -60, 90, 210, r.i(5,10))
        elif kind<0.85:
            h=r.u(110,230); G['ForePosts'].append(seg((x,y,-80),(x+r.u(-25,25),y,h),r.u(9,14)))
            if r.ch(0.5):  # a sagging rope to the next post
                G['ForeRope'].append(seg((x,y,h-15),(x+180,y+r.u(-20,20),h-70),1.2))
        x+=r.u(260,520)
    log.append(('fore', ism_actor('Dress_Env_Fore', 0, GL, G)))

    # --- room props: the upturned boat, the shoe, the hut interior, barrels on the beach
    PL = {'Hull':(SPH,MI('MI_BoatWood'),True), 'Wood':(CUB,MI('MI_WetWood'),True),
          'DarkWood':(CUB,MI('MI_DarkWood'),True), 'Poles':(CYL,MI('MI_DarkWood'),True),
          'Net':(SPH,MI('MI_Net'),True), 'Traps':(CYL,MI('MI_Net'),True),
          'Lamp':(SPH,MI('MI_HutLamp'),False), 'Shoe':(CUB,MI('MI_Shoe'),True),
          'ShoeToe':(SPH,MI('MI_Shoe'),True), 'Barrels':(CYL,MI('MI_Barrel'),True),
          'Hoops':(CYL,MI('MI_IronDark'),True), 'Moss':(SPH,MI('MI_DressMoss'),True)}
    D={k:[] for k in PL}
    # upturned rowboat at the start (kid crawls out from under it)
    D['Hull'].append(((-3560,-75,-6),(0,0,180),(2.7,1.15,0.8)))
    D['DarkWood'].append(box((-3560,-75,34),(260,6,6)))                     # keel
    D['Poles'].append(seg((-3380,40,4),(-3250,-30,10),3.5))                 # an oar
    D['Wood'].append(box((-3238,-34,10),(30,12,4),(0,-28,0)))
    # the shoe (first clue)
    D['Shoe'].append(box((-2780,48,4),(20,9,7),(0,12,0)))
    D['ShoeToe'].append(((-2770,50,5),(0,12,0),(0.11,0.095,0.07)))
    # moss on the fallen trunk
    for k in range(9):
        D['Moss'].append(((-2950+r.u(-20,20), r.u(-140,140), 72),(0,r.u(0,360),0),(r.u(0.25,0.5),r.u(0.25,0.5),0.08)))
    # the net hut: back wall, corner posts, gable roof, hanging nets, traps and a lamp
    D['DarkWood'].append(box((-2100,-150,300),(500,10,280)))
    D['DarkWood'].append(box((-1860,-75,300),(10,150,280)))
    for (px,py) in [(-2350,-150),(-1850,-150),(-2350,140),(-1850,140)]:
        D['Poles'].append(seg((px,py,-40),(px,py,450),9))
    D['Wood'].append(box((-2100,-82,468),(580,190,10),(0,0,30)))
    D['Wood'].append(box((-2100,70,468),(580,170,10),(0,0,-30)))
    D['Poles'].append(seg((-2380,-10,440),(-1820,-10,440),6))
    for (nx,nz,s) in [(-2280,330,1.0),(-2180,345,0.8),(-1960,320,1.1)]:
        D['Net'].append(((nx,-110,nz),(0,0,0),(0.9*s,0.25,1.5*s)))
        D['Poles'].append(seg((nx,-110,nz+70*s),(nx,-110,440),0.6))
    for k in range(4):
        D['Traps'].append(((-2300+k*95,-120,190),(90,0,0),(0.32,0.32,0.55)))
    D['Lamp'].append(((-2010,-70,330),(0,0,0),(0.12,0.12,0.16)))
    D['Poles'].append(seg((-2010,-70,345),(-2010,-70,440),0.5))
    # barrels on the beach (cover for the middle hiding spot)
    for (bx,by,tilt) in [(-1345,-62,0),(-1270,-68,0),(-1305,-28,0),(-1230,-45,75)]:
        if tilt: D['Barrels'].append(((bx,by,28),(0,0,tilt),(0.6,0.6,0.85)))
        else:
            D['Barrels'].append(((bx,by,42),(0,0,0),(0.62,0.62,0.85)))
            for hz in (14,70): D['Hoops'].append(((bx,by,hz),(0,0,0),(0.64,0.64,0.05)))
    log.append(('props', ism_actor('Dress_Env_Props', 0, PL, D)))

    # --- the lake surface everywhere (front and back), the cold moon light
    if MODE=='build': solid('Env_Lake', PLN, (500,-3500,-48), (22000,15000,1), MI('MI_Water'), collide=False)

def tune_atmosphere(log):
    dl=find('DirectionalLight')
    T('actor.ActorTools.set_actor_transform', actor=dl, xform={'rotation':{'pitch':-18,'yaw':-115,'roll':0}})
    for c in T('actor.ActorTools.get_components', actor=dl):
        if 'LightComponent' in c['refPath']:
            SETP(c, {'Intensity':1.0,'LightColor':{'r':150,'g':165,'b':255,'a':255}})
    fog=find('ExponentialHeightFog')
    # FogCutoffDistance was 4200 in the old layout (to keep the painted backdrop clear);
    # 0 lets the fog swallow the far 3D layers.
    SETP({'refPath':fog['refPath']+'.HeightFogComponent0'},
         {'FogDensity':0.035,'FogHeightFalloff':0.12,'StartDistance':600.0,'FogCutoffDistance':0.0,
          'FogInscatteringLuminance':{'r':0.10,'g':0.11,'b':0.17,'a':1},'bEnableVolumetricFog':True})

def run():
    log=[]
    if MODE=='reapply':
        build_env(log)
        T('asset.AssetTools.save_assets', asset_paths=[])
        return {'log':log}
    for a in T('scene.SceneTools.find_actors', name='Env_', tag='', collision_channels=[]):
        T('scene.SceneTools.remove_from_scene', actor=a)
    for lab in ['HutCrate','KeeperHide1','KeeperHide2','KeeperHide3','Checkpoint_Hut']:
        a=find(lab)
        if a: T('scene.SceneTools.remove_from_scene', actor=a)
    log.append(('materials', make_materials()))
    build_playable(log)
    build_env(log)
    tune_atmosphere(log)
    T('asset.AssetTools.save_assets', asset_paths=[])
    return {'log':log}

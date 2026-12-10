import json, math
# Ch1 shore: Megascans prop dressing (no collision, gameplay unchanged).
# Run through the Unreal MCP execute_tool_script twice: MODE='build', then a separate call with MODE='reapply'
# (the editor drops one instance per newly created instanced-mesh component after the first call).
MODE = 'build'
P = 'editor_toolset.toolsets.'
def T(n, **kw):
    return execute_tool(P + n, json.dumps(kw))['returnValue']
def SETP(o, d):
    return T('object.ObjectTools.set_properties', instance=o, values=json.dumps(d))
R = '/Game/Fab/Megascans/3D/'
MESH = {
    'Barrel': 'Wooden_Barrel_tmgpcg2fa/Medium/SM_tmgpcg2fa_tier_2/StaticMeshes/SM_tmgpcg2fa_tier_2',
    'Bucket': 'Old_Wooden_Bucket_ubupeirfa/Medium/ubupeirfa_tier_2/StaticMeshes/ubupeirfa_tier_2',
    'Stake': 'Urban_Miscellaneous_Stake_Plain_Wood_Weathered_02_vkgqbgd/Medium/SM_vkgqbgd_tier_2/StaticMeshes/SM_vkgqbgd_tier_2',
    'Drift1': 'Coast_African_Debris_Driftwood_S_01_xlnndfv/Medium/SM_xlnndfv_tier_2/StaticMeshes/SM_xlnndfv_tier_2',
    'Drift4': 'Coast_African_Debris_Driftwood_S_04_xlkoadp/Medium/SM_xlkoadp_tier_2/StaticMeshes/SM_xlkoadp_tier_2',
    'Embank': 'Mossy_Embankment_tjulaamfa/Medium/tjulaamfa_tier_2/StaticMeshes/tjulaamfa_tier_2',
    'Stump': 'Mossy_Tree_Stump_qdyf7/Medium/qdyf7_tier_2/StaticMeshes/qdyf7_tier_2',
    'Beam': 'Old_Wooden_Beam_wggnehx/Medium/wggnehx_tier_2/StaticMeshes/wggnehx_tier_2',
    'Door': 'Old_Wooden_Door_wbdjciudw/Medium/wbdjciudw_tier_2/StaticMeshes/wbdjciudw_tier_2',
}
for i in range(6):
    MESH['Debris%d' % i] = 'Tree_Debris_Pack_vdsvfcliw/Medium/vdsvfcliw_tier_2/StaticMeshes/vdsvfcliw_LOD0_TIER2_00%d' % i
LOG = 'Mossy_Log_tjrtcibda/Medium/tjrtcibda_tier_2/StaticMeshes/tjrtcibda_tier_2'
CRATE = 'Old_Wooden_Crate_xchoej3/Medium/SM_xchoej3_tier_2/StaticMeshes/SM_xchoej3_tier_2'
def mp(p): return R + p + '.' + p.split('/')[-1]
class Rnd:
    def __init__(s, seed): s.v = seed
    def f(s):
        s.v = (1664525 * s.v + 1013904223) % 4294967296
        return s.v / 4294967296.0
    def u(s, a, b): return a + (b - a) * s.f()
def mat(loc, rot, sc):
    p, y, r = [math.radians(v) for v in rot]
    SP, CP, SY, CY, SR, CR = math.sin(p), math.cos(p), math.sin(y), math.cos(y), math.sin(r), math.cos(r)
    X = (CP * CY, CP * SY, SP); Yv = (SR * SP * CY - CR * SY, SR * SP * SY + CR * CY, -SR * CP); Z = (-(CR * SP * CY + SR * SY), CY * SR - CR * SP * SY, CR * CP)
    pl = lambda v, s: {'x': v[0] * s, 'y': v[1] * s, 'z': v[2] * s, 'w': 0}
    return {'transform': {'xPlane': pl(X, sc[0]), 'yPlane': pl(Yv, sc[1]), 'zPlane': pl(Z, sc[2]), 'wPlane': {'x': loc[0], 'y': loc[1], 'z': loc[2], 'w': 1}}}
def layout(r):
    L = {k: [] for k in MESH}
    # hut clutter
    for (x, y, s, yw) in [(-2440, -170, 0.75, 10), (-2350, -195, 0.7, 70), (-2400, -110, 0.6, 140), (-1880, 205, 0.7, 30), (-1960, 235, 0.65, 200)]:
        L['Barrel'].append(mat((x, y, -2), (0, yw, 0), (s, s, s)))
    L['Barrel'].append(mat((-2470, -250, 10), (0, 0, 84), (0.7, 0.7, 0.7)))  # tipped over
    for (x, y, yw) in [(-2380, 120, 30), (-1480, 175, 200), (-3200, -160, 80)]:
        L['Bucket'].append(mat((x, y, 0), (0, yw, 0), (1.0, 1.0, 1.0)))
    L['Bucket'].append(mat((-2300, 150, 12), (0, 40, 95), (1.0, 1.0, 1.0)))
    L['Door'].append(mat((-2330, 128, 0), (-12, 90, 0), (0.62, 0.62, 0.62)))
    # broken jetty near the boat
    for i, (x, y, z, yw, pt) in enumerate([(160, -170, -38, 88, 2), (230, -210, -44, 93, -4), (300, -260, -52, 85, 6), (120, -300, -60, 70, 14), (360, -330, -58, 101, -10)]):
        L['Beam'].append(mat((x, y, z), (pt, yw, r.u(-6, 6)), (1.5, 1.6, 1.6)))
    for (x, y) in [(110, -140), (330, -140), (110, -380), (330, -400)]:
        L['Stake'].append(mat((x, y, -95), (r.u(-6, 6), r.u(0, 360), r.u(-6, 6)), (3.5, 3.5, 3.0)))
    # leaning posts out in the water and dark posts in the foreground
    x = -4300
    while x < 300:
        L['Stake'].append(mat((x + r.u(-60, 60), r.u(-520, -1300), -110), (r.u(-14, 14), r.u(0, 360), r.u(-14, 14)), (r.u(3, 4.5), r.u(3, 4.5), r.u(3.5, 5.5))))
        x += r.u(260, 520)
    x = -4100
    while x < 300:
        L['Stake'].append(mat((x + r.u(-80, 80), r.u(430, 520), -100), (r.u(-10, 10), r.u(0, 360), r.u(-10, 10)), (r.u(4, 5), r.u(4, 5), r.u(4, 5.5))))
        x += r.u(600, 950)
    # driftwood on the banks, twigs on the path edges
    x = -4250
    while x < 250:
        side = -1 if r.f() < 0.6 else 1
        k = 'Drift1' if r.f() < 0.5 else 'Drift4'
        s = r.u(2.2, 3.2) if k == 'Drift1' else r.u(3, 4.2)
        L[k].append(mat((x, side * r.u(235, 330), r.u(-26, -10)), (r.u(-6, 6), r.u(0, 360), r.u(-8, 8)), (s, s, s)))
        x += r.u(180, 420)
    x = -4250
    while x < 250:
        k = 'Debris%d' % int(r.f() * 6 % 6)
        s = r.u(2.4, 3.6)
        L[k].append(mat((x, r.u(-205, 205), 1), (0, r.u(0, 360), 0), (s, s, s)))
        x += r.u(60, 160)
    # stumps in the shallows
    for i in range(9):
        s = r.u(0.55, 1.0)
        L['Stump'].append(mat((r.u(-4200, 100), r.u(-600, -1500), -62), (r.u(-5, 5), r.u(0, 360), r.u(-5, 5)), (s, s, s)))
    # mossy embankment along the front edge, top just under path level
    x = -4250
    while x < 250:
        L['Embank'].append(mat((x, r.u(250, 290), r.u(-96, -84)), (0, r.u(-6, 6), 0), (r.u(0.9, 1.1), 1.2, r.u(0.7, 0.85))))
        x += r.u(480, 560)
    return L
def find(label):
    for a in T('scene.SceneTools.find_actors', name=label, tag='', collision_channels=[]):
        if T('actor.ActorTools.get_label', actor=a) == label: return a
NOCOL = {'collisionProfileName': 'NoCollision', 'collisionEnabled': 'NoCollision'}
BLOCK = {'collisionProfileName': 'BlockAll', 'collisionEnabled': 'QueryAndPhysics'}
# solid upright props the kid can reach (lane depth is +-110) block; flat debris and far dressing don't
SOLID = {'Stake', 'Barrel', 'Bucket', 'Stump', 'Door'}
def col(name): return BLOCK if name in SOLID else NOCOL
def run():
    L = layout(Rnd(4242))
    out = {}
    if MODE == 'reapply':
        a = find('Dress_Props')
        for name, inst in L.items():
            c = {'refPath': a['refPath'] + '.' + name}
            SETP(c, {'PerInstanceSMData': []})
            SETP(c, {'PerInstanceSMData': inst, 'BodyInstance': col(name)}); out[name] = len(inst)
        T('asset.AssetTools.save_assets', asset_paths=[])
        return out
    old = find('Dress_Props')
    if old: T('scene.SceneTools.remove_from_scene', actor=old)
    a = T('scene.SceneTools.add_to_scene_from_class', actor_type={'refPath': '/Script/Engine.Actor'}, name='Dress_Props', xform={'location': {'x': 0, 'y': 0, 'z': 0}})
    T('actor.ActorTools.set_label', actor=a, label='Dress_Props')
    T('scene.SceneTools.set_actor_folder', actor=a, folder_path='Env')
    for name, inst in L.items():
        c = T('actor.ActorTools.add_component', owner=a, component_type={'refPath': '/Script/Engine.InstancedStaticMeshComponent'}, name=name)
        SETP(c, {'StaticMesh': mp(MESH[name]), 'BodyInstance': col(name), 'PerInstanceSMData': inst})
        out[name] = len(inst)
    # mossy log over the fallen trunk (trunk keeps its collision but is hidden)
    trunk = find('Env_FallenTrunk')
    tc = T('actor.ActorTools.get_components', actor=trunk)[0]
    SETP(tc, {'bVisible': False, 'bHiddenInGame': True})
    lg = find('Env_MossyLog')
    if not lg:
        lg = T('scene.SceneTools.add_to_scene_from_class', actor_type={'refPath': '/Script/Engine.StaticMeshActor'}, name='Env_MossyLog', xform={'location': {'x': -2950, 'y': 0, 'z': -4}})
        T('actor.ActorTools.set_label', actor=lg, label='Env_MossyLog')
        T('scene.SceneTools.set_actor_folder', actor=lg, folder_path='Env')
    SETP(T('actor.ActorTools.get_components', actor=lg)[0], {'StaticMesh': mp(LOG), 'BodyInstance': NOCOL})
    T('actor.ActorTools.set_actor_transform', actor=lg, xform={'location': {'x': -2950, 'y': 0, 'z': -4}, 'rotation': {'pitch': 0, 'yaw': 90, 'roll': 0}, 'scale': {'x': 7.0, 'y': 5.8, 'z': 6.4}})
    out['log'] = 'ok'
    # real crate look for the pushable crate (box stays as the collision/physics body, hidden)
    BP = '/Game/DrownedGrove/Blueprints/Puzzle/BP_Crate.BP_Crate'
    C = BP + '_C:'
    cdo = T('blueprint.BlueprintTools.get_default_object', blueprint={'refPath': BP})
    have = [x['refPath'].split(':')[-1].replace('_GEN_VARIABLE', '') for x in T('actor.ActorTools.get_components', actor=cdo)]
    if 'CrateMesh' in have:
        cm = {'refPath': C + 'CrateMesh_GEN_VARIABLE'}
    else:
        cm = T('actor.ActorTools.add_component', owner=cdo, component_type={'refPath': '/Script/Engine.StaticMeshComponent'}, name='CrateMesh')
    # attached to the actor root (the actor follows the Box every tick in SyncToBox);
    # parenting it under the hidden Box made it invisible in play
    T('actor.ActorTools.set_parent_component', component=cm, parent={'refPath': C + 'DefaultSceneRoot_GEN_VARIABLE'})
    SETP(cm, {'StaticMesh': mp(CRATE), 'BodyInstance': NOCOL, 'RelativeLocation': {'x': 0, 'y': 0, 'z': 0},
              'RelativeScale3D': {'x': 1.68, 'y': 3.08, 'z': 3.48}})
    for n in ['Box', 'BandTop', 'BandBot', 'Brace', 'BraceB']:
        SETP({'refPath': C + n + '_GEN_VARIABLE'}, {'bVisible': False})
    T('blueprint.BlueprintTools.compile_blueprint', blueprint={'refPath': BP})
    out['crate'] = 'ok'
    T('asset.AssetTools.save_assets', asset_paths=[])
    return out

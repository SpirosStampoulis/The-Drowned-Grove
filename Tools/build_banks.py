import json, math
# Ch1 shore: mossy rock banks + waterline bulrush, so the path blends into the lake.
# Run through the Unreal MCP execute_tool_script twice: MODE='build', then a separate call with MODE='reapply'
# (the editor drops one instance per newly created instanced-mesh component after the first call).
MODE = 'build'
P = 'editor_toolset.toolsets.'
def T(n, **kw):
    return execute_tool(P + n, json.dumps(kw))['returnValue']
def SETP(o, d):
    return T('object.ObjectTools.set_properties', instance=o, values=json.dumps(d))
ROCK = '/Game/RockSample/Geometry/SM_RockV7.SM_RockV7'
ROCKM = '/Game/RockSample/Materials/MI/Moss/MI_RockV7_moss.MI_RockV7_moss'
LB = '/Game/Megaplant_Library/Plant_Bulrush/Instances/'
def LEAF(i): return LB + 'Common_Bulrush_Leaf_0%d.Common_Bulrush_Leaf_0%d' % (i, i)
def TOP(i): return LB + 'Common_Bulrush_Top_0%d.Common_Bulrush_Top_0%d' % (i, i)
class R:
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
def rows(r):
    rocks = []
    # (y range, z range, sx, sz, x-step) per row; slab top is z=0, path |y|<=110, water at z=-48
    for (y0, y1, z0, z1, sx0, sx1, sz0, sz1, st0, st1) in [
            (-235, -290, -22, -8, 0.35, 0.6, 0.06, 0.11, 170, 280),   # back lip, hides the slab edge
            (-380, -520, -62, -42, 0.5, 0.9, 0.08, 0.14, 220, 360),   # sinking into the water
            (-650, -950, -75, -58, 0.4, 0.8, 0.07, 0.12, 380, 700),   # stones poking out further back
            (235, 290, -42, -28, 0.3, 0.5, 0.12, 0.2, 200, 320),      # front lip, hides the slab face
            (330, 440, -78, -66, 0.3, 0.55, 0.05, 0.08, 300, 500)]:   # front shallows, mostly under water
        x = -4300 + r.u(0, 150)
        while x < 250:
            rocks.append(mat((x, r.u(y0, y1), r.u(z0, z1)), (r.u(-5, 5), r.u(-20, 20), r.u(-5, 5)),
                             (r.u(sx0, sx1), r.u(0.5, 0.85), r.u(sz0, sz1))))
            x += r.u(st0, st1)
    leaves = {1: [], 2: [], 4: [], 5: []}; tops = []
    for (y0, y1, step, n) in [(-330, -620, (110, 220), 14), (290, 470, (150, 280), 16)]:
        x = -4250
        while x < 250:
            cx, cy = x + r.u(-40, 40), r.u(y0, y1)
            for k in range(n):
                li = [1, 2, 4, 5][int(r.f() * 4) % 4]
                leaves[li].append(mat((cx + r.u(-45, 45), cy + r.u(-45, 45), -50), (r.u(-8, 8), r.u(0, 360), r.u(-8, 8)),
                                      (r.u(2.2, 3.0), r.u(2.2, 3.0), r.u(4.0, 7.0))))
            for k in range(2):
                tops.append(mat((cx + r.u(-30, 30), cy + r.u(-30, 30), r.u(95, 150)), (0, r.u(0, 360), 0), (2.4, 2.4, 2.0)))
            x += r.u(*step)
    return rocks, leaves, tops
def find(label):
    for a in T('scene.SceneTools.find_actors', name=label, tag='', collision_channels=[]):
        if T('actor.ActorTools.get_label', actor=a) == label: return a
def run():
    r = R(2025)
    rocks, leaves, tops = rows(r)
    layers = {'Rocks': (ROCK, [ROCKM], True, rocks), 'Tops': (TOP(1), [], True, tops)}
    for li, inst in leaves.items():
        layers['Leaf%d' % li] = (LEAF(li), [], True, inst)
    out = {}
    if MODE == 'reapply':
        a = find('Dress_Banks')
        for name, (_, _, _, inst) in layers.items():
            c = {'refPath': a['refPath'] + '.' + name}
            SETP(c, {'PerInstanceSMData': []})  # clear first: the count may change between runs
            SETP(c, {'PerInstanceSMData': inst}); out[name] = len(inst)
    else:
        old = find('Dress_Banks')
        if old: T('scene.SceneTools.remove_from_scene', actor=old)
        a = T('scene.SceneTools.add_to_scene_from_class', actor_type={'refPath': '/Script/Engine.Actor'}, name='Dress_Banks',
              xform={'location': {'x': 0, 'y': 0, 'z': 0}})
        T('actor.ActorTools.set_label', actor=a, label='Dress_Banks')
        T('scene.SceneTools.set_actor_folder', actor=a, folder_path='Env')
        for name, (mesh, mtl, shadow, inst) in layers.items():
            c = T('actor.ActorTools.add_component', owner=a, component_type={'refPath': '/Script/Engine.InstancedStaticMeshComponent'}, name=name)
            SETP(c, {'StaticMesh': mesh, 'OverrideMaterials': mtl, 'CastShadow': shadow,
                     'BodyInstance': {'collisionProfileName': 'NoCollision', 'collisionEnabled': 'NoCollision'},
                     'PerInstanceSMData': inst})
            out[name] = len(inst)
    T('asset.AssetTools.save_assets', asset_paths=[])
    return out

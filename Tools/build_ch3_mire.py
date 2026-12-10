# Chapter III "The Owl's Mire" (L_Ch3_Mire): the stump-and-plate puzzle.
# Replaces the old owl-stealth crossing. The owl stays on its perch and watches, but
# it is harmless here (Lethal = false).
#
# Run through the Unreal MCP ProgrammaticToolset.execute_tool_script with L_Ch3_Mire
# loaded, AFTER build_chapters.py has created the map. Run it TWICE: the first run
# creates the ReedFill instanced meshes (the editor drops one instance per newly
# created instanced-mesh component), the second run writes them again in full.
# Safe to run any number of times.
#
# The puzzle
#  - The log is one solid piece. At its far left end is a 160-tall stump with the
#    lever on top: too high to jump onto from the log.
#  - Pull the crate left against the stump, climb crate -> stump, pull the lever.
#  - Push/pull the crate right onto the pressure plate.
#  - The gate needs both (Required 2): lever on + crate on the plate.
#  - The four reed clumps are thickened with extra bulrush leaves (ReedFill) and
#    their hide zones widened (actor scale x 1.4).
#
# History: an earlier version snapped the log (gap x 8950-9350) and bridged it with
# moths. The user found the hole confusing and asked for it to be removed; this
# script also undoes that version in a map that still has it (SwampLogR present).
import json, math
P = 'editor_toolset.toolsets.'
MAT = '/Game/DrownedGrove/Materials/'
BPD = '/Game/DrownedGrove/Blueprints/'
FOLDER = 'DrownedGrove/Swamp'
GAP0, GAP1 = 8950.0, 9350.0   # the old gap, only used to undo it
DROP = 9.0                    # the old right half sat this much lower
LOG0, LOG1 = 7225.0, 11075.0
MOSS0, MOSS1 = 7235.0, 11065.0
LEAF = '/Game/Megaplant_Library/Plant_Bulrush/Instances/Common_Bulrush_Leaf_0%d.Common_Bulrush_Leaf_0%d'
NOCOL = {'collisionProfileName': 'NoCollision', 'collisionEnabled': 'NoCollision'}
def T(n, **kw):
    return execute_tool(P + n, json.dumps(kw))['returnValue']
def SETP(o, d):
    return T('object.ObjectTools.set_properties', instance=o, values=json.dumps(d))
def lab(a): return T('actor.ActorTools.get_label', actor=a)
def find(label):
    for a in T('scene.SceneTools.find_actors', name=label, tag='', collision_channels=[]):
        if lab(a) == label: return a
def xf(loc, rot=(0, 0, 0), sc=(1, 1, 1)):
    return {'location': dict(zip('xyz', loc)), 'rotation': dict(zip(('pitch', 'yaw', 'roll'), rot)), 'scale': dict(zip('xyz', sc))}
def smesh(label, mesh, mat, x, col=True):
    a = find(label)
    if not a:
        a = T('scene.SceneTools.add_to_scene_from_class', actor_type={'refPath': '/Script/Engine.StaticMeshActor'}, name=label, xform=x)
        T('actor.ActorTools.set_label', actor=a, label=label)
        T('scene.SceneTools.set_actor_folder', actor=a, folder_path=FOLDER)
    c = {'refPath': a['refPath'] + '.StaticMeshComponent0'}
    body = {'collisionProfileName': 'BlockAll', 'collisionEnabled': 'QueryAndPhysics'} if col else NOCOL
    SETP(c, {'StaticMesh': {'refPath': mesh}, 'OverrideMaterials': [{'refPath': MAT + mat + '.' + mat}], 'BodyInstance': body})
    T('actor.ActorTools.set_actor_transform', actor=a, xform=x)
    return a
def bp(label, asset, loc):
    a = find(label)
    if not a:
        a = T('scene.SceneTools.add_to_scene_from_asset', asset_path=asset, name=label, xform=xf(loc))
        T('actor.ActorTools.set_label', actor=a, label=label)
        T('scene.SceneTools.set_actor_folder', actor=a, folder_path=FOLDER)
    else:
        T('actor.ActorTools.set_actor_transform', actor=a, xform=xf(loc))
    return a
def remove(label):
    a = find(label)
    if a: T('scene.SceneTools.remove_from_scene', actor=a)
    return a is not None
def seg(x0, x1): return (x0 + x1) / 2.0, (x1 - x0) / 100.0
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
def reed_layout(xs):
    # extra bulrush leaves around each clump: a thick front wall (camera side, +y),
    # a few through the middle and a back wall, spread over x +-130
    r = Rnd(3303)
    L = {i: [] for i in range(1, 6)}
    for X in xs:
        for (y0, y1, n) in [(45, 150, 46), (-40, 40, 8), (-150, -45, 26)]:
            for _ in range(n):
                k = 1 + int(r.f() * 5)
                L[k].append(mat((X + r.u(-130, 130), r.u(y0, y1), -5),
                                (r.u(-9, 9), r.u(0, 360), r.u(-9, 9)),
                                (r.u(2.3, 2.8), r.u(2.3, 2.8), r.u(4.5, 9.5))))
    return L
def undo_gap(out):
    # one solid log again
    cx, ln = seg(LOG0, LOG1); smesh('SwampLog', '/Engine/BasicShapes/Cylinder.Cylinder', 'MI_Bark', xf((cx, 0, -120), (90, 0, 0), (2.4, 2.4, ln)))
    cx, ln = seg(MOSS0, MOSS1); smesh('SwampLogMoss', '/Engine/BasicShapes/Cylinder.Cylinder', 'MI_Moss', xf((cx, 0, -112), (90, 0, 0), (2.3, 2.0, ln)), col=False)
    out['removed'] = [l for l in ('SwampLogR', 'SwampLogMossR', 'LogSplinterL', 'LogSplinterR', 'MireBridge') if remove(l)]
    # log dressing: raise the right half back up, refill the gap with a copy of the
    # 420 units of dressing just left of it
    d = find('Dress_SwampLog')
    base = T('actor.ActorTools.get_actor_transform', actor=d)['location']
    W = GAP1 - GAP0 + 40
    for c in T('actor.ActorTools.get_components', actor=d):
        n = c['refPath'].split('.')[-1]
        if n.startswith(('DefaultSceneRoot', 'Billboard')): continue
        inst = json.loads(T('object.ObjectTools.get_properties', instance=c, properties=['PerInstanceSMData']))['PerInstanceSMData'] or []
        fill = []
        for i in inst:
            w = i['transform']['wPlane']
            x = w['x'] + base['x']; y = w['y'] + base['y']
            if abs(y) > 170: continue
            if x > GAP1: w['z'] += DROP
            elif GAP0 - 20 - W <= x < GAP0 - 20:
                cp = json.loads(json.dumps(i)); cp['transform']['wPlane']['x'] += W
                fill.append(cp)
        SETP(c, {'PerInstanceSMData': []}); SETP(c, {'PerInstanceSMData': inst + fill})
        out['dress_' + n] = [len(inst), len(inst) + len(fill)]
def run():
    out = {}
    CUBE = '/Engine/BasicShapes/Cube.Cube'
    if find('SwampLogR') is not None:
        undo_gap(out)
    # the branch arch had its feet in the path (they blocked the crate): keep it
    # pushed back behind the walkway
    for a in T('scene.SceneTools.find_actors', name='Arch', tag='', collision_channels=[]):
        if not lab(a).startswith('Arch'): continue
        t = T('actor.ActorTools.get_actor_transform', actor=a)
        if GAP0 - 150 < t['location']['x'] < GAP1 + 150 and t['location']['y'] > -100:
            t['location']['y'] -= 150
            T('actor.ActorTools.set_actor_transform', actor=a, xform=t)
    # --- the stump with the lever
    smesh('MireStump', CUBE, 'MI_Bark', xf((7400, 0, 80), (0, 0, 0), (2.0, 2.6, 1.6)))
    smesh('MireStumpMoss', CUBE, 'MI_Moss', xf((7400, 0, 161), (0, 0, 0), (2.06, 2.66, 0.04)), col=False)
    gate = bp('MireGate', BPD + 'Puzzle/BP_Mechanism', (9950, 0, 0))
    SETP(gate, {'Mode': 0, 'Required': 2, 'Speed': 1.4})
    lever = bp('MireLever', BPD + 'Puzzle/BP_Lever', (7400, 0, 160))
    SETP(lever, {'Target': gate})
    plate = bp('MirePlate', BPD + 'Puzzle/BP_PressurePlate', (9650, 0, 0))
    SETP(plate, {'Target': gate})
    bp('MireCrate', BPD + 'Puzzle/BP_Crate', (7950, 0, 2))
    # --- start / checkpoint just right of the stump
    T('actor.ActorTools.set_actor_transform', actor=find('PlayerStart'), xform=xf((7650, 0, 100)))
    T('actor.ActorTools.set_actor_transform', actor=find('Checkpoint_Swamp'), xform=xf((7650, 0, 60), (0, 0, 0), (1, 1, 3)))
    # --- the owl only watches in this chapter
    owl = find('Owl')
    if owl: SETP(owl, {'Lethal': False})
    # --- fuller reeds: wider hide zones + extra leaves
    xs = []
    for i in range(1, 5):
        a = find('Reeds%d' % i)
        if not a: continue
        t = T('actor.ActorTools.get_actor_transform', actor=a)
        t['scale'] = {'x': 1.4, 'y': 1.0, 'z': 1.1}
        T('actor.ActorTools.set_actor_transform', actor=a, xform=t)
        xs.append(t['location']['x'])
    L = reed_layout(xs)
    rf = find('ReedFill')
    if not rf:
        rf = T('scene.SceneTools.add_to_scene_from_class', actor_type={'refPath': '/Script/Engine.Actor'}, name='ReedFill', xform=xf((0, 0, 0)))
        T('actor.ActorTools.set_label', actor=rf, label='ReedFill')
        T('scene.SceneTools.set_actor_folder', actor=rf, folder_path=FOLDER)
        for k, inst in L.items():
            c = T('actor.ActorTools.add_component', owner=rf, component_type={'refPath': '/Script/Engine.InstancedStaticMeshComponent'}, name='Leaf%d' % k)
            SETP(c, {'StaticMesh': {'refPath': LEAF % (k, k)}, 'BodyInstance': NOCOL, 'PerInstanceSMData': inst})
        out['reedfill'] = 'created: run the script again to write every instance'
    else:
        for k, inst in L.items():
            c = {'refPath': rf['refPath'] + '.Leaf%d' % k}
            SETP(c, {'PerInstanceSMData': []})
            SETP(c, {'PerInstanceSMData': inst, 'BodyInstance': NOCOL})
        out['reedfill'] = {'Leaf%d' % k: len(v) for k, v in L.items()}
    T('asset.AssetTools.save_assets', asset_paths=[])
    out['placed'] = [lab(a) for a in (lever, gate, plate)]
    return out

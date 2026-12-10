# Chapter III "The Owl's Mire" (L_Ch3_Mire): the broken-log puzzle.
# Replaces the old owl-stealth crossing. The owl stays on its perch and watches, but
# it is harmless here (Lethal = false).
#
# Run through the Unreal MCP ProgrammaticToolset.execute_tool_script with L_Ch3_Mire
# loaded, AFTER build_chapters.py has created the map. Safe to run again.
#
# The puzzle
#  - The swamp log is snapped under the branch arch: a 400-unit gap (x 8950-9350),
#    too wide to jump. Falling in sends the kid back to the checkpoint.
#  - At the far left end of the log is a 160-tall stump with the lever on top.
#  - Pull the crate left against the stump, climb crate -> stump, pull the lever.
#  - The lever lights a moth bridge across the gap.
#  - Pull/push the crate across the bridge onto the pressure plate; the gate rises.
#  The right half of the log sits 9 lower, so the crate only ever steps down when it
#  crosses the seams (the moth bridge bobs +-3).
import json
P = 'editor_toolset.toolsets.'
MAT = '/Game/DrownedGrove/Materials/'
BPD = '/Game/DrownedGrove/Blueprints/'
FOLDER = 'DrownedGrove/Swamp'
GAP0, GAP1 = 8950.0, 9350.0
DROP = 9.0          # right half of the log is this much lower
LOG0, LOG1 = 7225.0, 11075.0
MOSS0, MOSS1 = 7235.0, 11065.0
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
    body = {'collisionProfileName': 'BlockAll', 'collisionEnabled': 'QueryAndPhysics'} if col else {'collisionProfileName': 'NoCollision', 'collisionEnabled': 'NoCollision'}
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
def seg(x0, x1): return (x0 + x1) / 2.0, (x1 - x0) / 100.0
def run():
    out = {}
    first = find('SwampLogR') is None
    CYL = '/Engine/BasicShapes/Cylinder.Cylinder'
    CUBE = '/Engine/BasicShapes/Cube.Cube'
    # --- split the log (cylinders lie along X: pitch 90, scale z = length/100)
    cx, ln = seg(LOG0, GAP0); smesh('SwampLog', CYL, 'MI_Bark', xf((cx, 0, -120), (90, 0, 0), (2.4, 2.4, ln)))
    cx, ln = seg(GAP1, LOG1); smesh('SwampLogR', CYL, 'MI_Bark', xf((cx, 0, -120 - DROP), (90, 0, 0), (2.4, 2.4, ln)))
    cx, ln = seg(MOSS0, GAP0 - 5); smesh('SwampLogMoss', CYL, 'MI_Moss', xf((cx, 0, -112), (90, 0, 0), (2.3, 2.0, ln)), col=False)
    cx, ln = seg(GAP1 + 5, MOSS1); smesh('SwampLogMossR', CYL, 'MI_Moss', xf((cx, 0, -112 - DROP), (90, 0, 0), (2.3, 2.0, ln)), col=False)
    # broken, splintered ends
    # splinters sit on the broken end faces, below the walkway: the NoCollision
    # profile set here does not take effect, so they must not reach the path
    smesh('LogSplinterL', '/Engine/BasicShapes/Cone.Cone', 'MI_Bark', xf((GAP0 + 18, 0, -80), (-90, 0, 0), (1.0, 1.1, 0.5)), col=False)
    smesh('LogSplinterR', '/Engine/BasicShapes/Cone.Cone', 'MI_Bark', xf((GAP1 - 18, 0, -80 - DROP), (90, 0, 0), (1.0, 1.1, 0.5)), col=False)
    # the branch arch over the gap had its feet in the path (they block the crate):
    # push it back behind the walkway, once
    for a in T('scene.SceneTools.find_actors', name='Arch', tag='', collision_channels=[]):
        if not lab(a).startswith('Arch'): continue
        t = T('actor.ActorTools.get_actor_transform', actor=a)
        if GAP0 - 150 < t['location']['x'] < GAP1 + 150 and t['location']['y'] > -100:
            t['location']['y'] -= 150
            T('actor.ActorTools.set_actor_transform', actor=a, xform=t)
    # --- dressing on the log: drop what sat over the gap, lower the right half
    if first:
        d = find('Dress_SwampLog')
        base = T('actor.ActorTools.get_actor_transform', actor=d)['location']
        for c in T('actor.ActorTools.get_components', actor=d):
            n = c['refPath'].split('.')[-1]
            if n.startswith(('DefaultSceneRoot', 'Billboard')): continue
            inst = json.loads(T('object.ObjectTools.get_properties', instance=c, properties=['PerInstanceSMData']))['PerInstanceSMData'] or []
            keep = []
            for i in inst:
                w = i['transform']['wPlane']
                x = w['x'] + base['x']; y = w['y'] + base['y']
                if abs(y) <= 170 and GAP0 - 20 <= x <= GAP1 + 20: continue
                if abs(y) <= 170 and x > GAP1: w['z'] -= DROP
                keep.append(i)
            SETP(c, {'PerInstanceSMData': []}); SETP(c, {'PerInstanceSMData': keep})
            out['dress_' + n] = [len(inst), len(keep)]
    # --- the stump with the lever
    smesh('MireStump', CUBE, 'MI_Bark', xf((7400, 0, 80), (0, 0, 0), (2.0, 2.6, 1.6)))
    smesh('MireStumpMoss', CUBE, 'MI_Moss', xf((7400, 0, 161), (0, 0, 0), (2.06, 2.66, 0.04)), col=False)
    bridge = bp('MireBridge', BPD + 'Puzzle/BP_Mechanism', (9150, 0, -192))
    SETP(bridge, {'Mode': 1, 'GlowMax': 2500.0, 'Required': 1, 'PlatformScale': {'x': 4.0, 'y': 2.6, 'z': 0.15}})
    SETP({'refPath': bridge['refPath'] + '.Mesh'}, {'OverrideMaterials': [{'refPath': MAT + 'MI_MothPath.MI_MothPath'}]})
    lever = bp('MireLever', BPD + 'Puzzle/BP_Lever', (7400, 0, 160))
    SETP(lever, {'Target': bridge})
    gate = bp('MireGate', BPD + 'Puzzle/BP_Mechanism', (9950, 0, -DROP))
    SETP(gate, {'Mode': 0, 'Required': 1, 'Speed': 1.4})
    plate = bp('MirePlate', BPD + 'Puzzle/BP_PressurePlate', (9650, 0, -DROP))
    SETP(plate, {'Target': gate})
    bp('MireCrate', BPD + 'Puzzle/BP_Crate', (7950, 0, 2))
    # --- start / checkpoint just right of the stump
    T('actor.ActorTools.set_actor_transform', actor=find('PlayerStart'), xform=xf((7650, 0, 100)))
    T('actor.ActorTools.set_actor_transform', actor=find('Checkpoint_Swamp'), xform=xf((7650, 0, 60), (0, 0, 0), (1, 1, 3)))
    # --- the owl only watches in this chapter
    owl = find('Owl')
    if owl: SETP(owl, {'Lethal': False})
    T('asset.AssetTools.save_assets', asset_paths=[])
    out['placed'] = [lab(a) for a in (bridge, lever, gate, plate)]
    return out

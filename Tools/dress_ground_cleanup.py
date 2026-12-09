# Run after Tools/dress_ground.py, as a separate ProgrammaticToolset.execute_tool_script call.
# Removes the stray identity instance the editor appends to each newly created
# InstancedStaticMeshComponent on the "Dress_*" actors (it renders at the actor origin).
import json
P='editor_toolset.toolsets.'
def T(n, **kw):
    return execute_tool(P+n, json.dumps(kw))['returnValue']

def ident(v):
    t=v['transform']; w=t['wPlane']
    return (abs(w['x'])<1e-3 and abs(w['y'])<1e-3 and abs(w['z'])<1e-3
            and t['xPlane']['x']==1 and t['yPlane']['y']==1 and t['zPlane']['z']==1)

def run():
    n=0
    for a in T('scene.SceneTools.find_actors', name='Dress_', tag='', collision_channels=[]):
        for c in T('actor.ActorTools.get_components', actor=a):
            if T('object.ObjectTools.get_class', instance=c)['refPath'].split('.')[-1]!='InstancedStaticMeshComponent':
                continue
            inst=json.loads(T('object.ObjectTools.get_properties', instance=c, properties=['PerInstanceSMData']))['PerInstanceSMData']
            keep=[v for v in inst if not ident(v)]
            if len(keep)!=len(inst):
                T('object.ObjectTools.set_properties', instance=c, values=json.dumps({'PerInstanceSMData':keep}))
                n+=len(inst)-len(keep)
    return {'removed':n}

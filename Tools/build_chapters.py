# Builds the four chapter maps from L_DrownedGrove.
# Run through the Unreal MCP ProgrammaticToolset.execute_tool_script (paste the file contents).
# Each chapter = a copy of the full level trimmed to its zone, plus puzzle actors.
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
S='editor_toolset.toolsets.scene.SceneTools.'
A='editor_toolset.toolsets.actor.ActorTools.'
O='editor_toolset.toolsets.object.ObjectTools.'
M='/Game/DrownedGrove/Maps/'
PZ='/Game/DrownedGrove/Blueprints/Puzzle/'
def X(p,n,**kw):
    return execute_tool(p+n, json.dumps(kw))['returnValue']
def setp(o,v): X(O,'set_properties', instance=o, values=json.dumps(v))

GLOBAL={'WorldSettings1','Brush1','DirectionalLight','SkyAtmosphere','SkyLight','ExponentialHeightFog',
        'VolumetricCloud','PlayerStart','PP_Mood','KillZone_Water','BuoyancyManager0','DefaultPhysicsVolume0',
        'GameplayDebuggerPlayerManager0','Actor','AbstractNavData-Default'}

# label: (class asset or 'cube', loc, extra)
CH = {
 'L_Ch1_Shore': dict(rng=(-1500,3990), start=(-300,0,100), exit=3700, items=[
   ('Ledge','cube',(-700,0,80),dict(scale=(4.0,2.6,1.6),mat='MI_Ground_Rock')),
   ('ShoreGate','BP_Mechanism',(232,0,0),dict(props={'Speed':1.2})),
   ('ShoreLever','BP_Lever',(-780,0,160),dict(props={'Target':'ShoreGate'})),
   ('ShoreCrate','BP_Crate',(-150,0,2),{}),
 ]),
 'L_Ch2_Hollow': dict(rng=(3200,7400), start=(3400,0,100), exit=7150, items=[
   ('RootGate','BP_Mechanism',(4620,0,0),dict(props={'Required':2})),
   ('MothStep3','BP_Mechanism',(4380,0,73),dict(mode1=(2.2,1.6),props={'Next':'RootGate'})),
   ('MothStep2','BP_Mechanism',(4160,0,-7),dict(mode1=(1.3,1.4),props={'Next':'MothStep3'})),
   ('MothStep1','BP_Mechanism',(3960,0,-97),dict(mode1=(1.3,1.4),props={'Next':'MothStep2'})),
   ('Brazier1','BP_Brazier',(3720,0,0),dict(props={'Target':'MothStep1'})),
   ('Brazier2','BP_Brazier',(4400,0,261),dict(props={'Target':'RootGate'})),
   ('HeavyDoor','BP_Mechanism',(6950,0,0),dict(props={'Speed':1.6})),
   ('CavePlate','BP_PressurePlate',(6200,0,0),dict(props={'Target':'HeavyDoor'})),
   ('CaveCrate','BP_Crate',(5960,0,2),{}),
 ]),
 'L_Ch3_Mire': dict(rng=(7200,11000), start=(7450,0,100), exit=10950, items=[
   ('Reeds1','BP_HideSpot',(8100,0,0),{}),
   ('Reeds2','BP_HideSpot',(8800,0,0),{}),
   ('Reeds3','BP_HideSpot',(9550,0,0),{}),
   ('Reeds4','BP_HideSpot',(10300,0,0),{}),
   ('MireGate','BP_Mechanism',(10750,0,0),dict(props={'Speed':1.4})),
   ('MireLever','BP_Lever',(10140,0,0),dict(props={'Target':'MireGate'})),
 ]),
 'L_Ch4_Falls': dict(rng=(10900,16100), start=(11150,0,100), exit=None, items=[
   ('TheDark','BP_Chaser',(12950,0,0),dict(props={'ActivateX':13700.0,'StopX':15150.0,'Speed':330.0})),
   ('FallsGate','BP_Mechanism',(14620,0,0),dict(props={'Speed':3.0})),
   ('FallsLever','BP_Lever',(14320,0,0),dict(props={'Target':'FallsGate'})),
 ]),
}

def build(name, cfg):
    log=[]
    X(AS,'duplicate', path=M+'L_DrownedGrove', new_path=M+name)
    X(AS,'save_assets', asset_paths=[M+name])
    X(S,'load_level', level_path=M+name)
    x0,x1=cfg['rng']
    for a in X(S,'find_actors', name='', tag='', collision_channels=[]):
        lab=X(A,'get_label', actor=a)
        if lab in GLOBAL: continue
        x=X(A,'get_actor_transform', actor=a)['location']['x']
        if x<x0 or x>=x1:
            X(S,'remove_from_scene', actor=a)
    ps=X(S,'find_actors', name='PlayerStart', tag='', collision_channels=[])
    s=cfg['start']
    X(A,'set_actor_transform', actor=ps[0], xform={'location':{'x':s[0],'y':s[1],'z':s[2]}})
    placed={}
    for lab,cls,loc,ex in cfg['items']:
        xf={'location':{'x':loc[0],'y':loc[1],'z':loc[2]}}
        if cls=='cube':
            sc=ex['scale']; xf['scale']={'x':sc[0],'y':sc[1],'z':sc[2]}
            act=X(S,'add_to_scene_from_asset', asset_path='/Engine/BasicShapes/Cube', name=lab, xform=xf)
            for c in X(A,'get_components', actor=act):
                setp(c,{'OverrideMaterials':[{'refPath':'/Game/DrownedGrove/Materials/%s.%s'%(ex['mat'],ex['mat'])}]})
        else:
            act=X(S,'add_to_scene_from_asset', asset_path=PZ+cls, name=lab, xform=xf)
        X(A,'set_label', actor=act, label=lab)
        X(S,'set_actor_folder', actor=act, folder_path='Puzzles')
        placed[lab]=act
        if 'mode1' in ex:
            sx,sy=ex['mode1']
            # slab size goes through PlatformScale (applied by the construction script):
            # a per-instance Mesh RelativeScale3D override only kept its X after a save/reload
            setp(act,{'Mode':1,'GlowMax':2500.0,'PlatformScale':{'x':sx,'y':sy,'z':0.15}})
            for c in X(A,'get_components', actor=act):
                if c['refPath'].endswith('.Mesh'):
                    setp(c,{'OverrideMaterials':[{'refPath':'/Game/DrownedGrove/Materials/MI_MothPath.MI_MothPath'}]})
    for lab,cls,loc,ex in cfg['items']:
        props=dict(ex.get('props',{}))
        for k,v in list(props.items()):
            if isinstance(v,str): props[k]=placed[v]
        if props:
            try: setp(placed[lab], props)
            except Exception as e: log.append(lab+': '+str(e)[:150])
    if cfg['exit'] is not None:
        ex=X(S,'add_to_scene_from_asset', asset_path=PZ+'BP_ChapterExit', name='ChapterExit', xform={'location':{'x':cfg['exit'],'y':0,'z':0}})
        X(A,'set_label', actor=ex, label='ChapterExit')
        X(S,'set_actor_folder', actor=ex, folder_path='Puzzles')
    X(AS,'save_assets', asset_paths=[])
    return log

def run():
    out={}
    for name,cfg in CH.items():
        try: out[name]=build(name,cfg) or 'ok'
        except Exception as e: out[name]='ERR '+str(e)[:300]
    return out

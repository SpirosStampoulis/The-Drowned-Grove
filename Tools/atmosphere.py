# "One place" atmosphere pass: ground and background read as a single space.
#
# Technique: atmospheric (aerial) perspective. Distant things dissolve into one fog
# colour that matches the ground, the bright sky and clouds are removed so there is no
# horizon seam, and a colour grade keeps one limited palette.
#
# Run through the Unreal MCP ProgrammaticToolset.execute_tool_script with the chapter
# map loaded. Safe to run again: it only sets values. LOOK holds every value, so a
# chapter can be tuned by editing it and re-running.
import json
LOOK = {
    # Exponential Height Fog: a dense, low layer plus a thinner layer that reaches up
    # past the tree tops; both use a dark blue-grey close to the ground's colour
    'fog': {
        'FogDensity': 0.06, 'FogHeightFalloff': 0.07, 'StartDistance': 250.0, 'FogMaxOpacity': 1.0,
        'FogInscatteringLuminance': {'r': 0.042, 'g': 0.050, 'b': 0.058, 'a': 1.0},
        'SecondFogData': {'fogDensity': 0.025, 'fogHeightFalloff': 0.01, 'fogHeightOffset': 0.0},
        'bEnableVolumetricFog': True, 'VolumetricFogDistance': 6000.0, 'VolumetricFogExtinctionScale': 1.6,
        'VolumetricFogAlbedo': {'r': 0.85, 'g': 0.9, 'b': 0.95, 'a': 1.0},
        'VolumetricFogScatteringDistribution': 0.35, 'FogCutoffDistance': 0.0,
    },
    'clouds_hidden': True,          # VolumetricCloud: bright patches between the trees
    'sky_luminance': 0.2,           # SkyAtmosphere SkyLuminanceFactor (dims the sky)
    'skylight': 1.1,                # SkyLight intensity (was 2: flat, even light everywhere)
    'moon': 0.6,                    # DirectionalLight intensity (was 1)
    'moon_volumetric': 0.35,        # how much the moon lights the volumetric fog
    # per-light overrides by actor label (Ch1: the far village light was a white
    # hotspot in the fog; now a faint warm glow in the distance)
    'lights': {
        'Env_VillageLight': {'Intensity': 9000.0, 'LightColor': {'r': 1.0, 'g': 0.66, 'b': 0.38, 'a': 1.0},  # 0-1, not 0-255
                             'VolumetricScatteringIntensity': 0.5},
    },
    # colour grade on Env_PostFX
    'post': {
        'ColorSaturation': {'x': 0.6, 'y': 0.64, 'z': 0.7, 'w': 1.0},
        'ColorContrast': {'x': 1.0, 'y': 1.0, 'z': 1.0, 'w': 1.0},
        'ColorGainShadows': {'x': 0.95, 'y': 1.03, 'z': 1.12, 'w': 1.0},
        'SceneFringeIntensity': 0.3,
        'VignetteIntensity': 0.75,
    },
}
# Per-chapter changes on top of LOOK, picked by the open map's name. Keys replace
# LOOK's keys of the same name; 'fog' and 'post' are merged key by key.
CHAPTERS = {
    'L_Ch1_Shore': {},
    # Inside the hollow tree: no sky, so the fog is tinted to the dark wood (warm grey
    # with a hint of the cave's teal) and kept a little thinner close to the camera.
    'L_Ch2_Hollow': {
        'fog': {'FogDensity': 0.05, 'FogHeightFalloff': 0.05, 'StartDistance': 300.0,
                'FogInscatteringLuminance': {'r': 0.040, 'g': 0.038, 'b': 0.036, 'a': 1.0},
                'SecondFogData': {'fogDensity': 0.02, 'fogHeightFalloff': 0.01, 'fogHeightOffset': 0.0},
                'VolumetricFogAlbedo': {'r': 0.95, 'g': 0.9, 'b': 0.85, 'a': 1.0}},
        'skylight': 0.9, 'moon': 0.6,
        # the ceiling light shaft (120000 lm) turned the thicker fog solid white
        'lights': {'CaveLightShaft': {'Intensity': 22000.0, 'VolumetricScatteringIntensity': 0.35,
                                      'LightColor': {'r': 0.82, 'g': 0.9, 'b': 1.0, 'a': 1.0}}},
        'post': {'ColorSaturation': {'x': 0.66, 'y': 0.66, 'z': 0.64, 'w': 1.0},
                 'ColorGainShadows': {'x': 0.98, 'y': 1.0, 'z': 1.05, 'w': 1.0}},
    },
}
# the post process volume to grade: Chapter I has Env_PostFX, the others only PP_Mood
POST_ACTORS = ['Env_PostFX', 'PP_Mood']

def look_for(level):
    look = {k: (dict(v) if isinstance(v, dict) else v) for k, v in LOOK.items()}
    for k, v in CHAPTERS.get(level, {}).items():
        if k in ('fog', 'post'): look[k].update(v)
        else: look[k] = v
    return look

def T(n, **kw):
    return execute_tool('editor_toolset.toolsets.' + n, json.dumps(kw))['returnValue']
def SETP(o, d):
    return T('object.ObjectTools.set_properties', instance=o, values=json.dumps(d))
def find(lbl):
    for a in T('scene.SceneTools.find_actors', name=lbl, tag='', collision_channels=[]):
        if T('actor.ActorTools.get_label', actor=a) == lbl: return a
def comp(a, part):
    for c in T('actor.ActorTools.get_components', actor=a):
        if part in c['refPath'].split('.')[-1]: return c
def run():
    level = T('scene.SceneTools.get_current_level')
    level = (level.get('refPath', '') if isinstance(level, dict) else str(level)).split(':')[0].split('.')[0].split('/')[-1]
    LOOK = look_for(level)
    out = {'level': level}
    f = find('ExponentialHeightFog')
    SETP(comp(f, 'Fog'), LOOK['fog']); out['fog'] = 1
    v = find('VolumetricCloud')
    if v: SETP(v, {'bHidden': LOOK['clouds_hidden']}); out['clouds_hidden'] = LOOK['clouds_hidden']
    s = find('SkyAtmosphere')
    if s:
        k = LOOK['sky_luminance']
        SETP(comp(s, 'Sky'), {'SkyLuminanceFactor': {'r': k, 'g': k, 'b': k, 'a': 1.0}}); out['sky'] = k
    sl = find('SkyLight')
    if sl: SETP(comp(sl, 'Sky'), {'Intensity': LOOK['skylight']})
    d = find('DirectionalLight')
    if d: SETP(comp(d, 'Light'), {'Intensity': LOOK['moon'], 'VolumetricScatteringIntensity': LOOK['moon_volumetric']})
    for lbl, vals in LOOK.get('lights', {}).items():
        a = find(lbl)
        if a: SETP(comp(a, 'Light'), vals); out[lbl] = 1
    p = next((x for x in (find(n) for n in POST_ACTORS) if x), None)
    if p:
        s = json.loads(T('object.ObjectTools.get_properties', instance=p, properties=['Settings']))['Settings']
        for k, val in LOOK['post'].items():
            s['bOverride_' + k] = True
            s[k[0].lower() + k[1:]] = val
        SETP(p, {'Settings': s}); out['post'] = 1
    T('asset.AssetTools.save_assets', asset_paths=[])
    return out

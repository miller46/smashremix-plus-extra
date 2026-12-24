"""Blender 5.2 authoring and matched scene replay. Run through the heavy lease."""
import hashlib
import json
import math
import os
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
sys.path.append(str(ROOT/'.venv/Lib/site-packages'))
from seed import BASE, TEMP, MIXED
from scripts.blitz_humanoid.profile import load_profile
from scripts.blitz_humanoid.export_animation import export_action
from scripts.blitz_humanoid.animation import serialize_tracks
from scripts.ninja_gait_export import compact, sample
from scripts.scorpion.air_layout import body_scripts
from scripts.scorpion.source_contract import curves, action_fingerprint

PROFILE = load_profile(BASE/'profile.json')
LIBRARY = BASE/'motions.blend'


def save_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False)+'\n', encoding='utf8', newline='\n')


def load(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    return bpy.data.objects['HumanoidRig']


def save(path):
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    return load(path)


def key_clip(rig, name, poses):
    """Bake solved poses, preserving Euler winding through the crouch."""
    rig.animation_data.action = None
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    rig.animation_data.action = action
    samples = {}
    for bone in rig.pose.bones:
        if bone.bone['runtime_joint'] in PROFILE['authoring']['immutable_joints']:
            continue
        rotation = []
        for pose in poses:
            m = pose[bone.name]
            rotation.append(m.to_euler('XYZ', rotation[-1]) if rotation else m.to_euler('XYZ'))
        samples[bone.path_from_id('rotation_euler')] = rotation
        bone.keyframe_insert('rotation_euler', frame=0, group=bone.name)
        if bone.name == 'pelvis':
            samples[bone.path_from_id('location')] = [p[bone.name].translation for p in poses]
            bone.keyframe_insert('location', frame=0, group=bone.name)
    for c in curves(action):
        pts = [coord for i, v in enumerate(samples[c.data_path]) for coord in (i, v[c.array_index])]
        c.keyframe_points.add(len(poses)-1)
        c.keyframe_points.foreach_set('co', pts)
        for k in c.keyframe_points:
            k.interpolation = 'LINEAR'
        c.update()
    rig.animation_data.action = None
    return action


def gestures(rig, bindings):
    """Bend the legs under a retreating hip with both boots locked in guard.
    Work in Blender coordinates. The rig faces -Y and Z is up.
    """
    scene = bpy.context.scene
    idle = sample(rig, scene, bpy.data.actions['BASE_IDLE'], 0)
    bones = rig.pose.bones
    ref = {b.name: b.matrix.copy() for b in bones}
    rig.animation_data.action = None

    def solve(start, mid, end, new_start, new_end, guide):
        a,b,c = [ref[s].translation for s in (start,mid,end)]
        line = new_end-new_start
        axis = line.normalized()
        r = ((b-a).length_squared-(c-b).length_squared+line.length_squared)/(2*line.length)
        height = math.sqrt(max(0,(b-a).length_squared-r*r))
        plane = (guide-axis*guide.dot(axis)).normalized()
        joint = new_start+axis*r+plane*height
        for k,orig,now,pos in [(start,b-a,joint-new_start,new_start),(mid,c-b,new_end-joint,joint)]:
            m = orig.rotation_difference(now).to_matrix().to_4x4() @ ref[k]
            m.translation = pos
            bones[k].matrix = m
            bpy.context.view_layer.update()

    def pose(depth=0, lift=0, nod=0):
        for b in bones:
            b.matrix_basis = idle[b.name]
        bpy.context.view_layer.update()
        if depth:
            delta = Vector((0,.128,-.355))*depth
            bones['pelvis'].matrix = Matrix.Translation(delta) @ ref['pelvis']
            bpy.context.view_layer.update()
            for side, sign in [('L',1),('R',-1)]:
                a,b,c,d = [k+'.'+side for k in ('thigh','shin','ankle','foot')]
                foot = ref[c].translation
                old = ref[b].translation-ref[a].translation
                axis = (foot-ref[a].translation).normalized()
                pole = (old-axis*axis.dot(old)).normalized()
                solve(a,b,c,ref[a].translation+delta,foot,
                      pole.lerp(Vector((sign*.48,-1,0)),depth*.72))
                bones[c].matrix = ref[c]
                bpy.context.view_layer.update()
            upper = ref['spine'].copy()
            lean = Matrix.Rotation(depth*.35,4,'X') @ upper
            lean.translation = upper.translation+delta
            bones['spine'].matrix = lean
            bpy.context.view_layer.update()
        if lift:
            shoulder = ref['upper_arm.L'].translation
            target = ref['hand.L'].translation.lerp(shoulder+Vector((.082,-.276,.466)),lift)
            line = ref['hand.L'].translation-shoulder
            old = ref['forearm.L'].translation-shoulder
            pole = (old-old.project(line)).normalized()
            solve('upper_arm.L','forearm.L','hand.L',shoulder,target,
                  pole.lerp(Vector((1,-.45,-.3)),lift))
            bones['head'].rotation_euler.rotate_axis('X',nod*.12)
            bpy.context.view_layer.update()
        return {b.name:b.matrix_basis.copy() for b in bones}

    def ease(t):
        t = max(0,min(1,t))
        return t*t*(3-2*t)
    down = [pose(ease(t/8)) for t in range(9)]
    hold = [pose(1-.035*math.sin(math.pi*t/72)**2) for t in range(73)]
    for name,frames in [('CROUCH',down),('CROUCH_IDLE',hold),('CROUCH_END',down[::-1])]:
        key_clip(rig, 'BASE_'+name, frames)
        bindings[name] = dict(action='BASE_'+name, loop=name=='CROUCH_IDLE')
    wave = [pose(lift=ease((t-2)/14)*ease((56-t)/15), nod=math.sin(math.pi*(t-15)/14)**2)
            for t in range(61)]
    salute = key_clip(rig,'SALUTE',wave)
    salute.pose_markers.new('CANCEL').frame=60
    taunt = bpy.data.actions['BASE_TAUNT']
    taunt.pose_markers.remove(taunt.pose_markers['VOICE'])


def seed():
    if LIBRARY.exists():
        raise ValueError('Refusing to overwrite an edited motion library')
    bindings = json.loads((TEMP/'sources.json').read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 60
    scene.frame_start = 0
    with bpy.data.libraries.load(str(TEMP/'rig.blend'),link=False) as (_, dest):
        dest.objects = ['HumanoidRig']
    rig = dest.objects[0]
    scene.collection.objects.link(rig)
    rig.animation_data_clear()
    rig.animation_data_create()
    for act in list(bpy.data.actions):
        bpy.data.actions.remove(act)
    with bpy.data.libraries.load(str(TEMP/'actions.blend'),link=False) as (source, dest):
        dest.actions = [v['action'] for v in bindings.values()]
    for (slot,entry),action in zip(bindings.items(),dest.actions):
        assert action.name == entry['action']
        action.name = 'BASE_'+slot
        action.use_fake_user = True
        bindings[slot] = dict(action=action.name, loop=entry['loop'])
    gestures(rig,bindings)
    save_json(BASE/'bindings.json',bindings)
    rig.show_in_front = False
    sample(rig,scene,bpy.data.actions['BASE_IDLE'],0)
    save(LIBRARY)


def export_motion(rig, action, slot, loop, out):
    raw, report = export_action(PROFILE,rig,action,loop=loop)
    body, tolerance = compact(raw,12500)
    native = body
    if slot in MIXED:
        parts = body_scripts(body)
        root = (BASE/'roots'/(slot+'.bin')).read_bytes()
        native = serialize_tracks({0:root,**{i+1:parts[i] for i in range(25)}},26)
    if len(native)>13648:
        raise ValueError((slot,len(native)))
    (out/(action.name+'.body')).write_bytes(body)
    (out/(action.name+'.bin')).write_bytes(native)
    return dict(action=action.name,loop=loop,duration_ticks=report['duration_ticks'],
                markers={m.name:m.frame for m in action.pose_markers},
                sha256=hashlib.sha256(native).hexdigest(),tolerance=tolerance,
                source=action_fingerprint(action))


def library(out):
    rig = load(LIBRARY)
    out.mkdir(parents=True,exist_ok=True)
    info = {}
    slots = json.loads((BASE/'bindings.json').read_bytes())
    for slot,entry in [*slots.items(),('TAUNT',dict(action='SALUTE',loop=False))]:
        action = bpy.data.actions[entry['action']]
        info[action.name] = export_motion(rig,action,slot,entry['loop'],out)
        print(action.name,info[action.name]['duration_ticks'],flush=True)
    save_json(out/'library.json',info)


def compare_source(out):
    """Measure the final reduced streams against the reopened, evaluated rig."""
    import numpy as np
    from refine import Human
    from scripts.blitz_humanoid.animation import decode_tracks
    from scripts.scorpion.audit_specials import worlds
    rig = load(LIBRARY)
    actor = Human(PROFILE,rig)
    axis = Matrix(PROFILE['authoring_to_runtime']).to_4x4()
    scene = bpy.context.scene
    checks = {}
    for name,entry in json.loads((out/'library.json').read_bytes()).items():
        action = bpy.data.actions[name]
        assert action_fingerprint(action)==entry['source']
        tracks = decode_tracks((out/(name+'.body')).read_bytes(),26)
        sample(rig,scene,action,0)
        errors = []
        for tick in range(entry['duration_ticks']+1):
            scene.frame_set(tick)
            evaluated = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
            desired = [axis @ evaluated.pose.bones[j['name']].matrix @ actor.inverse[i] @ actor.rest[i]
                       for i,j in enumerate(actor.joints[:25])]
            actual = np.array(worlds(tracks,tick,PROFILE)[:25])
            errors.append(np.linalg.norm((np.array(desired)-actual)[:,:3,3],axis=1))
        worst = np.unravel_index(np.argmax(errors),np.shape(errors))
        checks[name] = dict(samples=len(errors),max_joint_error=float(np.max(errors)),
                            tick=int(worst[0]),joint=int(worst[1]))
    save_json(out/'precision.json',checks)
    print('Source comparison',len(checks),sum(v['samples'] for v in checks.values()),
          max(v['max_joint_error'] for v in checks.values()))


if __name__ == '__main__':
    if os.environ.get('BLITZ_HEAVY_LOCK_HELD') != '1':
        raise RuntimeError('Use scripts/heavy_resource.py')
    mode,output = sys.argv[sys.argv.index('--')+1:]
    if mode=='seed':
        seed()
    if mode=='refine':
        from refine import revise
        revise(PROFILE,LIBRARY,load,save,key_clip)
        bindings = json.loads((BASE/'bindings.json').read_bytes())
        for slot in ('FALL','FALL_AERIAL'):
            bindings[slot]['loop']=True
        save_json(BASE/'bindings.json',bindings)
    if mode=='plant':
        from refine import plant
        plant(PROFILE,LIBRARY,load,save,key_clip)
    if mode=='compare':
        compare_source(Path(output))
    elif mode=='polish':
        from polish import bake
        stage = Path(output).resolve()
        bake(PROFILE,stage/'H03.blend',stage/'candidate.blend',load,save,key_clip)
        LIBRARY = stage/'candidate.blend'
        library(stage/'shared')
    elif mode in ('seed','library','refine','plant'):
        library(Path(output))
    elif mode=='fit':
        from fit import fit
        fit(Path(output),PROFILE,load,save)
    else:
        raise ValueError(mode)

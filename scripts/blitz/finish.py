"""Bake the Blitz finishing passes into editable Actions using the existing rig.

Run in Blender 5.2 with the previous checkpoint open, then use build-blitz.ps1
for the complete saved-scene export and scoped build. Coordinates in the poses
below are model units (lateral, height, forward), before the 1.05 game scale.
"""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.blitz import author_movement_polish_v3 as source
from scripts.blitz_humanoid.export_animation import _curves, validate_rig
from scripts.blitz_humanoid.profile import load_profile

smooth = source.smooth
mix = source.mix
rig = bpy.data.objects['HumanoidRig']
package = Path(bpy.data.filepath).parent
bindings = json.loads((package / 'animation_sources.json').read_bytes())
profile = load_profile(package / 'profile.json')
original = {slot: bpy.data.actions[b['action']] for slot,b in bindings.items()}
rest = {}
for bone in rig.data.bones:
    rest[bone.name] = (bone.parent.matrix_local.inverted() @ bone.matrix_local
                       if bone.parent else bone.matrix_local.copy())
samples = {}


def at(slot, t=0):
    if (slot,t) not in samples:
        samples[slot,t] = source.sample(rig, bpy.data.actions['BLITZ_IDLE'] if slot=='IDLE' else original[slot], t)
    return samples[slot,t]


def chain(pose, name):
    parent = rig.pose.bones[name].parent
    return (world(pose, parent.name) if parent else Matrix.Identity(4)) @ rest[name]


def world(pose, name):
    loc, angles, scale = pose[name]
    return chain(pose, name) @ Matrix.LocRotScale(loc, angles, scale)


def put(p, name, rotation):
    loc, angles, scale = p[name]
    local = chain(p,name).to_quaternion().inverted() @ rotation
    p[name] = loc, local.to_euler('XYZ', angles), scale


def rotate(p, name, pitch=0, twist=0, lean=0):
    delta = Quaternion((0,0,1),twist) @ Quaternion((1,0,0),pitch) @ Quaternion((0,1,0),lean)
    put(p, name, delta @ world(p,name).to_quaternion())


def point(x, y, z):
    return Vector((x,-z,y)) * .003


def shift(p, y=0, z=0, x=0):
    loc, ang, scale = p['pelvis']
    p['pelvis'] = loc + chain(p,'pelvis').to_quaternion().inverted() @ point(x,y,z), ang, scale


def solve(p, limb, side, target, pole, rotation=None):
    # Rotate the actual child-origin vectors. The passive ankle between shin
    # and cleat means a Blender bone tail alone gives the wrong contact point.
    names = ('thigh','shin','foot') if limb=='leg' else ('upper_arm','forearm','hand')
    a,b,c = [f'{n}.{side}' for n in names]
    m, mid, end = (world(p,n) for n in (a,b,c))
    start = m.translation
    l = (mid.translation-start).length
    r = (end.translation-mid.translation).length
    ray = target-start
    d = min(l+r-.001,max(abs(l-r)+.001,ray.length))
    ray.normalize()
    h = (d*d+l*l-r*r)/(2*d)
    bend = (pole-ray*pole.dot(ray)).normalized()
    elbow = start+ray*h+bend*math.sqrt(max(0,l*l-h*h))
    for n, child, tip in [(a,b,elbow),(b,c,start+ray*d)]:
        frame = world(p,n)
        direction = world(p,child).translation-frame.translation
        turn = direction.rotation_difference(tip-frame.translation)
        put(p,n,turn @ frame.to_quaternion())
    if rotation is not None:
        put(p,c,rotation)


def hand(p, side, y, z, x=100, back=-70, down=-145):
    sign = 1 if side=='L' else -1
    solve(p,'arm',side,point(sign*x,y,z),point(sign*110,down,back))


def stance(drop=60, advance=0, bend=.24, twist=0, width=20, stride=54, lateral=0):
    p = at('IDLE').copy()
    shift(p,-drop,advance,lateral)
    rotate(p,'pelvis',twist=twist*.42)
    rotate(p,'spine',bend,twist*.58)
    rotate(p,'head',-bend*.75,-twist*.65)
    for side,sign in [('L',1),('R',-1)]:
        boot = world(at('IDLE'),'foot.'+side)
        target = boot.translation + point(sign*width,0,sign*stride)
        solve(p,'leg',side,target,point(sign*75,5,270),boot.to_quaternion())
    return p


def keys(t, *knots):
    for (start,a),(end,b) in zip(knots,knots[1:]):
        if t<=end:
            return mix(a,b,smooth((t-start)/(end-start)))
    return knots[-1][1]


def crouch(phase=0):
    breath = math.sin(phase)
    p = stance(142+6*breath,16+3*breath,.58+.045*breath,-.19,37,79,5*breath)
    hand(p,'R',46,124,106)
    hand(p,'L',282+10*breath,178,144)
    rotate(p,'head',.035*breath,.11*math.sin(phase*2))
    return p


def tackle(slot,t,n):
    if slot=='DSP_AIR':
        if t<8:
            return mix(at('FALL'),at(slot,t),smooth(t/8))
        if t<=25:
            return at(slot,t)
        # No push-up on an invisible floor. Gather the knees under the pads.
        tuck = at('FALL',8).copy()
        rotate(tuck,'spine',.28)
        rotate(tuck,'thigh.R',-.36)
        return keys(t,(25,at(slot,25)),(37,tuck),(n-1,at('FALL')))
    if t>37:
        return mix(at(slot,t),ready(),smooth((t-37)/8))
    if t>=15:
        return at(slot,t)
    load = stance(94,-18,.40,-.14,8,19)
    hand(load,'R',248,80)
    hand(load,'L',347,144)
    drive = stance(117,84,.95,.10,9,24)
    hand(drive,'R',244,209,136)
    hand(drive,'L',298,220,139)
    if t<=8:
        return keys(t,(0,ready()),(4,load),(8,drive))
    # Root travel starts on tick nine. Delay the trailing boot until then,
    # peeling both soles up as the body passes over the line of scrimmage.
    u = (t-8)/7
    p = mix(drive,at(slot,t),u*(2-u))
    for side,sign in [('R',-1),('L',1)]:
        push = world(drive,'foot.'+side)
        last = world(at(slot,t),'foot.'+side)
        weight = smooth((t-9)/6)
        target = push.translation.lerp(last.translation,min(1.,(t-9)/5.5))
        target.z = push.translation.z*(1-weight)+last.translation.z*weight
        solve(p,'leg',side,target,point(sign*80,-135,125),
              push.to_quaternion().slerp(last.to_quaternion(),weight))
    return p


def bake(slot, painter):
    old = original[slot]
    n = round(old.frame_range[1])
    assert old.frame_range[0]==0
    frames = [painter(slot,t,n) for t in range(n+1)]
    if bindings[slot]['loop']:
        frames[-1] = frames[0]
    action = old.copy()
    action.name = 'BLITZ_FINISH_' + slot
    action.use_fake_user = True
    action['parent_action'] = old.name
    for c in _curves(action):
        c.keyframe_points.clear()
    source.assign(rig,action)
    previous = {}
    for t,frame in enumerate(frames):
        for joint in profile['joints']:
            if joint['index'] in profile['authoring']['immutable_joints']:
                continue
            name = joint['name']
            bone = rig.pose.bones[name]
            loc,ang,_ = frame[name]
            ang = ang.to_quaternion().to_euler('XYZ',previous.get(name,ang))
            previous[name] = ang.copy()
            bone.rotation_euler = ang
            bone.keyframe_insert('rotation_euler',frame=t,group=name)
            if name=='pelvis':
                bone.location = loc
                bone.keyframe_insert('location',frame=t,group=name)
    for curve in _curves(action):
        for k in curve.keyframe_points:
            k.interpolation='LINEAR'
    validate_rig(profile,rig,action)
    bindings[slot]['action'] = action.name
    print('Baked',slot,n,flush=True)


def main():
    stage, dest = sys.argv[sys.argv.index('--')+1:]
    dest = Path(dest).resolve()
    assert dest != package and dest.is_dir()
    before = {a.name:source.sha(source.canonical(source.action_record(a))) for a in bpy.data.actions}
    control = source.context(rig)
    model = source.sha(source.canonical(source.assets(rig)))
    for slots, painter in passes[stage]:
        for slot in slots.split():
            bake(slot,painter)
    source.restore(rig,control)
    assert model==source.sha(source.canonical(source.assets(rig)))
    assert all(source.sha(source.canonical(source.action_record(bpy.data.actions[name])))==v
               for name,v in before.items())
    (dest/'animation_sources.json').write_text(json.dumps(bindings,indent=2)+'\n', encoding='utf-8')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/'blitz.blend'),check_existing=False,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(dest/'blitz.blend'),load_ui=False,use_scripts=False)
    assert model==source.sha(source.canonical(source.assets(bpy.data.objects['HumanoidRig'])))
    assert all(source.sha(source.canonical(source.action_record(bpy.data.actions[name])))==v
               for name,v in before.items())
    print('Preserved',len(before),'actions, all meshes and rig. Total',len(bpy.data.actions),flush=True)


passes = {'B01': [('DSP_GROUND DSP_AIR',tackle)]}


def ready(phase=0):
    breath = math.sin(phase)
    p = stance(43+6*breath,6,.22+.04*breath,-.13,16,53,7*math.sin(phase*2))
    hand(p,'L',369+8*breath,137,133)
    hand(p,'R',328-5*breath,74,123)
    rotate(p,'head',-.05*breath,.24*math.sin(phase)**3)
    return p


def descent(special,phase=0):
    p = at('FALL',0).copy()
    u = math.sin(phase)
    rotate(p,'spine',.06+.05*u)
    rotate(p,'head',.19-.05*u)
    if special:
        hand(p,'R',543+22*u,92,212,32,-48)
        hand(p,'L',562-19*u,129,180,15,-50)
        rotate(p,'thigh.L',-.41+.13*u)
        rotate(p,'thigh.R',.28-.11*u)
        rotate(p,'shin.R',.4)
    else:
        rotate(p,'upper_arm.R',.2*u)
        rotate(p,'thigh.R',-.1+.15*u)
        rotate(p,'shin.L',.2-.12*u)
    return p


def movement(s,t,n):
    phase = math.tau*t/n
    if s=='IDLE':
        return ready(phase)
    if s=='CROUCH_IDLE':
        return crouch(phase)
    if s in ('CROUCH','CROUCH_END'):
        return mix(ready(),crouch(),smooth((t if s=='CROUCH' else n-t)/n))
    if s=='WALK':
        # Keep the two steps low, transfer weight over the stance foot.
        p = stance(44+10*math.cos(phase*2),3,.19,-.18*math.cos(phase),10,0,14*math.sin(phase))
        for side,sg in [('L',1),('R',-1)]:
            boot=world(at('IDLE'),'foot.'+side)
            lift=max(0,-sg*math.sin(phase))
            solve(p,'leg',side,boot.translation+point(13*sg,54*lift,124*sg*math.cos(phase)),
                  point(sg*75,12,240),boot.to_quaternion())
            hand(p,side,328+30*lift,70-88*sg*math.cos(phase),139)
        return p
    if s=='DASH':
        return mix(ready(),at(s,t),smooth(t/7))
    if s=='RUN_BRAKE':
        plant=stance(111,46,.36,.2,22,105)
        hand(plant,'L',368,122,140)
        hand(plant,'R',299,-80,155)
        return keys(t,(0,at('RUN')),(7,plant),(n-1,ready()))
    if s in ('FALL','FALL_SPECIAL'):
        return descent(s.endswith('SPECIAL'),phase)
    if s.startswith('LANDING'):
        heavy=s.endswith('SPECIAL')
        load=stance(141 if heavy else 110,23,.68 if heavy else .46,-.14,28,66)
        hand(load,'L',157 if heavy else 218,180,112)
        hand(load,'R',187,100,176)
        return keys(t,(0,descent(heavy)),(4 if heavy else 3,load),(n-1,ready()))
    if s.startswith('USP_'):
        return mix(at(s,t),descent(True),smooth((t-26)/12))
    if s=='JUMP_SQUAT':
        return keys(t,(0,ready()),(2,stance(99,-11,.36)),(4,at('JUMP')))
    if s.startswith('JUMP'):
        return mix(at(s,t),descent(False),smooth((t-n*.54)/(n*.4)))
    raise KeyError(s)


def ground(s,t,n):
    a = ready()
    m = {k.name:k.frame for k in original[s].pose_markers}
    on,off = m['HIT_1_ON'],m['HIT_1_OFF']
    load = stance(77,-12,.28,-.32)
    hand(load,'L',355,88,139)
    hand(load,'R',337,112)
    if s.startswith('JAB'):
        # The two continuation flags may cut the preceding jab short.
        if s=='JAB1':
            hit = stance(68,43,.34,-.39,20,64)
            hand(hit,'L',337,357,46)
            hand(hit,'R',343,91,126)
            return keys(t,(0,a),(2,load),(on,hit),(off-1,hit),(11,exchange()),(n-1,a))
        if s=='JAB2':
            hit = stance(91,58,.42,-.5,19,67)
            hand(hit,'L',286,330,41)
            hand(hit,'R',355,85,134)
            return keys(t,(0,exchange()),(2,load),(on,hit),(off-1,hit),(12,brace()),(n-1,a))
        hit = stance(121,91,.96,.46,27,82)
        hand(hit,'R',284,268,112)
        hand(hit,'L',295,187,136)
        return keys(t,(0,brace()),(5,load),(on,hit),(off,hit),(21,brace()),(n-1,a))
    if s=='DTILT':
        hit=stance(176,82,.83,.4,43,106)
        hand(hit,'R',87,303,72)
        hand(hit,'L',257,112,156)
        return keys(t,(0,crouch()),(4,brace()),(on,hit),(off-1,hit),(18,crouch()),(n-1,a))
    if s.startswith(('FTILT','FSMASH')):
        angle={'HIGH':2,'MID_HIGH':1,'LOW':-2,'MID_LOW':-1}.get(s[7:] if s.startswith('FSMASH') else s[6:],0)
        strong=s.startswith('FSMASH')
        hit=stance((113 if strong else 76)-25*angle,101 if strong else 57,
                   (.67 if strong else .38)-.14*angle,.55 if strong else .38,29,102 if strong else 68)
        hand(hit,'R',312+angle*74,410 if strong else 357,42)
        hand(hit,'L',332+angle*29,293 if strong else 93,133)
        return keys(t,(0,a),(on-5,brace() if strong else load),(on,hit),(off-2,hit),
                    (off+4,exchange()),(n-1,a))
    if s in ('UTILT','USMASH'):
        hit = stance(20,23,-.15,.38,18,42)
        hand(hit,'R',742,123,51,-101,2)
        hand(hit,'L',650 if s=='USMASH' else 347,132,103)
        return keys(t,(0,a),(on-5,crouch() if s=='USMASH' else load),(on,hit),
                    (off-1,hit),(off+5,exchange()),(n-1,a))
    if s=='DSMASH':
        front = stance(166,49,.82,.48,41,111)
        hand(front,'R',109,310,86)
        rear = stance(160,-44,.45,-1.22,43,98)
        hand(rear,'L',118,-260,100)
        rotate(rear,'head',0,-.48)
        return keys(t,(0,a),(7,load),(on,front),(on+3,front),(off-2,rear),(off+2,rear),(n-1,a))
    raise KeyError(s)


def exchange():
    p=stance(68,19,.34,-.1)
    hand(p,'L',359,194,99)
    hand(p,'R',350,89)
    return p


def brace():
    p=stance(103,-18,.54,-.25,25,76)
    hand(p,'R',314,137,116)
    hand(p,'L',332,147,129)
    return p

passes['B02'] = [
    ('DSP_GROUND DSP_AIR',tackle),
    ('IDLE WALK DASH RUN_BRAKE CROUCH CROUCH_IDLE CROUCH_END JUMP_SQUAT JUMP JUMP_BACK '
     'JUMP_AERIAL JUMP_AERIAL_BACK FALL FALL_SPECIAL LANDING LANDING_SPECIAL USP_GROUND USP_AIR', movement),
    ('JAB1 JAB2 JAB3 DTILT FTILT FTILT_HIGH FTILT_MID_HIGH FTILT_MID_LOW FTILT_LOW '
     'FSMASH FSMASH_HIGH FSMASH_MID_HIGH FSMASH_MID_LOW FSMASH_LOW UTILT USMASH DSMASH', ground)
]


def air_pose(slot):
    p=at('FALL').copy()
    if slot=='NAIR':
        # A compact airborne block, elbows wide and knees apart.
        rotate(p,'spine',.38,-.4)
        rotate(p,'thigh.R',-.48)
        hand(p,'L',422,268,94)
        hand(p,'R',369,249,115)
    if slot=='FAIR':
        p=at('FAIR',11).copy()
        rotate(p,'spine',-.15)
        hand(p,'L',304,287,102)
        hand(p,'R',240,269,131)
    if slot=='BAIR':
        rotate(p,'spine',-.25,-1.06)
        rotate(p,'head',0,-.8)
        rotate(p,'thigh.R',-.42)
        hand(p,'L',438,-348,68,85,-90)
        hand(p,'R',509,193,103)
    if slot=='UAIR':
        rotate(p,'spine',-.33,.23)
        hand(p,'R',772,71,32,-72,-10)
        hand(p,'L',617,171,142)
        rotate(p,'thigh.R',-.56)
    if slot=='DAIR':
        # Fold at the waist and put the padded hips below the cleats.
        p=stance(219,18,.57,.13,26,50)
        for side,sign in [('L',1),('R',-1)]:
            solve(p,'leg',side,point(108*sign,209,223+sign*43),point(sign*46,140,110))
            hand(p,side,399,-64,187)
        rotate(p,'head',.31)
    return p


def air(s,t,n):
    if s.startswith('LANDING_AIR_'):
        direction=s[-1]
        p=stance({'N':97,'B':119,'D':160,'F':133,'U':88}[direction],-14 if direction=='B' else 24,
                 .65 if direction in 'FD' else .35,-.44 if direction=='B' else .18)
        hand(p,'L',194 if direction!='U' else 350,-106 if direction=='B' else 185,164)
        hand(p,'R',71 if direction in 'FD' else 270,155,141)
        recoil=p.copy()
        shift(recoil,45,-9)
        rotate(recoil,'spine',-.13)
        return keys(t,(0,recoil),(3,p),(n-1,ready()))
    m={k.name:k.frame for k in original[s].pose_markers}
    on,off=m['HIT_1_ON'],m['HIT_1_OFF']
    start=at('FALL')
    windup=start.copy()
    rotate(windup,'spine',-.24 if s!='BAIR' else .25,.34 if s in ('NAIR','BAIR') else -.32)
    rotate(windup,'thigh.L',.38)
    hand(windup,'L',487,131,143)
    hand(windup,'R',539,144,137)
    hit=air_pose(s)
    follow=hit.copy()
    rotate(follow,'spine',.095,.16 if s!='BAIR' else -.19)
    rotate(follow,'thigh.L',-.21)
    rotate(follow,'shin.R',.25)
    return keys(t,(0,start),(on-4,windup),(on,hit),(off-1,follow),(n-3,start))


def grapple(s,t,n):
    hold=stance(78,32,.29,-.14)
    hand(hold,'L',347,182,87)
    hand(hold,'R',355,188,82)
    if s=='CATCH':
        reach=stance(109,83,.62,-.11,27,91)
        hand(reach,'L',306,358,87)
        hand(reach,'R',294,337,98)
        return keys(t,(0,ready()),(3,brace()),(6,reach),(9,reach),(15,hold),(n-1,ready()))
    back=s=='THROW_B'
    lift=stance(140,-20,.5,-.3,21,83)
    hand(lift,'L',264,182,87)
    hand(lift,'R',245,171,90)
    heave=stance(30,0,-.58 if back else .18,-.75 if back else .55,30,52)
    hand(heave,'L',670 if back else 463,-119 if back else 334,78)
    hand(heave,'R',687 if back else 445,-122 if back else 338,95)
    follow=stance(84,-36 if back else 63,-.27 if back else .74,-.94 if back else .35,27,84)
    hand(follow,'L',536 if back else 303,-231 if back else 284,118)
    hand(follow,'R',581 if back else 278,-129 if back else 322,120)
    release=original[s].pose_markers['THROW_RELEASE'].frame
    return keys(t,(0,hold),(release-8,lift),(release,heave),(release+5,follow),(n-1,ready()))


def presentation(s,t,n):
    phase=math.tau*t/n
    if s=='CLAP':
        p=stance(37,0,.23+.045*math.cos(phase*2),-.12)
        rotate(p,'head',.31,-.17)
        gap=16+105*(.5+.5*math.cos(phase*2))**1.6
        for side in ('L','R'):
            hand(p,side,408+9*math.sin(phase*2),167,gap)
        return p
    if s=='ENTRY':
        return keys(t,(0,crouch()),(15,crouch(1.2)),(26,brace()),(37,exchange()),(n-1,ready()))
    tall=stance(14,4,-.08,.1,10,36)
    hand(tall,'R',683,36,212)
    hand(tall,'L',691,55,197)
    rotate(tall,'head',-.19)
    if s=='VICTORY':
        spike=stance(117,48,.87,.3,26,79)
        hand(spike,'R',127,214,70)
        hand(spike,'L',404,11,167)
        salute=tall.copy()
        hand(salute,'L',362,55,159)
        hand(salute,'R',745,42,114)
        rotate(salute,'head',.02,-.47)
        return keys(t,(0,ready()),(12,brace()),(22,tall),(29,spike),(39,brace()),
                    (50,salute),(62,tall),(76,salute),(n,ready()))
    pump=stance(35,18,-.08,.26,21,53)
    hand(pump,'R',500,174,120)
    hand(pump,'L',368,101,164)
    chest=pump.copy()
    hand(chest,'R',474,111,12)
    rotate(chest,'spine',-.09)
    rotate(chest,'head',.22)
    if s=='TAUNT':
        return keys(t,(0,ready()),(16,pump),(24,chest),(31,pump),(36,chest),
                    (49,tall),(62,tall),(n-1,ready()))
    scan=ready(1.3)
    rotate(scan,'head',-.2,.52)
    return keys(t,(0,ready()),(17,scan),(29,brace()),(39,pump),(46,chest),
                (58,pump),(65,chest),(78,scan),(n,ready()))


def protect(s,t,n):
    p=stance(97+4*math.sin(math.tau*t/n),8,.41,-.18,18,46)
    hand(p,'L',471,148,62)
    hand(p,'R',453,157,61)
    rotate(p,'head',.16)
    if s=='SHIELD_STUN':
        rotate(p,'spine',-.2*math.sin(math.pi*t/n))
    if s in ('SHIELD_ON','SHIELD_OFF'):
        return mix(ready(),p,smooth((t if s=='SHIELD_ON' else n-t)/n))
    return p


passes['B03'] = [
    ('NAIR FAIR BAIR UAIR DAIR LANDING_AIR_N LANDING_AIR_F LANDING_AIR_B LANDING_AIR_U LANDING_AIR_D',air),
    ('CATCH THROW_F THROW_B',grapple),
    ('ENTRY CSS TAUNT VICTORY CLAP',presentation),
    ('SHIELD_ON SHIELD SHIELD_OFF SHIELD_STUN',protect)
]



def escapes(s,t,n):
    if s.startswith('ROLL_'):
        # A low spin under the tackle. Native TransN still determines travel.
        u = t/n
        sign = 1 if s=='ROLL_F' else -1
        tuck = brace()
        hand(tuck,'L',354,116,65)
        hand(tuck,'R',344,92,42)
        p=mix(ready(),tuck,smooth(min(t,n-t)/8))
        turn=smooth((u-.09)/.82)
        rotate(p,'pelvis',twist=sign*math.tau*turn)
        rotate(p,'thigh.'+('L' if sign==1 else 'R'),.47*math.sin(math.pi*turn))
        return p
    if s.startswith('GETUP_'):
        p = at('DSP_GROUND',30)
        first=stance(142,-38,.37,-.8,27,95)
        hand(first,'L',179,-227,140)
        hand(first,'R',171,112,151)
        second=stance(138,44,.71,.65,26,95)
        hand(second,'R',128,279,112)
        hand(second,'L',261,110,134)
        if s.endswith('_U'):
            first,second=second,first
        return keys(t,(0,p),(8,crouch()),(12,first),(15,first),
                    (21,second),(26,second),(n-1,ready()))
    if s.startswith('LEDGE_ATTACK'):
        # Preserve the native two-part ledge traversal and the attack markers.
        if s.endswith('_1'):
            return mix(crouch(),brace(),smooth(t/n))
        m={k.name:k.frame for k in original[s].pose_markers}
        hit=stance(107,91,.68,.45,25,94)
        hand(hit,'R',239,344,62)
        hand(hit,'L',297,197,109)
        return keys(t,(0,brace()),(m['HIT_1_ON'],hit),(m['HIT_1_OFF']-1,hit),(n-1,ready()))
    if s=='TURN':
        low=brace()
        rotate(low,'head',0,.48)
        return keys(t,(0,ready()),(4,low),(n-1,ready()))
    if s=='TURN_RUN':
        plant=stance(122,62,.69,-.27,30,116)
        hand(plant,'L',229,243,135)
        hand(plant,'R',308,-57,171)
        recover=brace()
        rotate(recover,'head',0,.54)
        return keys(t,(0,at('RUN')),(7,plant),(16,recover),(n-1,at('RUN')))
    raise KeyError(s)


def pass_ball(s,t,n):
    # Keep the old hand, wrist, and projectile at the actual release clock.
    start=ready() if s=='NSP_GROUND' else at('FALL')
    if t<5:
        return mix(start,at(s,t),smooth(t/5))
    return mix(at(s,t),start,smooth((t-23)/10))


def air_exit(s,t,n):
    # Keep the tested flight and meet the updated airborne pose at each end.
    return mix(at(s,t),at('FALL'),smooth(max(1-t/6,(t-n+9)/8)))


def takeoff(s,t,n):
    # Start extending in the squat, then let the arms complete their swing
    # in the air. The native four-tick jump window stays intact.
    lift=stance(17,13,.12,.07,16,42)
    hand(lift,'L',412,170,119)
    hand(lift,'R',373,119,143)
    if s=='JUMP_SQUAT':
        return keys(t,(0,ready()),(2,brace()),(n,lift))
    if s=='USP_GROUND' and t<8:
        return keys(t,(0,ready()),(3,brace()),(6,lift),(8,at(s,8)))
    if s.startswith('USP_') or 'AERIAL' in s:
        lift=at('FALL')
    return mix(lift,at(s,t),smooth(t/8))


passes['B03'] += [
    ('JUMP_SQUAT JUMP JUMP_BACK JUMP_AERIAL JUMP_AERIAL_BACK USP_GROUND USP_AIR',takeoff),
    ('ROLL_F ROLL_B GETUP_ATTACK_D GETUP_ATTACK_U LEDGE_ATTACK_QUICK_1 LEDGE_ATTACK_QUICK_2 '
     'LEDGE_ATTACK_SLOW_1 LEDGE_ATTACK_SLOW_2 TURN TURN_RUN',escapes),
    ('NSP_GROUND NSP_AIR',pass_ball),
    ('DSP_AIR',air_exit)
]


# Refine the airborne silhouette after the first complete packed preview.
# Use absolute foot targets to separate the knees from the shoulders.
def suspended(special=False, phase=0.):
    u=math.sin(phase)
    sway=math.cos(phase)
    p=stance(33,7,.31+.06*u if special else .19+.05*u,-.11)
    shift(p,24+3*u)
    if special:
        feet=[(96+16*u,-131),(53-9*u,48)]
        hand(p,'R',525+31*u,223,150)
        hand(p,'L',552-23*u,-115,213)
        rotate(p,'head',.37-.08*sway)
    else:
        feet=[(57+7*u,103),(143-16*u,-160)]
        hand(p,'L',379-16*u,-78,171)
        hand(p,'R',425+14*u,186,143)
        rotate(p,'head',.19-.055*sway)
    for sign,side,(height,z) in zip((1,-1),('L','R'),feet):
        boot=world(at('IDLE'),'foot.'+side)
        solve(p,'leg',side,point(92*sign,height,z+10*u),
              point(sign*72,48,240),boot.to_quaternion())
        rotate(p,'foot.'+side,.45 if z<0 else .17)
    return p


def line_stance(phase=0):
    # Lower the near shoulder so the glove reaches the turf. Keep the eyes up.
    u=math.sin(phase)
    p=stance(194+7*u,29+3*u,.99+.051*u,.34,42,103,6*u)
    hand(p,'R',37,176,110)
    hand(p,'L',265+11*u,204,146)
    rotate(p,'head',-.09+.04*u,.14*math.sin(phase*2))
    return p


def line_rework(s,t,n):
    if s=='CROUCH_IDLE':
        return line_stance(math.tau*t/n)
    if s in ('CROUCH','CROUCH_END'):
        return mix(ready(),line_stance(),smooth((t if s=='CROUCH' else n-t)/n))
    if s=='ENTRY':
        return keys(t,(0,line_stance()),(15,line_stance(1.2)),(26,brace()),
                    (37,exchange()),(n-1,ready()))
    if s=='DSMASH':
        reverse=stance(181,-48,.36,1.18,43,98)
        hand(reverse,'L',153,-309,94)
        hand(reverse,'R',220,173,142)
        rotate(reverse,'head',0,.86)
        off=original[s].pose_markers['HIT_1_OFF'].frame
        return keys(t,(0,ready()),(7,at(s,7)),(14,at(s,14)),(16,at(s,16)),
                    (off-2,reverse),(off+2,reverse),(n-1,ready()))
    raise KeyError(s)


def sky(s,t,n):
    float_pose=suspended()
    if s.startswith('FALL'):
        return suspended(s.endswith('SPECIAL'),math.tau*t/n)
    if s.startswith('LANDING'):
        return mix(suspended(s.endswith('SPECIAL')),at(s,t),smooth(t/4))
    if s.startswith('JUMP'):
        # Two different knees lead a forward drive and a backpedal.
        back=s.endswith('BACK')
        double='AERIAL' in s
        rise=stance(8,0,-.14 if back else .25,.24 if back else -.21)
        shift(rise,23)
        for side,sign in [('L',1),('R',-1)]:
            high=(side=='R')==back
            tip=point(96*sign,225 if high else 95,38 if high else -194)
            boot=world(at('IDLE'),'foot.'+side)
            solve(rise,'leg',side,tip,point(sign*58,100,250),boot.to_quaternion())
            rotate(rise,'foot.'+side,.53 if high else .87)
            hand(rise,side,344 if high else (727 if double else 602),
                 -83 if high else 172,151 if high else 107)
        top=mix(rise,float_pose,.45)
        rotate(top,'spine',.09)
        return keys(t,(0,float_pose if double else at(s)),(9,rise),
                    (round(n*.49),top),(n-3,float_pose))
    if s in ('NSP_AIR','DSP_AIR','USP_GROUND','USP_AIR'):
        first=at(s) if s=='USP_GROUND' else float_pose
        last=suspended(True) if s.startswith('USP_') else float_pose
        begin,end={'NSP_AIR':(5,23),'DSP_AIR':(8,25),'USP_GROUND':(7,26),'USP_AIR':(8,26)}[s]
        if t<begin:
            if s=='USP_GROUND':
                return at(s,t)
            return mix(first,at(s,begin),smooth(t/begin))
        if t<=end:
            return at(s,t)
        if s=='DSP_AIR':
            tuck=float_pose.copy()
            rotate(tuck,'spine',.49)
            rotate(tuck,'thigh.L',-.42)
            return keys(t,(25,at(s,25)),(36,tuck),(n-2,last))
        return mix(at(s,t),last,smooth((t-end)/(n-2-end)))
    m={k.name:k.frame for k in original[s].pose_markers}
    on,off=m['HIT_1_ON'],m['HIT_1_OFF']
    wind=float_pose.copy()
    rotate(wind,'spine',-.19,-.36 if s=='BAIR' else .27)
    hand(wind,'L',461,157,130)
    hand(wind,'R',507,124,116)
    hit=float_pose.copy()
    if s=='NAIR':
        rotate(hit,'spine',.15,-.33)
        rotate(hit,'thigh.L',-.50)
        rotate(hit,'shin.R',.52)
        hand(hit,'L',458,258,105)
        hand(hit,'R',405,231,96)
    elif s=='BAIR':
        rotate(hit,'spine',-.28,1.23)
        rotate(hit,'head',0,.76)
        hand(hit,'L',481,-352,63,18,-118)
        hand(hit,'R',519,210,115)
        rotate(hit,'thigh.R',.28)
    elif s=='UAIR':
        rotate(hit,'spine',-.32,.17)
        hand(hit,'R',723,80,57)
        hand(hit,'L',598,183,155)
        rotate(hit,'thigh.L',-.62)
    else:
        # Preserve the forward diving grab and the falling seat drop.
        hit=at(s,on).copy()
        if s=='FAIR':
            shift(hit,103,76)
    follow=hit.copy()
    rotate(follow,'spine',.083,.19 if s=='BAIR' else -.13)
    rotate(follow,'shin.R',.29)
    rotate(follow,'thigh.L',-.17)
    return keys(t,(0,float_pose),(on-(8 if s in ('DAIR','FAIR') else 5),wind),(on,hit),(off-1,follow),(n-3,float_pose))


passes['B04']=[
    ('CROUCH CROUCH_IDLE CROUCH_END ENTRY DSMASH',line_rework),
    ('FALL FALL_SPECIAL LANDING LANDING_SPECIAL JUMP JUMP_BACK JUMP_AERIAL JUMP_AERIAL_BACK '
     'NSP_AIR DSP_AIR USP_GROUND USP_AIR NAIR FAIR BAIR UAIR DAIR',sky)
]


if __name__ == '__main__':
    main()

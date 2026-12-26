"""Blender polish layers for Blitz. Open B04 for B05, then B05 for B06.

Pass the layer name and a new staging directory after --. The saved scene
and binding file are the inputs to the normal complete Blitz build.
"""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.blitz import finish as f
from scripts.blitz.finish import at, hand, keys, point, ready, rotate, solve, stance, world


def cleat(p, side, height, forward, lateral=95, pitch=0):
    sign = 1 if side == 'L' else -1
    boot = world(at('IDLE'), 'foot.' + side)
    solve(p, 'leg', side, point(sign*lateral, height, forward),
          point(sign*65, 60, 275), boot.to_quaternion())
    if pitch:
        rotate(p, 'foot.' + side, pitch)


def drive(slot, t, n):
    """Step into a single-arm jam. The empty arm rips back past the ribs."""
    angle = {'FSMASH_HIGH': 2, 'FSMASH_MID_HIGH': 1, 'FSMASH': 0,
             'FSMASH_MID_LOW': -1, 'FSMASH_LOW': -2}[slot]
    lift = stance(46, -49, .06, -.47, 17, 52)
    cleat(lift, 'L', 136, 46, pitch=.47)
    hand(lift, 'R', 452, -122, 155)
    hand(lift, 'L', 436, 206, 97)
    coil = stance(109, -67, .37, -.84, 23, 66)
    cleat(coil, 'L', 102, 143, pitch=.14)
    hand(coil, 'R', 375, -225, 162)
    hand(coil, 'L', 415, 231, 71)
    rotate(coil, 'head', .12, .31)
    plant = stance(146, 2, .69, -.48, 35, 118)
    cleat(plant, 'L', 20, 145)
    cleat(plant, 'R', 23, -107)
    hand(plant, 'R', 315, 17, 168)
    hand(plant, 'L', 341, 220, 72)
    # The right hand owns the contact. Drive beyond initial impact, then
    # turn the pads through it as the back foot peels off the turf.
    def strike(drop, stride, pitch, twist, elbow, reach, heel):
        p = stance(drop-22*angle, stride, pitch-.125*angle, twist, 25, 89)
        cleat(p, 'L', 20, 145)
        cleat(p, 'R', 22+heel, -106+heel*.26, pitch=.009*heel)
        hand(p, 'R', elbow+74*angle, reach, 47)
        hand(p, 'L', 292+21*angle, -193, 148)
        rotate(p, 'head', -.1, -.22)
        return p
    snap = strike(108, 113, .65, .66, 339, 427, 15)
    extend = strike(89, 148, .81, .94, 354, 473, 71)
    finish = strike(128, 127, .94, 1.12, 293, 427, 87)
    catch = stance(138, 87, .81, .67, 24, 105)
    hand(catch, 'R', 201, 254, 92)
    hand(catch, 'L', 282, -143, 152)
    cleat(catch, 'L', 20, 145)
    cleat(catch, 'R', 49, -32, pitch=.52)
    reset = stance(63, 32, .31, -.06, 24, 75)
    hand(reset, 'R', 359, 141, 134)
    hand(reset, 'L', 411, 192, 140)
    return keys(t, (0, ready()), (6, lift), (10, coil), (13, plant),
                (16, snap), (19, extend), (23, finish), (28, catch),
                (36, reset), (n, ready()))


def swat(t, n):
    """Block a field goal. Sink, drive a knee, swat over the helmet and land."""
    read = stance(78, -21, .16, -.27)
    rotate(read, 'head', -.51)
    hand(read, 'L', 459, 175, 124)
    hand(read, 'R', 316, 10, 159)
    sink = stance(168, -26, .72, -.58, 36, 82)
    rotate(sink, 'head', -.48)
    hand(sink, 'R', 172, -129, 170)
    hand(sink, 'L', 337, 220, 130)
    thrust = stance(80, 12, .21, .01, 25, 71)
    rotate(thrust, 'head', -.68)
    hand(thrust, 'R', 462, 249, 92)
    hand(thrust, 'L', 377, 85, 182)
    cleat(thrust, 'L', 97, 73, pitch=.56)

    def jump(y, z, twist, bend, rise):
        p = stance(-rise, 29, bend, twist)
        cleat(p, 'R', 67+rise, -97, 82, .69)
        cleat(p, 'L', 208+rise, 72, 99, .76)
        rotate(p, 'head', -.58)
        hand(p, 'R', y, z, 37, -95, -35)
        hand(p, 'L', 347+rise, -124, 181)
        return p
    reach = jump(736, 165, .26, -.16, 9)
    peak = jump(831, 34, .58, -.32, 62)
    tip = jump(753, -85, .78, -.35, 29)
    drop = stance(22, 29, .16, .56, 29, 71)
    cleat(drop, 'L', 124, 115, pitch=.38)
    hand(drop, 'R', 549, 228, 63)
    hand(drop, 'L', 306, -84, 129)
    land = stance(148, 67, .83, .44, 33, 103)
    hand(land, 'R', 149, 281, 81)
    hand(land, 'L', 294, -125, 151)
    look = stance(57, 15, .35, -.24, 23, 61)
    hand(look, 'L', 398, 184, 129)
    hand(look, 'R', 298, 83, 139)
    rotate(look, 'head', -.27)
    return keys(t, (0, ready()), (4, read), (8, sink), (11, thrust),
                (13, reach), (16, peak), (20, tip), (24, drop),
                (28, land), (35, look), (n, ready()))


def sweep(t, n):
    """Low spin through two shins, with the trailing foot stepping through."""
    wind = stance(63, -38, .14, -.78, 24, 64)
    hand(wind, 'L', 485, 192, 91)
    hand(wind, 'R', 374, -163, 194)
    cleat(wind, 'L', 78, 66, pitch=.33)
    load = stance(141, -31, .54, -.94, 37, 102)
    hand(load, 'L', 343, 246, 68)
    hand(load, 'R', 287, -205, 181)
    front = stance(186, 39, .87, .41, 29, 106)
    hand(front, 'R', 115, 324, 79)
    hand(front, 'L', 284, -145, 136)
    low = stance(205, 26, .85, .43, 42, 123)
    hand(low, 'R', 99, 333, 86)
    hand(low, 'L', 198, -151, 146)
    cleat(low, 'R', 57, -187, 98, .66)
    # Turn the entire crouched body during the active window. Keep the
    # rotation unwrapped, including as the hips cross the rear facing.
    if t <= 14:
        return keys(t, (0, ready()), (5, wind), (9, load), (14, front))
    recover = stance(115, -19, .55, .18, 32, 92)
    hand(recover, 'L', 334, 214, 130)
    hand(recover, 'R', 227, -64, 172)
    cleat(recover, 'L', 98, 61, pitch=.33)
    stop = stance(111, 42, .46, .58, 26, 95)
    hand(stop, 'L', 327, -92, 164)
    hand(stop, 'R', 367, 207, 107)
    p = keys(t, (14, front), (17, low), (22, front), (28, recover),
             (33, stop), (n, ready())).copy()
    u = max(0., min(1., (t-14)/18))
    turn = math.tau*(u - .062*math.sin(math.tau*u))
    rotate(p, 'pelvis', twist=turn)
    rotate(p, 'spine', twist=.26*math.sin(math.tau*u))
    rotate(p, 'head', twist=.55*math.sin(math.pi*u))
    return p


def spin_contact(slot, t, n):
    """Keep the leading hand at the back through the last three active ticks."""
    # Reuse the first pass's front strike, then accelerate through the profile
    # view. Unwind in the clear frames instead of peaking behind on frame 24.
    p = sweep(t, n)
    if t <= 14 or t >= 34:
        return p
    u = min(1., (t-14)/18)
    previous = math.tau*(u - .062*math.sin(math.tau*u))
    if t <= 22:
        cycle = f.smooth((t-14)/8)
    else:
        cycle = 1 + f.smooth((t-22)/12)
    angle = math.pi*cycle
    rotate(p, 'pelvis', twist=angle-previous)
    weight = f.smooth((t-16)/5)*f.smooth((30-t)/7)
    f.shift(p, -6*weight, -82*weight)
    return p


def hold_plant(slot, t, n):
    # Interpolating the two planted poses can pull the cleat off its mark.
    p = at(slot, t).copy()
    if 13 <= t <= 28:
        cleat(p, 'L', 20, 145)
    return p


def smash(slot, t, n):
    if slot == 'DSMASH':
        return sweep(t, n)
    if slot == 'USMASH':
        return swat(t, n)
    return drive(slot, t, n)


# Keep the original football's seam, UVs, materials, and topology. The
# projectile serializer uses this same geometry and recenters it for spin.
OLD_GRIP = Vector((45, 0, 20))
NEW_GRIP = Vector((76, 0, 32))


def football_space():
    from scripts.blitz_humanoid.rig import runtime_world_matrices
    bind = runtime_world_matrices(f.profile)[12]
    return Matrix(f.profile['authoring_to_runtime']).to_4x4().inverted() @ bind


def enlarge_football():
    obj = bpy.data.objects['BlitzFootball']
    if obj['blitz_role'] != 'football' or list(obj['native_hand_grip']) != list(OLD_GRIP):
        raise ValueError('Expected the original Blitz hand variant')
    if len(obj.data.vertices) != 26 or len(obj.data.polygons) != 48 or obj.data.users != 1:
        raise ValueError('Unexpected source ball topology or shared mesh')
    to_blender = football_space()
    to_hand = to_blender.inverted()
    for v in obj.data.vertices:
        v.co = to_blender @ (NEW_GRIP + 2 * (to_hand @ v.co - OLD_GRIP))
    obj.data.update()
    obj['native_hand_grip'] = list(NEW_GRIP)


def pass_pose(slot, t, n):
    """Let the elbow clear the pads. Meet the original release position."""
    p = at(slot, t).copy()
    if not 0 < t < 19:
        return p
    wrist = world(p, 'hand.R')
    # Convert the change in the ball's grip into world-space wrist travel.
    rest = f.rig.data.bones['hand.R'].matrix_local
    move = (wrist @ rest.inverted() @ football_space()).to_3x3() @ (OLD_GRIP - NEW_GRIP)
    weight = f.smooth((t-6)/6)*f.smooth((19-t)/7)
    open_arm = f.smooth((t-3)/5)*f.smooth((12-t)/4)
    goal = wrist.translation + weight*move + point(-92, 32, -10)*open_arm
    bend = world(p, 'forearm.R').translation - world(p, 'upper_arm.R').translation
    solve(p, 'arm', 'R', goal, bend, wrist.to_quaternion())
    return p


if __name__ == '__main__':
    if sys.argv[sys.argv.index('--')+1] == 'B06':
        enlarge_football()
        f.passes['B06'] = [
            ('FSMASH_HIGH FSMASH_MID_HIGH FSMASH FSMASH_MID_LOW FSMASH_LOW', hold_plant),
            ('DSMASH', spin_contact),
            ('NSP_GROUND NSP_AIR', pass_pose)
        ]
    f.passes['B05'] = [
        ('FSMASH_HIGH FSMASH_MID_HIGH FSMASH FSMASH_MID_LOW FSMASH_LOW USMASH DSMASH', smash)
    ]
    f.main()

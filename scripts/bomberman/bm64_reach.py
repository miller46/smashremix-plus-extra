"""Follow-through, stretch and active poses for Bomberman's close-range attacks."""
import numpy as np

from scripts.bomberman import bm64_aerials as air
from scripts.bomberman import bm64_motion_v1 as m
from scripts.bomberman import bm64_smashes as smash


TICKS = dict(JAB1=18, JAB2=22, JAB3=28, UTILT=28, DTILT=26,
             FSMASH=38, USMASH=40, DSMASH=42, NAIR=40, DAIR=40)

# Drive the extra distance while the boots are off the ground. At landing
# the front foot takes the weight and the rear one steps back under him.
LUNGE = [(0, 0), (4, 0), (7, 20), (10, 106), (13, 224), (16, 260), (38, 260)]


def stretch(local, upper, end, amount):
    """Extend both segments of a limb together, keeping the glove or boot its normal size."""
    local[upper][:3, :3] *= 1 + amount
    local[end][:3, :3] /= 1 + amount


def jab(rig, slot):
    first, last, side = {'JAB1': (5, 8, -1), 'JAB2': (7, 10, 1), 'JAB3': (9, 13, -1)}[slot]
    finish = slot == 'JAB3'
    # Alternate shoulders and keep the free glove curled in towards the chin.
    def pose(z, pitch, turn, height, hand_z, other, lean):
        front = (side * 42, height, hand_z)
        back = (-side * 44, 8, other)
        return m.ready(root_off=(side * 3, lean, z), pelvis_rot=(pitch, -side * turn * .35, side * 3),
                       torso_rot=(pitch * .7, -side * turn * .65, -side * 6),
                       head_rot=(-pitch * 1.6, side * turn, side * 2), neck_rot=(-6, 0, 0),
                       hand_a=front if side > 0 else back, hand_b=back if side > 0 else front,
                       foot_a=(20, m.ANKLE_Y, side * 13), foot_b=(-20, m.ANKLE_Y, -side * 13))

    load = pose(-7, -4, -17, -7, -19, 39, -18 if finish else -10)
    hit = pose(37 if finish else 30, 13, 22, 38 if finish else 33, 66, -19, -15)
    drive = pose(41 if finish else 34, 12, 18, 47 if finish else 37, 65, -23, -14)
    fold = pose(9, 6, 7, -8, 39, 12, -11)
    keys = [(0, m.READY), (first-3, load), (first, hit), (last, drive),
            (last+4, fold), (TICKS[slot], m.READY)]
    strength = .39 if finish else .30
    upper, end = (4, 6) if side > 0 else (10, 12)
    for t in range(TICKS[slot]+1):
        local = rig.solve(m.key_poses(keys, t))[0]
        stretch(local, upper, end, m.interp([(0, 0), (first-3, 0), (first, strength),
                                           (last, strength), (last+4, 0)], t))
        yield local


def uppercut(rig):
    wind = m.ready(root_off=(-3, -26, 0), torso_rot=(15, -22, 2), head_rot=(-14, 23, 2),
                   hand_b=(-40, -31, -16), hand_a=(45, 8, 38))
    scoop = m.ready(root_off=(0, -14, 32), pelvis_rot=(10, 6, 0), torso_rot=(6, 9, -5),
                    neck_rot=(-25, 0, 0), head_rot=(-16, -17, 0), hand_b=(-45, 56, 55),
                    hand_a=(39, -15, -28), foot_b=(-22, 21, 25))
    sky = m.ready(root_off=(0, -4, 21), pelvis_rot=(-4, 7, 2), torso_rot=(-5, 16, -6),
                  neck_rot=(-31, 0, 0), head_rot=(-9, -19, 0), head_off=(0, -5, -11),
                  hand_b=(-43, 71, 40), hand_a=(48, -27, -17), foot_b=(-20, 21, 24))
    follow = m.ready(root_off=(-2, -7, 17), torso_rot=(-11, 15, -4), neck_rot=(-30, 0, 0),
                     head_rot=(-12, -15, 3), head_off=(0, -5, -13), hand_b=(-40, 77, 32),
                     hand_a=(39, -24, -20), foot_b=(-20, 21, 24))
    catch = m.ready(root_off=(2, -16, 6), torso_rot=(8, 8, 0), head_rot=(-18, -6, -4),
                    hand_b=(-52, 9, 44), hand_a=(43, -15, -7), foot_b=(-19, 27, 16))
    keys = [(0, m.READY), (5, wind), (9, scoop), (13, sky), (16, follow), (21, catch), (28, m.READY)]
    for t in range(29):
        local = rig.solve(m.key_poses(keys, t))[0]
        stretch(local, 10, 12, m.interp([(0, 0), (6, 0), (9, .37), (13, .58), (16, .54), (21, 0)], t))
        yield local


def low_sweep(rig):
    # Start and finish tucked, so repeated down-A taps stay low throughout.
    tuck = air.crouch(0)
    wind = m.ready(root_off=(-5, -48, -6), pelvis_rot=(2, 16, 4), torso_rot=(9, 14, -10),
                   head_rot=(-3, -29, 5), foot_a=(18, 32, -13), fpitch_a=28,
                   hand_a=(54, 8, 33), hand_b=(-42, -25, -18))
    heel = m.ready(root_off=(-3, -42, 25), pelvis_rot=(-7, -10, 4), torso_rot=(-12, -14, -9),
                   head_rot=(26, 22, 1), foot_a=(21, 27, 91), fpitch_a=-23, fyaw_a=3,
                   hand_a=(45, 11, -32), hand_b=(-48, 24, 31), foot_b=(-22, 21, 0))
    skate = m.ready(root_off=(-4, -48, 30), pelvis_rot=(-4, -17, 3), torso_rot=(-7, -13, -6),
                    head_rot=(19, 29, 1), foot_a=(5, 25, 95), fpitch_a=-10, fyaw_a=-7,
                    hand_a=(47, -12, -34), hand_b=(-48, 28, 27), foot_b=(-22, 21, 0))
    fold = m.ready(root_off=(-6, -52, 11), torso_rot=(8, -11, 0), head_rot=(4, 11, 0),
                   foot_a=(16, 32, 32), fpitch_a=-8, hand_a=(48, -18, 4), hand_b=(-45, 3, 41))
    keys = [(0, tuck), (4, wind), (8, heel), (13, skate), (18, fold), (26, tuck)]
    for t in range(27):
        local = rig.solve(m.key_poses(keys, t))[0]
        stretch(local, 15, 17, m.interp([(0, 0), (5, 0), (8, .22), (13, .25), (18, 0)], t))
        # Stretch moves the heel below the original IK target. Let it skim
        # the floor without disturbing the planted shoe.
        world = rig.world(local)
        depth = min(0., (rig.soles[18] @ world[18][1]).min())
        local[17][:3, 3] -= np.linalg.solve(world[16][:3, :3], [0., depth, 0.])
        yield local


def lingering_kick(rig, slot):
    # Keep the original windup, then let the trailing leg and gloves float
    # through a secondary arc as the extended shoe travels with the fall.
    if slot == 'NAIR':
        start, wind, snap, cross, switch, *_ = air.neutral()
        sail = m.air(root_off=(3, -5, 10), pelvis_rot=(-4, 4, 6), torso_rot=(-10, 4, -8),
                     head_rot=(19, -12, 5), foot_a=(19, -29, 69), fpitch_a=-4,
                     foot_b=(-17, -46, -17), fpitch_b=49, hand_a=(54, 18, -31), hand_b=(-50, 13, 35))
        sink = m.air(root_off=(1, -8, 7), pelvis_rot=(-3, -6, 5), torso_rot=(-4, 8, -6),
                     head_rot=(16, 7, -3), foot_a=(19, -37, 66), fpitch_a=4,
                     foot_b=(-15, -53, -25), fpitch_b=61, hand_a=(53, 8, -15), hand_b=(-56, 21, 26))
        keys = [start, wind, snap, (15, cross[1]), (22, sail), (28, sink), (33, switch[1])]
        extension = [(0, 0), (6, 0), (9, .17), (16, .22), (28, .17), (33, 0)]
    else:
        start, spot, wind, stomp, press, recoil, *_ = air.down()
        plunge = m.air(root_off=(-2, -29, 6), pelvis_rot=(1, 6, -1), torso_rot=(10, -5, 1),
                       head_rot=(18, -6, 4), hand_a=(54, 42, 29), hand_b=(-52, 46, -18),
                       foot_a=(15, -79, 9), fpitch_a=78, foot_b=(-15, -25, -21), fpitch_b=36)
        drift = m.air(root_off=(1, -25, 1), pelvis_rot=(-4, 2, 4), torso_rot=(12, 6, -3),
                      head_rot=(13, -5, 0), hand_a=(52, 29, 37), hand_b=(-53, 41, -23),
                      foot_a=(14, -77, 11), fpitch_a=69, foot_b=(-19, -33, -17), fpitch_b=49)
        keys = [start, spot, wind, stomp, (16, press[1]), (21, plunge), (28, drift), (33, recoil[1])]
        extension = [(0, 0), (10, 0), (13, .24), (21, .30), (28, .25), (33, 0)]
    keys.extend([(36, m.fall(26)), (40, m.FALL0)])
    for t in range(41):
        local = rig.solve(m.key_poses(keys, t), 'pelvis')[0]
        stretch(local, 15, 17, m.interp(extension, t))
        yield local


def smash_attacks(rig, slot):
    for t, local in enumerate(smash.MATRICES[slot](rig)):
        if slot == 'FSMASH':
            local[0][1, 3] += m.interp([(0, 0), (6, 0), (10, 24), (13, 13), (16, 0)], t)
            stretch(local, 10, 12, m.interp([(0, 0), (10, 0), (14, .23), (18, .22), (22, 0)], t))
        elif slot == 'USMASH':
            # Carry the shell farther through the rising arc, then lean over
            # the lead boot so the descending edge reaches a standing rival.
            local[0][1, 3] += m.interp([(0, 0), (11, 0), (14, 23), (17, 9), (19, 0)], t)
            local[8][:3, :3] *= 1 + m.interp([(0, 0), (10, 0), (14, .13), (18, .10), (22, 0)], t)
        else:
            stretch(local, 20, 22, m.interp([(0, 0), (8, 0), (14, .40), (25, .40), (32, 0)], t))
        yield local


def matrices(rig, slot):
    if slot in ('NAIR', 'DAIR'):
        return lingering_kick(rig, slot)
    if slot in smash.TICKS:
        return smash_attacks(rig, slot)
    if slot == 'UTILT':
        return uppercut(rig)
    if slot == 'DTILT':
        return low_sweep(rig)
    return jab(rig, slot)

"""Two-handed catch and throws. The native wait keeps GrabPull's final pose."""
import math

import numpy as np

from scripts.bomberman import bm64_motion_v1 as m
from scripts.bomberman.bm64_reach import stretch


GRAB = 'GRAB_LOWER_REACH_STUDY_V1'
PULL = 'GRAB_PULL_LOWER_REACH_STUDY_V1'
FORWARD = 'THROW_F_NATIVE_V1'
BACK = 'THROW_B_NATIVE_V1'
TICKS = {GRAB: 28, PULL: 12, FORWARD: 36, BACK: 40}


def brace(depth, bend, tilt, hands, width, step):
    # Let the arms come around the target while the helmet stays back.
    return m.ready(root_off=(0, bend, depth), pelvis_rot=(5, 0, 0),
                   torso_rot=(tilt, 0, 0), neck_rot=(-tilt-43, 0, 0),
                   head_rot=(29, 3, 0), head_off=(0, -2, -16),
                   hand_a=(width, *hands), hand_b=(-width, *hands),
                   foot_a=(21, m.ANKLE_Y, -9), foot_b=(-21, m.ANKLE_Y, step))


REACH = brace(34, -18, 12, (35, 68), 46, 36)
HOLD = brace(26, -8, 1, (77, 59), 35, 28)
HOLD['head_off'] = np.array((0., -4., -27.))
HOLD['neck_rot'] = np.array((-51., 0., 0.))
LOAD = brace(16, -26, 9, (53, 62), 41, 27)


def keys(slot):
    if slot == GRAB:
        open_arms = m.ready(root_off=(0, -13, -6), torso_rot=(-7, 0, 0),
                            hand_a=(76, -6, 9), hand_b=(-76, -6, 9))
        miss = m.ready(root_off=(0, -26, 24), torso_rot=(17, 0, 0), head_rot=(7, 3, 1),
                       hand_a=(33, -17, 53), hand_b=(-33, -17, 53), foot_b=(-21, 22, 34))
        return [(0, m.READY), (4, open_arms), (8, REACH), (11, REACH), (15, miss), (28, m.READY)]
    if slot == PULL:
        return [(0, REACH), (7, LOAD), (12, HOLD)]
    if slot == FORWARD:
        lift = brace(24, -8, 1, (66, 56), 42, 32)
        fling = m.ready(root_off=(0, -11, 43), pelvis_rot=(9, 0, 0), torso_rot=(13, -3, 0),
                        neck_rot=(-33, 0, 0), head_rot=(-3, 9, 0), head_off=(0, 0, -7),
                        hand_a=(40, 62, 49), hand_b=(-40, 60, 51),
                        foot_a=(19, 38, -7), fpitch_a=49, foot_b=(-21, 21, 47))
        follow = m.ready(root_off=(0, -22, 34), torso_rot=(29, -6, 0), neck_rot=(-18, 0, 0),
                         head_rot=(1, 5, 0), hand_a=(60, 39, 43), hand_b=(-65, 34, 42),
                         foot_a=(21, 32, -3), fpitch_a=38, foot_b=(-21, 21, 47))
        recover = m.ready(root_off=(0, -14, 14), torso_rot=(11, 4, 0), head_rot=(-14, 0, 0),
                          hand_a=(51, -24, -19), hand_b=(-45, -27, -11), foot_b=(-21, 25, 23))
        return [(0, HOLD), (6, LOAD), (10, lift), (14, fling), (18, follow), (25, recover), (36, m.READY)]
    sling = brace(28, -17, 1, (48, 61), 48, 29)
    toss = brace(35, -9, 3, (59, 56), 39, 35)
    unwind = m.ready(root_off=(0, -18, 13), torso_rot=(12, 17, -6), head_rot=(-16, -13, 4),
                     hand_a=(69, 4, 34), hand_b=(-73, 15, -13),
                     foot_a=(21, 21, 3), foot_b=(-21, 43, -24), fpitch_b=37)
    settle = m.ready(root_off=(2, -22, 0), torso_rot=(16, 12, 4), head_rot=(-9, -16, -2),
                     hand_a=(46, -26, -17), hand_b=(-49, -15, 24))
    return [(0, HOLD), (5, LOAD), (10, sling), (16, toss), (19, toss),
            (25, unwind), (31, settle), (40, m.READY)]


def matrices(rig, slot):
    poses = keys(slot)
    extension = {
        GRAB: [(0, 0), (4, .04), (8, .33), (11, .33), (15, .12), (22, 0)],
        PULL: [(0, .33), (7, .39), (12, .65)],
        FORWARD: [(0, .65), (6, .39), (10, .48), (14, .54), (18, .18), (24, 0)],
        BACK: [(0, .65), (5, .39), (10, .40), (17, .53), (24, .09), (30, 0)],
    }[slot]
    spin = [(0, 0), (4, -17), (8, 14), (12, 91), (16, 172), (18, 193),
            (23, 283), (29, 368), (35, 357), (40, 360)]
    for t in range(TICKS[slot]+1):
        local = rig.solve(m.key_poses(poses, t))[0]
        amount = m.interp(extension, t)
        for arm, hand in ((4, 6), (10, 12)):
            stretch(local, arm, hand, amount)
        world = rig.world(local)
        midpoint = (world[6][:3, 3] + world[12][:3, 3]) / 2
        # The capture joint is a child of joint 0, independent of the wrists.
        # Present the opponent face to face in the centre of the embrace.
        # CaptureWait grounds its victim, but a throw immediately takes the
        # pivot's height. Pre-lift it during Pull to avoid a sudden drop.
        height = 109.
        if slot == PULL:
            height = m.interp([(0, 109), (5, 115), (12, 220)], t)
        elif slot == FORWARD:
            height = m.interp([(0, 220), (6, 200), (11, 242), (14, 281), (23, 109)], t)
        elif slot == BACK:
            height = m.interp([(0, 220), (5, 142), (9, 123), (17, 157), (24, 109)], t)
        anchor = np.array([0., height, midpoint[2] + 29.])
        local[24] = np.linalg.inv(world[0]) @ m.mat(m.ry(math.pi), anchor)
        if slot == BACK:
            turn = m.ry(math.radians(m.interp(spin, t)))
            local[0][:3, 3] = turn @ local[0][:3, 3]
            local[0][:3, :3] = turn @ local[0][:3, :3]
        yield local

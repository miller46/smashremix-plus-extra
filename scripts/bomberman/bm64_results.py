"""Uppercut, winning hop and sportsmanlike applause on Bomberman's movement rig."""
import math

from scripts.bomberman import bm64_aerials as air
from scripts.bomberman import bm64_motion_v1 as m
from scripts.bomberman.bm64_reach import stretch

TICKS = {'UAIR': 34, 'VICTORY': 104, 'LOSE': 56}
UP_HIT = ((3, 0, -1), 74, 12)


def uppercut(rig):
    # Keep the old anticipation. Sweep a wider arc from ahead of the visor
    # to directly overhead, with a trailing leg as he corkscrews back down.
    start, dip, wind, punch, arc, recover, paddle, end = air.up()
    overhead = m.air(root_off=(-3, 53, 18), root_rot=(-55, 4, 8), pelvis_rot=(-8, -3, 5),
                     torso_rot=(-8, -15, -4), neck_rot=(-31, 1, 7), head_rot=(1, 14, 6),
                     hand_a=(35, 36, 76), hand_b=(-46, -19, -26), head_off=(-7, -3, -17),
                     foot_a=(16, -69, -32), fpitch_a=42, foot_b=(-17, -42, 6), fpitch_b=21)
    follow = m.air(root_off=(-4, 41, 12), root_rot=(-54, 6, 10), pelvis_rot=(-5, -2, 5),
                   torso_rot=(-7, -6, -4), neck_rot=(-25, 1, 7), head_rot=(4, 8, 7),
                   hand_a=(34, 41, 70), hand_b=(-49, -19, -10), head_off=(-6, -3, -13),
                   foot_a=(16, -59, -31), fpitch_a=51, foot_b=(-16, -41, 16), fpitch_b=17)
    keys = [start, dip, wind, punch, arc, (17, overhead), (21, follow), (26, recover[1]), paddle, end]
    extension = [(0, 0), (6, 0), (10, .39), (14, .58), (18, .58), (21, .44), (26, 0)]
    for t in range(TICKS['UAIR'] + 1):
        local = rig.solve(m.key_poses(keys, t), 'pelvis')[0]
        stretch(local, 4, 6, m.interp(extension, t))
        yield local


def victory(rig):
    # A toe bounce into a higher star jump. Land on both feet, then plant
    # the back glove on the hip and let the free glove bob by the visor.
    tuck = m.ready(root_off=(0, -23, 0), torso_rot=(13, 0, 0), head_rot=(10, 0, 0),
                   torso_scale=(1.04, .92, 1.04), hand_a=(53, -20, -11), hand_b=(-53, -20, -12))
    bounce = m.ready(root_off=(2, -6, 0), torso_rot=(-6, 6, 2), head_rot=(-9, -5, 3),
                     hand_a=(53, 16, 24), hand_b=(-51, 11, 28), fpitch_a=18, fpitch_b=14)
    wind = m.ready(root_off=(-3, -27, 0), torso_rot=(15, -8, 2), head_rot=(10, -8, 2),
                   torso_scale=(1.05, .9, 1.05), hand_a=(55, -16, -22), hand_b=(-55, -16, -19))
    open_up = m.ready(root_off=(1, -2, 0), torso_rot=(-6, 0, -3), head_rot=(-5, 0, -4),
                      hand_a=(77, 15, 2), hand_b=(-77, 17, 6),
                      foot_a=(27, 26, -8), foot_b=(-24, 27, 5), fpitch_a=23, fpitch_b=18)
    star = m.ready(root_off=(0, -10, 0), torso_rot=(-6, 0, -3), head_rot=(-2, 0, -4),
                   hand_a=(65, 48, 16), hand_b=(-66, 46, 19),
                   foot_a=(42, 34, -7), foot_b=(-43, 41, 11), fpitch_a=39, fpitch_b=-19)
    land = m.ready(root_off=(0, -24, 0), torso_rot=(12, 0, 0), head_rot=(14, 0, 4),
                   torso_scale=(1.05, .91, 1.05), hand_a=(60, -20, 10), hand_b=(-59, -21, 11))
    cheer = m.ready(root_off=(5, -6, 0), torso_rot=(-4, 9, 7), head_rot=(-5, -15, 9),
                    hand_a=(60, 44, 22), hand_b=(-34, -15, 17),
                    foot_a=(19, 21, 0), foot_b=(-22, 27, 14), fpitch_b=-9)
    settle = m.ready(**cheer)
    settle.update(hand_a=(60, 32, 26), head_rot=(-2, -9, 5))
    keys = [(0, m.READY), (7, tuck), (15, bounce), (23, wind), (30, open_up),
            (42, star), (53, open_up), (60, land), (71, cheer), (79, settle),
            (87, cheer), (96, settle), (104, settle)]
    for t in range(TICKS['VICTORY'] + 1):
        local = rig.solve(m.key_poses(keys, t))[0]
        for begin, duration, height in ((8, 13, 21), (25, 32, 71)):
            phase = (t - begin) / duration
            if 0 < phase < 1:
                local[0][1, 3] += 4 * height * phase * (1 - phase)
        yield local


def applause(rig):
    # Two beats and a small nod, with the soles kept on the podium.
    for t in range(TICKS['LOSE'] + 1):
        phase = math.tau * t / TICKS['LOSE']
        closed = (.5 - .5 * math.cos(2 * phase)) ** 2
        width = 45 - 32 * closed
        lift = 3 + 5 * closed
        reach = 41 + 6 * closed
        pose = m.ready(root_off=(0, -12 - 2 * closed, 0), torso_rot=(5, 0, 0),
                       head_rot=(5 + 5 * math.sin(phase - .65), 3 * math.cos(phase), -3),
                       hand_a=(width, lift, reach), hand_b=(-width, lift, reach))
        yield rig.solve(pose)[0]


MATRICES = {'UAIR': uppercut, 'VICTORY': victory, 'LOSE': applause}

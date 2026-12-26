"""Blitz B07 and B08. Bake the contact pass from the saved B06 scene in Blender.

Apply B07 to B06, then B08 to B07. Pass -- <stage> <staging directory>. Keep the
scene and animation_sources.json together for the regular Blitz full export.
All action lengths, events, and earlier takes come from the scene.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.blitz import finish as f
from scripts.blitz.finish import at, hand, mix, ready, rotate, smooth, stance
from scripts.blitz.power import cleat

ANGLES = {'_HIGH': 2, '_MID_HIGH': 1, '': 0, '_MID_LOW': -1, '_LOW': -2}


def path(t, *knots):
    """Round the transitions without stopping at every passing pose."""
    if t <= knots[0][0] or t >= knots[-1][0]:
        return knots[0 if t <= knots[0][0] else -1][1].copy()

    def sample(u):
        for (a, p), (b, q) in zip(knots, knots[1:]):
            if u <= b:
                x = (u-a)/(b-a)
                return mix(p, q, .42*smooth(x) + .58*x)
        return knots[-1][1]

    return mix(sample(t), mix(sample(t-.8), sample(t+.8), .5), .38).copy()


def pads(body, right, left, look=0, width=32, stride=82):
    """Torso (drop, drive, pitch, turn) and each mitt (height, reach, width)."""
    p = stance(*body, width, stride)
    hand(p, 'R', *right)
    hand(p, 'L', *left)
    if look:
        rotate(p, 'head', look)
    return p


def planted(p, t, start, end, front, rear, spread=105):
    # Hold the cleats in world space independently of the turn of the pads.
    w = smooth((t-start+4)/4)*smooth((end+5-t)/5)
    if not w:
        return p
    q = p.copy()
    cleat(q, 'L', 20, front, spread)
    cleat(q, 'R', 22, rear, spread)
    return mix(p, q, w)


def sled(slot, t, n):
    """Fire out of a low stance and run a two-hand block through the line."""
    a = ANGLES[slot[6:]]
    set_up = pads((108, -24, .59, -.19), (247, 77, 110), (334, 172, 124))
    load = pads((190, -39, 1.04, -.34), (75, 122, 108), (227, 188, 125), -.09)
    chamber = pads((158, 9, .87, -.22), (252, 174, 93), (266, 203, 86), -.12)

    def drive(drop, z, bend, roll, y, reach, delay):
        return pads((drop-23*a, z, bend-.15*a, roll),
                    (y+74*a, reach, 76, -95, -110),
                    (y+59*a-30, reach-delay, 86, -80, -100), -.06)
    hit = drive(134, 108, .79, .21, 316, 425, 58)
    lock = drive(102, 149, .77, .29, 348, 472, 25)
    crush = drive(141, 137, .94, .34, 287, 437, 36)
    shove = pads((156, 103, .95, .21), (192, 305, 119), (223, 286, 154))
    pull = pads((93, 35, .48, -.14), (332, 148, 98), (354, 187, 111))
    p = path(t, (0, ready()), (5, set_up), (10, load), (13, chamber),
             (16, hit), (19, lock), (23, crush), (28, shove), (35, pull), (n, ready()))
    # Step out once before the drive, then stay over the same lead foot.
    if 4 < t < 35:
        q = p.copy()
        cleat(q, 'L', 20+39*math.sin(math.pi*min(1, (t-4)/8)), 145, 108)
        p = mix(p, q, smooth((t-4)/8)*smooth((35-t)/7))
    if 3 < t < 34:
        q = p.copy()
        cleat(q, 'R', 22, -75, 108)
        p = mix(p, q, smooth((t-3)/6)*smooth((34-t)/7))
    return p


def wedge(slot, t, n):
    """Split a double team with a compact two-fist uppercut."""
    read = pads((97, -10, .41, .14), (294, 104, 131), (354, 142, 127), -.34)
    sink = pads((191, -12, .85, -.28), (123, 88, 110), (167, 126, 115), -.43)
    rip = pads((119, 52, .47, -.11), (388, 228, 83), (367, 197, 96), -.61)
    break_line = pads((15, 44, -.11, .19), (716, 170, 69), (653, 215, 88), -.47)
    lift = pads((-54, 29, -.22, .32), (837, 59, 70), (786, 97, 86), -.38)
    finish = pads((-6, 14, -.28, .57), (739, -41, 96), (591, 144, 161), -.26)
    snap = pads((101, 37, .42, .39), (438, 211, 106), (263, 184, 135), -.31)
    land = pads((158, 61, .84, .17), (151, 232, 104), (203, 217, 136))
    reset = pads((80, 20, .34, -.21), (333, 106, 112), (391, 175, 120))
    p = path(t, (0, ready()), (4, read), (8, sink), (11, rip), (13, break_line),
             (16, lift), (20, finish), (24, snap), (27, land), (34, reset), (n, ready()))
    if 3 < t < 33:
        q = p.copy()
        # Drive off both toes together. No high knee or change of air state.
        rise = smooth((t-11)/5)*smooth((23-t)/7)
        cleat(q, 'L', 20+90*rise, 52-14*rise, 113, .37*rise)
        cleat(q, 'R', 22+94*rise, -79, 113, .43*rise)
        p = mix(p, q, smooth((t-3)/4)*smooth((33-t)/5))
    return p


def chop(slot, t, n, *, step_around=False):
    """Dip the shoulder and cut through both sides behind a tucked guard."""
    wind = pads((110, -24, .56, -.52), (302, -18, 154), (382, 159, 89))
    coil = pads((161, -39, .72, -.99), (338, -105, 156), (324, 197, 88))
    front = pads((197, 54, 1.02, .49), (99, 345, 65), (218, 139, 143), -.04)
    under = pads((213, 38, .94, .68), (74, 332, 79), (232, 81, 137))
    rear = pads((192, 45, .91, .44), (114, 357, 47), (251, 99, 112), -.05)
    stop = pads((182, 21, .83, .32), (89, 246, 112), (250, 147, 114))
    brace = pads((167, 34, .97, -.23), (59, 208, 132), (303, 143, 125))
    recover = pads((91, 13, .41, -.39), (312, 91, 124), (383, 172, 132))
    p = path(t, (0, ready()), (5, wind), (10, coil), (14, front), (18, under),
             (22, rear), (26, stop), (31, brace), (37, recover), (n, ready()))
    if not step_around:
        if t < 14:
            return planted(p, t, 7, 14, 83, -145, 111)
        if t <= 31:
            turn = math.pi * (smooth((t-14)/8) + smooth((t-22)/9))
            rotate(p, 'pelvis', twist=turn)
            rotate(p, 'head', twist=.43*math.sin(turn))
            f.shift(p, -5*math.sin(turn)**2, -58*math.sin(turn/2)**2)
        return p
    if t < 10:
        return planted(p, t, 7, 10, 72, -137, 111)
    if t <= 36:
        # Gather the lead boot underneath the turn, step the rear foot
        # around it, then switch weight for the recovery half-turn.
        first = smooth((t-14)/8)
        second = smooth((t-22)/9)
        gather = smooth((t-10)/5)
        step = math.sin(math.pi*first)
        exit_step = math.sin(math.pi*second)
        q = p.copy()
        cleat(q, 'L', 20+64*exit_step, 72-64*gather+91*first,
              111-65*gather+63*first, .52*exit_step)
        cleat(q, 'R', 22+73*step, -137+99*first-62*second,
              111-59*first+55*second, .57*step)
        p = mix(p, q, smooth((36-t)/5))
        turn = math.pi * (first + second)
        rotate(p, 'pelvis', twist=turn)
        rotate(p, 'head', twist=.43*math.sin(turn))
        # Put weight through the pivot, then bring the rear knee under him.
        f.shift(p, 0, -58*math.sin(turn/2)**2)
    return p


def club(slot, t, n):
    """Short outside club. Knock a blocker’s hands down and clear the elbow."""
    a = ANGLES[slot[5:]]
    cock = pads((98, -28, .37, -.72), (451, 8, 164), (361, 175, 124))
    jam = pads((103-16*a, 51, .47-.12*a, .35),
               (387+62*a, 323, 126, -15, 43), (289, 131, 103))
    through = pads((113-22*a, 80, .61-.14*a, .78),
                   (321+67*a, 370, 31, -54, 13), (287+25*a, 36, 128))
    clear = pads((135-20*a, 67, .79-.15*a, .97),
                 (245+67*a, 312, -53, -35, 53), (262, 27, 122))
    release = pads((113, 24, .59, .59), (192, 156, 75), (358, 114, 133))
    guard = pads((69, 4, .31, -.37), (341, 100, 119), (395, 166, 104))
    p = path(t, (0, ready()), (4, cock), (8, jam), (10, through),
             (14, clear), (18, release), (23, guard), (n, ready()))
    return planted(p, t, 7, 17, 72, -105)


def rip(slot, t, n):
    # The hand comes from under the pads. Pull the far elbow into the ribs.
    coil = pads((143, -20, .78, -.46), (135, 62, 116), (343, 158, 100), -.37)
    hit = pads((76, 48, .09, .39), (565, 236, 82), (308, 64, 119), -.54)
    peak = pads((36, 50, -.14, .77), (718, 98, 78), (281, -52, 156), -.54)
    rip_out = pads((63, 14, -.24, .97), (613, -93, 151), (352, 135, 136), -.37)
    swing = pads((111, 27, .32, .59), (354, 40, 233), (366, 157, 117))
    reset = pads((76, 15, .39, -.27), (306, 84, 132), (387, 162, 116))
    p = path(t, (0, ready()), (4, coil), (8, hit), (11, peak), (15, rip_out),
             (19, swing), (23, reset), (n, ready()))
    return planted(p, t, 6, 19, 61, -96)


def ankle(slot, t, n):
    # Keep down input continuous with the three-point stance.
    dig = pads((210, -17, 1.02, -.49), (91, 66, 128), (254, 201, 103))
    slap = pads((203, 84, 1.13, .36), (64, 338, 118), (185, 113, 127))
    snag = pads((209, 111, 1.19, .56), (63, 391, 70), (97, 184, 132))
    pull = pads((199, 84, 1.12, .93), (124, 307, -2), (100, 138, 145))
    brace = pads((191, 27, .96, .57), (79, 121, 95), (213, 155, 136))
    p = path(t, (0, f.line_stance()), (3, dig), (7, slap), (9, snag),
             (13, pull), (17, brace), (21, f.line_stance()), (n, ready()))
    return planted(p, t, 5, 17, 85, -129, 121)


def flight(body, right, left, lead, trail, look=0):
    # Airborne hips are animated relative to the moving fighter origin.
    p = pads(body, right, left, look)
    for side, (height, z, pitch) in zip('LR', (lead, trail)):
        cleat(p, side, height, z, 94, pitch)
    return p


def truck(slot, t, n):
    """Brace for contact like a runner. Clamp the ball side and throw a forearm."""
    coil = flight((46, -28, .62, .44), (436, 129, 76), (337, 80, 145),
                  (191, 43, .28), (109, -137, .42))
    pop = flight((75, 41, .73, -.67), (361, 164, 81), (416, 241, 179, -38, 47),
                 (204, 128, .52), (91, -209, .76))
    check = flight((95, 83, .91, -1.06), (337, 142, 73), (428, 294, 62, -10, 80),
                   (236, 159, .55), (126, -231, .92))
    shoulder = flight((101, 72, .84, -1.29), (353, 114, 95), (316, 252, -17, -31, 90),
                      (167, 187, .1), (197, -167, .77))
    unwind = flight((71, 24, .58, -.71), (394, 142, 107), (248, 144, 142),
                    (110, 155, .12), (192, -121, .65))
    p = f.suspended()
    return path(t, (0, p), (4, coil), (7, pop), (12, check), (18, shoulder),
                (23, unwind), (29, f.suspended(phase=1.4)), (n, p))


def spear(slot, t, n):
    """Put the pads, not fingertips, into a diving wrap tackle."""
    set_up = flight((52, -35, .32, -.49), (298, -54, 158), (391, 188, 126),
                    (185, 90, .38), (112, -166, .62))
    lunge = flight((96, 55, 1.02, .15), (311, 209, 206), (337, 213, 199),
                   (94, -113, .88), (182, -291, 1.25), -.12)
    hit = flight((149, 125, 1.36, .43), (242, 262, 193), (317, 227, 205),
                 (175, -214, 1.21), (272, -306, 1.43), .12)
    wrap = flight((182, 163, 1.51, .29), (201, 372, 65), (262, 364, 91),
                  (221, -249, 1.39), (319, -226, 1.71), .32)
    clamp = flight((184, 132, 1.61, -.06), (187, 303, -19), (224, 339, 54),
                   (262, -275, 1.42), (352, -161, 1.63), .35)
    tuck = flight((128, 67, 1.26, -.34), (136, 203, 134), (214, 181, 178),
                  (147, -49, .79), (221, -190, 1.05), .37)
    recover = flight((56, 12, .63, -.21), (283, 202, 139), (309, 5, 191),
                     (93, 136, .21), (156, -151, .74))
    p = f.suspended()
    return path(t, (0, p), (4, set_up), (8, lunge), (10, hit), (15, wrap),
                (20, clamp), (25, tuck), (31, recover), (n, p))


def blindside(slot, t, n):
    """Look over the pad, then hammer the back fist behind the rear cleat."""
    cock = flight((42, 38, .34, .48), (413, 168, 96), (461, 116, 93),
                  (156, 153, .36), (121, -81, .56))
    rotate(cock, 'head', -.12, 1.1)

    def hammer(turn, y, z, lean, leg, foot):
        p = flight((78, -61, lean, turn), (359, 115, 103), (y, z, 87, 47, 13),
                   (leg, 56, .47), (foot, -126, .46))
        rotate(p, 'head', .06, 1.34)
        return p

    hit = hammer(1.24, 522, -351, -.25, 132, 166)
    cross = hammer(1.54, 418, -409, -.35, 89, 187)
    finish = hammer(1.69, 312, -363, -.18, 124, 201)
    out = flight((80, -12, .36, .94), (367, 171, 141), (191, -126, 162),
                 (174, 154, .47), (82, -115, .36))
    rotate(out, 'head', .04, .61)
    p = f.suspended()
    return path(t, (0, p), (4, cock), (8, hit), (11, cross), (16, finish),
                (22, out), (28, f.suspended(phase=2.1)), (n, p))


def pick(slot, t, n):
    """Go up for a one-hand interception, then tuck it under the arm."""
    read = flight((48, -22, .18, -.54), (389, 80, 143), (473, 165, 129),
                  (120, 46, .44), (89, -175, .48), -.68)
    stretch = flight((1, 14, -.16, .22), (684, 194, 115), (427, 185, 151),
                     (191, 143, .65), (82, -116, .43), -.63)
    peak = flight((-63, 26, -.29, .51), (839, 89, 67), (362, -12, 191),
                  (242, 103, .72), (111, -113, .51), -.54)
    snag = flight((-17, 18, -.32, .94), (734, -46, 86), (446, 139, 124),
                  (211, 49, .48), (131, -132, .73), -.35)
    clamp = flight((47, 27, .41, .55), (478, 146, 104), (421, 153, 65),
                   (144, 116, .54), (163, -174, .71), .16)
    fold = flight((83, 4, .77, -.12), (346, 162, 81), (321, 159, 47),
                  (124, 137, .33), (197, -139, .74), .09)
    p = f.suspended()
    return path(t, (0, p), (3, read), (7, stretch), (11, peak), (16, snag),
                (21, clamp), (25, fold), (n, p))


def pile(slot, t, n):
    """Jackknife into a late-hit seat drop. The pelvis owns the spike."""
    coil = flight((68, -19, .59, -.23), (456, 123, 96), (467, 148, 102),
                  (251, 74, .63), (234, -58, .92))
    kick = flight((124, 8, -.36, -.17), (517, 4, 136), (552, 39, 135),
                  (294, 284, -.59), (242, 168, -.18))
    drop = flight((252, 21, -.17, .14), (335, -79, 161), (398, 79, 153),
                  (274, 387, -.85), (188, 271, -.47))
    slam = flight((307, 26, .47, .38), (110, -12, 208), (172, 233, 171),
                  (187, 411, -.87), (146, 329, -.62))
    press = flight((272, 45, .73, .55), (109, 153, 176), (232, 253, 132),
                   (134, 356, -.58), (185, 211, -.46))
    rise = flight((167, 18, .82, .09), (201, 187, 110), (294, 203, 153),
                  (121, 195, -.12), (118, -39, .31))
    p = f.suspended()
    return path(t, (0, p), (5, coil), (9, kick), (12, drop), (17, slam),
                (23, press), (29, rise), (35, f.suspended(phase=1.9)), (n, p))


def turf(slot, t, n):
    # The landing flag can interrupt an aerial anywhere inside its window.
    # Catch each move's mass over the feet and finish in the very same guard.
    poses = {
        'N': (((99, 37, .67, -.82), (317, 142, 94), (354, 219, 99)),
              ((164, 62, .95, -.62), (244, 131, 108), (171, 192, 132))),
        'F': (((166, 96, 1.09, .21), (125, 250, 109), (153, 242, 159)),
              ((214, 112, 1.28, .33), (37, 211, 122), (62, 235, 147))),
        'B': (((89, -33, .14, 1.06), (361, 131, 118), (309, -204, 136)),
              ((161, -22, .63, .83), (303, 126, 113), (154, -68, 157))),
        'U': (((57, 4, .37, .19), (469, 116, 95), (394, 183, 75)),
              ((149, 33, .72, -.31), (276, 127, 94), (301, 152, 71))),
        'D': (((229, -17, .46, .19), (122, 17, 193), (181, 217, 157)),
              ((262, -21, .73, .39), (58, 84, 181), (137, 199, 135)))
    }
    high, low = poses[slot[-1]]
    hit, catch = pads(*high), pads(*low)
    if slot.endswith('B'):
        rotate(hit, 'head', twist=.72)
    if slot.endswith('D'):
        for p, z in ((hit, 227), (catch, 176)):
            cleat(p, 'L', 26, z, 114, -.31)
    regain = pads((103, 26, .46, -.25), (277, 111, 113), (347, 157, 137))
    return path(t, (0, hit), (3, catch), (7, regain), (n, ready()))


f.passes['B07'] = [
    ('FSMASH_HIGH FSMASH_MID_HIGH FSMASH FSMASH_MID_LOW FSMASH_LOW', sled),
    ('USMASH', wedge), ('DSMASH', chop),
    ('FTILT_HIGH FTILT_MID_HIGH FTILT FTILT_MID_LOW FTILT_LOW', club),
    ('UTILT', rip), ('DTILT', ankle),
    ('NAIR', truck), ('FAIR', spear), ('BAIR', blindside), ('UAIR', pick), ('DAIR', pile),
    ('LANDING_AIR_N LANDING_AIR_F LANDING_AIR_B LANDING_AIR_U LANDING_AIR_D', turf),
]


def pivot(slot, t, n):
    return chop(slot, t, n, step_around=True)


def jackknife(slot, t, n):
    """Guide both soles through the kick without flipping the knee pole."""
    p = at(slot, t).copy()
    if t == 0 or t >= 36:
        return p
    # Solve from a common rest orientation so the previous take cannot
    # pass a sudden roll around the shin axis through to the new curve.
    for side in 'LR':
        for bone in ('thigh.', 'shin.', 'foot.'):
            p[bone+side] = at('IDLE')[bone+side]
    # At full extension, the old forward knee pole lay almost on the ray
    # to the cleat. Move it above the shins as the boots swing out.
    poses = (
        (0, (57, 103, .17), (143, -160, .45)),
        (5, (187, 48, .47), (167, -66, .63)),
        (9, (272, 285, -.48), (218, 173, -.17)),
        (12, (246, 357, -.78), (174, 275, -.47)),
        (17, (174, 370, -.86), (135, 319, -.62)),
        (23, (134, 340, -.58), (120, 211, -.31)),
        (29, (121, 195, -.12), (118, -39, .31)),
        (36, (59, 108, .17), (128, -152, .45)),
    )
    for lower, upper in zip(poses, poses[1:]):
        if t <= upper[0]:
            break
    w = smooth((t-lower[0])/(upper[0]-lower[0]))
    up = smooth((t-3)/6)*smooth((30-t)/8)
    for i, side, sign in ((1, 'L', 1), (2, 'R', -1)):
        y, z, pitch = (a+(b-a)*w for a,b in zip(lower[i], upper[i]))
        boot = f.world(at('IDLE'), 'foot.'+side)
        f.solve(p, 'leg', side, f.point(sign*102, y, z),
                f.point(sign*88, 63+182*up, 265-194*up), boot.to_quaternion())
        rotate(p, 'foot.'+side, pitch)
    return mix(at(slot, t), p, smooth(t/4)*smooth((36-t)/6))


def stand_up(slot, t, n):
    p = at(slot, t).copy()
    if t < 9:
        w = smooth((t-3)/6)
        lift = math.sin(math.pi*w)
        q = p.copy()
        cleat(q, 'L', 28+40*lift, 220-44*smooth(t/3)-146*w, 114-15*w, -.31*(1-w))
        return mix(q, p, smooth((t-7)/2))
    return p


f.passes['B08'] = [('DSMASH', pivot), ('DAIR', jackknife), ('LANDING_AIR_D', stand_up)]


if __name__ == '__main__':
    f.main()

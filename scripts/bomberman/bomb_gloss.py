"""Black lacquer, fuse collar and short lit wick from the supplied arena GIF."""
import math
import struct

from scripts.bomberman import bomb_floor, bomb_tilt, bomb_wick

REFERENCE = '8e1dce7bb19ecfe176d154ba488dc2aa11f1225583433cb9a81bcd4cdd9dc4d7'
R17_BOMB = 'c7e8f492774818baaa31475734a47e24496ea373f000706af92ca00a386478aa'
START, COLLAR, END = bomb_tilt.FIRST_VERTEX, bomb_wick.WICK, bomb_wick.END


def details():
    """Use the 30 existing triangles after the shell, preserving every DL address."""
    def ring(n, radius, y, light, shadow):
        for i in range(n):
            a = math.tau*i/n
            x, z = math.cos(a), math.sin(a)
            amount = .5 + .5 * (.78*z - .6*x)
            color = tuple(round(b+amount*(w-b)) for w,b in zip(light,shadow))
            yield bomb_tilt.rolled(round(radius*x), y, round(radius*z)), color

    def join(low, high):
        for i in range(len(low)):
            j = (i+1) % len(low)
            yield from (low[i], high[j], low[j], low[i], high[i], high[j])

    # The collar tapers all the way down to the cord. The shell, seat, cord
    # and ember use a single radial axis before applying the 20 degree roll.
    yield from join(list(ring(6, 20, 54, (207,210,222), (74,69,78))),
                    list(ring(6, 7, 66, (255,254,247), (180,174,172))))
    stem = list(ring(4, 3, 64, (235,210,148), (124,95,59)))
    tip = list(ring(4, 3, 75, (255,223,143), (176,98,45)))
    yield from join(stem, tip)
    ember = list(ring(4, 6, 75, (255,197,62), (249,112,19)))
    for i in range(4):
        yield ember[i]
        yield bomb_tilt.rolled(0, 85, 0), (255,255,229)
        yield ember[(i+1) % 4]

    # A small oblique reflection laid over the front left of the shell.
    # Attach it to the prop itself, so it follows the native throw matrix.
    def spot(x, y):
        z = round(math.sqrt(61**2-x*x-y*y))
        return (x,y,z)

    rim = [(-13,35),(-16,43),(-25,42),(-35,31),(-34,24),(-24,24)]
    for i,(x,y) in enumerate(rim):
        yield spot(-24,34), (255,255,255)
        yield spot(x,y), (185,202,233)
        yield spot(*rim[(i+1) % 6]), (185,202,233)


def stage(raw):
    if bomb_floor.sha(raw) != bomb_tilt.R14_BOMB:
        raise ValueError('Expected the R16 tilted bomb')
    out = bytearray(raw)
    for at in range(START, COLLAR, 16):
        x, y, z = struct.unpack_from('>3h', raw, at)
        sky = max(0., (-.38*x+.6*y+.7*z)/60)
        light = 12*sky**2 + 74*sky**16
        rgb = (round(5+light), round(4+light), round(11+1.14*light))
        struct.pack_into('>3B', out, at+12, *rgb)
    vertices = list(details())
    if len(vertices)*16 != END-COLLAR:
        raise ValueError('Incorrect display list vertex budget')
    for i, (point, color) in enumerate(vertices):
        at = COLLAR+i*16
        struct.pack_into('>3h', out, at, *point)
        struct.pack_into('>3B', out, at+12, *color)
    return bytes(out)


def prior(raw):
    """Recreate the source control from the old sphere shading and rolled wick."""
    out = bytearray(raw)
    # The sphere's original seven latitude bands are still in native order.
    colors = []
    for i in range(7):
        for j in range(12):
            a,b,c,d = (i,j),(i+1,j),(i+1,j+1),(i,j+1)
            for u,v in (([a,b,d] if i else [])+([d,b,c] if i<6 else [])):
                t, p = math.pi*u/7, math.tau*v/12
                light = max(0., math.sin(t)*(-.25*math.cos(p)+.7*math.sin(p))+.65*math.cos(t))
                c0 = 18 + 46*light
                colors.append((round(c0), round(c0), round(c0*1.08)))
    for i, rgb in enumerate(colors):
        struct.pack_into('>3B', out, START+16*i+12, *rgb)
    for i, ((x,y,z),rgb) in enumerate(bomb_wick.corners(True)):
        p = bomb_tilt.rolled(x-bomb_tilt.OLD_CENTERS[y], y, 0 if y==91 else z)
        struct.pack_into('>3h', out, COLLAR+16*i, *p)
        struct.pack_into('>3B', out, COLLAR+16*i+12, *rgb)
    old = bytes(out)
    if bomb_floor.sha(old) != bomb_tilt.R14_BOMB or stage(old) != raw:
        raise ValueError('Gloss revision did not round-trip against R16')
    return old

"""Face tiles, spare review-only mesh slots, and per-action acting beats."""
import struct

FACES = {
    'Shout': (7, {'mouth':'mouth_8', 'eyes':'eyes_5'}),
    'Grin': (9, {'mouth':'mouth_11'}),
    'Grit': (11, {'mouth':'mouth_11', 'eyes':'eyes_2'}),
    'Strain': (13, {'mouth':'mouth_15', 'eyes':'eyes_7'}),
    'Panic': (14, {'mouth':'mouth_4', 'eyes':'eyes_9'}),
    'Smug': (15, {'mouth':'mouth_6', 'eyes':'eyes_6'}),
}
EXTRA_TILES = tuple(dict.fromkeys(v for _,tiles in FACES.values() for v in tiles.values()))
# Start, change, stop. The last tick is exclusive. Taunt and special props keep their own clocks.
BEATS = {
    'IDLE':         (0x0a, 148, 153, 178, 'Grit', 'Smug'),
    'RUN_BRAKE':    (0x11,   2,   8,  18, 'Panic','Grit'),
    'LANDING_HEAVY':(0x20,   0,   4,   8, 'Strain','Grit'),
    'FALL_SPECIAL': (0x3a,   0,  20,  52, 'Panic','Panic'),
    'THROW_F':      (0xa9,   4,  13,  25, 'Strain','Shout'),
    'THROW_B':      (0xaa,   5,  15,  28, 'Strain','Shout'),
    'JAB_1':        (0xbe,   2,   4,  12, 'Grit','Shout'),
    'JAB_2':        (0xbf,   0,   6,  16, 'Grit','Shout'),
    'DASH_ATTACK':  (0xc0,   3,  10,  26, 'Shout','Grit'),
    'DTILT':        (0xc9,   5,  14,  24, 'Grit','Smug'),
    'FSMASH':       (0xcc,   4,  13,  29, 'Strain','Smug'),
    'USMASH':       (0xcf,   3,  11,  25, 'Grit','Shout'),
    'DSMASH':       (0xd0,   4,  12,  35, 'Shout','Strain'),
    'FAIR':         (0xd2,   3,   8,  22, 'Shout','Grit'),
    'DAIR':         (0xd5,   4,  11,  26, 'Panic','Strain'),
}
COUNT=0xd6
OFFSET=208+4*len(FACES)


def beats():
    for slot,(status,*timing) in BEATS.items():
        for code in (range(0xca,0xcf) if slot=='FSMASH' else (status,)):
            yield slot,code,timing


def expression(timing,t):
    start,change,end,first,second=timing
    return (first if t<change else second) if start<=t<end else None


def table():
    raw=bytearray(COUNT*8)
    for _,status,(start,change,end,a,b) in beats():
        # Positive animation clocks compare in IEEE bit order. The integer markers
        # fit exactly in the upper half of a float, even on fractional frames.
        times=[]
        for tick in (start,change,end):
            hi,lo=struct.unpack('>HH',struct.pack('>f',tick))
            assert not lo
            times.append(hi)
        faces=[208+4*list(FACES).index(key) for key in (a,b)]
        struct.pack_into('>HHHBB',raw,status*8,*times,*faces)
    return raw

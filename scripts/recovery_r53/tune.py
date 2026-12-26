"""R53 match feedback. All deltas are against the R52 matched packages."""
from io import BytesIO
from pathlib import Path
import math
import re
import struct
import numpy as np
from PIL import Image
from scripts.humanoid.animation import (decode_tracks, encode_track, pack_pose,
                                        serialize_tracks, unpack_pose)
from scripts.contact_r49.pose import PARENT, rotation, world, euler


def replace(raw, *pairs):
    for a,b in pairs:
        assert raw.count(a.encode()) == 1, a
        raw = raw.replace(a.encode(),b.encode())
    return raw


def animation(raw, pose, duration=None):
    tracks = decode_tracks(raw,26)
    end = tracks[0].duration
    length = duration or end
    out = [[] for _ in tracks]
    for t in range(length+1):
        frame = pose(tracks, t, end)
        for j,v in enumerate(frame):
            out[j].append(pack_pose(v))
    encoded = {}
    for j,tr in tracks.items():
        assert tr.duration == end
        assert out[j][0] == tr.initial and out[j][-1] == tr.final, j
        encoded[j] = encode_track(out[j],loop=tr.loop)
    return serialize_tracks(encoded,26)


def sample(tracks,t):
    return np.array([unpack_pose(v.sample(t)) for v in tracks.values()])


def slope(u):
    u = min(1,max(0,u))
    return u*u*(3-2*u)


def withdraw(tracks,t,end):
    # Both forward thrusts have the same wind-up. Recoil to that exact
    # start pose at the next input window, then settle to the original guard.
    if t<=4:
        return sample(tracks,t)
    if t<=8:
        return sample(tracks,[3.6,2.2,.75,0][t-5])
    a = sample(tracks,0)
    return a+(sample(tracks,end)-a)*slope((t-9)/(end-9))


def straight(tracks,t,end,shoulder):
    # Rotate the whole arm around the shoulder, without changing bone
    # lengths. Pull the elbow through a shallower arc on extension and return.
    row = sample(tracks,t)
    if not 0<t<10:
        return row
    w = world(tracks,t)
    a = w[shoulder][:3,3]
    d = w[shoulder+2][:3,3]-a
    # The old jab lifted the shoulder but dove toward the knee. Aim just
    # below the shoulder line with a little follow-through past contact.
    target = [0,435,431,435,440,443,439,434,433,438][t]
    pitch = math.atan2(d[1],d[2])-math.asin((target-a[1])/np.linalg.norm(d[1:]))
    m = w[shoulder-1][:3,:3]
    m = m/np.linalg.norm(m,axis=0)
    orig = row[shoulder-4,:3]
    row[shoulder-4,:3] = euler(m.T@rotation(pitch,0,0)@m@rotation(*orig),orig)
    return row


def swim(tracks,t,end,key):
    # Stadium rings branch differently from the underlying engine skeleton.
    # Pose each chain in world coordinates, rotate every successive socket
    # around its actual hinge, then re-express the result in the engine rig.
    row = sample(tracks,t)
    if t in (0,end):
        return row
    w = world(tracks,t)
    old = np.stack([w[i+4] for i in range(26)])
    new = old.copy()
    u = t/end
    q = u*math.tau
    strength = math.sin(math.pi*u)**2
    reverse = -1 if key.endswith('_B') else 1
    if 'JUMP' in key:
        q *= 1.32
    if key=='FALL_SPECIAL':
        strength *= .74
    # Lead with the brow and roll the chest. The long tail folds up under
    # the belly, then cracks out behind the last crest.
    def swivel(i):
        angle = q-i*.75
        pitch = strength*((.21+.022*i)*math.sin(angle)+(.40 if i>=7 else -.05))
        yaw = reverse*strength*.21*math.cos(angle)
        return rotation(pitch,yaw,.12*strength*math.sin(angle+.7))
    delta = {1:swivel(4)}
    new[1,:3,:3] = delta[1]@old[1,:3,:3]
    def join(j,p,r):
        delta[j] = r
        new[j,:3,3] = new[p,:3,3]+delta[p]@(old[j,:3,3]-old[p,:3,3])
        new[j,:3,:3] = r@old[j,:3,:3]
    for chain,start,step in [([1,2,3,7,9,8],3,-1),([1,15,16,17,18,19,21,22,23,24],5,1)]:
        for i,(p,j) in enumerate(zip(chain,chain[1:])):
            join(j,p,swivel(start+i*step))
    for j in (4,5,6,10,11,12,13):
        join(j,8,delta[8])
    for j in delta:
        p = PARENT[j]-4
        local = np.linalg.inv(new[p])@new[j]
        row[j,:3] = euler(local[:3,:3]/row[j,6:],row[j,:3])
        row[j,3:6] = local[:3,3]
    return row


# First active tick and first clear tick. Preserve all damage and launch
# settings. Hold the strike over the longer window, including the rear fan.
TIMES = {
    'JAB_1':(5,8,4,9), 'JAB_2':(8,12,6,13),
    'FTILT':(9,14,7,15), 'UTILT':(9,16,7,17), 'DTILT':(8,14,6,15),
    'FSMASH':(17,23,12,22), 'USMASH':(13,19,10,19), 'DSMASH':(15,20,11,19)
}


def plan(key):
    return TIMES[key.split('_')[0] if key.startswith(('FSMASH','FTILT')) else key]


def strike(tracks,t,end,key):
    a,b,c,d = plan(key)
    old = [0,a,b]
    new = [0,c,d]
    if key=='DSMASH':
        old += [31,37]
        new += [27,36]
    return sample(tracks,np.interp(t,new+[end],old+[end]))


def timing(raw):
    def change(m):
        key=m[1].upper()
        if not key.startswith(('FSMASH','FTILT')) and key not in TIMES:
            return m[0]
        a,b,c,d = plan(key)
        # Event times in the move script include SFX and the pre-smash spark.
        before = [a-6,a-2,a,b] if 'SMASH' in key else [a-2,a,b]
        after = [c-6,c-2,c,d] if 'SMASH' in key else [c-2,c,d]
        if key=='JAB_1':
            before.append(11)
            after.append(11)
        if key=='DSMASH':
            before.extend([29,31,37])
            after.extend([25,27,36])
        pairs=iter(zip(np.diff([0]+before),np.diff([0]+after)))
        def wait(row):
            x,y=next(pairs)
            assert int(row[1])==x and y>0
            return f'Moveset.WAIT({y})'
        text=re.sub(r'Moveset.WAIT\((\d+)\)',wait,m[0])
        assert next(pairs,None) is None
        return text
    return re.sub(r'(?ms)^    (\w+):.*?Moveset.END\(\)',change,raw.decode()).encode()


def glyph(raw):
    # Regenerate native vertices and map bounds, preserving display-list
    # links and the projectile's flags, damage, aim and knockback.
    data=bytearray(raw)
    end=struct.unpack_from('>H',raw,2)[0]*4
    assert end==64+3*6*(3+4+12)*16
    pts=[]
    for off in range(64,end,16):
        p=tuple(round(a*1.4) for a in struct.unpack_from('>hhh',raw,off))
        pts.append(p)
        struct.pack_into('>hhh',data,off,*p)
    x,y,z=zip(*pts)
    struct.pack_into('>hhhh',data,28,max(y)+4,0,min(y)-4,max(map(abs,x))+4)
    assert struct.unpack_from('>H',raw,36)[0]==240
    struct.pack_into('>H',data,36,336)
    return bytes(data)


def stock():
    # Draw clean ears, red eyes and grin in the middle of the native canvas.
    pixels = [
        'v..........v',
        'vv..v..v..vv',
        '.vvvvvvvvvv.',
        '.vrrvvvvrrv.',
        '.vdrrvvrrdv.',
        'vvvvvvvvvvvv',
        'vvwwvvvvwwvv',
        '.vvwwwwwwvv.',
        '..vvvvvvvv..',
        '....vvvv....',
    ]
    colors={'v':(112,53,144,255),'r':(255,55,52,255),'d':(60,20,86,255),
            'w':(255,250,232,255),'.':(0,0,0,0)}
    icon=Image.new('RGBA',(16,16))
    for y,line in enumerate(pixels,3):
        assert len(line)==12
        for x,p in enumerate(line,2):
            icon.putpixel((x,y),colors[p])
    buf=BytesIO()
    icon.save(buf,format='PNG')
    return buf.getvalue()


def changes(old):
    def edit(n,k,*pairs):
        return n,k,replace(old(n,k),*pairs)
    def motion(n,key,func,duration=None):
        k=f'animations/{key}.bin'
        return n,k,animation(old(n,k),func,duration)
    yield edit('Achilles','AchillesRecovery.asm',
               ('0x4200 // 32 horizontal','0x4210 // 36 horizontal'),
               ('0x42A4 // 82 vertical','0x42B8 // 92 vertical'),
               ('0x42B0 // 88','0x42C4 // 98'),
               ('0x4258 // 54','0x4270 // 60'),
               ('0x4294 // 74','0x42A8 // 84'))
    yield edit('Achilles','AchillesGrabs.asm',
               ('        lli t0,Action.Grab\n','''        lli t0,0xBF
        beq a1,t0,_spear
        lli t0,0xDC
        bne a1,t0,_grab
        nop
        _spear:
        sw r0,0x188(a0)
        li t0,AchillesFlurry.main_
        b _end
        sw t0,0x9D4(a0)
        _grab:
        lli t0,Action.Grab
'''))
    yield 'Achilles','AchillesAttacks.asm',old('Achilles','AchillesAttacks.asm')+b'\n'+Path(__file__).with_name('flurry.asm').read_bytes()
    yield motion('Achilles','JAB_2',withdraw)
    yield edit('Blitz','moves_data.asm',
               ('16.0, 79.12','23.0, 93.0'),
               ('85, 1, 1, 11, 0, 0, 1, 25, 0, 75, 361, 0, 1)','85, 1, 1, 19, 0, 0, 1, 42, 0, 101, 38, 0, 2)'),
               ('195,100,1,1,11,0,0,1,25,0,75,361,0,1)','195,100,1,1,19,0,0,1,42,0,101,38,0,2)'))
    yield edit('Mises','moves_data.asm',('14.0, 83.0','21.0, 96.0'))
    yield edit('Scorpion','specials_data.asm',('teleport_speed:; float32 96.0','teleport_speed:; float32 116.0'))
    for i,shoulder in enumerate((8,14),1):
        yield motion('Scorpion',f'JAB_{i}',lambda tr,t,n:straight(tr,t,n,shoulder))
    # Keep the old low edge independently of the angle of the raised wrist.
    yield edit('Scorpion','attacks_data.asm',
               ('10, 1, 0, -3, -71, 9, 93','0, 1, 0, 0, 264, 262, 107'),
               ('16, 1, 0, -18, -70, 37, 93','0, 1, 0, 0, 264, 282, 107'))
    yield edit('Kamek','config.yaml',('  gravity: 2.65','  size_multi: 0.92\n  gravity: 2.65'))
    yield edit('Kamek','recovery_data.asm',('0.66,90.0','0.77,100.0'))
    yield edit('Kamek','KamekRecovery.asm',('0x4220 //40tick duration','0x4240 //48tick duration'))
    for side in ('GROUND','AIR'):
        yield motion('Kamek','USP_'+side,lambda tr,t,n:sample(tr,np.interp(t,[0,10,40,48],[0,10,32,n])),48)
    yield 'Kamek','glyph.bin',glyph(old('Kamek','glyph.bin'))
    for path in ('stock_icon.png','stock_icon_0.png'):
        yield 'Gengar',path,stock()
    for file in ('attacks_data.asm','combat_data.asm'):
        yield 'Gyarados',file,timing(old('Gyarados',file))
    for key in [*TIMES,*(k+'_'+a for k in ('FTILT','FSMASH') for a in ('HIGH','MID_HIGH','MID_LOW','LOW'))]:
        yield motion('Gyarados',key,lambda tr,t,n: strike(tr,t,n,key))
    for key in ('JUMP_F','JUMP_B','AIR_JUMP_F','AIR_JUMP_B','FALL','FALL_AERIAL','FALL_SPECIAL'):
        yield motion('Gyarados',key,lambda tr,t,n:swim(tr,t,n,key))

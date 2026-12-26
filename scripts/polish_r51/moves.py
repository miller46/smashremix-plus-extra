"""Fighter-local edits on the exact R50 export. No donor substitutions."""
from pathlib import Path
import struct
import numpy as np
from scripts.humanoid.animation import decode_track,decode_tracks,encode_track,serialize_tracks,pack_pose,unpack_pose
from scripts.contact_r49.pose import world

HERE = Path(__file__).parent


def pulse(t,keys):
    for (a,y),(b,z) in zip(keys,keys[1:]):
        if a<=t<=b:
            s=(t-a)/(b-a)
            return y+(z-y)*s*s*(3-2*s)
    return keys[-1][1]


def selection(original,idle):
    # Local spine pitch supports the glasses nudge. All yaw comes from
    # one planted pelvis turn. Counter it at each thigh to keep feet still.
    v=decode_tracks(original,26)
    wait=decode_tracks(idle,26)
    assert v[0].duration==52
    rows={i:[] for i in v}
    for t in range(53):
        turn=pulse(t,[(0,0),(12,-.14),(19,-.14),(36,.115),(52,0)])
        nod=pulse(t,[(0,0),(11,.095),(17,.04),(25,-.025),(39,-.085),(52,-.045)])
        shift=pulse(t,[(0,0),(14,-.035),(22,-.02),(38,.045),(52,0)])
        for i,track in v.items():
            pose=np.array(unpack_pose(track.sample(t)))
            pre=np.array(unpack_pose(wait[i].sample(0)))
            pose=pre+(pose-pre)*pulse(t,[(0,0),(5,1)])
            if i==1:
                pose[1]+=turn
            elif i in (15,20):
                from scripts.contact_r49.pose import rotation,euler
                pose[:3]=euler(rotation(0,-turn,0)@rotation(*pose[:3]),pose[:3])
                pose[3:6]=rotation(0,-turn,0)@pose[3:6]
            elif i==2:
                pose[0]+=.42*nod
                pose[2]+=shift
            elif i==7:
                pose[0]+=.58*nod
            rows[i].append(pack_pose(pose))
    result=serialize_tracks({i:encode_track(s,loop=False) for i,s in rows.items()},26)
    q=decode_tracks(result,26)
    for i,tr in q.items(): assert tr.initial==wait[i].initial
    for t in np.arange(0,52.1,.5):
        w=world(q,t)
        for j in [5,6,12]:
            assert w[j][2,2]>.975
        assert abs(w[5][0,2]-w[12][0,2])<.018
        for j in [23,28]:
            assert np.linalg.norm(w[j][:3,3]-world(v,t)[j][:3,3])<4
    return result


def jab(character):
    from scripts.gengar_figatree_runtime import decode_tracks as read,serialize_tracks as pack
    from scripts.gengar_punch_proposals import encode_channels
    raw=(HERE/'punch/ALTERNATING_RL.bin').read_bytes()
    tracks=read(raw,1,character)
    from scripts.contact_r49.pose import rotation,euler
    # Bring each shoulder through the center line and dip the hovering
    # body so the fist reaches an opponent who stands below the grin.
    body=list(tracks[1])
    for t,row in enumerate(body):
        right=pulse(t,[(0,0),(4,0),(10,1),(11,1),(16,0)])
        left=pulse(t,[(0,0),(16,0),(22,1),(23,1),(30,0)])
        v=np.array(row[:3])/512
        target=rotation(.18*(right+left),.37*(left-right),0)@rotation(*v)
        body[t]=tuple(np.rint(euler(target,v)*512).astype(int))+row[3:]
    tracks=dict(tracks)
    tracks[1]=body
    # Compress the windup, keep two samples near each fist's apex.
    schedule=[0,2,5,8,10,11,13,15,17,20,22,23,25,27,29,31,33,35,36]
    # Match the authored channel masks. Unkeyed bind floats retain their
    # full precision, particularly the shoulder joint translations.
    def axes(i):
        start=4*struct.unpack_from('>H',raw,4*i+2)[0]
        word=struct.unpack_from('>H',raw,start)[0]
        assert word>>11==10
        return [j for j,b in enumerate((0,1,2,4,5,6,7,8,9)) if word&(2<<b)]
    data=pack({i:encode_channels([s[t] for t in schedule],axes(i))
               for i,s in tracks.items()},motion_flags=1)
    for i,seq in read(data,1,character).items():
        assert list(seq)==[tracks[i][t] for t in schedule]
    return data


def kick(s):
    old='        lui t2, 0x4230 //44 units/tick, unchanged fuse'
    assert s.count(old)==1
    s=s.replace(old,'''        // The dry scan has returned. Only a live, unarmed placement
        // gets a one-second minimum. Active attack state survives a re-kick.
        lw t2, 0x10C(t0)
        bnez t2, _launch
        nop
        lw t2, 0x2C0(t0)
        blez t2, _launch
        sltiu t3, t2, 60
        beqz t3, _launch
        lli t2, 60
        sw t2, 0x2C0(t0)
        _launch:
        lui t2, 0x4250 //52 units/tick''')
    old='        li t1, 0x3F7DF3B6 // .992 friction; kick travels visibly'
    assert s.count(old)==1
    return s.replace(old,'''        lw t1, 0x10C(t0)
        bnez t1, _rolling
        nop
        li t1, 0x3F7DF3B6 // ordinary placed bomb
        b _drag
        nop
        _rolling:
        li t1, 0x3F7EF9DB // .996 for a rolling impact
        _drag:''').encode()


# Angles are additive local radians. Each envelope is zero at both
# transitions. Preserve the original embedded donor scripts and links.
def reactions():
    for slot in range(0x600,0x609):
        height=(slot-0x600)//3
        severity=1+.12*((slot-0x600)%3)
        yield slot, [(0,0),(.24,1),(.58,-.32),(1,0)], {
            2:((height-1)*.095,.125*severity,-.08),
            7:(-.16+.12*height,-.22*severity,.115),
            4:(-.18,.04,.12),10:(.105,-.065,-.105)}
    for slot,direction in [(0x614,-1),(0x615,1)]:
        yield slot, [(0,0),(.21,1),(.46,-.3),(.68,.32),(1,0)], {
            7:(.17*direction,.12,.08),4:(-.31,.06,.16),10:(-.21,-.08,-.13)}
    for slot,direction in [(0x616,-1),(0x617,1),(0x620,1)]:
        yield slot, [(0,0),(.19,-.32),(.53,1),(.77,-.22),(1,0)], {
            2:(.09*direction,.16,-.09),7:(-.16*direction,-.22,.13),
            4:(-.27,.12,.16),10:(.18,-.05,-.11),5:(.04,.09,-.15)}
    for slot,direction in [(0x624,1),(0x625,-1)]:
        yield slot, [(0,0),(.18,1),(.6,-.42),(.84,.62),(1,0)], {
            2:(.095,.115*direction,.08),7:(-.18,-.14*direction,-.17),
            4:(-.26,.08,.11),10:(-.17,-.12,-.17)}
    # Shield raise/drop and capture strain. Preserve contact joints on
    # guard and leave the engine's capture anchor and TransN untouched.
    for slot in (0x622,0x623):
        yield slot, [(0,0),(.4,1),(.76,-.24),(1,0)], {7:(.16,-.21,-.09),8:(.04,.03,.1)}
    yield 0x62a, [(0,0),(.34,1),(.67,.57),(1,0)], {
        7:(-.24,.19,.13),4:(-.18,.11,.06),10:(.19,-.12,-.07)}


def slices(d,count):
    return [struct.unpack_from('>H',d,j*4+2)[0]*4 for j in range(count)]


def reaction(d,slot,envelope,delta):
    extra=int(slot in (0x622,0x623,0x624,0x625,0x62a))
    ptr=slices(d,25+extra+int(slot in (0x622,0x623)))
    assert min(x for x in ptr if x)==4*len(ptr)
    # Preserve the original relocation chain, including the retained controls
    # after the body. Redirect only the selected entry points.
    out=bytearray(d)
    for i,angles in delta.items():
        at=i+extra
        off=ptr[at]
        assert off and ptr.count(off)==1
        tr=decode_track(d[off:min(x for x in ptr if x>off)])
        rows=[]
        for t in range(tr.duration+1):
            row=np.array(unpack_pose(tr.sample(t)))
            row[:3]+=np.array(angles)*pulse(t/tr.duration,envelope)
            rows.append(pack_pose(row))
        assert rows[0]==tr.initial and rows[-1]==tr.final and not tr.loop
        assert len(out)%4==0 and len(out)<0x3fffc
        struct.pack_into('>H',out,at*4+2,len(out)//4)
        out.extend(encode_track(rows,loop=False))
    return bytes(out)


def sleeve(data,throw):
    from scripts.contact_r49.pose import rotation,euler
    v=decode_tracks(data,26)
    # Open the free elbow during the throw. On landing the other elbow
    # crosses inward as the belly comes forward and needs more room.
    i=4 if throw else 10
    curve=([(0,0),(4,.29),(8,.24),(12,0),(19,-.42),(23,-.29),(29,0),(40,0)] if throw
           else [(0,0),(3,-.53),(7,-.42),(10,-.30),(14,0)])
    rows={j:[] for j in v}
    for t in range(v[0].duration+1):
        w=world(v,t)
        for j,tr in v.items():
            row=np.array(unpack_pose(tr.sample(t)))
            if j==i:
                rel=w[6][:3,:3].T@w[i+3][:3,:3]
                local=rel.T@rotation(0,pulse(t,curve),0)@rel@rotation(*row[:3])
                row[:3]=euler(local,row[:3])
            rows[j].append(pack_pose(row))
    out=serialize_tracks({j:encode_track(u,loop=False) for j,u in rows.items()},26)
    after=decode_tracks(out,26)
    for j,tr in v.items():
        assert tr.initial==after[j].initial and tr.final==after[j].final
    if throw:
        for t in range(41):
            assert np.allclose(world(v,t)[16],world(after,t)[16])
    return out


def changes(old):
    from emblems import icons
    for n,data in icons():
        yield n,'hud.png',data
    yield 'Gengar','stock_icon_0.png',old('Gengar','stock_icon.png')
    yield 'Gengar','animations/JAB_1.bin',jab(old('Gengar','character.bin'))
    s=old('Gengar','main.asm').decode().replace('\r\n','\n')
    assert s.count('Mewtwo.JAB_1,')==1
    yield 'Gengar','main.asm',s.replace('Mewtwo.JAB_1,','JabPair,').replace(
        'scope Gengar {','scope Gengar {\n'+(HERE/'punch.asm').read_text().rstrip()+'\n\n').encode()
    yield 'Boris','animations/SELECTED.bin',selection(old('Boris','animations/SELECTED.bin'),old('Boris','animations/IDLE.bin'))
    menu=(HERE/'boris.asm').read_text().rstrip()+'\n\n'
    yield 'Boris','BorisLifecycle.asm',old('Boris','BorisLifecycle.asm')+menu.encode()
    yield 'Bomberman','BombermanSpecial.asm',kick(old('Bomberman','BombermanSpecial.asm').decode().replace('\r\n','\n'))
    for slot,envelope,delta in reactions():
        rel=f'animations/NATIVE_{slot:04X}.bin'
        yield 'DrMundo',rel,reaction(old('DrMundo',rel),slot,envelope,delta)
    for c in ('LANDING_BAIR','THROW_B'):
        rel=f'animations/{c}.bin'
        yield 'Stout',rel,sleeve(old('Stout',rel),c=='THROW_B')
    from voice import cues
    yield from cues(old)

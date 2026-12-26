"""R52 Gengar motion layer on the supplied Stadium character, using local joint channels."""
from math import sin, cos, pi, radians
import struct
from scripts.gengar_action_contract import FT,directory,model_slots
from scripts.gengar_figatree_runtime import decode_tracks,descriptor_pose,serialize_tracks
from scripts.humanoid.animation import encode_track
from scripts.gengar_punch_proposals import encode_channels

CLIPS = ('HOVER_IDLE IDLE_CUSTOM_CSS WALK_1 WALK_2 WALK_3 DASH RUN RUN_BRAKE TURN TURN_RUN '
         'HOVER_JUMP HOVER_FALL HOVER_LANDING FLIGHT_LIFT_1 FLIGHT_LIFT_2 FLIGHT_LIFT_3 '
         'FLIGHT_LIFT_4 FLIGHT_LIFT_5 TAUNT CATCH CATCH_PULL').split()
LOOPS = set('HOVER_IDLE IDLE_CUSTOM_CSS WALK_1 WALK_2 WALK_3 RUN HOVER_FALL'.split())


def flags(name):
    if name.startswith('CATCH'):return 0x10000001
    return 0x40000001 if name=='TURN_RUN' else 1


def accent(t,keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if a<=t<=b:
            u=(t-a)/(b-a)
            return x+(y-x)*u*u*(3-2*u)
    return 0


def acting(name,u):
    """Body lift, lean, turn, bank, drift forward, arm lift, asymmetry and foot lag."""
    a=u*2*pi
    swell=(1-cos(a))/2
    sway=sin(a)
    if name in ('HOVER_IDLE','IDLE_CUSTOM_CSS'):
        # Show the grin to the camera, peek sideways, raise one paw, roll back to neutral.
        peek=accent(u,[(0,0),(.17,.1),(.38,1),(.55,.84),(.74,-.24),(1,0)])
        curl=accent(u,[(0,0),(.26,.12),(.49,1),(.66,.68),(.87,0)])
        return (56*swell+5*sin(2*a),-8*peek+4*sway,-26*peek,7*sway+3*peek,8*sway,
                32*curl+7*sway,-19*curl,22*swell+6*sway)
    if name=='TAUNT':
        # Rise into a wind-up, throw both claws out, then two quick chuckles.
        rise=accent(u,[(0,0),(.16,.24),(.32,1),(.7,.86),(.88,.2),(1,0)])
        laugh=accent(u,[(.2,0),(.29,1),(.4,-.35),(.47,.85),(.54,-.38),(.61,.72),(.8,0)])
        return (59*rise+13*laugh,-19*laugh+4*sway,-28*rise+9*sway,10*sway,9*rise,
                48*rise+22*laugh,18*sway,30*rise)
    if name.startswith('WALK') or name in ('RUN','HOVER_FALL'):
        fall=name=='HOVER_FALL'
        gain={'WALK_1':.6,'WALK_2':.79,'WALK_3':.88,'RUN':1,'HOVER_FALL':1.1}[name]
        return tuple(gain*x for x in (43*swell+6*sway,(-11 if fall else -6)*swell+5*sway,
                     8*sway,6*sway,7*sway,15*swell-7*sway,13*sway,19*swell+9*sway))
    if name=='DASH':
        push=accent(u,[(0,0),(.19,1),(.44,.46),(.75,.2),(1,0)])
        return (19*push+7*swell,10*push-6*swell,10*push,-6*push,16*push,-14*push,8*sway,22*push)
    if name in ('TURN_RUN','TURN','RUN_BRAKE'):
        brake=name=='RUN_BRAKE'
        turn=accent(u,[(0,0),(.28,1),(.45,.78),(.68,-.35),(1,0)])
        return (36*swell+9*turn,-13*turn,(8 if brake else 26)*turn,7*turn,13*turn,
                20*swell,17*turn,19*swell)
    if name=='HOVER_LANDING':
        return (4*swell,6*swell,0,0,4*swell,12*swell,0,8*swell)
    launch=accent(u,[(0,0),(.24,1),(.47,.85),(.74,.32),(1,0)])
    # Alternate which shoulder pulls the fighter upward on successive flight inputs.
    side=-1 if name.endswith(('2','4')) else 1
    return (36*launch,-16*launch+4*sway,13*launch*side,9*sway*side,9*swell,
            27*swell-15*sway,22*launch*side,28*launch)


def adjust(name,j,t,last,packed):
    if name.startswith('CATCH'):
        if j not in (1,11):return packed
        # The grip is on the left paw. Turn that shoulder through the center
        # line on the native catch tick. Unwind into the existing hold.
        k=accent(t,[(0,0),(3,.28),(6,1),(7,1),(13,0)]) if name=='CATCH' else accent(t,[(0,1),(4,0)])
        row=list(packed)
        if j==1:
            row[1]+=round(k*80)
            row[5]+=round(k*57)
        elif k:
            # Local shoulder arc. Keep the grin visible during the lunge.
            import numpy as np
            from scripts.contact_r49.pose import rotation,euler
            source=np.array(row[:3])/512
            row[:3]=np.rint(euler(rotation(0,1.59*k,0)@rotation(*source),source)*512).astype(int)
        return tuple(row)
    if t==0 or t==last:return packed
    # The grin leads. Paws follow the shoulders and feet trail behind the glide.
    u=t/last
    if j!=1:u-=min(.1,(3 if j>=19 else 2)/last)*sin(pi*u)
    y,pitch,yaw,bank,z,paw,wave,fold=acting(name,u)
    row=list(packed)
    side=1 if j in (3,4,5,19,20,21) else -1
    if j==1:
        row[4]+=round(y*4)
        row[5]+=round(z*4)
        rot=(pitch,yaw,bank)
    elif j in (3,11):
        rot=(0,-.25*paw,side*paw+wave)
    elif j in (4,12):
        rot=(side*.26*wave,0,-.67*paw-side*.5*wave)
    elif j in (5,13):
        rot=(side*.28*paw,.3*wave,-side*.48*paw)
    elif j in (19,25):
        rot=(0,side*fold,.24*wave)
    elif j in (20,26):
        rot=(0,-side*.6*fold,.32*fold)
    else:
        return packed
    for i,x in enumerate(rot): row[i]+=round(radians(x)*512)
    return tuple(row)


def animate(name,raw,character):
    mask=flags(name)
    slots=model_slots(mask)
    pointers,links=directory(raw)
    offsets=sorted(set(links.values()))+[len(raw)]
    def original(at):
        return raw[at:offsets[offsets.index(at)+1]]
    source=decode_tracks(raw,mask,character)
    descriptors,_=descriptor_pose(character)
    packed,expected={},{}
    for j,seq in source.items():
        at=pointers[slots[j]]
        rows=tuple(adjust(name,j,t,len(seq)-1,s) for t,s in enumerate(seq))
        expected[j]=rows
        if rows==seq:
            packed[j]=original(at)
            continue
        rest=dict(zip(('tx','ty','tz','rx','ry','rz','sx','sy','sz'),descriptors[j]))
        playback=FT.play(raw,links,at,rest)
        loop=playback['loop']
        assert (rows[0]==seq[0] or name=='CATCH_PULL') and rows[-1]==seq[-1] and loop==(name in LOOPS)
        if j==1:
            packed[j]=encode_track(rows,loop=loop)
        else:
            # Preserve bind translations at native precision by keying rotations alone.
            assert len(rows[0])==3 and set(playback['keys'])=={0,1,2}
            data=encode_channels(rows,range(3))
            if loop:
                assert rows[0]==rows[-1]
                end=8+10*(len(rows)-1)
                assert data[end:]==bytes(len(data)-end) and end<=len(data)-2
                data=data[:end]+struct.pack('>Hh',13<<11,-end-2)
                data+=bytes(-len(data)%4)
            packed[j]=data
    structural={1:original(pointers[0])} if mask&0x40000000 else None
    aux=original(pointers[32]) if mask&0x10000000 else None
    result=serialize_tracks(packed,aux,motion_flags=mask,structural_tracks=structural)
    assert decode_tracks(result,mask,character)==expected,name
    assert expected[0]==source[0]
    return result


def ghost(old):
    actor=old('Gengar','character.bin')
    for name in CLIPS:
        rel='animations/'+name+'.bin'
        yield 'Gengar',rel,animate(name,old('Gengar',rel),actor)

def forward_air(old):
    """Follow the visible tongue with the original two slots and original hit properties."""
    import hashlib
    path='moveset/FORWARD_AERIAL.bin'
    data=bytearray(old('Gengar',path))
    assert hashlib.sha256(data).hexdigest()=='b09d5f15b510a5e2ac0b35f9bb09f1a2d39a6557809c52a9f236964f3ccc5c4d'
    # Keep the attribute, radius, damage, launch, timing, sound and landing bytes.
    # Joint 19 is the real tongue, also used for Gengar's ground and air Lick.
    for off,source,y,z in ((20,10,-22,102),(40,8,4,270)):
        w=struct.unpack_from('>I',data,off)[0]
        assert w>>26==3 and ((w>>13)&127)==source
        struct.pack_into('>I',data,off,(w&~(127<<13))|(19<<13))
        struct.pack_into('>hhh',data,off+6,0,y,z)
    # Move the small existing spark off the side of the body to the swipe.
    assert struct.unpack_from('>I',data,60)[0]==0x98507c00
    struct.pack_into('>Ihhh',data,60,0x98007c00|(19<<19),0,0,234)
    yield 'Gengar',path,bytes(data)
    source=old('Gengar','main.asm').decode()
    assert source.count('Mewtwo.FAIR,')==1 and source.count('scope Gengar {')==1
    yield 'Gengar','main.asm',source.replace('Mewtwo.FAIR,','TongueAir,').replace(
        'scope Gengar {','scope Gengar {\n    insert TongueAir, "moveset/FORWARD_AERIAL.bin"\n    align(4)').encode()

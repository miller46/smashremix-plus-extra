"""Additive posing on the matched R48 humanoid samples, before assembly."""
import math
import struct
import numpy as np
from humanoid.animation import decode_tracks, unpack_pose

# Parent slots in the common high-detail rig, expressed as runtime joints.
PARENT = [None,4,5,6,7,8,9,6,11,6,13,14,15,16,5,5,19,20,21,22,5,24,25,26,27,4]


def rotation(x,y,z):
    cx,cy,cz=np.cos([x,y,z])
    sx,sy,sz=np.sin([x,y,z])
    return np.array([[cy*cz, sx*sy*cz-cx*sz, cx*sy*cz+sx*sz],
                     [cy*sz, sx*sy*sz+cx*cz, cx*sy*sz-sx*cz],
                     [-sy, sx*cy, cx*cy]])


def euler(m,previous):
    x,y,z=math.atan2(m[2,1],m[2,2]),math.asin(np.clip(-m[2,0],-1,1)),math.atan2(m[1,0],m[0,0])
    choices=np.array([[x,y,z],[x+np.pi,np.pi-y,z+np.pi]])
    ds=(choices-previous+np.pi)%(2*np.pi)-np.pi
    value=previous+min(ds,key=np.linalg.norm)
    assert np.allclose(rotation(*value),m,atol=1e-5)
    return value


def world(tracks,t):
    matrices={}
    for i,p in enumerate(PARENT):
        v=unpack_pose(tracks[i].sample(t))
        m=np.eye(4)
        m[:3,3]=v[3:6]
        m[:3,:3]=rotation(*v[:3])*v[6:]
        matrices[i+4]=matrices[p]@m if p else m
    return matrices


def swing(data,joint,angles,curve):
    # Keep all the original keys, times, rest, scales and translations. Work
    # about the shoulder or hip in stage space, then return to local angles.
    tracks=decode_tracks(data,26)
    result=bytearray(data)
    start=(struct.unpack_from('>I',data,(joint-4)*4)[0]&65535)*4
    prev=np.array(tracks[joint-4].initial[:3])/512
    at=start+20
    for segment in tracks[joint-4].segments:
        code,duration=struct.unpack_from('>HH',data,at)
        assert code>>11==2 and code&15==15 and duration==segment.end-segment.start
        t=segment.end
        original=np.array(segment.target[:3])/512
        u=float(np.interp(t,*zip(*curve)))
        if u>0:
            m=world(tracks,t)[PARENT[joint-4]][:3,:3]
            m=m/np.linalg.norm(m,axis=0)
            local=m.T@rotation(*(np.array(angles)*u))@m@rotation(*original)
            target=euler(local,prev)
            packed=np.rint(target*512).astype(int)
            struct.pack_into('>hhh',result,at+4,*packed)
            prev=packed/512
        else:
            prev=original
        at+=4+2*((code>>1)&1023).bit_count()
    after=decode_tracks(result,26)
    assert after[joint-4].final==tracks[joint-4].final and result!=data
    return bytes(result)


def arc(t,off):
    return [(0,0),(t-1,.88),(t,1),(off,1),(off+4,0)]


def rises(t):
    return [(0,0),(t-5,0),(t-2,.75),(t-1,1),(t+1,1),(t+2,.8),(t+3,.5),(t+4,.18),(t+5,0)]


POSES={
    'SubZero':{
        'JAB_1':(8,(1.32,0,0),arc(4,6)),
        'JAB_2':(14,(1.32,0,0),arc(4,6)),
        'GRAB':(14,(.67,0,0),arc(7,10)),
        'UTILT':(14,(1.38,0,0),rises(11)),
        'USMASH':(14,(.45,0,0),rises(12)),
    },
    'Scorpion':{
        'JAB_1':(8,(1.17,0,0),arc(4,6)),
        'JAB_2':(14,(1.17,0,0),arc(4,6)),
        'GRAB':(14,(.47,0,0),arc(7,10)),
        'UTILT':(14,(1.38,0,0),rises(8)),
        'USMASH':(14,(.45,0,0),rises(12)),
    },
    'DrMundo':{
        'JAB_1':(8,(.34,-1.16,0),arc(6,8)),
        'UTILT':(14,(.92,.65,0),rises(11)),
        'USMASH':(14,(.92,.65,0),rises(13)),
    },
    'Skellington':{
        'JAB1':(14,(1.08,0,0),arc(5,8)),
        'JAB2':(8,(.79,0,0),arc(6,9)),
        'JAB3':(25,(.72,0,0),arc(9,13)),
        'UTILT':(14,(2.29,0,0),rises(8)),
        'DASH_ATTACK':(14,(.51,0,0),arc(8,14)),
    },
    'Boris':{
        'UTILT':(8,(1.85,0,0),rises(8)),
        'USMASH':(8,(1.85,0,0),rises(10)),
        'LEDGE_QUICK2':(14,(.86,0,0),arc(4,8)),
        'LEDGE_SLOW2':(14,(.86,0,0),arc(9,14)),
    }
}

def pose(name,clip,original):
    settings=POSES[name][clip]
    data=swing(original,*settings)
    if name=='Boris':
        data=swing(data,6,(.37,0,0),settings[2])
    return data

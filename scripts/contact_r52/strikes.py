"""Matched pose and strike edits at source export, before the character appender."""
import math,re
import numpy as np
from scripts.contact_r49.pose import world,rotation,euler
from scripts.humanoid.animation import decode_tracks,unpack_pose,pack_pose,serialize_tracks,encode_track

PEOPLE=('Core','Stout','Tall')
# Runtime joint, start tick, last tick, height of the leading hand or toe.
def plan(n):
    if n in PEOPLE:
        i=PEOPLE.index(n)
        return dict(JAB_1=(8,4,6,[290,318,260][i]),JAB_2=(14,6,9,[292,320,260][i]),
                    GRAB=(14,7,9,[280,309,260][i]),
                    UTILT=(14,8,12,[287,311,277][i]),USMASH=(14,12,16,[287,311,277][i]),
                    FTILT=(25,10,13,[283,310,256][i]),FTILT_LOW=(25,10,13,[198,219,180][i]),FSMASH=(25,14,17,[267,295,241][i]))
    if n=='Zangief':return dict(JAB_1=(8,4,6,293),JAB_2=(14,6,9,300),UTILT=(14,8,12,302),FTILT=(25,10,13,312))
    if n=='Mises':return dict(JAB_1=(14,3,6,292),UTILT=(14,6,13,314),USMASH=(8,10,16,320))
    if n=='Blitz':return dict(UTILT=(14,8,14,286),USMASH=(14,13,20,302))
    return {}


def aim(raw,key,root,on,off,height):
    """Swing to a low contact and preserve the high finish on rising strikes."""
    tracks=decode_tracks(raw,26)
    end=tracks[0].duration
    assert len(tracks)==26 and all(v.duration==end and not v.loop for v in tracks.values())
    rising=key in ('UTILT','USMASH')
    foot=root==25
    tip=28 if foot else root+2
    # Lean into the scoop before the hand rises, keeping the feet planted.
    if not foot:
        bend=.56 if rising else .26 if key=='GRAB' else .19
        lead=max(0,on-(7 if rising else 4))
        rows=[]
        for t in range(end+1):
            row=np.array(unpack_pose(tracks[2].sample(t)))
            start=on if rising else off
            u=np.interp(t,[lead,on,start,start+(off-on if rising else 5)],[0,1,1,0])
            if u>0:
                w=world(tracks,t)
                basis=w[5][:3,:3]
                basis=basis/np.linalg.norm(basis,axis=0)
                v=basis.T@rotation(bend*u*u*(3-2*u),0,0)@basis@rotation(*row[:3])
                row[:3]=euler(v,row[:3])
            rows.append(pack_pose(row))
        from scripts.humanoid.animation import decode_track
        spine=encode_track(rows,loop=False)
        tracks[2]=decode_track(spine)
    # Use the posed arm length rather than stretching it or moving the actor root.
    def target(t):
        w=world(tracks,t)
        d=w[tip][:3,3]-w[root][:3,3]
        y=height-w[root][1,3]
        side=(1 if root==8 else -1)*46 if not foot else w[tip][0,3]
        x=float(np.clip(side-w[root][0,3],-.48*np.linalg.norm(d),.48*np.linalg.norm(d)))
        reach=math.sqrt(d@d-x*x)
        y=float(np.clip(y,-reach*.96,reach*.96))
        v=np.array([x,y,math.sqrt(reach*reach-y*y)])
        a,b=d/np.linalg.norm(d),v/np.linalg.norm(v)
        axis=np.cross(a,b)
        angle=math.atan2(np.linalg.norm(axis),a@b)
        return axis/max(np.linalg.norm(axis),1e-9)*angle
    def smooth(u):
        u=max(0,min(1,u))
        return u*u*(3-2*u)
    offsets=[target(t) for t in range(on,on+1 if rising else off+1)]
    parent=24 if foot else root-1
    samples=[]
    for t in range(end+1):
        row=np.array(unpack_pose(tracks[root-4].sample(t)))
        lead=max(0,on-(6 if rising else 4))
        u=smooth((t-lead)/(on-lead))
        if rising:
            u*=1-smooth((t-on)/min(off-on,5))
        else:
            u*=1-smooth((t-off)/min(end-off,5))
        if u>0:
            v=offsets[max(0,min(t-on,len(offsets)-1))]*u
            x,y,z=v
            skew=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
            m=np.linalg.norm(v)
            rot=np.eye(3)+skew*(np.sin(m)/m)+skew@skew*((1-np.cos(m))/m**2)
            basis=world(tracks,t)[parent][:3,:3]
            basis=basis/np.linalg.norm(basis,axis=0)
            v=basis.T@rot@basis@rotation(*row[:3])
            row[:3]=euler(v,np.array(samples[-1][:3])/512)
        samples.append(pack_pose(row))
    # Preserve all other tracks including grab attachments.
    ptr=[int.from_bytes(raw[4*i+2:4*i+4],'big')*4 for i in range(26)]+[len(raw)]
    assert ptr==sorted(set(ptr))
    streams={j:raw[ptr[j]:ptr[j+1]] for j in range(26)}
    if not foot:streams[2]=spine
    streams[root-4]=encode_track(samples,loop=False)
    result=serialize_tracks(streams,26)
    after=decode_tracks(result,26)
    for k,v in tracks.items():
        assert v.initial==after[k].initial and v.final==after[k].final
    return result


def hitboxes(n,rel,s):
    move=''
    lines=[]
    for line in s.splitlines(keepends=True):
        if line.strip().endswith(':'):
            move=line.strip()[:-1].lower().removesuffix('_moveset')
        m=re.match(r'(\s*)Moveset.HITBOX\(([^)]+)\)',line)
        if not m:
            lines.append(line)
            continue
        args=[x.strip() for x in m[2].split(',')]
        joint,slot,group,x,y,z,r=map(int,args[:7])
        centers=[]
        if n in PEOPLE and move in ('jab_1','jab_2','utilt','usmash','grab','ftilt','ftilt_low','fsmash','dtilt','dsmash','dash_attack'):
            r=97 if move=='grab' else 90 if joint in (10,16) else 88
            if move in ('ftilt','ftilt_low','fsmash','dtilt','dsmash'):
                centers.append((joint-2,1,98,0,0,107 if move in ('ftilt','fsmash') else 94))
            elif move!='dash_attack':
                centers.append((joint-1,1,62,0,0,83))
        elif n=='Mises' and slot==0 and move in ('utilt','grab'):
            r=119
        elif n=='Blitz' and slot==1 and joint==4 and move in ('dash_attack','fsmash','fsmash_low','fsmash_mid_low'):
            # The old extra center for these was above the shoulder. Anchor the
            # inside contact at stage height, just in front of the chest.
            joint,x,y,z,r=0,0,270,195,100
        elif n=='Rodman' and move in ('usmash','fsmash','jab_2'):
            r=(90 if move=='jab_2' else 108) if joint in (10,16) else 88
        else:
            lines.append(line)
            continue
        for bone,i,dx,dy,dz,size in [(joint,slot,x,y,z,r),*centers]:
            fields=[str(x) for x in (bone,i,group,dx,dy,dz,size)]+args[7:]
            lines.append(m[1]+'Moveset.HITBOX('+','.join(fields)+')'+line[m.end():])
    return ''.join(lines)


def strikes(old):
    for n in (*PEOPLE,'Zangief','Blitz','Mises','Rodman'):
        for key,settings in plan(n).items():
            path='animations/'+key+'.bin'
            yield n,path,aim(old(n,path),key,*settings)
        files=(['attacks_data.asm','combat_data.asm','grabs_data.asm','dash_data.asm'] if n in PEOPLE
               else {'Blitz':['moves_data.asm'],'Mises':['seminar.asm','grabs_data.asm'],'Rodman':['combat_data.asm','kit_data.asm']}.get(n,[]))
        for rel in files:
            s=old(n,rel).decode()
            data=hitboxes(n,rel,s)
            assert data!=s,(n,rel)
            yield n,rel,data.encode()

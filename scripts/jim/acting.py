"""Jim's elastic neck and draw. All curves are baked to the editable 26-bone rig."""
import math
import bpy
from mathutils import Matrix, Vector, Euler
from scripts.blitz_humanoid.rig import runtime_world_matrices, local_matrix
from scripts.blitz_humanoid.animation import encode_track, pack_pose, serialize_tracks, decode_tracks
from scripts.blitz_humanoid.export_animation import validate_rig
from scripts.ninja_gait_export import sample, compact
from scripts.scorpion.source_contract import action_fingerprint, curves
from scripts.scorpion.air_layout import body_scripts
from source import sha, BASE, write

V=Vector
T=Matrix.Translation
I=Matrix.Identity(4)
R=lambda angle,axis='X': Matrix.Rotation(angle,4,axis)


def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)


def between(t,a,b):
    return ease((t-a)/(b-a))


def arc(t,keys):
    if t<=keys[0][0]: return keys[0][1]
    for (a,v),(b,w) in zip(keys,keys[1:]):
        if t<=b: return v+(w-v)*between(t,a,b)
    return keys[-1][1]


def world(profile,pose):
    w=[]
    for j,m in zip(profile['joints'],pose):
        w.append(m if j['parent'] is None else w[j['parent']]@m)
    return w


class Artist:
    def __init__(self,profile,rig):
        self.profile,self.rig=profile,rig
        self.names=[j['name'] for j in profile['joints']]
        self.bones=[rig.pose.bones[k] for k in self.names]
        self.bind=[local_matrix(j['bind_local']) for j in profile['joints']]
        axis=Matrix(profile['authoring_to_runtime']).to_4x4()
        self.basis=[w.inverted()@axis@b.bone.matrix_local for w,b in zip(runtime_world_matrices(profile),self.bones)]
        self.inverse=[b.inverted() for b in self.basis]

    def locals(self):
        return [bind@ax@b.matrix_basis@inv for bind,ax,b,inv in zip(self.bind,self.basis,self.bones,self.inverse)]

    def read(self,slot,tick=0):
        sample(self.rig,bpy.context.scene,bpy.data.actions['JIM_'+slot],tick)
        return self.locals()

    def bake(self,name,poses,marks):
        rig=self.rig
        rig.animation_data.action=None
        if old:=bpy.data.actions.get(name):
            bpy.data.actions.remove(old)
        ac=bpy.data.actions.new(name)
        ac.use_fake_user=True
        rig.animation_data.action=ac
        values={}
        for i,bone in enumerate(self.bones):
            if i in (0,13,25):continue
            conv=self.inverse[i]@self.bind[i].inverted()
            frames=[conv@p[i]@self.basis[i] for p in poses]
            seq=[]
            for m in frames:
                seq.append(m.normalized().to_euler('XYZ',seq[-1]) if seq else m.normalized().to_euler('XYZ'))
            channels=dict(rotation_euler=seq)
            if i in (1,7,8,14):
                bone.lock_location=(False,)*3
                channels['location']=[m.translation for m in frames]
            if i in (7,8):
                bone.lock_scale=(False,)*3
                channels['scale']=[m.to_scale() for m in frames]
            for k,v in channels.items():
                values[bone.path_from_id(k)]=v
                bone.keyframe_insert(k,frame=0,group=bone.name)
        for c in curves(ac):
            v=values[c.data_path]
            c.keyframe_points.add(len(v)-1)
            c.keyframe_points.foreach_set('co',[n for t,row in enumerate(v) for n in (t,row[c.array_index])])
            for pt in c.keyframe_points:pt.interpolation='LINEAR'
            c.update()
        for k,v in marks.items():ac.pose_markers.new(k).frame=v
        rig.animation_data.action=None
        return ac

    def reach(self,p,target,pole=(-1,-1,0),joint=10,amount=1):
        w=world(self.profile,p)
        a,b,c=[m.translation for m in w[joint:joint+3]]
        x,y=(b-a).length,(c-b).length
        d=target-a
        r=min(x+y-.15,max(24,d.length))
        n=d.normalized()
        along=(x*x-y*y+r*r)/(2*r)
        bend=V(pole)
        bend=(bend-n*n.dot(bend)).normalized()
        elbow=a+n*along+bend*math.sqrt(max(0,x*x-along*along))
        u=(b-a).rotation_difference(elbow-a).to_matrix().to_4x4()@w[joint]
        u.translation=a
        f=(c-b).rotation_difference(a+n*r-elbow).to_matrix().to_4x4()@w[joint+1]
        f.translation=elbow
        p[joint]=p[joint].lerp(w[joint-1].inverted()@u,amount)
        p[joint+1]=p[joint+1].lerp(u.inverted()@f,amount)
        return world(self.profile,p)[joint+2].translation

    def special(self,slot,t):
        air=slot.endswith('_AIR')
        idle,fall=self.idle,self.fall
        p=list(fall if air else idle)
        if slot.startswith('USP'):
            mix=between(t,2,11) if not air else 1
            p=[a.lerp(b,mix) for a,b in zip(idle,fall)]
            power=between(t,0,9)*between(t,41,34)
            spin=(max(0,min(28,t-6))/28)*math.tau*4
            pitch=power*(1.36+.04*math.sin(spin*2))
            p[2]=p[2].lerp(I,power)
            p[1]=T((0,-27*between(t,0,4)*between(t,9,4),0))@p[1]
            for j,s in [(4,1),(10,-1)]:
                w=world(self.profile,p)
                sh=w[j].translation
                self.reach(p,w[j+2].translation.lerp(sh+V((s*81,-189,44*math.cos(spin*.5)*s)),power),(s,-.3,-1),j,power)
            p[16]=p[16]@R(.37*power*math.cos(spin*.5),'Z')
            p[21]=p[21]@R(-.37*power*math.cos(spin*.5),'Z')
            w=world(self.profile,p)
            anchor=w[7].translation+V((0,21*power,0))
            rotor=R(spin,'Y')@R(pitch)
            self.worm(p,anchor,rotor,1+1.88*power,power)
        elif slot.startswith('DSP'):
            power=between(t,0,7)*between(t,40,32)
            sweep=arc(t,[(0,0),(7,-.4),(11,-.93),(16,1.68),(19,1.91),(24,1.48),(29,-.51),(33,.2),(40,0)])
            pull=between(t,6,11)*between(t,33,28)
            snap=between(t,11,16)*between(t,26,19)
            if not air:
                for i in (1,16,17,18,19,21,22,23,24):
                    p[i]=p[i].lerp(self.crouch[i],.52*snap)
            p[2]=R(.35*snap-.18*pull)@p[2]
            w=world(self.profile,p)
            cuff=w[7].translation+V((-32,62,14))
            hand=w[12].translation.lerp(cuff,power)
            hand+=V((-46*pull,13*pull-199*snap,(-91*pull+315*snap)))
            wrist=self.reach(p,hand,(-1,-.3,.08),amount=power)
            grip=wrist+V((0,15,16))
            self.worm(p,w[7].translation.lerp(grip,pull),R(sweep)@R(-.22*power,'Y'),1+3.74*snap+.38*pull,power)
        else:
            draw=between(t,0,5)*between(t,18,12)
            kick=between(t,6,8)*between(t,12,8)
            if not air:
                # Brace both boots and bring the muzzle down to a short target.
                for i in (1,16,17,18,19,21,22,23,24):
                    p[i]=p[i].lerp(self.crouch[i],.69*draw)
            p[2]=R(.24*draw-.19*kick)@p[2]
            w=world(self.profile,p)
            shoulder=w[10].translation
            aim=shoulder+V((-8,-163+43*kick,157-38*kick))
            wrist=self.reach(p,w[12].translation.lerp(aim,draw),amount=draw)
            rot=R(-math.pi/2-.19*kick)
            grip=wrist+V((0,-6,30))
            gun=T(grip)@rot@T((41,-9,-4))
            target=w[1].inverted()@gun
            p[14]=p[14].lerp(target,draw)
            p[7]=p[7]@R(-.21*kick)
        return p

    def worm(self,p,anchor,rot,s,amount):
        parent=world(self.profile,p)[2]
        # Neck spans local Y 4..104. Reciprocal head scale keeps the eyes round.
        stretch=Matrix.Diagonal((1,s,1,1))
        neck=parent.inverted()@T(anchor)@rot@stretch
        head=T((0,96-66/s,0))@stretch.inverted()
        p[7]=p[7].lerp(neck,amount)
        p[8]=p[8].lerp(head,amount)


def author(mode,profile,rig,slots):
    a=Artist(profile,rig)
    a.idle=a.read('IDLE')
    a.fall=a.read('FALL')
    a.crouch=a.read('CROUCH_IDLE')
    profile['authoring'].update(translation_joints=[1,7,8,14],immutable_joints=[0,13,25],
        scale_allowed=True,scale_joints=[7,8],note='Y stretch on the worm only. Accessory is the ray gun.')
    from source import PKG
    write(PKG/'profile.json',profile)
    if mode in ('special','style'):
        for move,ticks,markers in [('NSP',18,dict(FIRE=6,REPEAT=12)),('DSP',40,dict(GRIP=6,HIT=16,CLEAR=21)),('USP',42,dict(LIFT=6,COAST=34))]:
            for state in ('GROUND','AIR'):
                slot=move+'_'+state
                poses=[a.special(slot,t) for t in range(ticks+1)]
                ac=a.bake('JIM_'+slot,poses,markers)
                slots[slot]=dict(action=ac.name,loop=False)
    if mode=='special':
        for slot,old in [('FALL_SPECIAL','FALL_AERIAL'),('LANDING_SPECIAL','LANDING_HEAVY')]:
            ac=bpy.data.actions[slots[old]['action']].copy()
            ac.name='JIM_'+slot
            ac.use_fake_user=True
            slots[slot]=dict(action=ac.name,loop=slots[old]['loop'])
    else:
        from style import refine
        refine(a,slots,mode)


def export(profile,rig,action,slot,loop,out):
    """Bake local TRS with explicit elastic exceptions and verify the round trip."""
    validate_rig(profile,rig,action)
    a=Artist(profile,rig)
    n=int(action.frame_range[1])
    assert tuple(action.frame_range)==(0,n) and bpy.context.scene.render.fps==60
    tracks=[[] for _ in a.bones]
    prev=[None]*26
    sample(rig,bpy.context.scene,action,0)
    for tick in range(n+1):
        bpy.context.scene.frame_set(tick)
        for i,m in enumerate(a.locals()):
            loc,q,s=m.decompose()
            assert max(abs(u-1) for u in s)<.00005 or (i in (7,8) and .12<min(s)<=max(s)<7)
            if i not in (1,7,8,14):
                assert (loc-a.bind[i].translation).length<.005,(slot,i,loc)
            if i in (0,13,25):assert m.to_quaternion().rotation_difference(a.bind[i].to_quaternion()).angle<.001
            e=m.normalized().to_euler('XYZ',prev[i]) if prev[i] else m.normalized().to_euler('XYZ')
            prev[i]=e
            tracks[i].append(pack_pose((*e,*loc,*s)))
    raw=serialize_tracks({i:encode_track(v,loop=loop) for i,v in enumerate(tracks)},26)
    body,tol=compact(raw,12600)
    result=decode_tracks(body,26)
    for i,v in enumerate(tracks):
        assert max(abs(g-h) for t,row in enumerate(v) for g,h in zip(row,result[i].sample(t)))<=tol+1e-4
    (out/(action.name+'.body')).write_bytes(body)
    target=out/(action.name+'.bin')
    from seed import MIXED
    if slot in MIXED:
        parts=body_scripts(body)
        root=(BASE/'roots'/(slot+'.bin')).read_bytes()
        native=serialize_tracks({0:root,**{j+1:parts[j] for j in range(25)}},26)
    else:
        native=body
    assert len(native)<=13648,(slot,len(native))
    target.write_bytes(native)
    return dict(action=action.name,loop=loop,duration_ticks=n,markers={m.name:m.frame for m in action.pose_markers},
                sha256=sha(target),tolerance=tol,source=action_fingerprint(action))

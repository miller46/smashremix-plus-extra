"""Second pass on the supplied ball actions. Preserve the launch and release clocks."""
from mathutils import Vector as V
from scripts.rodman.author_visual_study import apply_action
from scripts.rodman.foundation.stance import aim, bake, pitch, posture, rot, smooth, yaw
from scripts.rodman.signature_data import TIMINGS

REVISED=('PASS_GROUND','PASS_AIR','DUNK_GROUND','DUNK_AIR','LANDING_SPECIAL')
GRIP=V((0,-.110,.015))

def sample(rig,name,t):
    apply_action(rig,name,t)
    bones=rig.pose.bones
    delta=bones['pelvis'].head-bones['pelvis'].bone.head_local
    rotations={b.name:(b.matrix@b.bone.matrix_local.inverted()).to_quaternion()
               for b in bones if b.name.split('.')[0] in
               ('pelvis','spine','neck','head','upper_arm','forearm','hand','thigh','shin','foot')}
    return delta,rotations

def blend(a,b,x):
    if x<=0:return a
    if x>=1:return b
    return a[0].lerp(b[0],x),{k:v.slerp(b[1][k],x) for k,v in a[1].items()}

def path(t,keys):
    """Vector Hermite interpolation, flattening the tangent at each reversal."""
    if t<=keys[0][0]:return V(keys[0][1:])
    if t>=keys[-1][0]:return V(keys[-1][1:])
    def tangent(i):
        if i==0 or i==len(keys)-1:return V((0,0,0))
        a,b,c=keys[i-1:i+2]
        return V(tuple((c[j]-a[j])/(c[0]-a[0]) if (b[j]-a[j])*(c[j]-b[j])>0 else 0
                       for j in (1,2,3)))
    for i,(a,b) in enumerate(zip(keys,keys[1:])):
        if t<=b[0]:
            dt=b[0]-a[0]
            u=(t-a[0])/dt
            return V(a[1:]).lerp(V(b[1:]),smooth(u))+dt*u*(1-u)*((1-u)*tangent(i)-u*tangent(i+1))

# Time, lateral position, depth, height. The right hand drives the held display.
CHEST=[(0,-.36,-.41,1.12),(3,-.16,-.49,1.23),(6,-.01,-.406,1.284),
       (8,0,-.39,1.294),(12,.005,-.797,1.435),(14,.006,-.83,1.456),
       (18,.025,-.706,1.365),(24,.03,-.52,1.25)]
SLAM=[(0,-.37,-.39,1.12),(3,-.18,-.474,1.1),(5,-.125,-.51,1.03),
      (8,-.172,-.555,1.535),(11,-.225,-.427,1.92),(15,-.286,-.018,2.21),
      (17,-.248,-.167,2.25),(19,-.161,-.549,1.996),(20,-.132,-.703,1.751),
      (22,-.109,-.889,1.236),(25,-.074,-.693,.971),(30,-.21,-.45,1.13)]

def play(rest,key,t,duration,start,finish,*,grip=GRIP,spacing=0):
    if t==0:return start
    if t==duration:return finish
    dunk=key.startswith('DUNK')
    air=key.endswith('AIR')
    landing=key=='LANDING_SPECIAL'
    def ramp(a,b):return smooth((t-a)/(b-a))
    if landing:
        return posture(rest,'CROUCH_END',max(0,t-2),duration-2)
    if dunk:
        load=ramp(0,5)-ramp(5,9)
        drive=ramp(6,14)-ramp(17,23)
        chop=ramp(16,22)-ramp(23,32)
        rise=1 if air else ramp(7,13)
        lower=(.145+.145*load)*(1-rise)+.052*rise
        lean=.29+.20*load-.405*drive+.255*chop
        turn=-.42+.31*load+.13*drive+.88*chop
        ball=path(t,SLAM)
        if air:ball.z+=.15*(1-ramp(5,10))
    else:
        load=ramp(0,7)-ramp(7,12)
        drive=ramp(7,13)-ramp(14,24)
        chop=0
        rise=1 if air else 0
        lower=.063 if air else .153+.065*load-.057*drive
        lean=.294+.063*load+.128*drive
        turn=-.43+.39*ramp(0,6)+.105*drive
        ball=path(t,CHEST)
        if air:ball.z+=.102*(1-ramp(8,14))
    ball.y-=spacing*(1-drive if dunk else 1-.58*drive)
    delta=V((.015*load,.012+.057*load-.083*drive if not dunk else .016-.065*chop,-lower))
    hip=rest['pelvis']
    center=hip+delta
    pelvis=yaw(-.29+.19*load+.47*chop)
    spine=yaw(turn)@pitch(lean)@rot((0,1,0),.067*drive if dunk else -.03)
    head=yaw(-.077+.13*chop)@pitch(-.06+(.29*chop-.274*drive if dunk else -.025*drive))
    q=dict(pelvis=pelvis,spine=spine,head=head,neck=spine.slerp(head,.42))
    for suffix,sign in (('.L',1),('.R',-1)):
        thigh,shin,foot,upper,fore,hand=[s+suffix for s in ('thigh','shin','foot','upper_arm','forearm','hand')]
        a,b,c=[rest[x] for x in (thigh,shin,foot)]
        ankle=V((.273*sign,.083-.235*sign,.058))
        high=(.96*ramp(8,16)-.7*ramp(17,27)) if dunk else .12+.18*drive
        trail=(ramp(8,18)-.86*ramp(19,30)) if dunk else .18+.17*load
        if sign==1:
            step=V((.203,-.172-.24*high,.268+.302*high))
        else:
            step=V((-.203,.292+.284*trail,.197+.134*trail))
        origin=center+pelvis@(a-hip)
        q[thigh],q[shin]=aim(origin,ankle.lerp(step,rise),V((.32*sign,-1,.02)),b-a,c-b,pelvis)
        q[foot]=yaw(.31*sign-.17)@pitch(rise*(.17+.21*chop if sign==1 else .54+.27*trail))
        a,b,c=[rest[x] for x in (upper,fore,hand)]
        origin=center+spine@(a-hip)
        wrap=1.275-.485*drive
        roll=1.47
        pole=V((.75*sign,.46,-.795))
        if dunk:
            wrap=1.21-.68*drive-.81*chop
            roll=1.39-.96*drive-.84*chop
        handrot=yaw(-sign*wrap)@pitch(.27*chop-.28*drive if dunk else -.078)@rot((0,1,0),-sign*roll)
        wrist=ball-handrot@grip
        if dunk and sign==1:
            separate=ramp(6,12)
            off=path(t,[(6,.04,-.48,1.21),(10,.355,-.641,1.603),(15,.584,-.481,1.57),
                        (19,.644,-.172,1.246),(24,.56,.166,1.111),(30,.446,-.043,1.08)])
            wrist=wrist.lerp(off,separate)
            handrot=handrot.slerp(yaw(.32)@pitch(-.58),separate)
        if dunk and sign==-1:
            pole=V((-.75-.29*drive,.6-.48*chop,.13*drive-.45+.82*chop))
        if not dunk:
            wrist.x+=sign*(.113*ramp(12,16)+.098*ramp(16,24))
        q[upper],q[fore]=aim(origin,wrist,pole,b-a,c-b,spine)
        q[hand]=handrot
    pose=blend(start,(delta,q),ramp(0,5))
    return blend(pose,finish,ramp(25 if dunk else 17,duration))

def revise(rig,bindings):
    idle=sample(rig,'COURT_IDLE',0)
    exhausted=sample(rig,bindings['FALL_SPECIAL']['action'],0)
    for key in REVISED:
        old=bindings[key]['action']
        duration,markers=TIMINGS[key]
        airborne=key.endswith('AIR')
        start=sample(rig,old,0) if airborne else idle
        finish=exhausted if key.startswith('DUNK') else sample(rig,old,duration) if airborne else idle
        if key=='LANDING_SPECIAL':
            start=posture({b.name:b.head_local.copy() for b in rig.data.bones},'CROUCH_IDLE',0,44)
        def pose(rest,k,t,n):
            return play(rest,k,t,n,start,finish)
        action=bake(rig,key,timing=(duration,False),pose=pose)
        for name,tick in markers.items():action.pose_markers.new(name).frame=tick
        bindings[key]=dict(action=action.name,loop=False)

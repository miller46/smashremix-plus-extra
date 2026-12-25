"""Bake stance variations on Rodman's own 26-joint bind. Coordinates are metres, forward -Y."""
from math import sin, cos, pi, sqrt
import bpy
from mathutils import Vector as V, Quaternion, Matrix

# Slot, duration at 60 Hz, repeat. Retain the 96-tick idle clock.
CLIPS = {
    'IDLE':(96,True), 'MENU_WAIT':(52,True), 'MENU_SELECTED':(48,True),
    'CROUCH':(9,False), 'CROUCH_IDLE':(44,True),'CROUCH_END':(11,False),
    'WALK_SLOW':(38,True),'WALK_MEDIUM':(30,True),'WALK_FAST':(24,True),
    'TURN':(11,False),
}
WALKS = {'WALK_SLOW':.33,'WALK_MEDIUM':.51,'WALK_FAST':.69}

def rot(axis,r):
    return Quaternion(V(axis),r)

def yaw(t):
    return rot((0,0,1),t)

def pitch(t):
    return rot((1,0,0),t)

def smooth(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

def aim(origin,end,pole,a,b,base):
    """Two links. Keep their lengths and the bend plane on the intended side."""
    v=end-origin
    dist=min(a.length+b.length-.0002,max(abs(a.length-b.length)+.0002,v.length))
    along=v.normalized()
    normal=(pole-along*pole.dot(along)).normalized()
    run=(a.length_squared-b.length_squared+dist*dist)/(2*dist)
    upper=along*run+normal*sqrt(max(0,a.length_squared-run*run))
    lower=along*dist-upper
    q=(base@a).rotation_difference(upper)@base
    return q,(q@b).rotation_difference(lower)@q

def posture(rest,k,t,duration):
    u=t/duration
    f=2*pi*u
    walk=k in WALKS
    wait=k.startswith('MENU')
    call=sin(pi*smooth((u-.08)/.80))**2 if k=='MENU_SELECTED' else 0
    drop=0
    if k=='CROUCH':drop=smooth(u)
    if k=='CROUCH_IDLE':drop=1
    if k=='CROUCH_END':drop=1-smooth(u)
    pivot=sin(pi*u)**2 if k=='TURN' else 0
    breathe=sin(f) if k in ('IDLE','CROUCH_IDLE','MENU_WAIT','MENU_SELECTED') else 0
    sway=sin(f*2) if k=='IDLE' else 0
    roll=(1-cos(f))/2 if k=='IDLE' else 0
    hip=rest['pelvis']
    lower=.153+.194*drop+.068*pivot
    lead=-.48+.12*drop+.50*pivot
    lean=.32+.19*drop+.025*breathe
    twist=.065*sway
    shift=V((.005,.012+.055*drop,0))
    if k=='IDLE':
        # Shift the load across two fixed soles, with the shoulders trailing.
        weight=smooth((t-6)/19)-smooth((t-52)/21)
        shift.x+=.046*weight
        shift.y-=.034*weight
        lower+=.018*weight
    if wait:
        lower=.057+.047*call
        lead=-.18-.21*call
        lean=.042+.07*call+.023*breathe
        shift.x=-.035
    if walk:
        lower=.115+.022*cos(2*f)
        lead=-.18
        lean=.195+.08*WALKS[k]
        shift.x=.044*sin(f)
        twist=.18*cos(f)
    shift.z=-lower
    center=hip+shift
    pelvis=yaw(lead*.6-(.14*cos(f) if walk else 0))
    spine=yaw(lead+twist)@pitch(lean)@rot((0,1,0),-.045+.05*sway+.045*drop)
    head=yaw(-.06-.15*roll+.22*pivot+.16*call)@pitch(-.064+.03*breathe+.055*drop-.168*call)
    q={'pelvis':pelvis,'spine':spine,'neck':spine.slerp(head,.42),'head':head}
    for side,sign in (('L',1),('R',-1)):
        suf='.'+side
        upper,fore,hand,thigh,shin,foot=[name+suf for name in
            ('upper_arm','forearm','hand','thigh','shin','foot')]
        a,b,c=[rest[j] for j in (thigh,shin,foot)]
        target=V((sign*(.273+.031*drop),.083-sign*.235,.058))
        toe=.31*sign-.17
        lift=0
        if wait:
            target.x=sign*.227
            target.y=.08-sign*.103
            toe=.24*sign
        if walk:
            phase=(u+(.5 if sign<0 else 0))%1
            stride=WALKS[k]
            # One foot bears weight for more than half a stride.
            if phase<=.55:
                travel=phase/.55-.5
            else:
                p=(phase-.55)/.45
                travel=.5-smooth(p)
                lift=sin(pi*p)**2
            target=V((sign*.159,.085+stride*travel,.058+lift*(.044+.092*stride)))
            toe=.16*sign
        origin=center+pelvis@(a-hip)
        q[thigh],q[shin]=aim(origin,target,V((sign*.32,-1,0)),b-a,c-b,pelvis)
        q[foot]=yaw(toe)@pitch(.22*lift)
        a,b,c=[rest[j] for j in (upper,fore,hand)]
        origin=center+spine@(a-hip)
        if sign==1:
            wrist=V((.475,-.598+.054*drop,1.291+.046*breathe+.048*sway-.282*drop))
        else:
            wrist=V((-.546,-.248-.057*breathe,1.106-.035*sway-.27*drop))
        wrist.z+=.055*pivot
        wrist.x+=sign*.07*drop
        if wait:
            wrist=V((sign*(.316+.018*breathe),-.165,1.016+.02*breathe))
            if sign==1:
                wrist+=V((-.18,-.20,.53))*call
            else:
                wrist+=V((-.14,.115,.185))*call
        if walk:
            swing=(.06+.32*WALKS[k])*cos(f)*sign
            wrist=V((sign*.407,-.314+swing,1.098-.38*swing))
        q[upper],q[fore]=aim(origin,wrist,V((sign*.42,.78,-.84)),b-a,c-b,spine)
        q[hand]=q[fore]@pitch((.19 if not wait else .03)+.10*drop)
    return shift,q

def bake(rig,k,*,timing=None,pose=posture):
    duration,loop=timing or CLIPS[k]
    current = rig.animation_data
    current.action=None
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
    action=bpy.data.actions.new('COURT_'+k)
    action.use_fake_user=True
    current.action=action
    previous={}
    rest={b.name:b.head_local.copy() for b in rig.data.bones}
    for t in range(duration+1):
        shift,world=pose(rest,k,0 if loop and t==duration else t,duration)
        # Parent-relative rotations in the original local bone axes.
        absolute={}
        for b in rig.pose.bones:
            parent=absolute[b.parent.name] if b.parent else Quaternion()
            absolute[b.name]=world.get(b.name,parent)
            if b.name not in world: continue
            bind=b.bone.matrix_local.to_quaternion()
            delta=bind.inverted()@parent.inverted()@absolute[b.name]@bind
            b.rotation_euler=delta.to_euler('XYZ',previous[b.name]) if t else delta.to_euler('XYZ')
            previous[b.name]=b.rotation_euler.copy()
            b.keyframe_insert('rotation_euler',frame=t,group=b.name)
            if b.name=='pelvis':
                b.location=bind.inverted()@shift
                b.keyframe_insert('location',frame=t,group=b.name)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for pt in curve.keyframe_points:pt.interpolation='LINEAR'
    return action

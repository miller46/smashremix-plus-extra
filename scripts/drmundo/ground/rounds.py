"""Ground A acting. Author in metres and radians before solving the fitted joints.
R and L are upper arm pitches, r and l the forearms, rp and lp the hands.
The hip, shoulder line, head and weapon have independent world-space timing.
"""
from scripts.drmundo.movement.acting import crouch,gait,ease

def keys(t,*frames):
    # Shape-preserving Hermite. Carry motion across passing poses and bring
    # each channel to rest at its own extreme, including blade reversals.
    if t<=frames[0][0]:return frames[0][1].copy()
    if t>=frames[-1][0]:return frames[-1][1].copy()
    j=next(i for i,(k,p) in enumerate(frames) if k>=t)
    a,p=frames[j-1];b,q=frames[j]
    dt=b-a;u=(t-a)/dt
    result={}
    for name in p.keys()|q.keys():
        def slope(i):
            if i<0 or i+1>=len(frames):return 0.
            x,f=frames[i];y,g=frames[i+1]
            return (g.get(name,0)-f.get(name,0))/(y-x)
        def tangent(v,w):
            return 2*v*w/(v+w) if v*w>0 else 0.
        m=slope(j-1)
        left=tangent(slope(j-2),m)
        right=tangent(m,slope(j))
        result[name]=p.get(name,0)+dt*u*(left*(1-u)**2+u*((3-2*u)*m-(1-u)*right))
    return result

def weight(bend,hip,step=0,**rest):
    # The right boot anchors the stride. Reverse the legs as the hip crosses.
    if hip>0:step=-min(.54,hip*1.35)*(.40 if bend>.83 else .73)
    return dict(left=-bend-step,right=-bend+step,flex=1.16*bend+.36*abs(step),
        hip=hip,plant=-.93,splay=.13*bend,**rest)

ready=weight(.39,-.27,.18,lean=.19,twist=-.38,nod=.13,look=.12,
    L=-.44,l=-1.22,lp=-.68,ls=.11,R=.54,r=-.28,rp=-.19,rs=.14)

def jab(t):
    # "Say ah." Left arm out, blade out of the way. His head tries to
    # follow the patient while the fist is already recoiling.
    load=weight(.51,.11,.12,lean=-.09,twist=.25,nod=.22,bank=-.13,
        L=.16,l=-1.48,lp=-1.13,ls=.34,R=.53,r=.14,rp=.03)
    hit=weight(.46,-.18,.19,lean=.26,twist=-.42,nod=.04,look=-.20,
        L=.21,l=-1.64,lp=-1.1,ls=.01,lyaw=-.05,lbend=-.17,
        R=.84,r=.51,rp=.18,rs=.14)
    flick=dict(hit,L=-.53,l=-1.54,lp=-.64,lyaw=-.01,lbend=-.13,
        twist=-.58,lean=.45,nod=.31,tilt=-.15,r=.65,rp=.24)
    check=dict(ready,nod=.32,look=.29,tilt=.12,lp=-1.1,l=-1.53,twist=-.6,rp=-.26)
    return keys(t,(0,{}),(3,load),(6,hit),(8,flick),(11,check),(14,ready),
        (18,dict(ready,lean=.14,twist=-.26,l=-.77,nod=.19,lp=.09)),(24,{}))

def answer(t):
    # Reverse the lead across his chest in a short backhand.
    wind=weight(.68,-.41,.35,lean=.49,twist=-.70,look=.03,nod=.27,bank=-.14,
        L=-.81,l=-1.44,lp=-.45,R=.5,r=-.98,rp=-.66,rroll=-1.16,rs=.34)
    hit=weight(.48,.38,.12,lean=.39,twist=.63,nod=-.05,bank=.11,
        L=.91,l=.11,lp=.32,ls=.24,R=-.36,r=-1.27,rp=-.14,rroll=-.35,rs=.32)
    snap=dict(hit,lean=.54,twist=.88,nod=.23,bank=.19,R=-.6,r=-1.15,
        rp=.12,rroll=.51,ryawp=.21,L=1.18,l=.61,lp=.51)
    past=dict(snap,lean=.40,twist=.97,nod=.43,look=.33,R=-.18,r=-.87,
        rp=.16,rroll=1.03,ryawp=.25,L=.65,l=.11,ls=.58)
    back=weight(.28,.14,.11,lean=-.13,twist=.29,nod=.09,look=.06,
        L=-.38,l=-1.24,lp=-.31,R=.32,r=-.61,rp=-.29,rroll=.41)
    return keys(t,(0,ready),(5,wind),(10,hit),(13,snap),(16,past),(23,back),(32,{}))

def aim(slot):
    return {'HIGH':1.,'MID_HIGH':.50,'MID_LOW':-.50,'LOW':-1.}.get(slot.partition('_')[2],0.)

def tilt(t,h):
    # Flat of the blade. Load wrist behind hip, then drive the elbow out.
    prep=weight(.56,-.36,.32,lean=.26,twist=-.61,nod=.18-.21*h,look=.05,
        L=-.88,l=-1.23,lp=-.87,R=1.08,r=.26,rp=-.47,rroll=-.59,rs=.23)
    jab=weight(.42-.12*h,.27,.20,lean=.35-.10*h,twist=.50,bank=.08,
        nod=.06-.28*h,look=.14,L=1,l=.32,lp=.16,ls=.22,
        R=-.36-.22*h,r=-1.54-.33*h,rp=-.05-.30*h,rroll=-.32,rbank=.54,rs=.04)
    point=dict(jab,lean=.50-.10*h,nod=.23-.25*h,twist=.67,
        R=-.43-.24*h,r=-1.47-.33*h,rp=.09-.30*h,rroll=.03,
        rbank=.72,L=1.22,l=.54,lp=.27)
    down=dict(point,R=-.32-.21*h,r=-1.03-.42*h,rp=.1-.22*h,rroll=.42,
        rbank=.64,nod=.39-.19*h,bank=.16,look=.34,l=.14)
    catch=weight(.63,.13,.23,lean=.56,twist=.19,nod=.47,look=-.28,
        L=-.24,l=-1.02,lp=.24,ls=.15,R=.12,r=-.58,rp=-.12,rroll=.28)
    lift=weight(.16,-.1,.05,lean=-.09,nod=.06,look=-.16,R=.38,r=-.18,
        rp=-.25,L=.23,l=-.41)
    return keys(t,(0,{}),(5,prep),(10,jab),(12,point),(16,down),
        (21,catch),(28,lift),(34,{}))

def scoop(t):
    # Flick the blade up and around his ear. He follows it with his nose.
    load=weight(.81,-.34,.36,lean=.61,twist=-.35,nod=-.24,tilt=.17,
        L=-.44,l=-1.31,lp=-.23,R=.54,r=-.44,rp=-.21,rs=.27)
    rising=weight(.47,.22,.16,lean=.05,twist=.56,nod=-.43,bank=-.12,
        R=-.57,r=-1.79,rp=-.64,rs=.07,L=.8,l=.06,lp=.39,ls=.42)
    arc=dict(rising,lean=-.15,twist=.44,nod=-.78,tilt=-.12,
        R=-1.44,r=-2.42,rp=-1.23,L=.6,l=.41,lp=.12)
    crown=weight(.21,-.11,.14,lean=-.32,twist=-.17,nod=-.89,bank=.14,look=-.15,
        R=-2.37,r=-3.0,rp=-1.97,rs=.06,L=-.84,l=-1.28,lp=-.15,ls=.14)
    drag=dict(crown,R=-2.53,r=-3.17,rp=-2.27,nod=-.52,twist=-.36,
        look=-.52,L=-.94,l=-1.51,lp=-.63)
    catch=weight(.65,.1,.19,lean=.47,twist=.30,nod=.52,bank=.13,
        R=-.61,r=-1.12,rp=-.12,rroll=-.34,L=.61,l=-.13,lp=.13)
    return keys(t,(0,{}),(6,load),(9,rising),(11,arc),(16,crown),(19,drag),
        (27,catch),(36,{}))

def low(t):
    # A low ankle hook. Return to the breathing crouch used by the C9 exit.
    load=weight(1.14,-.27,.11,lean=.58,twist=-.52,nod=.21,look=.29,
        R=1.05,r=.32,rp=-.18,rroll=-.93,rs=.45,L=-.56,l=-1.33,lp=-.89)
    hit=weight(1.13,.48,.10,lean=.84,twist=.78,nod=.36,bank=.11,
        R=.16,r=-.96,rp=.56,rroll=-.38,rbank=.54,rs=.13,
        L=1.23,l=.64,lp=.28,ls=.35)
    pull=dict(hit,R=.08,r=-.96,rp=.70,rroll=.34,rbank=.69,rs=.09,
        L=1.35,l=1.08,nod=.55,tilt=.22,lean=.97,twist=.93)
    past=dict(pull,lean=.9,twist=1.02,R=.37,r=-1.03,rroll=.77,rp=.38,nod=.68)
    drag=weight(1.07,.23,.17,lean=.76,nod=.32,look=-.48,twist=.31,bank=-.12,
        R=.46,r=-1.05,rp=-.12,rroll=.27,rbank=.3,L=.13,l=-1.31,lp=.24)
    return keys(t,(0,crouch(0)),(4,load),(9,hit),(12,pull),(15,past),
        (22,drag),(32,crouch(0)))

def chop(t,h):
    # Both boots dig in. Point at a patient, cock the cleaver way back,
    # then let the head and free hand continue after the blade bites.
    mark=weight(.74,-.3,.29,lean=.44,twist=-.56,nod=.18-.23*h,look=.24,
        L=-1.09,l=-1.66,lp=-1.29,ls=-.13,R=.42,r=-.93,rp=-.69,rs=.45)
    high=weight(.32,-.55,.47,lean=-.39,twist=-.62,nod=-.09-.19*h,
        bank=.19,tilt=-.14,L=-1.21,l=-1.49,lp=-1.02,ls=-.2,
        R=-3.32,r=-3.68,rp=-2.18,rs=.09,rroll=-.08)
    pitch=dict(high,lean=-.07,twist=-.06,nod=.07-.21*h,hip=.21,bank=.14,left=-.15,right=-.89,flex=.95,
        L=-.32,l=-1.38,lp=-.89,R=-2.09,r=-2.97,rp=-1.83)
    bite=weight(.61-.16*h,.57,.29,lean=.57-.17*h,twist=.81,bank=.07,
        nod=.04-.24*h,R=-.61-.19*h,r=-1.32-.39*h,rp=.04-.35*h,rs=.07,
        L=1.12,l=.72,lp=.43,ls=.27)
    stop=dict(bite,lean=.76-.17*h,twist=.92,nod=.49-.21*h,tilt=.14,
        R=-.48-.17*h,r=-1.01-.37*h,rp=.21-.32*h,
        L=1.54,l=.99,lp=.79,ls=.39,bank=.15)
    stuck=dict(stop,lean=.69-.17*h,twist=.79,nod=.57-.22*h,tilt=-.18,
        look=-.37,R=-.43-.27*h,r=-1.06-.38*h,rp=.18-.31*h,
        L=.74,l=-.11,lp=.32)
    tug=weight(.87,.28,.33,lean=.73,twist=.61,nod=.36,look=-.51,bank=.16,
        R=.06,r=-1.26,rp=.14-.16*h,rroll=.14,L=-.62,l=-1.57,lp=-1.06,ls=-.21)
    loose=weight(.31,-.21,.19,lean=-.26,twist=-.28,nod=-.34,tilt=.21,
        R=.31,r=-1.31,rp=-.69,rroll=-.18,L=.26,l=-.26,lp=.4,ls=.25)
    drop=weight(.39,.11,.1,lean=.16,twist=.09,nod=.27,R=.19,r=-.24,rp=.12)
    return keys(t,(0,{}),(5,mark),(11,high),(14,pitch),(17,bite),(19,stop),
        (24,stuck),(29,tug),(36,loose),(42,drop),(48,{}))

def hoist(t):
    # Crouch over a low handle. The whole doctor heaves up under the wrist.
    coil=weight(1.05,-.32,.13,lean=.84,twist=-.42,nod=-.18,tilt=-.19,
        L=-.57,l=-1.43,lp=-.42,ls=-.21,R=.52,r=-.69,rp=-.16,rroll=.17)
    start=dict(coil,lean=.50,twist=.29,nod=-.42,bank=.23,R=-.07,r=-1.63,
        rp=-.41,L=-.12,l=-1.75,lp=-1.27)
    hit=weight(.22,.36,.13,lean=-.09,twist=.39,nod=-.83,bank=.29,tilt=-.31,
        R=-1.17,r=-2.04,rp=-.61,rs=.11,L=.53,l=-.91,lp=.22,ls=.52)
    peak=dict(hit,lean=-.31,twist=.42,nod=-.99,look=-.28,R=-2.78,
        r=-3.08,rp=-1.47,rs=-.24,L=1.12,l=.46,lp=.27,ls=.23,atoe=.23,btoe=.23)
    tip=dict(peak,lean=-.25,twist=.29,nod=-.82,R=-2.95,r=-3.21,rp=-1.70,
        tilt=-.12,L=.77,l=.27,lp=.05,bank=.16,atoe=.07,btoe=.08)
    sink=weight(.86,.11,.26,lean=.34,twist=-.18,nod=-.31,look=-.35,
        R=-1.47,r=-2.37,rp=-1.24,L=-.58,l=-1.51,lp=-.46,rs=.24)
    inspect=weight(.24,-.28,.16,lean=-.12,twist=-.34,nod=-.46,tilt=.31,
        R=.71,r=-.36,rp=-.29,L=-.69,l=-1.52,lp=-1.21)
    return keys(t,(0,{}),(8,coil),(11,start),(13,hit),(16,peak),(19,tip),
        (24,sink),(32,inspect),(37,dict(inspect,tilt=-.13,nod=-.24,l=-.69)),(44,{}))

def double(t):
    # Clamp the blade in the ground. Without turning the feet, look behind
    # and fire the other fist back past his belt.
    ready=weight(.71,.15,.21,lean=.31,twist=.35,nod=.26,R=-.47,r=-1.51,
        rp=-.31,L=-.63,l=-1.52,lp=-.65)
    load=weight(.44,-.31,.29,lean=-.22,twist=-.36,nod=.24,tilt=.26,bank=.19,
        R=-2.58,r=-3.52,rp=-2.02,L=-1.72,l=-2.28,lp=-1.39,ls=.26)
    slam=weight(.95,.39,.24,lean=.79,twist=.83,nod=.35,bank=-.04,
        R=-.38,r=-1.09,rp=.39,rroll=-.25,L=.37,l=-.46,lp=.12,ls=.61)
    pin=dict(slam,lean=1.03,nod=.78,tilt=.18,R=-.22,r=-.89,rp=.49,
        L=1.02,l=.66,lp=.24,ls=.36,twist=.89)
    peek=dict(pin,lean=.79,twist=.39,nod=.24,look=1.34,tilt=.28,
        R=.05,r=-1.22,rp=.42,rroll=.12,L=-.34,l=-1.22,lp=-.63,ls=.26)
    back=weight(.65,.39,-.16,lean=.24,twist=.93,nod=.30,look=2.25,
        bank=.16,tilt=.15,R=-.58,r=-1.25,rp=.41,
        L=-.29,l=1.22,lp=1.18,ls=-.01,lyaw=-.1,lbend=-.15)
    whack=dict(back,lean=.13,twist=1.14,nod=.38,look=2.6,tilt=-.14,
        L=.18,l=1.33,lp=1.36,lyaw=.18,lbend=.16,R=-.59,r=-1.46,rp=.33)
    puzzled=weight(.65,.49,.11,lean=.42,twist=.81,nod=.28,look=1.85,tilt=.21,
        L=.51,l=.19,ls=.36,R=.26,r=-1.11,rp=.18)
    heave=weight(.32,-.19,.11,lean=-.12,twist=-.21,nod=.12,look=.19,
        L=-.35,l=-.95,lp=-.18,R=.29,r=-.74,rp=-.42)
    return keys(t,(0,{}),(4,ready),(10,load),(15,slam),(18,pin),(25,peek),
        (32,back),(35,whack),(41,puzzled),(48,heave),(54,{}))

def tackle(t):
    # Brace the flat against the shoulder. Scramble into a two-boot skid.
    gather=dict(lean=.71,twist=-.56,hip=-.26,nod=.33,bank=-.12,look=.29,
        L=-1.02,l=-1.39,lp=-1.05,R=.54,r=-.61,rp=-.83,rs=.36,
        left=-1.19,right=.61,flex=1.27,btoe=.52,advance=-.14)
    hit=dict(lean=.92,twist=1.01,hip=.61,nod=.18,bank=-.13,look=.02,
        R=.99,r=-1.58,rp=-.85,rs=.02,rroll=.06,
        L=1.21,l=.67,lp=.47,ls=.24,left=.99,right=-1.31,flex=.81,atoe=.43,
        advance=-.08)
    drive=dict(hit,lean=1.06,twist=1.15,nod=.39,tilt=.21,
        R=1.11,r=-1.63,rp=-.74,L=1.63,l=1.01,lp=.63,
        right=-.46,left=1.06,hip=.44,atoe=.41,btoe=.18,advance=-.04)
    slide=dict(drive,lean=.87,twist=.84,nod=.29,tilt=.13,
        R=.80,r=-1.38,rp=-.46,L=1.12,l=.19,
        left=-1.28,right=.46,hip=-.41,atoe=-.24,btoe=.29,advance=-.06)
    stop=dict(lean=.19,twist=.04,hip=-.55,nod=.43,look=-.38,bank=.28,
        L=-1.34,l=-1.67,lp=-1.11,ls=.23,R=-.33,r=-1.56,rp=.18,rroll=-.38,
        left=-1.27,right=-.41,flex=1.24,atoe=-.32,advance=-.11)
    buckle=weight(.87,-.26,.26,lean=.78,twist=-.29,nod=.62,tilt=.17,
        L=-.18,l=-1.19,lp=.12,ls=.14,R=.8,r=-.15,rp=-.14)
    recover=weight(.31,.11,.06,lean=-.13,twist=.14,nod=-.18,look=.17,
        L=.39,l=-.24,lp=.08,R=.26,r=-.32,rp=-.27)
    return keys(t,(0,gait(0,'RUN')),(4,gather),(9,hit),(12,drive),
        (16,slide),(21,stop),(27,buckle),(34,recover),(40,{}))

def key_pose(slot,t):
    if slot.startswith('FTILT'):return tilt(t,aim(slot))
    if slot.startswith('FSMASH'):return chop(t,aim(slot))
    return dict(JAB_1=jab,JAB_2=answer,UTILT=scoop,DTILT=low,USMASH=hoist,
        DSMASH=double,DASH_ATTACK=tackle)[slot](t)

def pose(slot,t,n):
    p=key_pose(slot,t)
    if slot=='DASH_ATTACK':return p
    # Commit to a different lead when the blow comes from the right.
    # Begin the step before the torso crosses. No stepping on a charge hold.
    if slot.startswith('FSMASH'):
        s=ease(t,(0,0),(5,.85),(10,1),(13,.26),(16,1),(28,1),(34,.55),(42,1))
    elif slot=='DSMASH':
        s=ease(t,(0,0),(4,1),(7,.45),(10,1),(12,.24),(15,1),(41,1),(48,.68),(54,1))
    elif slot=='JAB_1':
        s=ease(t,(0,0),(3,.32),(6,1),(15,1),(20,.7),(24,0))
    elif slot=='JAB_2':
        s=ease(t,(0,1),(4,.46),(6,.18),(10,1),(18,1),(21,.35),(29,1))
    elif slot=='USMASH':
        s=ease(t,(0,0),(8,1),(10,.32),(13,1),(19,1),(22,.61),(24,1))
    else:
        s=ease(t,(0,0),(4,.63),(6,.25),(9,1),(17,1),(22,.7),(n,0))
    p['support']=s
    return p

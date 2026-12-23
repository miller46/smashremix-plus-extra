"""Flying doctor. Angles are world-space rotations relative to the fitted bind.
Arms use the same shoulder, elbow, wrist vocabulary as M06. Pelvis offsets are
in metres. The game supplies the jump arc, air drift, fast fall and landing.
"""
from scripts.drmundo.ground.rounds import keys
from scripts.drmundo.movement.acting import fall

REST=fall(0)

def belly(t):
    # Wind up like a squeezed spring. Belly and steel travel as a pair.
    tuck=dict(lean=.66,twist=-.46,nod=.51,tilt=.22,bank=.11,hip=.22,
        left=-1.32,right=-1.66,flex=1.5,splay=.29,btoe=.16,
        L=-.55,l=-1.78,lp=-1.05,ls=.12,R=.24,r=-.99,rp=-.44,rroll=.32)
    pop=dict(lean=-.49,twist=.15,nod=.14,tilt=-.14,hip=-.27,advance=.28,
        L=1.51,l=.86,lp=.5,ls=.52,R=1.09,r=-1.15,rp=.06,rroll=-.62,rs=.27,
        left=.69,right=.21,flex=.82,splay=.26,atoe=.81,btoe=.57)
    big=dict(pop,lean=-.81,twist=.18,nod=-.39,look=.21,advance=.37,
        L=1.92,l=1.36,lp=.91,ls=.35,R=1.19,r=-.81,rp=.33,rroll=-.1,
        left=1.15,right=.62,flex=.69,atoe=1.02,btoe=.83)
    wobble=dict(big,lean=-.39,twist=.39,nod=.16,tilt=.25,bank=.18,advance=.25,
        left=1.17,right=.03,R=.44,r=-.99,rp=.41,rroll=.55,
        L=1.67,l=1.14,lp=1.05,rs=.18)
    pat=dict(lean=.50,twist=-.18,nod=.81,look=.21,bank=-.12,hip=-.16,
        left=-.24,right=-1.41,flex=.78,splay=.19,atoe=.38,btoe=-.12,
        L=.12,l=-1.47,lp=-.7,ls=-.3,lbend=-1.28,lyaw=-.31,
        R=.96,r=.6,rp=.03,rroll=-.31)
    second=dict(pat,lean=.23,nod=.59,tilt=-.3,left=-.64,lp=-1.32,
        l=-1.26,lbend=-.73,R=.82,r=.31,rp=-.21)
    blink=dict(pat,lean=.38,nod=.78,twist=-.32,look=.39,left=.13,right=-.92,
        R=.69,r=.15,rp=.08,tilt=-.11)
    return keys(t,(0,REST),(3,tuck),(7,pop),(10,big),(14,wobble),
        (20,pat),(24,second),(27,blink),(34,dict(REST,nod=.41,tilt=.14)),(40,REST))

def guillotine(t):
    # Straight left to sight the cut. The blade overtakes the elbow late.
    reach=dict(lean=.36,twist=-.52,nod=.24,look=.25,hip=.28,bank=-.19,
        left=-.78,right=-1.24,splay=.25,flex=1.09,btoe=.31,
        R=-.48,r=-1.56,rp=-.63,rs=.42,L=-1.43,l=-1.65,lp=-1.01,ls=-.16)
    load=dict(lean=-.45,twist=-.66,nod=-.18,tilt=.17,bank=.18,hip=-.63,
        left=-1.35,right=.97,flex=.98,splay=.18,atoe=-.22,btoe=.9,
        R=-3.22,r=-3.58,rp=-2.13,rroll=.21,L=-1.39,l=-1.57,lp=-.84,ls=-.22)
    cross=dict(load,lean=-.09,twist=.09,nod=-.04,hip=-.12,R=-2.35,r=-3.04,
        rp=-1.68,L=-.71,l=-1.58,lp=-.45,left=-.86,right=.82,bank=.26)
    bite=dict(lean=.38,twist=.66,nod=.09,hip=.28,bank=.1,
        left=.24,right=.53,flex=.86,splay=.22,atoe=.33,btoe=.73,
        advance=-.10,R=-.72,r=-1.78,rp=-.35,rs=.19,L=.72,l=.18,lp=.55,ls=.26)
    cut=dict(bite,lean=.87,twist=.97,nod=.52,tilt=.21,hip=.59,
        R=-.10,r=-1.23,rp=.27,rroll=.13,L=1.57,l=1.2,lp=.84,
        left=1.15,right=.02,atoe=.92,btoe=.51,advance=-.12)
    bottom=dict(cut,lean=1.06,nod=.99,twist=.81,bank=-.18,R=-.14,r=-.89,
        rp=.72,rroll=.21,L=1.93,l=1.62,lp=1.09,left=1.46,right=-.55,
        btoe=.15,advance=-.04)
    heave=dict(lean=.79,twist=.34,nod=.77,hip=-.07,bank=.19,
        left=.59,right=-1.29,flex=1.09,atoe=.41,btoe=-.16,splay=.19,
        R=.13,r=-.95,rp=.51,rroll=.35,L=.1,l=-1.06,lp=-.44,ls=.5)
    regain=dict(REST,lean=-.15,twist=-.32,nod=-.16,tilt=-.22,
        L=-1.37,l=-1.79,lp=-1.06,R=.78,r=-.37,rp=-.18,left=.27,right=-.84)
    return keys(t,(0,REST),(3,reach),(7,load),(9,cross),(11,bite),(13,cut),
        (17,bottom),(21,dict(bottom,lean=1.0,twist=.58,nod=1.10,rp=.72,L=1.59,left=1.13)),
        (26,heave),(34,regain),(39,dict(REST,nod=.36,bank=.16)),(44,REST))

def swat(t):
    # Look over the shoulder before the left palm goes back. The front
    # boot kicks forward to balance the hip and the long arm.
    see=dict(REST,nod=.39,tilt=.28,look=1.03,twist=.37,hip=-.21,
        L=-1.29,l=-1.94,lp=-.65,lyaw=-.81,R=.56,r=-.19,rp=.26,right=-1.14)
    load=dict(lean=.49,twist=.48,look=1.82,nod=.21,tilt=.31,hip=-.56,
        left=.82,right=-1.42,flex=.81,splay=.16,btoe=-.32,atoe=.73,
        L=-.67,l=-2.11,lp=-1.1,ls=.48,lbend=-.68,R=.36,r=-.62,rp=.41,rs=.24)
    elbow=dict(load,lean=.25,twist=.9,look=2.32,nod=.09,
        L=.81,l=-.42,lp=-.19,lbend=-.65,R=.31,r=-1.38,hip=.12)
    slap=dict(lean=.14,twist=1.09,nod=.22,look=2.48,tilt=.05,hip=.49,
        left=.36,right=-1.56,flex=.66,splay=.17,atoe=.52,btoe=-.31,
        L=.05,l=1.23,lp=.92,ls=.13,lyaw=-.31,lbend=-.29,
        R=-.17,r=-1.51,rp=.36,rroll=.33,rs=.16)
    full=dict(slap,twist=1.38,bank=-.12,look=2.61,advance=.11,hip=.8,tilt=-.21,nod=.03,
        L=.77,l=1.64,lp=1.35,ls=-.19,lyaw=.1,lbend=.26,
        R=-.58,r=-1.64,rp=.07,left=-.25,right=-1.63,btoe=-.18)
    past=dict(full,lean=.3,twist=1.36,bank=.13,nod=.41,look=2.83,hip=1.01,
        L=.98,l=1.62,lp=1.59,lyaw=.81,lbend=1.05,R=-.31,r=-1.36,
        rp=.31,right=-1.28,left=-.72,flex=1.24)
    survey=dict(lean=.44,twist=.88,look=2.17,nod=.15,tilt=.32,hip=.44,
        left=-1.21,right=-.54,flex=1.12,atoe=.28,btoe=.47,splay=.09,
        L=.56,l=-.18,lp=.26,ls=.42,R=.27,r=-.95,rp=.18,rroll=-.36)
    recoil=dict(REST,twist=-.36,look=.07,tilt=-.21,nod=.53,L=-.58,l=-1.26,lp=-.35,
        left=-.49,right=.54,hip=-.25,btoe=.41,R=1.04,r=.47,rp=.27)
    return keys(t,(0,REST),(3,see),(5,load),(8,elbow),(10,slap),(12,full),
        (16,past),(21,dict(past,look=2.41,tilt=.09,L=.94,l=1.26,r=-1.07)),
        (26,survey),(34,recoil),(39,dict(REST,lean=.4,hip=.23,look=-.21)),(44,REST))

def hook(t):
    # Chin leads. Throw the edge past the hair, let the boots lag, then
    # clutch the empty air with the other hand as if trying to hang on.
    load=dict(lean=.44,twist=-.31,nod=-.41,tilt=-.18,bank=-.22,hip=-.2,
        left=-1.36,right=-1.6,flex=1.41,atoe=.08,btoe=.08,splay=.22,
        L=-1.77,l=-2.16,lp=-1.06,ls=.12,R=-.34,r=-1.65,rp=-.29,rs=.28)
    up=dict(lean=-.18,twist=.54,bank=.21,nod=-.69,tilt=-.22,hip=.45,
        left=-.88,right=.57,flex=.76,atoe=-.06,btoe=.85,splay=.21,
        R=-1.42,r=-2.24,rp=-.76,rs=-.07,L=.01,l=-1.25,lp=-.21,ls=.54)
    point=dict(up,lean=-.36,twist=.27,nod=-1.,tilt=.04,bank=.28,
        R=-2.63,r=-3.06,rp=-1.56,rs=-.17,L=1.19,l=.59,lp=.51,ls=.21,
        left=.09,right=1.09,atoe=.63,btoe=1.25,flex=.29,advance=.06)
    flick=dict(point,lean=-.52,twist=-.41,bank=.05,nod=-1.11,look=-.51,
        R=-2.91,r=-3.28,rp=-1.76,rroll=.25,
        L=.78,l=.37,lp=.42,left=.83,right=.39,hip=-.35,atoe=.88,btoe=.56)
    tip=dict(flick,nod=-.67,tilt=-.26,bank=-.09,left=1.21,right=-.49,flex=.8,
        R=-2.86,r=-3.38,rp=-1.95,L=-.63,l=-1.38,lp=-1.19)
    grab=dict(lean=-.12,twist=-.43,nod=-.56,look=.52,hip=-.39,bank=-.21,
        left=.44,right=-1.28,flex=1.08,atoe=.6,btoe=-.18,splay=.12,
        L=-2.34,l=-2.86,lp=-2.23,ls=-.25,R=-.63,r=-1.33,rp=-.36,rs=.51,rroll=-.69)
    drop=dict(REST,lean=.63,nod=.53,twist=.14,L=-1.33,l=-1.78,lp=-.38,
        R=.74,r=.01,rp=.28,rroll=.22,left=-.66,right=.51,btoe=.53,hip=.34)
    return keys(t,(0,REST),(4,load),(7,up),(9,point),(12,flick),(15,tip),(21,grab),
        (28,drop),(34,dict(REST,nod=.03,lean=.13,R=.59)),(38,REST))

def plunge(t):
    # Peer down between the knees. Pull both boots up and drive the cutting
    # edge below them. No change to the game's vertical velocity or jumps.
    aim=dict(lean=.83,twist=.37,hip=.38,nod=1.03,look=-.22,tilt=.19,
        left=.79,right=-1.36,flex=1.15,splay=.27,atoe=.64,btoe=-.07,
        L=.63,l=-.42,lp=.16,ls=.34,R=-.37,r=-1.24,rp=.45,rs=.18)
    draw=dict(lean=.18,twist=-.35,bank=.22,nod=.78,tilt=-.33,look=-.31,hip=-.35,
        left=-1.47,right=-1.62,flex=1.61,splay=.49,atoe=.02,btoe=.13,
        L=-1.05,l=-1.58,lp=-.73,ls=.1,lbend=-.43,R=-1.89,r=-2.61,rp=-1.04,rs=.19)
    aim2=dict(draw,lean=.66,twist=.19,nod=.92,tilt=.08,hip=.15,
        L=.27,l=-.46,lp=.52,ls=.51,R=-.35,r=-1.83,rp=.27,rs=.06,
        left=.23,right=-.52,atoe=.47,btoe=.35)
    pierce=dict(lean=1.03,twist=.65,nod=1.18,tilt=.21,hip=.63,bank=-.13,advance=.03,
        left=1.39,right=.47,flex=1.27,splay=.36,atoe=.93,btoe=.66,
        L=1.59,l=1.46,lp=.96,ls=.32,R=.43,r=-.23,rp=1.39,rs=-.21,rroll=.12)
    under=dict(pierce,lean=1.29,twist=.74,nod=1.32,look=.18,hip=.43,
        left=1.68,right=1.14,flex=1.13,splay=.29,atoe=1.33,btoe=.85,
        L=2.01,l=1.89,lp=1.4,R=.81,r=.07,rp=1.51,rs=-.36)
    pull=dict(under,lean=1.11,twist=.25,nod=1.47,look=-.21,bank=.21,hip=-.13,
        R=.74,r=.36,rp=1.61,rroll=-.26,L=1.69,l=1.17,lp=.33,
        left=1.21,right=.68,atoe=.73,btoe=.40)
    stuck=dict(lean=.88,twist=.39,bank=.08,nod=.87,hip=.26,look=-.46,
        left=.82,right=-1.3,flex=1.03,atoe=.61,btoe=.13,splay=.28,
        L=-.24,l=-1.04,lp=-.57,ls=-.1,lbend=-.73,R=.32,r=-.77,rp=.71)
    release=dict(REST,lean=-.33,nod=-.19,twist=-.46,bank=-.14,
        left=-.66,right=-1.37,flex=1.22,R=.47,r=-1.14,rp=-.08,rroll=-.27,
        L=.61,l=-.11,lp=.32,ls=.52)
    return keys(t,(0,REST),(4,aim),(8,draw),(10,aim2),(13,pierce),(16,under),
        (19,pull),(26,stuck),(33,release),(40,dict(REST,nod=.57,lean=.55,rp=.21)),(48,REST))

def seat(depth,hip=.0,step=.0,**pose):
    # Feet meet first. Pelvis roll and height come from the fitted boot soles.
    return dict(left=-depth+step,right=-depth-step,flex=depth*1.14,
        hip=hip,splay=.12*depth,support=1.,plant=-1.,**pose)

def land(slot,t,n):
    if slot=='NAIR':
        # The belly settles a beat after the feet. A reassuring pat.
        feet=seat(.34,.19,.11,lean=-.12,twist=.34,nod=.03,
            L=.84,l=.34,lp=.31,ls=.56,R=.71,r=-.69,rp=.12,rs=.29)
        low=seat(.94,.2,.09,lean=.67,twist=-.31,nod=.73,tilt=.19,
            L=-.49,l=-1.17,lp=-.8,ls=-.21,lbend=-.91,
            R=1.13,r=.57,rp=.06,rs=.16)
        bounce=seat(.23,-.09,-.07,lean=-.24,twist=-.17,nod=.19,look=.26,
            L=-.17,l=-1.56,lp=-1.25,ls=-.26,lbend=-1.31,R=.6,r=.04,rp=-.16)
        return keys(t,(0,feet),(3,low),(6,bounce),(9,seat(.27,lean=.16,nod=.31,
            L=.18,l=-.75,lp=.02,lbend=-.68,R=.13,r=-.21,rp=.04)),(n,{}))
    if slot=='FAIR':
        # The cleaver continues down and across even with both boots stopped.
        feet=seat(.47,.35,.26,lean=.58,twist=.68,nod=.22,bank=.07,
            R=-.23,r=-1.27,rp=.11,rroll=.05,L=.94,l=.54,lp=.36,ls=.26)
        low=seat(.99,.42,.22,lean=1.03,twist=.92,nod=.78,tilt=.13,
            R=-.08,r=-1.13,rp=.45,rroll=.28,L=1.41,l=1.06,lp=.72)
        sweep=dict(low,lean=.87,nod=.89,look=.46,bank=.15,
            R=-.23,r=-1.15,rp=.36,rroll=.73,L=.82,l=.12,lp=.51)
        pull=seat(.59,.14,.12,lean=.49,nod=.23,twist=.26,look=-.26,
            R=.15,r=-1.22,rp=.12,rroll=.41,L=-.31,l=-1.19,lp=-.38,ls=.22)
        return keys(t,(0,feet),(3,low),(5,sweep),(9,pull),(13,dict(lean=-.08,
            nod=-.04,l=-.42,r=-.3,rp=-.15)),(n,{}))
    if slot=='BAIR':
        # Keep looking back. Bring the torso home before the head catches up.
        feet=seat(.32,.4,.27,lean=.24,twist=.96,nod=.24,look=1.97,tilt=.17,
            L=.79,l=1.06,lp=.61,ls=.21,R=-.13,r=-1.38,rp=.23)
        low=seat(.89,.44,.21,lean=.69,twist=1.13,bank=.18,nod=.53,look=2.37,
            L=1.14,l=1.47,lp=.99,ls=.34,R=-.33,r=-1.52,rp=.02)
        linger=seat(.58,.18,.14,lean=.47,twist=.68,nod=.18,look=2.08,tilt=-.26,
            L=.68,l=.24,lp=.29,ls=.51,R=.43,r=-.81,rp=.05)
        snap=seat(.22,-.17,-.12,lean=-.07,twist=-.23,nod=-.07,look=.36,
            L=-.57,l=-.94,lp=-.12,R=.57,r=-.14,rp=-.17)
        return keys(t,(0,feet),(3,low),(7,linger),(12,snap),(n,{}))
    if slot=='UAIR':
        # Eyes search overhead while the shoulder folds under the weight.
        feet=seat(.31,.13,.11,lean=-.18,twist=.14,nod=-.67,look=-.22,tilt=-.17,
            R=-1.66,r=-2.31,rp=-1.24,rs=.34,L=.51,l=-.22,lp=.13,ls=.44)
        sink=seat(.92,-.19,-.14,lean=.37,twist=-.34,nod=-.51,tilt=.27,
            R=-.53,r=-1.59,rp=-.72,rs=.49,L=-.93,l=-1.53,lp=-.29)
        second=seat(.54,-.11,-.07,lean=.54,twist=.08,nod=.59,look=-.16,
            R=.23,r=-.69,rp=.13,rroll=-.26,L=.19,l=-.31,lp=.25)
        return keys(t,(0,feet),(3,sink),(6,second),(9,dict(lean=-.06,nod=.04,
            R=.32,r=-.23,rp=-.04,l=-.43)),(n,{}))
    # Land with the edge braced on the floor. A second knee dip, then a
    # sharp tug as if the blade just came free of the stage.
    feet=seat(.71,.27,.11,lean=.82,twist=.52,nod=.77,bank=.08,
        L=1.06,l=.85,lp=.31,ls=.31,R=.31,r=-.84,rp=.55,rs=.06)
    plant=seat(1.18,.28,.11,lean=1.04,twist=.69,nod=1.06,tilt=.11,
        L=.47,l=-.46,lp=.19,ls=.39,R=.27,r=-1.11,rp=.53,rs=.13)
    grip=dict(plant,nod=.79,look=-.43,twist=.42,lean=.91,
        R=.17,r=-1.04,rp=.58,L=-.21,l=-1.27,lp=-.54,ls=-.29,lbend=-.96)
    dig=dict(grip,lean=1.08,nod=1.01,tilt=-.19,R=.21,r=-1.16,rp=.54,L=-.32,lp=-.94)
    free=seat(.27,-.14,-.09,lean=-.29,twist=-.39,nod=-.44,tilt=.21,
        R=.29,r=-1.17,rp=-.63,rroll=-.33,L=-.09,l=-1.56,lp=-1.11,lbend=-.51)
    return keys(t,(0,feet),(3,plant),(6,grip),(9,dig),(13,free),
        (17,seat(.31,.01,.05,lean=.18,nod=.31,R=.23,r=-.22,rp=.03,L=.36,l=-.22)),(n,{}))

def pose(slot,t,n):
    if slot.startswith('LANDING_'):return land(slot[8:],t,n)
    return dict(NAIR=belly,FAIR=guillotine,BAIR=swat,UAIR=hook,DAIR=plunge)[slot](t)

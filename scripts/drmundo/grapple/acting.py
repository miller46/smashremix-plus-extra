"""M08 office hours. The cleaver stays in the right hand, away from the patient.
Only the head and the weapon arm move on the engine's held pull pose.
"""
from scripts.drmundo.ground.rounds import keys

def brace(k,hip,step,**p):
    return dict(left=-k-step,right=-k+step,flex=k*1.13+abs(step)*.38,hip=hip,
        splay=.10*k,support=1.,plant=-.90,**p)

ready=brace(.31,-.18,.12,lean=.12,twist=-.22,nod=.11,L=-.44,l=-1.16,lp=-.5,R=.35,r=-.21,rp=-.08)
near=brace(.55,-.12,.22,lean=.31,twist=-.43,nod=.31,look=-.26,bank=-.08,
    L=.07,l=-1.53,lp=-.63,lyaw=-.21,lbend=-1.22,ls=-.44,
    R=.82,r=.26,rp=.12,rroll=-.27,rs=.16)
reach=brace(.66,-.33,.27,lean=.52,twist=-.72,nod=.29,look=.12,bank=-.15,
    L=-.30,l=-1.6,lp=-1.04,lyaw=-.38,lbend=-1.07,ls=-.46,
    R=1.21,r=.67,rp=.29,rroll=-.38,rs=.12)
catch=keys(11.35,(10,near),(13,reach))
held=brace(.41,-.19,.22,lean=.005,twist=-.86,nod=-.06,look=.16,tilt=.17,
    L=-.71,l=-1.84,lp=-.97,ls=-.48,lyaw=-.32,lbend=-1.16,
    R=.99,r=.31,rp=-.02,rs=.18,rroll=-.31)

def grab(t):
    # Open the empty hand low. Snatch up and forward. Miss, and he
    # double-checks the fist to find out where the patient went.
    wind=brace(.57,.18,.04,lean=-.04,twist=.36,nod=.37,look=-.41,tilt=-.24,
        L=.69,l=-.88,lp=-1.12,ls=.35,R=.29,r=-.69,rp=-.46,rs=.51)
    scoop=dict(near,lean=.23,twist=-.09,hip=.02,L=.41,l=-1.31,lp=-.46,bank=.08)
    miss=dict(reach,lean=.73,nod=.59,bank=-.22,L=-.59,l=-1.34,lp=-.54,lbend=-.85,R=1.3)
    examine=dict(ready,lean=.32,nod=.63,look=-.54,tilt=.28,
        L=.07,l=-2.02,lp=-1.76,lbend=-.78,lyaw=-.11,R=.84,r=.27,rp=.02)
    return keys(t,(0,{}),(4,wind),(8,scoop),(10,near),(11,catch),(13,reach),
        (15,miss),(19,examine),(21,dict(examine,look=-.34,tilt=-.09,lp=-1.37)),(26,{}))

def pull(t):
    # Catch his own balance with a knee dip and hoist the patient for inspection.
    take=dict(reach,lean=.48,nod=.48,L=-.56,l=-1.4,lp=-.78,R=1.04,r=.37)
    dip=brace(.82,-.32,.28,lean=.52,twist=-.69,bank=-.18,nod=.71,look=-.24,
        L=-.45,l=-1.55,lp=-.79,lyaw=-.37,lbend=-1.12,ls=-.45,R=.82,r=.33,rp=.03,rs=.23)
    lift=dict(held,lean=-.17,twist=-.87,nod=-.29,look=.29,tilt=-.18,
        L=-.66,l=-1.99,lp=-1.23,R=.91,r=.37,rp=.08,bank=.15)
    return keys(t,(0,catch),(3,take),(6,dip),(12,lift),(15,dict(held,nod=-.2,tilt=-.1)),(18,held))

def hold(t):
    # Quizzical head tilt, weigh the tool, double nod, ready for a decision.
    peek=dict(held,nod=.31,look=.32,tilt=.53,R=.77,r=-.18,rp=-.36)
    tool=dict(held,nod=.12,look=.93,tilt=-.28,R=1.32,r=-.34,rp=-.79,rs=.28,rroll=.13)
    shrug=dict(tool,look=.05,nod=-.41,tilt=-.38,r=-.52,rs=.27,rp=-.51)
    nod=dict(held,nod=.34,tilt=.01,R=.91,r=.18,rp=-.26)
    return keys(t,(0,held),(8,peek),(13,dict(peek,nod=.21,tilt=.39)),(22,tool),
        (28,shrug),(35,nod),(40,dict(held,nod=-.28,tilt=-.05)),(45,dict(nod,nod=.21)),
        (52,dict(held,look=-.2,nod=-.12)),(60,held))

def forward(t):
    # Pump the knees and throw the entire shoulder behind the palm.
    rise=dict(held,lean=-.22,nod=-.19,look=.3,tilt=-.3,L=-.71,l=-1.92,lp=-1.32,
        R=.48,r=-.42,rp=-.57,bank=.14)
    crouch=brace(.89,.04,.25,lean=.29,twist=-.68,nod=.56,tilt=.18,bank=.17,
        L=-.59,l=-1.69,lp=-1.,ls=-.45,lyaw=-.31,lbend=-1.08,R=.79,r=-.39,rp=-.36,rs=.36)
    throw=brace(.62,-.65,.23,lean=.64,twist=-1.09,nod=.13,look=-.32,tilt=-.17,bank=-.16,
        L=-1.46,l=-1.86,lp=-1.47,lyaw=-.24,lbend=-.61,ls=-.36,
        R=1.52,r=1.21,rp=.57,rs=.17)
    drive=dict(throw,lean=.45,nod=-.17,L=-1.86,l=-2.06,lp=-1.81,
        R=1.62,r=1.42,rp=.83,bank=-.32)
    past=dict(throw,lean=.91,nod=.69,bank=-.24,L=-1.12,l=-1.34,lp=-.64,lbend=-.61,
        R=1.21,r=.99,rp=.38,look=-.48)
    wave=dict(ready,nod=-.26,look=-.3,tilt=.29,L=-1.46,l=-2.7,lp=-1.97,ls=.16,lyaw=-.24,
        R=.56,r=.03,rp=.05)
    return keys(t,(0,held),(5,rise),(12,crouch),(15,dict(crouch,lean=.35,twist=-.8,nod=.23)),
        (19,throw),(21,drive),(25,past),(29,dict(past,nod=.16,look=.08,lean=.58)),
        (34,wave),(37,dict(wave,l=-2.32,lp=-1.11,tilt=-.15)),(44,{}))

def backward(t):
    # Squat, heave and let the load pull him into a backwards arch.
    look=dict(held,lean=.23,look=1.54,tilt=-.14,nod=.1,twist=-.66,bank=.18,R=.76,r=-.51,rp=-.23)
    load=brace(1.03,-.32,.18,lean=.77,twist=-.79,nod=.68,look=.26,bank=-.11,
        L=-.61,l=-1.51,lp=-1.03,ls=-.45,lyaw=-.35,lbend=-1.14,
        R=-.07,r=-1.28,rp=-.25,rs=.36)
    lift=brace(.41,-.27,.2,lean=-.03,twist=-.31,nod=-.49,tilt=.17,look=.15,bank=.13,
        L=-1.79,l=-2.51,lp=-1.79,ls=-.53,lyaw=-.5,lbend=-1.11,
        R=-.33,r=-1.56,rp=-.14,rs=.27)
    high=brace(.12,.18,.03,lean=-.21,twist=.03,nod=-.94,tilt=-.15,look=.36,bank=-.21,
        L=-3.03,l=-3.38,lp=-2.85,ls=-.22,lyaw=-.18,lbend=.48,R=-.57,r=-1.63,rp=-.28,rs=.08)
    toss=brace(.27,.49,-.11,lean=-.51,twist=.72,nod=-.75,look=1.42,bank=-.36,
        L=-4.01,l=-4.06,lp=-3.73,ls=-.31,lyaw=.26,lbend=.57,
        R=-.65,r=-1.47,rp=.07,rs=.04)
    finish=dict(toss,lean=.17,nod=.06,look=2.26,tilt=.24,twist=1.13,bank=-.16,
        L=-5.15,l=-5.14,lp=-5.36,R=-.12,r=-1.05,rp=.26)
    inspect=dict(ready,lean=.47,nod=.24,look=2.37,tilt=-.28,twist=.73,hip=.24,
        L=-5.78,l=-6.82,lp=-6.14,R=.27,r=-.68,rp=.36)
    reset=dict(ready,look=.34,twist=-.42,nod=.52,tilt=.19,L=-6.61,l=-7.26,lp=-6.6)
    return keys(t,(0,held),(5,look),(10,load),(13,dict(load,nod=.28,L=-.86,l=-1.86)),
        (16,lift),(19,high),(22,toss),(27,finish),(33,inspect),(36,dict(inspect,look=2.02,tilt=.08)),
        (42,reset),(48,dict(L=-6.2831853,l=-6.2831853,lp=-6.2831853)))

def pose(slot,t,n):
    p=dict(GRAB=grab,GRAB_PULL=pull,GRAB_HOLD=hold,THROW_F=forward,THROW_B=backward)[slot](t)
    # Lift the lead boot to step out for the catch and stamp through
    # each release. The other boot bears the weight throughout.
    for start,end,h in dict(GRAB=[(3,10,.069),(16,26,.052)],GRAB_PULL=[],GRAB_HOLD=[],
            THROW_F=[(14,20,.091),(29,42,.054)],THROW_B=[(15,23,.086),(27,41,.055)])[slot]:
        if start<t<end:
            from math import sin,pi
            v=sin(pi*(t-start)/(end-start))**2
            p.update(stride=h*v,atoe=-.26*v)
    return p

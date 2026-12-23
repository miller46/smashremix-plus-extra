"""Mundo movement keys in body space. Angles are radians, distances are metres.
Positive pitch sends a dangling limb back. The chest and boots follow independent
arcs. Only the pelvis carries local compression. The game supplies travel.
"""
from math import pi, sin, cos, asin

TAU=2*pi

def ease(t,*knots):
    if t<=knots[0][0]:return knots[0][1]
    for (a,x),(b,y) in zip(knots,knots[1:]):
        if t<=b:
            w=(t-a)/(b-a)
            return x+(y-x)*(w*w*(3-2*w))
    return knots[-1][1]

def beat(t,a,b,c):
    return ease(t,(a,0),(b,1),(c,0))

def stance(**values):
    return values

def blend(a,b,f):
    return {k:a.get(k,0)*(1-f)+b.get(k,0)*f for k in a.keys()|b.keys()}

def idle(t):
    # Two unequal breaths. On the second he inspects the cleaver, cocks
    # his head as though diagnosing it, then lets its weight win.
    deep=beat(t,0,27,67)
    short=beat(t,67,95,144)
    lift=deep+.76*short
    lag=beat(t,6,37,72)+.75*beat(t,72,106,144)
    tip=beat(t,60,88,131)
    glance=ease(t,(54,0),(76,1),(96,1),(116,0))
    settle=beat(t,111,121,139)
    return stance(lean=-.17*lift+.055*lag+.12*tip+.07*settle,twist=-.17*tip+.095*deep,
        nod=-.19*lag+.32*glance+.15*settle,look=-.72*glance,tilt=-.28*tip,
        bank=-.055*deep+.095*tip,shift=-.038*deep+.04*tip,hip=.045*lag,
        L=.14*lag-.17*lift+.19*tip,l=-.55*lift+.065*tip,lp=.14*lag,
        R=.22*deep-.36*tip+.12*settle,r=-.40*lift-1.06*tip+.1*settle,
        rp=-.18*lag-.60*beat(t,68,94,126)+.19*settle,rroll=.15*tip,
        flex=.37*lag+.21*settle,ls=.13*lift,rs=.05*lift)

def crouch(t):
    q=TAU*t/80
    breath=.5-.5*cos(q)
    peek=beat(t,29,48,74)
    return stance(lean=.84-.12*breath,twist=.18+.08*peek,nod=.33-.20*peek,look=.28*peek,
        bank=-.08+.06*sin(q),tilt=.085*sin(q),shift=.025*sin(q),
        L=-.19,l=-1.12-.12*breath,lp=.24-.13*peek,ls=.32,
        R=.65-.1*breath,r=-.78+.12*breath,rp=.23-.12*breath,rroll=-.05,rs=.1,
        left=-1.10+.09*breath,right=-1.10+.09*breath,flex=1.19,splay=.135,
        advance=-.253+.012*breath)

def gather(amount=1):
    return blend({},stance(lean=.57,twist=-.16,nod=.26,tilt=.13,
        L=.77,l=.01,lp=.21,ls=.22,R=.92,r=.23,rp=.42,rs=.16,
        left=-.92,right=-.92,flex=1.19,splay=.1,advance=-.208),amount)

def gait(t,slot):
    # The three walking tiers can switch at a normalised clock value.
    # Three pairs per loop retain the same stepping foot through a switch.
    n,reach,weight,carry={'WALK_SLOW':(85,.19,.34,.00914286),
        'WALK_MEDIUM':(95,.56,.63,.03657143),'WALK_FAST':(64,.73,.86,.064),
        'RUN':(20,1.18,1,.21428571)}[slot]
    run=slot=='RUN'
    period=n if run else n/3
    q=TAU*(t-4.5 if run else t)/period
    s=sin(q); c=cos(q)
    stride=reach*s
    # Oppose pelvis and shoulders. A late elbow pulls the blade past the
    # hip while the left fist punches out in front of the leading shoulder.
    wind=sin(q-.30);fist=sin(q-.67)
    force=(.19+.81*weight)*(.92+.08*cos(q/3)) if not run else 1
    sink=.5+.5*cos(2*q-.74)
    yaw=(.64 if run else .37*weight)*s
    push=.5*carry if run else .10*carry
    p=stance(hip=yaw,lean=(.31 if run else .16*weight)+.14*force*sink,
        twist=-(.43 if run else .33*weight)*wind,
        bank=.115*weight*c,shift=.078*weight*c,advance=push*(-sin(2*q))*.57,
        nod=.06*weight+.12*force*sin(2*q-1.32),look=-.15*force*fist,
        tilt=.068*weight*sin(q-.64),
        L=-(1.09 if run else .79*force)*wind,l=-(.78 if run else .37*force)-(.99 if run else .62*force)*fist,
        lp=-.74*force*fist,ls=.19*force,
        R=(1.06 if run else .63*force)*wind,r=-(.48 if run else .26*weight)+(.94 if run else .55*force)*fist,
        rp=(.12 if run else .21*force)+.14*force*sin(q-.97),rs=.16*force,
        rroll=-.14*weight*(1+wind),left=stride-.07*weight,right=-stride-.07*weight,
        flex=.76*weight*sink+.16*weight,splay=.06*weight)
    for side,sign in [('a',1),('b',-1)]:
        swing=(1-sign*c)*.5
        heel=max(0,sign*s)
        toe=max(0,-sign*s)
        # Recover the heel behind his hip before swinging through. A foot
        # pitched down on its own would prop up the opposite step.
        drag=(1-sign*cos(q+.29))*.5
        p['left' if sign>0 else 'right']+=(1.14 if run else .31+.61*weight)*drag**2
        p[side+'toe']=weight*(.49*heel**2-.18*toe**2+(.25 if run else .08)*drag**3)
        p[side+'knee']=weight*(.61*swing+.28*heel)
        if sign*c>0:p[side+'toe']*=max(0,(abs(s)-.27)/.73)
        if sign*c>.62:
            d=asin(s*sign)*period/TAU
            p['plant']=sign
            p['target']=d*carry
            p['lock']=ease(abs(d),(.64 if run else .055*period,1),(.142*period,0))
    if run:
        p['float']=.158*ease(abs(s),(.21,0),(1,1))
        # The sound beats span 4–5 and 14–15. Keep the support boot flat.
        if int(t)%10 in (4,5):
            sign=1 if int(t)%20==4 or int(t)%20==5 else -1
            p[('a' if sign>0 else 'b')+'toe']=0.
    return p

def drive(slot,t):
    if slot.startswith('WALK') or slot=='RUN':return gait(t,slot)
    if slot=='DASH':
        p=gait(t-16,'RUN')
        launch=beat(t,0,4,14)
        p.update(lean=p['lean']+.34*launch,nod=p['nod']+.10*launch,
            R=p['R']+.43*launch,rp=p['rp']-.14*launch)
        if t>=16:p=gait(max(0,t-17),'RUN')
        return blend({},p,ease(t,(0,0),(5,1),(20,1),(29,0)))
    if slot=='RUN_BRAKE':
        skid=stance(lean=-.33,twist=-.35,nod=.24,bank=-.13,hip=-.28,
            L=-1.03,l=-1.32,lp=.3,ls=.28,R=-.44,r=-1.12,rp=-.27,rs=.11,
            left=-1.14,right=-.56,flex=1.13,atoe=-.21,advance=-.19)
        rebound=stance(lean=.43,twist=.22,nod=.39,hip=.13,R=.38,r=-.24,rp=.39,
            L=.38,l=-.56,lp=-.09,left=-.46,right=-.62,advance=-.13,flex=.76)
        p=blend(gait(0,'RUN'),skid,ease(t,(0,0),(6,1)))
        p=blend(p,rebound,ease(t,(8,0),(15,1)))
        return blend(p,{},ease(t,(15,0),(30,1)))
    if slot=='TURN':
        w=beat(t,0,4,12)
        p=blend({},stance(lean=.27,twist=.32,nod=.16,look=.65,bank=.12,hip=-.22,
            L=-.35,l=-.79,lp=-.29,R=.47,r=-.47,rp=.265,left=-.27,right=.55,btoe=.39,flex=.68),w)
        p['yaw']=pi*ease(t,(0,0),(9,1))
        p['twist']-=.48*beat(t,4,7,12)
        p['look']-=.5*beat(t,4,7,12)
        return p
    if slot=='RUN_TURN':
        # TopN keeps the initial heading until the next Run starts.
        p=gait(t,'RUN')
        skid=stance(lean=-.12,twist=.55,nod=.24,bank=.165,look=1.04,hip=-.32,
            L=.55,l=-.72,lp=.14,ls=.21,R=-.7,r=-1.18,rp=-.04,rs=.14,
            left=-1.08,right=-.37,flex=1.07,atoe=-.25,advance=-.17)
        plant=stance(lean=.53,twist=.27,nod=.22,look=.64,bank=.17,hip=-.31,
            L=-.43,l=-1.27,lp=.05,ls=.18,R=.88,r=.23,rp=.43,rs=.28,
            left=-.62,right=.73,flex=.78,btoe=.49,advance=-.07)
        p=blend(p,skid,ease(t,(0,0),(8,1)))
        p=blend(p,plant,ease(t,(9,0),(17,1)))
        p=blend(p,gait(t-28,'RUN'),ease(t,(17,0),(28,1)))
        p['yaw']=pi*ease(t,(7,0),(23,1))
        return p
    raise KeyError(slot)

def fall(t,double=False):
    q=TAU*t/32
    c=cos(q);s=sin(q);lag=sin(q-.7)
    if double:
        # After a second leap he's spent. Belly forward, boots pedalling,
        # free hand reaching up while the weight of the cleaver trails.
        return stance(lean=-.15+.085*s,twist=.32-.15*c,nod=.32+.085*lag,
            bank=.13*c-.10,tilt=.09*s,look=.1*lag,hip=-.22+.16*s,
            left=-.60-.48*c,right=.33+.52*c,flex=.49,splay=.22,
            atoe=.11-.26*c,btoe=.48+.28*c,
            L=-1.79-.27*s,l=-2.12-.32*lag,lp=-.81+.27*c,ls=.45,
            R=1.25+.23*s,r=.66+.27*lag,rp=.22+.12*lag,rroll=-.27,rs=.22)
    return stance(lean=.29+.06*s,twist=-.22+.14*c,nod=.28+.10*lag,
        bank=.085*c,tilt=.08*s,hip=.12-.11*s,
        left=.46+.34*c,right=-.66-.32*c,flex=.66,splay=.14,
        atoe=.48+.23*c,btoe=.08-.19*c,
        L=-1.02-.24*s,l=-1.54-.25*lag,lp=.13+.27*c,ls=.32,
        R=.89+.25*s,r=.19+.32*lag,rp=.12+.13*lag,rroll=-.22,rs=.29)

def jump(slot,t,n):
    air=slot.startswith('AIR')
    back=slot.endswith('_B')
    if not air:
        p=gather()
        drive=stance(lean=-.31 if back else .08,twist=-.33 if back else -.14,
            bank=.14 if back else -.12,nod=-.28,look=-.38 if back else .09,
            L=-.85 if back else -1.42,l=-1.83 if back else -1.95,
            lp=-.52,ls=.14,R=-.67 if back else .83,r=-1.21 if back else .2,
            rp=.16 if back else .43,rs=.18,left=.49 if back else -.69,
            right=-.63 if back else .72,flex=.48,splay=.12,
            atoe=.29 if back else .05,btoe=-.18 if back else .68)
        p=blend(p,drive,ease(t,(0,0),(7,1)))
        apex=stance(lean=-.08 if back else .23,twist=-.27 if back else -.40,
            bank=-.15 if back else .15,nod=.16,look=-.18 if back else .15,
            hip=.32 if back else -.32,
            L=-1.24 if back else -1.22,l=-1.94 if back else -1.71,
            lp=-.48,ls=.20,R=.04 if back else 1.47,r=-.81 if back else 1.02,
            rp=.19 if back else .35,rs=.2,left=.8 if back else -1.39,
            right=-1.43 if back else .89,flex=.69,splay=.24,
            atoe=.5 if back else -.22,btoe=-.31 if back else .6)
        p=blend(p,apex,ease(t,(6,0),(n*.47,1)))
        recoil=beat(t,7,13,23)
        p['rp']-=.18*recoil
        p['nod']-=.13*recoil
        p['bank']+=.13*recoil
        if not back:
            p['l']-=.30*recoil
            p['lp']-=.49*recoil
    else:
        p=fall(0)
        # Fold round his belly for the native back somersault. The forward
        # second jump punches through the top of the first one's silhouette.
        if back:
            apex=stance(lean=.31,twist=.15,nod=.54,hip=.27,look=-.18,
                left=-1.52,right=-1.04,flex=.93,splay=.24,atoe=-.27,btoe=.12,
                L=-.75,l=-1.48,lp=-.92,ls=.28,R=-.08,r=-1.17,rp=.36,rroll=-.37)
            p=blend(p,apex,ease(t,(0,0),(10,1)))
        else:
            stretch=stance(lean=-.24,nod=-.36,bank=-.14,twist=-.31,
                left=-.3,right=.56,flex=.48,splay=.15,atoe=.17,btoe=.37,
                L=-2.43,l=-2.80,lp=-2.1,ls=.18,R=.81,r=.53,rp=.17,rs=.22)
            apex=stance(lean=.24,nod=.11,bank=.14,twist=-.34,hip=.3,
                left=.86,right=-1.52,flex=.88,splay=.23,atoe=.54,btoe=-.21,
                L=-1.36,l=-1.83,lp=-.88,ls=.25,R=-.21,r=-1.20,rp=.19,rs=.31)
            p=blend(p,stretch,ease(t,(0,0),(9,1)))
            p=blend(p,apex,ease(t,(9,0),(25,1)))
    return blend(p,fall(0,air),ease(t,(n*.48,0),(n,1)))

def landing(slot,t):
    special=slot=='LANDING_SPECIAL'
    heavy=slot=='LANDING_HEAVY'
    n=22 if special else 11
    tick=t/n
    p=fall(0,heavy)
    # Plant on contact. The arm and chin keep going for another beat.
    for k in ('left','right','flex','splay','atoe','btoe','hip'):p[k]=0
    low=stance(lean=.72 if special else .65 if heavy else .47,
        bank=.11,twist=.11,nod=.51 if special or heavy else .32,
        left=-.99 if heavy or special else -.71,right=-.99 if heavy or special else -.71,
        flex=1.25,splay=.10,advance=-.23 if heavy or special else -.17,
        R=.35,r=-.58,rp=.27,rs=.14,L=-.35,l=-1.03,lp=.33,ls=.18)
    peak=5 if special else 3
    p=blend(p,low,ease(t,(0,0),(peak,1)))
    p=blend(p,{},ease(t,(peak,0),(n,1)))
    p['nod']+=.09*beat(t,peak,peak+1,n)-.09*beat(tick,.42,.73,1)
    p['rp']+=.09*beat(t,peak,peak+2,n)
    return p

def pose(slot,t,n):
    if slot=='IDLE':return idle(t)
    if slot=='CROUCH_IDLE':return crouch(t)
    if slot=='CROUCH':return blend({},crouch(0),ease(t,(0,0),(6,1.04),(8,1)))
    if slot=='CROUCH_END':return blend(crouch(0),{},ease(t,(0,0),(8,1.04),(10,1)))
    if slot=='JUMP_SQUAT':return gather(ease(t,(0,0),(3,1),(4,1),(11,0)))
    if 'JUMP' in slot:return jump(slot,t,n)
    if slot=='FALL':return fall(t)
    if slot=='FALL_AERIAL':return fall(t,True)
    if slot.startswith('LANDING'):return landing(slot,t)
    return drive(slot,t)

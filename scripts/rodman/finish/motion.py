"""Court movement on the existing rig. Rest-space +X is left, -Y faces the opponent."""
from math import cos, sin, pi
from mathutils import Vector as V
from scripts.rodman.foundation.stance import aim, pitch, yaw, rot, posture, smooth
from scripts.rodman.foundation.shooting import blend

MOVEMENT=dict(DASH=29, RUN=20, RUN_BRAKE=30, RUN_TURN=28, JUMP_SQUAT=11,
              JUMP_F=35, JUMP_B=40, AIR_JUMP_F=50, AIR_JUMP_B=35,
              FALL=42, FALL_AERIAL=42, LANDING_LIGHT=11, LANDING_HEAVY=11)
LOOPS={'RUN','FALL','FALL_AERIAL'}
GUARD=((.273,-.152,.058),(-.273,.318,.058))
READY=((.475,-.598,1.291),(-.546,-.248,1.106))

def mix(a,b,x):
    return V(a).lerp(V(b),x)

def gate(t,a,b):
    return smooth((t-a)/(b-a))

def accent(t,a,b,c,d):
    return gate(t,a,b)-gate(t,c,d)

def neutral(rest):
    return posture(rest,'IDLE',0,96)

def body(rest,*,hips=(.005,.012,-.153),yaw_=-.48,lean=.32,bank=-.045,look=-.064,
         feet=GUARD,hands=READY,toes=(0,0),poles=None,wrists=None,pelvis=None,face=-.06):
    d=V(hips)
    center=rest['pelvis']+d
    hip=yaw(yaw_*.6 if pelvis is None else pelvis)
    chest=yaw(yaw_)@pitch(lean)@rot((0,1,0),bank)
    head=yaw(face)@pitch(look)
    q=dict(pelvis=hip,spine=chest,neck=chest.slerp(head,.42),head=head)
    for i,(side,sign) in enumerate((('.L',1),('.R',-1))):
        upper,fore,hand,thigh,shin,foot=[name+side for name in
            ('upper_arm','forearm','hand','thigh','shin','foot')]
        def solve(a,b,c,base,target,pole):
            origin=center+base@(rest[a]-rest['pelvis'])
            q[a],q[b]=aim(origin,V(target),V(pole),rest[b]-rest[a],rest[c]-rest[b],base)
        solve(thigh,shin,foot,hip,feet[i],(.32*sign,-1,0))
        q[foot]=yaw(.31*sign-.17)@pitch(toes[i])
        solve(upper,fore,hand,chest,hands[i],poles[i] if poles else (.42*sign,.78,-.84))
        q[hand]=wrists[i] if wrists and wrists[i] else q[fore]@pitch(.19)
    return d,q

def sprint(rest,u):
    rad=2*pi*u
    feet=[];hands=[];toes=[]
    for i,s in enumerate([1,-1]):
        f=(u+.5*i)%1
        if f<.38:
            travel=f/.38
            lift=0
        else:
            f=(f-.38)/.62
            travel=1-smooth(f)
            lift=sin(pi*f)**2*(1.28-.56*f)
        feet.append((s*.176,-.346+travel*.892,.058+.405*lift))
        toes.append(lift*.90)
        swing=cos(rad-.25)*s
        hands.append((s*.306,-.32+.294*swing,1.224-.223*swing))
    return body(rest,hips=(.034*sin(rad),.018,-.16-.051*cos(2*(rad-1.03))),
        yaw_=-.08+.303*cos(rad-.25),lean=.567+.037*cos(2*rad),bank=.09*sin(rad),
        hands=hands,feet=feet,toes=toes,pelvis=-.225*cos(rad),
        poles=((.22,1,-.42),(-.22,1,-.42)))

def descent(rest,u,late=False):
    s=sin(2*pi*u)
    d=1 if late else 0
    return body(rest,hips=(.01,.007,-.095+.018*s),yaw_=-.39+.071*s,lean=.24+.115*d,
        bank=.077-.04*s,look=.143+.092*d,
        hands=((.623,-.399,1.55-.113*d+.068*s),(-.676,.002,1.296+.215*d-.061*s)),
        feet=((.22,-.294,.267+.17*d+.023*s),(-.204,.321,.268-.09*d-.038*s)),toes=(.227,.541))

def move(rest,k,t,n):
    u=t/n
    if k=='RUN':return sprint(rest,u)
    if k=='DASH':
        # One low drive out of the guard, then join the cyclic stride on contact.
        attack=body(rest,hips=(-.036,-.06,-.218),yaw_=-.075,lean=.655,bank=.05,
            hands=((.363,.13,.958),(-.298,-.677,1.271)),feet=GUARD)
        wind=blend(neutral(rest),attack,gate(t,0,4))
        return blend(wind,sprint(rest,(t-n)/20),gate(t,4,10))
    if k in ('RUN_BRAKE','RUN_TURN'):
        pivot=k=='RUN_TURN'
        press=accent(t,0,9,14,n)
        pose=body(rest,hips=(-.058*press,.104*press,-.171-.156*press),
            yaw_=-.33+(1.18 if pivot else -.28)*press,lean=.274-.287*press,
            face=(.87 if pivot else .085)*press,
            feet=((.233,-.358,.058),(-.255,.294,.058)),
            hands=((.649,-.34,1.275),(-.553,-.342,1.035)))
        end=sprint(rest,0) if pivot else neutral(rest)
        return blend(blend(sprint(rest,0),pose,gate(t,0,6)),end,gate(t,14,n))
    if k=='JUMP_SQUAT':
        return posture(rest,'CROUCH',min(1,t/4),1)
    if k.startswith('FALL'):return descent(rest,u,k=='FALL_AERIAL')
    if k.startswith('LANDING'):
        depth=1 if k=='LANDING_HEAVY' else .51
        return posture(rest,'CROUCH',depth*(1-gate(t,2,n)),1)
    second=k.startswith('AIR')
    back=k.endswith('_B')
    start=descent(rest,0) if second else posture(rest,'CROUCH',1,1)
    end=descent(rest,0,second)
    push=gate(u,0,.25)
    stretch=accent(u,.12,.32,.48,.93)
    left=back!=second
    knee=second!=back
    high=(.183,-.443,2.058+.10*stretch)
    low=(-.561,.163,1.274+.17*stretch)
    hands=(high,low) if left else ((.514,-.32,1.277),(-.239,-.377,2.071+.11*stretch))
    pose=body(rest,hips=(.022,.026,-.06),yaw_=-.28 if left else .24,
        lean=-.22 if back else .04,bank=.13 if left else -.122,look=-.31,
        hands=hands,feet=(((.235,-.341,.337+.229*stretch),(-.19,.422,.217+.135*push)) if not knee else
              ((.192,.355,.23+.145*push),(-.205,-.412,.394+.251*stretch))),
        toes=(.8,.32) if knee else (.32,.8),poles=((.8,.73,-.32),(-.8,.73,-.32)))
    return blend(blend(start,pose,push),end,gate(u,.44,1))

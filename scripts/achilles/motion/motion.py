"""Achilles A02. Foot and weapon trajectories in body space, sampled at 60 Hz."""
from arms import *
from math import tau

# Native IDs, duration, repeat. The two takeoffs share a body and retain separate commands.
CLIPS={
 'IDLE':(0xA,96,True),'WALK_SLOW':(11,85,True),'WALK_MEDIUM':(12,95,True),'WALK_FAST':(13,64,True),
 'DASH':(15,29,False),'RUN':(16,20,True),'RUN_BRAKE':(17,30,False),'TURN':(18,12,False),
 'RUN_TURN':(19,28,False),'JUMP_SQUAT':(20,11,False),'JUMP_F':(22,35,False),'JUMP_B':(23,40,False),
 'AIR_JUMP_F':(24,50,False),'AIR_JUMP_B':(25,35,False),'FALL':(26,8,False),'FALL_AERIAL':(27,24,True),
 'LANDING_LIGHT':(31,11,False),'LANDING_HEAVY':(32,11,False),
 'FALL_SPECIAL':(None,24,True),'LANDING_SPECIAL':(None,24,False)}
def smooth(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)

def sequence(t,*points):
    # Hermite between timed targets. Stop on a local extreme, carry velocity through passing poses.
    def tangent(i):
        if i==0 or i==len(points)-1:return 0
        (a,x),(b,y),(c,z)=points[i-1:i+2]
        l,r=(y-x)/(b-a),(z-y)/(c-b)
        return np.divide(2*l*r,l+r,out=np.zeros_like(l),where=l*r>0)
    for i,((a,x),(b,y)) in enumerate(zip(points,points[1:])):
        if t<=b:
            u=max(0,(t-a)/(b-a))
            return x+(y-x)*smooth(u)+(b-a)*u*(1-u)*((1-u)*tangent(i)-u*tangent(i+1))
    return points[-1][1]

# Hip height, forward shift, lateral shift, hip twist, chest lean, chest twist, side bend, gaze.
# Feet specify width, reach, sole clearance, pitch and toe turnout.
# Hands specify shoulder-relative reach, pitch and yaw. Hold the shield by the crossbar.
L=(70,134,0,0,.075)
R=(-70,-129,0,0,-.70)
def stance(body=(307,0,0,-.26,.26,-.46,0,.075),left=L,right=R,
           shield=(4,-68,160,-.13,.56),spear=(-52,-69,56,-.21,.018)):
    return v(*body,*left,*right,*shield,*spear)
HOME=stance()
CHECK=stance((281,26,7,-.31,.37,-.61,-.04,.093),L,R,(-20,-38,192,-.03,.38),(-62,-15,9,-.08,.03))
COIL=stance((278,-31,-6,-.31,.39,-.62,.035,.126),L,R,(-14,-43,150,-.14,.53),(-68,-25,-30,-.25,.015))
SINK=stance((214,-18,2,-.29,.59,-.57,-.058,.19),L,R,(2,-74,155,.08,.46),(-54,-105,20,-.29,-.06))
LIFT=stance((322,9,4,-.25,.21,-.38,-.04,.017),(64,85,0,.25,.14),(-66,-92,0,.48,-.42),
            (-17,-28,165,-.26,.46),(-67,1,-21,-.58,.012))
TUCK=stance((325,7,6,-.35,.44,-.47,-.075,.104),(54,118,143,.48,.17),(-59,-215,62,.97,-.22),
            (-8,-21,158,-.28,.49),(-58,122,-106,-.26,.005))
BACK=stance((307,-4,-2,-.08,-.20,-.29,-.07,.08),(72,95,100,.63,.24),(-53,-93,137,1.09,-.21),
            (0,-39,148,-.27,.59),(-51,16,4,-.8,-.04))
OPEN=stance((322,5,0,-.06,.09,-.40,.028,.16),(62,134,60,.19,.18),(-65,-145,78,.87,-.31),
            (20,-39,156,-.19,.65),(-66,46,-95,.14,-.02))
DROP=stance((322,3,0,-.22,.29,-.53,-.048,.24),(63,93,1,.14,.14),(-64,-163,64,.72,-.25),
            (-12,-106,148,.21,.43),(-65,4,-40,.38,.012))
SPENT=stance((318,-5,-7,-.08,.04,-.16,.074,.315),(82,31,0,.54,.27),(-83,-102,40,.92,-.35),
             (111,-145,49,.42,1.03),(-97,109,-84,-.94,-.02))
IMPACT=stance((187,28,9,-.23,.78,-.65,-.08,.36),L,R,(36,-74,121,.27,.83),(-61,-118,72,-.12,-.015))
BRACE=stance((246,-17,-3,-.36,.018,-.49,-.068,.065),(63,190,0,-.15,.16),(-59,-124,0,.12,-.43),
             (-5,-80,188,.035,.46),(-71,9,-32,-.43,.056))

def walk(slot,t):
    speed,lift,power={'WALK_SLOW':(3.2,19,.38),'WALK_MEDIUM':(12.8,36,.75),'WALK_FAST':(22.4,51,1)}[slot]
    period=CLIPS[slot][1]/2
    phase=t/period
    def step(side):
        u=(phase+(.5 if side<0 else 0))%1
        length=period*speed/1.05
        half=.51*length/2
        if u<.51:
            p=u/.51
            z=half*(1-2*p)
            h=0
            roll=-.14*(1-smooth(p/.19))+.32*smooth((p-.7)/.3)
        else:
            p=(u-.51)/.49
            z=half*(2*smooth(p)-1)-length*.49*p*(1-p)*(1-2*p)
            h=lift*sin(pi*p)**2
            roll=.32-.46*smooth((p-.18)/.7)+.19*sin(pi*p)**2
        return side*49,z,h,roll*power,.13*side
    a=tau*phase
    beat=cos(2*a-.73)
    pump=cos(a-.4)*power
    return stance((332-30*power**2-9*beat,0,14*sin(a),-.105-.24*pump,
                   .18+.16*power+.022*beat,-.39+.22*pump,.055*sin(a),.086+.02*beat),
        step(1),step(-1),(-6,-64-13*pump,158-28*pump,-.15+.04*pump,.56-.08*pump),
        (-61,-60+29*pump,20+83*pump,-.19+.13*power*cos(a-.83),-.01+.054*pump))

# Foot plant and progressive toe release, then heel tucked high and brought through in front.
def stride(t):
    def step(side):
        f=(t+(0 if side>0 else 10))%20
        if f<=3:
            z,h,p=105-75*f/1.05,0,.29*smooth((f-1)/2)
        else:
            z,h,p=sequence(f,(3,v(-109.29,0,.29)),(5,v(-231,44,.89)),(7,v(-263,112,1.19)),
                (10,v(-139,82,1.06)),(13,v(39,57,.66)),(16,v(187,63,.14)),
                (18,v(207,41,-.19)),(19,v(169,15,-.12)),(20,v(105,0,0)))
        return side*43,z,h,p,.064*side
    a=tau*t/20
    push=cos(a-.05)
    beat=cos(2*a-.87)
    return stance((293-23*beat,0,8*sin(a),-.33*push,.804+.063*beat,-.305+.274*push,.086*sin(a),.144+.032*beat),
        step(1),step(-1),(-12,-59-21*push,166-29*push,-.08+.05*push,.48-.10*push),
        (-59,138+14*sin(a),-68+58*push,-.062+.055*cos(a-.69),.014+.033*push))

def targets(slot,t):
    n=CLIPS[slot][1]
    a=tau*t/n
    if slot=='IDLE':
        # Two quick breaths with one asymmetric check of the shield. Keep the tip hunting.
        p=sequence(t,(0,HOME),(22,HOME),(35,HOME*.48+COIL*.52),(43,CHECK),(51,.67*CHECK+.33*HOME),(72,HOME),(96,HOME))
        p[[0,1,4,7,19,20,21,24,25,26]]+=v(-10*sin(2*a),9*sin(2*a),.046*sin(2*a),.017*sin(2*a),
                -7*sin(2*a-.8)+7*sin(-.8),7*sin(2*a),.054*sin(a),12*sin(2*a),14*sin(a),.076*sin(2*a-.65)-.076*sin(-.65))
        return p
    if slot.startswith('WALK'):return walk(slot,t)
    if slot=='RUN':return stride(t)
    if slot=='DASH':
        if t>=10:return stride(t-10)
        drive=stance((245,46,4,-.32,.97,-.59,-.08,.24),(62,63,0,.12,.09),(-59,-201,17,.79,-.21),
                      (-19,-49,189,-.17,.4),(-69,115,-85,-.19,.03))
        return sequence(t,(0,HOME),(2,COIL),(5,drive),(8,stride(18)),(10,stride(0)))
    if slot in ('RUN_BRAKE','RUN_TURN'):
        if slot=='RUN_TURN':return sequence(t,(0,stride(0)),(6,BRACE),(14,COIL),(19,CHECK),(26,stride(18)),(28,stride(0)))
        return sequence(t,(0,stride(0)),(6,BRACE),(11,.66*BRACE+.34*SINK),(20,.53*CHECK+.47*HOME),(30,HOME))
    if slot=='TURN':return sequence(t,(0,HOME),(4,COIL),(8,CHECK),(12,HOME))
    if slot=='JUMP_SQUAT':return sequence(t,(0,HOME),(2,SINK),(4,LIFT),(11,LIFT))
    if 'JUMP' in slot:
        double=slot.startswith('AIR')
        peak=(BACK if slot.endswith('_B') else TUCK).copy()
        if double:
            peak[[10,15,19,24,26]]+=v(30,37,34,24,-.24)
            peak[4]+=.18
        return sequence(t,(0,DROP if double else LIFT),(8,peak),(.46*n,.75*peak+.25*OPEN),(.7*n,OPEN),(.93*n,DROP),(n,DROP))
    if slot.startswith('FALL'):
        p=(SPENT if slot=='FALL_SPECIAL' else DROP).copy()
        k=sin(a)*(.25 if slot=='FALL' else 1)
        p[[4,7,9,14,15,19,21,24,26]]+=v(.04,.025,7,-12,7,-13,.07,11,.11)*k
        return p
    if slot.startswith('LANDING'):
        special=slot=='LANDING_SPECIAL'
        catch=(SPENT if special else DROP).copy()
        catch[0]=303
        catch[8:18]=.68*HOME[8:18]+.32*catch[8:18]
        low=IMPACT if special else SINK if slot.endswith('HEAVY') else .53*SINK+.47*HOME
        follow=low.copy()
        low=low.copy()
        low[18:]=.55*low[18:]+.45*catch[18:]
        follow[0]+=15
        return sequence(t,(0,catch),(.21*n,low),(.37*n,follow),(.76*n,.71*HOME+.29*CHECK),(n,HOME))
    raise KeyError(slot)

soles={h:coords[coords[:,0]==h+3,1:] for _,_,h in LIMBS}
def build(slot,t,parameters=None,*,lead_knee=0):
    p=targets(slot,t) if parameters is None else parameters
    y,z,x,twist,lean,yaw,roll,look=p[:8]
    hip=rx(.04)@ry(twist)
    chest=rx(lean)@ry(yaw)@rz(roll)
    head=rx(look)@ry(-.03)@rz(roll*.19)
    m=np.zeros((26,3,4))
    def put(j,q,r):
        m[j,:,:3]=r
        m[j,:,3]=q
    def child(j,r):
        k=PARENT[j]
        put(j,m[k,:,3]+m[k,:,:3]@(REST[j]-REST[k]),r)
    feet={}
    for s,a,h in LIMBS:
        u,w,high,pitch,toe=p[8:13] if s>0 else p[13:18]
        r=ry(toe)@rx(pitch)
        q=v(u,high-min(soles[h]@r[1])+.32,w)
        delta=q-hip@(REST[h]-REST[1])
        y=min(y,delta[1]+sqrt(314**2-(delta[0]-x)**2-(delta[2]-z)**2))
        feet[h]=q,r,toe
    put(0,v(x,y,z),I)
    for j,r in [(1,hip),(2,chest),(7,head),(8,head)]:child(j,r)
    for s,a,h in LIMBS:
        child(h-1,hip)
        q,r,toe=feet[h]
        base=m[h-1,:,3]
        pole=ry(toe)@rx(-lead_knee)@Z if s>0 and lead_knee else ry(toe)@Z
        mid,u,l=solve(base,q,pole,158,158,True)
        put(h,base,u)
        put(h+1,mid,l)
        put(h+2,q,l)
        put(h+3,q,r)
        child(a-1,chest)
        shoulder=m[a-1,:,3]
        dx,dy,dz,pitch,turn=p[18:23] if s>0 else p[23:]
        grip=shoulder+v(dx,dy,dz)
        pole=v(.85,-1,-.4) if s>0 else v(-.23,-.53,-1)
        mid,u,l=solve(shoulder,grip,pole,116,114,False)
        put(a,shoulder,u)
        put(a+1,mid,l)
        put(a+2,grip,ry(turn)@rx(pitch))
    for j in (13,14,25):child(j,m[PARENT[j],:,:3])
    if slot in ('RUN_TURN','TURN'):
        turn=smooth((t-4)/16 if slot.startswith('RUN') else t/9)
        m=ry(-pi*turn)@m
    return m

if __name__=='__main__':
    for slot,(_,n,loop) in CLIPS.items():
        frames=np.array([build(slot,t) for t in range(n+1)])
        if loop:assert np.allclose(frames[0],frames[-1])
        delta=frames[1:,:,:,:3]@frames[:-1,:,:,:3].transpose(0,1,3,2)
        angle=np.degrees(np.arccos(np.clip((np.trace(delta,axis1=2,axis2=3)-1)/2,-1,1)))
        print(slot,round(angle.max()),np.unravel_index(angle.argmax(),angle.shape),round(frames[:,1,1,3].min()))

"""Red Cyclone key poses. Positive Z faces the opponent. Wrist paths are shoulder relative."""
from math import sin,cos,pi,tau
from mathutils import Matrix,Vector as V
import polish as base
from polish import Actor,curve,rot,X,Y,Z,ease
from refine import Human
from scripts.scorpion.pose import blend

G=dict(hip=(0,371,-9,-.29),chest=(.36,-.44,.02),eyes=(.13,.15),
       l=(97,0,100,0,.18),r=(-104,0,-119,0,-.56),
       a=(17,-17,184,-1.86),b=(10,14,152,-2.05))
LOW=dict(G,hip=(-7,254,-40,-.35),chest=(.64,-.42,.045),eyes=(.16,.14),
         a=(17,-34,184,-1.6),b=(-2,-18,163,-1.74))
AIR=dict(G,hip=(1,378,-10,-.23),chest=(.27,-.34,.02),eyes=(.15,.15),
         l=(106,119,105,.34,.13),r=(-99,62,-148,.62,-.48),
         a=(52,-26,151,-1.75),b=(-48,7,161,-2.15))
REACH=dict(G,hip=(6,329,34,-.03),chest=(.55,.05,0),eyes=(.21,.2),
           a=(9,-69,198,-1.35),b=(29,-67,199,-1.34))
LOCK=dict(G,hip=(2,343,-3,-.17),chest=(.32,.03,0),eyes=(.24,.21),
          a=(-40,-19,180,-1.59),b=(71,-9,190,-1.6))
SIT=dict(LOCK,hip=(0,186,-28,-.08),chest=(.27,-.05,-.03),eyes=(.19,.21),
         l=(193,4,269,-.84,.27),r=(-194,4,263,-.86,-.32),
         a=(-37,-91,168,-1.16),b=(63,-85,173,-1.18))
class Wrestler(Actor):
    def __init__(self,p,rig,soles):
        Human.__init__(self,p,rig)
        self.soles={int(j):[self.rest[int(j)].to_3x3()@V(tuple(v)) for v in pts] for j,pts in soles.items()}
        self.soles={j:[V(p) for p in set(tuple(v) for v in vs)] for j,vs in self.soles.items()}
    def limb(self,j,end,goal,guide,rotation,free=1.):
        start=self.parent(j)@self.point[j]
        axis=(goal-start).normalized()
        if (goal-start).length<58:goal=start+axis*58
        if (guide-axis*guide.dot(axis)).length<.27:guide=V((1 if j in (16,4) else -1,.18,.33))
        super().limb(j,end,goal,guide,rotation,free)
    def perform(self,p,spin=0,roll=0):
        pose=self.pose(p)
        if roll:
            self.world(pose)
            self.place(12,rot(Z,roll)@self.deform[12].to_3x3())
            pose=self.basis()
        if spin:
            self.world(pose)
            self.deform={j:rot(Y,spin).to_4x4()@m for j,m in self.deform.items() if j}
            pose=self.basis()
        return pose

def rise(t,a,b):return ease((t-a)/(b-a))
def reach(t,n):
    coil=dict(G,hip=(-10,339,-32,-.38),a=(63,-12,140,-1.88),b=(-37,12,120,-2.2))
    miss=dict(REACH,chest=(.71,.19,.04),a=(4,-119,142,-1.05),b=(33,-139,145,-.9))
    return curve(t,(0,G),(2,coil),(6,REACH),(9,dict(REACH,hip=(1,317,40,.01))),(14,miss),(n-5,LOW),(n,G))

def snatch(t,n,air):
    # A lift needs both hands. Spread the palms, scoop high and low, then
    # pull the empty grip against his ribs. The real catch exits at 6..9.
    ready=AIR if air else G
    open_=dict(ready,hip=(0,342,-43,-.55),chest=(.19,-.96,-.08),eyes=(-.08,.1),
               a=(134,94,81,-2.54),b=(-146,-34,59,-1.24))
    cast=dict(REACH,hip=(3,313,39,-.18),chest=(.58,-.49,-.09),eyes=(.16,.25),
              a=(10,65,200,-1.86),b=(4,-112,182,-1.04))
    hook=dict(REACH,hip=(1,295,49,.04),chest=(.7,.12,-.03),eyes=(.36,.3),
              a=(-66,7,192,-1.6),b=(86,-73,182,-1.36))
    empty=dict(LOW,hip=(0,278,21,-.21),chest=(.78,-.15,-.04),eyes=(.73,.25),
               a=(-140,-13,135,-2.04),b=(152,-106,104,-1.13))
    check=dict(LOW,hip=(0,357,-21,-.22),chest=(.05,-.24,-.04),eyes=(.39,.22),
               a=(-119,-29,137,-1.95),b=(125,-92,142,-1.34))
    reset=dict(LOW,hip=(0,321,-31,-.24),chest=(.51,-.55,.07),eyes=(.12,.19),
               a=(57,-88,123,-1.2),b=(-42,-106,85,-.98))
    if air:
        for p in (open_,cast,hook,empty,check,reset):
            p.update(l=(113,143,122,.34,.17),r=(-99,93,-132,.57,-.34))
        empty.update(l=(117,192,113,.22,.2),r=(-105,135,-57,.42,-.3))
    return curve(t,(0,ready),(3,open_),(6,cast),(9,hook),(13,empty),
                 (17,check),(22,reset),(n,ready))

def clasp(actor,p,t):
    # The normal guard steers elbows around the ribs and can force one hand
    # back outside the torso. Put both palms on one grip in front of the belt.
    w=rise(t,4,8)*(1-rise(t,18,23))
    pose=actor.pose(p)
    if not w:return pose
    cue=curve(t,(6,dict(lock=(74,396,252,64,.35))),
                (9,dict(lock=(46,364,269,49,.73))),
                (13,dict(lock=(35,334,224,26,1.23))),
                (17,dict(lock=(35,481,160,26,1.23))),
                (20,dict(lock=(64,399,165,50,.91))))['lock']
    width,height,reach,lift,turn=cue
    actor.world(pose)
    for j,side in [(4,1),(10,-1)]:
        start=actor.deform[j+2]@actor.point[j+2]
        target=V((side*width,height+side*lift,reach))
        current=actor.deform[j+2].to_quaternion()
        palm=(rot(Y,-side*turn)@rot(X,-pi/2)).to_quaternion()
        actor.limb(j,j+2,start.lerp(target,w),V((side,-.62,-.28)),current.slerp(palm,w).to_matrix())
    return actor.basis()

def grapple(k,t,n):
    if k=='GRAB':return reach(t,n)
    if k in ('SPD_START','SPD_AIR_WHIFF'):return snatch(t,n,k=='SPD_AIR_WHIFF')
    if k=='GRAB_PULL':return curve(t,(0,REACH),(8,dict(LOCK,hip=(2,305,-16,.01))),(n,LOCK))
    if k=='SPD_HOLD':
        load=dict(LOCK,hip=(1,266,9,-.07),chest=(.51,.03,0),eyes=(.32,.18),
                  a=(-37,54,178,-1.96),b=(67,65,186,-1.92))
        haul=dict(LOCK,hip=(0,420,10,-.05),chest=(-.12,-.02,0),eyes=(-.47,.2),
                  a=(-52,111,167,-2.25),b=(72,103,173,-2.18))
        apex=dict(LOCK,hip=(0,360,0,0),l=(189,198,106,.43,.36),r=(-190,183,156,.38,-.29),
                  chest=(-.12,0,0),eyes=(-.21,.18),a=(-41,22,191,-1.7),b=(70,18,186,-1.72))
        drive=dict(apex,hip=(0,315,-14,0),eyes=(.22,.18),chest=(.12,0,0),
                   a=(-36,-52,195,-1.51),b=(65,-56,191,-1.45))
        return curve(t,(0,dict(REACH,b=(53,24,194,-1.59))),(4,load),(10,haul),(18,apex),
                     (23,dict(apex,eyes=(.12,.21))),(27,drive),(33,SIT),(n,SIT))
    if k=='SPD_RECOVERY':
        brace=dict(SIT,hip=(0,196,-24,-.21),l=(116,15,161,-.37,.11),r=(-123,12,102,-.25,-.22),
                   chest=(.62,-.28,.02),a=(79,-152,71,-.53),b=(-66,-152,22,-.44))
        crush=dict(SIT,hip=(0,188,-28,-.09),chest=(.53,-.12,-.04),eyes=(.44,.11))
        return curve(t,(0,SIT),(2,crush),(6,brace),(11,LOW),(17,dict(G,hip=(0,388,1,-.24))),(n,G))
    if k=='THROW_F':
        # Load the shoulder and release the high toss over the lead boot.
        squat=dict(LOCK,hip=(19,263,-12,-.29),chest=(.54,-.21,-.11),
                   a=(-19,41,176,-1.92),b=(48,77,168,-2.11))
        turn=dict(LOCK,hip=(14,346,3,-.5),chest=(.07,-.57,-.14),eyes=(-.29,-.51),
                  a=(-40,124,104,-2.49),b=(16,191,64,-2.93))
        pop=dict(G,hip=(27,414,48,-.18),chest=(.28,.22,-.11),eyes=(-.4,.18),
                 r=(-110,57,-82,.69,-.29),a=(-27,141,154,-2.35),b=(39,157,139,-2.46))
        return curve(t,(0,LOCK),(5,squat),(11,turn),(16,pop),(20,dict(REACH,hip=(0,358,57,.15),eyes=(-.31,.21),a=(-39,43,181,-1.77),b=(55,65,179,-2.05))),(26,LOW),(n,G))
    if k=='THROW_B':
        dip=dict(LOCK,hip=(-6,268,19,-.05),chest=(.5,.09,.02),
                 a=(-25,65,169,-2.01),b=(56,74,177,-2.04))
        high=dict(LOCK,hip=(1,414,19,.04),chest=(-.42,.04,0),eyes=(-.8,.17),
                  a=(-32,151,121,-2.39),b=(54,169,105,-2.54))
        arc=dict(LOCK,hip=(0,350,6,0),chest=(-1.45,0,.09),eyes=(-1.77,-.22),
                 a=(-24,144,-111,-3.72),b=(56,147,-124,-3.84))
        bridge=dict(LOCK,hip=(0,282,-88,0),chest=(-2.11,.06,.03),eyes=(-2.13,.17),
                    l=(93,0,104,.09,.2),r=(-91,0,45,.13,-.31),
                    a=(-24,-12,-184,-5.11),b=(51,-16,-192,-5.18))
        brace=dict(bridge,hip=(-7,243,-94,.06),chest=(-1.76,.16,.11),eyes=(-1.84,.28),
                   a=(39,-117,-84,-5.64),b=(-15,-124,-94,-5.76))
        rise_up=dict(LOCK,hip=(0,340,-37,-.21),chest=(-.49,.18,.13),eyes=(-.26,.51),
                     a=(63,84,-91,-3.76),b=(-65,73,-84,-3.8))
        return curve(t,(0,LOCK),(5,dip),(10,high),(14,arc),(18,bridge),
                     (21,dict(bridge,hip=(0,276,-86,.04))),(25,brace),(31,rise_up),(36,LOW),(n,G))
    raise KeyError(k)

def locomotion(k,t,n):
    u=t/n*tau
    if k=='IDLE':
        w=sin(u*3);s=sin(u);beckon=sin(pi*min(1,max(0,(t/n-.58)/.21)))**2
        return dict(G,hip=(10*s,371+9*w,13*sin(2*u),-.29+.08*s),
                    chest=(.36-.045*w+.09*beckon,-.44+.12*s,.02+.06*s),
                    eyes=(.13+.052*sin(u*3-.35),.15-.08*s),
                    a=(17+12*s,-17+14*w+29*beckon,184-42*beckon+10*s,-1.86-.61*beckon),
                    b=(10-9*s,14-12*w,152+10*w,-2.05+.18*s))
    if k in ('CROUCH','CROUCH_END'):return curve(t if k=='CROUCH' else n-t,(0,G),(n,LOW))
    if k=='CROUCH_IDLE':return dict(LOW,hip=(-7+4*sin(u),254+6*sin(u),-40,-.35),eyes=(.16+.05*sin(u),.14))
    if k.startswith('WALK') or k in ('DASH','RUN','RUN_BRAKE'):
        walk=k.startswith('WALK');speed={'WALK_SLOW':.42,'WALK_MEDIUM':.65,'WALK_FAST':.91}.get(k,1.)
        phase=2*t/n if walk else (t-n if k=='DASH' else t)/20
        amp=rise(t,0,7) if k=='DASH' else 1-rise(t,1,18) if k=='RUN_BRAKE' else 1
        z=cos(phase*tau);w=sin(phase*tau)
        brake=sin(pi*t/n)**2 if k=='RUN_BRAKE' else 0
        pose=dict(G,hip=(14*w,371+amp*(7-14*cos(phase*tau*2))-43*brake,-9-44*brake,-.29+amp*.23*z),
                  eyes=(.13+amp*.06*w,.15-.1*z*amp),
                  chest=(.36+amp*(.05 if walk else .32)-.54*brake,-.44+amp*(.2 if walk else .37)*-z,.02+amp*.068*w))
        for s,leg,hand in [(1,'l','a'),(-1,'r','b')]:
            v=s*z;lift=max(0,s*w)**1.55;stride=speed*(86 if walk else 146)
            foot=(s*(96 if walk else 77),lift*(49 if walk else 137),s*(67 if walk else 8)+stride*v,
                  lift*(.37 if walk else .95),s*.21)
            dest=(s*17,-21-34*v,163-38*v,-1.82+.25*v) if walk else (s*39,-68-80*v,92-132*v,-1.26+1.03*v)
            for key,end in [(leg,foot),(hand,dest)]:pose[key]=tuple(a+(b-a)*amp for a,b in zip(G[key],end))
        return pose
    return base.block(k,t,n)


def perform(actor,k,t,n):
    if k.startswith(('SPD_','GRAB','THROW')):
        p=grapple(k,t,n)
        if k in ('SPD_START','SPD_AIR_WHIFF'):return clasp(actor,p,t)
        return carry(actor,k,p,t)
    if k.startswith(('SKY_','LARIAT_')) or k.endswith('_SPECIAL'):return specials(actor,k,t,n)
    base.READY=G;base.AIR=AIR;base.LOW=LOW
    if k=='DSMASH':
        # Sweep to the other side by turning through the camera with the hips.
        return actor.perform(mat(k,t,n),-pi*(rise(t,16,24)-rise(t,28,40)))
    if k.startswith(('JAB','FTILT','FSMASH')) or k in ('UTILT','DTILT','USMASH','DASH_ATTACK'):return actor.perform(mat(k,t,n))
    if k=='FAIR':return dropkick(actor,t,n)
    if k.removeprefix('LANDING_') in ('NAIR','FAIR','UAIR','BAIR','DAIR'):return actor.perform(fly(k,t,n))
    if k.startswith(('MENU_','ENTRY_')) or k=='TAUNT':return actor.perform(show(k,t,n))
    return actor.perform(locomotion(k,t,n))

def specials(actor,k,t,n):
    if k.startswith('LARIAT_'):
        air=k.endswith('AIR');end=22 if air else 32;ready=AIR if air else G
        wind=dict(ready,chest=(.49,-.91,.04),a=(13,-9,153,-1.92),b=(73,19,132,-2.13))
        arm=dict(ready,hip=(0,394,0,0),chest=(.09,.02,.02),eyes=(.12,.27),
                 a=(229,3,21,-1.56),b=(-228,-7,7,-1.47))
        if not air:
            u=(t-8)*pi/6
            arm.update(l=(82,19*max(0,sin(u))**2,39*cos(u),.12,.23),
                       r=(-82,19*max(0,-sin(u))**2,-39*cos(u),.13,-.23))
        follow=dict(ready,hip=(1,345,7,.42),chest=(.53,.75,.04),a=(98,-81,139,-1.06),b=(-108,-109,133,-1.2))
        angle=tau*(1 if air else 2)
        p=curve(t,(0,ready),(4,wind),(8,arm),(end,arm),(end+4,follow),(n,ready))
        return actor.perform(p,angle*max(0,min(1,(t-6)/(end-4))))
    if k.startswith('SKY_'):
        dip=dict(LOW,eyes=(-.46,.3),a=(88,-143,26,-.39),b=(-61,-148,24,-.22))
        crown=dict(AIR,hip=(-3,430,4,.1),chest=(-.23,.16,.1),eyes=(-.94,.21),
                   l=(115,202,97,.66,.1),r=(-77,39,-120,.77,-.15),
                   a=(-11,171,89,-2.76),b=(4,197,47,-2.89))
        open_=dict(AIR,chest=(-.18,.53,.14),a=(132,91,92,-2.19),b=(-86,148,103,-2.51))
        start=G if k.endswith('GROUND') else AIR
        if start is AIR:dip.update(l=AIR['l'],r=AIR['r'])
        return actor.perform(curve(t,(0,start),(4,dip),(8,crown),(15,dict(crown,chest=(.04,.37,.04))),
                                    (23,open_),(n,exhaust(0))))
    if k=='FALL_SPECIAL':return actor.perform(exhaust(t/n*tau))
    if k=='LANDING_SPECIAL':
        buckle=dict(LOW,hip=(-20,195,21,-.12),chest=(1.09,-.11,.03),eyes=(.87,.22),
                    a=(25,-174,55,-.58),b=(-46,-189,20,-.28))
        return actor.perform(curve(t,(0,dict(G,a=exhaust(0)['a'],b=exhaust(0)['b'])),(3,buckle),(6,LOW),(n,G)))
def exhaust(u):
    w=sin(u)
    return dict(AIR,hip=(0,368+8*w,-9,.04),chest=(.51+.08*w,-.13,-.08),eyes=(.57+.16*w,.15),
                a=(158,55+31*w,-93,-2.2),b=(-155,44-13*w,-79,-1.99),
                l=(110,24,16,.33,.21),r=(-108,83,-95,.67,-.25))
def mat(k,t,n):
    if k in ('DTILT','DSMASH'):
        sweep=k=='DSMASH';hit=12 if sweep else 10
        crouch=dict(LOW,hip=(26,233,-32,-.25),r=(-101,11,-65,.24,-.14))
        stab=dict(LOW,hip=(29,188 if sweep else 184,33,.36),eyes=(.26,.18),
                  l=(136,0,63,.34,.32),r=(-41,8,360,-.69,.17),chest=(.09,.23,-.11),
                  a=(2,-191,17,-.08),b=(-132,125,-119,-2.38))
        through=dict(stab,a=(3,-203,19,-.08),r=(-24,5,368,-.56,.22),hip=(28,185,47,.41),chest=(.22,.41,-.12))
        keys=[(0,G),(hit-5,crouch),(hit-3,dict(crouch,r=(-67,60,97,.24,-.18))),(hit,stab),(hit+4,through)]
        if sweep:
            tuck=dict(LOW,hip=(0,219,-5,0),chest=(.5,0,.02),eyes=(.21,-.19),
                      l=(112,0,65,.12,.18),r=(-115,0,59,.14,-.18),
                      a=(90,-156,54,-.6),b=(-96,-151,51,-.6))
            rear=dict(stab,hip=(-26,192,38,-.34),chest=(.14,-.29,.08),eyes=(.18,.28),
                      l=(48,8,360,-.68,-.16),r=(-127,0,48,.28,-.31),
                      a=(110,89,-88,-2.32),b=(-7,-193,24,-.17))
            finish=dict(rear,hip=(-31,191,46,-.41),l=(29,7,368,-.56,-.21),
                        chest=(.23,-.38,.13),b=(-8,-204,21,-.12))
            keys.extend([(20,tuck),(24,rear),(28,finish),(34,dict(tuck,hip=(0,256,0,0),eyes=(.17,.67)))])
        return curve(t,*keys,(n-8,LOW),(n,G))
    if k.startswith('FSMASH'):
        height={'FSMASH':-43,'FSMASH_HIGH':72,'FSMASH_LOW':-136}[k]
        draw=dict(G,hip=(-23,313,-60,-.8),chest=(.39,-1.05,-.18),eyes=(.13,.08),
                  a=(9,4,196,-1.91),b=(-41,-82,-41,-.8),l=(113,32,49,.22,.09))
        drive=dict(G,hip=(37,343,77,.39),chest=(.57-height*.0012,.9,.04),eyes=(.14-height*.002,.28),
                   l=(94,0,167,0,.18),r=(-97,0,-80,.5,-.34),
                   a=(84,-65,-38,-.59),b=(36,height,235,-1.58-height*.004))
        recoil=dict(drive,hip=(22,319,79,.39),chest=(.69,.96,.15),b=(26,height-24,207,-1.47))
        return curve(t,(0,G),(7,draw),(10,dict(draw,hip=(-23,303,-69,-.91))),
                     (14,drive),(17,drive),(21,recoil),(n-9,LOW),(n,G))
    if k=='USMASH':
        load=dict(LOW,hip=(36,290,-38,-.49),a=(43,3,136,-1.71),b=(-48,-71,74,-.77))
        shin=dict(G,hip=(59,361,-13,-.21),chest=(-.22,-.24,.19),eyes=(-.57,.09),r=(-33,285,173,-.64,-.05))
        high=dict(shin,hip=(68,403,6,.31),chest=(-.58,.58,.24),eyes=(-.74,.28),
                  a=(39,-101,133,-1.05),b=(-49,-146,-87,-.1),r=(-16,651,177,-2.11,.12))
        arc=dict(high,r=(-71,730,-26,-2.49,.58),chest=(-.52,.69,.42))
        return curve(t,(0,G),(7,load),(10,shin),(12,high),(16,arc),(22,shin),(n-13,LOW),(n,G))
    if k=='DASH_ATTACK':
        arm=dict(G,hip=(9,338,41,.45),chest=(.78,.67,-.17),eyes=(.21,.19),
                 a=(102,-122,-69,-.62),b=(-126,-16,185,-1.55),
                 l=(91,0,144,0,.21),r=(-94,97,-226,.81,-.19))
        return curve(t,(0,locomotion('RUN',0,20)),(4,dict(G,chest=(.63,-.69,.02))),
                     (8,arm),(14,dict(arm,b=(12,-33,211,-1.52))),(22,dict(LOW,chest=(.89,.59,.08))),(n,G))
    return base.strikes(k,t,n)
def fly(k,t,n):
    land=k.startswith('LANDING_');slot=k.removeprefix('LANDING_')
    curl=dict(AIR,hip=(0,361,-34,-.24),chest=(.59,-.38,.07),eyes=(.25,.12),
              l=(104,196,96,.15,.18),r=(-100,187,93,.27,-.2),a=(29,-84,134,-1.12),b=(17,48,112,-2.48))
    if slot=='FAIR':assert land
    if slot=='NAIR':
        # Throw the chest open and check both sides with the forearms.
        # One knee stays tucked beneath him, the trailing boot hangs heavy.
        gather=dict(AIR,hip=(2,336,-7,-.54),chest=(.48,-.81,.12),eyes=(.21,.03),
                    a=(-94,-76,78,-1.51),b=(92,16,143,-2.05))
        hit=dict(AIR,hip=(0,389,-4,-.76),chest=(-.13,-1.39,.01),eyes=(-.06,-.08),
                 l=(82,144,146,.18,.24),r=(-77,62,-98,.43,-.55),
                 a=(-33,48,215,-1.94),b=(-58,-22,-216,-1.45))
        hold=dict(hit,hip=(0,362,-7,-.94),chest=(.16,-1.77,.08),eyes=(.21,-.21),
                  l=(69,95,147,.31,.19),r=(-69,86,-126,.63,-.53),
                  a=(-65,-62,205,-1.17),b=(-78,6,-205,-1.59))
        if not land:
            return curve(t,(0,AIR),(3,gather),(7,hit),(12,dict(hit,chest=(.03,-1.58,.06))),
                         (20,hold),(26,dict(AIR,hip=(0,337,1,-.55),chest=(.42,-.67,.13),
                         a=(39,-99,115,-.91),b=(-78,-119,42,-.69))),(n,AIR))
    if slot=='BAIR':
        hit=dict(AIR,chest=(-.44,-.98,-.14),eyes=(-.15,-1.53),hip=(0,353,0,-.67),
                 a=(32,46,179,-2.3),b=(-77,31,-149,-2.3))
        hold=dict(hit,chest=(-.64,-1.15,-.17),b=(-62,59,-154,-2.1))
        window=7,13
    if slot=='UAIR':
        hit=dict(AIR,hip=(0,434,0,-.07),eyes=(-.69,.22),chest=(-.14,.12,-.04),
                 a=(117,-133,-29,-.26),b=(-117,-138,-55,-.25),r=(-113,81,-67,.35,-.26))
        hold=dict(hit,chest=(.17,.32,.04),eyes=(-.23,.19),l=(100,152,127,.54,.03))
        window=6,12
    if slot=='DAIR':
        hit=dict(AIR,hip=(0,293,0,.37),chest=(.44,.12,.21),eyes=(.61,.22),
                 r=(-83,125,-138,1.23,-.13),l=(85,191,149,.14,.24),
                 a=(88,153,34,-2.91),b=(-64,-26,174,-1.66))
        hold=dict(hit,hip=(0,248,0,.29),chest=(.69,.23,.04),a=(82,97,70,-2.32))
        window=10,21
    if land:
        impact=dict(LOW,hip=(-4,209,-12,-.18),chest=(.71,-.21,.07))
        if slot=='NAIR':
            wide=dict(LOW,hip=(0,308,1,-.72),chest=(.31,-1.18,.09),eyes=(.22,.08),
                      a=(-42,-69,180,-1.36),b=(-83,-85,-164,-1.09))
            impact.update(chest=(.63,-.85,.12),a=(-19,-129,146,-.84),b=(-96,-142,-76,-.4))
            return curve(t,(0,wide),(3,impact),(7,LOW),(n,G))
        if slot=='FAIR':
            slide=dict(LOW,hip=(0,205,-28,.03),chest=(-.25,-.06,.54),eyes=(.01,.24),
                       r=(-108,0,198,-.55,.11),l=(124,0,190,-.48,.16),
                       a=(41,21,157,-1.91),b=(-15,-140,-93,.27))
            return curve(t,(0,dict(slide,hip=(0,273,-11,.03),chest=(-.62,-.05,.79))),
                         (3,slide),(8,dict(LOW,chest=(.45,-.22,.18))),(n,G))
        if slot=='DAIR':impact.update(hip=(0,174,1,.2),r=(-99,0,-141,.91,-.12),a=(43,-174,69,-.6))
        if slot=='BAIR':impact.update(chest=(.26,-1.,-.08),eyes=(.08,-1.1))
        return curve(t,(0,dict(impact,hip=(0,279,-8,-.08))),(3,impact),(max(4,n-4),LOW),(n,G))
    on,off=window
    return curve(t,(0,AIR),(on-3,curl),(on,hit),(off,hold),(min(off+6,n-3),curl),(n,AIR))
def show(k,t,n):
    q=t/n;w=sin(q*tau)
    proud=dict(G,hip=(0,399,0,-.1),chest=(.13,-.19,.02),eyes=(-.06,.13),
               l=(116,0,78,0,.32),r=(-125,0,-78,0,-.38),
               a=(108,-147,44,-.68),b=(-88,-118,54,-.79))
    flex=dict(proud,chest=(-.17,-.05,0),eyes=(-.32,.29),
              a=(52,131,43,-3.38),b=(-48,137,44,-3.38))
    up=dict(flex,hip=(2,408,0,-.04),a=(87,203,12,-3.12),b=(-97,198,35,-3.01))
    gather=dict(G,hip=(0,315,-18,-.13),chest=(.57,-.23,.13),a=(0,-112,96,-1.2),b=(16,-111,88,-1.32))
    if k=='MENU_WAIT':
        return dict(proud,hip=(6*w,399+6*sin(q*tau*2),0,-.1),eyes=(-.04+.08*w,.15+.13*w),
                    chest=(.13-.06*sin(q*tau*2),-.19+.1*w,.02))
    if k=='MENU_LOSE':
        clap=(1-cos(q*tau*2))*.5
        return dict(proud,chest=(.41+.08*w,-.16,-.05),eyes=(.33+.14*w,-.08),
                    a=(-70+117*clap,-33-10*w,153,-1.43),b=(93-117*clap,-30-10*w,169,-1.42))
    if k=='TAUNT':
        draw=dict(proud,b=(-115,7,120,-1.48))
        thump=dict(proud,chest=(-.11,.24,.11),eyes=(-.34,.5),b=(86,-53,87,-1.47))
        offer=dict(G,chest=(.36,-.69,.06),a=(-21,6,223,-1.65),b=(-51,-121,39,-.66))
        dare=dict(offer,a=(-26,45,137,-2.56),eyes=(-.08,.22))
        return curve(t,(0,G),(8,draw),(12,thump),(16,draw),(20,thump),(29,offer),
                     (36,dare),(41,offer),(47,dare),(n,G))
    if k=='ENTRY_START':
        return curve(t,(0,LOW),(12,gather),(26,up),(37,flex),(49,dict(flex,eyes=(-.05,-.41))),
                     (65,dict(flex,eyes=(-.11,.78))),(n,proud))
    if k=='ENTRY_END':return curve(t,(0,proud),(9,dict(proud,chest=(.42,-.21,.12))),(18,LOW),(n,G))
    if k=='MENU_SELECTED':
        return curve(t,(0,proud),(.14*n,gather),(.29*n,flex),(.46*n,dict(flex,chest=(.02,-.13,.12))),
                     (.62*n,dict(flex,eyes=(-.21,.62),chest=(-.12,.19,-.05))),(.81*n,flex),(n,proud))
    if k=='MENU_VICTORY_1':
        return curve(t,(0,G),(.15*n,gather),(.27*n,up),(.43*n,flex),
                     (.55*n,dict(up,chest=(-.22,.16,.1))),(.79*n,dict(up,eyes=(-.13,-.28))),(n,up))
    if k=='MENU_VICTORY_2':
        point=dict(proud,chest=(.33,-.4,0),a=(16,45,205,-1.87),b=(-69,-173,-11,-.47))
        roar=dict(flex,chest=(-.32,.05,.05),a=(214,43,42,-1.96),b=(-215,21,48,-1.85))
        return curve(t,(0,G),(.13*n,point),(.34*n,dict(point,eyes=(.11,.52))),(.51*n,gather),
                     (.64*n,roar),(.75*n,dict(roar,eyes=(-.46,.29))),(.88*n,flex),(n,proud))
    raise KeyError(k)

def carry(actor,k,p,t):
    if k not in ('THROW_F','THROW_B','SPD_HOLD','SPD_RECOVERY'):return actor.perform(p)
    actor.world(actor.pose(p))
    if k.startswith('THROW'):
        # Keep the native point on hand.R. Lay the other body across the
        # shoulder on the toss, roll it all the way over on the bridge.
        theta=(-1.48*rise(t,3,12)+.61*rise(t,12,17)) if k=='THROW_F' else -2.93*rise(t,4,18)
        actor.place(25,rot(X,theta*(1-rise(t,20,32))))
    else:
        recovery=k=='SPD_RECOVERY'
        theta=-2.88*(1 if recovery else rise(t,2,12))
        hand=rot(X,theta)@rot(Y,-.13)@actor.rest[12].to_3x3().inverted()
        if recovery:
            hand=hand.to_quaternion().slerp(actor.deform[12].to_quaternion(),rise(t,0,6)).to_matrix()
        actor.place(12,hand)
        if not recovery:
            spin=rot(Y,tau*rise(t,6,26)).to_4x4()
            actor.deform={j:spin@m for j,m in actor.deform.items() if j and j!=25}
    return actor.basis()

def dropkick(actor,t,n):
    # Build the kick in the wrestler's own plane. Bank the entire skeleton
    # about the pelvis so the hip line and shoulder line travel together.
    tuck=dict(AIR,hip=(0,368,-36,-.13),chest=(.4,-.22,.07),eyes=(.28,.2),
              l=(108,162,138,.06,.16),r=(-104,148,112,.02,-.12),
              a=(60,36,121,-2.4),b=(-42,-6,133,-1.77))
    start=dict(AIR,hip=(0,390,-4,0),chest=(.05,0,0),eyes=(.77,.15),
               l=(26,10,5,.18,.01),r=(-26,10,5,.18,-.01),
               a=(62,-102,123,-1.21),b=(-32,-135,72,-.81))
    sustain=dict(start,hip=(0,380,6,0),chest=(.16,0,0),eyes=(.85,.18),
                 l=(26,8,3,.24,.01),r=(-26,8,3,.24,-.01),
                 a=(44,-63,145,-1.63),b=(-38,-169,25,-.37))
    fold=dict(tuck,hip=(0,344,-18,-.09),chest=(.36,-.21,.12),
              a=(59,-37,144,-1.5),b=(-55,-148,42,-.59))
    p=curve(t,(0,AIR),(3,tuck),(9,start),(20,sustain),(29,fold),(n,AIR))
    turn=rise(t,2,9)*(1-rise(t,21,31))
    # Extend from the hip as the shoulders finish turning. Without this
    # extension both knees stay bent toward the lens behind the boots.
    strike=rise(t,4,9)*(1-rise(t,20,28))
    x,y,z,yaw=p['hip']
    p['hip']=x,y+121*strike,z,yaw
    actor.world(actor.pose(p))
    # Keep the chin clear of the chest while tracking the heels.
    for j in (7,8):
        if strike:
            m=actor.deform[j].to_3x3()
            actor.place(j,rot(X,-.49*strike)@m if j==7 else m)
    pivot=actor.deform[1]@actor.point[1]
    r=rot(Z,turn*pi/2)@rot(X,-turn*pi/2)
    m=Matrix.Translation(pivot+V((0,-121,-36))*strike)@r.to_4x4()@Matrix.Translation(-pivot)
    actor.deform={j:m@v for j,v in actor.deform.items() if j and j!=25}
    return actor.basis()

def flow(actor,poses):
    """Fair the bend plane through a pole crossing without shifting a single
    wrist, sole or strike endpoint. Transport the reference along the changing
    limb axis, then soften the local angular outlier in that frame.
    """
    from math import atan2
    frames=[actor.world(p) for p in poses]
    def relax(axes,normals):
        phase=[0.]
        for a,b,u,v in zip(axes,axes[1:],normals,normals[1:]):
            m=a.rotation_difference(b)@u
            phase.append(phase[-1]+atan2(b.dot(m.cross(v)),m.dot(v)))
        if max(abs(a-b) for a,b in zip(phase,phase[1:]))<1.1:return
        values=phase.copy()
        for _ in range(5):
            values=[values[0]]+[.25*(a+2*b+c) for a,b,c in zip(values,values[1:],values[2:])]+[values[-1]]
        return [x-y for x,y in zip(values,phase)]
    for j,end in [(4,6),(10,12),(16,19),(21,24)]:
        origins=[f[j]@actor.point[j] for f in frames]
        axes=[(f[end]@actor.point[end]-o).normalized() for o,f in zip(origins,frames)]
        normals=[a.cross(f[j+1]@actor.point[j+1]-o).normalized() for o,f,a in zip(origins,frames,axes)]
        correction=relax(axes,normals)
        if correction:
            for f,o,a,angle in zip(frames,origins,axes,correction):
                m=Matrix.Translation(o)@rot(a,angle).to_4x4()@Matrix.Translation(-o)
                for i in range(j,end):f[i]=m@f[i]
        for index,next_joint in [(j,j+1),(j+1,end)]:
            d=(actor.point[next_joint]-actor.point[index]).normalized()
            u=d.orthogonal().normalized()
            axes=[f[index].to_3x3()@d for f in frames]
            normals=[f[index].to_3x3()@u for f in frames]
            correction=relax(axes,normals)
            if correction:
                for f,a,angle in zip(frames,axes,correction):
                    o=f[index]@actor.point[index]
                    m=Matrix.Translation(o)@rot(a,angle).to_4x4()@Matrix.Translation(-o)
                    for i in range(index,next_joint):f[i]=m@f[i]
    for t in range(1,len(poses)-1):
        actor.deform=frames[t]
        poses[t]=actor.basis()

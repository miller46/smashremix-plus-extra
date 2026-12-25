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
          a=(-32,-48,173,-1.59),b=(63,-41,178,-1.6))
SIT=dict(LOCK,hip=(0,186,-28,-.08),chest=(.27,-.05,-.03),eyes=(.19,.21),
         l=(167,5,287,-.82,.18),r=(-158,4,274,-.83,-.31),
         a=(-16,1,155,-1.85),b=(37,2,159,-1.89))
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

def grapple(k,t,n):
    if k in ('GRAB','SPD_START'):return reach(t,n)
    if k=='GRAB_PULL':return curve(t,(0,REACH),(8,dict(LOCK,hip=(2,305,-16,.01))),(n,LOCK))
    if k=='SPD_AIR_WHIFF':return curve(t,(0,AIR),(6,dict(REACH,l=AIR['l'],r=AIR['r'])),(13,dict(AIR,chest=(.7,-.05,.06))),(n,AIR))
    if k=='SPD_HOLD':
        load=dict(LOCK,hip=(2,275,-20,-.1),chest=(.48,.05,0))
        haul=dict(LOCK,hip=(2,416,10,-.05),chest=(-.27,-.05,0),eyes=(-.33,.2),
                  a=(-28,115,147,-2.43),b=(55,115,153,-2.41))
        apex=dict(LOCK,hip=(0,356,0,0),l=(134,153,80,.56,.36),r=(-130,155,103,.58,-.29),
                  chest=(-.12,0,0),eyes=(-.14,.18),a=(-27,59,168,-1.87),b=(50,58,166,-1.85))
        return curve(t,(0,REACH),(4,load),(9,haul),(17,apex),(23,dict(apex,hip=(0,322,0,0))),
                     (31,SIT),(39,dict(SIT,chest=(.39,-.08,.01))),(n,SIT))
    if k=='SPD_RECOVERY':
        brace=dict(SIT,hip=(0,196,-24,-.21),l=(116,15,161,-.37,.11),r=(-123,12,102,-.25,-.22),
                   chest=(.62,-.28,.02),a=(79,-152,71,-.53),b=(-66,-152,22,-.44))
        return curve(t,(0,SIT),(4,brace),(10,LOW),(17,dict(G,hip=(0,388,1,-.24))),(n,G))
    if k=='THROW_F':
        # Load the shoulder and release the high toss over the lead boot.
        squat=dict(LOCK,hip=(31,267,-27,-.54),chest=(.66,-.48,-.2),b=(65,28,139,-1.82))
        turn=dict(LOCK,hip=(15,321,12,-.8),chest=(.2,-1.05,-.19),eyes=(-.29,-.51),
                  a=(24,76,127,-2.55),b=(56,159,24,-2.47))
        pop=dict(G,hip=(27,414,48,-.18),chest=(.28,.22,-.11),eyes=(-.4,.18),
                 r=(-110,57,-82,.69,-.29),a=(-9,100,166,-2.41),b=(24,149,147,-2.45))
        return curve(t,(0,LOCK),(5,squat),(11,turn),(16,pop),(20,dict(REACH,eyes=(-.22,.21))),(26,LOW),(n,G))
    if k=='THROW_B':
        dip=dict(LOCK,hip=(-11,274,20,-.05),chest=(.42,.15,.03))
        high=dict(LOCK,hip=(1,414,19,.04),chest=(-.58,.04,0),eyes=(-.8,.17),
                  a=(-32,133,90,-2.34),b=(43,164,79,-2.54))
        arc=dict(LOCK,hip=(0,350,6,0),chest=(-1.45,0,.09),eyes=(-1.77,-.22),
                 a=(-6,118,-112,-3.72),b=(38,123,-143,-3.84))
        bridge=dict(LOCK,hip=(0,279,-69,0),chest=(-2.11,.06,.03),eyes=(-2.13,.17),
                    l=(93,0,104,.09,.2),r=(-91,0,45,.13,-.31),
                    a=(11,-117,-142,-5.37),b=(51,-141,-148,-5.56))
        return curve(t,(0,LOCK),(5,dip),(10,high),(14,arc),(18,bridge),
                     (21,dict(bridge,hip=(0,276,-66,.04))),(26,arc),(31,high),(36,LOW),(n,G))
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
        if k=='SPD_HOLD':return actor.perform(p,tau*rise(t,5,25),pi*rise(t,2,10))
        return actor.perform(p)
    if k.startswith(('SKY_','LARIAT_')) or k.endswith('_SPECIAL'):return specials(actor,k,t,n)
    base.READY=G;base.AIR=AIR;base.LOW=LOW
    if k.startswith(('JAB','FTILT','FSMASH')) or k in ('UTILT','DTILT','DSMASH','USMASH','DASH_ATTACK'):return actor.perform(mat(k,t,n))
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
                  a=(2,-204,17,-.08),b=(-132,125,-119,-2.38))
        through=dict(stab,a=(3,-218,19,-.08),r=(-24,5,368,-.56,.22),hip=(28,185,47,.41),chest=(.22,.41,-.12))
        keys=[(0,G),(hit-5,crouch),(hit-3,dict(crouch,r=(-67,60,97,.24,-.18))),(hit,stab),(hit+4,through)]
        if sweep:
            pivot=dict(LOW,hip=(-26,196,6,-.06),chest=(.74,-.28,.02),eyes=(.52,-.63),
                       a=(35,-144,57,-.84),r=(-98,0,42,0,-.27))
            rear=dict(pivot,hip=(-43,201,-34,-.32),chest=(.86,-.69,-.12),
                      eyes=(.56,-1.13),l=(48,18,-351,.54,.43),b=(-26,55,153,-2.24))
            keys.extend([(20,pivot),(24,rear),(28,dict(rear,hip=(-38,207,-41,-.45))),(34,pivot)])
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
    if slot=='FAIR':
        hit=dict(AIR,hip=(0,352,0,.08),chest=(-1.51,.18,.17),eyes=(-.61,.13),
                 l=(76,315,369,-1.14,.08),r=(-76,289,362,-1.14,-.08),
                 a=(123,-144,12,-.64),b=(-97,-172,-38,-.12))
        hold=dict(hit,chest=(-1.57,.24,.13),l=(74,268,358,-.98,.07),r=(-74,237,362,-1.02,-.08))
        window=9,21
    if slot=='NAIR':
        hit=dict(AIR,hip=(0,382,0,-.07),chest=(1.46,-.18,-.08),eyes=(.6,.16),
                 l=(122,336,-343,1.09,.25),r=(-111,294,-334,1.16,-.14),
                 a=(175,-83,82,-.71),b=(-173,-63,88,-.93))
        hold=dict(hit,chest=(1.64,-.11,.06),l=(117,363,-344,1.18,.22),r=(-118,346,-329,1.23,-.19))
        window=6,21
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
        if slot=='NAIR':impact.update(chest=(1.32,-.12,.01),a=(61,-166,7,-.52),b=(-49,-189,23,-.46))
        if slot=='FAIR':impact.update(hip=(0,184,-23,.11),chest=(-.27,.2,.08),
                                      r=(-97,0,209,-.52,.14),l=(106,0,193,-.47,.13),b=(-69,-181,-71,.12))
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

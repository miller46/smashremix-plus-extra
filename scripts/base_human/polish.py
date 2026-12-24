"""H04 blocking for the editable human library. Input is the pinned H03 scene.

All targets use native model space (+Y up, +Z forward) before fighter scale.
This is an authoring pass, never run implicitly over a hand-edited scene.
"""
import json
from math import sin, cos, pi, tau, sqrt, exp

import bpy
from mathutils import Vector as V, Matrix

from body import Model
from refine import Human, rot, X, Y, Z, ease, sample
from roots import root_values
from seed import BASE


# Ankle height is clearance above the lowest point on the rolled sole.
# Hands are relative to their shoulder. Pitch is measured from a hanging fist.
READY = dict(hip=(0,420,0,-.19), chest=(.28,-.34,0), eyes=(.075,-.06),
             l=(76,0,59,0,.15), r=(-77,0,-93,0,-.30),
             a=(-18,-18,149,-2.04), b=(23,9,137,-2.31))
AIR = dict(hip=(0,390,-5,-.21), chest=(.28,-.39,-.04), eyes=(.14,-.07),
           l=(77,74,85,.24,.17), r=(-71,27,-125,.51,-.17),
           a=(-9,-34,162,-1.85), b=(14,15,144,-2.22))
LOW = dict(READY, hip=(-6,283,-44,-.28), chest=(.68,-.38,.03), eyes=(.16,-.04),
           a=(-2,3,151,-2.22), b=(15,25,135,-2.31))
WAIT = dict(hip=(0,432,6,-.065), chest=(.15,-.105,0), eyes=(.015,.03),
            l=(69,0,24,0,.14), r=(-68,0,-48,0,-.25),
            a=(37,-217,49,-.46), b=(-40,-216,34,-.38))
HELD = dict(READY, hip=(4,381,-9,-.1), chest=(.25,.08,0), eyes=(.15,0),
            a=(9,-48,158,-1.8), b=(8,-39,174,-1.7))


def slope(a,b):
    return 2*a*b/(a+b) if a*b>0 else 0.


def curve(t,*keys):
    """Monotone Hermite through unequal time beats. No overshoot on contacts."""
    for i,((start,p),(end,q)) in enumerate(zip(keys,keys[1:])):
        if t > end:
            continue
        before,b = keys[max(0,i-1)]
        after,a = keys[min(len(keys)-1,i+2)]
        h = end-start
        u = max(0,(t-start)/h)
        def component(w,x,y,z):
            v = (y-x)/h
            m = slope((x-w)/max(1,start-before),v)
            n = slope(v,(z-y)/max(1,after-end))
            return x+(y-x)*u*u*(3-2*u)+h*u*(1-u)*((1-u)*m-u*n)
        return {k:tuple(map(component,b[k],p[k],q[k],a[k])) for k in p}
    return keys[-1][1]


class Actor(Human):
    def __init__(self,profile,rig):
        super().__init__(profile,rig)
        self.soles = {19:[],24:[]}
        for j,verts,_,_ in Model(json.loads((BASE/'people.json').read_bytes())['Core']).faces:
            if j in self.soles:
                self.soles[j].extend(self.rest[j].to_3x3() @ V(tuple(map(round,p))) for p in verts)

    def limb(self,j,end,goal,guide,rotation,free=1.):
        # A slight bend at maximum reach avoids locked knees and elbow flips.
        h = self.parent(j) @ self.point[j]
        d = goal-h
        limit = (self.point[j+1]-self.point[j]).length+(self.point[end]-self.point[j+1]).length-1.6
        if d.length>limit-28:
            soft = limit-28*exp(-(d.length-limit+28)/28)
            goal = h+d.normalized()*(soft*free+min(limit,d.length)*(1-free))
        self.solve(j,j+1,end,goal,guide,rotation)

    def pose(self,p,legs=None):
        self.deform = {}
        x,y,z,yaw = p['hip']
        pelvis = rot(Y,yaw)
        if legs is None:
            goals = []
            for j,side,key in [(19,1,'l'),(24,-1,'r')]:
                lateral,lift,reach,pitch,turn = p[key]
                r = rot(Y,turn) @ rot(X,pitch)
                sole = .3-min((r@v).y for v in self.soles[j])
                point = V((lateral,lift+sole,reach))
                hip = pelvis @ (self.point[j-3]-self.point[1])
                if lift<.01:
                    limit = (self.point[j-2]-self.point[j-3]).length+(self.point[j]-self.point[j-2]).length-3
                    y = min(y,point.y-hip.y+sqrt(limit**2-(x+hip.x-lateral)**2-(z+hip.z-reach)**2))
                pole = V((side*.42,ease((lift-100)/190),1))
                goals.append((j,point,pole,r,ease(lift/50)))
            self.place(1,pelvis,V((x,y,z)))
            for j,point,pole,r,free in goals:
                self.limb(j-3,j,point,pole,r,free)
        else:
            self.deform[1] = legs[1]
        lean,turn,bank = p['chest']
        nod,look = p['eyes']
        torso = rot(Z,bank)@rot(X,lean)@rot(Y,turn)
        self.place(2,torso)
        self.place(7,rot(Y,look*.5)@rot(X,nod*.65))
        self.place(8,rot(Y,look-.31)@rot(X,nod)@rot(Z,bank*.38))
        for j,s,key in [(4,1,'a'),(10,-1,'b')]:
            dx,dy,dz,angle = p[key]
            shoulder = self.parent(j)@self.point[j]
            goal = shoulder+V((dx,dy,dz))
            # Let the elbow pass behind the ribs as the wrist drops beside the hip.
            down = ease((-dy-34)/90)*ease((157-dz)/125)
            # The same swing path must clear a 1.51 waist. Carry the lowered
            # hand around the outside of the coat, even during a counterturn.
            local = torso.transposed() @ (goal-shoulder)
            side = torso @ (X*s)
            low = ease((40-local.y)/99)
            near = ease((206-local.z)/126)*low
            goal += side*near*max(0,87-s*local.x)
            guide = V((s*.57,-1+.66*down,-.17+.68*ease((dy-10)/110)-.57*down))
            guide += side*(.47+.57*low+.85*near)
            # Let the rear elbow lead behind the body before extending the
            # forearm down. Avoid crossing the direction of the wrist.
            guide -= Z*(1.53*near)
            self.limb(j,j+2,goal,guide,rot(Y,-s*.16)@rot(X,angle))
        pose = self.basis()
        if legs is not None:
            for j in self.joints[15:25]:
                pose[j['name']] = legs['basis'][j['name']]
        return pose

    def untwist(self,poses):
        """Carry the sleeve around the elbow arc without flipping at vertical.

        The shortest rest-to-pose rotation becomes ambiguous as the forearm
        points straight up. Transport its frame along the wrist direction and
        distribute the residual roll over the clip. Keep both ends and the
        world transforms of the hands (including the grab anchor) intact.
        """
        frames = [self.world(pose) for pose in poses]
        for j in (5,11):
            segment = self.point[j+1]-self.point[j]
            axes = [(f[j].to_3x3()@segment).normalized() for f in frames]
            rolls = [frames[0][j].to_3x3()]
            for a,b in zip(axes,axes[1:]):
                rolls.append(a.rotation_difference(b).to_matrix()@rolls[-1])
            residual = frames[-1][j].to_3x3() @ rolls[-1].transposed()
            delta = residual.to_quaternion()
            angle = delta.angle * (1 if delta.axis.dot(axes[-1])>=0 else -1)
            for t in range(1,len(poses)-1):
                self.deform = frames[t]
                q = rot(axes[t],angle*ease(t/(len(poses)-1))) @ rolls[t]
                self.place(j,q)
                fixed = self.basis()
                for k in (j,j+1):
                    name = self.joints[k]['name']
                    poses[t][name] = fixed[name]


def strikes(slot,t,n):
    if slot.startswith('JAB'):
        lead = slot=='JAB_1'
        hit = 4 if lead else 6
        clear = 7 if lead else 10
        load = dict(READY,hip=(-6,409,-10,-.11 if lead else -.32),
                    chest=(.24,-.21 if lead else -.53,0),
                    **({'a':(-8,-29,124,-1.98)} if lead else {'b':(13,-21,122,-2.1)}))
        strike = dict(READY,hip=(11,405,23,-.32 if lead else .13),
                      chest=(.39,-.65 if lead else .61,.03 if lead else -.055),
                      eyes=(.065,.01), a=(-33,-22,222,-1.53) if lead else (-4,8,157,-2.25),
                      b=(11,3,151,-2.18) if lead else (30,-16,221,-1.57))
        retract = dict(READY,hip=(7,404,13,-.18),chest=(.35,-.37 if lead else -.04,.04),
                       a=(4,-12,135,-2.23),b=(5,-12,156,-2.05))
        # Return the lead to guard for the first legal cross.
        return curve(t,(0,READY),(hit-3,load),(hit,strike),
                     (clear,dict(strike,hip=(14,400,29,strike['hip'][3]))),
                     (clear+3,retract),(12 if lead else n-6,dict(READY,hip=(0,420,0,-.19 if lead else -.29))),
                     (n-4 if lead else n-3,dict(READY,hip=(-4,414,-4,-.23),a=(-13,-24,141,-2.12))),(n,READY))
    if slot in ('UTILT','USMASH'):
        big = slot=='USMASH'
        hit = 12 if big else 8
        coil = dict(READY,hip=(-21,308 if big else 350,-24,-.46),chest=(.56,-.67,-.15),
                    eyes=(-.23,.05),a=(10,16,147,-2.15),b=(-42,-114,110,-1.77))
        drive = dict(READY,hip=(8,372,11,.0),chest=(.34,.06,-.09),
                     b=(-7,-21,199,-2.16),eyes=(-.41,0))
        hitpose = dict(READY,hip=(24,426,25,.21),chest=(-.06,.47,.105),
                       eyes=(-.53,-.03),a=(18,-27,148,-2.04),
                       b=(34,173 if big else 132,127 if big else 153,-2.87),
                       r=(-77,0,-83,.38,-.14))
        high = dict(hitpose,b=(36,211 if big else 168,67 if big else 103,-3.05),
                    chest=(-.12,.64,.06),eyes=(-.62,.02))
        drop = dict(READY,hip=(10,390,6,-.03),chest=(.21,.15,.08),eyes=(-.22,.0),
                    b=(-17,54,176,-2.48))
        return curve(t,(0,READY),(hit-4,coil),(hit-2,drive),(hit,hitpose),(hit+4,high),
                     (hit+8,dict(high,b=(16,148,129,-2.75))),(n-11,drop),(n,READY))
    if slot.startswith('FTILT') or slot=='FSMASH':
        power = slot=='FSMASH'
        hit = 14 if power else 10
        height = dict(FTILT_HIGH=477,FTILT=386,FTILT_LOW=261,FSMASH=414)[slot]
        coil = dict(READY,hip=(33,373,3,-.29),chest=(.36,-.55,.11),
                    a=(-9,-6,162,-2.11),b=(5,22,139,-2.32),r=(-80,19,-111,.38,-.18))
        knee = dict(READY,hip=(53,397,18,.09),chest=(.04,-.18,.12),eyes=(.04,.03),
                    a=(6,19,132,-2.31),b=(28,-28,168,-1.82),r=(-52,167,67,.61,-.03))
        extend = dict(READY,hip=(48,398,44,.41),chest=(-.39 if power else -.22,.39,.08),
                      eyes=(.05,.055),r=(-18,height-22,367 if power else 342,-.19,.13),
                      a=(-8,11,164,-2.18),b=(-55,-109,12,-.73))
        follow = dict(extend,hip=(40,393,42,.48),chest=(-.27,.5,.07),
                      r=(-9,height-44,353,.05,.16),b=(-59,-139,-34,-.31))
        reload = dict(knee,r=(-51,133,99,.39,-.16),b=(-21,-90,106,-1.44))
        reset = dict(READY,hip=(23,377,17,-.05),chest=(.41,-.14,.06))
        return curve(t,(0,READY),(hit-7,coil),(hit-4,knee),(hit,extend),(hit+4,follow),
                     (hit+11,reload),(n-6,reset),(n,READY))
    if slot in ('DTILT','DSMASH'):
        # Load over the left boot. A second push off the right boot sends the heel back.
        double = slot=='DSMASH'
        hit = 12 if double else 10
        sink = dict(LOW,hip=(27,282,-37,-.35),r=(-75,12,-94,.35,-.28))
        swing = dict(LOW,hip=(42,253,-2,.07),r=(-71,68,72,.27,-.15),chest=(.33,-.25,.16))
        sweep = dict(LOW,hip=(44,236,28,.41),chest=(-.05,.28,.16),eyes=(.38,.03),
                     a=(6,-24,171,-2.0),b=(-96,-139,16,-.59),r=(-41,37,337,-.32,.17))
        end = dict(sweep,hip=(33,253,36,.49),r=(-27,15,341,-.14,.31),eyes=(.29,.13))
        keys = [(0,READY),(hit-5,sink),(hit-3,swing),(hit,sweep),(hit+4,end)]
        if double:
            plant = dict(LOW,hip=(-19,253,-1,-.05),r=(-78,0,-42,0,-.3),
                         chest=(.53,-.15,.06),eyes=(.21,-.47))
            back = dict(LOW,hip=(-48,271,-28,-.53),l=(42,55,-312,.84,.28),
                        r=plant['r'],chest=(.88,-.85,-.08),eyes=(.27,-1.07),
                        a=(10,-83,149,-1.54),b=(-21,0,179,-1.7))
            keys += [(20,plant),(24,back),(28,dict(back,l=(46,32,-324,.91,.21))),
                     (35,dict(LOW,l=(83,61,-23,.51,.21),r=plant['r']))]
        return curve(t,*keys,(n-8,dict(LOW,hip=(13,302,-9,-.13))),(n,READY))


def drift(t,n,used_jump=False):
    # Keep the same silhouette at the junction of both fall states.
    phase = tau*t/n
    w = sin(phase)
    u = (1-cos(phase))*.5
    spread = 32*u if used_jump else 0
    return dict(AIR,hip=(4*w,390-7*u,-5-5*w,-.21+.09*w),
                chest=(.28+.075*w,-.39-.13*u,-.04+.05*w),eyes=(.14+.095*u,-.07+.07*w),
                l=(77+9*u,74+21*w,85+26*u,.24+.12*w,.17),
                r=(-71-10*u,27+15*u,-125-24*w,.51+.09*w,-.17),
                a=(-9+spread,-34+19*w,162+15*u,-1.85+.26*w),
                b=(14-spread,15+28*u,144-19*w,-2.22-.18*u))


def jump(slot,t,n):
    prep = dict(READY,hip=(3,337,-21,-.19),chest=(.55,-.4,.04),eyes=(.06,-.08),
                a=(9,-86,119,-1.42),b=(-20,-99,105,-1.36))
    if slot=='JUMP_SQUAT':
        return curve(t,(0,READY),(3,prep),(4,prep),(n,READY))
    if slot=='AIR_JUMP_B':
        # Fold around the moving XRotN fulcrum, then open before facing the floor.
        coil = dict(AIR,hip=(0,343,0,-.12),chest=(.69,-.12,0),eyes=(.55,0),
                    l=(82,148,55,.48,.11),r=(-81,157,26,.54,-.14),
                    a=(10,-89,141,-1.43),b=(-11,-108,121,-1.29))
        p = curve(t,(0,AIR),(5,dict(AIR,chest=(.04,-.18,.02),eyes=(-.22,0),
                                    a=(21,88,148,-2.37),b=(1,69,151,-2.35))),
                  (11,coil),(21,dict(coil,chest=(.82,-.16,0),l=(85,176,66,.57,.13))),
                  (27,dict(AIR,hip=(0,363,-12,-.19),a=(60,-10,149,-1.52),b=(-49,0,147,-1.86))),
                  (n,AIR))
    else:
        back = slot=='JUMP_B'
        second = slot=='AIR_JUMP_F'
        drive = dict(AIR,hip=(3,405,-12,-.19),chest=(.08,-.49,.07) if back else (.42,-.08,-.09),
                     eyes=(-.15,-.26 if back else .04),l=(81,107,122,.16,.14),
                     r=(-67,15,-159,.66,-.14),a=(8,9,172,-1.91) if back else (12,-139,54,-.87),
                     b=(-18,-59,144,-1.59) if back else (14,87,135,-2.55))
        apex = dict(AIR,hip=(0,376,-4,-.22),chest=(.16,-.61,.12) if back else (.42,-.19,-.08),
                    eyes=(-.03,-.28 if back else .035),
                    l=(89,111 if back else 159,94,.34,.19),
                    r=(-92,124 if back else 62,-66 if back else -129,.79,-.23),
                    a=(39,-44,176,-1.82) if back else (6,-105,116,-1.14),
                    b=(-44,-59,119,-1.26) if back else (15,54,151,-2.36))
        keys = [(0,AIR),(5,dict(AIR,hip=(6,359,0,-.2),l=(83,132,59,.47,.19),
                                 chest=(.58,-.48,.04)))] if second else [(0,prep)]
        p = curve(t,*keys,(14 if second else 7,drive),(round(n*.55),apex),(n,AIR))
    return p


def aerial(slot,t,n):
    # Air attacks share a takeoff and return, with their own chamber and recoil.
    if slot=='UAIR':
        load = dict(AIR,hip=(6,359,-9,-.32),eyes=(-.26,-.06),chest=(.48,-.53,-.09),
                    b=(-22,-41,149,-1.82),l=(86,143,96,.47,.16))
        up = dict(AIR,hip=(7,419,5,.13),chest=(-.19,.29,.14),eyes=(-.56,0),
                  b=(24,178,123,-2.88),a=(46,-99,117,-1.33),
                  l=(69,44,64,.56,.08),r=(-74,97,-74,.78,-.19))
        high = dict(up,b=(27,209,58,-3.12),chest=(-.24,.46,.13),r=(-84,129,-79,.82,-.15))
        return curve(t,(0,AIR),(2,load),(6,up),(10,high),
                     (14,dict(high,b=(24,161,137,-2.63),eyes=(-.36,.0))),
                     (22,dict(AIR,hip=(5,374,8,-.02),chest=(.39,.18,.03),b=(14,13,175,-1.99))),(n,AIR))
    tuck = dict(AIR,hip=(5,365,0,-.09),chest=(.48,-.28,.04),eyes=(.23,-.03),
                l=(79,105,54,.46,.15),r=(-82,138,-8,.5,-.17),
                a=(14,12,142,-2.18),b=(-8,1,139,-2.19))
    if slot=='NAIR':
        hit,off = 6,12
        strike = dict(AIR,hip=(7,378,8,.28),chest=(.07,.24,.06),eyes=(.04,.03),
                      l=(60,162,-258,.98,.21),r=(-62,193,294,-.21,.0),
                      a=(35,-38,159,-1.75),b=(-58,-98,-74,-.18))
        finish = dict(strike,hip=(0,365,-7,.44),chest=(.26,.41,.04),
                      l=(59,199,-286,.94,.16),r=(-49,128,280,-.13,.12))
    elif slot=='FAIR':
        hit,off = 8,14
        strike = dict(AIR,hip=(31,393,29,.41),chest=(-.27,.36,.07),eyes=(.03,.01),
                      l=(79,99,-77,.71,.2),r=(-31,337,346,-.17,.12),
                      a=(27,1,148,-1.98),b=(-74,-104,21,-.58))
        finish = dict(strike,hip=(17,377,31,.58),chest=(.06,.53,.09),eyes=(.25,.04),
                      l=(78,139,-102,.78,.19),r=(-29,191,334,.26,.19),b=(-71,-141,-54,-.23))
    elif slot=='BAIR':
        hit,off = 7,13
        tuck = dict(tuck,eyes=(.19,-.46),l=(94,133,22,.59,.21))
        strike = dict(AIR,hip=(-19,392,-22,-.51),chest=(.83,-.77,-.13),eyes=(.18,-1.13),
                      l=(39,224,-318,.99,.15),r=(-72,115,75,.42,-.15),
                      a=(21,-129,34,-.64),b=(-32,-12,166,-1.69))
        finish = dict(strike,l=(48,275,-324,1.09,.22),chest=(.92,-.86,-.15),
                      r=(-83,151,64,.55,-.12),eyes=(.21,-1.24))
    else:
        assert slot=='DAIR'
        hit,off = 10,17
        tuck = dict(tuck,eyes=(.52,0),r=(-75,197,64,.32,-.14),a=(31,29,145,-2.2))
        strike = dict(AIR,hip=(0,338,0,.05),chest=(.47,.23,.06),eyes=(.54,.07),
                      l=(95,118,42,.34,.15),r=(-48,-96,43,.18,-.07),
                      a=(69,52,115,-2.16),b=(-71,15,131,-1.97))
        finish = dict(strike,hip=(-8,322,-8,.12),l=(81,145,24,.51,.15),r=(-46,-109,16,.06,-.14),
                      a=(79,89,101,-2.26),b=(-75,35,113,-2.03))
    release = dict(tuck,hip=(2,370,-7,-.09),a=(34,-84,145,-1.48),b=(-14,-63,145,-1.72),
                   r=(-84,66,-56,.6,-.18),l=(72,94,49,.33,.16))
    return curve(t,(0,AIR),(hit-5 if hit>=8 else 2,tuck),(hit,strike),(off,finish),
                 (off+9,release),(n,AIR))


def landing(slot,t,n):
    # Absorb the impact through the legs first, then let the shoulders settle.
    depth,travel,bank,twist = {
        'LIGHT':(51,7,.03,-.31), 'HEAVY':(101,2,.05,-.24),
        'NAIR':(72,5,.06,-.19), 'FAIR':(91,28,.13,.07),
        'BAIR':(92,-28,-.12,-.61), 'UAIR':(66,-9,-.02,-.03),
        'DAIR':(129,11,.08,.18)}[slot[8:]]
    d = depth/100
    land = dict(READY,hip=(0,401,0,-.2),chest=(.31,twist,bank),eyes=(.16,-.06),
                l=(76,33,74,.17,.15),r=(-77,0,-107,.22,-.21),
                a=(18,-37,151,-1.68),b=(14,9,145,-2.21))
    press = dict(READY,hip=(79*bank,420-depth,travel-12,-.17+bank),
                 chest=(.27+.27*d,twist,bank),eyes=(.14+.08*d,twist*.26),
                 a=(12,-59*d,147,-1.74),b=(-10,6-43*d,146,-1.84))
    settle = dict(press,hip=(68*bank,420-depth*.82,travel-10,-.19),
                  chest=(.31+.29*d,twist*.86,bank*.75),eyes=(.17+.12*d,twist*.17),
                  a=(19,-86*d,132,-1.49),b=(-16,-51*d,139,-1.62))
    return curve(t,(0,land),(3,press),(5,settle),(n,READY))



def grappling(slot,t,n):
    reach = dict(READY,hip=(11,383,31,.015),chest=(.41,.29,.05),eyes=(.14,-.04),
                 a=(4,-44,177,-1.77),b=(15,-41,202,-1.51))
    if slot=='GRAB':
        step = dict(READY,hip=(-9,396,-7,-.34),chest=(.39,-.47,-.04),b=(9,-20,114,-1.98))
        miss = dict(READY,hip=(9,377,21,-.03),chest=(.47,.03,.04),
                    a=(14,-81,144,-1.49),b=(29,-83,165,-1.48))
        return curve(t,(0,READY),(2,step),(7,reach),(10,reach),(15,miss),(n,READY))
    if slot=='GRAB_PULL':
        grip = dict(HELD,hip=(0,365,-10,-.11),chest=(.35,.17,-.075),
                    a=(17,-60,162,-1.69),b=(12,-31,164,-1.75))
        return curve(t,(0,reach),(9,grip),(n,HELD))
    if slot=='THROW_F':
        load = dict(HELD,hip=(16,315,-34,-.27),chest=(.55,-.16,-.12),
                    b=(22,-25,183,-1.64),eyes=(.23,0))
        drive = dict(HELD,hip=(48,383,14,.15),chest=(.27,.39,.03),
                     r=(-73,105,-3,.57,-.21),a=(42,-86,78,-.98),
                     b=(14,3,196,-1.63),eyes=(-.03,.02))
        push = dict(HELD,hip=(55,412,37,.41),chest=(.13,.62,.11),
                    r=(-52,176,92,.53,-.14),a=(66,-117,-53,-.35),
                    b=(31,68,204,-1.92),eyes=(-.19,.03))
        follow = dict(push,hip=(38,401,43,.46),chest=(.38,.7,.11),
                      b=(18,88,187,-2.05),r=(-51,147,85,.57,-.1))
        recoil = dict(HELD,hip=(22,376,22,.08),chest=(.44,.18,.03),b=(-5,-53,170,-1.55))
        return curve(t,(0,HELD),(7,load),(12,drive),(16,push),(19,follow),(27,recoil),(n,READY))
    assert slot=='THROW_B'
    load = dict(HELD,hip=(-16,324,19,.24),chest=(.45,.45,-.11),
                a=(1,-48,167,-1.54),b=(11,-15,166,-1.66))
    # Swing the wrist outside the jacket. The grip travels around the shoulder.
    swing = dict(HELD,hip=(23,376,4,-.33),chest=(.24,-.61,-.13),eyes=(-.13,-.86),
                 a=(7,-56,142,-1.48),b=(-122,81,92,-2.23),
                 r=(-97,14,-86,.37,-.68))
    toss = dict(HELD,hip=(45,397,-19,-.8),chest=(.11,-1.43,.14),eyes=(-.19,-1.71),
                a=(68,-101,111,-1.27),b=(-111,59,-145,.84),
                r=(-106,33,-113,.58,-.89))
    trail = dict(toss,chest=(.19,-1.55,.12),b=(-87,7,-174,1.38),eyes=(.02,-1.76))
    recover = dict(READY,hip=(12,363,-9,-.43),chest=(.38,-.89,.07),eyes=(.14,-.65),
                   a=(21,-12,142,-2.11),b=(-105,-142,9,-.48))
    return curve(t,(0,HELD),(6,load),(12,swing),(18,toss),(21,trail),(30,recover),(n,READY))


def movement(slot,t,n):
    u = tau*t/n
    if slot in ('IDLE','MENU_WAIT','CROUCH_IDLE'):
        # Shoulder, hips and guard run slightly out of phase across each breath.
        w = sin(u if slot=='CROUCH_IDLE' else 3*u)
        k = sin(2*u)
        lift = (1-cos(u))*.5
        if slot=='CROUCH_IDLE':
            return dict(LOW,hip=(-6+4*k,283+5*w,-44+3*k,-.28+.04*w),
                        chest=(.68-.04*w,-.38-.06*k,.03),eyes=(.16+.04*k,-.04-.06*w),
                        a=(-2+5*k,3+6*k,151+7*w,-2.22-.07*w),b=(15,25-4*w,135+5*k,-2.31))
        if slot=='MENU_WAIT':
            return dict(WAIT,hip=(10*k,432+4*w,6,-.065+.03*k),chest=(.15-.04*w,-.105+.045*k,.031*k),
                        eyes=(.015+.041*w,.03+.19*k*lift),a=(37,-217+4*w,49+8*k,-.46-.085*w),
                        b=(-40,-216-3*w,34-9*k,-.38+.06*w))
        ready = sin(2*u)**6
        return dict(READY,hip=(10*k,420+7*w-6*ready,7*k,-.19+.047*k),
                    chest=(.28-.05*w,-.34-.079*k,.045*k),eyes=(.075+.052*ready,-.06-.085*k),
                    a=(-18+6*k,-18+12*w+7*k,149+19*ready,-2.04-.125*w),
                    b=(23,9+6*k-9*ready,137-7*w,-2.31+.09*k))
    if slot in ('CROUCH','CROUCH_END'):
        if slot=='CROUCH':
            return curve(t,(0,READY),(6,dict(LOW,hip=(-6,274,-46,-.28),chest=(.62,-.4,.04))),(n,LOW))
        return curve(t,(0,LOW),(5,dict(READY,hip=(5,396,-9,-.25),chest=(.49,-.44,.02),
                                    a=(-4,-45,147,-1.74))),(n,READY))
    if slot in ('TURN','RUN_TURN'):
        run = slot=='RUN_TURN'
        timing = 19 if run else 5
        check = dict(READY,hip=(-17,338 if run else 382,12,.14),
                     chest=(.16 if run else .33,.31,.14),eyes=(.14,.57),
                     a=(57,-51,139,-1.71),b=(13,-12,160,-2.03),
                     r=(-97,12,-82,.29,.13))
        pivot = dict(READY,hip=(21,342 if run else 379,-22,-.43),chest=(.48,-.84,-.09),
                     eyes=(.11,-.57),a=(5,8,155,-2.05),b=(-52,-72,128,-1.39),
                     l=(85,18,73,.23,-.21))
        shift = dict(READY,hip=(3,336 if run else 372,-6,-.05),
                     chest=(.36,-.24,.02),eyes=(.1,-.1))
        return curve(t,(0,READY),(timing-3,check),(timing,shift),(timing+3,pivot),(n,READY))


def stride(slot,t,n):
    # Keep the H03 boot contacts and timing. Drive elbows against the stepping knee.
    walk = slot.startswith('WALK_')
    phase = 2*t/n if walk else (t-n if slot=='DASH' else t)/20
    weight = ease(t/7) if slot=='DASH' else ease(1-t/15) if slot=='RUN_BRAKE' else 1
    speed = {'WALK_SLOW':.29,'WALK_MEDIUM':.61,'WALK_FAST':.84}.get(slot,1)
    w = sin(tau*phase)*weight
    beat = cos(tau*phase-.18)*weight*speed
    push = sin(pi*t/n)**2 if slot=='RUN_BRAKE' else 0
    lean = .28+(.11 if walk else .29)*weight*speed-.4*push+.03*w
    p = dict(READY,chest=(lean,-.34+.22*weight*speed+.38*beat,.072*w+.055*push),
             eyes=(.075+.047*w*speed,-.06+.067*beat))
    for s,key in [(1,'a'),(-1,'b')]:
        drive = s*beat
        if walk:
            hand = (6*s,-12-46*drive,147-42*drive,-1.96+.52*drive)
        else:
            hand = (19*s,-38-94*drive,103-104*drive,-1.55+.99*drive)
        p[key] = tuple(x+(y-x)*weight for x,y in zip(READY[key],hand))
    return p


def dash_attack(t,n):
    brace = dict(READY,hip=(-10,355,0,-.4),chest=(.64,-.53,-.11),eyes=(.07,-.04),
                 a=(-14,-20,156,-2.09),b=(-13,-77,132,-1.42),r=(-70,48,-148,.68,-.19))
    hit = dict(READY,hip=(27,351,39,.23),chest=(.57,.57,.06),eyes=(.12,.02),
               b=(28,-26,188,-1.72),a=(29,-111,23,-.49),r=(-64,32,-182,.71,-.19))
    carry = dict(hit,hip=(35,355,56,.32),chest=(.61,.67,.09),b=(34,-13,204,-1.64),
                 r=(-75,45,-159,.73,-.21))
    brake = dict(READY,hip=(12,321,31,.08),chest=(.72,.21,.09),eyes=(.23,.06),
                 b=(3,-85,163,-1.44),a=(13,-68,98,-1.21))
    return curve(t,(0,READY),(4,brace),(8,hit),(14,carry),(22,brake),
                 (31,dict(READY,hip=(-3,382,-7,-.26),chest=(.38,-.45,-.02))),(n,READY))



def presentation(slot,t,n):
    if slot=='MENU_WAIT':
        return movement(slot,t,n)
    if slot=='MENU_LOSE':
        # A weary exhale with one shoulder hanging lower than the other.
        f = (1-cos(tau*t/n))*.5
        return dict(WAIT,hip=(-11,409-9*f,0,-.14),chest=(.37+.08*f,-.17,-.08),
                    eyes=(.55+.12*f,-.16+.17*sin(tau*t/n)),
                    a=(39,-213,52+15*f,-.33),b=(-49,-203,67+11*f,-.48))
    lift = dict(READY,hip=(18,425,11,-.25),chest=(.1,-.44,-.07),eyes=(-.18,-.14),
                a=(27,192,90,-2.94),b=(-36,-189,71,-.69))
    flex = dict(READY,hip=(9,424,6,-.12),chest=(.04,-.16,-.04),eyes=(-.08,.08),
                a=(44,37,116,-2.62),b=(-55,27,113,-2.49))
    dip = dict(READY,hip=(-11,381,-11,-.29),chest=(.49,-.38,.07),eyes=(.26,.04),
               a=(-16,-61,143,-1.8),b=(15,-49,146,-1.89))
    if slot=='SALUTE':
        return curve(t,(0,READY),(6,dip),(16,lift),
                     (22,dict(lift,a=(29,207,73,-2.98),eyes=(-.26,-.11))),
                     (32,dict(lift,eyes=(.16,-.09),a=(37,176,86,-2.92))),
                     (42,dict(lift,eyes=(-.085,.05))),(52,flex),(n,READY))
    if slot=='TAUNT':
        # Thumb to chest, beckon twice, square back up.
        offer = dict(READY,hip=(-16,409,-9,-.36),chest=(.13,-.59,.05),
                     a=(-18,-21,206,-1.55),b=(-26,-104,96,-1.15))
        pull = dict(offer,a=(-39,5,117,-2.59),eyes=(-.04,.02),chest=(.09,-.46,.07))
        return curve(t,(0,READY),(9,flex),(17,offer),(24,pull),(32,offer),
                     (39,dict(pull,eyes=(.18,-.035))),(47,dict(pull,eyes=(-.05,0))),(n,READY))
    if slot=='MENU_SELECTED':
        return curve(t,(0,WAIT),(11,dip),(23,flex),
                     (32,dict(flex,chest=(.13,-.22,.04),eyes=(.11,.02))),
                     (57,dict(flex,eyes=(-.09,.17),a=(58,17,123,-2.42))),
                     (82,dict(READY,hip=(13,398,7,-.13),chest=(.28,-.2,.03))),
                     (106,dict(READY,eyes=(.13,-.12))),(n,READY))
    if slot=='MENU_VICTORY_1':
        # Shadowbox for the crowd, then pull both fists back in.
        jab = dict(READY,hip=(12,391,23,-.32),chest=(.33,-.54,.06),
                   a=(-43,-15,208,-1.57),b=(6,11,159,-2.23))
        cross = dict(READY,hip=(-17,387,18,.27),chest=(.36,.54,-.11),
                     b=(41,-23,213,-1.52),a=(6,10,155,-2.24))
        return curve(t,(0,READY),(11,dip),(19,jab),(29,READY),(36,cross),
                     (48,dip),(64,flex),(82,dict(flex,eyes=(.11,-.09),chest=(.12,-.21,.07))),
                     (96,dict(flex,eyes=(-.09,.1))),(n,READY))
    if slot=='MENU_VICTORY_2':
        return curve(t,(0,READY),(14,dip),(27,lift),
                     (42,dict(lift,a=(51,149,93,-2.81),eyes=(.03,-.21))),
                     (51,dict(lift,a=(32,214,51,-3.03),eyes=(-.36,-.04))),
                     (76,dict(lift,chest=(.04,-.17,.06),eyes=(-.04,.32))),
                     (94,flex),(n,READY))
    planted = dict(READY,hip=(6,391,-5,-.19),chest=(.34,-.41,.03),
                   a=(1,4,150,-2.14),b=(23,-14,125,-2.23))
    if slot=='ENTRY_START':
        # Lift out of a relaxed stance and check the cuffs before taking guard.
        check = dict(READY,hip=(13,405,0,-.09),chest=(.36,-.12,-.07),eyes=(.47,.11),
                     a=(-59,-53,162,-1.66),b=(56,-63,162,-1.61))
        return curve(t,(0,WAIT),(21,check),(36,dict(check,eyes=(.34,-.16),
                      a=(-56,-61,150,-1.75),b=(54,-43,166,-1.71))),
                     (58,flex),(72,dip),(n,planted))
    if slot=='ENTRY_END':
        return curve(t,(0,planted),(11,dict(READY,hip=(8,415,8,-.21),eyes=(.04,.02))),(n,READY))
    raise KeyError(slot)


def block(slot,t,n):
    if slot.startswith('LANDING_'):
        return landing(slot,t,n)
    if slot.startswith(('JUMP','AIR_JUMP')):
        return jump(slot,t,n)
    if slot.startswith('FALL'):
        return drift(t,n,slot=='FALL_AERIAL')
    if slot in ('FAIR','BAIR','NAIR','DAIR','UAIR'):
        return aerial(slot,t,n)
    if slot.startswith(('THROW','GRAB')):
        return grappling(slot,t,n)
    if slot.startswith(('MENU','ENTRY')) or slot in ('TAUNT','SALUTE'):
        return presentation(slot,t,n)
    if slot=='DASH_ATTACK':
        return dash_attack(t,n)
    return movement(slot,t,n) or strikes(slot,t,n)


def bake(profile,source,dest,load,save,key_clip):
    from scripts.scorpion.pose import blend
    rig = load(source)
    scene = bpy.context.scene
    assert scene['base_human_revision']==3 and len(bpy.data.actions)==55
    actor = Actor(profile,rig)
    run = sample(rig,scene,bpy.data.actions['BASE_RUN'],0)
    run_pose = actor.pose(stride('RUN',0,20),dict(actor.world(run),basis=run))
    for name in sorted(action.name for action in bpy.data.actions):
        old = bpy.data.actions[name]
        slot = name.removeprefix('BASE_')
        n = int(old.frame_range[1])
        marks = {m.name:m.frame for m in old.pose_markers}
        poses = []
        print('Blocking',name,flush=True)
        for t in range(n+1):
            if slot.startswith('WALK_') or slot in ('DASH','RUN','RUN_BRAKE'):
                pose = sample(rig,scene,old,t)
                legs = dict(actor.world(pose),basis=pose)
                pose = actor.pose(stride(slot,t,n),legs)
                if slot in ('DASH','RUN_BRAKE'):
                    u = ease(t/6 if slot=='DASH' else (n-t)/9)
                    pose = blend(actor.pose(READY),pose,u)
            else:
                pose = actor.pose(block(slot,t,n))
                if slot in ('DASH_ATTACK','RUN_TURN'):
                    pose = blend(run_pose,pose,ease(t/(5 if slot=='DASH_ATTACK' else 10)))
                if slot=='RUN_TURN':
                    pose = blend(run_pose,pose,ease((n-t)/7))
                if slot=='AIR_JUMP_B':
                    pivot = V(root_values(slot,n+1)[t][3:6])
                    pose['pelvis'].translation -= actor.inverse[1].to_3x3() @ pivot
            poses.append(pose)
        if slot in ('IDLE','MENU_WAIT','MENU_LOSE','RUN','CROUCH_IDLE','FALL','FALL_AERIAL') or slot.startswith('WALK_'):
            poses[-1] = poses[0]
        if slot in ('MENU_VICTORY_2','SALUTE','THROW_B','NAIR','DSMASH','DASH_ATTACK'):
            actor.untwist(poses)
        bpy.data.actions.remove(old)
        action = key_clip(rig,name,poses)
        for k,v in marks.items():
            action.pose_markers.new(k).frame = v
    scene['base_human_revision'] = 4
    sample(rig,scene,bpy.data.actions['BASE_IDLE'],0)
    save(dest)

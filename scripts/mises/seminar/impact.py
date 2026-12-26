"""The shoulder leads the book. Contact and the return have separate trajectories."""
from math import pi
from acting import pose,curve,I,LOW,AIR,TUCK,BRACE,CITE,SQUAT,RUN,AIRS,STRIKES,ANGLES

def sweep(t,n):
    # Draw the book tight for charge, then lean out from the planted right shoe.
    coil=pose(302,-26,.38,.70,.18,(45,-128,12,.72,-.27),(-33,6,139,-2.01),
              (53,0,-115,.23,.38),(-39,0,30,.03,.09),look=-.35)
    front=pose(225,4,.93,-.67,.33,(-9,-172,161,1.54,-.05),(-64,7,-132,-1.77),
               (63,47,-156,.79,.46),(-33,0,-5,.11,-.14),look=-.19,bank=.13)
    edge=pose(240,8,.86,-.48,.39,(61,-159,151,1.76,.14),(-106,81,-107,-2.40),
              (78,74,-184,.87,.37),(-32,0,-3,.15,-.13),look=-.46,bank=-.04)
    rear=pose(233,8,.95,-.65,.36,(5,-165,164,1.45,-.12),(-71,10,-155,-1.56),
              (66,38,-161,.72,.38),(-33,0,-5,.10,-.23),look=-.23,bank=.09)
    brake=pose(285,0,.69,-.38,.47,(24,-132,121,1.86,-.29),(-124,-3,52,-2.09),
               (72,7,-122,.12,.18),(-53,0,48,0,-.17),look=.12)
    return curve(t,(0,I),(5,coil),(9,front),(12,dict(front,body=(1.,-.75,.16))),
                 (17,edge),(21,rear),(24,dict(rear,body=(.97,-.78,.18))),
                 (29,brake),(33,LOW),(n,I))

def sweep_angle(t):
    # Clockwise rotation. Braking under load places the two broadest profiles
    # at the existing active windows. A complete revolution restores facing.
    keys=[(0,0),(5,.58),(9,.32),(13,-.53),(16,-1.62),(21,-pi+.31),
          (25,-pi-.54),(29,-5.42),(34,-2*pi),(40,-2*pi)]
    return curve(t,*[(f,{'theta':(a,)}) for f,a in keys])['theta'][0]

def grounded(k,t,n,load,hit):
    if k=='JAB_1':
        jab=dict(hit,hip=(0,370,51,.33),body=(.55,.68,-.06),a=(42,-94,51,-.42,-.71))
        snap=dict(jab,body=(.48,.54,-.03),eyes=(.03,.09),b=(-16,-72,189,-1.36))
        return curve(t,(0,I),(1,pose(399,-18,.11,.11,.04)),(3,jab),(5,snap),
                     (7,dict(snap,b=(-21,-58,116,-1.28))),(10,dict(I,body=(.09,.14,.04))),(n,I))
    if k=='JAB_2' or k.startswith('FTILT'):
        jab=k=='JAB_2'
        d=0 if jab else ANGLES[k[5:]]
        start=dict(load,body=(.13,.45,.07),a=(66,-106,44,-.11,-.63))
        drive=dict(hit,hip=(0,353+21*d,57,-.29),body=(.5-.21*d,-.68,.11),
                   r=(-66,0,119,0,-.13),l=(58,0,-96,.28,.22))
        close=dict(drive,body=(.54-.20*d,-.84,.15),eyes=(.22-.19*d,-.05),
                   a=(-64,-103+75*d,181,.84 if jab else .57,-.83),b=(-77,-26,-63,-1.76))
        reset=dict(I,body=(.26,-.15,.06),a=(-17,-136,137,.35,-.63),b=(-54,4,103,-2.45))
        return curve(t,(0,I),(2,start),(5,drive),(8,close),
                     (11,dict(close,hip=(0,379,35,-.28),a=(-51,-148+41*d,102,.59,-.64))),
                     (n-4,reset),(n,I))
    if k=='DASH_ATTACK':
        shoulder=dict(hit,hip=(0,312,60,.25),body=(1.02,.72,-.11),eyes=(.27,-.4))
        skid=dict(shoulder,hip=(0,273,47,.31),body=(.86,.53,-.16),
                  b=(-10,-152,73,-.87),l=(61,36,-191,.81,.26),r=(-56,0,135,-.1,-.23))
        stop=dict(BRACE,hip=(0,329,-28,.16),body=(-.17,.19,-.07),a=(2,-78,128,.29,-.94))
        return curve(t,(0,RUN),(3,dict(SQUAT,body=(.57,-.17,.07))),(6,shoulder),
                     (9,dict(shoulder,eyes=(.19,.07))),(15,skid),(22,stop),(28,BRACE),
                     (34,dict(I,body=(.23,.32,.03))),(n,I))
    if k=='UTILT':
        crouch=dict(LOW,hip=(0,311,8,.19),b=(-44,-105,118,-1.46))
        extend=dict(hit,hip=(0,434,24,.15),body=(-.23,.27,-.17),
                    l=(65,0,-96,.36,.21),r=(-68,0,76,.28,-.13))
        arc=dict(extend,body=(-.43,.4,-.08),b=(-21,207,-5,-3.22),a=(61,-132,68,-.44,-.71))
        return curve(t,(0,I),(3,crouch),(6,extend),(10,arc),(14,dict(hit,b=(-51,141,-26,-2.97))),
                     (19,dict(I,hip=(0,373,-9,.12),b=(-56,41,86,-2.81))),(n,I))
    if k=='DTILT':
        kick=dict(hit,hip=(0,249,32,.17),body=(.37,.22,-.09),l=(61,0,-78,.14,.29))
        rake=dict(kick,r=(-69,0,275,-.11,-.08),body=(.65,.42,.09),a=(-32,-46,146,.57,-.42))
        return curve(t,(0,LOW),(3,dict(LOW,r=(-76,44,41,.32,-.18))),(6,kick),(10,rake),
                     (14,dict(rake,r=(-51,24,126,.13,-.21),hip=(0,292,33,.21))),(17,LOW),(n,I))
    if k.startswith('FSMASH'):
        d=ANGLES[k[6:]]
        coil=dict(load,body=(-.29,.68,-.16),hip=(0,342,-54,.39),
                  r=(-61,69,83,.14,-.05),eyes=(.01,-.42))
        step=dict(coil,r=(-52,2,159,-.19,-.13),body=(-.11,.38,-.11),hip=(0,349,4,.13))
        drive=dict(hit,hip=(0,342+17*d,71,-.46),l=(68,0,-96,.29,.17),r=(-54,0,165,0,-.18))
        crush=dict(drive,body=(.64-.22*d,-1.02,.26),a=(-67,-115+91*d,188,1.5-.52*d,-.23),
                   b=(-84,-25,-151,-2.27),eyes=(.27-.17*d,-.03))
        wrap=dict(crush,hip=(0,314,39,-.39),body=(.84,-.82,.21),a=(-118,-161,65,1.98,-.69),
                  b=(-101,-75,-68,-1.85))
        recoil=dict(I,hip=(0,374,-21,.03),body=(.16,-.17,-.06),a=(29,-157,135,.31,-.56),
                    r=(-52,19,113,.11,-.08),b=(-52,-12,112,-2.05))
        return curve(t,(0,I),(4,dict(load,hip=(0,375,-18,.27))),(7,coil),(9,step),(11,drive),
                     (13,crush),(17,dict(crush,a=(-109,-137+78*d,143,1.7-.37*d,-.35))),
                     (21,wrap),(29,recoil),(33,dict(I,eyes=(-.06,-.21))),(n,I))
    if k=='USMASH':
        gather=dict(LOW,hip=(0,239,4,.02),a=(-22,-158,101,.98,-.28),
                    b=(35,-93,91,-1.24),body=(.81,-.09,-.15))
        peak=dict(hit,hip=(0,449,19,-.27),body=(-.29,-.47,.12),
                  l=(65,0,-96,.56,.23),r=(-65,0,76,.51,-.17))
        arc=dict(peak,a=(18,197,-21,1.87,-.31),body=(-.49,-.57,.17),b=(-104,43,72,-2.62))
        fall=dict(CITE,body=(.05,-.28,-.05),a=(76,82,136,.76,-.71),
                  eyes=(-.33,-.12),b=(-79,35,121,-2.53))
        return curve(t,(0,I),(6,gather),(8,dict(gather,eyes=(-.46,-.07))),(10,peak),(13,arc),
                     (16,dict(arc,hip=(0,405,1,-.21))),(22,fall),(27,dict(LOW,hip=(0,337,-27,.11))),(n,I))
    raise KeyError(k)
def aerial(k,t,n,load,hit):
    if k=='FAIR':
        coil=dict(load,body=(-.4,.07,-.26),a=(63,157,18,-.48,-.51),b=(-25,-53,181,-1.41))
        apex=dict(hit,a=(16,60,197,.76,-.35),body=(.28,-.37,.21),eyes=(.18,-.1))
        slash=dict(hit,hip=(0,359,59,-.4),body=(.74,-.86,.26),b=(-99,2,-157,-2.01))
        down=dict(hit,a=(-81,-145,132,2.21,-.12),body=(1.02,-.85,.07),eyes=(.68,-.04),
                  r=(-54,103,165,-.28,-.16),l=(68,189,-201,.97,.18))
        wrap=dict(TUCK,a=(-69,-167,24,1.88,-.21),body=(.77,-.46,.09),eyes=(.52,-.23))
        return curve(t,(0,AIR),(5,coil),(8,apex),(10,slash),(14,dict(slash,a=(-41,-118,172,1.85,-.36))),
                      (21,down),(25,wrap),(31,dict(TUCK,b=(-73,0,124,-2.1))),(n,AIR))
    if k=='BAIR':
        aim=dict(load,body=(.57,.91,.12),eyes=(.19,-1.64),l=(64,218,65,.89,.23))
        extend=dict(hit,hip=(0,387,-32,.31),body=(1.09,.58,-.16),l=(62,325,-364,.57,-.06))
        hook=dict(extend,l=(69,237,-339,.86,.24),r=(-74,154,121,.61,-.18),
                  body=(.72,.68,-.25),a=(-37,-64,114,.07,-.98))
        return curve(t,(0,AIR),(4,aim),(7,extend),(10,dict(extend,eyes=(.33,-1.51))),
                     (17,hook),(22,dict(TUCK,body=(.68,.53,-.2),l=(47,197,-135,1.,.2),eyes=(.32,-.87))),
                     (28,dict(AIR,body=(.11,-.1,.12))),(n,AIR))
    if k=='UAIR':
        wind=dict(TUCK,b=(-61,-31,56,-1.64),eyes=(-.35,.04))
        shoot=dict(hit,hip=(0,431,6,.14),l=(65,45,-132,.65,.22),b=(-3,209,71,-2.97))
        carry=dict(shoot,b=(0,212,-32,-3.31),body=(-.51,.29,.11),eyes=(-.94,-.18),
                   a=(78,-141,17,-.42,-.84),r=(-71,173,132,-.08,-.18))
        return curve(t,(0,AIR),(3,wind),(6,shoot),(10,carry),
                     (17,dict(hit,b=(-37,185,94,-2.69),body=(.09,.04,-.11))),
                     (21,dict(AIR,b=(-16,63,186,-2.14),eyes=(-.22,-.19))),
                     (26,TUCK),(n,AIR))
    if k=='DAIR':
        gather=dict(load,hip=(0,354,14,.14),r=(-44,239,106,.19,-.08),a=(16,24,137,.71,-.68))
        stamp=dict(hit,body=(.17,.23,-.12),eyes=(.82,-.34),b=(-124,41,-52,-2.77),
                   l=(63,16,-38,.26,.18),r=(-49,4,54,.32,-.15))
        trail=dict(stamp,body=(.51,-.17,.11),a=(43,19,181,.39,-.54),b=(-74,-89,-138,-1.24),
                   r=(-53,69,81,-.12,-.13),l=(57,0,-87,.36,.09))
        return curve(t,(0,AIR),(5,gather),(7,dict(gather,body=(.73,.19,.12))),
                     (10,stamp),(14,dict(stamp,a=(21,118,100,-.05,-.36),eyes=(.49,-.08))),
                     (23,trail),(31,dict(trail,l=(63,49,-115,.54,.26),a=(36,-66,134,.18,-.63))),
                     (36,TUCK),(n,AIR))
    if k=='NAIR':
        point=dict(hit,hip=(0,411,9,-.13),body=(.03,-.36,.14),eyes=(.03,-.04),
                   l=(63,298,-287,.91,.22),r=(-54,298,286,-.32,-.09))
        open_legs=dict(point,body=(.26,.21,-.24),a=(76,82,131,.12,-.53),b=(-53,-36,-163,-1.21),
                       l=(47,201,-236,.92,.14),r=(-71,346,241,-.24,-.28))
        sweep_back=dict(point,body=(.56,.4,.17),a=(23,-61,166,.37,-.81),b=(-92,104,-85,-2.27),
                        l=(49,325,-273,.79,.24),r=(-53,178,189,-.27,-.21))
        return curve(t,(0,AIR),(2,TUCK),(5,point),(12,open_legs),(20,sweep_back),
                     (25,dict(sweep_back,l=(63,201,-204,.79,.21),body=(.62,.08,.16))),
                     (31,TUCK),(n,AIR))
    raise KeyError(k)

def touchdown(k,t,n,hit):
    # Lead with the contact limb on the ground too. Absorb on the front
    # foot, then let the book and head settle after the hips rise.
    pose0=dict(hit,hip=(0,386,0,.08),l=I['l'],r=I['r'])
    if k=='DAIR':
        pose0.update(l=(51,0,-46,.05,.19),r=(-49,0,41,.03,-.13))
    bent=dict(LOW,hip=(0,275,11,.05),eyes=(.42,-.08))
    if k=='FAIR':
        pose0.update(body=(.68,-.68,.17),a=(-53,-136,124,1.92,-.24))
        bent.update(hip=(0,292,33,-.22),body=(.76,-.57,.15),a=(-49,-161,116,1.66,-.35),
                    b=(-86,-23,-74,-1.74))
    if k=='UAIR':
        bent.update(hip=(0,338,-18,.08),body=(.25,.12,.12),b=(-59,61,141,-2.39),eyes=(-.44,-.23))
    if k=='BAIR':
        bent.update(hip=(0,281,-32,.21),body=(.67,.62,-.11),eyes=(.39,-1.24))
    if k=='NAIR':
        bent.update(hip=(0,301,6,.11),b=(-93,-42,-94,-1.26),a=(32,-58,145,.37,-.73))
    return curve(t,(0,pose0),(4,bent),(n-4,dict(I,hip=(0,392,4,.12),eyes=(.26,-.22))),(n,I))

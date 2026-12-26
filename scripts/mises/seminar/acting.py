"""Stage directions in native coordinates. Feet are floor targets, wrists relative to shoulders."""
from math import sin,cos,pi,tau

def pose(y=412,z=0,lean=.16,twist=.30,nod=.06,a=(6,-125,138,-.19,-.70),b=(-19,43,145,-2.76),l=(65,0,-96,.02,.23),r=(-68,0,76,0,-.13),look=-.25,bank=0,x=0):
    return dict(hip=(x,y,z,twist*.52),body=(lean,twist,bank),eyes=(nod,look),a=a,b=b,l=l,r=r)

def curve(t,*keys):
    for i,((u,a),(v,b)) in enumerate(zip(keys,keys[1:])):
        if t>v:continue
        s=max(0,(t-u)/(v-u)); d=s*s*(3-2*s)
        def interp(earlier,p,q,later):
            def m(x,y):return 2*x*y/(x+y) if x*y>0 else 0
            slope=(q-p)/(v-u)
            h=m((p-earlier)/max(1,u-k),slope)
            j=m(slope,(later-q)/max(1,z-v))
            return p+(q-p)*d+(v-u)*s*(1-s)*((1-s)*h-s*j)
        k,c=keys[max(0,i-1)];z,f=keys[min(i+2,len(keys)-1)]
        return {key:tuple(map(interp,c[key],a[key],b[key],f[key])) for key in a}
    return keys[-1][1]

I=pose()
LOW=pose(265,-35,.68,.31,.19,(-7,-81,167,.34,-.68),(-14,-52,163,-2.05))
AIR=pose(409,-4,.23,.19,.22,(16,-33,154,.29,-.93),(-80,49,131,-1.9),(67,33,-107,.59,.24),(-69,115,83,.12,-.3))
WAIT=pose(434,0,.085,-.12,-.05,(27,-160,64,-.18,-.22),(-39,-25,131,-2.63),(59,0,-41,0,.24),(-53,0,9,0,-.25),-.03)
POINT=pose(385,27,.38,.68,.12,(13,-114,90,-.27,-.4),(-9,-12,226,-1.52),look=.02)
SLOTS={'IDLE':(112,True),'MENU_WAIT':(72,True),'MENU_SELECTED':(51,False),
       'CROUCH':(8,False),'CROUCH_IDLE':(54,True),'CROUCH_END':(10,False)}
def frame(k,t,n):
    u=t*tau/n
    if k=='IDLE':
        read=pose(421,-9,.14,-.21,.50,(-45,-27,144,.27,-.37),(4,-40,156,-1.82),look=-.06)
        warning=pose(403,8,.27,.43,.21,(2,-100,129,-.14,-.61),(-24,76,184,-2.95),look=-.03)
        inhale=pose(420,-2,.12,.26,-.04,(-4,-86,131,-.17,-.68),(-17,52,153,-2.82))
        trace=dict(read,eyes=(.59,.14),b=(22,-65,157,-1.47),a=(-26,-53,137,.4,-.37))
        return curve(t,(0,I),(22,inhale),(45,I),(60,read),(70,trace),(76,dict(read,eyes=(.02,-.18))),
                     (82,warning),(88,dict(warning,b=(-16,55,196,-2.62))),(96,warning),(n,I))
    if k=='MENU_WAIT':
        return curve(t,(0,WAIT),(33,dict(WAIT,eyes=(.12,.12),b=(-27,-10,120,-2.91),a=(34,-149,68,-.1,-.24))),(n,WAIT))
    if k=='MENU_SELECTED':
        return curve(t,(0,WAIT),(13,pose(373,-19,.32,-.42,.3,b=(-36,-34,129,-2.17))),
                     (22,pose(424,6,.11,.22,-.26,(46,111,147,.23,-.4),(-130,93,67,-2.7))),
                     (32,pose(413,0,.09,.17,-.18,(35,97,147,.15,-.3),(-131,81,86,-2.9))),
                     (44,pose(405,6,.17,.1,.10,(-4,-42,122,-.07,-.21),(-92,60,118,-3.06),look=-.04)),(n,WAIT))
    if k=='CROUCH':return curve(t,(0,I),(n,LOW))
    if k=='CROUCH_END':return curve(t,(0,LOW),(n,I))
    if k=='CROUCH_IDLE':return curve(t,(0,LOW),(26,dict(LOW,hip=(0,277,-29,.15),eyes=(.09,-.14),a=(-17,-68,157,.27,-.73),b=(-10,-45,177,-2.12))),(n,LOW))
    return everyday(k,t,n)

def add(loops,**lengths):
    for k,n in lengths.items():SLOTS[k]=(n,k in loops.split())
add('WALK_SLOW WALK_MEDIUM WALK_FAST RUN FALL FALL_AERIAL FALL_SPECIAL',WALK_SLOW=64,WALK_MEDIUM=44,WALK_FAST=30,
    DASH=29,RUN=20,RUN_BRAKE=30,TURN=12,RUN_TURN=28,JUMP_SQUAT=11,JUMP_F=35,JUMP_B=40,AIR_JUMP_F=50,AIR_JUMP_B=35,
    FALL=32,FALL_AERIAL=32,LANDING_LIGHT=11,LANDING_HEAVY=11,FALL_SPECIAL=32,LANDING_SPECIAL=18,
    NSP_GROUND=46,NSP_AIR=46,USP_GROUND=38,USP_AIR=38,DSP_GROUND=43,DSP_AIR=43)

def pace(u,speed=1):
    sprint=speed==2
    def foot(side):
        v=(u+(pi if side<0 else 0))%tau
        # Loaded shoe travels at a nearly constant speed. The rear heel
        # recovers quickly, then the toe opens just before contact.
        stride=154 if sprint else 48+speed*49
        if v<pi:
            d=stride*(1-2*v/pi)
            swing=0
        else:
            f=v/pi-1
            d=stride*(2*f*f*(3-2*f)-1)
            swing=sin(pi*f)
        lift=(122 if sprint else 22+18*speed)*swing**1.5*(1-.23*cos(v))
        return (side*(51 if sprint else 52),lift,d-28,(.41-.6*cos(v))*swing,side*.13)
    beat=cos(2*u);wag=cos(u-.49)
    return pose((374 if sprint else 416)-(21 if sprint else 9)*beat,-5,.63+.05*beat if sprint else .105+.05*speed,
        -.12+.32*wag,.08+.035*beat,(21,-86+17*wag+9*sin(2*u-.35),131-19*wag,-.08+.15*wag,-.72),
        (-34,-50+91*wag,69+107*wag,-1.6-.96*wag) if sprint else (-32,-29+27*wag,132+21*wag,-2.84-.18*wag),
        foot(1),foot(-1),-.18,.06*wag,x=8*sin(u))
RUN=pace(0,2)
SQUAT=pose(332,-18,.61,.23,.24,(18,-85,144,.22,-.44),(-64,-121,-89,-.86))
BRACE=pose(342,-39,-.29,.49,-.12,(51,-32,167,-.17,-.8),(-31,19,174,-1.79),(55,0,-85,0,.24),(-56,0,142,-.22,-.27))
CANOPY=pose(403,0,-.13,-.36,.06,(37,163,97,1.52,-.91),(-104,-9,111,-2.39),(71,82,-92,.74,.32),(-70,34,72,.4,-.24))
TUCK=pose(387,6,.53,.43,.33,(16,-74,151,.28,-.61),(-28,-34,154,-1.91),(64,138,-64,.63,.3),(-67,188,103,.43,-.17))
CITE=pose(388,16,.28,-.58,.11,(-31,62,187,.52,-.9),(-68,-72,64,-2.69))
LIFT=pose(412,-18,-.24,-.61,-.27,(18,151,120,-.21,-.63),(-98,31,148,-2.75))
CRASH=pose(266,48,.98,-.41,.67,(-12,-201,90,2.28,-.24),(-72,-110,148,-1.42),(51,0,-163,.28,.11),(-61,0,106,0,-.18))
def fall_pose(k,t):
    # Each eight-tick quarter changes the silhouette, with a rolling hip and
    # a delayed knee. Repeat neighboring knots across the loop for smooth slopes.
    special=k=='FALL_SPECIAL'
    if special:
        start=CANOPY
        high=pose(418,14,-.34,-.62,-.50,(15,201,-23,1.09,-.45),(-91,63,157,-2.71),
                  (67,42,-144,.92,.32),(-79,183,135,-.19,-.28),look=.22,bank=.23,x=15)
        mid=pose(397,1,.04,-.19,.34,(38,193,56,1.49,-.67),(-136,-62,74,-1.51),
                 (72,80,-22,.65,.34),(-61,104,168,-.35,-.17),look=.15,bank=-.02)
        low=pose(385,-20,.29,.14,.62,(51,144,144,1.91,-.57),(-82,-59,-154,-.75),
                 (65,134,-118,.87,.18),(-66,10,21,.35,-.28),look=-.25,bank=-.25,x=-18)
    else:
        start=AIR
        high=pose(423,12,.42,.46,.65,(37,-94,121,-.21,-.81),(-93,74,-161,-2.36),
                  (59,143,-174,.94,.26),(-69,30,99,-.28,-.17),look=-.15,bank=-.15)
        mid=pose(408,-5,.32,.13,.53,(10,-51,157,.17,-.67),(-134,137,-32,-2.93),
                 (66,174,-66,.59,.37),(-65,49,174,-.22,-.21),look=.13,bank=.11)
        low=pose(396,-23,.03,.26,.23,(27,7,177,.65,-.92),(-112,57,32,-2.16),
                 (69,70,-89,.31,.26),(-68,204,142,-.08,-.25),look=-.12,bank=.19)
        if k=='FALL_AERIAL':
            high=dict(high,body=(.59,.57,-.15),b=(-77,122,-135,-2.67),
                      r=(-52,177,161,-.27,-.21),l=(74,37,-120,.71,.18))
            mid=dict(mid,l=(59,59,17,.31,.29),r=(-72,116,54,.71,-.27))
            low=dict(low,a=(74,11,133,.84,-.84),l=(64,213,-150,1.04,.23),r=(-68,38,64,-.15,-.22))
    return curve(t,(-8,low),(0,start),(8,high),(16,mid),(24,low),(32,start),(40,high))

def everyday(k,t,n):
    u=t*tau/n
    if k.startswith('WALK'):return pace(u,{'WALK_FAST':1,'WALK_MEDIUM':.66,'WALK_SLOW':.18}[k])
    if k=='RUN':return pace(u,2)
    if k=='DASH':
        if t<=9:return curve(t,(0,I),(4,SQUAT),(9,RUN))
        return pace((t-9)*tau/20,2)
    if k=='RUN_BRAKE':return curve(t,(0,RUN),(7,BRACE),(13,dict(BRACE,eyes=(.13,-.2))),(23,pose(y=425)),(n,I))
    if k=='RUN_TURN':return curve(t,(0,RUN),(6,BRACE),(14,SQUAT),(20,pose(367,8,.46)),(n,RUN))
    if k=='TURN':return curve(t,(0,I),(6,pose(382,0,.28,.08,.2,look=-.61)),(n,I))
    if k=='JUMP_SQUAT':return curve(t,(0,I),(4,SQUAT),(n,SQUAT))
    if 'JUMP' in k:
        back=k.endswith('_B')
        second=k.startswith('AIR_')
        spring=pose(424,-13 if back else 12,-.29 if back else .32,-.12,-.36,
                    (47,52,171,.23,-.59),(-91,149,63,-2.94),
                    (62,68,-160,.74,.21),(-43,43,8,.26,-.17))
        crest=dict(TUCK,eyes=(-.16,-.19),body=(.16,-.36,.12),b=(-74,117,119,-2.69),
                   l=(51,228,-167,.76,.19),r=(-61,173,129,.01,-.16))
        if back:crest.update(hip=(0,405,-32,-.11),body=(-.29,-.27,.05),b=(-86,29,166,-2.1))
        if second:crest.update(eyes=(.16,-.41),body=(.57,.22,-.16),a=(0,-79,116,-.12,-.68))
        # Keep native jump clocks and hidden root programs. The last third of
        # the jump already shows descent, even if the player lands before Fall.
        tip=n-13 if n<39 else n-17
        tilt=fall_pose('FALL_AERIAL' if second else 'FALL',24)
        return curve(t,(0,AIR if second else SQUAT),(6,spring),(14,crest),
                     (tip,dict(tilt,eyes=(.62,-.05),b=(-74,157,-34,-3.06))),
                     (n-6,tilt),(n,AIR))
    if k.startswith('FALL'):return fall_pose(k,t)
    if k in ('LANDING_SPECIAL','LANDING_LIGHT','LANDING_HEAVY'):
        spec=k=='LANDING_SPECIAL'
        land=dict(CANOPY if spec else AIR,l=I['l'],r=I['r'])
        if spec:
            fold=dict(LOW,hip=(0,238,-3,-.08),body=(.78,-.17,.12),a=(12,-104,134,1.19,-.42),eyes=(.58,-.12))
            return curve(t,(0,land),(3,dict(fold,a=(34,62,154,1.4,-.46))),(6,fold),(10,LOW),(15,dict(I,eyes=(.24,-.27))),(n,I))
        return curve(t,(0,land),(3,SQUAT if k.endswith('HEAVY') else pose(371,lean=.36)),
                     (7,dict(I,body=(.21,.12,-.04),a=(12,-134,115,-.28,-.84))),(n,I))
    if k.startswith(('NSP','USP','DSP')):
        air=k.endswith('AIR')
        start=AIR if air else I
        def adapt(p):return dict(p,l=AIR['l'],r=TUCK['r']) if air else p
        if k.startswith('NSP'):
            first=adapt(dict(POINT,b=(-4,-84,212,-1.28)))
            second=adapt(dict(CITE,a=(-9,-83,216,.36,-.85)))
            finish=pose(363,43,.46,-.78,.14,(-30,-100,214,1.37,-.19),(-68,16,-105,-2.63),(52,0,148,0,.19),(-65,0,-121,.22,-.31))
            fold=dict(finish,hip=(0,318,28,-.41),a=(-91,-149,104,1.94,-.38),body=(.73,-.82,.12))
            recoil=dict(CITE,hip=(0,381,-11,-.16),a=(34,-92,115,.24,-.76),eyes=(.23,-.21))
            return curve(t,(0,start),(3,adapt(pose(386,-27,.34,-.13))),(6,first),
                         (8,dict(first,b=(-17,-71,185,-1.36))),(11,adapt(I)),(14,second),
                         (17,dict(second,body=(.32,-.79,.14),a=(-66,-73,158,.73,-.62))),
                         (21,adapt(LIFT)),(25,adapt(finish)),
                         (29,adapt(dict(finish,body=(.58,-.96,.14),eyes=(.36,-.13),a=(-76,-119,185,1.55,-.34)))),
                         (34,adapt(fold)),(40,adapt(recoil)),(n,start))
        if k.startswith('USP'):
            liftoff=pose(416,16,-.10,-.45,-.42,(19,202,84,.21,-.68),(-72,-147,-62,-.67),(60,25,-81,.64,.24),(-53,18,-11,.38,-.23))
            catch=pose(407,9,-.29,-.34,-.69,(27,207,-12,1.08,-.41),(-34,159,87,-2.98),
                       (67,115,-149,.71,.25),(-59,207,81,.13,-.27),look=.11,bank=.09)
            return curve(t,(0,start),(5,adapt(LOW)),(9,liftoff),
                         (16,dict(liftoff,r=(-72,153,102,.29,-.21),b=(-58,88,143,-2.87))),
                         (23,catch),(30,fall_pose('FALL_SPECIAL',24)),(n,CANOPY))
        wind=dict(LIFT,hip=(0,425,-27,-.22),body=(-.34,-.45,-.13),a=(41,177,38,-.47,-.56),eyes=(.11,-.13))
        spring=dict(CRASH,hip=(0,287,36,-.24),a=(-23,-167,123,2.03,-.19),eyes=(.52,-.15))
        return curve(t,(0,start),(4,adapt(LOW)),(9,adapt(wind)),(11,adapt(dict(wind,eyes=(.54,-.27)))),
                     (15,adapt(CRASH)),(18,adapt(spring)),(23,adapt(dict(CRASH,eyes=(.42,-.07)))),
                     (29,adapt(dict(LOW,a=(-23,-151,112,1.05,-.44)))),(34,adapt(LOW)),(n,start))
    return combat(k,t,n)


# Gameplay windows use [on, off). Ground and air are different arguments.
ANGLES={'_HIGH':1,'_MID_HIGH':.5,'':0,'_MID_LOW':-.5,'_LOW':-1}
# Action, duration, first active, clear, damage, angle, base KB, growth, contact limb
STRIKES={
 'JAB_1':(190,14,3,7,3,75,15,38,'point'),
 'JAB_2':(191,19,5,10,7,43,28,82,'book'),
 'DASH_ATTACK':(192,40,6,16,11,61,36,84,'shoulder'),
 'UTILT':(199,25,6,14,9,92,29,83,'point'),
 'DTILT':(201,23,6,12,8,78,30,71,'foot'),
 'USMASH':(207,36,10,17,17,85,38,103,'book'),
 'DSMASH':(208,40,9,14,14,37,40,94,'book'),
 'NAIR':(209,39,5,26,9,54,27,80,'both'),
 'FAIR':(210,38,9,22,13,39,33,90,'book'),
 'BAIR':(211,34,7,18,12,39,35,93,'back'),
 'UAIR':(212,36,6,20,11,83,33,88,'point'),
 'DAIR':(213,43,10,32,14,270,25,86,'stamp')}
for i,(name,s) in enumerate(ANGLES.items()):
    STRIKES['FTILT'+name]=(193+i,22,5,11,9,int(42+s*15),26,82,'book')
    STRIKES['FSMASH'+name]=(202+i,37,11,17,18,int(39+s*12),42,101,'book')
AIRS=('NAIR','FAIR','BAIR','UAIR','DAIR')
for key,(_,length,*_) in STRIKES.items():SLOTS[key]=(length,False)
for key in AIRS:SLOTS['LANDING_'+key]=(13 if key!='DAIR' else 17,False)
add('MENU_LOSE',GRAB=23,GRAB_PULL=14,THROW_F=36,THROW_B=40,TAUNT=60,
     MENU_VICTORY_1=78,MENU_VICTORY_2=84,MENU_VICTORY_3=82,MENU_LOSE=72,ENTRY_START=90,ENTRY_END=30)

def attack(k):
    # He lectures with the bare hand, and the gilt fore-edge supplies the punctuation.
    load=pose(378,-26,.36,.06,.25,(28,-91,121,-.14,-.47),(-59,22,104,-2.7))
    if k=='JAB_1':return load,dict(POINT,b=(-8,-94,212,-1.26))
    if k=='JAB_2':return load,pose(372,26,.39,-.54,.22,(-17,-109,188,.55,-.79),(-55,27,96,-2.6))
    if k=='DASH_ATTACK':return RUN,pose(323,41,.82,.43,.16,(4,-69,116,.24,-.66),(-31,-112,119,-1.17),(47,24,-223,.74,.15),(-56,0,76,0,-.22))
    if k=='UTILT':return load,pose(423,6,-.13,.4,-.6,(15,-144,71,-.23,-.76),(29,196,86,-3.02))
    if k=='DTILT':return LOW,pose(258,-16,.49,.42,.43,(26,-91,129,.07,-.51),(-45,15,139,-2.31),(58,0,-66,.01,.45),(-54,15,301,-.24,-.25))
    if k.startswith('FTILT'):
        d=ANGLES[k[5:]]
        return load,pose(373+24*d,32,.34-.16*d,-.50,.14-.23*d,(-27,-88+80*d,201,.28,-1.1),(-103,5,74,-2.59))
    if k.startswith('FSMASH'):
        d=ANGLES[k[6:]]
        return pose(359,-41,-.31,.51,-.1,(96,69,-123,.2,-.81),(-4,-34,186,-1.61)),pose(
            356+30*d,61,.50-.16*d,-.83,.23-.22*d,(-12,-91+87*d,201,1.2-.49*d,-.23),(-31,16,-181,-2.52),(56,0,168,0,.26),(-62,0,-142,.31,-.29))
    if k=='USMASH':
        return LOW,pose(422,10,-.17,-.39,-.62,(-24,213,78,1.46,-.09),(-13,159,97,-2.74))
    if k=='NAIR':
        return TUCK,pose(407,0,.22,-.13,.17,(101,37,177,.54,-.91),(-89,56,-163,-1.33),(65,309,-248,.91,.26),(-65,312,257,-.45,-.12))
    if k=='FAIR':
        return dict(LIFT,l=TUCK['l'],r=TUCK['r']),pose(375,43,.65,-.60,.42,(-28,-51,206,1.12,-.24),(-45,-18,-126,-2.2),(53,119,-167,.77,.19),(-65,53,133,-.28,-.39))
    if k=='BAIR':
        return dict(TUCK,eyes=(.12,-1.12)),pose(388,0,1.08,.31,.39,(5,-27,173,.34,-.71),(-76,-27,117,-1.68),(54,296,-331,1.22,.16),(-62,166,94,.34,-.18),look=-1.36)
    if k=='UAIR':return TUCK,pose(409,-9,-.21,.21,-.7,(91,-96,91,.27,-.79),(2,209,50,-3.04),(71,93,-142,.79,.23),(-59,80,39,.04,-.26))
    if k=='DAIR':
        return dict(TUCK,l=(60,191,-98,.6,.23)),pose(438,0,.16,.18,.6,(43,86,114,.12,-.87),(-78,83,59,-2.93),(46,0,-3,.11,.19),(-39,0,37,.13,-.12))
    raise KeyError(k)

def combat(k,t,n):
    from impact import sweep,touchdown,aerial,grounded
    if k.startswith('LANDING_'):
        return touchdown(k[8:],t,n,attack(k[8:])[1])
    if k=='DSMASH':return sweep(t,n)
    if k not in STRIKES:return stage(k,t,n)
    action=aerial if k in AIRS else grounded
    return action(k,t,n,*attack(k))

REACH=pose(341,57,.63,.57,.34,(51,-92,73,.31,-.71),(-17,-100,195,-1.11))
HOLD=pose(371,-8,.34,.39,.13,(22,-137,83,-.19,-.58),(20,-95,158,-1.16))
GAVEL=pose(402,0,.01,.13,0,(74,139,111,-.08,-.22),(-83,85,154,-2.92),look=-.12)
def stage(k,t,n):
    if k=='GRAB':return curve(t,(0,I),(3,SQUAT),(7,REACH),(10,REACH),(16,HOLD),(23,I))
    if k=='GRAB_PULL':return curve(t,(0,REACH),(7,dict(HOLD,hip=(0,353,-26,.16),body=(.19,.43,.14),eyes=(.06,-.08))),(n,HOLD))
    if k=='THROW_F':
        punt=dict(POINT,hip=(0,353,57,.31),body=(.58,.78,-.06),b=(-9,-37,219,-1.62),a=(62,-155,-44,.26,-.71))
        return curve(t,(0,HOLD),(7,dict(LOW,b=(-15,-41,181,-1.44))),(12,dict(REACH,b=(-7,-59,212,-1.24))),(16,punt),(21,dict(punt,b=(-31,-48,181,-1.46),body=(.47,.52,-.15))),(28,POINT),(n,I))
    if k=='THROW_B':
        pitch=pose(378,-37,-.75,.13,-.49,(58,-142,69,-.33,-.91),(-33,126,-173,-3.42),look=-.92)
        return curve(t,(0,HOLD),(6,dict(LOW,b=(-12,-19,188,-1.31))),(11,pose(b=(-27,64,178,-2.46))),(15,pose(427,-15,-.32,b=(-53,201,17,-2.96))),(18,pitch),(23,dict(pitch,b=(-43,-41,-192,-3.94),body=(-.58,.34,.26))),(30,pose(338,-22,.47,.76,.28,b=(-159,-77,-24,-1.54),look=-.9)),(n,I))
    if k=='ENTRY_START':
        return curve(t,(0,WAIT),(29,dict(WAIT,eyes=(.53,-.24),a=(41,-36,127,.34,-.37))),(51,dict(WAIT,eyes=(.44,.11),a=(36,-25,136,.47,-.31))),(72,GAVEL),(n,GAVEL))
    if k=='ENTRY_END':return curve(t,(0,GAVEL),(9,POINT),(16,POINT),(n,I))
    read=pose(418,4,.19,-.13,.62,(-51,-36,142,.34,-.17),(8,-33,158,-1.92),look=.03)
    if k=='TAUNT':
        finding=dict(read,eyes=(.47,.18),b=(33,-56,149,-1.49),a=(-24,-59,143,.21,-.28))
        insist=dict(POINT,hip=(0,343,54,.41),body=(.58,.83,.08),eyes=(.26,.06))
        return curve(t,(0,I),(12,read),(21,finding),(25,dict(I,eyes=(-.29,-.09))),
                     (29,POINT),(36,I),(42,insist),(47,dict(insist,eyes=(.04,.15))),(n,I))
    if k=='MENU_VICTORY_1':return curve(t,(0,WAIT),(18,read),(36,read),(45,GAVEL),(58,dict(GAVEL,eyes=(-.4,.03))),(n,GAVEL))
    if k=='MENU_VICTORY_2':return curve(t,(0,WAIT),(15,POINT),(28,I),(37,POINT),(50,I),(67,dict(POINT,body=(.24,.15,0),eyes=(.11,.07))),(n,dict(POINT,body=(.24,.15,0),eyes=(.11,.07))))
    if k=='MENU_VICTORY_3':return curve(t,(0,WAIT),(19,GAVEL),(31,pose(358,11,.89,.04,.91,(39,-123,132,.46,-.49),(-85,-75,-112,-.19))),(52,WAIT),(69,read),(n,read))
    if k=='MENU_LOSE':
        # Two reluctant taps. The numbers are devastating. Palm to forehead.
        glance=pose(408,3,.19,-.11,.58,(-12,-96,154,.48,-.35),(3,-76,163,-1.86),look=.2)
        tap=dict(glance,eyes=(.10,.09),b=(132,-74,138,-1.95))
        off=dict(tap,b=(-49,-60,147,-1.88),body=(.12,.13,.04))
        dismay=pose(373,-13,.6,-.18,.91,(76,-189,41,-.24,-.42),(74,32,131,-2.73),look=-.27,bank=.1)
        return curve(t,(0,glance),(8,off),(13,tap),(20,off),(25,tap),
                     (33,dict(off,eyes=(-.37,-.21))),(44,dismay),(55,dict(dismay,hip=(0,356,-15,-.1))),(n,glance))
    raise KeyError(k)

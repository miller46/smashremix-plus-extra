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
        return curve(t,(0,I),(22,inhale),(45,I),(60,read),(72,read),(82,warning),(88,dict(warning,b=(-16,55,196,-2.62))),(96,warning),(n,I))
    if k=='MENU_WAIT':
        return curve(t,(0,WAIT),(33,dict(WAIT,eyes=(.12,.12),b=(-27,-10,120,-2.91),a=(34,-149,68,-.1,-.24))),(n,WAIT))
    if k=='MENU_SELECTED':
        return curve(t,(0,WAIT),(13,pose(373,-19,.32,-.42,.3,b=(-36,-34,129,-2.17))),
                     (22,pose(424,6,.11,.22,-.26,(46,111,147,.23,-.4),(-130,93,67,-2.7))),
                     (32,pose(413,0,.09,.17,-.18,(35,97,147,.15,-.3),(-131,81,86,-2.9))),
                     (44,pose(405,6,.17,.1,.10,(-4,-42,122,-.07,-.21),(-92,60,118,-3.06),look=-.04)),(n,WAIT))
    if k=='CROUCH':return curve(t,(0,I),(n,LOW))
    if k=='CROUCH_END':return curve(t,(0,LOW),(n,I))
    if k=='CROUCH_IDLE':return curve(t,(0,LOW),(26,dict(LOW,eyes=(.09,-.14),b=(-10,-45,177,-2.12))),(n,LOW))
    return everyday(k,t,n)

def add(loops,**lengths):
    for k,n in lengths.items():SLOTS[k]=(n,k in loops.split())
add('WALK_SLOW WALK_MEDIUM WALK_FAST RUN FALL FALL_AERIAL FALL_SPECIAL',WALK_SLOW=64,WALK_MEDIUM=44,WALK_FAST=30,
    DASH=29,RUN=20,RUN_BRAKE=30,TURN=12,RUN_TURN=28,JUMP_SQUAT=11,JUMP_F=35,JUMP_B=40,AIR_JUMP_F=50,AIR_JUMP_B=35,
    FALL=36,FALL_AERIAL=36,LANDING_LIGHT=11,LANDING_HEAVY=11,FALL_SPECIAL=42,LANDING_SPECIAL=18,
    NSP_GROUND=46,NSP_AIR=46,USP_GROUND=38,USP_AIR=38,DSP_GROUND=43,DSP_AIR=43)

def pace(u,speed=1):
    sprint=speed==2
    def foot(side):
        v=(u+(pi if side<0 else 0))%tau
        swing=max(0,-sin(v))
        d=cos(v)*(146 if sprint else 48+speed*49)
        lift=(96 if sprint else 22+14*speed)*swing**1.5
        return (side*(51 if sprint else 52),lift,d-28,(.41-.6*cos(v))*swing,side*.13)
    beat=cos(2*u);wag=cos(u-.49)
    return pose((378 if sprint else 416)-11*beat,-5,.59 if sprint else .105+.05*speed,
        -.12+.32*wag,.08+.035*beat,(21,-86+12*wag,131-19*wag,-.08+.1*wag,-.72),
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
        spring=pose(426,8,-.23 if back else .29,-.07,-.31,(42,65,164,.21,-.57),(-61,163,75,-2.83),
                    (56,40,-152,.75,.14),(-49,36,-13,.44,-.27))
        apex=dict(TUCK,eyes=(-.04,-.19),body=(.24,-.18,.08),b=(-81,133,83,-2.65)) if 'AIR' in k else dict(AIR,b=(-96,69,110,-2.48))
        return curve(t,(0,AIR if 'AIR' in k else SQUAT),(6,spring),(n*.42,apex),(n*.72,dict(AIR,eyes=(.33,-.3))),(n,AIR))
    if k.startswith('FALL'):
        if k=='FALL_SPECIAL':return curve(t,(0,CANOPY),(15,dict(CANOPY,eyes=(-.36,.12),body=(-.27,-.18,.19),b=(-139,91,51,-2.81),r=(-60,119,56,.5,-.12))),(29,dict(CANOPY,eyes=(.45,-.35),body=(-.03,-.53,-.15),l=(59,150,-93,.55,.34))),(n,CANOPY))
        u*=(-1 if k=='FALL_AERIAL' else 1)
        return dict(AIR,eyes=(.22+.09*sin(u),-.25),b=(-80,49+44*sin(u),131+16*sin(u),-1.9+.43*sin(u)),l=(67,33+25*sin(u),-107+23*sin(u),.59+.17*sin(u),.24),r=(-69,115-34*sin(u),83-28*sin(u),.12-.2*sin(u),-.3),body=(.23+.05*sin(u),.19+.12*sin(u),.11*sin(u)))
    if k in ('LANDING_SPECIAL','LANDING_LIGHT','LANDING_HEAVY'):
        spec=k=='LANDING_SPECIAL'
        land=dict(CANOPY if spec else AIR,l=I['l'],r=I['r'])
        return curve(t,(0,land),(5 if spec else 3,LOW if spec else SQUAT if k.endswith('HEAVY') else pose(371,lean=.36)),(n,I))
    if k.startswith(('NSP','USP','DSP')):
        air=k.endswith('AIR')
        start=AIR if air else I
        def adapt(p):return dict(p,l=AIR['l'],r=TUCK['r']) if air else p
        if k.startswith('NSP'):
            first=adapt(dict(POINT,b=(-4,-84,212,-1.28)))
            second=adapt(dict(CITE,a=(-9,-83,216,.36,-.85)))
            finish=pose(363,43,.46,-.78,.14,(-30,-100,214,1.37,-.19),(-68,16,-105,-2.63),(52,0,148,0,.19),(-65,0,-121,.22,-.31))
            return curve(t,(0,start),(3,adapt(pose(386,-27,.34,-.13))),(6,first),(8,first),(11,start),(14,second),(17,second),
                         (22,adapt(LIFT)),(26,adapt(finish)),(30,adapt(dict(finish,eyes=(.36,-.13)))),(37,adapt(CITE)),(n,start))
        if k.startswith('USP'):
            liftoff=pose(416,16,-.10,-.45,-.42,(19,202,84,.21,-.68),(-72,-147,-62,-.67),(60,25,-81,.64,.24),(-53,18,-11,.38,-.23))
            return curve(t,(0,start),(5,adapt(LOW)),(9,liftoff),(16,dict(liftoff,r=(-72,153,102,.29,-.21),b=(-58,88,143,-2.87))),(27,dict(CANOPY,eyes=(-.51,-.16))),(n,CANOPY))
        return curve(t,(0,start),(7,adapt(LIFT)),(11,adapt(dict(LIFT,eyes=(.31,-.29)))),(15,adapt(CRASH)),(23,adapt(CRASH)),(31,adapt(LOW)),(n,start))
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
 'DSMASH':(208,40,9,14,14,37,40,94,'foot'),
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
    if k=='DSMASH':
        return SQUAT,pose(296,-14,.38,.5,.29,(45,-117,118,.16,-.83),(-85,23,138,-2.01),(64,0,-128,0,.26),(-61,0,294,-.27,-.22))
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
    if k.startswith('LANDING_'):
        a=k[8:];hit=attack(a)[1]
        settle=dict(hit,hip=(0,385,0,.08),l=I['l'],r=I['r'])
        return curve(t,(0,settle),(4,LOW if a=='DAIR' else SQUAT),(n,I))
    if k not in STRIKES:return stage(k,t,n)
    _,_,on,off,*_=STRIKES[k]
    load,hit=attack(k)
    start=AIR if k in AIRS else RUN if k=='DASH_ATTACK' else LOW if k=='DTILT' else I
    end=AIR if k in AIRS else I
    if k=='DSMASH':
        rear=pose(302,0,.64,-.39,.21,(71,-45,118,.1,-.7),(-145,-24,48,-1.25),(53,22,-295,.84,.05),(-68,0,78,.03,-.27),look=-1.26)
        return curve(t,(0,I),(5,load),(9,hit),(13,hit),(17,LOW),(21,rear),(25,rear),(32,load),(n,I))
    after=dict(hit,eyes=(hit['eyes'][0]+.1,hit['eyes'][1]-.08))
    if k=='FAIR':after.update(a=(-31,-145,162,1.88,-.06),body=(.91,-.64,.09))
    if k=='NAIR':after.update(b=(-84,-44,-121,-.97),a=(34,-42,171,.25,-.57))
    if k=='UAIR':after.update(b=(14,184,133,-2.73),l=(50,164,-126,.66,.24))
    if k=='BAIR':after.update(l=(64,226,-327,.86,.2))
    if k=='DASH_ATTACK':after.update(r=(-61,0,152,.06,-.24),l=(56,0,-112,.32,.04))
    if k=='DAIR':
        # Hit with the heels. Start to look down, then stagger the legs as the book falls.
        after.update(body=(.39,-.17,.11),a=(-6,14,178,.34,-.59),b=(-112,-81,96,-1.51),
                     r=(-53,36,81,-.12,-.13),l=(57,0,-87,.36,.09),eyes=(.87,-.03))
    if k=='NAIR':
        after.update(l=(55,243,-215,.68,.41),r=(-81,194,256,-.23,-.31),body=(.47,.36,.14))
    if k=='USMASH':
        after.update(a=(23,194,-3,1.74,-.27),body=(-.36,-.53,-.04),b=(-74,17,108,-2.38))
    if k.startswith('FSMASH'):
        d=ANGLES[k[6:]]
        after.update(a=(-80,-123+83*d,177,1.58-.42*d,-.12),body=(.62-.2*d,-.98,.13))
        follow=dict(after,hip=(0,347,43,-.32),body=(.73,-.54,.03),a=(-42,-183,84,1.89,-.47),b=(-67,-32,-61,-1.44))
        return curve(t,(0,start),(on-4,load),(on,hit),(off-1,after),(off+4,follow),(n-7,LOW),(n,end))
    if k.startswith('FTILT') or k=='JAB_2':
        after.update(a=(-58,-89+74*ANGLES.get(k[5:],0),185,.69,-.95))
    recover=TUCK if k in AIRS else BRACE if k=='DASH_ATTACK' else load
    if k=='FAIR':recover=dict(TUCK,a=(-42,-172,83,1.42,-.36),body=(.72,-.35,.15))
    if k=='USMASH':recover=dict(CITE,eyes=(-.24,-.13),a=(37,71,162,.49,-.46))
    return curve(t,(0,start),(max(1,on-4),load),(on,hit),(off-1,after),(off+(4 if k.startswith('JAB') else 6),recover),(n,end))

REACH=pose(341,57,.63,.57,.34,(51,-92,73,.31,-.71),(-17,-100,195,-1.11))
HOLD=pose(371,-8,.34,.39,.13,(22,-137,83,-.19,-.58),(20,-95,158,-1.16))
GAVEL=pose(402,0,.01,.13,0,(74,139,111,-.08,-.22),(-83,85,154,-2.92),look=-.12)
def stage(k,t,n):
    if k=='GRAB':return curve(t,(0,I),(3,SQUAT),(7,REACH),(10,REACH),(16,HOLD),(23,I))
    if k=='GRAB_PULL':return curve(t,(0,REACH),(9,HOLD),(n,HOLD))
    if k=='THROW_F':
        punt=dict(POINT,b=(-9,-37,219,-1.62),a=(-21,-82,202,.93,-.63))
        return curve(t,(0,HOLD),(7,dict(LOW,b=(-15,-41,181,-1.44))),(12,dict(REACH,b=(-7,-59,212,-1.24))),(16,punt),(20,punt),(28,POINT),(n,I))
    if k=='THROW_B':
        pitch=pose(378,-37,-.75,.13,-.49,(58,-142,69,-.33,-.91),(-33,126,-173,-3.42),look=-.92)
        return curve(t,(0,HOLD),(6,dict(LOW,b=(-12,-19,188,-1.31))),(11,pose(b=(-27,64,178,-2.46))),(15,pose(427,-15,-.32,b=(-53,201,17,-2.96))),(18,pitch),(22,dict(pitch,b=(-43,7,-195,-3.55))),(29,pose(367,-21,.25,.13,.12,b=(-161,18,64,-2.26))),(n,I))
    if k=='ENTRY_START':
        return curve(t,(0,WAIT),(29,dict(WAIT,eyes=(.53,-.24),a=(41,-36,127,.34,-.37))),(51,dict(WAIT,eyes=(.44,.11),a=(36,-25,136,.47,-.31))),(72,GAVEL),(n,GAVEL))
    if k=='ENTRY_END':return curve(t,(0,GAVEL),(9,POINT),(16,POINT),(n,I))
    read=pose(418,4,.19,-.13,.62,(-51,-36,142,.34,-.17),(8,-33,158,-1.92),look=.03)
    if k=='TAUNT':return curve(t,(0,I),(12,read),(22,read),(29,POINT),(35,I),(42,POINT),(46,POINT),(n,I))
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

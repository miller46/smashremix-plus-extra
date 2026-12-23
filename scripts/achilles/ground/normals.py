"""A04 ground strikes. Pose and contact clocks use native motion ticks."""
import stage
from motion import *

ANGLES={'_HIGH':1,'_MID_HIGH':.5,'':0,'_MID_LOW':-.5,'_LOW':-1}
ROUTES={}
META={}
def register(slot,idx,length,on,off,**extra):
    ROUTES[slot]=idx
    META[slot]=(length,False,dict(HIT_ON=on,HIT_OFF=off,**extra,END=length))
register('JAB_1',190,14,2,5,CHAIN=6)
register('JAB_2',191,17,3,6)
register('DASH_ATTACK',192,40,5,13,TRAVEL_END=40)
for i,s in enumerate(ANGLES):register('FTILT'+s,193+i,19,4,7)
register('UTILT',199,21,4,10)
register('DTILT',201,18,4,8)
for i,s in enumerate(ANGLES):register('FSMASH'+s,202+i,31,9,13,CHARGE=5)
register('USMASH',207,32,8,15,CHARGE=4)
register('DSMASH',208,37,8,11,CHARGE=4,BACK_ON=16,BACK_OFF=20)

# The shield has to come out of the spear's way. Use the same recoil for
# the jab link and the solo check, so an early second tap never resets him.
LINK=stance((285,5,3,-.32,.32,-.59,-.04,.09),L,R,(-6,-45,157,-.24,.42),(-69,-53,-44,-.08,.025))
def jab(s,t):
    if s=='JAB_1':
        pop=stance((277,35,4,-.42,.40,-.96,-.126,.13),L,(-69,-125,0,.27,-.42),
                    (-47,-25,204,-.20,.07),(-93,-51,-45,-.17,-.06))
        drag=pop.copy()
        drag[[0,1,19,21,24]]+=v(-12,4,-35,.19,12)
        return sequence(t,(0,HOME),(1,.52*CHECK+.48*HOME),(2,pop),(4,drag),(6,LINK),(10,COIL*.36+HOME*.64),(14,HOME))
    cut=stance((267,41,-6,.22,.38,.5,-.045,.114),L,(-72,-126,0,.3,-.39),
               (52,-74,79,.07,.74),(-52,-112,181,.032,.022))
    pull=cut.copy()
    pull[[0,1,4,24,26]]+=v(9,3,-.055,56,-.15)
    return sequence(t,(0,LINK),(1,.57*LINK+.43*cut),(3,cut),(5,pull),(7,.8*pull+.2*HOME),(11,CHECK),(17,HOME))

def dash(t):
    # Transition off the running left foot into a short airborne body check.
    # The inherited C0 displacement lives entirely on its invisible carrier.
    load=stance((215,8,8,-.36,.87,-.69,-.10,.22),
        (47,-53,0,.43,.1),(-47,-71,86,1.10,-.14),
        (-28,-56,138,-.06,.25),(-74,119,-60,-.29,.00))
    bound=stance((286,17,18,-.54,.94,-1.06,-.19,.17),
        (62,-219,60,1.08,.14),(-59,81,99,.31,-.1),
        (-52,-62,194,-.045,.08),(-95,141,-83,-.30,.014))
    crash=stance((273,25,17,-.55,.86,-1.04,-.18,.18),
        (57,-241,70,1.14,.16),(-59,185,56,-.08,-.09),
        (-46,-39,198,-.108,.095),(-86,134,-86,-.38,.02))
    catch=stance((239,27,8,-.41,.74,-.91,-.12,.17),
        (57,-198,67,1.13,.20),(-56,154,0,-.04,-.065),
        (-63,-22,191,-.23,.13),(-87,119,-98,-.48,.02))
    brake=stance((225,6,-5,-.2,.46,-.55,-.06,.11),
        (58,86,91,.57,.11),(-52,-117,0,.41,-.12),
        (-7,-39,161,-.32,.31),(-70,63,-112,-.26,.025))
    halt=stance((228,2,-3,-.32,.22,-.61,-.09,.092),
        (62,207,0,-.12,.18),(-60,-191,29,.94,-.27),
        (-22,-79,158,-.18,.49),(-61,39,-52,-.19,.032))
    return sequence(t,(0,stride(0)),(2,load),(5,bound),(8,crash),(10,catch),(15,brake),(18,halt),
                    (22,.80*BRACE+.20*SINK),(27,CHECK),(33,.71*HOME+.29*COIL),(40,HOME))

def tilt(s,t):
    if s=='UTILT':
        # A backhand rising hook with the near rim.
        scoop=stance((218,13,5,-.44,.56,-.76,-.081,.08),L,R,
            (-16,-143,143,.18,.375),(-96,-41,4,-.17,-.05))
        edge=stance((277,32,4,-.42,.41,-.95,-.12,-.10),L,(-61,-132,0,.32,-.33),
            (-45,-18,209,-.19,.11),(-91,10,-31,-.45,-.02))
        peak=stance((327,19,1,-.27,-.08,-.58,-.195,-.33),L,(-61,-113,0,.56,-.4),
            (-23,158,134,-1.16,.30),(-85,-94,-16,-.67,-.02))
        top=stance((313,7,-1,-.2,-.18,-.29,-.15,-.28),L,(-64,-109,0,.43,-.36),
            (4,196,18,-1.64,.49),(-77,-114,-34,-.83,-.015))
        clear=stance((287,-3,-7,-.25,.15,-.36,-.1,-.08),L,R,
            (86,36,120,-.73,1.12),(-74,-67,3,-.52,-.026))
        return sequence(t,(0,HOME),(2,scoop),(4,edge),(7,peak),(10,top),(14,clear),(18,CHECK),(21,HOME))
    if s=='DTILT':
        low=stance((157,39,-6,-.04,.91,.05,.065,.28),L,(-64,-134,16,.63,-.28),
            (70,-16,87,-.10,.95),(-81,-96,34,.071,.005))
        skim=stance((145,68,-11,.25,1.06,.54,.04,.27),
            (66,208,0,-.075,.085),(-63,-143,14,.74,-.21),
            (95,27,12,-.23,1.21),(-59,-100,178,.11,.008))
        hook=skim.copy()
        hook[[0,1,4,24,26]]+=v(28,4,-.12,14,-.11)
        return sequence(t,(0,HOME),(2,low),(4,skim),(7,hook),(9,.62*hook+.38*low),(13,SINK),(18,HOME))
    a=ANGLES[s[5:]]
    point=stance((259+16*a,57,-5,.29,.454-.12*a,.64,-.057,.10-.15*a),
        (65,169,0,-.04,.084),(-62,-126,0,.49,-.38),
        (74,-110,58,.11,.97),(-44,-65+35*a,196+4*a,.033-.295*a,-.012))
    follow=point.copy()
    follow[[0,1,4,24,26]]+=v(-7,3,.06,-15,.034)
    draw=COIL.copy()
    draw[[5,19,24,25,26]]+=v(.14,-15,-34+15*a,9,.24-.17*a)
    return sequence(t,(0,HOME),(1.65,draw),(4,point),(6,follow),(9,.74*follow+.26*CHECK),
                    (13,.87*CHECK+.13*COIL),(19,HOME))

def kick(a,t):
    # Keep the rear heel down. Set the knee against the chest, then piston the
    # whole leg forwards. The spear and shield open out as counterweights.
    sink=stance((241,-59,-14,-.36,.31,-.52,.09,.12),
        (57,106,10,.17,.072),R,(35,-24,167,-.18,.53),(-83,-46,-19,-.46,-.04))
    chamber=stance((312,-84,-43,-.54,.17,-.47,.19,.115-.1*a),
        (34,74,143+26*a,.29,.115),R,(69,-13,126,-.41,.98),(-94,46,-86,-.87,-.016))
    lead=stance((310,-54,-26,-.57,-.15,-.11,.18,.17-.139*a),
        (29,181,216+45*a,-.49,.07),R,
        (124,17,29,-.24,1.12),(-95,67,-121,-1.19,-.07))
    # A bent support knee and bare sole land on different levels for each stick angle.
    boot=stance((305,-23,-16,-.69,-.437-.13*a,.14,.18,.159-.188*a),
        (20,301-23*a*a,284+88*a,-1.38-.28*a,.036),R,
        (134,-8,-87,.067,1.33),(-76,-2,-178,-2.04,-.05))
    push=boot.copy()
    push[[0,1,4,5,9,10,11,19,25,26]]+=v(-9,18,-.064,.068,19,-13,-.12,-29,-16,-.14)
    pull=stance((319,-48,-32,-.46,-.08,-.16,.09,.16),
        (38,131,137,-.10,.068),R,(94,-18,56,-.22,.93),(-74,13,-89,-1.06,-.016))
    stamp=stance((229,11,5,-.35,.55,-.72,-.052,.16),
        (64,172,0,-.012,.11),R,(5,-69,155,-.12,.53),(-74,25,-42,-.32,.026))
    return sequence(t,(0,HOME),(2,sink),(5,chamber),(7,lead),(9,boot),(12,push),
                    (15,.82*push+.18*pull),(19,pull),(23,stamp),(26,CHECK),(31,HOME))

def sky(t):
    # Start almost at floor level. The point carves an arc past the plume.
    crouch=stance((169,-12,-6,-.32,.87,-.71,-.117,.26),L,(-63,-142,0,.42,-.44),
        (-3,-59,149,.13,.49),(-95,-112,12,.145,-.09))
    cut=stance((214,53,-5,.21,.75,.49,-.14,.12),
        (64,176,0,.032,.12),(-67,-132,0,.73,-.28),
        (72,-68,62,.085,.91),(-71,-48,172,-.14,-.04))
    lift=stance((307,45,-5,.32,.32,.68,-.08,-.27),
        (67,175,0,.07,.12),(-67,-115,4,.83,-.28),
        (76,-71,36,.09,1.02),(-67,89,172,-.81,-.073))
    top=stance((338,15,-8,.25,-.136,.29,-.12,-.45),
        (66,158,0,.38,.12),(-64,-109,0,.63,-.32),
        (74,-133,43,.17,.92),(-94,182,9,-1.59,-.08))
    back=stance((303,-24,-15,.11,-.34,.06,-.13,-.31),
        (65,138,0,.12,.13),(-69,-111,0,.23,-.39),
        (32,-100,114,-.08,.61),(-106,117,-125,-2.21,-.04))
    return sequence(t,(0,HOME),(2,SINK),(4,crouch),(6,.83*crouch+.17*cut),(8,cut),(10,lift),
                    (12,top),(15,back),(17,.94*back+.06*top),(22,.55*lift+.45*top),(27,CHECK),(32,HOME))

def scythe(t):
    # A low forward shield pound. Roll the spear over the outside shoulder
    # and punch behind with the point. The second hit has its own victims.
    ready=stance((233,-47,0,-.2,.33,-.27,.13,.12),L,R,
                (12,107,119,-.87,.49),(-73,-16,-12,-.42,.013))
    drive=stance((160,54,9,-.49,.86,-1.06,-.13,.36),
        (67,186,0,-.06,.08),(-59,-145,0,.73,-.28),
        (-33,-44,181,.31,.16),(-99,109,-84,-.78,-.056))
    roll=stance((244,0,-7,-.51,.21,-.93,.042,.05),
        (68,184,0,-.045,.12),(-62,-144,0,.19,-.38),
        (12,-106,122,.28,.46),(-111,77,-73,-1.86,-.08))
    rear=stance((187,-66,-11,-.43,.13,-1.05,.14,.23),
        (68,182,0,.54,.11),(-65,-186,0,-.04,-.50),
        (32,-84,102,.24,.83),(-83,-107,-165,-3.38,.041))
    trail=rear.copy()
    trail[[0,1,4,19,24,25,26]]+=v(-11,-9,.064,-16,3,-10,-.036)
    lift=roll.copy()
    lift[[0,4,5,23,24,25,26]]+=v(21,.09,.38,-21,12,31,.024)
    return sequence(t,(0,HOME),(4,ready),(6,.77*ready+.23*drive),(8,drive),(10,.96*drive+.04*roll),
                    (13,roll),(16,rear),(19,trail),(22,.85*trail+.15*roll),(26,lift),(32,CHECK),(37,HOME))

def act(s,t):
    if s.startswith('JAB'):p=jab(s,t)
    elif s=='DASH_ATTACK':p=dash(t)
    elif s.startswith('FSMASH'):p=kick(ANGLES[s[6:]],t)
    elif s=='USMASH':p=sky(t)
    elif s=='DSMASH':p=scythe(t)
    else:p=tilt(s,t)
    if not s.startswith('FSMASH'):return build(s,t,p)
    pole=1.51*smooth((p[10]-35)/165)
    m=build(s,t,p,lead_knee=pole)
    if 7<t<17:
        # At impact straighten the knee without hyperextending it. Solve from
        # the planted hip so the high and low heels meet the same reach limit.
        dx,dy,dz=m[19,:,3]-m[16,:,3]
        p[9]+=(sqrt(313.8**2-dx*dx-dy*dy)-dz)*smooth(min((t-7)/2,(17-t)/5))
        m=build(s,t,p,lead_knee=pole)
    return m

if __name__=='__main__':
    for slot,(n,loop,marks) in META.items():
        try:frames=np.array([act(slot,t) for t in range(n+1)])
        except Exception as e:
            print(slot,repr(e))
            continue
        y=np.einsum('tni,ni->tn',frames[:,coords[:,0].astype(int),1,:3],coords[:,1:])+frames[:,coords[:,0].astype(int),1,3]
        delta=frames[1:,:,:,:3]@frames[:-1,:,:,:3].transpose(0,1,3,2)
        angles=np.degrees(np.arccos(np.clip((np.trace(delta,axis1=2,axis2=3)-1)/2,-1,1)))
        print(slot,'low',round(y.min(),1),np.unravel_index(y.argmin(),y.shape)[0],'turn',round(angles.max()),[int(i) for i in np.unravel_index(angles.argmax(),angles.shape)])

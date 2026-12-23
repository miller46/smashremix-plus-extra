"""A07. Weapon choreography on the winged-spear rig, sampled at 60 Hz."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ground'))
import stage
from motion import *

KNOCKS=(12,22,40)
META={
    'ENTRY_START':(90,False,dict(REVEAL=1,TOUCH=19,SKID=25,GLARE=46,RISE=73,END=90)),
    'ENTRY_END':(30,False,dict(CUT=9,GUARD=21,END=30)),
    'TAUNT':(76,False,dict(KNOCK=12,ANSWER=22,CRASH=40,DARE=54,END=76)),
    'WIN_1':(84,False,dict(COIL=13,ROAR=24,CREST=42,END=84)),
    'WIN_2':(78,False,dict(LIFT=10,TURN=21,CHALLENGE=34,END=78)),
    'WIN_3':(88,False,dict(STAMP=14,PLANT=24,STANDARD=46,END=88))}
LEAD=(66,197,0,0,.15)
HEEL=(-72,-136,0,.24,-.52)

def knock(body,pitch,depth):
    # Strike tangent to the circular lip. The shaft centre passes 7 units
    # outside the bronze. Solve for grip from the rim, never key it by eye.
    turn=-.93
    p=stance(body,L,R,(-111,-124,150,0,turn))
    m=build('',0,p)
    r=150-143*(1-cos(min(pitch,pi/10-pitch)))
    edge=m[6,:,3]+m[6,:,:3]@v(r*sin(pitch),r*cos(pitch)-9,31)
    shaft=ry(turn+pi/2)@rx(pitch)
    p[23:26]=edge-depth*shaft[:,2]-m[10,:,3]
    p[26:]=pitch,turn+pi/2
    return p

DRUM=knock((280,12,4,-.18,.28,-.19,-.055,.135),.04,221)
LAST=knock((231,42,12,-.14,.53,-.06,-.14,.235),.166,211)
HIGH=stance((310,-20,-8,-.23,.09,-.58,.125,-.05),L,R,
    (-55,-68,151,-.13,-1.04),(-101,113,13,-.73,.14))
BREAK=stance((304,-31,-7,-.34,-.12,-.64,.11,-.19),L,R,
    (-29,-41,163,-.09,-.94),(-113,147,-61,-1.05,.083))
DARE=stance((252,59,9,.09,.54,.51,-.11,.035),L,HEEL,
    (148,-118,6,.13,1.41),(-42,10,215,.038,-.08))

def drum(t):
    # Recoil carries the hands down together for a beat before separation.
    tap=DRUM.copy()
    tap[[0,1,7]]+=v(-14,6,.05)
    hit=LAST.copy()
    hit[[0,1,7]]+=v(-17,6,.079)
    return sequence(t,(0,HOME),(7,HIGH),(12,DRUM),(13,tap),(18,HIGH),(22,DRUM),(23,tap),
        (32,BREAK),(35,BREAK),(40,LAST),(42,hit),(49,COIL),(54,DARE),
        (59,.93*DARE+.07*CHECK),(64,.9*DARE+.1*CHECK),(71,COIL),(76,HOME))

ARRIVED=stance((310,-18,-9,-.31,.085,-.67,.063,-.038),L,R,
    (-19,-25,166,-.23,.44),(-78,61,-74,-1.04,-.04))
def arrival(t):
    if t>=90:
        return sequence(t,(90,ARRIVED),(99,CHECK),(105,.82*CHECK+.18*HOME),(111,HOME),(120,HOME))
    dive=stance((302,15,11,-.44,.81,-.74,-.076,.24),(71,188,114,.12,.18),(-52,-188,158,1.11,-.29),
            (-5,-13,178,.29,.46),(-73,147,-114,-.41,.02))
    reach=stance((295,4,4,-.46,.54,-.72,-.104,.27),(74,238,0,-.21,.13),(-62,-170,50,.91,-.16),
            (4,-66,181,.201,.52),(-84,82,-152,-.078,-.05))
    kneel=stance((153,66,14,-.39,.95,-.66,-.06,.72),LEAD,HEEL,
            (23,-47,135,.18,.65),(-115,-111,-9,-.31,-.11))
    glare=stance((169,49,7,-.43,.62,-.71,-.07,.006),LEAD,HEEL,
            (28,-56,167,-.06,.62),(-130,-85,-50,-.3,-.115))
    rise=stance((293,31,4,-.32,.44,-.6,-.065,.085),(71,152,46,.31,.15),R,
            (10,-36,183,-.19,.42),(-91,-75,-84,-.46,-.08))
    p=sequence(t,(0,dive),(10,dive),(19,reach),(25,kneel),(32,.94*kneel+.06*glare),
               (46,glare),(57,.94*glare+.06*kneel),(63,kneel*.65+glare*.35),
               (73,rise),(83,ARRIVED),(90,ARRIVED))
    # Visible mesh travels. Stage anchor, facing, and collision floor stay native.
    if t<19:p[[0,10,15]]+=580*(1-(t/19)**2)
    p[[1,9,14]]+=sequence(t,(0,v(-469)),(19,v(-118)),(28,v(0)))[0]
    return p

def roar(t):
    load=stance((200,24,0,-.29,.86,-.385,.09,.71),L,R,
            (-38,-98,154,.14,.03),(-78,-104,51,-.25,.03))
    crown=stance((324,-7,0,-.14,-.276,-.16,.23,-.68),L,R,
            (158,-48,89,-.33,.815),(-81,202,36,-.81,-.18))
    shout=stance((312,0,-2,-.21,-.156,-.24,.134,-.46),L,R,
            (136,-91,123,-.19,.75),(-104,183,32,-.67,-.12))
    return sequence(t,(0,CHECK),(13,load),(16,load),(24,crown),(29,shout),
            (42,crown),(57,shout),(72,.66*shout+.34*crown),(84,shout))

def flourish(t):
    # A full spear revolution just outside the right shoulder. His shield
    # opens as he steps through, driving the point straight at the viewer.
    high=stance((311,-39,-11,-.36,.031,-.68,.094,-.088),(77,94,44,.29,.21),R,
        (5,-51,158,-.08,.45),(-180,77,-86,-1.3,-.72))
    pivot=stance((311,-15,-5,-.27,.116,-.45,.05,.02),(64,124,91,.46,.09),R,
        (66,-52,139,-.14,.78),(-168,79,-100,-4.25,-.85))
    pull=stance((280,7,0,-.15,.293,-.12,.05,.166),(67,189,48,-.11,.14),R,
        (108,-96,111,0,1.02),(-165,12,19,-5.99,-.45))
    point=stance((220,96,19,.165,.553,.71,-.087,.104),LEAD,HEEL,
        (132,-82,-65,.23,1.24),(-89,49,199,-tau-.20,-.16))
    keep=point.copy()
    keep[[0,1,4,7,24,25,26]]+=v(21,-14,-.11,-.05,-14,-12,.044)
    return sequence(t,(0,COIL),(10,high),(21,pivot),(28,pull),(34,point),
                    (42,keep),(56,.71*point+.29*keep),(72,keep),(78,keep))

def standard(t):
    step=stance((318,-42,-14,-.24,.2,-.36,.106,.12),(71,93,119,.43,.24),R,
        (63,-76,103,.12,1.14),(-125,140,60,-1.19,-.17))
    raise_up=stance((286,13,0,-.21,.27,-.2,.18,.25),LEAD,R,
        (115,-121,33,.28,1.28),(-101,188,69,-pi/2,0))
    low=stance((184,51,10,-.08,.79,.078,-.03,.68),LEAD,HEEL,
        (107,-99,78,.22,1.13),(-98,15,88,-pi/2,0))
    show=stance((313,15,4,-.39,-.12,-.54,-.143,-.22),LEAD,HEEL,
        (21,139,164,-.19,.155),(-90,-145,111,-pi/2,0))
    rule=stance((302,21,4,-.31,.065,-.445,-.101,.04),LEAD,HEEL,
        (56,86,162,-.09,.22),(-90,-145,111,-pi/2,0))
    p=sequence(t,(0,HOME),(9,step),(14,raise_up),(18,raise_up),(24,low),(31,low),
        (46,show),(55,rule),(69,show*.42+rule*.58),(83,rule),(88,rule))
    # As soon as the butt strikes, slide his body past the stationary staff.
    if t>=18:
        q=v(-162,315,43)-build('',0,p)[10,:,3]
        p[23:26]+=(q-p[23:26])*smooth((t-18)/6)
    return p

def act(slot,t):
    if slot.startswith('ENTRY_'):p=arrival(t+90*(slot=='ENTRY_END'))
    else:p={'TAUNT':drum,'WIN_1':roar,'WIN_2':flourish,'WIN_3':standard}[slot](t)
    return build(slot,t,p)

if __name__=='__main__':
    for s,(n,loop,markers) in META.items():
        low=[]
        for t in range(n+1):
            try:m=act(s,t)
            except Exception:
                print(s,t)
                raise
            joints=m[coords[:,0].astype(int)]
            y=np.einsum('ni,ni->n',joints[:,1,:3],coords[:,1:])+joints[:,1,3]
            low.append((round(float(min(y)),1),t,int(coords[y.argmin(),0])))
        print(s,min(low))

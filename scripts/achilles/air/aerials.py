"""Five attacks and their own recovery poses on the A04 rig, 60 Hz."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'ground'))
import stage
from motion import *
AIR=('NAIR','FAIR','BAIR','UAIR','DAIR')
LAND=tuple('LANDING_'+s for s in AIR)
ROUTES={s:209+i for i,s in enumerate(AIR+LAND)}
META={}
def timing(s,n,lag,on,off,cancel,landing,**extra):
    META[s]=(n,False,dict(LAG_ON=lag,HIT_ON=on,HIT_OFF=off,**extra,LAG_OFF=cancel,END=n))
    META['LANDING_'+s]=(landing,False,dict(IMPACT=1,END=landing))
timing('NAIR',23,2,3,13,16,7)
timing('FAIR',27,2,4,6,19,10,POINT_ON=9,POINT_OFF=13)
timing('BAIR',24,2,5,9,16,9)
timing('UAIR',26,2,4,11,19,8)
timing('DAIR',32,4,7,14,23,13)

# Coordinates in fighter units, with +Z forward. The limbs close around the
# torso on entry and trail the change in direction through the release.
def wheel(t):
    load=stance((290,-17,-2,-.51,.62,-.86,.12,.19),
            (68,115,148,.42,.29),(-57,-123,119,.97,-.13),
            (-17,-67,107,-.24,.55),(-108,-42,25,.16,-.01))
    cast=stance((320,11,4,-.48,.33,-.87,-.17,.051),
            (62,163,113,.2,.18),(-72,-196,103,1.06,-.24),
            (-36,-41,205,-.054,.054),(-92,-34,-133,-.097,.02))
    open=stance((304,1,9,-.15,.22,-.61,-.18,.13),
            (91,106,159,.68,.47),(-63,-199,84,.91,-.42),
            (-21,-73,204,.22,.31),(-95,29,-151,.067,-.042))
    release=stance((296,10,6,.43,.43,.21,.12,.07),
            (66,13,102,.75,.16),(-91,-191,137,1.23,-.51),
            (94,-104,123,.052,.97),(-128,18,-52,-.1,-.11))
    return sequence(t,(0,DROP),(1,load),(3,cast),(8,open),(12,.38*release+.62*cast),
                    (15,release),(19,.71*DROP+.29*OPEN),(23,DROP))

def chase(t):
    gather=stance((277,-37,-10,-.4,.59,-.65,.085,.14),
            (55,87,138,.64,.12),(-57,-144,143,1.13,-.21),
            (-15,-43,107,-.32,.45),(-80,86,-97,-.56,.017))
    check=stance((309,43,13,-.58,.67,-.96,-.17,.155),
            (59,121,117,.23,.095),(-64,-195,112,1.203,-.26),
            (-52,-47,198,.14,.08),(-89,158,-71,-.18,-.024))
    recoil=stance((281,7,-8,-.25,.25,-.32,.056,.087),
            (65,149,144,.52,.133),(-71,-145,54,.7,-.39),
            (69,9,141,-.3,.79),(-122,106,-96,-.185,-.036))
    strike=stance((279,69,-8,.417,.955,.756,-.149,.235),
            (58,111,91,.62,.21),(-47,-195,173,1.17,-.36),
            (84,-69,13,.14,1.20),(-60,-59,204,.198,-.037))
    finish=strike.copy()
    finish[[0,1,4,5,9,14,19,24,26]]+=v(-17,7,.086,.069,-56,33,21,-17,.10)
    recover=stance((292,17,-4,.087,.62,.054,-.113,.30),
            (63,61,76,.69,.21),(-64,-86,164,1.01,-.24),
            (59,-49,98,.17,.75),(-83,-108,112,.45,-.031))
    return sequence(t,(0,DROP),(2,gather),(4,check),(5,.94*check+.06*recoil),
                    (6.6,recoil),(9,strike),(12,finish),(14,.84*finish+.16*recover),
                    (18,recover),(22,.51*OPEN+.49*DROP),(27,DROP))

def reverse(t):
    # The blunt end outruns his elbow. Keep the blade in front of the shield.
    draw=stance((288,23,-7,.13,.68,.37,-.11,.28),
            (65,77,161,.59,.16),(-73,-92,121,.89,-.38),
            (25,-76,101,.16,.59),(-71,-52,148,-.48,-.01))
    coil=stance((304,9,-6,-.32,.49,-.37,-.088,.083),
            (63,147,130,.26,.104),(-61,-133,98,1.04,-.43),
            (-19,-33,170,-.18,.22),(-123,-26,15,-.13,.025))
    hit=stance((325,-54,-8,-.77,-.05,-1.16,.133,.07),
            (58,155,124,-.044,.16),(-69,-181,52,.97,-.62),
            (-42,7,173,-.14,.12),(-63,-34,-200,.16,.014))
    through=hit.copy()
    through[[0,1,4,5,10,19,24,26]]+=v(-13,-14,-.07,-.12,13,29,14,-.08)
    recover=stance((292,-12,6,-.48,.39,-.82,.012,.116),
            (69,82,108,.39,.23),(-58,-112,105,1.1,-.31),
            (-11,-54,143,-.08,.56),(-104,-99,-61,-.08,-.03))
    return sequence(t,(0,DROP),(2,draw),(3.35,coil),(5,hit),(8,through),
                    (10,.9*through+.1*recover),(15,recover),(20,.84*DROP+.16*TUCK),(24,DROP))

def vault(t):
    gather=stance((266,0,5,-.26,.63,-.4,-.064,.10),
             (65,74,138,.74,.26),(-65,-102,129,.99,-.33),
             (45,-74,120,.276,.89),(-95,-85,24,.24,.03))
    sweep=stance((319,3,-9,.28,.38,.63,-.14,-.145),
             (65,131,95,.42,.19),(-63,-188,76,.99,-.38),
             (88,-105,8,.22,.94),(-84,-24,185,-.11,-.069))
    reach=stance((326,7,-8,.14,.33,.29,-.084,-.05),
             (69,177,133,.13,.13),(-62,-168,82,.89,-.26),
             (99,-108,27,.34,1.19),(-82,-95,178,-.08,-.03))
    fold=stance((299,-13,-4,-.28,.58,-.36,.02,.20),
             (62,103,164,.65,.13),(-67,11,139,.93,-.23),
             (7,-44,157,.26,.54),(-123,-72,-54,-.23,-.02))
    return sequence(t,(0,DROP),(2,gather),(4,sweep),(7,reach),(10,.84*sweep+.16*fold),
                    (13,fold),(16,.73*fold+.27*TUCK),(20,TUCK),(26,DROP))

def dive(t):
    lift=stance((309,-25,-9,-.42,.14,-.6,.014,.39),
            (52,112,173,.51,.084),(-61,-143,121,1.10,-.18),
            (-19,-39,146,-.24,.48),(-88,155,-33,.67,.058))
    aim=stance((324,4,-6,-.23,.36,-.01,-.036,.54),
            (58,91,145,.4,.164),(-56,-209,116,1.16,-.44),
            (26,87,145,-.96,.72),(-77,91,132,1.19,-.03))
    drive=stance((302,17,-8,.29,.97,.57,-.07,.85),
            (67,-42,101,.89,.19),(-76,-207,151,1.23,-.28),
            (72,165,-65,-1.82,.84),(-22,-204,67,1.454,-.018))
    press=drive.copy()
    press[[0,1,4,9,10,14,15,19,26]]+=v(-16,17,.09,22,14,38,-21,-17,.091)
    pull=stance((286,39,6,.05,.81,.16,-.08,.55),
            (62,29,102,.83,.24),(-57,-98,132,1.21,-.32),
            (85,39,56,-.59,.95),(-67,16,129,1.005,-.02))
    return sequence(t,(0,DROP),(3,lift),(4.45,aim),(7,drive),(12,press),
                    (15,.92*press+.08*pull),(19,pull),(24,.55*DROP+.45*OPEN),(32,DROP))

def landing(s,t):
    # Separate catches. Approach the floor with the same weapon leading as
    # the end of the hit. The disc, heel or point then steers the rebound.
    n=META['LANDING_'+s][0]
    if s=='NAIR':
        catch=stance((258,6,5,-.49,.53,-.76,-.16,.19),
            (52,108,0,.08,.17),(-82,-168,35,.91,-.63),
            (12,-88,157,.105,.48),(-94,44,-91,-.10,-.13))
        low=.7*catch+.3*IMPACT
        low[0]=224
        recover=CHECK
    elif s=='FAIR':
        catch=stance((261,55,-9,.276,.78,.58,-.13,.17),
            (54,182,0,.02,.06),(-71,-179,70,1.09,-.27),
            (75,-61,64,.138,.94),(-52,-68,181,.26,-.036))
        low=catch.copy()
        low[[0,4,14,15,24,26]]+=v(-73,.09,39,-63,-13,.028)
        recover=.62*CHECK+.38*COIL
    elif s=='BAIR':
        catch=stance((277,-47,-9,-.61,.043,-1.07,.118,.046),
            (67,148,39,-.11,.18),(-72,-163,0,.09,-.53),
            (-28,-6,161,-.186,.169),(-76,-36,-157,.085,.036))
        low=catch.copy()
        low[[0,4,10,19,24]]+=v(-65,.29,-39,-54,-16)
        recover=.48*COIL+.52*CHECK
    elif s=='UAIR':
        catch=stance((263,35,6,-.19,.72,-.36,-.09,.28),
            (63,157,0,.09,.13),(-72,-108,34,.84,-.36),
            (17,-61,127,.173,.69),(-94,101,-46,-.61,-.03))
        low=.55*catch+.45*IMPACT
        low[0]=192
        recover=CHECK
    else:
        # Recover the shaft vertically on touchdown. It must not remain
        # through the stage when the engine switches from air to landing.
        catch=stance((256,39,-1,.21,.81,.42,-.094,.52),
            (61,161,0,.066,.14),(-63,-176,42,.82,-.27),
            (96,101,37,-1.02,.83),(-39,119,104,1.18,.03))
        low=stance((171,40,-7,.22,.93,.43,-.05,.43),
            (63,186,0,.065,.14),(-69,-142,0,.67,-.31),
            (82,5,54,-.366,.89),(-64,42,132,.521,.055))
        recover=.48*CHECK+.52*SINK
    return sequence(t,(0,catch),(.23*n,low),(.62*n,recover),(n,HOME))

def act(slot,t):
    if slot.startswith('LANDING_'):
        return build(slot,t,landing(slot[8:],t))
    p=dict(NAIR=wheel,FAIR=chase,BAIR=reverse,UAIR=vault,DAIR=dive)[slot](t)
    m=build(slot,t,p)
    if slot=='BAIR':
        look=-1.96*smooth(t/5)*smooth((17-t)/8)
        for j in (7,8):m[j,:,:3]=ry(look)@m[j,:,:3]
        m[8,:,3]=m[7,:,3]+m[7,:,:3]@(REST[8]-REST[7])
    if slot in ('NAIR','UAIR'):
        # Rotate the complete articulated body around the centre of mass.
        # Never rotate the immutable world root or alter drift and gravity.
        spin=slot=='NAIR'
        samples=[(0,0),(1.5,-.04),(3,0),(7,.36),(12,.87),(16,1.035),(23,1)] if spin else [
                 (0,0),(2,-.035),(4,.026),(7,.18),(10,.325),(13,.54),(17,.865),(21,1.012),(26,1)]
        a=-tau*sequence(t,*[(i,v(q)) for i,q in samples])[0]
        rot=ry(a) if spin else rx(a)
        center=v(0,350,0)
        m[1:]=rot@m[1:]
        m[1:,:,3]+=center-rot@center
    return m

if __name__=='__main__':
    for slot,(n,loop,marks) in META.items():
        try:
            frames=np.array([act(slot,t) for t in range(n+1)])
        except Exception as e:
            print(slot,repr(e))
            continue
        joints=coords[:,0].astype(int)
        y=np.einsum('tni,ni->tn',frames[:,joints,1,:3],coords[:,1:])+frames[:,joints,1,3]
        delta=frames[1:,:,:,:3]@frames[:-1,:,:,:3].transpose(0,1,3,2)
        angles=np.degrees(np.arccos(np.clip((np.trace(delta,axis1=2,axis2=3)-1)/2,-1,1)))
        print(slot,'bounds',round(y.min()),round(y.max()),np.unravel_index(y.argmin(),y.shape)[0],
              'turn',round(angles.max()),[int(i) for i in np.unravel_index(angles.argmax(),angles.shape)])

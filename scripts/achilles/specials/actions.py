"""Pelian Rush, Bronze Reversal and Skybreaker on the A02 rig, at 60 Hz."""
import setup_pass
from motion import *
from setup_pass import OUT,DEST,PARENT

# Timings are shared by scene markers, callback durations and commands.
LEVELS=('SPEAR_RELEASE','SPEAR_DRIVE','SPEAR_FURY')
BANDS=('LOW','MIDDLE','FULL')
MAX=25
MID=12
TIMES={
 'SPEAR_WIND':(5,{}),'SPEAR_HOLD':(12,{}),
 'SPEAR_RELEASE':(19,dict(HIT_ON=3,HIT_OFF=6)),
 'SPEAR_DRIVE':(23,dict(HIT_ON=3,HIT_OFF=7)),
 'SPEAR_FURY':(28,dict(HIT_ON=4,HIT_OFF=9)),
 'SHIELD':(25,dict(REFLECT_ON=2,HIT_ON=4,HIT_OFF=7,REFLECT_OFF=13)),
 'SHIELD_REACT':(21,dict(REFLECT_OFF=4,HIT_ON=5,HIT_OFF=9)),
 'USP':(38,dict(SCOOP=4,LAUNCH=5,SCOOP_OFF=7,HIT_ON=8,HIT_OFF=15))}
META={name+'_'+ga:(n,name=='SPEAR_HOLD',dict(markers,END=n))
      for name,(n,markers) in TIMES.items() for ga in ('GROUND','AIR')}

def fit(p,air):
    return p.copy() if not air else stance(p[:8],(60,101,74,.56,.13),(-71,-149,86,.99,-.29),p[18:23],p[23:])

def drawn(air):
    return fit(stance((247,-38,-7,-.39,.46,-.77,.08,.145),L,R,
        (-7,-35,143,-.17,.53),(-83,137,-97,-.30,-.03)),air)

def rush(name,t,air):
    cock=drawn(air)
    rest=DROP if air else HOME
    n,marks=TIMES[name]
    if name=='SPEAR_WIND':
        step=fit(stance((267,-14,0,-.35,.31,-.67,.02,.11),L,R,
             (-15,-40,157,-.22,.48),(-101,42,-51,-.52,-.026)),air)
        return sequence(t,(0,rest),(2,step),(5,cock))
    if name=='SPEAR_HOLD':
        a=tau*t/n
        cock[[0,1,4,7,19,20,24,25,26]]+=v(-7,9,.025,.025,9,11,-8,9,.045)*sin(a)
        cock[[19,24,26]]+=v(1.6,-3,.01)*sin(3*a)
        return cock
    k=LEVELS.index(name)
    hit,end=marks['HIT_ON'],marks['HIT_OFF']
    # The right shoulder comes through. On the largest stride the rear
    # foot actually leaves the ground. World travel belongs to physics.
    step=stance((270-14*k,19+16*k,1,-.09,.55+.08*k,-.18,-.02,.15),
        (61,158+18*k,15+10*k,-.12,.1),(-58,-128,0,.28,-.36),
        (43,-68,113,.08,.74),(-115,99,12,-.17,-.04))
    thrust=stance((276-19*k,44+22*k,-8,.22+.105*k,.40+.083*k,.45+.13*k,-.08,.12),
        (61,176+20*k,0,-.03,.12),(-58,-146,5+21*k,.6+.12*k,-.33),
        (59,-100,67,.08,.83),(-56,-34+7*k,202+4*k,.11+.029*k,-.026))
    if air:
        step[8:18]=v(61,91,99,.59,.12,-60,-131,79,.88,-.26)
        thrust[8:18]=v(58,82,65,.48,.13,-58,-148,102,1.07,-.28)
        thrust[[4,7,24,26]]+=v(.23,.21,-35,.26+.015*k)
    follow=thrust.copy()
    follow[[0,1,4,5,19,24,26]]+=v(-13,10,.062,.065,15,-13,.046)
    yank=fit(stance((249,15,-7,-.12,.46,-.34,.024,.14),L,R,
                     (4,-72,152,-.02,.56),(-66,-96,87,.17,.008)),air)
    return sequence(t,(0,cock),(hit-2,step),(hit,thrust),(end-1,follow),
                    (end+2,.78*follow+.22*yank),(n-5,yank),(n,rest))

def bronze(name,t,air):
    rest=DROP if air else HOME
    guard=fit(stance((254,-24,12,-.38,.34,-.68,.02,.08),L,R,
              (-28,-24,121,-.24,.34),(-69,28,-36,-.19,.017)),air)
    bash=fit(stance((256,38,14,-.46,.51,-.94,-.13,.136),
        (67,155,0,0,.095),(-70,-134,0,.33,-.48),(-38,-77,204,-.088,.065),(-81,83,-81,-.38,.02)),air)
    brace=fit(stance((244,19,10,-.42,.48,-.78,-.091,.14),
        (67,154,0,0,.1),(-70,-132,0,.23,-.49),(-27,-66,174,-.19,.136),(-83,87,-105,-.43,.02)),air)
    if name=='SHIELD':
        return sequence(t,(0,rest),(1,.58*guard+.42*rest),(2,.54*guard+.46*bash),(4,bash),
                        (6,.88*bash+.12*brace),(10,brace),(13,brace),(19,fit(CHECK,air)),(25,rest))
    # A returned projectile knocks the disk back onto the shoulder.
    # He rolls under the rim, unwinds and runs the point up through the opening.
    recoil=fit(stance((225,-32,-9,-.42,.085,-.51,.12,.047),L,R,
           (18,9,129,-.51,.57),(-87,19,-108,-.18,-.047)),air)
    strike=fit(stance((268,56,-6,.3,.37,.61,-.068,.065),
           (69,162,0,0,.11),(-57,-162,10,.85,-.25),
           (77,-89,27,.15,.91),(-63,-67,201,-.11,-.035)),air)
    point=strike.copy()
    point[[0,1,4,24,26]]+=v(27,10,-.08,53,-.21)
    sweep=.52*recoil+.48*strike
    sweep[23:26]=v(-132,-42,18)
    return sequence(t,(0,brace),(2,recoil),(3,sweep),(5,strike),(8,point),(10,point),(16,fit(CHECK,air)),(21,rest))

def leap(t,air):
    rest=DROP if air else HOME
    load=fit(stance((199,-26,-2,-.43,.62,-.72,.09,.1),L,R,
          (-16,-103,143,.207,.36),(-81,-57,-42,-.49,-.06)),air)
    scoop=stance((296,26,7,-.33,.21,-.66,-.12,-.21),
          (67,109,0,.19,.13),(-64,-132,0,.53,-.29),
          (-49,13,187,-.56,.27),(-65,-31,-32,-.85,-.016))
    if air:scoop[8:18]=v(63,113,74,.27,.1,-64,-152,48,.94,-.29)
    drive=stance((336,16,0,-.20,.08,-.32,-.13,-.28),
          (67,116,86,.62,.19),(-54,-139,2,.97,-.18),
          (-27,89,158,-.81,.36),(-82,87,52,-1.136,-.04))
    crown=stance((343,11,-11,.09,-.152,.39,-.087,-.235),
          (72,104,149,.52,.21),(-48,-159,10,1.07,-.25),
          (48,-46,128,-.18,.73),(-50,184,105,-1.298,-.015))
    extend=stance((334,16,-6,.13,-.098,.50,-.053,-.22),
          (66,97,124,.59,.15),(-49,-147,19,.97,-.26),
          (70,-87,85,.08,.89),(-45,194,95,-1.394,.014))
    apex=stance((309,11,-4,-.13,.067,-.12,.052,.027),
          (74,72,121,.74,.16),(-61,-142,92,1.12,-.34),
          (123,-114,81,.33,.86),(-111,146,-37,-.83,-.06))
    sail=SPENT.copy()
    sail[[4,7,10,15,19,24,26]]+=v(-.077,-.06,16,13,24,14,-.14)
    return sequence(t,(0,rest),(2,load),(4,scoop),(6,drive),(8,crown),(12,extend),
                    (15,.87*extend+.13*apex),(23,apex),(31,sail),(38,SPENT))

def act(slot,t):
    name,side=slot.rsplit('_',1)
    air=side=='AIR'
    p=leap(t,air) if name=='USP' else (bronze if name.startswith('SHIELD') else rush)(name,t,air)
    return build(slot,t,p)

if __name__=='__main__':
    for slot,(n,loop,marks) in META.items():
        frames=np.array([act(slot,t) for t in range(n+1)])
        if loop:assert np.allclose(frames[0],frames[-1])
        y=np.einsum('tni,ni->tn',frames[:,coords[:,0].astype(int),1,:3],coords[:,1:])+frames[:,coords[:,0].astype(int),1,3]
        delta=frames[1:,:,:,:3]@frames[:-1,:,:,:3].transpose(0,1,3,2)
        angles=np.degrees(np.arccos(np.clip((np.trace(delta,axis1=2,axis2=3)-1)/2,-1,1)))
        print(slot,round(y.min(),2),round(angles.max()),[int(i) for i in np.unravel_index(angles.argmax(),angles.shape)])

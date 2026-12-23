"""A08. The menu guard, lock-in challenge and restrained fury after a defeat."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ground'))
import stage
from motion import *

META={'SELECTED':(96,False,dict(GATHER=10,STOMP=20,GLARE=37,LOCK=62,END=96)),
      'LOSS':(58,True,dict(INHALE=16,LOOK=27,EXHALE=44,END=58))}
LEAD=(71,184,0,0,.18)
TRAIL=(-73,-130,0,.12,-.49)
def selected(t):
    coil=stance((245,-22,0,-.21,.57,-.45,.09,.39),(66,98,92,.16,.26),R,
        (-36,-81,163,.1,.28),(-123,14,-96,-.19,-.61))
    open_up=stance((263,57,9,-.19,.07,-.32,.152,-.19),LEAD,TRAIL,
        (76,-39,193,-.04,.11),(-93,102,123,-.96,-.56))
    look=stance((292,24,5,-.25,.176,-.37,.035,.125),LEAD,TRAIL,
        (46,-77,184,.03,.19),(-102,-29,97,-1.02,-.41))
    locked=stance((300,18,5,-.28,.129,-.41,.048,.012),LEAD,TRAIL,
        (55,-60,181,-.025,.24),(-109,-7,87,-1.07,-.41))
    return sequence(t,(0,HOME),(10,coil),(14,.87*coil+.13*open_up),
          (20,open_up),(25,.91*open_up+.09*look),(37,look),(52,locked),
          (62,.63*locked+.37*look),(78,locked),(96,.83*locked+.17*look))

def loss(t):
    # Both feet grounded. Use the upright spear as a fixed support.
    simmer=stance((252,21,6,-.145,.53,-.19,-.04,.39),LEAD,R,
         (102,-131,96,.15,.65),(-72,-71,101,-pi/2,0))
    breath=stance((269,17,0,-.19,.38,-.28,-.062,.24),LEAD,R,
         (89,-108,129,.06,.47),(-72,-80,108,-pi/2,0))
    glare=stance((272,30,9,-.22,.34,-.39,-.04,.025),LEAD,R,
         (59,-101,155,-.02,.48),(-72,-85,103,-pi/2,0))
    p=sequence(t,(0,simmer),(16,breath),(27,glare),(32,.9*glare+.1*breath),
                 (44,.84*simmer+.16*breath),(58,simmer))
    p[23:26]=v(-181,315,177)-build('',0,p)[10,:,3]
    return p

def act(slot,t):
    p=selected(t) if slot=='SELECTED' else loss(t)
    m=build(slot,t,p)
    if slot=='LOSS':
        # His eyes move first. He looks across at the winner, then catches his breath.
        turn=sequence(t,(0,v(-.03)),(9,v(-.03)),(19,v(-.53)),(31,v(-.56)),
                      (47,v(-.07)),(58,v(-.03)))[0]
        head=rx(p[7])@ry(turn)@rz(p[6]*.19)
        m[7,:,:3]=m[8,:,:3]=head
        m[8,:,3]=m[7,:,3]+head@(REST[8]-REST[7])
    return m

if __name__=='__main__':
    for s,(n,loop,_) in META.items():
        low=[]
        for t in range(n+1):
            m=act(s,t)
            joints=m[coords[:,0].astype(int)]
            y=np.einsum('ni,ni->n',joints[:,1,:3],coords[:,1:])+joints[:,1,3]
            low.append((round(float(min(y)),1),t,int(coords[y.argmin(),0])))
        print(s,min(low))
        assert min(low)[0]>=0
        if loop:assert np.allclose(act(s,n),act(s,0))

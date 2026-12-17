"""Secondary motion keyed on Bomberman's current 25-joint action library."""
import math
import numpy as np
from scripts.bomberman import bm64_motion_v1 as m

IDLE_TICKS = 216
# Small, underdamped displacement behind the helmet. Each foot plant or
# acceleration gets one delayed overshoot. Values are in head space, Y then Z.
FLEX = {
    'IDLE': [(0,(0,0)), (35,(1,-1)), (62,(-2,1)), (76,(1,-2)), (104,(0,0)),
             (122,(-3,3)), (129,(4,-5)), (136,(-2,2)), (149,(1,-1)),
             (164,(-2,3)), (173,(2,-3)), (187,(0,0)), (216,(0,0))],
    'DASH': [(0,(0,0)), (3,(2,4)), (7,(-5,-7)), (11,(3,-5)), (15,(-2,1)), (16,(0,0))],
    'RUN_TURN': [(0,(0,0)),(4,(-3,7)),(8,(3,-4)),(11,(-4,3)),(14,(3,-6)),(18,(0,0))],
    'TURN': [(0,(0,0)),(3,(-3,4)),(6,(3,-4)),(9,(-4,3)),(12,(0,0))],
    'BRAKE': [(0,(0,0)),(4,(-2,8)),(8,(4,-5)),(12,(-3,3)),(16,(0,0))],
    'JUMP_SQUAT': [(0,(0,0)),(2,(4,2)),(4,(-3,0))],
    'JUMP': [(0,(-3,0)),(3,(-6,-4)),(8,(5,3)),(14,(-3,-2)),(20,(1,1)),(28,(0,0))],
    'JUMP_AERIAL': [(0,(0,0)),(4,(-5,-3)),(12,(3,-4)),(18,(-2,5)),(24,(0,0))],
    'LAND': [(0,(0,0)),(2,(-6,5)),(5,(5,-5)),(8,(-3,2)),(10,(1,-1)),(12,(0,0))],
}


def flex(slot,t):
    if slot in FLEX:
        return m.interp(FLEX[slot],t)
    if slot in ('RUN','WALK','FALL'):
        # Delay the knob relative to the helmet bob. Start and end at rest
        # so a transition can blend without moving the ball off its stem.
        w=math.tau*t/({'RUN':12,'WALK':32,'FALL':30}[slot])
        u={'RUN':5.0,'WALK':3.5,'FALL':2.8}[slot]
        return (u*math.sin(w),-.67*u*math.sin(w)+.42*u*math.sin(2*w))
    raise KeyError(slot)


def idle(t):
    # A long quiet breath, a look toward the player, then a double glove
    # pat. Close the loop in the same ready pose used by taunt and crouch.
    p=m.idle(180*t/IDLE_TICKS)
    glance=m.interp([(0,0),(13,1),(78,1),(92,1.67),(108,1.64),(122,.91),
                     (151,.98),(180,1.12),(205,1),(216,0)],t)
    tuck=m.interp([(0,0),(104,0),(119,1),(128,-.53),(140,.32),(159,.15),(175,0),(216,0)],t)
    hands=m.interp([(0,0),(16,.26),(101,.26),(118,.48),(129,1),(136,.75),
                    (143,1),(151,.67),(171,.26),(202,.26),(216,0)],t)
    p['head_rot']+=np.array([8*tuck+max(0,hands-.4)*14,-21*glance,4*(glance-1)*min(1,glance)])
    p['root_off'][1]-=6*tuck
    p['torso_rot'][1]-=3*glance
    for k,s in m.SIDE.items():
        dest=np.array((18*s, -3.5+s*3, 48.))
        p['hand_'+k]=m.hand_lerp(p['hand_'+k],dest,hands,s)
    return p


def matrices(rig,slot):
    frames=[idle(t) for t in range(IDLE_TICKS+1)] if slot=='IDLE' else m.frames(slot)
    n=len(frames)-1
    for t,p in enumerate(frames):
        if slot in ('RUN','WALK'):
            p['head_rot'][1]=p['head_rot'][1]*.55-15
        elif slot in ('DASH','RUN_TURN','BRAKE'):
            weight=m.smooth(t/n) if slot=='DASH' else m.smooth(1-t/n) if slot=='BRAKE' else 1
            p['head_rot'][1]-=weight*(15+.45*m.run(0)['head_rot'][1])
        elif slot in ('JUMP','FALL','LAND'):
            p['head_rot'][1]-=15*math.sin(math.pi*t/n)**2
        local=rig.solve(p,'pelvis' if slot in m.AIR else 'world')[0]
        # The empty neck has no mesh. Counter-translate its sole child so
        # this pair of spring channels never displaces the head or its hitbox.
        y,z=flex(slot,t)
        delta=np.array([y,0,z])
        local[7][:3,3]+=delta
        local[8][:3,3]-=np.linalg.solve(local[7][:3,:3],delta)
        yield local

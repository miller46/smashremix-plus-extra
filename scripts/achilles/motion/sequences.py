"""Playback edit list. Each sample selects a packed tick. World arcs are illustrative."""
from motion import *
def clip(slot,count=None,repeat=1,begin=0):
    n=count or CLIPS[slot][1]
    return [[slot,k,0] for k in range(begin,begin+n)]*repeat
def arc(rows,height):
    for i,row in enumerate(rows):
        u=i/len(rows)
        row[2]=round(height*4*u*(1-u),1)
    return rows

def jump(double=False):
    high=clip('JUMP_F')+(clip('AIR_JUMP_F') if double else [])
    if double:
        high=arc(high[:35],261)+arc(high[35:]+clip('FALL_AERIAL',18),358)
    else:
        high=arc(high+clip('FALL')+clip('FALL_AERIAL',13),339)
    return clip('JUMP_SQUAT',4)+high+clip('LANDING_HEAVY' if double else 'LANDING_LIGHT')+clip('IDLE',25)

def up():
    rows=clip('USP_GROUND',38)+clip('FALL_SPECIAL',repeat=2)
    return rows[:6]+arc(rows[6:],469)+clip('LANDING_SPECIAL')+clip('IDLE',22)

sequences={
 'Guard':clip('IDLE'),
 'Walk':clip('WALK_MEDIUM'),
 'Sprint':clip('DASH',10)+clip('RUN',repeat=4)+clip('RUN_BRAKE')+clip('IDLE',24),
 'Jump':jump(),
 'Up B':up(),
 'Short steps':clip('WALK_SLOW'),
 'Fast walk':clip('WALK_FAST'),
 'Full stride':clip('RUN',repeat=4),
 'Double jump':jump(True),
 'Descent':clip('FALL_AERIAL',repeat=3),
 'After Up B':clip('FALL_SPECIAL',repeat=3),
 'Heavy landing':clip('FALL_AERIAL',10,begin=14)+clip('LANDING_HEAVY')+clip('IDLE',24),
 'Turn':clip('TURN',13),
 'Run turn':clip('RUN_TURN',29),
 'Back jump body':clip('JUMP_B'),
 'Back air jump body':clip('AIR_JUMP_B')}
